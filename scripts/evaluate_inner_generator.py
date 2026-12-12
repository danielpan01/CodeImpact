"""Offline, revision-checked comparison with the frozen sqlparse outer generator."""

import argparse
import json
from dataclasses import asdict

from codeimpact.fresh_evaluate import inner_generator_source_hash
from codeimpact.inner_generator import inner_paths
from codeimpact.outer_generator import outer_paths
from scripts import evaluate_outer_generator as outer
from scripts.frozen_v8 import inner_generator_analyzer as analyzer

original = outer.baseline
budget = outer.budget
DATA = budget.ROOT / "datasets/inner-generator-v1"
TRANSITION = budget.ROOT / "benchmarks/inner-generator-v1-preservation.json"
ENGINE = "ac34666731d62d92bb1957105c7e546ba0a5694af0a7f03791fb3439f42b61f4"
FIRST = "6329c17903ecf0d154b6805a79e565d795d450b5c548bf82bd57ebc9bef1d867"


def advances(snapshot):
    index = analyzer.build_index(snapshot)
    return {
        trail[0]: {"path": list(trail), **asdict(witness), "condition": list(witness.condition)}
        for trail, witness in sorted(inner_paths(index, outer_paths(index)).items())
    }


def ranks(row, streams):
    ordered = sorted(row["witnesses"], key=lambda sid: (-row["witnesses"][sid]["score"], sid))
    return {sid: n for n, sid in enumerate(ordered, 1) if sid in streams}


def measure(*, reverse=False):
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Inner engine receipt drift")
    current = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/inner_generator_analyzer.py")
        == current["src/codeimpact/analyzer.py"],
        "Archived inner generator analyzer drift",
    )
    for path, sha in current.items():
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            inner_generator_source_hash(budget.ROOT, path, actual) == sha, f"Engine drift: {path}"
        )
    predecessor = outer.replay(reverse=reverse)
    old = original.measure(reverse=reverse, engine=outer.analyzer)
    new = original.measure(reverse=reverse, engine=analyzer)
    budget.require(old["authored"] == new["authored"], "Original authored control drift")
    data = budget.read(outer.DATA, "authored.json")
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
    for key, value in authored.items():
        budget.require(predecessor["authored_outer"][key] == value, "Outer authored control drift")
    result = {
        "engine_receipt_sha256": ENGINE,
        "predecessor_sha256": outer.FIRST,
        "original_sqlparse_sha256": original.FIRST,
        "authored_control_hashes": {
            "original": new["authored"]["stable_report_sha256"],
            "outer": authored["stable_report_sha256"],
        },
        "upstream_and_projections": {},
    }
    for scope, pair in original.projections(upstream):
        before = old["upstream_and_projections"][scope]
        after = new["upstream_and_projections"][scope]
        budget.require(
            before["stable_report_sha256"]
            == predecessor["upstream_and_projections"][scope]["stable_report_sha256"],
            "Predecessor report drift",
        )
        budget.require(
            before["labels"] == after["labels"]
            and before["unreviewed_ids"] == after["unreviewed_ids"],
            "Review scope drift",
        )
        by_revision = {side: advances(getattr(pair, side)) for side in ("base", "head")}
        streams = set(by_revision["base"]) | set(by_revision["head"])
        result["upstream_and_projections"][scope] = outer.delta(before, after) | {
            "advance_witnesses": by_revision,
            "stream_ranks": {"before": ranks(before, streams), "after": ranks(after, streams)},
            "selected": len(after["witnesses"]),
            "unreviewed_selected": len(set(after["unreviewed_ids"]) & after["witnesses"].keys()),
        }
    return result


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Inner first result drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Inner generator replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/inner-generator-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in result["upstream_and_projections"].items():
        top = row["all_head_budgets"]["10"]
        print(
            name,
            "stream ranks",
            row["stream_ranks"]["after"],
            "unreviewed in top 10",
            len(top["unreviewed_picks"]),
        )
    print(output)
