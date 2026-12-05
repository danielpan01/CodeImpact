"""Replay the descriptor audit against all four v8 reports and the Identify receipt."""

import argparse
import json

from codeimpact.fresh_evaluate import (
    DESCRIPTOR_FIXTURE_TRANSITION,
    cached_registration_source_hash,
    file_hash,
)
from codeimpact.real_evaluate import require
from scripts import evaluate_filename_dispatch as previous
from scripts import evaluate_real_v8 as v8

RECEIPT = v8.ROOT / "datasets/real-v8-successors/descriptor-fixtures-v1.json"
OUTPUT = v8.ROOT / "reports/real-v8-descriptor-fixtures-v1-evaluation.json"


def measure(*, reverse=False):
    transition = v8.safe_file(v8.ROOT, str(DESCRIPTOR_FIXTURE_TRANSITION))
    for path, digest in json.loads(transition.read_bytes())["current_sources_sha256"].items():
        actual = file_hash(v8.safe_file(v8.ROOT, path))
        require(
            cached_registration_source_hash(v8.ROOT, path, actual) == digest,
            f"Descriptor source drift: {path}",
        )
    require(
        file_hash(v8.ROOT / "scripts/frozen_v8/descriptor_analyzer.py")
        == json.loads(transition.read_bytes())["current_sources_sha256"][
            "src/codeimpact/analyzer.py"
        ],
        "Archived descriptor engine drift",
    )
    baseline = json.loads(previous.RECEIPT.read_bytes())
    current = previous.measure(reverse=reverse, descriptor_fixtures=True)
    # That measurement validates every path and the complete stable report digest.
    require(current == baseline, "Descriptor audit changed a frozen v8 outcome or path")
    return {
        "name": "descriptor-fixtures-v1",
        "predecessor_sha256": file_hash(previous.RECEIPT),
        "preservation_sha256": file_hash(transition),
        "label_status": current["label_status"],
        "cases": {
            key: {
                "report_sha256": case["after_sha256"],
                "counts": case["metrics"]["counts"],
                "added": [],
                "removed": [],
                "rerouted": [],
            }
            for key, case in current["cases"].items()
        },
        "overall": current["overall"]["counts"],
    }


def replay(*, reverse=False):
    result = measure(reverse=reverse)
    require(result == json.loads(RECEIPT.read_bytes()), "Descriptor fixture receipt drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for case, record in result["cases"].items():
        print(case, record["counts"], "unchanged report", record["report_sha256"])
    print("overall", result["overall"])
