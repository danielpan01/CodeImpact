"""Replay literal parser inputs against separately frozen production and test edits."""

import argparse
import base64
import json

from codeimpact.fresh_evaluate import fixture_stream_source_hash
from scripts import evaluate_branch_ranking as branch
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import fixture_stream_analyzer

DATA = budget.ROOT / "datasets/literal-parser-ranking-v1"
FREEZE = "f47f5b4dc0116dada192e3f6a17a9a311e12eb01b335eba001abe1f8c508834b"
FIRST = "d755f0e66ef3ee5a4b9b9a30a0f050011d69e9fccccfc25fca6cd72b0bf4675f"


def verified_freeze(directory):
    budget.require(budget.file_hash(directory / "freeze.json") == FREEZE, "Input freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for root, hashes in ((directory, freeze["inputs"]), (budget.ROOT, freeze["engine_sha256"])):
        for path, expected in hashes.items():
            actual = budget.file_hash(budget.safe_file(root, path))
            if root == budget.ROOT:
                actual = fixture_stream_source_hash(root, path, actual)
                if path == "src/codeimpact/analyzer.py":
                    budget.require(
                        budget.file_hash(root / "scripts/frozen_v8/fixture_stream_analyzer.py")
                        == expected,
                        "Archived analyzer drift",
                    )
            budget.require(actual == expected, f"Drift: {path}")
    return freeze


def projections(request, spec):
    """Splice only the recorded line ranges. Together they must reconstruct the real edit."""
    prod, test = spec["production"], spec["companion"]
    base, head = request.base.files, request.head.files
    budget.require(base.keys() == head.keys(), "Unsupported file addition or deletion")
    budget.require({p for p in base if base[p] != head[p]} == {prod, test}, "Unexpected edits")
    old, new = base[prod].splitlines(keepends=True), head[prod].splitlines(keepends=True)
    yield "full", request
    reconstructed = []
    previous = 0
    for name, op in sorted(spec["operations"].items(), key=lambda item: item[1]["base"][0]):
        start, end = op["base"]
        first, last = op["head"]
        budget.require(
            previous < start <= end <= len(old) and 1 <= first <= last <= len(new), "Invalid hunk"
        )
        replacement = new[first - 1 : last]
        budget.require(old[start - 1 : end] != replacement, "Unchanged hunk")
        reconstructed.extend(old[previous : start - 1] + replacement)
        previous = end
        subset = request.model_copy(deep=True)
        subset.head.files = base | {prod: "".join(old[: start - 1] + replacement + old[end:])}
        yield name, subset
    budget.require(
        reconstructed + old[previous:] == new, "Production hunks do not reconstruct head"
    )
    subset = request.model_copy(deep=True)
    subset.head.files = base | {test: head[test]}
    yield "companion", subset


def labels_for(records, spec):
    names = {*spec["operations"], "companion"}
    for sid, row in records.items():
        values = set(row["operations"].values())
        budget.require(
            row["operations"].keys() == names
            and values <= {"affected", "unaffected", "uncertain"}
            and bool(row["companion_rationale"].strip()),
            f"Invalid operation labels: {sid}",
        )
        combined = next(
            label for label in ("affected", "uncertain", "unaffected") if label in values
        )
        budget.require(row["label"] == combined, f"Full label disagrees with operations: {sid}")
    unchanged = {sid: row for sid, row in records.items() if not row["direct_edit"]}
    labels = {
        name: {sid: row["operations"][name] for sid, row in unchanged.items()} for name in names
    }
    for name in spec["operations"]:
        budget.require(
            {"affected", "unaffected"} <= set(labels[name].values()),
            f"Missing positive/bypass: {name}",
        )
    labels["full"] = {sid: row["label"] for sid, row in unchanged.items()}
    return labels


def measure(directory=DATA, *, reverse=False, engine=fixture_stream_analyzer.analyze):
    freeze = verified_freeze(directory)
    result = {"freeze_sha256": FREEZE, "cases": {}}
    for key, spec in budget.read(directory, "operations.json").items():
        case = budget.read(directory, key + ".json")
        records = budget.read(directory, key + "-labels.json")
        request, trees = budget.validate_inputs(case, records, freeze["settings"])
        # The synthetic projections share the pinned paths. Neither tree has vendor metadata.
        budget.require(trees == (None, None), "Projection requires separate vendor-tree evidence")
        for side, blobs in case["review_blobs"].items():
            paths = {e["path"]: e for e in case["revisions"][side]["receipt"]["tree"]["tree"]}
            for path, encoded in blobs.items():
                raw = base64.b64decode(encoded, validate=True)
                budget.require(budget.blob_hash(raw) == paths[path]["sha"], "Review blob drift")
        labels = labels_for(records, spec)
        scopes = {}
        if reverse:
            for snapshot in (request.base, request.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        for name, projected in projections(request, spec):
            evidence = branch.evidence(projected, engine, freeze["settings"], trees)
            witnesses = evidence["witnesses"]
            ranked = {sid: row for sid, row in witnesses.items() if sid in labels[name]}
            scopes[name] = evidence | {
                "unchanged_labels": labels[name],
                "direct_edits": sorted(witnesses.keys() - ranked.keys()),
                "budgets": budget.rank_case(labels[name], ranked),
            }
        result["cases"][key] = scopes
    return result


def replay(directory=DATA, *, reverse=False):
    budget.require(
        budget.file_hash(directory / "first-result.json") == FIRST, "First measurement drift"
    )
    actual = measure(directory, reverse=reverse)
    budget.require(actual == budget.read(directory, "first-result.json"), "Literal ranking drift")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/literal-parser-ranking-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for case, scopes in result["cases"].items():
        for name, profile in scopes.items():
            first = profile["budgets"]["1"]["combined"]
            print(case, name, "K=1", first["picks"], "recall", first["recall"])
    print(output)
