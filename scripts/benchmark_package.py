"""First-process timing protocol extended to include the vetoed scope reference."""

import json
import os
import platform
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_scope, package_engine
from scripts.benchmark_policy_transfer import LIMITS, budget, peak
from scripts.package_metrics import REFERENCES

ARMS = (*REFERENCES, "combined")


def signature(run):
    return dict(
        report=budget.stable_digest(run.report),
        parent=benchmark_scope.signature(run.parent),
        proofs=canonical_hash([run.orders, run.public, run.registry, run.formatter, run.added]),
    )


def trial(data):
    if data["arm"] != "combined":
        if data["arm"] == "scope":
            data = data | dict(arm="combined")
        return benchmark_scope.trial(data)
    pair = AnalysisRequest.model_validate(data["request"])
    engine = package_engine.Experiment(data["metadata"], cold=True)
    start = perf_counter_ns()
    engine.analyze(pair, **data["opts"])
    elapsed = perf_counter_ns() - start
    rss = peak()
    if data["warmup"]:
        engine.validate()
    return dict(ns=elapsed, peak=rss, **signature(engine))


def collect(pair, opts, metadata=None):
    samples = {k: [] for k in ARMS}
    hashes = {}
    rotations = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    for n, order in enumerate([ARMS, *rotations, *(r[::-1] for r in rotations)]):
        for name in order:
            data = dict(
                arm=name,
                opts=opts,
                request=pair.model_dump(mode="json"),
                metadata=metadata,
                warmup=n == 0,
            )
            result = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.benchmark_package", "--trial"],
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


def measure():
    require(os.environ.get("PYTHONHASHSEED") == "11", "Use seed 11")
    rows = {cid: collect(pair, opts, meta) for cid, pair, opts, meta in benchmark_scope.workloads()}
    return dict(
        cases=rows,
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
