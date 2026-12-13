"""Replay an isolated pytest registration with the same expanded draft labels on both engines."""

import argparse
import ast
import json

from codeimpact.fresh_evaluate import split_registration_source_hash
from scripts import evaluate_lexer_rule as previous
from scripts.frozen_v8 import split_registration_analyzer as analyzer

budget = previous.budget
original = previous.original
DATA = budget.ROOT / "datasets/split-registration-v1"
TRANSITION = budget.ROOT / "benchmarks/split-registration-v1-preservation.json"
ENGINE = "35cff55d912ba6a2d0b2066954cd89cc5e4ad3f1bf5f428c18f8c651a5530ca7"
FREEZE = "86f7c7f000d074cda651f2b38db75ef69182993b0bd98c1828c8e692c5648c8a"
FIRST = "dd74c2a4ea405d00ab7b384ab1281515a1860e4eec7474456433837fdc2b5792"
TEST = original.PARTS["companion_only"]
ADDITION = TEST + "::test_split_go"
VIEWS = ("all_head_budgets", "reviewed_unchanged_budgets")


def review():
    budget.require(budget.file_hash(DATA / "freeze.json") == FREEZE, "Registration freeze drift")
    freeze = budget.read(DATA, "freeze.json")
    for key, path in (
        ("case_sha256", original.DATA / "case.json"),
        ("previous_labels_sha256", original.DATA / "review.json"),
        ("previous_result_sha256", previous.DATA / "successor.json"),
        ("review_sha256", DATA / "review.json"),
    ):
        budget.require(budget.file_hash(path) == freeze[key], f"Registration input drift: {path}")
    overlay = budget.read(DATA, "review.json")
    records = overlay["records"]
    prior = budget.read(original.DATA, "review.json")["records"]
    budget.require(
        len(records) == 20
        and not records.keys() & prior.keys()
        and overlay["status"] == "source drafts"
        and overlay["independent_review"] == "pending",
        "Registration review drift",
    )
    case = budget.read(original.DATA, "case.json")
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        files = case["inputs"][side]["files"]
        blobs = {r["path"]: r["sha"] for r in receipt["tree"]["tree"] if r["type"] == "blob"}
        budget.require(freeze["revisions"][side] == receipt["commit"]["sha"], "Revision drift")
        for path, spans in overlay["ranges"].items():
            for start, end in spans.get("both", []) + spans.get(side, []):
                budget.require(1 <= start <= end <= len(files[path].splitlines()), f"Range: {path}")
        tree = ast.parse(files[TEST])
        for sid, row in records.items():
            path, name = sid.split("::")
            span = budget.definition_lines(tree, name)
            budget.require(
                path == TEST and span and list(span) == row["spans"][side], f"Span drift: {sid}"
            )
            calls = sorted(
                (node.lineno, node.func.attr)
                for node in ast.walk(tree)
                if isinstance(node, ast.Call)
                and span[0] <= node.lineno <= span[1]
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "sqlparse"
            )
            budget.require(
                calls == [(line, row["entry"]) for line in row["calls"]], f"Calls: {sid}"
            )
            for fixture, sha in row["fixture_blobs"].items():
                budget.require(
                    blobs.get(fixture) == sha and fixture not in files, f"Blob: {fixture}"
                )
    return records


def rerate(row, records, scope):
    """Recompute only the budget views. Neither engine receives labels."""
    budget.require(records.keys() <= set(row["unreviewed_ids"]), "Review universe drift")
    labels = row["labels"] | {sid: r[scope] for sid, r in records.items()}
    unchanged = {sid: label for sid, label in labels.items() if sid != ADDITION}
    witnesses = row["witnesses"]
    return row | {
        "labels": labels,
        "unreviewed_ids": sorted(set(row["unreviewed_ids"]) - records.keys()),
        "all_head_budgets": original.budget_picks(witnesses, labels),
        "reviewed_unchanged_budgets": original.budget_picks(
            {sid: r for sid, r in witnesses.items() if sid in unchanged}, unchanged
        ),
    }


