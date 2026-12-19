"""Pinned, offline comparison of ordinary calls and annotation dependencies."""

import argparse
import ast
import json
from itertools import zip_longest

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import annotation_candidate as candidate
from scripts import evaluate_evidence_priority as priority
from scripts import evaluate_fixed_budget as budget
from scripts import search_annotation_impact as fresh
from scripts.annotation_controls import controls
from scripts.annotation_webcolors import views
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_real_v8 import metrics

DATA = budget.ROOT / "datasets/annotation-impact-v1"
FREEZE = "edd4fe68ceb912d59e118f830c625a7f2643fa4cb635563e33fe6532f0c09d88"
SEARCH = "e450f3b397df0695e44ab505b23c2189edecfd841ff0de99df560c7f43166b84"
FIRST = "a9663dfa818a003c01fa764364841bdf229a47ff39a0a54615f133ad792b54cc"
POOLS = ("unchanged", "whole_head")


def check_inputs():
    frozen = pinned(DATA, "freeze.json", FREEZE)
    for name, sha in frozen["inputs"].items():
        require(budget.file_hash(budget.safe_file(budget.ROOT, name)) == sha, f"Drift: {name}")
    require(
        budget.file_hash(budget.ROOT / "scripts/search_annotation_impact.py") == SEARCH,
        "Holdout validator drift",
    )
    return frozen["baseline_sha256"]


def source_records(request, labels):
    """Apply the existing definition-level edit policy to authored and derived views."""

    def lines(snapshot, sid):
        path, name = sid.split("::")
        source = snapshot.files[path]
        start, end = budget.definition_lines(ast.parse(source), name)
        return source.splitlines()[start - 1 : end]

    return {
        sid: {"label": label, "direct_edit": lines(request.base, sid) != lines(request.head, sid)}
        for sid, label in labels.items()
    }


def cases():
    original, settings, _, _ = priority.inputs()
    for cid, (a, b, labels) in views().items():
        pair = AnalysisRequest(
            label=original.label if cid == "webcolors-full" else cid,
            base={"files": a},
            head={"files": b},
        )
        yield cid, pair, settings, source_records(pair, labels)
    pair, opts, review, _ = priority.setup.prior.inputs()
    yield "anytree", pair, opts, review["records"]
    pair, opts, records = priority.local.original.inputs()
    yield "traitlets", pair, opts, records
    for name, (pair, labels) in controls().items():
        yield "control-" + name, pair, settings, source_records(pair, labels)


def score_scope(labels, before, after):
    # Both arrays are the analyzer's own order. The first difference also
    # detects reordering inside a budget with unchanged membership.
    first = next((k for k, (a, b) in enumerate(zip_longest(before, after), 1) if a != b), None)
    budgets = sorted(set(budget.BUDGETS) | ({first} if first else set()))

    def score(ids):
        result = metrics(labels, set(ids))
        return {
            "ranked_ids": ids,
            "uncapped": result["counts"] | {"unreviewed_selected": 0, "unreviewed_unselected": 0},
            "uncertain_selected": result["ids"]["uncertain_selected"],
            "missed_affected": result["ids"]["fn"],
            "precision": result["precision"],
            "recall": result["recall"],
            "budgets": {str(k): budget.score_picks(labels, ids[:k], k) for k in budgets},
        }

    a, b = score(before), score(after)
    return {
        "population": len(labels),
        "uncertain": sorted(s for s, v in labels.items() if v == "uncertain"),
        "unreviewed": [],
        "first_different_k": first,
        "lost_affected_slots": [
            k
            for k in budget.BUDGETS
            if len(a["budgets"][str(k)]["affected_picks"])
            > len(b["budgets"][str(k)]["affected_picks"])
        ],
        **({"both": a} if a == b else {"baseline": a, "candidate": b}),
    }


