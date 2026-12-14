"""Compare joined SQL input evidence under two independently pinned review scopes."""

import argparse
import ast
import json
from dataclasses import asdict

from codeimpact.eager_sql import eager_paths
from codeimpact.fresh_evaluate import joined_sql_source_hash
from codeimpact.inner_generator import inner_paths
from codeimpact.outer_generator import outer_paths
from scripts import evaluate_eager_sql as eager
from scripts import evaluate_split_registration as registration
from scripts.evaluate_inner_generator import ranks
from scripts.evaluate_outer_generator import delta
from scripts.frozen_v8 import joined_sql_analyzer as analyzer

budget = eager.budget
original = eager.original
DATA = budget.ROOT / "datasets/joined-sql-v1"
TRANSITION = budget.ROOT / "benchmarks/joined-sql-v1-preservation.json"
ENGINE = "a71a56523d4d21a94f12403d28e3b7243398f2d0d5a7f616ab66248598815c1d"
FREEZE = "b459e54c5c561fe393535fc5b018760b920978f9924398505f7cd4d3ca1ab93c"
FIRST = "2a5843bc87b2b3fdfc38f771cf9a03f8f1d5d1d992bc946f82f3960e5aea2508"
TARGET = registration.TEST + "::test_split_semicolon"
TABLE = original.PARTS["lexer_only"] + "::<module>"


def review():
    budget.require(budget.file_hash(DATA / "freeze.json") == FREEZE, "Joined SQL freeze drift")
    freeze = budget.read(DATA, "freeze.json")
    for key, path in (
        ("case_sha256", original.DATA / "case.json"),
        ("previous_freeze_sha256", registration.DATA / "freeze.json"),
        ("previous_result_sha256", eager.DATA / "successor.json"),
        ("review_sha256", DATA / "review.json"),
    ):
        budget.require(budget.file_hash(path) == freeze[key], f"Joined SQL input drift: {path}")
    case = budget.read(original.DATA, "case.json")
    overlay = budget.read(DATA, "review.json")
    records = overlay["records"]
    budget.require(
        len(records) == 2
        and overlay["status"] == "source drafts"
        and overlay["independent_review"] == "pending",
        "Review metadata drift",
    )
    for side in ("base", "head"):
        files = case["inputs"][side]["files"]
        budget.require(
            case["revisions"][side]["receipt"]["commit"]["sha"] == freeze["revisions"][side],
            "Revision drift",
        )
        for path, ranges in overlay["ranges"].items():
            for start, end in ranges.get("both", []) + ranges.get(side, []):
                budget.require(1 <= start <= end <= len(files[path].splitlines()), f"Range: {path}")
        for sid, record in records.items():
            path, name = sid.split("::")
            tree = ast.parse(files[path])
            span = budget.definition_lines(tree, name)
            budget.require(
                span and list(span) == record["spans"][side], f"Review span drift: {sid}"
            )
            calls = [
                [n.lineno, n.end_lineno]
                for n in ast.walk(tree)
                if isinstance(n, ast.Call)
                and span[0] <= n.lineno <= span[1]
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "parse"
            ]
            budget.require(calls == [record["call_spans"][side]], f"Review call drift: {sid}")
    return records


def trace(snapshot, splitter, lexer, records):
    index = analyzer.build_index(snapshot)
    reads = eager_paths(index, inner_paths(index, outer_paths(index)), {})
    traces = {}
    for trail, read in reads.items():
        sid = trail[0]
        if sid != TARGET and sid not in records:
            continue
        if sid in records:
            budget.require(read.text == records[sid]["literal"], f"Reviewed input drift: {sid}")
        budget.require(
            read.consumer == 30
            and read.decision == ((106, 107) if splitter else (102, 102))
            and read.attempted_rule == (81 if lexer else None)
            and (read.word_rule, read.lookup) == ((90, 676) if lexer else (89, 675)),
            f"First token drift: {sid}",
        )
        traces[sid] = asdict(read) | {"path": list(trail), "decision": list(read.decision)}
    budget.require(set(traces) == {TARGET, *records}, "Missing eager trace")
    return traces


