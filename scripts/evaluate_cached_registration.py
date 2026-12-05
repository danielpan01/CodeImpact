"""Replay the registration candidate against the original v9 measurements."""

import argparse
import json

from codeimpact.fresh_evaluate import (
    CACHED_REGISTRATION_TRANSITION,
    file_hash,
    fixture_marks_source_hash,
)
from codeimpact.github import import_data_tree
from codeimpact.real_evaluate import require
from scripts import evaluate_real_v9 as original
from scripts.evaluate_real_v8 import ROOT, evidence, metrics, read, safe_file
from scripts.frozen_v8.registration_analyzer import analyze
from scripts.review_real_v4 import draft_labels

RECEIPT = ROOT / "datasets/real-v9-successors/cached-registration-v1.json"
OUTPUT = ROOT / "reports/real-v9-cached-registration-v1-evaluation.json"


def measure(*, reverse=False):
    cases, settings = original.frozen_inputs(original.DIRECTORY)
    require(
        file_hash(original.DIRECTORY / "first-result.json") == original.FIRST, "V9 result drift"
    )
    baseline = read(original.DIRECTORY, "first-result.json")
    transition = ROOT / CACHED_REGISTRATION_TRANSITION
    for path, digest in json.loads(transition.read_bytes())["current_sources_sha256"].items():
        actual = file_hash(safe_file(ROOT, path))
        require(
            fixture_marks_source_hash(ROOT, path, actual) == digest,
            f"Registration source drift: {path}",
        )
    require(
        file_hash(ROOT / "scripts/frozen_v8/registration_analyzer.py")
        == json.loads(transition.read_bytes())["current_sources_sha256"][
            "src/codeimpact/analyzer.py"
        ],
        "Archived registration engine drift",
    )

    result = {}
    all_labels = {}
    all_ids = set()
    for cid in sorted(cases, reverse=reverse):
        case, prov, _ = cases[cid]
        if reverse:
            for snapshot in (case.request.base, case.request.head):
                snapshot.files = dict(reversed(list(snapshot.files.items())))
        trees = (import_data_tree(prov.base.tree), import_data_tree(prov.head.tree))
        measured = evidence(case, analyze(case.request, **settings, vendor_trees=trees))
        prior = baseline["cases"][cid]["evidence"]["merged"]
        # Includes every typed edge used, every score and the full stable graph digest.
        require(measured == prior, f"V9 registration report or evidence changed: {cid}")
        labels = {sid: label for sid, (label, _) in draft_labels(case).items()}
        ids = {r["symbol"] for r in measured["recommendations"]}
        result[cid] = {
            "added": [],
            "removed": [],
            "rerouted": [],
            "evidence": measured,
            "metrics": metrics(labels, ids),
        }
        all_labels.update({f"{cid}/{sid}": label for sid, label in labels.items()})
        all_ids.update(f"{cid}/{sid}" for sid in ids)
    return {
        "name": "cached-registration-v1",
        "predecessor_sha256": original.FIRST,
        "preservation_sha256": file_hash(transition),
        "label_status": baseline["review_status"],
        "cases": result,
        "overall": metrics(all_labels, all_ids),
    }


def replay(*, reverse=False):
    measured = measure(reverse=reverse)
    require(measured == json.loads(RECEIPT.read_bytes()), "Registration successor receipt drift")
    return measured


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for cid, case in result["cases"].items():
        print(cid, case["metrics"]["counts"], case["evidence"]["report_sha256"])
    print("overall", result["overall"]["counts"])
