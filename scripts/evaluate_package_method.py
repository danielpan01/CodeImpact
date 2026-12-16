"""Compare the package-method resolver with the frozen ULID ranking."""

import argparse
import hashlib
import json
from pathlib import Path

from codeimpact.fresh_evaluate import package_method_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_real_bound_alias as original
from scripts.frozen_v8 import package_method_analyzer as analyzer
from scripts.frozen_v8 import package_methods

budget = original.budget
DATA = budget.ROOT / "datasets/package-method-v1"
TRANSITION = budget.ROOT / "benchmarks/package-method-v1-preservation.json"
ENGINE = "4ac6f8abc5279c489004ed0e416a97938a25c53b79446b0775b4cda93831defd"
FIRST = "f79ae933b84faac866777cdec2072f035b0ee477d29a1ba107daa13aff0e726e"
CLIENT = "tests/test_bugs.py"
PREFIX = CLIENT + "::test_github_issue_"
CALLERS = {PREFIX + "452": 49, PREFIX + "463": 60}
BYPASS = PREFIX + "58"


def verify_graph(req, settings, old, new, *, engines, callers, client):
    prior, current = [
        engine.analyze(req, **settings, vendor_trees=(None, None)) for engine in engines
    ]
    edges = {edge.id: edge for edge in prior.edges}
    graph = {edge.id: edge for edge in current.edges}
    extra = graph.keys() - edges.keys()
    require(
        budget.stable_digest(prior) == old["report_sha256"]
        and budget.stable_digest(current) == new["report_sha256"]
        and current.schema_version == prior.schema_version
        and current.nodes == prior.nodes
        and current.changed == prior.changed
        and current.removed == prior.removed
        and current.impacted == prior.impacted
        and all(graph.get(k) == edge for k, edge in edges.items())
        and len(extra) == len(callers)
        and {graph[k].source for k in extra} == callers.keys(),
        "Unexpected graph change",
    )
    for eid in extra:
        edge = graph[eid]
        sid = edge.source
        row = new["witnesses"][sid]
        require(
            edge.kind == "call"
            and edge.revision == row["path_revision"] == "both"
            and edge.target == original.METHOD
            and row["kind"] == "resolved"
            and row["evidence_edges"] == [eid]
            and row["evidence_path"] == [sid, original.METHOD],
            "Unexpected package method witness",
        )
        for items, end in ((edge.before, 63), (edge.after, 62)):
            (site,) = items
            require(
                (site.location.path, site.location.line, site.location.end_line)
                == (client, callers[sid], callers[sid])
                and (
                    site.target_location.path,
                    site.target_location.line,
                    site.target_location.end_line,
                )
                == ("ulid/api/api.py", 51, end),
                "Invocation or method range drift",
            )
    cleared = {f"Unresolved call api.new: {client}:{line}" for line in callers.values()}
    require(
        set(prior.warnings) - set(current.warnings) == cleared
        and not set(current.warnings) - set(prior.warnings),
        "Unrelated diagnostic drift",
    )
    return {
        "retained_edges": len(edges),
        "added_edges": sorted(extra),
        "cleared_warnings": sorted(cleared),
    }


def compare(scope, req, settings, records, old):
    new = original.evidence(
        req, analyzer.analyze, settings, (None, None), indexer=analyzer.build_index
    )
    prior, rows = old["witnesses"], new["witnesses"]
    require(
        rows.keys() == prior.keys()
        and {sid for sid in rows if prior[sid] != rows[sid]} == CALLERS.keys()
        and all(prior[sid]["kind"] == "conservative" for sid in CALLERS)
        and rows[BYPASS]["kind"] == "conservative",
        "Unrelated selection or evidence drift",
    )
    graph = verify_graph(
        req,
        settings,
        old,
        new,
        engines=(original.analyzer, analyzer),
        callers=CALLERS,
        client=CLIENT,
    )
    return delta(scope, records, old, new, [*CALLERS, BYPASS], graph)


