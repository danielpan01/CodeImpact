"""Compare analyzer wall time and process peak RSS on four fixed offline inputs."""

import json
import os
import platform
import resource
import subprocess
import sys
from statistics import median
from time import perf_counter_ns

import psutil

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import annotation_candidate

REPEATS = 6
FREEZE = "edd4fe68ceb912d59e118f830c625a7f2643fa4cb635563e33fe6532f0c09d88"


def sample():
    # Use the same imports in each fresh process. Source crosses the boundary as JSON.
    data = json.load(sys.stdin)
    request = AnalysisRequest.model_validate(data["request"])
    engine = annotation_candidate if data["candidate"] else analyzer
    start = perf_counter_ns()
    report = engine.analyze(request, **data["settings"])
    elapsed = (perf_counter_ns() - start) / 1_000_000
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    from scripts import evaluate_fixed_budget as budget

    if data["warmup"]:
        budget.validate_report(request, report, indexer=engine.build_index)
    print(
        json.dumps(
            dict(
                ms=round(elapsed, 4),
                peak_bytes=peak * (1 if sys.platform == "darwin" else 1024),
                digest=budget.stable_digest(report),
            )
        )
    )


def inputs():
    from scripts import annotation_controls, annotation_webcolors
    from scripts import evaluate_evidence_priority as priority
    from scripts import evaluate_fixed_budget as budget
    from scripts import evaluate_real_inherited_members as traitlets
    from scripts.evaluate_data_read_ties import pinned

    freeze = pinned(budget.ROOT / "datasets/annotation-impact-v1", "freeze.json", FREEZE)
    for path, digest in freeze["inputs"].items():
        require(budget.file_hash(budget.safe_file(budget.ROOT, path)) == digest, path)
    full, settings, *_ = priority.inputs()
    name = "webcolors-annotations"
    base, head, _ = annotation_webcolors.views()[name]
    isolated = AnalysisRequest(label=name, base={"files": base}, head={"files": head})
    return freeze["baseline_sha256"], {
        "traitlets": traitlets.inputs()[:2],
        "webcolors-full": (full, settings),
        name: (isolated, settings),
        "control-validator": (annotation_controls.controls()["validator"][0], settings),
    }


def main():
    print(
        platform.platform(),
        platform.python_version(),
        os.cpu_count(),
        psutil.virtual_memory().total,
        os.environ.get("PYTHONHASHSEED"),
    )
    expected, cases = inputs()
    for name, (request, settings) in cases.items():
        sizes = [
            (len(s.files), sum(len(v.encode()) for v in s.files.values()))
            for s in (request.base, request.head)
        ]
        print(name, sizes, flush=True)
        results = {"baseline": [], "candidate": []}
        hashes = {"baseline": expected[name]}
        for i in range(REPEATS + 1):
            for key in results if i % 2 == 0 else reversed(results):
                data = dict(
                    request=request.model_dump(mode="json"),
                    settings=settings,
                    candidate=key == "candidate",
                    warmup=i == 0,
                )
                run = subprocess.run(
                    [sys.executable, "-m", "scripts.benchmark_annotation_impact", "--sample"],
                    input=json.dumps(data),
                    text=True,
                    capture_output=True,
                    check=True,
                    timeout=60,
                )
                row = json.loads(run.stdout)
                digest = row.pop("digest")
                require(hashes.setdefault(key, digest) == digest, f"{name}: {key} drift")
                if i:
                    results[key].append(row)
        if name in {"traitlets", "control-validator"}:
            require(hashes["baseline"] == hashes["candidate"], f"Unsupported change: {name}")
        for key, rows in results.items():
            print(key, hashes[key], rows, flush=True)
            print(
                "median ms",
                median(r["ms"] for r in rows),
                "max peak MiB",
                max(r["peak_bytes"] for r in rows) / 2**20,
                flush=True,
            )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sample"]:
        sample()
    else:
        main()
