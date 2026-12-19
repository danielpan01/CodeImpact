"""Compare property loads on unittest receivers with the frozen AnyTree ranking."""

import argparse
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_inherited_read_ties as prior
from scripts import evaluate_local_class_members as local
from scripts.evaluate_data_read_ties import pinned

DATA = budget.ROOT / "datasets/setup-properties-v1"
TRANSITION = budget.ROOT / "benchmarks/setup-properties-v1-preservation.json"
ENGINE = "b09a9ca4b02618b1ef8ba4af796f2e8e223bb45d4d8b2d69fa67bdd45e6d2a37"
FIRST = "fddb5fe8230e44264d61e1ac95a2a55f101246bdca028328547ba031510a3dbc"


def check_sites(extra, trace):
    readers = trace["readers"]
    require(
        len(extra) == len(readers) and {e["source"] for e in extra.values()} == readers.keys(),
        "Unexpected property readers",
    )
    for edge in extra.values():
        sid = edge["source"]
        spec = readers[sid]
        require(
            edge["revision"] == "both"
            and prior.read_revisions(sid, spec, edge) == ["before", "after"],
            "Incomplete getter witness",
        )
        for side in ("before", "after"):
            (site,) = edge[side]
            require(
                spec["expression"] in site["text"]
                and site["text"].endswith(f":{spec['operation']}"),
                "Root operation drift",
            )


def compare_scope(old, new, labels):
    before, after = old["ranked_ids"], new["ranked_ids"]
    require(old["uncapped"] == new["uncapped"], "Uncapped drift")
    ranks = {s: [i, after.index(s) + 1] for i, s in enumerate(before, 1)}
    ties = {sid: row["source_loss_budgets"] for sid, row in old["readers"].items()}
    # Also compare all prefixes where membership actually changes, even
    # when the requested small budgets and the old decisive ties agree.
    changes = {}
    for k in range(1, len(before) + 1):
        if set(before[:k]) != set(after[:k]):
            changes[str(k)] = {
                "entered": [s for s in after[:k] if s not in before[:k]],
                "displaced": [s for s in before[:k] if s not in after[:k]],
            }
    budgets = {}
    for k in sorted({*budget.BUDGETS, *(k for lost in ties.values() for k in lost)}):
        a = budget.score_picks(labels, before[:k], k)
        b = budget.score_picks(labels, after[:k], k)
        budgets[str(k)] = {"both": a} if a == b else {"prior": a, "successor": b}
    return {
        "uncapped": new["uncapped"],
        "ranks": ranks,
        "prior_decisive_budgets": ties,
        "successor_first_evidence_loss": new["first_evidence_loss"],
        "successor_first_source_loss": new["first_source_loss"],
        "readers": new["readers"],
        "bypass_ranks": new["bypass_ranks"],
        "budgets": budgets,
        "changed_cutoffs": changes,
    }


def measure(*, reverse=False):
    transition = pinned(TRANSITION.parent, TRANSITION.name, ENGINE)
    require(transition["previous_receipt_sha256"] == local.ENGINE, "Predecessor drift")
    for path, digest in transition["current_sources_sha256"].items():
        require(
            budget.file_hash(budget.safe_file(budget.ROOT, path)) == digest, f"Engine drift: {path}"
        )
    local.check_engine()
    request, settings, review, trace = prior.inputs(reverse=reverse)
    original, old = prior.capture(prior.analyzer, request, settings)
    baseline = prior.summarize(old, review, trace)
    require(baseline == pinned(prior.DATA, "first-result.json", prior.FIRST), "First report drift")
    current, new = prior.capture(analyzer, request, settings)
    omitted = {"edges", "recommendations", "stats"}
    require(
        original.model_dump(exclude=omitted) == current.model_dump(exclude=omitted),
        "Unrelated report change",
    )
    previous = old["evidence_edges"]
    edges = new["evidence_edges"]
    require(all(edges.get(k) == v for k, v in previous.items()), "Historical edge drift")
    extra = {k: edges[k] for k in sorted(edges.keys() - previous.keys())}
    check_sites(extra, trace)
    before, after = old["witnesses"], new["witnesses"]
    require(before.keys() == after.keys(), "Selection drift")
    changed = {s: [before[s], v] for s, v in after.items() if before[s] != v}
    require(changed.keys() == trace["readers"].keys(), "Independent witness drift")
    for sid, (a, b) in changed.items():
        require(
            b["evidence_path"] == [sid, trace["readers"][sid]["target"]]
            and b["path_revision"] == "both"
            and b["kind"] == "conservative"
            and a["score"] == 50
            and b["score"] == 41,
            "Getter path or score drift",
        )
    successor = prior.summarize(new, review, trace)
    result = {
        "input_freeze_sha256": prior.FREEZE,
        "previous_result_sha256": prior.FIRST,
        "engine_receipt_sha256": ENGINE,
        "report_sha256": [old["report_sha256"], new["report_sha256"]],
        "independent_review": review["independent_review"],
        "unreviewed": len(review["unreviewed"]),
        "previous_edges_preserved": len(previous),
        "added_edges": extra,
        "changed_witnesses": changed,
        "added_tests": [],
        "removed_tests": [],
    }
    for scope in ("unchanged", "whole_head"):
        labels = {
            s: r["label"]
            for s, r in review["records"].items()
            if scope == "whole_head" or not r["direct_edit"]
        }
        result[scope] = compare_scope(baseline[scope], successor[scope], labels)
    return result


def replay(*, reverse=False):
    expected = pinned(DATA, "successor.json", FIRST)
    actual = measure(reverse=reverse)
    require(actual == expected, "Setup property evidence or ranking drift")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    report = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/setup-properties-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    for scope in ("unchanged", "whole_head"):
        view = report[scope]
        print(scope, view["uncapped"]["counts"])
        for sid, rows in report["changed_witnesses"].items():
            print(sid, "rank", view["ranks"][sid], "score", [r["score"] for r in rows])
        for k, row in view["budgets"].items():
            print(f"K={k}", "same picks" if "both" in row else view["changed_cutoffs"][k])
        print("Changed cutoffs", list(view["changed_cutoffs"]))
    print(output.relative_to(budget.ROOT))
