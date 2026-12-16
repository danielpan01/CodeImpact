"""Compare a guarded method loop against the frozen Trendspyg measurement."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import export_loop_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_export_membership as membership
from scripts import evaluate_trendspyg_membership as original
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file, stable_digest
from scripts.frozen_v8 import export_loop_analyzer as analyzer

DATA = ROOT / "datasets/export-loop-v1"
TRANSITION = ROOT / "benchmarks/export-loop-v1-preservation.json"
ENGINE = "b2a6aca38f7d469a8e3929ec042a7d41095f42c11ed1059d29096fbfac7a809f"
FIRST = "e3918b660ce3c514bae20bdd0b02bf284f35e4d2aa455e29cdb9a0d87d5461d3"
READER = original.READER
BYPASS = original.BYPASS
TARGET = original.INIT + "::<module>"


def check_engine():
    require(file_hash(TRANSITION) == ENGINE, "Loop preservation drift")
    pins = read(TRANSITION.parent, TRANSITION.name)
    require(
        pins["previous_receipt_sha256"] == file_hash(membership.TRANSITION) == membership.ENGINE,
        "Broken membership transition",
    )
    sources = pins["current_sources_sha256"]
    require(
        file_hash(Path(analyzer.__file__)) == sources["src/codeimpact/analyzer.py"],
        "Archived loop entry drift",
    )
    for path, sha in sources.items():
        actual = file_hash(safe_file(ROOT, path))
        require(export_loop_source_hash(ROOT, path, actual) == sha, f"Engine drift: {path}")


def verify_graph(request, settings, old, new):
    prior = original.export_membership_analyzer.analyze(request, **settings)
    current = analyzer.analyze(request, **settings)
    edges = {e.id: e for e in prior.edges}
    graph = {e.id: e for e in current.edges}
    added = graph.keys() - edges.keys()
    require(
        stable_digest(prior) == old["report_sha256"]
        and stable_digest(current) == new["report_sha256"]
        and prior.schema_version == current.schema_version
        and prior.nodes == current.nodes
        and prior.changed == current.changed
        and prior.removed == current.removed
        and prior.impacted == current.impacted
        and prior.warnings == current.warnings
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
        "Expected only the guarded membership read",
    )
    for sites, count, end in ((edge.before, 1, 105), (edge.after, 4, 109)):
        (site,) = sites
        require(
            (site.location.path, site.location.line, site.location.end_line)
            == (READER.split("::")[0], 226, 226)
            and (
                site.target_location.path,
                site.target_location.line,
                site.target_location.end_line,
            )
            == (original.INIT, 1, end)
            and f"{original.INIT}:73" in site.text
            and f"{count} of 4" in site.text,
            "Loop evidence drift",
        )
    return {"retained_edges": len(edges), "added_edges": [eid]}


def measure(*, reverse=False):
    check_engine()
    baseline = original.replay(reverse=reverse)
    old = baseline["reports"][baseline["engines"]["merged"]["report"]]
    request, settings, labels = original.inputs(reverse=reverse)
    new = original.evidence(
        request, analyzer.analyze, settings, (None, None), indexer=analyzer.build_index
    )
    before, after = old["witnesses"], new["witnesses"]
    require(
        before.keys() == after.keys() and {s for s in before if before[s] != after[s]} == {READER},
        "Selection or unrelated witness drift",
    )
    graph = verify_graph(request, settings, old, new)
    a, b = old["ranking"], original.competition(labels, after)
    require(a["uncapped"] == b["uncapped"], "Uncapped drift")
    budgets = {}
    for k, curr in b["budgets"].items():
        prev = a["budgets"][k]
        budgets[k] = {
            "before": prev,
            "after": curr,
            "entered": [s for s in curr["picks"] if s not in prev["picks"]],
            "displaced": [s for s in prev["picks"] if s not in curr["picks"]],
        }
    observed = (READER, BYPASS)
    edges = old["evidence_edges"] | new["evidence_edges"]
    used = {e for s in observed for rows in (before, after) for e in rows[s]["evidence_edges"]}
    return {
        "engine_receipt_sha256": ENGINE,
        "freeze_sha256": original.FREEZE,
        "previous_result_sha256": original.FIRST,
        "scope": baseline["scope"],
        "unchanged_equals_whole_head": True,
        "runtime_outcomes": None,
        "previous_sha256": old["report_sha256"],
        "report_sha256": new["report_sha256"],
        "graph": graph,
        "evidence_edges": {e: edges[e] for e in sorted(used)},
        "witnesses": {s: {"before": before[s], "after": after[s]} for s in observed},
        "ranks": {s: [r["ranked_ids"].index(s) + 1 for r in (a, b)] for s in observed},
        "uncapped": b["uncapped"]["counts"],
        "budgets": budgets,
    }


def replay(*, reverse=False):
    require(file_hash(safe_file(DATA, "successor.json")) == FIRST, "Loop receipt drift")
    result = measure(reverse=reverse)
    require(result == read(DATA, "successor.json"), "Loop ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = ROOT / "reports/export-loop-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(result["ranks"], result["uncapped"])
    for k, delta in result["budgets"].items():
        print(
            f"K={k}", delta["after"], "entered", delta["entered"], "displaced", delta["displaced"]
        )
    print(output)
