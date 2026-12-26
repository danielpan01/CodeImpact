"""First-process timing protocol extended to include the frozen argument-dispatch reference."""

import json
import os
import platform
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_arguments, benchmark_scope, receiver_engine
from scripts.benchmark_policy_transfer import LIMITS, budget, peak
from scripts.receiver_metrics import REFERENCES

ARMS = (*REFERENCES, "combined")
ACTIVE = ("package", "uncaptured", "batch", "exported", "arguments", "combined")


def signature(run):
    return dict(
        report=budget.stable_digest(run.report),
        parent=benchmark_arguments.signature(run.parent),
        proofs=canonical_hash([run.orders, run.ledger, run.added, run.removed]),
    )


def trial(data):
    arm = data["arm"]
    if arm != "combined":
        if arm == "arguments":
            data = data | {"arm": "combined"}
        return benchmark_arguments.trial(data)
    pair = AnalysisRequest.model_validate(data["request"])
    engine = receiver_engine.Experiment(data["metadata"], cold=True, capture=data.get("capture"))
    start = perf_counter_ns()
    engine.analyze(pair, **data["opts"])
    elapsed = perf_counter_ns() - start
    rss = peak()
    if data["warmup"]:
        engine.validate()
    return dict(ns=elapsed, peak=rss, **signature(engine))


def collect(pair, opts, metadata=None, *, arms=ARMS, capture=None):
    samples = {k: [] for k in arms}
    hashes = {}
    rotations = [arms[i:] + arms[:i] for i in range(len(arms))]
    for n, order in enumerate([arms, *rotations, *(r[::-1] for r in rotations)]):
        for name in order:
            data = dict(
                arm=name,
                opts=opts,
                request=pair.model_dump(mode="json"),
                metadata=metadata,
                capture=capture,
                warmup=n == 0,
            )
            result = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.benchmark_receivers", "--trial"],
                    input=json.dumps(data),
                    text=True,
                    timeout=300,
                )
            )
            sample = {key: result.pop(key) for key in ("ns", "peak")}
            require(hashes.setdefault(name, result) == result, "Output drift")
            if n:
                samples[name].append(sample)
    return dict(samples=samples, hashes=hashes)


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Unexpected workloads")
    results = {}
    for cid, cap in LIMITS.items():
        rows = cases[cid]["samples"]
        require(
            rows.keys() == set(ARMS)
            and all(
                len(v) == 2 * len(ARMS)
                and all(type(row[k]) is int and row[k] > 0 for row in v for k in ("ns", "peak"))
                for v in rows.values()
            ),
            "Trial set drift",
        )
        times = {name: median(r["ns"] for r in v) for name, v in rows.items()}
        rss = {name: max(r["peak"] for r in v) for name, v in rows.items()}
        results[cid] = dict(
            median_ns=times,
            peak_bytes=rss,
            limit_percent=cap,
            overhead_percent={
                n: round(100 * (times["combined"] / times[n] - 1), 3) for n in REFERENCES
            },
            passed=all(
                times["combined"] * 100 <= (100 + cap) * times[n]
                and rss["combined"] <= rss[n] + 12 * 2**20
                for n in REFERENCES
            ),
        )
    return results


def active_result(active):
    rows = active["samples"]
    require(
        rows.keys() == set(ACTIVE)
        and all(
            len(v) == 2 * len(ACTIVE)
            and all(type(row[k]) is int and row[k] > 0 for k in ("ns", "peak") for row in v)
            for v in rows.values()
        ),
        "Active trial drift",
    )
    return {
        k: dict(median_ns=median(row["ns"] for row in v), peak_bytes=max(row["peak"] for row in v))
        for k, v in rows.items()
    }


def measure():
    require(os.environ.get("PYTHONHASHSEED") == "11", "Use seed 11")
    rows = {cid: collect(pair, opts, meta) for cid, pair, opts, meta in benchmark_scope.workloads()}
    pair, opts, capture = benchmark_arguments.benchmark_helper.active_input()
    active = collect(pair, opts, arms=ACTIVE, capture=capture)
    return dict(
        cases=rows,
        active=active,
        active_result=active_result(active),
        results=assess(rows),
        seed=11,
        system=platform.platform(),
        python=platform.python_version(),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        print(json.dumps(trial(json.load(sys.stdin))))
    else:
        print(json.dumps(measure(), sort_keys=True, indent=2))