def delta(scope, records, old, new, observed, graph):
    prior, rows = old["witnesses"], new["witnesses"]
    witnesses = {sid: {"before": prior[sid], "after": rows[sid]} for sid in observed}
    all_edges = old["evidence_edges"] | new["evidence_edges"]
    used = {k for pair in witnesses.values() for w in pair.values() for k in w["evidence_edges"]}
    result = {
        "previous_sha256": old["report_sha256"],
        "report_sha256": new["report_sha256"],
        "graph": graph,
        "witnesses": witnesses,
        "evidence_edges": {k: all_edges[k] for k in sorted(used)},
    }
    side = "head" if scope == "full" else "base"
    for view in ("unchanged", "whole_head"):
        labels = {
            i: r["label"]
            for i, r in records.items()
            if (not r["direct_edit"] if view == "unchanged" else r["spans"][side])
        }
        before = original.competition(labels, prior)
        after = original.competition(labels, rows)
        require(before["uncapped"] == after["uncapped"], "Uncapped selection drift")
        budgets = {}
        for k, curr in after["budgets"].items():
            prev = before["budgets"][k]
            budgets[k] = {
                "before": prev,
                "after": curr,
                "entered": [i for i in curr["picks"] if i not in prev["picks"]],
                "displaced": [i for i in prev["picks"] if i not in curr["picks"]],
            }
        result[view] = {
            "uncapped": after["uncapped"]["counts"],
            "ranks": {
                sid: [before["ranked_ids"].index(sid) + 1, after["ranked_ids"].index(sid) + 1]
                for sid in observed
                if sid in labels
            },
            "budgets": budgets,
        }
    return result


def measure(*, reverse=False):
    require(budget.file_hash(TRANSITION) == ENGINE, "Package method preservation drift")
    pins = budget.read(TRANSITION.parent, TRANSITION.name)
    require(
        pins["previous_receipt_sha256"]
        == budget.file_hash(budget.ROOT / "benchmarks/bound-alias-v1-preservation.json"),
        "Broken alias transition",
    )
    # The archive redirects one import. Verify both original source hashes.
    redirect = b"from scripts.frozen_v8.package_methods import index_package_methods\n"
    prior = b"from codeimpact.package_methods import index_package_methods\n"
    anchor = b"from codeimpact.outer_generator import outer_paths, reached_edit\n"
    entry = Path(analyzer.__file__).read_bytes()
    restored = entry.replace(redirect, b"").replace(anchor, anchor + prior)
    sources = pins["current_sources_sha256"]
    require(
        entry.count(redirect) == 1
        and hashlib.sha256(restored).hexdigest() == sources["src/codeimpact/analyzer.py"]
        and budget.file_hash(Path(package_methods.__file__))
        == sources["src/codeimpact/package_methods.py"]
        and analyzer.index_package_methods is package_methods.index_package_methods,
        "Archived package method drift",
    )
    for path, sha in sources.items():
        current = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            package_method_source_hash(budget.ROOT, path, current) == sha, f"Engine drift: {path}"
        )
    baseline = original.replay(reverse=reverse)
    settings, records, requests = original.inputs(original.DATA, reverse)
    digests = baseline["engines"]["merged"]["reports"]
    return {
        "engine_receipt_sha256": ENGINE,
        "previous_result_sha256": original.FIRST,
        "freeze_sha256": original.FREEZE,
        "unreviewed": baseline["unreviewed"],
        "projections": {
            scope: compare(scope, req, settings, records, baseline["reports"][digests[scope]])
            for scope, req in requests.items()
        },
    }


def replay(*, reverse=False):
    path = budget.safe_file(DATA, "successor.json")
    require(budget.file_hash(path) == FIRST, "Package method result drift")
    result = measure(reverse=reverse)
    require(result == budget.read(DATA, path.name), "Package method ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/package-method-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, data in result["projections"].items():
        for view in ("unchanged", "whole_head"):
            print(scope, view, data[view]["ranks"])
            for k, delta in data[view]["budgets"].items():
                row = delta["after"]
                print(f"K={k}", row["picks"], "missed", row["missed_affected"])
    print(output)
