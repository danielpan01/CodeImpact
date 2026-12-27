"""Uncached 14-arm trial, in the receiver study's clock and RSS units."""

import json
import os
import platform
import subprocess
import sys
from statistics import pvariance
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_lifecycle_flow as prior
from scripts import benchmark_scope, saferunner_engine
from scripts.benchmark_policy_transfer import LIMITS, peak
from scripts.saferunner_metrics import REFERENCES
from scripts.saferunner_signature import signature

ARMS = (*REFERENCES, "combined")


def trial(data):
    if data["arm"] != "combined":
        if data["arm"] == "lifecycle":
            data = data | dict(arm="combined")
        result = prior.trial(data)
    else:
        pair = AnalysisRequest.model_validate(data["request"])
        engine = saferunner_engine.Experiment(data["metadata"], cold=True)
        start = perf_counter_ns()
        engine.analyze(pair, **data["opts"])
        elapsed = perf_counter_ns() - start
        rss = peak()
        if data["warmup"]:
            engine.validate()
        result = dict(ns=elapsed, peak=rss, **signature(engine))
    return result | dict(pid=os.getpid())


def schedule():
    forward = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    return [ARMS, *forward, *(row[::-1] for row in forward)]


def collect(pair, opts, metadata):
    hashes = {}
    samples = {k: [] for k in ARMS}
    warmup = {}
    request = pair.model_dump(mode="json")
    for i, rotation in enumerate(schedule()):
        for position, name in enumerate(rotation):
            data = dict(arm=name, metadata=metadata, request=request, opts=opts, warmup=i == 0)
            result = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.benchmark_safe_runner", "--trial"],
                    input=json.dumps(data),
                    text=True,
                    timeout=300,
                )
            )
            sample = {k: result.pop(k) for k in ("ns", "peak", "pid")}
            sample.update(rotation=i, position=position)
            require(hashes.setdefault(name, result) == result, "Unstable measurement")
            if i:
                samples[name].append(sample)
            else:
                warmup[name] = sample
        print("rotation", i, "of 28", file=sys.stderr, flush=True)
    return dict(samples=samples, hashes=hashes, warmup=warmup, input_sha256=canonical_hash(request))


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Unexpected workloads")
    results = {}
    for cid, cap in LIMITS.items():
        case = cases[cid]
        raw = case["samples"]
        require(
            all(set(case[k]) == set(ARMS) for k in ("samples", "warmup", "hashes")), "Missing arm"
        )
        processes = set()
        for arm, series in raw.items():
            require(len(series) == 2 * len(ARMS), "Incomplete trial")
            for i, (sample, rotation) in enumerate(
                zip([case["warmup"][arm], *series], schedule(), strict=True)
            ):
                require(
                    sample["rotation"] == i
                    and sample["position"] == rotation.index(arm)
                    and all(type(sample[k]) is int and sample[k] > 0 for k in ("ns", "peak", "pid"))
                    and sample["pid"] not in processes,
                    "Invalid process or rotation",
                )
                processes.add(sample["pid"])
        times = {n: prior.stats([v["ns"] for v in rows]) for n, rows in raw.items()}
        med = {n: t["median"] for n, t in times.items()}
        rss = {n: max(r["peak"] for r in rows) for n, rows in raw.items()}
        checks = {
            n: dict(
                time=med["combined"] * 100 <= (100 + cap) * med[n],
                memory=rss["combined"] <= rss[n] + 12 * 2**20,
            )
            for n in REFERENCES
        }
        results[cid] = dict(
            limit_percent=cap,
            median_ns=med,
            variance_ns2={n: pvariance([v["ns"] for v in rows]) for n, rows in raw.items()},
            p95_ns={n: t["p95"] for n, t in times.items()},
            peak_bytes=rss,
            overhead_percent={
                n: round(100 * (med["combined"] / med[n] - 1), 3) for n in REFERENCES
            },
            delta_bytes={n: rss["combined"] - rss[n] for n in REFERENCES},
            checks=checks,
            passed=all(all(row.values()) for row in checks.values()),
        )
    return results


def measure():
    require(
        os.environ.get("PYTHONHASHSEED") == "11" and sys.version_info[:2] == (3, 12),
        "Use Python 3.12 and seed 11",
    )
    cases = {}
    start = perf_counter_ns()
    for cid, pair, opts, metadata in benchmark_scope.workloads():
        print(cid, file=sys.stderr, flush=True)
        cases[cid] = collect(pair, opts, metadata)
    return dict(
        cases=cases,
        seed=11,
        system=platform.platform(),
        python=platform.python_version(),
        cpu_count=os.cpu_count(),
        arms=list(ARMS),
        results=assess(cases),
        wall_ns=perf_counter_ns() - start,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        print(json.dumps(trial(json.load(sys.stdin))))
    elif len(sys.argv) == 2:
        # Reserve the path before the first warm-up, never overwrite a trial.
        with open(sys.argv[1], "x") as stream:
            json.dump(measure(), stream, sort_keys=True, separators=(",", ":"))
            stream.write("\n")
    else:
        raise SystemExit("Pass a new output path")
