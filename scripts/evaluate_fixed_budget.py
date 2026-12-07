"""Offline fixed-budget comparison using the retained witness for each recommendation."""

import argparse
import ast
import base64
import json
from collections import defaultdict
from typing import Literal

from codeimpact.discovery import CURRENT_POLICY
from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import file_hash
from codeimpact.github import import_data_tree
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import License, RevisionReceipt, blob_hash, require, validate_revision
from codeimpact.v4_evaluate import source_inventory
from codeimpact.v7_evaluate import analysis_settings
from scripts.evaluate_real_v8 import ROOT, ratio, read, safe_file
from scripts.evaluate_schema_validation import stable_digest
from scripts.frozen_v8.fixture_receivers_analyzer import analyze
from scripts.review_real_v4 import definition_lines

DIRECTORY = ROOT / "datasets/fixed-budget-v1"
FREEZE = "29bce98995c91570f38236544ae036117fa29d51ad956b0b344ee736e5dab513"
FIRST = "7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3"
BUDGETS = (1, 3, 5, 10)
METHODS = ("combined", "resolved", "conservative")


class SampleLicense(License):
    spdx: Literal["Apache-2.0", "MIT", "BSD-3-Clause"]


class SampleRevision(RevisionReceipt):
    license: SampleLicense


def validate_inputs(case, labels, settings):
    request = AnalysisRequest.model_validate({"label": case["id"], **case["inputs"]})
    trees = []
    texts = {}
    for side in ("base", "head"):
        capture = case["revisions"][side]
        receipt = SampleRevision.model_validate(capture["receipt"])
        raw = base64.b64decode(capture["raw_commit_base64"], validate=True)
        headers, message = raw.split(b"\n\n", 1)
        lines = headers.splitlines()
        require(
            blob_hash(raw, "commit") == receipt.commit.sha
            and lines[0] == f"tree {receipt.tree.sha}".encode()
            and [v[7:].decode() for v in lines if v.startswith(b"parent ")]
            == [p.sha for p in receipt.commit.parents]
            and message.decode() == receipt.commit.message,
            "Commit provenance drift",
        )
        snapshot = getattr(request, side)
        validate_revision(snapshot, receipt, receipt.commit.sha, case["license"])
        paths = {entry.path: entry for entry in receipt.tree.tree}
        for path, text in case["review_data"][side].items():
            require(blob_hash(text.encode()) == paths[path].sha, "Review source mismatch")
        inventory = source_inventory(snapshot, policy=settings["policy"])
        require(inventory == case["discovery"][side], "Discovery drift")
        texts[side] = {}
        for sid in inventory["discovered_ids"]:
            path, name = sid.split("::")
            source = snapshot.files[path]
            span = definition_lines(ast.parse(source), name)
            require(span is not None, f"Missing definition: {sid}")
            start, end = span
            texts[side][sid] = (source.splitlines()[start - 1 : end], [start, end])
        trees.append(import_data_tree(receipt.tree))

    require(
        case["revisions"]["head"]["receipt"]["commit"]["parents"][0]["sha"]
        == case["revisions"]["base"]["receipt"]["commit"]["sha"],
        "First-parent mismatch",
    )
    require(texts["head"].keys() == labels.keys(), "Incomplete head labels")
    for sid, record in labels.items():
        before, before_span = texts["base"].get(sid, (None, None))
        after, after_span = texts["head"][sid]
        require(
            record["label"] in {"affected", "unaffected", "uncertain"}
            and bool(record["rationale"].strip())
            and record["spans"] == {"base": before_span, "head": after_span}
            and record["direct_edit"] is (before != after),
            f"Invalid source label or edit status: {sid}",
        )
    return request, tuple(trees)


def witness_kind(rec, edges):
    """validate_report checks each underlying edge against both source indexes."""
    if not rec.evidence_edges:
        require(rec.distance == 0 and rec.reason == "Test itself changed", "Invalid direct witness")
        return "direct"
    path = [edges[eid] for eid in rec.evidence_edges]
    before = all(e.before for e in path)
    after = all(e.after for e in path)
    revision = "both" if before and after else "before" if before else "after" if after else "mixed"
    require(revision == rec.path_revision, "Witness revision mismatch")
    if revision == "mixed":
        return "mixed"
    if rec.reason == "Conservative module/import dependency":
        return "conservative"
    require(
        all(e.kind == "call" for e in path)
        or (path[0].kind == "fixture" and all(e.kind == "call" for e in path[1:])),
        "Invalid resolved witness",
    )
    return "resolved"


def score_picks(labels, picks, slots):
    affected = {sid for sid, label in labels.items() if label == "affected"}
    hits = [sid for sid in picks if sid in affected]
    errors = [sid for sid in picks if labels[sid] == "unaffected"]
    return {
        "picks": picks,
        "affected_picks": hits,
        "unnecessary_picks": errors,
        "uncertain_picks": [sid for sid in picks if labels[sid] == "uncertain"],
        "missed_affected": sorted(affected.difference(picks)),
        "unused_slots": slots - len(picks),
        "precision": ratio(len(hits), len(hits) + len(errors)),
        "recall": ratio(len(hits), len(affected)),
    }


