"""Replay a source-selected change with two frozen engines at fixed test budgets."""

import argparse
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.evaluate_real_fresh_method import ranked
from scripts.frozen_v8 import fresh_method_analyzer
from scripts.frozen_v8 import joined_sql_analyzer as analyzer

DATA = budget.ROOT / "datasets/heldout-ranking-v1"
FREEZE = "0c6f96d3fc7ee4ad19aacd2e5784d22b80e6bb0f5ec70403c52d2377e4849f77"
ENGINES = {"predecessor": fresh_method_analyzer, "merged": analyzer}
PRODUCTION = "shortuuid/main.py"


def check_capture(case, review, ledger, license_text):
    pairs = ledger["pairs"]
    require(
        0 < len(pairs) <= ledger["budget_per_repository"]
        and pairs[0]["head"] == ledger["start"]
        and all(a["base"] == b["head"] for a, b in zip(pairs, pairs[1:], strict=False))
        and [p for p in pairs if p["selected"]] == [pairs[-1]]
        and all(p["reason"].strip() for p in pairs)
        and case["repository"] == ledger["screened"] == ledger["repositories"][0],
        "Search ledger drift",
    )
    records = review["records"]
    require(
        not review["unreviewed"]
        and len(records) == pairs[-1]["unchanged_definitions"]
        and all(not r["direct_edit"] for r in records.values())
        and case["discovery"]["base"] == case["discovery"]["head"],
        "Expected a fully labeled unchanged universe",
    )
    ranges = review["ranges"]
    for record in records.values():
        require(record["trace"] and set(record["trace"]) <= ranges.keys(), "Missing trace")
    inventories = {}
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        files = case["inputs"][side]["files"]
        require(receipt["commit"]["sha"] == pairs[-1][side], "Selected revision drift")
        require(receipt["license"]["text"] == license_text, "License drift")
        blobs = {
            r["path"]: (r["mode"], r["sha"]) for r in receipt["tree"]["tree"] if r["type"] == "blob"
        }
        require(
            set(blobs) == files.keys() | case["review_data"][side].keys() | {"COPYING"},
            "Incomplete capture",
        )
        inventories[side] = blobs
        for ref in ranges.values():
            start, end = ref[side]
            require(1 <= start <= end <= len(files[ref["path"]].splitlines()), "Invalid range")
    before, after = inventories["base"], inventories["head"]
    changes = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    require(changes == pairs[-1]["changed_paths"], "Companion edits drift")


def verified_inputs(directory, *, reverse):
    require(budget.file_hash(budget.safe_file(directory, "freeze.json")) == FREEZE, "Freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for root, hashes in ((directory, freeze["inputs"]), (budget.ROOT, freeze["runtime_sha256"])):
        for path, digest in hashes.items():
            require(budget.file_hash(budget.safe_file(root, path)) == digest, f"Drift: {path}")
    for name, module in ENGINES.items():
        pin = freeze["engines"][name]
        # The archived entry is byte-identical to the original merged analyzer.
        path = "scripts/frozen_v8/joined_sql_analyzer.py" if name == "merged" else pin["entry"]
        entry = budget.safe_file(budget.ROOT, path)
        require(
            Path(module.__file__).resolve() == entry and budget.file_hash(entry) == pin["sha256"],
            f"Engine drift: {name}",
        )
    case = budget.read(directory, "case.json")
    review = budget.read(directory, "labels.json")
    request, trees = budget.validate_inputs(case, review["records"], freeze["settings"])
    check_capture(
        case, review, budget.read(directory, "search.json"), (directory / "COPYING").read_text()
    )
    if reverse:
        for snapshot in (request.base, request.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    labels = {sid: row["label"] for sid, row in review["records"].items()}
    return freeze, request, trees, labels


def measure(directory=DATA, *, reverse=False):
    freeze, request, trees, labels = verified_inputs(directory, reverse=reverse)
    # Only non-Python files accompany the production change. Construct the
    # projection from the base and check that no import-tree signal differs.
    projection = request.model_copy(deep=True)
    projection.head.files = request.base.files | {PRODUCTION: request.head.files[PRODUCTION]}
    require(
        projection == request and trees == (None, None) and request.base != request.head,
        "Expected identical supported inputs for production-only and full",
    )
    result = {
        "freeze_sha256": FREEZE,
        "unchanged_and_whole_head": sorted(labels),
        "uncertain": sorted(sid for sid, label in labels.items() if label == "uncertain"),
        "unreviewed": [],
        "engines": {},
    }
    for name, engine in ENGINES.items():
        full = ranked(request, engine, freeze["settings"], trees, labels)
        isolated = ranked(projection, engine, freeze["settings"], trees, labels)
        require(full == isolated, "Production-only evidence or ranking drift")
        # Share one set of identical picks, misses and witnesses across scopes.
        result["engines"][name] = {
            "revision": freeze["engines"][name]["revision"],
            "production_only_sha256": isolated["report_sha256"],
            "full": full,
        }
    return result


FIRST = "1430a22d91cdbf50ae194595c5441109d4a9269dc3bb8d128993e0aa259f791b"


def replay(directory=DATA, *, reverse=False):
    receipt = budget.safe_file(directory, "first-result.json")
    require(budget.file_hash(receipt) == FIRST, "First result drift")
    result = measure(directory, reverse=reverse)
    require(result == budget.read(directory, receipt.name), "Held-out ranking drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true", help="Reverse snapshot file order")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/heldout-ranking-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("Full and production-only agree. All unchanged tests have source drafts.")
    for name, engine in result["engines"].items():
        for k in budget.BUDGETS:
            row = engine["full"]["budgets"][str(k)]["combined"]
            print(name, f"K={k}", "picks", row["picks"], "missed", row["missed_affected"])
    print(output)


if __name__ == "__main__":
    main()