def compare(scope, before, after, records):
    delta = previous.previous.outer.delta(before, after)
    old = before["witnesses"]
    new = after["witnesses"]
    budget.require(
        before["labels"] == after["labels"]
        and before["unreviewed_ids"] == after["unreviewed_ids"]
        and not delta["added"]
        and before["source_trace"] == after["source_trace"],
        "Selection or review drift",
    )
    if scope == "upstream_full":
        neighbors = {
            sid
            for sid, w in old.items()
            if w["score"] == 50
            and w["evidence_path"] == [sid, TEST + "::<module>"]
            and w["path_revision"] == "both"
        }
        budget.require(
            not delta["removed"]
            and neighbors == records.keys() == delta["changed_witnesses"].keys()
            and all(
                new[sid]["path_revision"] == "both"
                and new[sid]["evidence_path"][1] == "sqlparse/__init__.py::" + records[sid]["entry"]
                and new[sid]["evidence_path"][-1] == original.PARTS["splitter_only"] + "::<module>"
                for sid in neighbors
            ),
            "Independent production witness drift",
        )
    elif scope == "companion_only":
        budget.require(
            set(new) == {ADDITION}
            and new[ADDITION] == old[ADDITION]
            and new[ADDITION]["evidence_path"] == [ADDITION]
            and len(delta["removed"]) == 23
            and all(after["labels"][sid] == "unaffected" for sid in delta["removed"]),
            "Companion isolation drift",
        )
    else:
        budget.require(before == after, "Isolated production drift")
    return delta | {
        "labels": after["labels"],
        "unreviewed_ids": after["unreviewed_ids"],
        "before": {view: before[view] for view in VIEWS},
        "reviewed_ranks": {
            "before": previous.previous.ranks(before, before["labels"]),
            "after": previous.previous.ranks(after, after["labels"]),
        },
        "selected": {"before": len(old), "after": len(new)},
        "removed_witnesses": {sid: old[sid] for sid in delta["removed"]},
        "unreviewed_selected": len(set(after["unreviewed_ids"]) & new.keys()),
    }


def measure(*, reverse=False):
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Registration engine receipt drift")
    current = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/split_registration_analyzer.py")
        == current["src/codeimpact/analyzer.py"],
        "Archived registration analyzer drift",
    )
    for path, sha in current.items():
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            split_registration_source_hash(budget.ROOT, path, actual) == sha,
            f"Engine drift: {path}",
        )
    records = review()
    predecessor = previous.replay(reverse=reverse)
    old = original.measure(reverse=reverse, engine=previous.analyzer)
    new = original.measure(reverse=reverse, engine=analyzer)
    budget.require(old["authored"] == new["authored"], "Authored control drift")
    scopes = {}
    for scope, row in old["upstream_and_projections"].items():
        pinned = predecessor["upstream_and_projections"][scope]
        budget.require(
            row["stable_report_sha256"] == pinned["stable_report_sha256"],
            "Predecessor report drift",
        )
        before = rerate(row, records, scope)
        after = rerate(new["upstream_and_projections"][scope], records, scope)
        scopes[scope] = compare(scope, before, after, records)
    return {
        "engine_receipt_sha256": ENGINE,
        "freeze_sha256": FREEZE,
        "predecessor_sha256": previous.FIRST,
        "upstream_and_projections": scopes,
    }


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Registration result drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Registration replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/split-registration-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in result["upstream_and_projections"].items():
        print(name, row["selected"], "rerouted", len(row["changed_witnesses"]))
        for k, top in row["all_head_budgets"].items():
            print(
                "K",
                k,
                "reviewed hits",
                len(top["affected_picks"]),
                "misses",
                len(top["missed_affected"]),
                "unreviewed",
                len(top["unreviewed_picks"]),
            )
    print(output)
