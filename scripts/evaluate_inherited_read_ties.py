"""Measure displacement of inherited reads without changing the recommendation order."""

import argparse
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import search_inherited_read_ties as search
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_real_bound_alias import competition
from scripts.frozen_v8 import local_class_members_analyzer as analyzer

DATA = budget.ROOT / "datasets/inherited-read-ties-v1"
FREEZE = "5dca67c14f5ad1f0ba438696796c4159ecd85d292a776ef4b3b7bc4497ba3273"
FIRST = "1c161db00112c86e129f75cf26c3688321c58de51b48216e58fd64566b095642"


def verify_selection(ledger, case, trace, mirror, reverse):
    (screen,) = ledger["screened"]
    pairs = screen["pairs"]
    chosen = ledger["chosen"]
    require(
        ledger["roster"] == [dict(repository=r, branch=b) for r, b in search.ROSTER]
        and (screen["repository"], screen["branch"]) == search.ROSTER[0]
        and case["repository"] == screen["repository"]
        and (ledger["cutoff"], ledger["budget"]) == (search.CUTOFF, search.LIMIT)
        and 1 <= len(pairs) <= search.LIMIT
        and all(a["base"] == b["head"] for a, b in zip(pairs, pairs[1:], strict=False))
        and all(p["reason"] != "review" for p in pairs[:-1])
        and pairs[-1]["reason"] == "review"
        and [chosen["member"], chosen["child"]] in pairs[-1]["leads"]
        and trace["readers"][chosen["reader"]]["target"] == chosen["member"]
        and chosen["sibling"] in trace["bypasses"]
        and all(
            case["revisions"][side]["receipt"]["commit"]["sha"] == pairs[-1][side]
            for side in ("base", "head")
        ),
        "Search order or selection drift",
    )
    if mirror:
        rows = search.history(mirror, screen["tip"], reverse=reverse, stop=len(pairs))
        require(list(rows) == pairs, "Bare history drift")


def verify_trace(request, records, trace):
    """Bind the manual source audit to its exact test and operation in both snapshots."""
    for side, snapshot in (("base", request.base), ("head", request.head)):
        for sid, read in trace["readers"].items():
            path, _ = sid.split("::")
            member, _ = read["target"].split("::")
            first, last = records[sid]["spans"][side]
            site = snapshot.files[path].splitlines()[read[side] - 1]
            operation = snapshot.files[member].splitlines()[read["operation"] - 1]
            require(
                records[sid]["label"] == "affected"
                and not records[sid]["direct_edit"]
                and first <= read[side] <= last
                and site.strip() == "_ = " + read["expression"]
                and operation.strip() == ("return tuple()" if side == "base" else "return ()"),
                "Inherited read or root operation drift",
            )
        for sid in trace["bypasses"]:
            path, _ = sid.split("::")
            first, last = records[sid]["spans"][side]
            body = snapshot.files[path].splitlines()[first - 1 : last]
            require(
                records[sid]["label"] == "unaffected"
                and not records[sid]["direct_edit"]
                and body[-2].strip() in {"foo = NodeMixin()", "foo = LightNodeMixin()"}
                and body[-1].strip() == "assert foo.parent is None",
                "Invalid bypass",
            )


def inputs(directory=DATA, *, reverse=False, mirror=None):
    frozen = pinned(directory, "freeze.json", FREEZE)
    for root, hashes in [(directory, frozen["inputs"]), (budget.ROOT, frozen["runtime_sha256"])]:
        for path, digest in hashes.items():
            source = budget.safe_file(root, path)
            if path == "src/codeimpact/analyzer.py":
                source = Path(analyzer.__file__)
            require(budget.file_hash(source) == digest, f"Drift: {path}")
    case = budget.read(directory, "case.json")
    trace = budget.read(directory, "trace.json")
    review = budget.read(directory, "labels.json")
    verify_selection(budget.read(directory, "search.json"), case, trace, mirror, reverse)
    request, trees = budget.validate_inputs(case, review["records"], frozen["settings"])
    require(trees == (None, None) and not review["unreviewed"], "Unexpected scope or review gap")
    for side, snapshot in (("base", request.base), ("head", request.head)):
        license_record = case["revisions"][side]["receipt"]["license"]
        require(license_record["text"] == (directory / "LICENSE").read_text(), "License drift")
        if reverse:
            snapshot.files = dict(reversed(snapshot.files.items()))
    verify_trace(request, review["records"], trace)
    return request, frozen["settings"], review, trace


def read_revisions(sid, spec, edge):
    """A generic module dependency or a call is insufficient for a data witness."""
    if (edge["source"], edge["target"], edge["kind"]) != (sid, spec["target"], "module"):
        return []
    path = sid.split("::")[0]
    member = spec["target"].split("::")[0]
    result = []
    for side, revision in (("base", "before"), ("head", "after")):
        for site in edge[revision]:
            dst = site["target_location"]
            if (
                site["location"] == dict(path=path, line=spec[side], end_line=spec[side])
                and dst["path"] == member
                and dst["line"] <= spec["operation"] <= dst["end_line"]
            ):
                result.append(revision)
                break
    return result


