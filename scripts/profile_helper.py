"""Offline attribution for Riprova. Keep instrumentation out of the release trial."""

import cProfile
import json
import os
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import process_time_ns

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    batch_engine,
    batch_screen,
    batch_study,
    benchmark_helper,
    benchmark_scope,
    helper_engine,
    http_dispatch,
    package_engine,
    policy_transfer,
    scope_engine,
)
from scripts.benchmark_policy_transfer import budget, reference

TRACK = {
    "analyzer.analyze",
    "analyzer.build_index",
    "ast.parse",
    "retry_contracts.pattern",
    "async_dispatch.bilateral",
    "async_dispatch.paths",
    "dispatch_library.library",
    "dispatch_calls.scope",
    "retry_policy.bilateral",
    "transfer_dispatch.bilateral",
    "scope_engine.inspect",
    "scope_safety.review",
    "package_engine.project",
    "batch_engine.project",
    "batch_paths.authenticate",
    "batch_engine.decide",
    "helper_engine.project",
    "helper_factory.inspect",
    "helper_factory.eligible",
    "helper_engine.inspect",
    "helper_guard.prepare",
    "helper_guard.prove",
    "package_formatter.syntax",
    "helper_guard.protected",
    "package_engine.witness",
    "helper_guard.directories",
}


def measure(fn, *args, **kwargs):
    profiler = cProfile.Profile()
    result = profiler.runcall(fn, *args, **kwargs)
    stats = {}
    for row in profiler.getstats():
        if isinstance(row.code, str):
            continue
        name = Path(row.code.co_filename).stem + "." + row.code.co_name
        if name in TRACK:
            stats[name] = dict(
                calls=row.callcount,
                cumulative_ms=round(row.totaltime * 1000, 4),
                own_ms=round(row.inlinetime * 1000, 4),
            )
    return result, stats


def instance(arm, meta):
    if arm in ("shipped", "async", "policy"):
        return reference(arm, meta)
    if arm in ("package", "batch", "combined"):
        return {"package": package_engine, "batch": batch_engine, "combined": helper_engine}[
            arm
        ].Experiment(meta, cold=True)
    return {"transfer": policy_transfer, "http": http_dispatch, "scope": scope_engine}[
        arm
    ].Experiment(meta)


def timed(fn, n, expected):
    start = process_time_ns()
    for _ in range(n):
        value = fn()
    ns = process_time_ns() - start
    require(value == expected, "Projection drift")
    return ns / n


def attribute(arm):
    require(arm in benchmark_helper.ARMS, "Unknown profile arm")
    cid, pair, opts, meta = next(
        w for w in benchmark_scope.workloads() if w[0] == "riprova_timeout"
    )
    engine = instance(arm, meta)
    report, analysis = measure(engine.analyze, pair, **opts)
    if arm in ("shipped", "async", "policy", "transfer"):
        _, validation = measure(budget.validate_report, pair, report, indexer=engine.build_index)
    else:
        _, validation = measure(engine.validate)
    result = dict(report=budget.stable_digest(report), analysis=analysis, validation=validation)
    if arm != "combined":
        return result
    # Isolate the cost of declining a workload on an already verified parent.
    require(engine.capture is None and not engine.added, "Expected no capture")
    batch = engine.parent

    def decline_batch():
        return batch_engine.project(pair, batch.parent, None)

    def decline_helper():
        return helper_engine.project(pair, batch, None, cold=True)

    old = batch.report, batch.orders, batch.ledger, batch.added
    current = engine.report, engine.orders, engine.ledger, engine.factory, engine.added
    samples = {
        name: [timed(call, 500, expected) for _ in range(9)]
        for name, call, expected in [
            ("batch", decline_batch, old),
            ("combined", decline_helper, current),
        ]
    }
    return dict(
        case=cid,
        files=len(pair.head.files),
        candidate=result,
        projection_ns=samples,
        median_ns={k: median(v) for k, v in samples.items()},
    )


def riprova():
    arms = {
        arm: json.loads(
            subprocess.check_output(
                [sys.executable, "-m", "scripts.profile_helper", arm], text=True, timeout=300
            )
        )
        for arm in benchmark_helper.ARMS
    }
    result = arms.pop("combined")
    arms["combined"] = result.pop("candidate")
    return result | dict(arms=arms)


def split():
    cid = "batch_split"
    pair = next(pair for key, pair, _ in batch_screen.load() if key == cid)
    capture = batch_study.supplemental(batch_screen, cid)
    opts, _ = batch_study.transfer_corpus.frozen(batch_study.transfer.FREEZE)
    parent = batch_engine.Experiment(capture=capture, cold=True)
    report = parent.analyze(pair, **opts)
    parent.validate()
    groups = {}
    proof = None
    for cold, name in [(True, "uncached"), (False, "grouped")]:
        data, profile = measure(helper_engine.inspect, pair, report, capture, cold=cold)
        if proof is None:
            proof = data
        require(data == proof and len(data[1]) == 8, "Inspection drift")
        groups[name] = dict(profile=profile, proof=canonical_hash(data), cpu_ns=[])
    for i in range(6):
        for name in list(groups) if i % 2 == 0 else reversed(groups):

            def compute(cold=name == "uncached"):
                return helper_engine.inspect(pair, report, capture, cold=cold)

            groups[name]["cpu_ns"].append(timed(compute, 1, proof))
    return groups


if __name__ == "__main__":
    require(os.environ.get("PYTHONHASHSEED") == "11", "Use seed 11")
    print(
        json.dumps(
            attribute(sys.argv[1])
            if len(sys.argv) == 2
            else dict(riprova=riprova(), split=split()),
            sort_keys=True,
            indent=2,
        )
    )
