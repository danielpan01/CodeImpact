"""Replay ordered provider list equality against the frozen data-read audit."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import export_equality_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_data_read_ties as audit
from scripts import evaluate_export_list as provider
from scripts import evaluate_package_method as package
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file, stable_digest
from scripts.frozen_v8 import export_equality_analyzer as analyzer

DATA = ROOT / "datasets/export-equality-v1"
TRANSITION = ROOT / "benchmarks/export-equality-v1-preservation.json"
ENGINE = "29d33488aedb361e89ea9cca2b10c8c6699241ed5658c7abb7122fd1e721f937"
FIRST = "24b3197241d2b99a58b0863abf11217d4ceaa2abceb00807b31f20d3b1c30262"
READER = provider.CLIENT + "::test_package_exposes_expected_interface"


def check_engine():
    require(file_hash(TRANSITION) == ENGINE, "Equality preservation drift")
    pins = read(TRANSITION.parent, TRANSITION.name)
    require(pins["previous_receipt_sha256"] == audit.loop.ENGINE, "Invalid loop predecessor")
    sources = pins["current_sources_sha256"]
    require(
        file_hash(Path(analyzer.__file__)) == sources["src/codeimpact/analyzer.py"],
        "Archived equality entry drift",
    )
    for path, sha in sources.items():
        actual = file_hash(safe_file(ROOT, path))
        require(
            export_equality_source_hash(ROOT, path, actual) == sha, f"Equality engine drift: {path}"
        )
    audit.loop.check_engine()
    # The membership freeze pins the shared resolver and all the surrounding code.
    audit.trend.check_engines(audit.pinned(audit.trend.DATA, "freeze.json", audit.trend.FREEZE))


def verify_graph(pair, settings, old, new, full):
    prior, current = [e.analyze(pair, **settings) for e in (audit.analyzer, analyzer)]
    old_edges = {e.id: e for e in prior.edges}
    edges = {e.id: e for e in current.edges}
    added = edges.keys() - old_edges.keys()
    compare_fields = {"edges", "recommendations", "stats"}
    require(
        stable_digest(prior) == old["report_sha256"]
        and stable_digest(current) == new["report_sha256"]
        and prior.model_dump(exclude=compare_fields) == current.model_dump(exclude=compare_fields)
        and len(added) == 1
        and all(edges.get(k) == v for k, v in old_edges.items()),
        "Unexpected graph drift",
    )
    (eid,) = added
    edge = edges[eid]
    require(
        (edge.source, edge.target, edge.kind, edge.revision)
        == (READER, provider.TARGET, "module", "both"),
        "Wrong export equality dependency",
    )
    for sites, line, answer in ((edge.before, 14, True), (edge.after, 15, full)):
        (site,) = sites
        loc, target = site.location, site.target_location
        require(
            (loc.path, loc.line, loc.end_line) == (provider.CLIENT, 23, 23)
            and (target.path, target.line, target.end_line) == (provider.PACKAGE, 1, line)
            and site.text
            == f"{provider.CLIENT}:23 reads providers.__all__ "
            f"assigned at {provider.PACKAGE}:{line}, ordered list equality is {answer}",
            "Equality source or ordered comparison drift",
        )
    witness = new["witnesses"][READER]
    if full:
        require(
            witness["kind"] == "direct"
            and witness["evidence_path"] == [READER]
            and witness["score"] == 90,
            "Lost direct edit",
        )
    else:
        require(
            witness["kind"] == "conservative"
            and witness["evidence_edges"] == [eid]
            and witness["path_revision"] == "both"
            and witness["score"] == 50,
            "Missing production-only read",
        )
    # Record the read even where the directly edited test wins.
    return {"retained_edges": len(old_edges), "added_edge": edge.model_dump(mode="json")}


def compare(scope, pair, settings, records, reference):
    full = scope == "full"
    old, new = [
        audit.evidence(pair, e.analyze, settings, (None, None), indexer=e.build_index)
        for e in (audit.analyzer, analyzer)
    ]
    prior, rows = old["witnesses"], new["witnesses"]
    require(
        old["report_sha256"] == reference["stable_report_sha256"]
        and prior.keys() == rows.keys()
        and {s for s in prior if prior[s] != rows[s]} == (set() if full else {READER}),
        "Prior report or unrelated witness drift",
    )
    graph = verify_graph(pair, settings, old, new, full)
    observed = [READER, provider.READER, *provider.CONTROLS, *provider.CALLERS]
    result = package.delta(scope, records, old, new, observed, graph)
    # The neighboring list assertion is edited upstream and is therefore
    # outside the common unchanged population on both projections.
    for view in ("unchanged", "whole_head"):
        for k, row in result[view]["budgets"].items():
            frozen = reference["views"][view]["budgets"][k]
            require(
                all(frozen[key] == value for key, value in row["before"].items()),
                "Budget predecessor drift",
            )
    return result


def measure(*, reverse=False):
    check_engine()
    baseline = audit.pinned(audit.DATA, "first-result.json", audit.FIRST)
    settings, records, pairs = audit.ulid.inputs(audit.ulid.DATA, reverse)
    return {
        "engine_receipt_sha256": ENGINE,
        "previous_result_sha256": audit.FIRST,
        "freeze_sha256": audit.ulid.FREEZE,
        "projections": {
            scope: compare(scope, pair, settings, records, baseline["cases"]["ulid_" + scope])
            for scope, pair in pairs.items()
        },
    }


def replay(*, reverse=False):
    expected = audit.pinned(DATA, "successor.json", FIRST)
    result = measure(reverse=reverse)
    require(result == expected, "Export equality replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = ROOT / "reports/export-equality-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for name, case in result["projections"].items():
        for scope in ("unchanged", "whole_head"):
            view = case[scope]
            print(name, scope, "reader rank", view["ranks"].get(READER, "outside population"))
            for k, delta in view["budgets"].items():
                print(
                    f"K={k}",
                    delta["after"],
                    "entered",
                    delta["entered"],
                    "displaced",
                    delta["displaced"],
                )
    print(output)
