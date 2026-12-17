"""Replay the first qualifying inherited-member change, using only pinned data."""

import argparse
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_fixture_instances as fixtures
from scripts import search_inherited_members as search
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_real_bound_alias import competition
from scripts.frozen_v8 import inherited_members_analyzer as analyzer

DATA = budget.ROOT / "datasets/real-inherited-members-v1"
FREEZE = "49c776f2dc091d40b6fb30b6f216751fcb06ea53e04dcf1edc7ce2f899da773a"
FIRST = "61fe3edaedb85e5f2d04f46fce85ffde509bc15239bde3a1b443dc573f64166f"
ENGINES = {
    "predecessor": ("ee4151d163e84115dabd828c34a3a9acea0e5de5", fixtures.analyzer),
    "merged": ("bb306a79b796079a492a7f110712f0ece5a868fb", analyzer),
}
APP = "traitlets/config/tests/test_application.py"
CONFIG = "traitlets/config/tests/test_configurable.py"
READER = APP + "::TestApplication.test_aliases"
SIBLING = CONFIG + "::TestConfigContainers.test_append_extend"
ADDED = CONFIG + "::TestLogger.test_logger_adapter"
MEMBER = "traitlets/config/configurable.py::LoggingConfigurable._get_log_handler"
CHILD = APP + "::MyApp"


def check_search(ledger, *, mirrors=None, reverse=False):
    """Check order and stop, optionally redoing the AST screen from local bare objects."""
    require(
        ledger["cutoff"] == search.CUTOFF and ledger["budget"] == search.LIMIT,
        "Search limits drift",
    )
    require(
        ledger["chosen"] == dict(reader=READER, sibling=SIBLING, member=MEMBER, child=CHILD),
        "Search selection drift",
    )
    exclusions = ledger["exclusions"]
    reviewed = set()
    chosen = None
    for repo in ledger["repositories"]:
        status = repo["status"]
        if chosen:
            require(status == "not reached" and "pairs" not in repo, "Screened past selection")
            continue
        pairs = repo["pairs"]
        require(
            0 < len(pairs) <= search.LIMIT
            and (
                status in ("root", "selected")
                or (status == "budget" and len(pairs) == search.LIMIT)
            ),
            "Incomplete search",
        )
        if mirrors:
            mirror = mirrors / (repo["repository"].split("/")[1] + ".git")
            stop = len(pairs) if status == "selected" else search.LIMIT
            require(
                list(search.history(mirror, repo["tip"], reverse=reverse, stop=stop)) == pairs,
                "First-parent history or source screen drift",
            )
        for i, row in enumerate(pairs):
            require(not i or row["head"] == pairs[i - 1]["base"], "Search order drift")
            if row["reason"] != "review":
                continue
            if row["head"] in exclusions:
                require(bool(exclusions[row["head"]].strip()), "Empty lead review")
                reviewed.add(row["head"])
            else:
                require(
                    status == "selected"
                    and i == len(pairs) - 1
                    and repo["repository"] == "ipython/traitlets"
                    and [MEMBER, "added", CHILD] in row["leads"],
                    "Unreviewed earlier lead",
                )
                chosen = row
    require(chosen and reviewed == exclusions.keys(), "Missing selection or spurious exclusions")
    return chosen


def check_engines(freeze):
    archived = "scripts/frozen_v8/inherited_members_analyzer.py"
    entry = "src/codeimpact/analyzer.py"
    for path, sha in freeze["runtime_sha256"].items():
        if path == entry:
            path = archived
        require(
            budget.file_hash(budget.safe_file(budget.ROOT, path)) == sha, f"Engine drift: {path}"
        )
    for key, (rev, engine) in ENGINES.items():
        pin = freeze["engines"][key]
        require(
            pin["revision"] == rev
            and pin["sha256"] == freeze["runtime_sha256"][pin["entry"]]
            and Path(engine.__file__).resolve()
            == budget.ROOT / (archived if pin["entry"] == entry else pin["entry"]),
            "Engine identity drift",
        )