def compare(cid, pair, settings, records, expected=None):
    labels = {s: r["label"] for s, r in records.items()}
    require(
        set(labels.values()) <= {"affected", "unaffected", "uncertain"}
        and set(budget.source_inventory(pair.head, policy=settings["policy"])["discovered_ids"])
        == labels.keys(),
        f"Incomplete review: {cid}",
    )
    direct = {s for s, r in records.items() if r["direct_edit"]}
    prior, old = capture(analyzer, pair, settings)
    require(expected is None or old["report_sha256"] == expected, f"Baseline drift: {cid}")
    current, new = capture(candidate, pair, settings)
    require(
        prior.edges == current.edges
        and prior.changes == current.changes
        and prior.nodes == current.nodes
        and prior.removed == current.removed
        and prior.source_files == current.source_files,
        f"Source or graph drift: {cid}",
    )
    before, after = old["witnesses"], new["witnesses"]
    removed = before.keys() - after.keys()
    require(
        set(current.impacted) == set(prior.impacted) - removed
        and current.stats["recommended_tests"] == len(after)
        and current.stats["impacted"] == len(current.impacted),
        f"Impact drift: {cid}",
    )
    require(before.keys() | after.keys() <= labels.keys(), f"Unreviewed selection: {cid}")
    picks = {}
    for pool, excluded in zip(POOLS, (direct, set()), strict=True):
        group = {s: label for s, label in labels.items() if s not in excluded}
        picks[pool] = score_scope(
            group, *([s for s in rows if s in group] for rows in (before, after))
        )
    used = {
        eid for rows in (before, after) for rec in rows.values() for eid in rec["evidence_edges"]
    }
    protected = {s for s in before if labels[s] != "unaffected"}
    if cid.startswith("control-"):
        protected.update(s for s in labels if labels[s] == "affected")
    return {
        "inputs_sha256": canonical_hash(pair.model_dump(mode="json")),
        "report_sha256": [old["report_sha256"], new["report_sha256"]],
        "labels": labels,
        "direct": sorted(direct),
        "lost_protected": sorted(protected - after.keys()),
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(removed),
        "changed_witnesses": sorted(
            s for s in before.keys() & after.keys() if before[s] != after[s]
        ),
        "baseline_witnesses": before,
        "candidate_replacements": {s: w for s, w in after.items() if before.get(s) != w},
        "evidence_edges": {eid: old["evidence_edges"][eid] for eid in sorted(used)},
        **picks,
    }


def decision(reports, held):
    failures = {}
    for cid, case in reports.items():
        if case["lost_protected"] or any(case[p]["lost_affected_slots"] for p in POOLS):
            failures[cid] = {
                "lost_protected": case["lost_protected"],
                **{p: case[p]["lost_affected_slots"] for p in POOLS},
            }
    gain = {
        cid: [s for s in reports[cid]["removed"] if reports[cid]["labels"][s] == "unaffected"]
        for cid in held
    }
    # fresh.inputs enforces the four frozen changes across two projects.
    return {
        "preservation_failures": failures,
        "holdout_removals": gain,
        "promotion_supported": len(held) == 4 and not failures and any(gain.values()),
    }


def measure(*, reverse=False):
    baseline = check_inputs()
    results = {}
    for cid, pair, opts, records in cases():
        if reverse:
            for snapshot in (pair.base, pair.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        results[cid] = compare(cid, pair, opts, records, baseline[cid])
    require(results.keys() == baseline.keys(), "Development population drift")
    held = []
    for pair, opts, records in fresh.inputs(reverse=reverse):
        require(pair.label not in results, "Repeated case")
        held.append(pair.label)
        results[pair.label] = compare(pair.label, pair, opts, records)
    return {
        "freeze_sha256": FREEZE,
        "holdout_freeze_sha256": fresh.FREEZE,
        "independent_review": "pending",
        "runtime": "unmeasured",
        "holdout_order": held,
        "cases": results,
        "decision": decision(results, held),
    }


def serialize(report):
    return (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()


def replay(*, reverse=False):
    expected = pinned(DATA, "first-result.json", FIRST)
    actual = measure(reverse=reverse)
    require(
        actual == expected and serialize(actual) == (DATA / "first-result.json").read_bytes(),
        "Annotation impact drift",
    )
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/annotation-impact-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(serialize(result))
    print(len(result["cases"]), "cases", budget.file_hash(path))
    print(result["decision"])
