"""Replay the outer generator successor against the archived, controlled first result."""

import argparse
import hashlib
import json

from codeimpact.equality import body
from codeimpact.fresh_evaluate import outer_generator_source_hash
from scripts import evaluate_sqlparse_generator as baseline
from scripts.frozen_v8 import outer_generator_analyzer as analyzer
from scripts.frozen_v8.outer_generator import _test, outer_paths

budget = baseline.budget
DATA = budget.ROOT / "datasets/outer-generator-v1"
TRANSITION = budget.ROOT / "benchmarks/outer-generator-v1-preservation.json"
ENGINE = "da095f7ebb03b11e9518ee424d14057ab0ffea6680643c68b858aeaf1b9543c4"
AUTHORED_BASELINE = "b7657376135908cf1b0d506c84e44b28a62780834932f1176b9f4e44fee0d1ed"
AUTHORED_INPUT = "27232afa3814bca1daae84b5d64d67efbc932dcd7c0318ff12977e6c700df5cd"
FIRST = "4fed6325503bab8caaa5194db37d3566515ddd3b4a9e31120a62b831d3afc199"


def delta(old, new):
    before, after = old["witnesses"], new["witnesses"]
    return {
        "stable_report_sha256": new["stable_report_sha256"],
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed_witnesses": {
            sid: {"before": before[sid], "after": after[sid]}
            for sid in sorted(before.keys() & after.keys())
            if before[sid] != after[sid]
        },
        "edge_delta": {
            eid: edge
            for eid, edge in new["typed_edges"].items()
            if old["typed_edges"].get(eid) != edge
        },
        "source_trace": new["source_trace"],
        "all_head_budgets": new["all_head_budgets"],
        "reviewed_unchanged_budgets": new["reviewed_unchanged_budgets"],
    }


def trace(snapshot):
    index = analyzer.build_index(snapshot)
    result = {}
    for test, entry, target in sorted(outer_paths(index)):
        call, advance = _test(index.syntax[test])
        construct, toggle, returned = body(index.syntax[entry])
        result[test] = {
            "caller_path": index.nodes[test].path,
            "call_line": call.lineno,
            "advance_line": advance,
            "entry": entry,
            "construction_line": construct.lineno,
            "configuration_line": toggle.lineno,
            "return_line": returned.lineno,
            "target": target,
        }
    return result


def measure(*, reverse=False):
    budget.require(budget.file_hash(TRANSITION) == ENGINE, "Outer engine receipt drift")
    sources = json.loads(TRANSITION.read_bytes())["current_sources_sha256"]
    # The archived analyzer redirects exactly one import to the pinned helper.
    archive = budget.ROOT / "scripts/frozen_v8"
    raw = (archive / "outer_generator_analyzer.py").read_bytes()
    redirect = b"from scripts.frozen_v8.outer_generator import outer_paths, reached_edit\n"
    original_import = b"from codeimpact.outer_generator import outer_paths, reached_edit\n"
    next_import = b"from codeimpact.parameter_rows import ParameterRows\n"
    restored = raw.replace(redirect, b"").replace(next_import, original_import + next_import)
    budget.require(
        raw.count(redirect) == 1
        and hashlib.sha256(restored).hexdigest() == sources["src/codeimpact/analyzer.py"]
        and budget.file_hash(archive / "outer_generator.py")
        == sources["src/codeimpact/outer_generator.py"],
        "Archived outer generator engine drift",
    )
    for path, sha in sources.items():
        current = budget.file_hash(budget.safe_file(budget.ROOT, path))
        budget.require(
            outer_generator_source_hash(budget.ROOT, path, current) == sha, f"Engine drift: {path}"
        )
    budget.require(
        budget.file_hash(DATA / "authored.json") == AUTHORED_INPUT, "Authored input drift"
    )
    budget.require(
        budget.file_hash(DATA / "authored-baseline.json") == AUTHORED_BASELINE,
        "Authored baseline drift",
    )
    original = baseline.replay(reverse=reverse)
    changed = baseline.measure(reverse=reverse, engine=analyzer)
    budget.require(original["authored"] == changed["authored"], "Historical authored control drift")
    result = {
        "engine_receipt_sha256": ENGINE,
        "predecessor_sha256": baseline.FIRST,
        "authored_input_sha256": AUTHORED_INPUT,
        "authored_baseline_sha256": AUTHORED_BASELINE,
        "upstream_and_projections": {},
    }
    upstream = baseline.AnalysisRequest(
        label="upstream_full", **budget.read(baseline.DATA, "case.json")["inputs"]
    )
    data = budget.read(DATA, "authored.json")
    authored = baseline.AnalysisRequest(label="authored_outer", **data["inputs"])
    settings = budget.read(baseline.DATA, "freeze.json")["settings"]
    if reverse:
        for request in (upstream, authored):
            for snapshot in (request.base, request.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
    for name, pair in baseline.projections(upstream):
        old = original["upstream_and_projections"][name]
        new = changed["upstream_and_projections"][name]
        budget.require(
            old["labels"] == new["labels"] and old["unreviewed_ids"] == new["unreviewed_ids"],
            "Review universe drift",
        )
        result["upstream_and_projections"][name] = delta(old, new) | {
            "consumers": {side: trace(getattr(pair, side)) for side in ("base", "head")}
        }
    args = (authored, settings, data["labels"], set(data["labels"]))
    old = baseline.measure_pair(*args, authored=True)
    budget.require(
        old == budget.read(DATA, "authored-baseline.json"), "Predecessor authored ranking drift"
    )
    new = baseline.measure_pair(*args, authored=True, engine=analyzer)
    result["authored_outer"] = new | {
        "delta": delta(old, new),
        "consumers": {side: trace(getattr(authored, side)) for side in ("base", "head")},
    }
    return result


def replay(*, reverse=False):
    budget.require(budget.file_hash(DATA / "successor.json") == FIRST, "Successor receipt drift")
    result = measure(reverse=reverse)
    budget.require(result == budget.read(DATA, "successor.json"), "Outer generator replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    dest = budget.ROOT / "reports/outer-generator-v1.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, row in result["upstream_and_projections"].items():
        print(
            name,
            "witness changes",
            list(row["changed_witnesses"]),
            "reviewed K=1",
            row["reviewed_unchanged_budgets"]["1"]["picks"],
        )
    print("authored K=1", result["authored_outer"]["all_head_budgets"]["1"]["picks"])
    print(dest)
