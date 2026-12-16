"""Offline audit of changed-data reads competing with incidental imports."""

import argparse
import ast
import hashlib
import json
from dataclasses import dataclass

from codeimpact.real_evaluate import require
from scripts import evaluate_export_list as providers
from scripts import evaluate_export_loop as loop
from scripts import evaluate_export_membership as membership
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_joined_sql as joined
from scripts import evaluate_real_bound_alias as ulid
from scripts import evaluate_real_export_list as multi
from scripts import evaluate_sqlparse_generator as sql
from scripts import evaluate_trendspyg_membership as trend
from scripts.evaluate_branch_ranking import evidence
from scripts.frozen_v8 import export_loop_analyzer as analyzer

DATA = budget.ROOT / "datasets/data-read-ties-v1"
PROTOCOL = "a148dfe8a1289ae3b48a836a0db769478cee1001a94bb067b7e181027477c5d4"
FIRST = "958c83395ffff576d143974a5f2b1990435c7d8fe7efdf19a62cc8c5836f4959"
REVISION = "dec48dd0c987c87d73a1a8bc5c3bc6d6d9035e80"


@dataclass
class Case:
    name: str
    request: budget.AnalysisRequest
    settings: dict
    labels: dict
    digest: str
    trees: tuple = (None, None)
    unchanged: dict | None = None


def pinned(directory, name, sha):
    require(
        budget.file_hash(budget.safe_file(directory, name)) == sha,
        f"Receipt drift: {directory.name}/{name}",
    )
    return budget.read(directory, name)


def cases(reverse):
    require(budget.file_hash(DATA / "PROTOCOL.md") == PROTOCOL, "Audit protocol drift")
    loop.check_engine()
    request, settings, labels = trend.inputs(reverse=reverse)
    baseline = pinned(loop.DATA, "successor.json", loop.FIRST)
    yield Case("trendspyg", request, settings, labels, baseline["report_sha256"])

    pairs, trees, settings, labels = multi.inputs(multi.DATA, reverse)
    baselines = pinned(membership.DATA, "successor.json", membership.FIRST)["projections"]
    require(
        pairs["full"] == pairs["production_only"]
        and baselines["full"]["report_sha256"] == baselines["production_only"]["report_sha256"],
        "Multidict projection drift",
    )
    yield Case(
        "multidict", pairs["full"], settings, labels, baselines["full"]["report_sha256"], trees
    )

    settings, records, pairs = ulid.inputs(ulid.DATA, reverse)
    baselines = pinned(providers.DATA, "successor.json", providers.FIRST)["projections"]
    common = {i: r["label"] for i, r in records.items() if not r["direct_edit"]}
    for scope, pair in pairs.items():
        side = "head" if scope == "full" else "base"
        labels = {i: r["label"] for i, r in records.items() if r["spans"][side]}
        yield Case(
            "ulid_" + scope,
            pair,
            settings,
            labels,
            baselines[scope]["report_sha256"],
            unchanged=common,
        )

    freeze = pinned(sql.DATA, "freeze.json", sql.FREEZE)
    require(budget.file_hash(sql.SEARCH) == freeze["search_sha256"], "SQL source ledger drift")
    audit = next(
        r["source_audit"]
        for r in json.loads(sql.SEARCH.read_bytes())["repositories"]
        if r["repository"] == "andialbrecht/sqlparse"
    )
    upstream = sql.verify_capture(
        pinned(sql.DATA, "case.json", freeze["inputs_sha256"]["case.json"]), audit
    )
    pair = dict(sql.projections(upstream))["lexer_only"]
    previous = pinned(joined.DATA, "successor.json", joined.FIRST)["upstream_and_projections"][
        "lexer_only"
    ]
    expanded = previous["expanded"]
    drafts = (
        budget.read(sql.DATA, "review.json")["records"]
        | joined.registration.review()
        | joined.review()
    )
    require(
        {sid: r["lexer_only"] for sid, r in drafts.items() if r["spans"]["base"]}
        == expanded["labels"],
        "Expanded SQL draft drift",
    )
    labels = dict.fromkeys(expanded["unreviewed_ids"], "unreviewed") | expanded["labels"]
    if reverse:
        reverse_files(pair)
    yield Case("sqlparse", pair, freeze["settings"], labels, previous["after_sha256"])

    freeze = pinned(budget.DIRECTORY, "freeze.json", budget.FREEZE)

    def frozen(name):
        return pinned(budget.DIRECTORY, name, freeze["inputs_sha256"][name])

    key = "hook_search_path"
    records = frozen("labels.json")["cases"][key]
    request, trees = budget.validate_inputs(frozen(key + ".json"), records, freeze["settings"])
    previous = pinned(budget.DIRECTORY, "first-result.json", budget.FIRST)["cases"][key]
    require(
        previous["unchanged_labels"]
        == {i: r["label"] for i, r in records.items() if not r["direct_edit"]},
        "Unchanged hook draft drift",
    )
    if reverse:
        reverse_files(request)
    yield Case(
        "pyproject_hooks",
        request,
        freeze["settings"],
        {i: r["label"] for i, r in records.items()},
        previous["report_sha256"],
        trees,
        previous["unchanged_labels"],
    )


