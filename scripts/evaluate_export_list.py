"""Compare provider export-list evidence with the frozen module-fixture ranking."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import export_list_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_module_fixture as previous
from scripts.frozen_v8 import export_list_analyzer as analyzer

original = previous.original
budget = previous.budget
DATA = budget.ROOT / "datasets/export-list-v1"
TRANSITION = budget.ROOT / "benchmarks/export-list-v1-preservation.json"
ENGINE = "c60d114ab8437c1b3e5b3b2f511f8e0857802f98d8c1312cd522d5c59ecd51a8"
FIRST = "1d1230330958ce5e9997091a586262ce9247797d043f21efb170ee86d82ace70"
CLIENT = "tests/test_providers_package.py"
PACKAGE = "ulid/providers/__init__.py"
TARGET = PACKAGE + "::<module>"
READER = CLIENT + "::test_package_has_dunder_all"
CONTROLS = (
    original.BYPASS,
    CLIENT + "::test_package_has_default_provider",
    CLIENT + "::test_package_has_monotonic_provider",
)
CALLERS = (*previous.CALLERS, *previous.previous.CALLERS)


def verify_graph(req, settings, old, new):
    prior, current = [
        engine.analyze(req, **settings, vendor_trees=(None, None))
        for engine in (previous.analyzer, analyzer)
    ]
    edges = {e.id: e for e in prior.edges}
    graph = {e.id: e for e in current.edges}
    added = graph.keys() - edges.keys()
    require(
        budget.stable_digest(prior) == old["report_sha256"]
        and budget.stable_digest(current) == new["report_sha256"]
        and prior.nodes == current.nodes
        and prior.schema_version == current.schema_version
        and prior.changed == current.changed
        and prior.removed == current.removed
        and prior.impacted == current.impacted
        and prior.warnings == current.warnings
        and all(graph.get(k) == e for k, e in edges.items())
        and len(added) == 1,
        "Unexpected graph change",
    )
    (eid,) = added
    edge = graph[eid]
    row = new["witnesses"][READER]
    require(
        (edge.source, edge.target, edge.kind, edge.revision) == (READER, TARGET, "module", "both")
        and row["kind"] == "conservative"
        and row["score"] == 50
        and row["evidence_path"] == [READER, TARGET]
        and row["evidence_edges"] == [eid],
        "Unexpected export-list witness",
    )
    for items, line in ((edge.before, 14), (edge.after, 15)):
        (site,) = items
        require(
            (site.location.path, site.location.line, site.location.end_line) == (CLIENT, 16, 16)
            and (
                site.target_location.path,
                site.target_location.line,
                site.target_location.end_line,
            )
            == (PACKAGE, 1, line)
            and site.text == f"{CLIENT}:16 reads providers.__all__ assigned at {PACKAGE}:{line}",
            "Export-list range drift",
        )
    return {"retained_edges": len(edges), "added_edges": [eid], "cleared_warnings": []}


def compare(scope, req, settings, records, baseline):
    old, new = [
        original.evidence(req, engine.analyze, settings, (None, None), indexer=engine.build_index)
        for engine in (previous.analyzer, analyzer)
    ]
    prior, rows = old["witnesses"], new["witnesses"]
    require(
        old["report_sha256"] == baseline["report_sha256"]
        and prior.keys() == rows.keys()
        and {s for s in rows if prior[s] != rows[s]} == {READER}
        and prior[READER]["score"] == 40
        and all(rows[s]["kind"] == "conservative" for s in CONTROLS)
        and all(
            rows[s]["evidence_path"] == [s, original.METHOD] and rows[s]["score"] == 84
            for s in CALLERS
        ),
        "Unrelated witness or selection drift",
    )
    graph = verify_graph(req, settings, old, new)
    # The neighboring equality assertion is directly edited only in the
    # full pair. Keep its evidence without adding it to the unchanged ranks.
    result = previous.previous.delta(scope, records, old, new, [READER, *CONTROLS, *CALLERS], graph)
    neighbor = CLIENT + "::test_package_exposes_expected_interface"
    require(
        rows[neighbor]["kind"] == ("direct" if scope == "full" else "conservative"),
        "Neighbor evidence drift",
    )
    result["neighbor"] = rows[neighbor]
    for eid in rows[neighbor]["evidence_edges"]:
        result["evidence_edges"][eid] = new["evidence_edges"][eid]
    return result


def measure(*, reverse=False):
    require(budget.file_hash(TRANSITION) == ENGINE, "Export list preservation drift")
    pins = budget.read(TRANSITION.parent, TRANSITION.name)
    require(pins["previous_receipt_sha256"] == previous.ENGINE, "Broken module fixture transition")
    sources = pins["current_sources_sha256"]
    require(
        budget.file_hash(Path(analyzer.__file__)) == sources["src/codeimpact/analyzer.py"],
        "Archived export list entry drift",
    )
    for path, sha in sources.items():
        current = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(export_list_source_hash(budget.ROOT, path, current) == sha, f"Engine drift: {path}")
    baseline = previous.replay(reverse=reverse)
    settings, records, requests = original.inputs(original.DATA, reverse)
    return {
        "engine_receipt_sha256": ENGINE,
        "previous_result_sha256": previous.FIRST,
        "freeze_sha256": original.FREEZE,
        "unreviewed": baseline["unreviewed"],
        "projections": {
            scope: compare(scope, req, settings, records, baseline["projections"][scope])
            for scope, req in requests.items()
        },
    }


def replay(*, reverse=False):
    path = budget.safe_file(DATA, "successor.json")
    require(budget.file_hash(path) == FIRST, "Export list result drift")
    result = measure(reverse=reverse)
    require(result == budget.read(DATA, path.name), "Export list ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/export-list-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, data in result["projections"].items():
        for view in ("unchanged", "whole_head"):
            print(scope, view, "reader rank", data[view]["ranks"][READER])
            for k, delta in data[view]["budgets"].items():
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
