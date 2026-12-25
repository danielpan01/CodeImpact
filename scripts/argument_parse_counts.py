"""Count repeated syntax inputs outside the timer. Never cache or return a target tree."""

import ast
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import benchmark_scope, profile_arguments
from scripts.benchmark_policy_transfer import budget


def count(fn):
    inputs = Counter()
    callers = Counter()

    def observe(frame, event, _):
        if event == "call" and frame.f_code is ast.parse.__code__:
            args = frame.f_locals
            source = args["source"]
            data = source.encode("utf-8") if isinstance(source, str) else source
            inputs[hashlib.sha256(data).digest()] += 1
            parent = frame.f_back.f_code
            callers[Path(parent.co_filename).stem + "." + parent.co_name] += 1

    previous = sys.getprofile()
    try:
        sys.setprofile(observe)
        result = fn()
    finally:
        sys.setprofile(previous)
    return result, dict(
        calls=inputs.total(),
        distinct_texts=len(inputs),
        repeated_texts=inputs.total() - len(inputs),
        callers=dict(callers),
    )


def run(name, arm):
    _, pair, opts, meta = next(w for w in benchmark_scope.workloads() if w[0] == name)
    engine = profile_arguments.instance(arm, meta)
    report, analysis = count(lambda: engine.analyze(pair, **opts))
    _, validation = count(
        (lambda: budget.validate_report(pair, report, indexer=engine.build_index))
        if arm == "shipped"
        else engine.validate
    )
    return dict(analysis=analysis, validation=validation, report=budget.stable_digest(report))


def diagnostics():
    path = Path(__file__).resolve().parents[1] / "datasets/argument-dispatch-v1/profile.json"
    profile = json.loads(path.read_bytes())
    result = {}
    for name in ("aioretry_policy", "riprova_timeout"):
        rows = result[name] = {}
        for arm in ("shipped", "exported", "combined"):
            row = rows[arm] = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.argument_parse_counts", name, arm],
                    timeout=300,
                )
            )
            reference = profile[name][arm]
            require(row["report"] == reference["report"], "Diagnostic report drift")
            for stage in ("analysis", "validation"):
                require(
                    row[stage]["calls"] == reference[stage]["ast.parse"]["calls"], "Parse drift"
                )
    return result


if __name__ == "__main__":
    data = run(*sys.argv[1:]) if len(sys.argv) > 1 else diagnostics()
    print(json.dumps(data, indent=2, sort_keys=True))
