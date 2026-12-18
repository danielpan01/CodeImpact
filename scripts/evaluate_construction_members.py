"""Replay instance setup reads against the original Traitlets source drafts."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import construction_members_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_inherited_members as cacheout
from scripts import evaluate_real_inherited_members as original
from scripts.evaluate_data_read_ties import pinned
from scripts.frozen_v8 import construction_members_analyzer as analyzer

DATA = budget.ROOT / "datasets/construction-members-v1"
TRANSITION = budget.ROOT / "benchmarks/construction-members-v1-preservation.json"
ENGINE = "9a4d376ff3978c08c6406c3cfe99b36ffaea0ac95a4aa4cc25e5e3f8fc272e83"
FIRST = "6d82b758b0103d8f69fe3c58867291e90337294616fa94669c4708eca0eb8895"
CORE = "traitlets/traitlets.py"
NEW = CORE + "::HasDescriptors.__new__"
DELEGATE = CORE + "::HasTraits.setup_instance"
WALK = CORE + "::HasDescriptors.setup_instance"


def check_edges(old, new, readers):
    require(all(new.get(k) == e for k, e in old.items()), "Historical edge drift")
    extra = {k: new[k] for k in sorted(new.keys() - old.keys())}
    by_pair = {(e["source"], e["target"]): e for e in extra.values()}
    require(len(by_pair) == len(extra), "Duplicate construction hop")
    for (src, dst), edge in by_pair.items():
        if dst == original.MEMBER:
            require(
                src in readers | {WALK}
                and edge["revision"] == "after"
                and not edge["before"]
                and edge["kind"] == "module"
                and len(edge["after"]) == 1,
                "Invalid member read",
            )
            target = edge["after"][0]["target_location"]
            require((target["line"], target["end_line"]) == (458, 469), "Wrong member declaration")
    for src, dst, line in ((NEW, DELEGATE, 1030), (DELEGATE, WALK, 1066)):
        hop = by_pair.get((src, dst))
        require(
            hop
            and hop["kind"] == "call"
            and hop["revision"] == "both"
            and all([i["location"]["line"] for i in hop[k]] == [line] for k in ("before", "after")),
            "Incomplete receiver dispatch",
        )
    lookup = by_pair.get((WALK, original.MEMBER))
    require(
        lookup and lookup["after"][0]["location"] == dict(path=CORE, line=1048, end_line=1048),
        "Wrong instance lookup",
    )
    for sid in readers:
        first = by_pair.get((sid, NEW))
        witness = by_pair.get((sid, original.MEMBER))
        require(
            first
            and witness
            and first["kind"] == "call"
            and first["revision"] == "both"
            and all(
                len(first[k]) == 1 and first[k][0]["location"] == witness["after"][0]["location"]
                for k in ("before", "after")
            ),
            "Reader lacks matching constructor",
        )
    return extra


def delta(old, new, records):
    before = original.summarize(old, records)
    after = original.summarize(new, records)
    frozen = pinned(original.DATA, "first-result.json", original.FIRST)
    require(before == frozen["reports"][frozen["engines"]["merged"]], "Historical Traitlets drift")
    prior = before["witnesses"]
    rows = after["witnesses"]
    require(prior.keys() == rows.keys(), "Unexpected selection change")
    readers = {sid for sid in prior if prior[sid] != rows[sid]}
    require(
        len(readers) == 20
        and original.READER in readers
        and not readers.intersection({original.SIBLING, original.ADDED}),
        "Unexpected readers",
    )
    for sid in readers:
        r = rows[sid]
        require(
            records[sid]["label"] == "affected"
            and r["evidence_path"] == [sid, original.MEMBER]
            and r["kind"] == "conservative"
            and r["path_revision"] == "after"
            and (prior[sid]["score"], r["score"]) == (40, 50),
            "Unexpected reader witness",
        )
    extra = check_edges(old["evidence_edges"], new["evidence_edges"], readers)
    changes = {}
    for scope in ("unchanged", "whole_head"):
        a, b = before[scope], after[scope]
        require(a["uncapped"] == b["uncapped"], "Uncapped drift")
        changes[scope] = {
            "ranks": {
                sid: [i, b["ranked_ids"].index(sid) + 1] for i, sid in enumerate(a["ranked_ids"], 1)
            },
            "uncapped": b["uncapped"],
            "budgets": {},
        }
        for k, previous in a["budgets"].items():
            current = b["budgets"][k]
            changes[scope]["budgets"][k] = {
                "before": previous,
                "after": current,
                "entered": [s for s in current["picks"] if s not in previous["picks"]],
                "displaced": [s for s in previous["picks"] if s not in current["picks"]],
            }
    return {
        "input_freeze_sha256": original.FREEZE,
        "previous_result_sha256": original.FIRST,
        "engine_receipt_sha256": ENGINE,
        "report_sha256": [old["report_sha256"], new["report_sha256"]],
        "previous_edges_preserved": len(old["evidence_edges"]),
        "added_edges": extra,
        "added_tests": [],
        "removed_tests": [],
        "changed_witnesses": {sid: [prior[sid], rows[sid]] for sid in sorted(readers)},
        **changes,
    }


def check_engine():
    pins = pinned(TRANSITION.parent, TRANSITION.name, ENGINE)
    require(pins["previous_receipt_sha256"] == cacheout.ENGINE, "Cacheout engine drift")
    for path, sha in pins["current_sources_sha256"].items():
        if path == "src/codeimpact/analyzer.py":
            require(
                budget.file_hash(Path(analyzer.__file__)) == sha,
                "Archived construction engine drift",
            )
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            construction_members_source_hash(budget.ROOT, path, actual) == sha,
            f"Engine drift: {path}",
        )


def measure(*, reverse=False):
    check_engine()
    request, settings, records = original.inputs(reverse=reverse)
    _, old = original.fixtures.capture(original.analyzer, request, settings)
    _, new = original.fixtures.capture(analyzer, request, settings)
    return delta(old, new, records)


def replay(*, reverse=False):
    expected = pinned(DATA, "successor.json", FIRST)
    current = measure(reverse=reverse)
    require(current == expected, "Instance setup evidence or ranking drift")
    return current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/construction-members-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for name in ("unchanged", "whole_head"):
        view = result[name]
        print(
            name,
            "reader ranks",
            view["ranks"][original.READER],
            "uncapped",
            view["uncapped"]["counts"],
        )
        for k in budget.BUDGETS:
            row = view["budgets"][str(k)]
            print(
                f"K={k}",
                row["after"]["picks"],
                "missed",
                len(row["after"]["missed_affected"]),
                "displaced",
                row["displaced"],
            )
    print(output)
