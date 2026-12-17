"""Offline successor to the frozen Cacheout fixture comparison."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import inherited_members_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_real_fixture_instances as original
from scripts.evaluate_data_read_ties import pinned
from scripts.frozen_v8 import inherited_members_analyzer as analyzer

DATA = budget.ROOT / "datasets/inherited-members-v1"
TRANSITION = budget.ROOT / "benchmarks/inherited-members-v1-preservation.json"
ENGINE = "7a941249e2fb74c35a619615eb1db252cea1c00f2e8066164bf188e514b4bc40"
FIRST = "5a1e4e4f0939c77ad06ec49c56b762fba635e0465ebd39fd597e573b18f0a2c9"
FIFO = "tests/test_fifo.py::test_fifo_does_not_override_cache_class"
PREFIX = original.OWNER + "::Cache."
ADDED = {PREFIX + "_delete_many": (382, 389), PREFIX + "_set_many": (328, 330)}


def check_graph(prior, current):
    omit = {"edges", "stats", "recommendations", "impacted"}
    require(
        prior.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and current.impacted == sorted([*prior.impacted, FIFO]),
        "Unrelated report change",
    )
    old = {e.id: e for e in prior.edges}
    edges = {e.id: e for e in current.edges}
    require(all(edges.get(eid) == e for eid, e in old.items()), "Prior edge drift")
    extra = [edges[eid] for eid in sorted(edges.keys() - old.keys())]
    require(
        {e.target for e in extra if e.revision == "after"} == ADDED.keys(), "New member set drift"
    )
    for edge in extra:
        require(
            edge.source == FIFO
            and edge.target.startswith(PREFIX)
            and edge.kind == "module"
            and edge.revision == ("after" if edge.target in ADDED else "both"),
            "Unexpected member read",
        )
        for entries in (edge.before, edge.after):
            for site in entries:
                loc, dst = site.location, site.target_location
                require(
                    loc.path == "tests/test_fifo.py"
                    and loc.line == loc.end_line == 8
                    and "inspect.getmembers(FIFOCache)" in site.text
                    and dst.path == original.OWNER,
                    "Wrong enumeration site",
                )
                if edge.target in ADDED:
                    require(
                        (dst.line, dst.end_line) == ADDED[edge.target], "Wrong declaration range"
                    )
    return {
        "preserved_edges": len(old),
        "new_edges": {e.id: e.model_dump(mode="json") for e in extra},
    }


def measure(*, reverse=False):
    pins = pinned(TRANSITION.parent, TRANSITION.name, ENGINE)
    require(pins["previous_receipt_sha256"] == original.ulid.ENGINE, "Predecessor drift")
    for path, sha in pins["current_sources_sha256"].items():
        if path == "src/codeimpact/analyzer.py":
            require(
                budget.file_hash(Path(analyzer.__file__)) == sha, "Archived member engine drift"
            )
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            inherited_members_source_hash(budget.ROOT, path, actual) == sha, f"Source drift: {path}"
        )
    frozen = pinned(original.DATA, "first-result.json", original.FIRST)
    pair, settings, review = original.inputs(reverse=reverse)
    prior, old = original.ulid.capture(original.ulid.analyzer, pair, settings)
    before = original.summarize(pair, review["records"], old)
    require(before == frozen["engines"]["merged"], "Historical result drift")
    current, new = original.ulid.capture(analyzer, pair, settings)
    graph = check_graph(prior, current)
    after = original.summarize(pair, review["records"], new)
    witnesses = new["witnesses"]
    require(
        FIFO not in old["witnesses"]
        and witnesses.keys() == old["witnesses"].keys() | {FIFO}
        and witnesses == old["witnesses"] | {FIFO: witnesses[FIFO]},
        "Selection or retained witness drift",
    )
    reader = witnesses[FIFO]
    require(
        reader["kind"] == "conservative"
        and reader["path_revision"] == "after"
        and reader["evidence_path"] == [FIFO, PREFIX + "_delete_many"]
        and reader["evidence_edges"][0] in graph["new_edges"],
        "Missing inherited data evidence",
    )
    ranks = {}
    for sid in sorted(witnesses):
        ranks[sid] = [
            run["ranked_ids"].index(sid) + 1 if sid in run["ranked_ids"] else None
            for run in (before, after)
        ]
    budgets = {}
    for k, prior_row in before["budgets"].items():
        row = after["budgets"][k]
        budgets[k] = {
            "before": prior_row,
            "after": row,
            "entered": [s for s in row["picks"] if s not in prior_row["picks"]],
            "displaced": [s for s in prior_row["picks"] if s not in row["picks"]],
        }
    return {
        "engine_receipt_sha256": ENGINE,
        "input_freeze_sha256": original.FREEZE,
        "previous_measurement_sha256": original.FIRST,
        "review": review["review"],
        "independent_review": review["independent_review"],
        "runtime": review["runtime"],
        "projections": frozen["projections"],
        "populations": frozen["populations"],
        "direct_edits": frozen["direct_edits"],
        "report_sha256": [before["report_sha256"], after["report_sha256"]],
        "graph": graph,
        "added": [FIFO],
        "removed": [],
        "ranks": ranks,
        "witnesses": witnesses,
        "budgets": budgets,
        "uncapped": {"before": before["uncapped"], "after": after["uncapped"]},
    }


def replay(*, reverse=False):
    expected = pinned(DATA, "successor.json", FIRST)
    result = measure(reverse=reverse)
    require(result == expected, "Inherited member replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/inherited-members-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("FIFO rank", result["ranks"][FIFO], "score", result["witnesses"][FIFO]["score"])
    print("Uncapped", result["uncapped"]["after"]["counts"])
    for k, delta in result["budgets"].items():
        row = delta["after"]
        print(
            f"K={k}",
            row["picks"],
            "missed",
            row["missed_affected"],
            "displaced",
            delta["displaced"],
        )
    print(output)
