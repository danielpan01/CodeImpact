"""Profile inherited analysis and incremental argument proofs outside the release timer."""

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
    argument_engine,
    batch_engine,
    benchmark_arguments,
    benchmark_scope,
    helper_engine,
    helper_screen,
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
    "argument_engine.project",
    "argument_engine.path_proof",
    "argument_parser.trace",
    "argument_literal.trace",
    "argument_bypass.inspect",
    "package_engine.functions",
    "argument_syntax.revision",
    "argument_syntax.template",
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
    if arm == "combined":
        return argument_engine.Experiment(meta, cold=True)
    if arm in ("package", "batch", "exported"):
        return {"package": package_engine, "batch": batch_engine, "exported": helper_engine}[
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


def attribute(name, arm):
    require(arm in benchmark_arguments.ARMS, "Unknown profile arm")
    cid, pair, opts, meta = next(w for w in benchmark_scope.workloads() if w[0] == name)
    engine = instance(arm, meta)
    report, analysis = measure(engine.analyze, pair, **opts)
    if arm in ("shipped", "async", "policy", "transfer"):
        _, validation = measure(budget.validate_report, pair, report, indexer=engine.build_index)
    else:
        _, validation = measure(engine.validate)
    result = dict(report=budget.stable_digest(report), analysis=analysis, validation=validation)
    if arm == "combined":

        def decline():
            return argument_engine.project(pair, engine.parent, None, True)

        expected = engine.report, engine.orders, engine.ledger, engine.added, engine.removed
        samples = [timed(decline, 500, expected) for _ in range(9)]
        result.update(projection_ns=samples, median_ns=median(samples))
    return result


def profile(name):
    return {
        arm: json.loads(
            subprocess.check_output(
                [sys.executable, "-m", "scripts.profile_arguments", name, arm],
                text=True,
                timeout=300,
            )
        )
        for arm in benchmark_arguments.ARMS
    }


def parser():
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        pair = next(pair for k, pair, _ in helper_screen.load() if k == "helper_partial")
    engine = argument_engine.Experiment(cold=True)
    engine.analyze(pair)
    engine.validate()
    call = argument_engine.project
    expected = engine.report, engine.orders, engine.ledger, engine.added, engine.removed
    rows = {}
    for mode in ("cold", "local"):
        result, counts = measure(call, pair, engine.parent, None, mode == "cold")
        require(result == expected and len(result[3]) == 10, "Dispatch drift")
        rows[mode] = dict(profile=counts, proof=canonical_hash(result[1:]), cpu_ns=[])
    for n in range(6):
        for mode in list(rows) if n % 2 else reversed(rows):

            def proof(cold=mode == "cold"):
                return call(pair, engine.parent, None, cold)

            rows[mode]["cpu_ns"].append(timed(proof, 1, expected))
    return rows


if __name__ == "__main__":
    require(os.environ.get("PYTHONHASHSEED") == "11", "Use seed 11")
    print(
        json.dumps(
            attribute(*sys.argv[1:])
            if len(sys.argv) > 1
            else dict(
                aioretry_policy=profile("aioretry_policy"),
                riprova_timeout=profile("riprova_timeout"),
                parser=parser(),
            ),
            sort_keys=True,
            indent=2,
        )
    )
