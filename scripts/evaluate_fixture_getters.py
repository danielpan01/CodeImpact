"""Replay the source-labeled PDM fixture-setup slice using complete supported snapshots."""

import argparse
import ast
import base64
import hashlib
import json

from codeimpact.corpus import discover_tests
from codeimpact.discovery import CURRENT_POLICY
from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import file_hash
from codeimpact.github import import_data_tree
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import RevisionReceipt, blob_hash, require, validate_revision
from codeimpact.v7_evaluate import analysis_settings
from scripts.evaluate_real_v8 import ROOT, metrics, read, safe_file
from scripts.evaluate_schema_validation import one_hop, stable_digest

DIRECTORY = ROOT / "datasets/fixture-getter-validation"
OUTPUT = ROOT / "reports/fixture-getter-validation-evaluation.json"
FREEZE = "474aa6002a401ae18d918ac6ccaf90df3906b66a6d5b9f93378fbe565a255822"
FIRST = "ae5ca1bd4268b563fde00fd86ae52db9229d2ed946b7e6ae3fe0e25aeadcf0b2"
ARCHIVES = {
    "previous": "scripts/frozen_v8/descriptor_analyzer.py",
    "merged": "scripts/frozen_v8/registration_analyzer.py",
}
OUTCOMES = {"affected", "unaffected", "uncertain"}


def validate_labels(request, inventory, definitions):
    syntax = {}
    for side in ("base", "head"):
        snapshot = getattr(request, side)
        require(
            sorted(discover_tests(snapshot, policy=CURRENT_POLICY)) == inventory[side],
            f"Full discovery inventory drift: {side}",
        )
        for path in {sid.split("::")[0] for sid in definitions}:
            syntax[side, path] = {
                f.name: f
                for f in ast.parse(snapshot.files[path]).body
                if isinstance(f, ast.FunctionDef)
            }
    for sid, row in definitions.items():
        path, name = sid.split("::")
        require(
            row["label"] in OUTCOMES
            and row["getter_reachability"] in OUTCOMES
            and row["rationale"].strip(),
            f"Incomplete label: {sid}",
        )
        pair = []
        for side in ("base", "head"):
            node = syntax[side, path].get(name)
            require(sid in inventory[side] and node is not None, f"Missing definition: {sid}")
            require(row["spans"][side] == [node.lineno, node.end_lineno], f"Wrong span: {sid}")
            pair.append(ast.dump(node))
        require(pair[0] == pair[1], f"Changed validation definition: {sid}")
    require(
        {
            group: sum(row["group"] == group for row in definitions.values())
            for group in ("marked_setup", "same_module", "bypass")
        }
        == {"marked_setup": 6, "same_module": 8, "bypass": 4}
        and len(definitions) == 18,
        "Slice membership drift",
    )


def frozen_inputs(directory):
    require(file_hash(directory / "freeze.json") == FREEZE, "Fixture source-label freeze changed")
    freeze = read(directory, "freeze.json")
    for name, expected in freeze["inputs_sha256"].items():
        require(file_hash(safe_file(directory, name)) == expected, f"Frozen input changed: {name}")
    for method, engine in freeze["engines"].items():
        for path, expected in engine["sources_sha256"].items():
            actual = ARCHIVES[method] if path == "src/codeimpact/analyzer.py" else path
            require(
                file_hash(safe_file(ROOT, actual)) == expected, f"Engine drift: {method}/{path}"
            )
    require(
        file_hash(ROOT / "scripts/evaluate_schema_validation.py") == freeze["one_hop_sha256"],
        "Changed-module selector drift",
    )
    require(
        freeze["settings"] == analysis_settings(format_directives="guarded-writes"),
        "Settings drift",
    )
    capture = read(directory, "snapshot.json")
    chosen = read(directory, "search.json")["selected"]
    request = AnalysisRequest.model_validate(capture["request"])
    receipts = {}
    for side in ("base", "head"):
        receipt = RevisionReceipt.model_validate(capture["revisions"][side])
        validate_revision(getattr(request, side), receipt, chosen[side], "MIT")
        raw = base64.b64decode(capture["commits"][side], validate=True)
        headers = raw.split(b"\n\n", 1)[0].splitlines()
        require(
            blob_hash(raw, "commit") == chosen[side]
            and headers[0] == f"tree {receipt.tree.sha}".encode()
            and [v.split()[1].decode() for v in headers if v.startswith(b"parent ")]
            == [p.sha for p in receipt.commit.parents],
            f"Commit provenance drift: {side}",
        )
        tree = {e.path: e.sha for e in receipt.tree.tree}
        meta = capture["interpreter"][side]
        require("pyproject.toml" in meta, "Interpreter metadata missing")
        for path, doc in meta.items():
            data = doc["text"].encode()
            require(
                blob_hash(data) == tree.get(path)
                and hashlib.sha256(data).hexdigest() == doc["sha256"],
                f"Interpreter evidence drift: {side}/{path}",
            )
        receipts[side] = receipt
    require(
        receipts["head"].commit.parents[0].sha == chosen["base"]
        and capture["repository"] == chosen["repo"],
        "Commit pair or repository mismatch",
    )
    inventory = read(directory, "inventory.json")
    labels = read(directory, "labels.json")["definitions"]
    validate_labels(request, inventory, labels)
    trees = tuple(import_data_tree(receipts[s].tree) for s in ("base", "head"))
    return request, inventory, labels, freeze, trees