def compare(pair, settings, old, new, records):
    scope = pair.label
    lexer = scope in ("upstream_full", "lexer_only")
    splitter = scope in ("upstream_full", "splitter_only")
    prior, current = (engine.analyze(pair, **settings) for engine in (eager.analyzer, analyzer))
    edges = {edge.id: edge for edge in prior.edges}
    graph = {edge.id: edge for edge in current.edges}
    added = [e for k, e in graph.items() if k not in edges]
    budget.require(
        budget.stable_digest(prior) == old["stable_report_sha256"]
        and budget.stable_digest(current) == new["stable_report_sha256"]
        and prior.nodes == current.nodes
        and prior.changed == current.changed
        and prior.schema_version == current.schema_version
        and all(graph.get(k) == edge for k, edge in edges.items())
        and [(e.source, e.target, e.kind, e.revision) for e in added]
        == ([(TARGET, TABLE, "module", "after")] if lexer else []),
        "Graph drift",
    )
    traces = {
        "base": trace(pair.base, False, False, records),
        "head": trace(pair.head, splitter, lexer, records),
    }
    change = delta(old, new)
    budget.require(
        not change["removed"]
        and not change["added"]
        and change["changed_witnesses"].keys() == ({TARGET} if lexer or splitter else set())
        and old["source_trace"] == new["source_trace"],
        "Unrelated recommendation drift",
    )
    if splitter:
        w = new["witnesses"][TARGET]
        budget.require(
            w["evidence_path"] == traces["head"][TARGET]["path"] == traces["base"][TARGET]["path"]
            and w["path_revision"] == "both"
            and w["kind"] == "resolved",
            "Joined splitter path drift",
        )
    elif lexer:
        w = new["witnesses"][TARGET]
        budget.require(
            w["evidence_path"] == [TARGET, TABLE]
            and w["path_revision"] == "after"
            and w["kind"] == "conservative",
            "Joined lexer path drift",
        )
    else:
        budget.require(
            old == new and set(new["witnesses"]) == {registration.ADDITION},
            "Registration-only drift",
        )
    result = {
        "selected": len(new["witnesses"]),
        "before_sha256": old["stable_report_sha256"],
        "after_sha256": new["stable_report_sha256"],
        "changed_witnesses": change["changed_witnesses"],
        "added": change["added"],
        "removed": change["removed"],
        "new_edges": [e.model_dump(mode="json") for e in added],
        "traces": traces,
    }
    for key, overlay in (("original", {}), ("expanded", records)):
        before, after = (registration.rerate(row, overlay, scope) for row in (old, new))
        budget.require(
            before["labels"] == after["labels"]
            and before["unreviewed_ids"] == after["unreviewed_ids"],
            "Review universe drift",
        )
        result[key] = {
            "labels": after["labels"],
            "unreviewed_ids": after["unreviewed_ids"],
            **{
                engine: {view: row[view] for view in registration.VIEWS}
                | {"ranks": ranks(row, row["labels"])}
                for engine, row in (("before", before), ("after", after))
            },
        }
    return result


def measure(*, reverse=False):
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Joined SQL engine receipt drift")
    sources = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/joined_sql_analyzer.py")
        == sources["src/codeimpact/analyzer.py"],
        "Archived joined SQL engine drift",
    )
    for path, sha in sources.items():
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            joined_sql_source_hash(budget.ROOT, path, actual) == sha, f"Engine drift: {path}"
        )
    eager.verify_engine()
    records = review()
    previous = registration.review()
    baseline = budget.read(eager.DATA, "successor.json")["upstream_and_projections"]
    old = original.measure(reverse=reverse, engine=eager.analyzer)
    new = original.measure(reverse=reverse, engine=analyzer)
    budget.require(old["authored"] == new["authored"], "Authored control drift")
    upstream = original.AnalysisRequest(
        label="upstream_full", **budget.read(original.DATA, "case.json")["inputs"]
    )
    if reverse:
        for snapshot in (upstream.base, upstream.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    settings = budget.read(original.DATA, "freeze.json")["settings"]
    scopes = {}
    for scope, pair in original.projections(upstream):
        before, after = (
            registration.rerate(run["upstream_and_projections"][scope], previous, scope)
            for run in (old, new)
        )
        budget.require(
            all(
                before[k] == baseline[scope][k]
                for k in (*registration.VIEWS, "labels", "unreviewed_ids", "stable_report_sha256")
            ),
            "Frozen eager SQL report drift",
        )
        scopes[scope] = compare(pair, settings, before, after, records)
    return {
        "freeze_sha256": FREEZE,
        "engine_receipt_sha256": ENGINE,
        "predecessor_sha256": eager.FIRST,
        "upstream_and_projections": scopes,
    }


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Joined SQL result drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Joined SQL replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/joined-sql-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, row in result["upstream_and_projections"].items():
        for view in ("original", "expanded"):
            for k, top in row[view]["after"]["all_head_budgets"].items():
                print(
                    scope,
                    view,
                    "K",
                    k,
                    "hits",
                    len(top["affected_picks"]),
                    "misses",
                    len(top["missed_affected"]),
                    "uncertain",
                    len(top["uncertain_picks"]),
                    "unreviewed",
                    len(top["unreviewed_picks"]),
                )
    print(output)
