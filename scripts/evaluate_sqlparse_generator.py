"""Offline controlled projections of the pinned sqlparse stream change."""

import argparse
import ast
import base64
import json

from codeimpact.fresh_evaluate import consumed_generator_source_hash
from codeimpact.models import AnalysisRequest
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import consumed_generator_analyzer as frozen

DATA = budget.ROOT / "datasets/sqlparse-generator-v1"
SEARCH = budget.ROOT / "datasets/real-consumed-generator-v1/search.json"
FREEZE = "8ffae706c6a59f14c9c959570874c2690c9454ca501722439f25976e358e719d"
FIRST = "26be596569fb8278ea327de4c4210a6f5c47a2d283d429a9dd24a9ed33255a3e"
PARTS = {
    "splitter_only": "sqlparse/engine/statement_splitter.py",
    "lexer_only": "sqlparse/keywords.py",
    "companion_only": "tests/test_split.py",
}
ENTRY = "sqlparse/__init__.py::parsestream"
RUN = "sqlparse/engine/filter_stack.py::FilterStack.run"
PROCESS = "sqlparse/engine/statement_splitter.py::StatementSplitter.process"
STREAM = "tests/test_split.py::test_split_stream"


def verify_capture(case, audit):
    request = AnalysisRequest(label="upstream_full", **case["inputs"])
    for side in ("base", "head"):
        capture = case["revisions"][side]
        receipt = budget.SampleRevision.model_validate(capture["receipt"])
        raw = base64.b64decode(capture["raw_commit_base64"], validate=True)
        header, message = raw.split(b"\n\n", 1)
        lines = header.splitlines()
        budget.require(
            budget.blob_hash(raw, "commit") == audit[side] == receipt.commit.sha
            and lines[0] == f"tree {receipt.tree.sha}".encode()
            and [line[7:].decode() for line in lines if line.startswith(b"parent ")]
            == [parent.sha for parent in receipt.commit.parents]
            and message.decode() == receipt.commit.message,
            f"Invalid {side} commit provenance",
        )
        budget.validate_revision(getattr(request, side), receipt, audit[side], "BSD-3-Clause")
        budget.require(
            receipt.tree.sha == audit[side + "_receipt"]["tree"]
            and (side == "base" or receipt.commit.parents[0].sha == audit["base"]),
            "Pinned first-parent tree mismatch",
        )
        budget.require(budget.import_data_tree(receipt.tree) is None, "Unexpected vendor inputs")
    return request


def projections(request):
    old, new = request.base.files, request.head.files
    budget.require(
        old.keys() == new.keys() and {p for p in old if old[p] != new[p]} == set(PARTS.values()),
        "Projection inventory drift",
    )
    yield "upstream_full", request
    for scope, path in PARTS.items():
        yield (
            scope,
            AnalysisRequest(
                label=scope, base=request.base, head={"files": old | {path: new[path]}}
            ),
        )


def budget_picks(rows, labels):
    """Unreviewed picks spend slots, but supply neither a precision nor a recall label."""
    order = sorted(rows, key=lambda sid: (-rows[sid]["score"], sid))
    results = {}
    for slots in budget.BUDGETS:
        picks = order[:slots]
        known = [sid for sid in picks if sid in labels]
        measured = budget.score_picks(labels, known, slots)
        results[str(slots)] = measured | {
            "picks": picks,
            "unreviewed_picks": [sid for sid in picks if sid not in labels],
            "unused_slots": slots - len(picks),
        }
    return results