def summarize(definitions, selected):
    labels = {sid: row["label"] for sid, row in definitions.items()}
    ids = selected & labels.keys()
    groups = {}
    for group in ("marked_setup", "same_module", "bypass"):
        subset = {s: v for s, v in labels.items() if definitions[s]["group"] == group}
        groups[group] = metrics(subset, ids & subset.keys())
    return {
        "whole_snapshot_selected_ids": sorted(selected),
        "slice": metrics(labels, ids),
        "by_group": groups,
        "getter_only_labels": metrics(
            {sid: row["getter_reachability"] for sid, row in definitions.items()}, ids
        ),
    }


def measure(directory=DIRECTORY, *, reverse=False):
    request, inventory, definitions, freeze, trees = frozen_inputs(directory)
    from scripts.frozen_v8 import descriptor_analyzer, registration_analyzer

    if reverse:
        for snapshot in (request.base, request.head):
            snapshot.files = dict(reversed(list(snapshot.files.items())))
    records = {}
    evidence = {}
    selected = {}
    for method, engine in (("previous", descriptor_analyzer), ("merged", registration_analyzer)):
        report = engine.analyze(request, **freeze["settings"], vendor_trees=trees)
        validate_report(request, report, policy=CURRENT_POLICY, indexer=engine.build_index)
        ids = {r.symbol for r in report.recommendations}
        require(ids <= set(inventory["head"]), "Recommendation outside discovery")
        digest = stable_digest(report)
        rows = [r for r in report.recommendations if r.symbol in definitions]
        used = {eid for row in rows for eid in row.evidence_edges}
        evidence[digest] = {
            "recommendations": [r.model_dump(mode="json") for r in rows],
            "edges": [e.model_dump(mode="json") for e in report.edges if e.id in used],
        }
        records[method] = {**summarize(definitions, ids), "report_sha256": digest}
        selected[method] = ids
    records["changed_module"] = summarize(
        definitions, one_hop(request, dict.fromkeys(inventory["head"], ""))
    )
    added = selected["merged"] - selected["previous"]
    removed = selected["previous"] - selected["merged"]
    return {
        "freeze_sha256": FREEZE,
        "methods": records,
        "slice_evidence_by_report": evidence,
        "delta": {
            "added": sorted(added),
            "removed": sorted(removed),
            "recovered_affected": sorted(
                s for s in added & definitions.keys() if definitions[s]["label"] == "affected"
            ),
            "new_unnecessary": sorted(
                s for s in added & definitions.keys() if definitions[s]["label"] == "unaffected"
            ),
            "newly_missed": sorted(
                s for s in removed & definitions.keys() if definitions[s]["label"] == "affected"
            ),
            "uncertain_changed": sorted(
                s
                for s in (removed | added) & definitions.keys()
                if definitions[s]["label"] == "uncertain"
            ),
        },
    }


def replay(directory=DIRECTORY, *, reverse=False):
    require(
        file_hash(directory / "first-result.json") == FIRST, "Fixture first measurement changed"
    )
    result = measure(directory, reverse=reverse)
    require(result == read(directory, "first-result.json"), "Fixture outcome or evidence drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for method, record in result["methods"].items():
        print(method, record["slice"]["counts"])