def inputs(*, reverse=False, mirrors=None):
    freeze = pinned(DATA, "freeze.json", FREEZE)
    for name, sha in freeze["inputs"].items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == sha, f"Input drift: {name}")
    check_engines(freeze)
    selected = check_search(budget.read(DATA, "search.json"), mirrors=mirrors, reverse=reverse)
    case = budget.read(DATA, "case.json")
    review = budget.read(DATA, "labels.json")
    records = review["records"]
    request, trees = budget.validate_inputs(case, records, freeze["settings"])
    require(
        trees == (None, None)
        and case["repository"] == "ipython/traitlets"
        and case["change_url"] == "https://github.com/ipython/traitlets/commit/" + selected["head"],
        "Capture drift",
    )
    for side, snapshot in (("base", request.base), ("head", request.head)):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == selected[side]
            and receipt["license"]["spdx"] == "BSD-3-Clause"
            and receipt["license"]["text"].encode() == (DATA / "COPYING.md").read_bytes(),
            "Revision or license drift",
        )
        if reverse:
            snapshot.files = dict(reversed(snapshot.files.items()))
    require(
        {sid for sid, v in records.items() if v["direct_edit"]} == {ADDED}
        and set(case["discovery"]["base"]["discovered_ids"]) == records.keys() - {ADDED}
        and records[READER]["label"] == "affected"
        and records[SIBLING]["label"] == "unaffected"
        and not review["unreviewed"],
        "Reader, control or direct edit drift",
    )
    return request, freeze["settings"], records


def summarize(graph, records):
    rows = graph["witnesses"]
    edges = graph["evidence_edges"]
    require(
        rows.keys() <= records.keys()
        and {sid for sid, row in rows.items() if row["kind"] == "direct"} == {ADDED},
        "Unexpected direct or unknown recommendation",
    )
    labels = {sid: r["label"] for sid, r in records.items()}
    views = {}
    for scope, eligible in (("unchanged", labels.keys() - {ADDED}), ("whole_head", labels.keys())):
        view = competition({sid: labels[sid] for sid in sorted(eligible)}, rows)
        ranks = {sid: i for i, sid in enumerate(view["ranked_ids"], 1)}
        views[scope] = view | {
            "ranks": {sid: ranks.get(sid) for sid in (READER, SIBLING, ADDED) if sid in eligible}
        }
    # Keep all witness sites, including unsuccessful leads from the focal tests.
    # An import recommendation is not proof of a read of the inherited member.
    used = {eid for row in rows.values() for eid in row["evidence_edges"]}
    focal = {
        eid for eid, e in edges.items() if e["source"] in (READER, SIBLING) or e["target"] == MEMBER
    }
    return {
        "report_sha256": graph["report_sha256"],
        "witnesses": rows,
        "evidence_edges": {eid: edges[eid] for eid in sorted(used | focal)},
        "member_reads": {
            side: sorted(
                eid
                for eid in focal
                if edges[eid]["target"] == MEMBER
                and edges[eid]["kind"] == "module"
                and edges[eid][side]
            )
            for side in ("before", "after")
        },
        **views,
    }


def comparison(graphs, records):
    # Deduplicate only after independently analyzing and validating both engines.
    reports = {}
    refs = {}
    for name, graph in graphs.items():
        result = summarize(graph, records)
        digest = result["report_sha256"]
        require(reports.setdefault(digest, result) == result, "Conflicting results for report hash")
        refs[name] = digest
    changes = {}
    for scope in ("unchanged", "whole_head"):
        old, new = (reports[refs[key]][scope]["budgets"] for key in ("predecessor", "merged"))
        changes[scope] = {}
        for k, row in old.items():
            before, after = row["picks"], new[k]["picks"]
            changes[scope][k] = {
                "entered": [s for s in after if s not in before],
                "displaced": [s for s in before if s not in after],
            }
    return {"freeze_sha256": FREEZE, "engines": refs, "reports": reports, "changes": changes}


def replay(*, reverse=False, mirrors=None):
    expected = pinned(DATA, "first-result.json", FIRST)
    request, settings, records = inputs(reverse=reverse, mirrors=mirrors)
    graphs = {
        k: fixtures.capture(engine, request, settings)[1] for k, (_, engine) in ENGINES.items()
    }
    current = comparison(graphs, records)
    require(current == expected, "Traitlets ranking or evidence drift")
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true", help="Reverse both input file orders")
    parser.add_argument("--mirrors", type=Path, help="Optional directory of local bare histories")
    args = parser.parse_args()
    result = replay(reverse=args.reverse, mirrors=args.mirrors)
    output = budget.ROOT / "reports/real-inherited-members-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for name, digest in result["engines"].items():
        for scope in ("unchanged", "whole_head"):
            view = result["reports"][digest][scope]
            print(name, scope, view["ranks"], view["uncapped"]["counts"])
            for k in budget.BUDGETS:
                row = view["budgets"][str(k)]
                print(
                    f"K={k}",
                    row["picks"],
                    "missed",
                    len(row["missed_affected"]),
                    result["changes"][scope][str(k)],
                )
    print(output)


if __name__ == "__main__":
    main()