def rank_case(labels, rows):
    """Rank once per stratum. The label map includes every eligible unchanged test."""
    ordered = sorted(rows, key=lambda sid: (-rows[sid]["score"], sid))
    require(set(ordered) <= labels.keys(), "Ranked test outside unchanged universe")
    output = {}
    for budget in BUDGETS:
        lists = {}
        for method in METHODS:
            picks = [sid for sid in ordered if method == "combined" or rows[sid]["kind"] == method]
            lists[method] = score_picks(labels, picks[:budget], budget)
        output[str(budget)] = lists
    return output


def differences(lists, kinds):
    combined = lists["combined"]["picks"]
    resolved = lists["resolved"]["picks"]
    return {
        "fallback_added": [sid for sid in combined if kinds[sid] == "conservative"],
        "mixed_added": [sid for sid in combined if kinds[sid] == "mixed"],
        "resolved_displaced": [sid for sid in resolved if sid not in combined],
    }


def aggregate(cases):
    # K is spent within each change. Prefix IDs so equal module paths stay distinct.
    labels = {
        f"{cid}/{sid}": label
        for cid, case in cases.items()
        for sid, label in case["unchanged_labels"].items()
    }
    kinds = {
        f"{cid}/{sid}": row["kind"]
        for cid, case in cases.items()
        for sid, row in case["witnesses"].items()
    }
    result = {}
    for k in BUDGETS:
        lists = {}
        for method in METHODS:
            picks = [
                f"{cid}/{sid}"
                for cid in sorted(cases)
                for sid in cases[cid]["budgets"][str(k)][method]["picks"]
            ]
            lists[method] = score_picks(labels, picks, k * len(cases))
        result[str(k)] = lists | {"delta_from_resolved": differences(lists, kinds)}
    return result


def measure(directory=DIRECTORY, *, reverse=False, engine=analyze):
    require(file_hash(safe_file(directory, "freeze.json")) == FREEZE, "Input freeze drift")
    freeze = read(directory, "freeze.json")
    for root, manifest in (
        (directory, freeze["inputs_sha256"]),
        (ROOT, freeze["engine_sha256"]),
    ):
        for path, digest in manifest.items():
            source = (
                "scripts/frozen_v8/fixture_receivers_analyzer.py"
                if root == ROOT and path == "src/codeimpact/analyzer.py"
                else path
            )
            require(file_hash(safe_file(root, source)) == digest, f"Frozen file drift: {path}")
    settings = freeze["settings"]
    require(
        settings == analysis_settings(format_directives="guarded-writes")
        and settings["policy"] == CURRENT_POLICY,
        "Analysis settings drift",
    )
    drafts = read(directory, "labels.json")
    cases = {}
    groups = defaultdict(dict)
    for cid in sorted(freeze["cases"], reverse=reverse):
        data = read(directory, f"{cid}.json")
        require(data["id"] == cid, "Case identity mismatch")
        records = drafts["cases"][cid]
        request, trees = validate_inputs(data, records, settings)
        if reverse:
            for snapshot in (request.base, request.head):
                snapshot.files = dict(reversed(list(snapshot.files.items())))
        report = engine(request, **settings, vendor_trees=trees)
        validate_report(request, report)
        edges = {e.id: e for e in report.edges}
        rows = {
            r.symbol: {"kind": witness_kind(r, edges), **r.model_dump(mode="json")}
            for r in report.recommendations
        }
        labels = {s: r["label"] for s, r in records.items() if not r["direct_edit"]}
        direct = sorted(records.keys() - labels.keys())
        require(all(rows[s]["kind"] != "direct" for s in rows.keys() & labels), "Edit disagreement")
        ranked = {s: rows[s] for s in rows.keys() & labels}
        budgets = rank_case(labels, ranked)
        kinds = {s: row["kind"] for s, row in ranked.items()}
        for lists in budgets.values():
            lists["delta_from_resolved"] = differences(lists, kinds)
        used = {eid for row in rows.values() for eid in row["evidence_edges"]}
        case = {
            "repository": data["repository"],
            "report_sha256": stable_digest(report),
            "unchanged_labels": labels,
            "direct_edits": {
                s: {"label": records[s]["label"], "selected": s in rows} for s in direct
            },
            "mixed_revision_ids": sorted(s for s in ranked if kinds[s] == "mixed"),
            "witnesses": rows,
            "edges": {eid: edges[eid].model_dump(mode="json") for eid in sorted(used)},
            "budgets": budgets,
        }
        cases[cid] = case
        groups[data["repository"]][cid] = case
    return {
        "freeze_sha256": FREEZE,
        "review": drafts["review"],
        "cases": cases,
        "repositories": {repo: aggregate(group) for repo, group in groups.items()},
        "pooled": aggregate(cases),
    }


def replay(directory=DIRECTORY, *, reverse=False):
    require(
        file_hash(safe_file(directory, "first-result.json")) == FIRST, "First measurement drift"
    )
    result = measure(directory, reverse=reverse)
    require(result == read(directory, "first-result.json"), "Fixed-budget result drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = ROOT / "reports/fixed-budget-v1-evaluation.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("K  method         hits / classified picks    hits / eligible affected")
    for k, lists in result["pooled"].items():
        for method in METHODS:
            p, r = (lists[method][key] for key in ("precision", "recall"))
            print(
                f"{k:2} {method:12} {p['numerator']:3}/{p['denominator']:<6} "
                f"{r['numerator']:16}/{r['denominator']}"
            )
    print(output)


if __name__ == "__main__":
    main()
