"""Repeat the predecessor's balanced fresh-process trials with policy dispatch."""

import json
import os
import platform
import resource
import subprocess
import sys
from itertools import permutations
from statistics import median
from time import perf_counter_ns

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import async_dispatch, retry_policy

LIMITS = {"aioretry_policy": 25, "riprova_timeout": 20, "traitlets": 10}
ARMS = ("shipped", "previous", "candidate")


def trial():
    args = json.load(sys.stdin)
    request = AnalysisRequest.model_validate(args["request"])
    engine = analyzer
    if args["arm"] != "shipped":
        module = retry_policy if args["arm"] == "candidate" else async_dispatch
        engine = module.Experiment(args["metadata"], version=(3, 10))
    start = perf_counter_ns()
    report = engine.analyze(request, **args["opts"])
    elapsed = perf_counter_ns() - start
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    from scripts import evaluate_fixed_budget as budget

    if args["warmup"]:
        budget.validate_report(request, report, indexer=engine.build_index)
    print(
        json.dumps(
            dict(
                ns=elapsed,
                peak=rss * (1 if sys.platform == "darwin" else 1024),
                sha256=budget.stable_digest(report),
            )
        )
    )


def collect(request, opts, metadata=None):
    samples = {k: [] for k in ARMS}
    hashes = {}
    for i, order in enumerate([ARMS, *permutations(ARMS)]):
        for arm in order:
            raw = json.dumps(
                dict(
                    request=request.model_dump(mode="json"),
                    opts=opts,
                    arm=arm,
                    metadata=metadata,
                    warmup=i == 0,
                )
            )
            row = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.benchmark_retry_policy", "--trial"],
                    input=raw,
                    text=True,
                    timeout=120,
                )
            )
            digest = row.pop("sha256")
            require(hashes.setdefault(arm, digest) == digest, "Resource report drift")
            if i:
                samples[arm].append(row)
    return dict(samples=samples, hashes=hashes)


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Wrong benchmark cases")
    results = {}
    for key, cap in LIMITS.items():
        group = cases[key]["samples"]
        require(
            group.keys() == set(ARMS)
            and all(
                len(v) == 6 and all(r["ns"] > 0 and r["peak"] > 0 for r in v)
                for v in group.values()
            ),
            "Incomplete trials",
        )
        times = {k: median(r["ns"] for r in group[k]) for k in ARMS}
        peak = {k: max(r["peak"] for r in group[k]) for k in ARMS}
        results[key] = dict(
            median_ns=times,
            peak_bytes=peak,
            overhead_percent={
                k: round(100 * (times["candidate"] / times[k] - 1), 3) for k in ARMS[:2]
            },
            passed=all(
                times["candidate"] * 100 <= times[k] * (100 + cap)
                and peak["candidate"] <= peak[k] + 12 * 2**20
                for k in ARMS[:2]
            ),
        )
    return results


def measure():
    from scripts import cell_validation, dispatch_validation
    from scripts import evaluate_real_inherited_members as large

    opts = dispatch_validation.settings()
    cases = {}
    for study in (dispatch_validation, cell_validation):
        cid, _, pair, _, metadata = next(study.fresh(opts))
        cases[cid] = collect(pair, opts, metadata)
    cases["traitlets"] = collect(*large.inputs()[:2])
    return dict(
        seed=os.environ["PYTHONHASHSEED"],
        python=platform.python_version(),
        system=platform.platform(),
        cases=cases,
        results=assess(cases),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        trial()
    else:
        print(json.dumps(measure(), indent=2, sort_keys=True))
