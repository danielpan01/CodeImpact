"""First-process timing protocol extended to include the frozen HTTP arm."""

import json
import os
import platform
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_impact, http_dispatch, scope_engine
from scripts.benchmark_policy_transfer import LIMITS, budget, peak, settings
from scripts.scope_metrics import REFERENCES

ARMS = (*REFERENCES, "combined")


def signature(run):
    parent = run.parent if isinstance(run, scope_engine.Experiment) else run
    row = dict(
        report=budget.stable_digest(run.report),
        http=canonical_hash([parent.order, parent.setup, parent.response, parent.ledger]),
    )
    if run is not parent:
        row["scope"] = canonical_hash([run.orders, run.ledger])
    return row


def trial(data):
    if data["arm"] not in {"http", "combined"}:
        return benchmark_impact.trial(data)
    pair = AnalysisRequest.model_validate(data["request"])
    cls = scope_engine.Experiment if data["arm"] == "combined" else http_dispatch.Experiment
    engine = cls(data["metadata"])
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
                    [sys.executable, "-m", "scripts.benchmark_scope", "--trial"],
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


def workloads():
    from scripts import cell_validation, dispatch_validation
    from scripts import evaluate_real_inherited_members as large

    opts, _ = settings()
    for source in (dispatch_validation, cell_validation):
        cid, _, pair, _, meta = next(source.fresh(opts))
        yield cid, pair, opts, meta
    yield "traitlets", *large.inputs()[:2], None


def measure():
    require(os.environ.get("PYTHONHASHSEED") == "11", "Use seed 11")
    rows = {cid: collect(pair, opts, meta) for cid, pair, opts, meta in workloads()}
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
