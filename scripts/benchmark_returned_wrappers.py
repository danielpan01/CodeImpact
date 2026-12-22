"""Time the three arms in balanced groups of fresh processes."""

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
from scripts import formatter_exports, returned_wrappers

ENGINES = {"shipped": analyzer, "previous": formatter_exports, "candidate": returned_wrappers}
LIMITS = {"cachetools_locked": (25, 25), "humanize_private": (60, 10), "traitlets": (10, 10)}
REPEATS = 6


def trial():
    data = json.load(sys.stdin)
    request = AnalysisRequest.model_validate(data["request"])
    engine = ENGINES[data["arm"]]
    if engine is not analyzer:
        engine = engine.Experiment(data["metadata"])
    start = perf_counter_ns()
    report = engine.analyze(request, **data["settings"])
    elapsed = perf_counter_ns() - start
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    from scripts import evaluate_fixed_budget as budget

    if data["warmup"]:
        budget.validate_report(request, report, indexer=engine.build_index)
    print(
        json.dumps(
            dict(
                ns=elapsed,
                peak=peak * (1 if sys.platform == "darwin" else 1024),
                sha256=budget.stable_digest(report),
            )
        )
    )


def collect(pair, settings, metadata=None):
    samples = {k: [] for k in ENGINES}
    hashes = {}
    for n, order in enumerate([tuple(samples), *permutations(samples)]):
        for key in order:
            data = dict(
                request=pair.model_dump(mode="json"),
                settings=settings,
                arm=key,
                metadata=metadata,
                warmup=n == 0,
            )
            result = subprocess.run(
                [sys.executable, "-m", "scripts.benchmark_returned_wrappers", "--trial"],
                input=json.dumps(data),
                text=True,
                capture_output=True,
                check=True,
                timeout=120,
            )
            row = json.loads(result.stdout)
            digest = row.pop("sha256")
            require(hashes.setdefault(key, digest) == digest, "Resource report drift")
            if n:
                samples[key].append(row)
    return dict(
        samples=samples,
        hashes=hashes,
        sizes=[
            [len(v.files), sum(len(s.encode()) for s in v.files.values())]
            for v in (pair.base, pair.head)
        ],
    )


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Resource population drift")
    results = {}
    for name, limit in LIMITS.items():
        group = cases[name]
        require(
            (group["hashes"]["candidate"] != group["hashes"]["previous"])
            == (name == "cachetools_locked")
            and (group["hashes"]["previous"] != group["hashes"]["shipped"])
            == (name == "humanize_private"),
            "Unexpected resource case change",
        )
        times, peaks = [], []
        for key in ENGINES:
            rows = group["samples"][key]
            require(
                len(rows) == REPEATS and all(r["ns"] > 0 and r["peak"] > 0 for r in rows),
                "Missing resource trials",
            )
            times.append(median(r["ns"] for r in rows))
            peaks.append(max(r["peak"] for r in rows))
        results[name] = dict(
            median_ns=dict(zip(ENGINES, times, strict=True)),
            peak_bytes=dict(zip(ENGINES, peaks, strict=True)),
            overhead_percent={
                k: round(100 * (times[-1] / times[i] - 1), 3)
                for i, k in enumerate(("shipped", "previous"))
            },
            passed=all(
                times[-1] * 100 <= times[i] * (100 + cap) and peaks[-1] - peaks[i] <= 12 * 2**20
                for i, cap in enumerate(limit)
            ),
        )
    return results


def measure():
    from scripts import evaluate_real_inherited_members as large
    from scripts import formatter_validation, search_package_alias

    opts = search_package_alias.settings()
    small, _ = search_package_alias.boundary(opts)
    metadata = search_package_alias.budget.read(search_package_alias.DATA, "humanize_private.json")[
        "review_data"
    ]
    cid, _, cache, _, review = next(formatter_validation.fresh(opts))
    cases = {
        cid: collect(cache, opts, review),
        "humanize_private": collect(small, opts, metadata),
        "traitlets": collect(*large.inputs()[:2]),
    }
    return dict(
        system=platform.platform(),
        python=platform.python_version(),
        seed=os.environ.get("PYTHONHASHSEED"),
        cases=cases,
        results=assess(cases),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        trial()
    else:
        print(json.dumps(measure(), indent=2, sort_keys=True))
