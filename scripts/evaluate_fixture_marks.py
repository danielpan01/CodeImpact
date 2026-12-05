"""Replay fixture-mark evidence separately from recommendation outcomes on the frozen PDM slice."""

import argparse
import json

from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import (
    FIXTURE_MARKS_TRANSITION,
    file_hash,
    fixture_receivers_source_hash,
)
from codeimpact.real_evaluate import require
from scripts import evaluate_fixture_getters as frozen
from scripts.evaluate_real_v8 import ROOT, read, safe_file
from scripts.evaluate_schema_validation import stable_digest
from scripts.frozen_v8 import fixture_marks_analyzer, registration_analyzer

RECEIPT = ROOT / "datasets/fixture-getter-successors/fixture-marks-v1.json"
OUTPUT = ROOT / "reports/fixture-marks-v1-evaluation.json"


def verify_engine():
    transition = ROOT / FIXTURE_MARKS_TRANSITION
    for path, digest in json.loads(transition.read_bytes())["current_sources_sha256"].items():
        if path == "src/codeimpact/analyzer.py":
            actual = file_hash(ROOT / "scripts/frozen_v8/fixture_marks_analyzer.py")
        else:
            actual = fixture_receivers_source_hash(ROOT, path, file_hash(safe_file(ROOT, path)))
        require(actual == digest, f"Fixture-mark source drift: {path}")

    return transition


def measure(*, reverse=False):
    request, _, labels, freeze, trees = frozen.frozen_inputs(frozen.DIRECTORY)
    require(
        file_hash(frozen.DIRECTORY / "first-result.json") == frozen.FIRST, "PDM first result drift"
    )
    transition = verify_engine()

    if reverse:
        for side in (request.base, request.head):
            side.files = dict(reversed(list(side.files.items())))
    settings = freeze["settings"]
    previous = registration_analyzer.analyze(request, **settings, vendor_trees=trees)
    validate_report(request, previous, indexer=registration_analyzer.build_index)
    prior = read(frozen.DIRECTORY, "first-result.json")["methods"]["merged"]
    require(stable_digest(previous) == prior["report_sha256"], "Predecessor report drift")

    candidate = fixture_marks_analyzer.analyze(request, **settings, vendor_trees=trees)
    validate_report(request, candidate, indexer=fixture_marks_analyzer.build_index)
    old_edges = {e.id: e for e in previous.edges}
    current_edges = {e.id: e for e in candidate.edges}
    require(all(current_edges.get(eid) == e for eid, e in old_edges.items()), "Prior edge drift")
    new_edges = [e for e in candidate.edges if e.id not in old_edges]
    require(all(e.kind == "fixture" for e in new_edges), "Unexpected edge kind")
    by_id = {r.symbol: r for r in candidate.recommendations}
    earlier = {r.symbol: r for r in previous.recommendations}
    added = sorted(by_id.keys() - earlier.keys())
    removed = sorted(earlier.keys() - by_id.keys())
    changed = sorted(s for s in earlier.keys() & by_id.keys() if earlier[s] != by_id[s])
    # validate_report has independently verified the complete path and its
    # revisions for every recommendation, including those outside this slice.
    return {
        "name": "fixture-marks-v1",
        "predecessor_first_result_sha256": frozen.FIRST,
        "predecessor_report_sha256": prior["report_sha256"],
        "preservation_sha256": file_hash(transition),
        "candidate_report_sha256": stable_digest(candidate),
        "counts": {"nodes": len(candidate.nodes), "edges": len(candidate.edges)},
        "new_fixture_edges": [e.model_dump(mode="json") for e in new_edges],
        "outcomes": frozen.summarize(labels, set(by_id)),
        "recommendation_delta": {
            "added": added,
            "removed": removed,
            "changed_evidence_or_score": changed,
            "recovered_draft_affected": [
                s for s in added if s in labels and labels[s]["label"] == "affected"
            ],
            "new_witnesses": [by_id[s].model_dump(mode="json") for s in added + changed],
        },
    }


def replay(*, reverse=False):
    result = measure(reverse=reverse)
    require(
        result == json.loads(RECEIPT.read_bytes()),
        "Fixture-mark successor evidence or outcome drift",
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("New fixture edges:", len(result["new_fixture_edges"]))
    print("Recommendation delta:", result["recommendation_delta"])
    print("Slice:", result["outcomes"]["slice"]["counts"])
