"""Replay the audited lexer-table edit against the frozen inner-generator engine."""

import argparse
import json

from codeimpact.fresh_evaluate import lexer_rule_source_hash
from scripts import evaluate_inner_generator as previous
from scripts.frozen_v8 import lexer_rule_analyzer as analyzer

original = previous.original
budget = previous.budget
DATA = budget.ROOT / "datasets/lexer-rule-v1"
TRANSITION = budget.ROOT / "benchmarks/lexer-rule-v1-preservation.json"
ENGINE = "03b8321f6509deaf04ba587841499643b17542ba957ac26d53ad23a867aff11c"
FIRST = "083f109429b60796ac109295436aa824d712451a07433172b2ef29cdc8b9d673"
TABLE = "sqlparse/keywords.py::<module>"


def measure(*, reverse=False):
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Lexer rule engine receipt drift")
    current = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/lexer_rule_analyzer.py")
        == current["src/codeimpact/analyzer.py"],
        "Archived lexer rule analyzer drift",
    )
    for path, sha in current.items():
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            lexer_rule_source_hash(budget.ROOT, path, actual) == sha, f"Engine drift: {path}"
        )
    predecessor = previous.replay(reverse=reverse)
    old = original.measure(reverse=reverse, engine=previous.analyzer)
    new = original.measure(reverse=reverse, engine=analyzer)
    budget.require(old["authored"] == new["authored"], "Original authored control drift")
    data = budget.read(previous.outer.DATA, "authored.json")
    control = original.AnalysisRequest(label="authored_outer", **data["inputs"])
    upstream = original.AnalysisRequest(
        label="upstream_full", **budget.read(original.DATA, "case.json")["inputs"]
    )
    if reverse:
        for pair in (control, upstream):
            for snapshot in (pair.base, pair.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
    settings = budget.read(original.DATA, "freeze.json")["settings"]
    authored = original.measure_pair(
        control, settings, data["labels"], set(data["labels"]), authored=True, engine=analyzer
    )
    budget.require(
        authored["stable_report_sha256"] == predecessor["authored_control_hashes"]["outer"],
        "Outer authored control drift",
    )
    result = {
        "engine_receipt_sha256": ENGINE,
        "predecessor_sha256": previous.FIRST,
        "authored_control_hashes": predecessor["authored_control_hashes"],
        "upstream_and_projections": {},
    }
    for scope, pair in original.projections(upstream):
        before = old["upstream_and_projections"][scope]
        after = new["upstream_and_projections"][scope]
        pinned = predecessor["upstream_and_projections"][scope]
        budget.require(
            before["stable_report_sha256"] == pinned["stable_report_sha256"],
            "Predecessor report drift",
        )
        budget.require(
            before["labels"] == after["labels"]
            and before["unreviewed_ids"] == after["unreviewed_ids"]
            and before["witnesses"].keys() == after["witnesses"].keys(),
            "Review or selection drift",
        )
        # Include even the attempts whose caller retains a stronger splitter path.
        report = analyzer.analyze(pair, **settings)
        budget.require(
            budget.stable_digest(report) == after["stable_report_sha256"], "Unstable rule report"
        )
        attempts = {
            e.source: e.model_dump(mode="json")
            for e in report.edges
            if e.target == TABLE and e.kind == "module"
        }
        if scope in {"splitter_only", "companion_only"}:
            budget.require(
                not attempts and after["stable_report_sha256"] == before["stable_report_sha256"],
                "Non-lexer projection drift",
            )
        delta = previous.outer.delta(before, after)
        budget.require(
            delta["changed_witnesses"].keys() <= attempts.keys()
            and all(e["revision"] == "after" for e in attempts.values()),
            "Unrelated or wrong-revision lexer evidence",
        )
        reviewed = set(after["labels"])
        result["upstream_and_projections"][scope] = delta | {
            "rule_attempts": attempts,
            "reviewed_ranks": {
                "before": previous.ranks(before, reviewed),
                "after": previous.ranks(after, reviewed),
            },
            "selected": len(after["witnesses"]),
            "unreviewed_selected": len(set(after["unreviewed_ids"]) & after["witnesses"].keys()),
        }
    return result


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Lexer first result drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Lexer rule replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/lexer-rule-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in result["upstream_and_projections"].items():
        top = row["all_head_budgets"]["10"]
        print(
            name,
            "reviewed ranks",
            row["reviewed_ranks"]["after"],
            "unreviewed in top 10",
            len(top["unreviewed_picks"]),
        )
    print(output)