def reverse_files(pair):
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(reversed(snapshot.files.items()))


# Audited locations, independent of rank, score and labels. Only these reviewed
# source shapes can establish a read. Generic module dependencies cannot.
EXPORTS = {
    "trendspyg": (trend.READER, loop.TARGET, 226, (73, 73), "trendspyg"),
    "multidict": (multi.READER, "multidict/__init__.py::<module>", 70, (13, 14), "multidict"),
    "ulid": (providers.READER, providers.TARGET, 16, (14, 15), "providers"),
}
IMPORT_LINES = {
    "tests/test_async_mocked.py": {18, 24, 35, 44, 67, 79},
    "tests/test_explore.py": {281, 315},
    "tests/test_rss_downloader.py": {593, 619, 638, 650, 664, 689, 706, 727},
}


def export_reads(case, edge, spec):
    reader, target, line, declarations, binding = spec
    require(
        (edge["source"], edge["kind"], edge["target"], edge["revision"])
        == (reader, "module", target, "both"),
        "Invalid export read path",
    )
    values = []
    for side, snap, number in zip(
        ("before", "after"), (case.request.base, case.request.head), declarations, strict=True
    ):
        package = target.split("::")[0]
        src = snap.files[reader.split("::")[0]]
        (site,) = edge[side]
        require(
            site["location"]["line"] == line
            and binding + ".__all__" in src.splitlines()[line - 1]
            and f"{package}:{number}" in site["text"],
            "Export read site drift",
        )
        (assignment,) = [
            n
            for n in ast.parse(snap.files[package]).body
            if isinstance(n, ast.Assign) and n.lineno == number
        ]
        require(
            len(assignment.targets) == 1
            and isinstance(assignment.targets[0], ast.Name)
            and assignment.targets[0].id == "__all__"
            and isinstance(assignment.value, (ast.Tuple, ast.List))
            and all(
                isinstance(v, ast.Constant) and isinstance(v.value, str)
                for v in assignment.value.elts
            ),
            "Expected a literal export declaration",
        )
        values.append([v.value for v in assignment.value.elts])
    require(values[0] != values[1], "Unchanged export data")
    return {"before": values[0], "after": values[1]}


def possible_export_read(node):
    if isinstance(node, ast.Name):
        return node.id == "__all__" and isinstance(node.ctx, ast.Load)
    if isinstance(node, ast.Attribute):
        return node.attr == "__all__"
    if isinstance(node, ast.Constant):
        return node.value == "__all__"
    return isinstance(node, ast.alias) and node.name == "*"