def measure_pair(request, settings, labels, unchanged, *, authored=False, engine=frozen):
    report = engine.analyze(request, **settings)
    budget.validate_report(request, report, indexer=engine.build_index)
    edges = {edge.id: edge for edge in report.edges}
    witnesses = {
        rec.symbol: {"kind": budget.witness_kind(rec, edges), **rec.model_dump(mode="json")}
        for rec in report.recommendations
    }
    discovered = budget.source_inventory(request.head, policy=settings["policy"])["discovered_ids"]
    budget.require(labels.keys() <= set(discovered), "Undiscovered reviewed test")
    reviewed = {sid: labels[sid] for sid in labels if sid in unchanged}
    used = {eid for row in witnesses.values() for eid in row["evidence_edges"]}
    hops = [] if authored else [(STREAM, ENTRY), (ENTRY, RUN), (RUN, PROCESS)]
    trace = []
    for source, target in hops:
        found = [e for e in report.edges if e.source == source and e.target == target]
        trace.append({"source": source, "target": target, "edges": sorted(e.id for e in found)})
        used.update(e.id for e in found)
    return {
        "stable_report_sha256": budget.stable_digest(report),
        "labels": labels,
        "unreviewed_ids": sorted(set(discovered) - labels.keys()),
        "witnesses": witnesses,
        "typed_edges": {eid: edges[eid].model_dump(mode="json") for eid in sorted(used)},
        "source_trace": trace,
        "all_head_budgets": budget_picks(witnesses, labels),
        "reviewed_unchanged_budgets": budget_picks(
            {sid: row for sid, row in witnesses.items() if sid in reviewed}, reviewed
        ),
    }


def measure(directory=DATA, *, reverse=False, engine=frozen):
    budget.require(budget.file_hash(directory / "freeze.json") == FREEZE, "Freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for root, hashes in (
        (directory, freeze["inputs_sha256"]),
        (budget.ROOT, freeze["engine_sha256"]),
    ):
        for path, sha in hashes.items():
            actual = budget.file_hash(budget.safe_file(root, path))
            if root == budget.ROOT:
                actual = consumed_generator_source_hash(root, path, actual)
            budget.require(actual == sha, f"Drift: {path}")
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/consumed_generator_analyzer.py")
        == freeze["engine_sha256"]["src/codeimpact/analyzer.py"],
        "Archived analyzer drift",
    )
    budget.require(budget.file_hash(SEARCH) == freeze["search_sha256"], "Source audit drift")
    audit = next(
        r["source_audit"]
        for r in json.loads(SEARCH.read_bytes())["repositories"]
        if r["repository"] == "andialbrecht/sqlparse"
    )
    upstream = verify_capture(budget.read(directory, "case.json"), audit)
    records = budget.read(directory, "review.json")["records"]
    unchanged = set()
    for sid, record in records.items():
        path, name = sid.split("::")
        texts = []
        for side in ("base", "head"):
            source = getattr(upstream, side).files[path]
            span = budget.definition_lines(ast.parse(source), name)
            budget.require(
                (list(span) if span else None) == record["spans"][side], f"Review span drift: {sid}"
            )
            texts.append(source.splitlines()[span[0] - 1 : span[1]] if span else None)
        if texts[0] == texts[1]:
            unchanged.add(sid)
    result = {"freeze_sha256": FREEZE, "upstream_and_projections": {}}
    authored = budget.read(directory, "authored.json")
    control = AnalysisRequest(label="authored", **authored["inputs"])
    if reverse:
        for pair in (upstream, control):
            for snap in (pair.base, pair.head):
                snap.files = dict(reversed(snap.files.items()))
    for scope, pair in projections(upstream):
        labels = {}
        for sid, row in records.items():
            if scope not in {"upstream_full", "companion_only"} and row["spans"]["base"] is None:
                continue
            if scope == "upstream_full":
                labels[sid] = next(
                    value
                    for value in ("affected", "uncertain", "unaffected")
                    if value in [row[key] for key in PARTS]
                )
            else:
                labels[sid] = row[scope]
        result["upstream_and_projections"][scope] = measure_pair(
            pair, freeze["settings"], labels, unchanged, engine=engine
        )
    result["authored"] = measure_pair(
        control,
        freeze["settings"],
        authored["labels"],
        set(authored["labels"]),
        authored=True,
        engine=engine,
    )
    return result


def replay(directory=DATA, *, reverse=False):
    path = directory / "first-result.json"
    budget.require(budget.file_hash(path) == FIRST, "First measurement drift")
    result = measure(directory, reverse=reverse)
    budget.require(result == json.loads(path.read_bytes()), "Controlled ranking drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = budget.ROOT / "reports/sqlparse-generator-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in (
        result["upstream_and_projections"] | {"authored": result["authored"]}
    ).items():
        print(name, "reviewed unchanged K=1", row["reviewed_unchanged_budgets"]["1"]["picks"])
    print(path)


if __name__ == "__main__":
    main()
