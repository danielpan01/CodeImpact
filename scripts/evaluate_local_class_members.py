"""Verify test-local class creation against both frozen Traitlets measurements."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import local_class_members_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_construction_members as prior
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_real_inherited_members as original
from scripts.evaluate_data_read_ties import pinned
from scripts.frozen_v8 import local_class_members_analyzer as analyzer

DATA = budget.ROOT / "datasets/local-class-members-v1"
TRANSITION = budget.ROOT / "benchmarks/local-class-members-v1-preservation.json"
ENGINE = "831a770f261ed2f9fb8fe17a3ae165947f47481a426ec5cf4a78510bd6f29437"
FIRST = "513097c8c87b2d49886ea814362e5ee8ac3f8ab5e32f816a80b920ad29a456fe"
LOOKUP = prior.CORE + "::getmembers"
EARLY = prior.CORE + "::HasTraits._add_notifiers"
# First local definition only. Later statements can have other prerequisites.
READERS = {
    original.CONFIG + "::TestConfigContainers.test_config_default": (559, 560),
    original.CONFIG + "::TestConfigContainers.test_config_default_deprecated": (583, 584),
    original.CONFIG + "::TestLoggingConfigurable.test_parent_logger": (338, 339),
    original.CONFIG + "::TestSingletonConfigurable.test_inheritance": (323, 324),
    original.CONFIG + "::TestSingletonConfigurable.test_instance": (315, 316),
}


def check_sites(extra):
    by_pair = {(e["source"], e["target"]): e for e in extra.values()}
    require(
        len(by_pair) == len(extra) and all(e["kind"] == "module" for e in extra.values()),
        "Unexpected dependency kind or duplicate",
    )
    sites = {**READERS, LOOKUP: (229, 229)}
    require(
        {src for src, target in by_pair if target == original.MEMBER} == sites.keys(),
        "Unexpected inherited reader",
    )
    for src, (base, head) in sites.items():
        # The unchanged earlier function locates the walk even on the side
        # with no new member, without inventing a before edge for it.
        early = by_pair.get((src, EARLY))
        path = prior.CORE if src == LOOKUP else original.CONFIG
        require(
            early
            and early["revision"] == "both"
            and all(
                [item["location"] for item in early[side]] == [dict(path=path, line=n, end_line=n)]
                for side, n in [("before", base), ("after", head)]
            ),
            "Missing earlier class read",
        )
        edge = by_pair[src, original.MEMBER]
        require(
            edge["revision"] == "after" and not edge["before"] and len(edge["after"]) == 1,
            "Wrong member revision",
        )
        read = edge["after"][0]
        require(
            read["location"] == dict(path=path, line=head, end_line=head)
            and read["target_location"]
            == dict(path=original.MEMBER.split("::")[0], line=458, end_line=469)
            and (src == LOOKUP or prior.CORE + ":229" in read["text"]),
            "Wrong class statement or eager lookup",
        )


def delta(old, new, records):
    frozen = pinned(prior.DATA, "successor.json", prior.FIRST)
    require(old["report_sha256"] == frozen["report_sha256"][1], "Construction report drift")
    before, after = [original.summarize(g, records) for g in (old, new)]
    edges = old["evidence_edges"]
    current = new["evidence_edges"]
    require(all(current.get(k) == e for k, e in edges.items()), "Lost historical evidence")
    extra = {k: current[k] for k in sorted(current.keys() - edges.keys())}
    check_sites(extra)
    a, b = before["witnesses"], after["witnesses"]
    require(a.keys() == b.keys(), "Selection drift")
    changed = {sid: [a[sid], b[sid]] for sid in sorted(a) if a[sid] != b[sid]}
    require(changed.keys() == READERS.keys(), "Unexpected witness change")
    for sid, (old_row, new_row) in changed.items():
        require(
            records[sid]["label"] == "affected"
            and old_row["evidence_path"] == [sid, original.CONFIG + "::<module>"]
            and new_row["evidence_path"] == [sid, original.MEMBER]
            and new_row["kind"] == "conservative"
            and new_row["path_revision"] == "after"
            and new_row["score"] == old_row["score"] == 50
            and len(new_row["evidence_edges"]) == 1
            and new_row["evidence_edges"][0] in extra,
            "Wrong class dependency",
        )
    views = {}
    for scope in ("unchanged", "whole_head"):
        previous, latest = before[scope], after[scope]
        require(previous == latest, "Ranking, budget or classification drift")
        # One common list makes the absence of displacement explicit.
        views[scope] = {
            "uncapped": latest["uncapped"],
            "ranks": {sid: [i, i] for i, sid in enumerate(latest["ranked_ids"], 1)},
            "budgets": {
                k: {"both": row, "entered": [], "displaced": []}
                for k, row in latest["budgets"].items()
            },
        }
    return dict(
        input_freeze_sha256=original.FREEZE,
        previous_result_sha256=prior.FIRST,
        engine_receipt_sha256=ENGINE,
        report_sha256=[old["report_sha256"], new["report_sha256"]],
        previous_edges_preserved=len(edges),
        added_edges=extra,
        changed_witnesses=changed,
        added_tests=[],
        removed_tests=[],
        **views,
    )


def check_engine():
    pins = pinned(TRANSITION.parent, TRANSITION.name, ENGINE)
    require(pins["previous_receipt_sha256"] == prior.ENGINE, "Predecessor drift")
    for path, sha in pins["current_sources_sha256"].items():
        if path == "src/codeimpact/analyzer.py":
            require(budget.file_hash(Path(analyzer.__file__)) == sha, "Archived class engine drift")
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            local_class_members_source_hash(budget.ROOT, path, actual) == sha,
            f"Engine drift: {path}",
        )
    prior.check_engine()


def measure(*, reverse=False):
    check_engine()
    request, settings, records = original.inputs(reverse=reverse)
    _, old = original.fixtures.capture(prior.analyzer, request, settings)
    _, new = original.fixtures.capture(analyzer, request, settings)
    return delta(old, new, records)


def replay(*, reverse=False):
    expected = pinned(DATA, "successor.json", FIRST)
    current = measure(reverse=reverse)
    require(current == expected, "Local class evidence or ranking drift")
    return current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/local-class-members-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope in ("unchanged", "whole_head"):
        view = result[scope]
        print(scope, view["uncapped"]["counts"])
        for sid in READERS:
            print(sid, view["ranks"][sid])
        for k in budget.BUDGETS:
            row = view["budgets"][str(k)]
            print(
                f"K={k}",
                row["both"]["picks"],
                "missed",
                len(row["both"]["missed_affected"]),
                "displaced",
                row["displaced"],
            )
    print(output)
