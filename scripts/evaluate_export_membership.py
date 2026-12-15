"""Compare membership-read evidence against the frozen Multidict first measurement."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import export_membership_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_export_list as ulid
from scripts import evaluate_real_export_list as previous
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file, stable_digest
from scripts.evaluate_real_bound_alias import competition, evidence
from scripts.frozen_v8 import export_membership_analyzer as analyzer

DATA = ROOT / "datasets/export-membership-v1"
TRANSITION = ROOT / "benchmarks/export-membership-v1-preservation.json"
ENGINE = "b5e517a9da4e524ff1a5593014fc424f92d9035304b313f4a87d75a6184fdc1d"
FIRST = "644816d2e98fe7d211421c1585719902c05acc95c7826771a6a77f9e3d4ddbac"
READER = previous.READER
BYPASS = previous.BYPASS
TARGET = previous.PACKAGE + "::<module>"


def verify_graph(request, trees, settings, old, new):
    prior, current = [
        engine.analyze(request, **settings, vendor_trees=trees)
        for engine in (previous.export_list_analyzer, analyzer)
    ]
    edges = {e.id: e for e in prior.edges}
    graph = {e.id: e for e in current.edges}
    added = graph.keys() - edges.keys()
    require(
        stable_digest(prior) == old["report_sha256"]
        and stable_digest(current) == new["report_sha256"]
        and current.schema_version == prior.schema_version
        and current.nodes == prior.nodes
        and current.changed == prior.changed
        and current.removed == prior.removed
        and current.impacted == prior.impacted
        and current.warnings == prior.warnings
        and len(added) == 1
        and all(graph.get(k) == edge for k, edge in edges.items()),
        "Unexpected graph drift",
    )
    (eid,) = added
    edge = graph[eid]
    row = new["witnesses"][READER]
    require(
        (edge.source, edge.kind, edge.target, edge.revision) == (READER, "module", TARGET, "both")
        and row["evidence_edges"] == [eid]
        and row["evidence_path"] == [READER, TARGET]
        and row["score"] == 50
        and row["kind"] == "conservative",
        "Expected only the membership read",
    )
    for sites, assignment, end in ((edge.before, 13, 59), (edge.after, 14, 60)):
        (site,) = sites
        require(
            (site.location.path, site.location.line, site.location.end_line)
            == (READER.split("::")[0], 70, 70)
            and (
                site.target_location.path,
                site.target_location.line,
                site.target_location.end_line,
            )
            == (previous.PACKAGE, 1, end)
            and f"{previous.PACKAGE}:{assignment}" in site.text
            and "tests/conftest.py:84" in site.text,
            "Membership evidence range drift",
        )
    return {"retained_edges": len(edges), "added_edges": [eid]}


def compare(request, trees, settings, labels, old):
    new = evidence(request, analyzer.analyze, settings, trees, indexer=analyzer.build_index)
    before, after = old["witnesses"], new["witnesses"]
    require(
        before.keys() == after.keys()
        and {sid for sid in before if before[sid] != after[sid]} == {READER}
        and before[READER]["score"] == 40,
        "Unrelated selection or evidence drift",
    )
    graph = verify_graph(request, trees, settings, old, new)
    a, b = old["ranking"], competition(labels, after)
    require(a["uncapped"] == b["uncapped"], "Uncapped drift")
    budgets = {}
    for k, curr in b["budgets"].items():
        prev = a["budgets"][k]
        budgets[k] = {
            "before": prev,
            "after": curr,
            "entered": [i for i in curr["picks"] if i not in prev["picks"]],
            "displaced": [i for i in prev["picks"] if i not in curr["picks"]],
        }
    observed = [READER, BYPASS]
    edges = old["evidence_edges"] | new["evidence_edges"]
    used = {e for sid in observed for rows in (before, after) for e in rows[sid]["evidence_edges"]}
    return {
        "previous_sha256": old["report_sha256"],
        "report_sha256": new["report_sha256"],
        "graph": graph,
        "evidence_edges": {e: edges[e] for e in sorted(used)},
        "witnesses": {s: {"before": before[s], "after": after[s]} for s in observed},
        "ranks": {s: [r["ranked_ids"].index(s) + 1 for r in (a, b)] for s in observed},
        "uncapped": b["uncapped"]["counts"],
        "budgets": budgets,
    }


def measure(*, reverse=False):
    require(file_hash(TRANSITION) == ENGINE, "Membership preservation drift")
    pins = read(TRANSITION.parent, TRANSITION.name)
    require(
        pins["previous_receipt_sha256"] == file_hash(ulid.TRANSITION) == ulid.ENGINE,
        "Broken export list transition",
    )
    for path, sha in pins["current_sources_sha256"].items():
        current = file_hash(safe_file(ROOT, path))
        require(export_membership_source_hash(ROOT, path, current) == sha, f"Engine drift: {path}")
        if path == "src/codeimpact/analyzer.py":
            require(file_hash(Path(analyzer.__file__)) == sha, "Archived membership entry drift")
    baseline = previous.replay(reverse=reverse)
    requests, trees, settings, labels = previous.inputs(previous.DATA, reverse)
    digests = baseline["engines"]["merged"]["reports"]
    projections = {
        scope: compare(req, trees, settings, labels, baseline["reports"][digests[scope]])
        for scope, req in requests.items()
    }
    require(projections["full"] == projections["production_only"], "Projection drift")
    return {
        "engine_receipt_sha256": ENGINE,
        "freeze_sha256": previous.FREEZE,
        "previous_result_sha256": previous.FIRST,
        "unreviewed": baseline["unreviewed"],
        "unchanged_equals_whole_head": True,
        "projections": projections,
    }


def replay(*, reverse=False):
    require(file_hash(safe_file(DATA, "successor.json")) == FIRST, "Membership receipt drift")
    result = measure(reverse=reverse)
    require(result == read(DATA, "successor.json"), "Membership ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = ROOT / "reports/export-membership-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for scope, projection in result["projections"].items():
        print(scope, projection["ranks"], projection["uncapped"])
        for k, delta in projection["budgets"].items():
            row = delta["after"]
            print(
                f"K={k}",
                row["picks"],
                "missed",
                row["missed_affected"],
                "displaced",
                delta["displaced"],
                "precision",
                row["precision"],
                "recall",
                row["recall"],
            )
    print(output)
