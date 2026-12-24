"""Uncached analysis trials and a separate paired measurement of reference reuse."""

import json
import os
import platform
import resource
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.benchmark_retry_policy import LIMITS
from scripts.transfer_reference import (
    REFERENCES,
    References,
    reference,
    settings,
    stable_bytes,
)

ARMS = (*REFERENCES, "successor")
REPEATED = (
    "backoff_giveup",
    "backoff_limits",
    "riprova_timeout",
    "aioretry_policy",
    "humanize_private",
    "cachetools_locked",
)


def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def trial(args):
    from scripts import policy_transfer

    request = AnalysisRequest.model_validate(args["request"])
    arm = args["arm"]
    metadata = args["metadata"]
    engine = (
        policy_transfer.Experiment(metadata) if arm == "successor" else reference(arm, metadata)
    )
    start = perf_counter_ns()
    report = engine.analyze(request, **args["opts"])
    elapsed = perf_counter_ns() - start
    rss = peak()
    if args["warmup"]:
        budget.validate_report(request, report, indexer=engine.build_index)
    return dict(ns=elapsed, peak=rss, sha256=budget.stable_digest(report))


def process(mode, data):
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_policy_transfer", mode],
            input=json.dumps(data),
            text=True,
            timeout=300,
        )
    )


def collect(request, opts, metadata=None):
    samples = {k: [] for k in ARMS}
    hashes = {}
    rotations = [ARMS[n:] + ARMS[:n] for n in range(len(ARMS))]
    for i, order in enumerate([ARMS, *rotations, *(r[::-1] for r in rotations)]):
        for arm in order:
            row = process(
                "--trial",
                dict(
                    request=request.model_dump(mode="json"),
                    opts=opts,
                    arm=arm,
                    metadata=metadata,
                    warmup=i == 0,
                ),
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
                len(v) == 8 and all(r["ns"] > 0 and r["peak"] > 0 for r in v)
                for v in group.values()
            ),
            "Incomplete trials",
        )
        times = {k: median(r["ns"] for r in group[k]) for k in ARMS}
        rss = {k: max(r["peak"] for r in group[k]) for k in ARMS}
        results[key] = dict(
            median_ns=times,
            peak_bytes=rss,
            overhead_percent={
                k: round(100 * (times["successor"] / times[k] - 1), 3) for k in REFERENCES
            },
            passed=all(
                times["successor"] * 100 <= times[k] * (100 + cap)
                and rss["successor"] <= rss[k] + 12 * 2**20
                for k in REFERENCES
            ),
        )
    return results


def measure():
    from scripts import cell_validation, dispatch_validation
    from scripts import evaluate_real_inherited_members as large

    opts, _ = settings()
    cases = {}
    for study in (dispatch_validation, cell_validation):
        cid, _, pair, _, metadata = next(study.fresh(opts))
        cases[cid] = collect(pair, opts, metadata)
    cases["traitlets"] = collect(*large.inputs()[:2])
    return dict(cases=cases, results=assess(cases))


def repeated(args):
    opts, implementation = settings()
    hashes = {}
    total = 0
    for key, (request, metadata) in args["sources"].items():
        pair = AnalysisRequest.model_validate(request)
        start = perf_counter_ns()
        refs = References(reuse=args["reuse"])
        hashes[key] = {}
        for arm in REFERENCES:
            _, report, result = refs.get(arm, pair, opts, metadata, implementation)
            original = stable_bytes(report)
            _, other, second = refs.get(arm, pair, opts, metadata, implementation)
            require(stable_bytes(other) == original and result == second, "Reference drift")
            hashes[key][arm] = result["report_sha256"]
        del refs, report, other, result, second
        total += perf_counter_ns() - start
    return dict(ns=total, peak=peak(), hashes=hashes, reuse=args["reuse"])


def paired():
    from scripts import policy_validation

    sources = {
        cid: (pair.model_dump(mode="json"), meta)
        for cid, _, pair, _, meta in policy_validation.inputs(settings()[0])
        if cid in REPEATED
    }
    require(set(sources) == set(REPEATED), "Missing repetition case")
    rows = [
        process("--repeated", dict(sources=sources, reuse=k)) for k in (False, True, True, False)
    ]
    hashes = rows[0]["hashes"]
    require(all(r.pop("hashes") == hashes for r in rows), "Reference drift")
    return dict(trials=rows, hashes=hashes)


if __name__ == "__main__":
    if sys.argv[1:] in (["--trial"], ["--repeated"]):
        print(json.dumps((trial if sys.argv[1] == "--trial" else repeated)(json.load(sys.stdin))))
    else:
        print(
            json.dumps(
                dict(
                    seed=os.environ["PYTHONHASHSEED"],
                    python=platform.python_version(),
                    system=platform.platform(),
                    **(paired() if sys.argv[1:] == ["--reuse"] else measure()),
                ),
                indent=2,
                sort_keys=True,
            )
        )