def named_bypasses(case, graph):
    """Cross-check the 16 manually audited imports on the frozen controlled pair."""
    verified = {}
    for side, snapshot in (("before", case.request.base), ("after", case.request.head)):
        files = snapshot.files
        trees = {
            path: ast.parse(text)
            for path, text in files.items()
            if path in IMPORT_LINES or path.startswith("trendspyg/")
        }
        init = trees[trend.INIT]
        bindings = {
            a.name: n
            for n in init.body
            if isinstance(n, ast.ImportFrom) and n.level == 1 and n.lineno < 73
            for a in n.names
            if a.asname is None
        }
        seen = {}
        for path, lines in IMPORT_LINES.items():
            tree = trees[path]
            statements = {n.lineno: n for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
            for sid, row in graph["witnesses"].items():
                if sid.split("::")[0] != path or row["distance"] != 1:
                    continue
                edge = graph["evidence_edges"][row["evidence_edges"][0]]
                if edge["kind"] != "import" or edge["target"] != loop.TARGET:
                    continue
                (site,) = edge[side]
                line = site["location"]["line"]
                node = statements[line]
                first, last = budget.definition_lines(tree, sid.split("::")[1])
                require(
                    line in lines
                    and first <= line <= last
                    and node.module == "trendspyg"
                    and node.level == 0
                    and case.labels[sid] == "unaffected"
                    and edge["revision"] == "both",
                    "Unverified incidental import",
                )
                origins = {}
                for a in node.names:
                    require(a.name in bindings, "Unknown root binding")
                    origin = bindings[a.name]
                    module = f"trendspyg/{origin.module}.py"
                    (fn,) = [
                        n
                        for n in trees[module].body
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and n.name == a.name
                    ]
                    origins[a.name] = [origin.lineno, module, fn.lineno, fn.end_lineno]
                seen[sid] = {"test": [first, last], "import": line, "bindings": origins}
            require(
                {v["import"] for s, v in seen.items() if s.startswith(path + "::")} == lines,
                "Incomplete import audit",
            )
        # Named imports consult attributes. There are no reads of the export
        # list by these test files or the captured implementation modules.
        for tree in trees.values():
            require(
                not any(map(possible_export_read, ast.walk(tree))),
                "Possible independent export access",
            )
        if side == "before":
            verified = seen
        require(verified == seen, "Different named import bindings")
    return verified


def read_sites(case, graph):
    rows, edges = graph["witnesses"], graph["evidence_edges"]
    change = "ulid" if case.name.startswith("ulid_") else case.name
    if change in EXPORTS:
        spec = EXPORTS[change]
        reader = spec[0]
        (eid,) = rows[reader]["evidence_edges"]
        declaration = export_reads(case, edges[eid], spec)
        return {reader: eid}, declaration
    if change == "sqlparse":
        path = sql.PARTS["lexer_only"]
        base, head = (s.files[path].splitlines() for s in (case.request.base, case.request.head))
        require(
            base == head[:80] + head[81:]
            and head[80].strip() == r"(r'GO(\s\d+)\b', tokens.Keyword),",
            "Expected isolated GO rule insertion",
        )
        reads = {}
        for sid, row in rows.items():
            if row["evidence_path"] != [sid, joined.TABLE]:
                continue
            (eid,) = row["evidence_edges"]
            edge = edges[eid]
            (site,) = edge["after"]
            require(
                edge["kind"] == "module"
                and not edge["before"]
                and edge["revision"] == "after"
                and "SQL_REGEX[39] (sqlparse/keywords.py:81)" in site["text"]
                and "rejected" in site["text"],
                "Unverified GO rule read",
            )
            reads[sid] = eid
        return reads, {"before": None, "after": head[80].strip()}
    return {}, None


def competition(sid, order, graph, reads, bypasses):
    """Explain a draft-affected rank. Higher and equal blocks index the published order."""
    rows = graph["witnesses"]
    if sid not in rows:
        return {"rank": None, "evidence": "absent"}
    row = rows[sid]
    rank = order.index(sid) + 1
    above = sum(rows[i]["score"] > row["score"] for i in order[: rank - 1])
    kind = row["kind"]
    if sid in reads:
        kind = "data_read"
    elif kind == "conservative":
        kind = "fallback_only"
    result = {
        "rank": rank,
        "score": row["score"],
        "evidence": kind,
        "higher": above,
        "equal_ahead": rank - 1 - above,
    }
    if sid in reads:
        tied = [i for i in order if rows[i]["score"] == row["score"] and i != sid]
        target = graph["evidence_edges"][reads[sid]]["target"]
        imports = {}
        for i in tied:
            if len(rows[i]["evidence_edges"]) != 1:
                continue
            edge = graph["evidence_edges"][rows[i]["evidence_edges"][0]]
            if edge["kind"] == "import":
                imports[i] = edge["target"]
        incidental = [i for i in imports if imports[i] == target and i in bypasses]
        ahead = [i for i in incidental if i in order[: rank - 1]]
        result.update(
            higher_ids=order[:above],
            equal_ahead_ids=order[above : rank - 1],
            equal_import_targets=imports,
            incidental=incidental,
            incidental_ahead=ahead,
            rank_without_incidental=rank - len(ahead),
        )
    return result


def cutoff(detail, k):
    if detail["rank"] is None:
        return "no_recommendation"
    if detail["higher"] >= k:
        return "higher_scores"
    if detail["evidence"] == "data_read" and detail["rank_without_incidental"] <= k:
        return "incidental_import_tie"
    return "other_equal_scores"


def ranking(labels, graph, reads, bypasses):
    require(all(labels.get(i) == "unaffected" for i in bypasses), "Unverified bypass label")
    rows = graph["witnesses"]
    order = sorted(rows.keys() & labels.keys(), key=lambda i: (-rows[i]["score"], i))
    affected = {
        i: competition(i, order, graph, reads, bypasses)
        for i, label in labels.items()
        if label == "affected"
    }
    budgets = {}
    for k in budget.BUDGETS:
        picks = order[:k]
        score = budget.score_picks(labels, picks, k)
        misses = score["missed_affected"]
        score["unreviewed_picks"] = [i for i in picks if labels[i] == "unreviewed"]
        score["miss_causes"] = {i: cutoff(affected[i], k) for i in misses}
        score["fallback_only_misses"] = [
            i for i in misses if affected[i]["evidence"] == "fallback_only"
        ]
        budgets[str(k)] = score
    return {
        "eligible": len(labels),
        "ranked_ids": order,
        "affected": affected,
        "budgets": budgets,
        "uncertain_ids": sorted(i for i, v in labels.items() if v == "uncertain"),
        "unreviewed": sum(v == "unreviewed" for v in labels.values()),
    }


def audit(case):
    inventory = budget.source_inventory(case.request.head, policy=case.settings["policy"])
    require(set(inventory["discovered_ids"]) == case.labels.keys(), "Incomplete audit labels")
    # Re-index every typed site on both snapshots before checking the historical digest.
    graph = evidence(
        case.request, analyzer.analyze, case.settings, case.trees, indexer=analyzer.build_index
    )
    require(graph["report_sha256"] == case.digest, f"Historical report drift: {case.name}")
    reads, declaration = read_sites(case, graph)
    require(all(case.labels[i] == "affected" for i in reads), "Unexpected reader label")
    bypasses = named_bypasses(case, graph) if case.name == "trendspyg" else {}
    labels = case.unchanged if case.unchanged is not None else case.labels
    views = {"unchanged": ranking(labels, graph, reads, bypasses)}
    if case.name.startswith("ulid_"):
        views["whole_head"] = ranking(case.labels, graph, reads, bypasses)
    direct = {}
    for sid, row in graph["witnesses"].items():
        if row["kind"] == "direct":
            path, name = sid.split("::")
            direct[sid] = {
                side: budget.definition_lines(
                    ast.parse(getattr(case.request, side).files.get(path, "")), name
                )
                for side in ("base", "head")
            }
    return {
        **graph,
        "labels": case.labels,
        "views": views,
        "direct_spans": direct,
        "read_edges": reads,
        "declaration": declaration,
        "verified_imports": bypasses,
    }


def measure(*, reverse=False):
    results = {case.name: audit(case) for case in cases(reverse)}
    losses = {}
    for name, case in results.items():
        if name == "ulid_production_only":
            continue
        for k, row in case["views"]["unchanged"]["budgets"].items():
            lost = [
                i for i, cause in row["miss_causes"].items() if cause == "incidental_import_tie"
            ]
            if lost:
                losses.setdefault(name, {})[k] = lost
    return {
        "revision": REVISION,
        "protocol_sha256": PROTOCOL,
        "cases": results,
        "primary_import_tie_losses": losses,
        "recurs": len(losses) >= 2,
    }


def serialize(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()


def receipt(report):
    # The report includes every path and both site lists. Keep one digest for
    # the entire artifact, plus the exact budget tables for offline review.
    return {
        "report_sha256": hashlib.sha256(serialize(report)).hexdigest(),
        **{k: v for k, v in report.items() if k != "cases"},
        "cases": {
            key: {
                "stable_report_sha256": case["report_sha256"],
                "views": {
                    scope: {k: v for k, v in view.items() if k != "ranked_ids"}
                    for scope, view in case["views"].items()
                },
            }
            for key, case in report["cases"].items()
        },
    }


def replay(*, reverse=False):
    expected = pinned(DATA, "first-result.json", FIRST)
    report = measure(reverse=reverse)
    require(receipt(report) == expected, "Data read audit drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/data-read-ties-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(serialize(result))
    for name, case in result["cases"].items():
        for scope, view in case["views"].items():
            print(name, scope)
            for k, row in view["budgets"].items():
                p, r = row["precision"], row["recall"]
                print(
                    f"  K={k} precision={p['numerator']}/{p['denominator']} "
                    f"recall={r['numerator']}/{r['denominator']} "
                    f"uncertain={len(row['uncertain_picks'])} "
                    f"unreviewed={len(row['unreviewed_picks'])}"
                )
    print("Changes losing a slot to incidental imports:", list(result["primary_import_tie_losses"]))
    print(output.relative_to(budget.ROOT))