def incidental(row, edges):
    """Count only pure import/module fallbacks on the pre-audited bypasses."""
    return (
        row["kind"] == "conservative"
        and row["path_revision"] != "mixed"
        and bool(row["evidence_edges"])
        and all(
            edges[e]["kind"] in {"module", "import"} and edges[e]["target"].endswith("::<module>")
            for e in row["evidence_edges"]
        )
    )


def diagnose(sid, spec, order, graph, bypasses):
    rows, edges = graph["witnesses"], graph["evidence_edges"]
    if sid not in order:
        return {
            "rank": None,
            "cause": "unselected",
            "first_evidence_loss": None,
            "first_source_loss": None,
        }
    row = rows[sid]
    retained = row["evidence_edges"]
    reads = {
        eid: revisions
        for eid, edge in edges.items()
        if (revisions := read_revisions(sid, spec, edge))
    }
    witnessed = len(retained) == 1 and retained[0] in reads
    rank = order.index(sid) + 1
    ahead = order[: rank - 1]
    higher = [i for i in ahead if rows[i]["score"] > row["score"]]
    tied = ahead[len(higher) :]
    incidental_ids = [i for i in tied if i in bypasses and incidental(rows[i], edges)]
    # Removing only these earlier competitors changes the reader's inclusion
    # exactly on [rank - n, rank). This is diagnostic, never a new ranking.
    lost = list(range(rank - len(incidental_ids), rank))
    first = lost[0] if lost else None
    return {
        "rank": rank,
        "score": row["score"],
        "cause": "data_read" if witnessed else "missing_read_evidence",
        "graph_read_sites": reads,
        "higher": higher,
        "direct_edits_ahead": [i for i in ahead if rows[i]["kind"] == "direct"],
        "test_helper_calls_ahead": [
            i
            for i in higher
            if rows[i]["kind"] == "resolved" and rows[i]["evidence_path"][-1].startswith("tests/")
        ],
        "tied_bypasses": incidental_ids,
        "other_ties_ahead": [i for i in tied if i not in incidental_ids],
        "source_loss_budgets": lost,
        "first_source_loss": first,
        "first_evidence_loss": first if witnessed else None,
        "cutoffs": {
            str(k): "selected"
            if k >= rank
            else "higher_scores"
            if k <= len(higher)
            else "equal_bypasses"
            if k in lost
            else "other_ties"
            for k in budget.BUDGETS
        },
    }


def summarize(graph, review, trace):
    records = review["records"]
    rows, edges = graph["witnesses"], graph["evidence_edges"]
    direct = {sid for sid, r in records.items() if r["direct_edit"]}
    require(
        rows.keys() <= records.keys()
        and direct == {s for s, r in rows.items() if r["kind"] == "direct"},
        "Unexpected recommendations or direct test edits",
    )
    used = {eid for row in rows.values() for eid in row["evidence_edges"]}
    focal = trace["readers"].keys() | set(trace["bypasses"])
    result = {
        "freeze_sha256": FREEZE,
        "report_sha256": graph["report_sha256"],
        "independent_review": review["independent_review"],
        "unreviewed": len(review["unreviewed"]),
        "witnesses": rows,
        "evidence_edges": {i: e for i, e in edges.items() if i in used or e["source"] in focal},
    }
    for scope in ("unchanged", "whole_head"):
        labels = {
            s: r["label"] for s, r in records.items() if scope == "whole_head" or s not in direct
        }
        view = competition(labels, rows)
        order = view["ranked_ids"]
        view["bypass_ranks"] = {
            s: order.index(s) + 1 if s in order else None for s in trace["bypasses"]
        }
        readers = view["readers"] = {
            sid: diagnose(sid, spec, order, graph, trace["bypasses"])
            for sid, spec in trace["readers"].items()
        }
        for metric in ("first_source_loss", "first_evidence_loss"):
            view[metric] = min(
                (r[metric] for r in readers.values() if r[metric] is not None), default=None
            )
        for stats in view["budgets"].values():
            stats["direct_picks"] = [s for s in stats["picks"] if s in direct]
            stats["unreviewed_picks"] = [s for s in stats["picks"] if s in review["unreviewed"]]
        result[scope] = view
    return result


def replay(directory=DATA, *, reverse=False, mirror=None):
    expected = pinned(directory, "first-result.json", FIRST)
    request, settings, review, trace = inputs(directory, reverse=reverse, mirror=mirror)
    _, graph = capture(analyzer, request, settings)
    result = summarize(graph, review, trace)
    require(result == expected, "Inherited read ranking or evidence drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--mirror", type=Path, help="Optional local bare repository for screening")
    args = parser.parse_args()
    result = replay(reverse=args.reverse, mirror=args.mirror)
    output = budget.ROOT / "reports/inherited-read-ties-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope in ("unchanged", "whole_head"):
        view = result[scope]
        print(scope, view["uncapped"]["counts"], "unreviewed", result["unreviewed"])
        for sid, row in view["readers"].items():
            print(
                sid,
                row["rank"],
                row["cause"],
                "first source loss",
                row["first_source_loss"],
                "first witnessed loss",
                row["first_evidence_loss"],
            )
        for k, stats in view["budgets"].items():
            print(
                f"K={k}",
                stats["picks"],
                "missed",
                len(stats["missed_affected"]),
                "precision",
                stats["precision"],
                "recall",
                stats["recall"],
            )
    print(output.relative_to(budget.ROOT))
