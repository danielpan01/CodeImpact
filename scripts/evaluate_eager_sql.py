"""Verify eager SQL consumption against the frozen registration rankings."""

import argparse
import hashlib
import json
from dataclasses import asdict

from codeimpact.fresh_evaluate import eager_sql_source_hash
from codeimpact.inner_generator import inner_paths
from codeimpact.outer_generator import outer_paths
from scripts import evaluate_split_registration as previous
from scripts.evaluate_inner_generator import ranks
from scripts.evaluate_outer_generator import delta
from scripts.frozen_v8 import eager_sql_analyzer as analyzer
from scripts.frozen_v8.eager_sql import eager_paths

original = previous.original
budget = previous.budget
DATA = budget.ROOT / "datasets/eager-sql-v1"
TRANSITION = budget.ROOT / "benchmarks/eager-sql-v1-preservation.json"
ENGINE = "16f6125e936fb4617653085fc9e7a4f87ea162dc0e130a3108114a1f1c449379"
FIRST = "794c4a1a5473ee8d15450fafbf112e52d8037270f6c0f16d5c490afa0dcde996"
SPLIT = "sqlparse/__init__.py::split"


def trace(snapshot):
    index = analyzer.build_index(snapshot)
    streams = inner_paths(index, outer_paths(index))
    proofs = eager_paths(index, streams, {})
    return {
        trail[0]: asdict(read) | {"path": list(trail), "decision": list(read.decision)}
        for trail, read in sorted(proofs.items())
    }


def compare(scope, pair, settings, before, after):
    """Verify all old edges and distinguish a new witness from a fan-in change."""
    old = previous.analyzer.analyze(pair, **settings)
    new = analyzer.analyze(pair, **settings)
    edges = {e.id: e for e in old.edges}
    current = {e.id: e for e in new.edges}
    budget.require(
        old.nodes == new.nodes
        and old.changed == new.changed
        and old.schema_version == new.schema_version
        and all(current.get(k) == v for k, v in edges.items())
        and budget.stable_digest(old) == before["stable_report_sha256"]
        and budget.stable_digest(new) == after["stable_report_sha256"],
        "Graph or stable report drift",
    )
    added = {k: current[k].model_dump(mode="json") for k in sorted(current.keys() - edges.keys())}
    traces = {side: trace(getattr(pair, side)) for side in ("base", "head")}
    eager = traces["base"].keys()
    budget.require(
        eager == traces["head"].keys()
        and before["labels"] == after["labels"]
        and before["unreviewed_ids"] == after["unreviewed_ids"]
        and before["witnesses"].keys() == after["witnesses"].keys()
        and before["source_trace"] == after["source_trace"],
        "Review, generator trace or selection drift",
    )
    lexer = scope in ("upstream_full", "lexer_only")
    splitter = scope in ("upstream_full", "splitter_only")
    table = original.PARTS["lexer_only"] + "::<module>"
    expected = {(SPLIT, original.RUN, "call", "both")}
    if lexer:
        expected.update((sid, table, "module", "after") for sid in eager)
    budget.require(
        {(e["source"], e["target"], e["kind"], e["revision"]) for e in added.values()} == expected,
        "Eager dependency drift",
    )
    for sid in eager:
        left, right = traces["base"][sid], traces["head"][sid]
        budget.require(
            left["path"] == right["path"]
            and left["text"] == right["text"]
            and left["attempted_rule"] is None
            and right["attempted_rule"] == (81 if lexer else None)
            and left["decision"] == [102, 102]
            and right["decision"] == ([106, 107] if splitter else [102, 102]),
            f"Revision trace drift: {sid}",
        )
        row = after["witnesses"].get(sid)
        if splitter:
            budget.require(
                row["evidence_path"] == left["path"]
                and row["path_revision"] == "both"
                and row["kind"] == "resolved",
                f"Splitter witness drift: {sid}",
            )
        elif lexer:
            budget.require(
                row["evidence_path"] == [sid, table]
                and row["path_revision"] == "after"
                and row["kind"] == "conservative",
                f"Lexer witness drift: {sid}",
            )
        else:
            budget.require(row is None, "Companion-only sibling selected")
    changes = delta(before, after)
    score_only = []
    for sid, witness in changes["changed_witnesses"].items():
        if sid in eager:
            continue
        left, right = witness["before"], witness["after"]
        budget.require(
            lexer
            and left["evidence_path"] == [sid, table]
            and left["score"] == 46
            and left | {"score": 50} == right,
            f"Unrelated witness drift: {sid}",
        )
        score_only.append(sid)
    if scope == "companion_only":
        budget.require(before["witnesses"] == after["witnesses"], "Registration-only result drift")
    return changes | {
        "before": {v: before[v] for v in previous.VIEWS},
        "selected": len(after["witnesses"]),
        "labels": after["labels"],
        "unreviewed_ids": after["unreviewed_ids"],
        "reviewed_ranks": {
            "before": ranks(before, before["labels"]),
            "after": ranks(after, after["labels"]),
        },
        "score_only": sorted(score_only),
        "new_edges": added,
        "eager_reads": traces,
    }


def verify_engine():
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Eager SQL engine receipt drift")
    sources = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    # The only difference in the archived analyzer is the redirected helper import.
    archive = budget.ROOT / "scripts/frozen_v8"
    raw = (archive / "eager_sql_analyzer.py").read_bytes()
    redirect = b"from scripts.frozen_v8.eager_sql import eager_paths\n"
    prior = b"from codeimpact.eager_sql import eager_paths\n"
    anchor = b"from codeimpact.dispatch_fallback import DispatchFallback\n"
    restored = raw.replace(redirect, b"").replace(anchor, anchor + prior)
    budget.require(
        raw.count(redirect) == 1
        and hashlib.sha256(restored).hexdigest() == sources["src/codeimpact/analyzer.py"]
        and budget.file_hash(archive / "eager_sql.py") == sources["src/codeimpact/eager_sql.py"],
        "Archived eager SQL engine drift",
    )
    for path, sha in sources.items():
        current = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            eager_sql_source_hash(budget.ROOT, path, current) == sha, f"Engine drift: {path}"
        )


def measure(*, reverse=False):
    verify_engine()
    records = previous.review()
    pinned = previous.replay(reverse=reverse)
    old = original.measure(reverse=reverse, engine=previous.analyzer)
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
        before = previous.rerate(old["upstream_and_projections"][scope], records, scope)
        after = previous.rerate(new["upstream_and_projections"][scope], records, scope)
        reference = pinned["upstream_and_projections"][scope]
        budget.require(
            all(
                before[k] == reference[k]
                for k in (*previous.VIEWS, "labels", "unreviewed_ids", "stable_report_sha256")
            ),
            "Registration baseline drift",
        )
        scopes[scope] = compare(scope, pair, settings, before, after)
    return {
        "engine_receipt_sha256": ENGINE,
        "predecessor_sha256": previous.FIRST,
        "freeze_sha256": previous.FREEZE,
        "upstream_and_projections": scopes,
    }


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Eager SQL result drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Eager SQL replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/eager-sql-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in result["upstream_and_projections"].items():
        print(name, "selected", row["selected"])
        for k, top in row["all_head_budgets"].items():
            print(
                "K",
                k,
                "reviewed hits",
                len(top["affected_picks"]),
                "misses",
                len(top["missed_affected"]),
                "uncertain",
                len(top["uncertain_picks"]),
                "unreviewed",
                len(top["unreviewed_picks"]),
            )
    print(output)
