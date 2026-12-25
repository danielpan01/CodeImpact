"""Fresh-process balanced analysis. Verification, JSON and file reads are outside the timer."""

import json
import os
import platform
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import http_dispatch, policy_transfer
from scripts.benchmark_policy_transfer import LIMITS, budget, peak, reference, settings
from scripts.impact_metrics import REFERENCES

ARMS = (*REFERENCES, "combined")


def trial(data):
    request = AnalysisRequest.model_validate(data["request"])
    name = data["arm"]
    meta = data["metadata"]
    if name == "combined":
        engine = http_dispatch.Experiment(meta)
    elif name == "transfer":
        engine = policy_transfer.Experiment(meta)
    else:
        engine = reference(name, meta)
    start = perf_counter_ns()
    report = engine.analyze(request, **data["opts"])
    ns = perf_counter_ns() - start
    rss = peak()
    if data["warmup"]:
        if name == "combined":
            engine.validate()
        else:
            budget.validate_report(request, report, indexer=engine.build_index)
    row = dict(ns=ns, peak=rss, report=budget.stable_digest(report))
    if name == "combined":
        row["experimental"] = canonical_hash(
            [engine.order, engine.setup, engine.response, engine.ledger]
        )
    return row


def collect(pair, opts, meta=None):
    samples = {n: [] for n in ARMS}
    hashes = {}
    rotations = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    for i, order in enumerate([ARMS, *rotations, *(r[::-1] for r in rotations)]):
        for name in order:
            cmd = [sys.executable, "-m", "scripts.benchmark_impact", "--trial"]
            body = dict(
                arm=name,
                warmup=i == 0,
                opts=opts,
                metadata=meta,
                request=pair.model_dump(mode="json"),
            )
            row = json.loads(
                subprocess.check_output(cmd, input=json.dumps(body), text=True, timeout=300)
            )
            sample = {k: row.pop(k) for k in ("ns", "peak")}
            require(hashes.setdefault(name, row) == row, "Unstable analysis")
            if i:
                samples[name].append(sample)
    return dict(hashes=hashes, samples=samples)


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Missing workload")
    result = {}
    for key, cap in LIMITS.items():
        runs = cases[key]["samples"]
        require(
            runs.keys() == set(ARMS)
            and all(
                len(v) == 2 * len(ARMS)
                and all(type(r[f]) is int and r[f] > 0 for r in v for f in ("ns", "peak"))
                for v in runs.values()
            ),
            "Invalid trial data",
        )
        times = {k: median(r["ns"] for r in v) for k, v in runs.items()}
        peaks = {k: max(r["peak"] for r in v) for k, v in runs.items()}
        result[key] = dict(
            limit_percent=cap,
            median_ns=times,
            peak_bytes=peaks,
            overhead_percent={
                k: round(100 * (times["combined"] / times[k] - 1), 3) for k in REFERENCES
            },
            passed=all(
                times["combined"] * 100 <= (100 + cap) * times[n]
                and peaks["combined"] <= peaks[n] + 12 * 2**20
                for n in REFERENCES
            ),
        )
    return result


def measure():
    from scripts import cell_validation, dispatch_validation
    from scripts import evaluate_real_inherited_members as large

    require(os.environ.get("PYTHONHASHSEED") == "11", "Use PYTHONHASHSEED=11")
    opts, _ = settings()
    cases = {}
    for source in (dispatch_validation, cell_validation):
        cid, _, pair, _, meta = next(source.fresh(opts))
        cases[cid] = collect(pair, opts, meta)
    cases["traitlets"] = collect(*large.inputs()[:2])
    return dict(
        cases=cases,
        results=assess(cases),
        seed=11,
        system=platform.platform(),
        python=platform.python_version(),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        print(json.dumps(trial(json.load(sys.stdin))))
    else:
        print(json.dumps(measure(), sort_keys=True, indent=2))
