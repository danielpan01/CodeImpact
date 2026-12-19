"""Compare two validated paths without changing any recommendation or analyzer score."""

import argparse
import ast
import json
from itertools import islice, pairwise
from pathlib import Path

from codeimpact import analyzer
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_local_class_members as local
from scripts import evaluate_setup_properties as setup
from scripts import search_evidence_priority as search
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_real_v8 import metrics

DATA = budget.ROOT / "datasets/evidence-priority-v1"
FREEZE = "2aa8be4d98b5d4890c170e5640a0a4689705f786d9425b4be8a484f7c77cc90d"
FIRST = "2f320ead12970d0fc29e86a6564f19ac5a33832de2d94ce56e38b2985a32d091"


def check_search(ledger, case, mirror):
    run = ledger["screened"]
    rows = run["pairs"]
    require(
        ledger["cutoff"] == search.CUTOFF
        and ledger["limit"] == search.LIMIT
        and 0 < len(rows) <= search.LIMIT
        and run["repository"] == case["repository"]
        and all(x["base"] == y["head"] for x, y in pairwise(rows))
        and {str(i) for i, r in enumerate(rows[:-1], 1) if isinstance(r["screen"], dict)}
        == ledger["manual_exclusions"].keys()
        and "IntegerRGB" in rows[-1]["screen"]["assignments"]["src/webcolors.py"]
        and "hex_to_rgb" in rows[-1]["screen"]["functions"]["src/webcolors.py"],
        "Search order, exclusions or stop drift",
    )
    if mirror is not None:
        require(list(islice(search.pairs(mirror, run["tip"]), len(rows))) == rows, "History drift")
    return rows[-1]


def verify_trace(request, trace):
    """Audit the second use independently of the call at 73, under frozen source hashes."""
    bypass_bodies = []
    for side in ("base", "head"):
        files = getattr(request, side).files
        test = files[trace["reader"].split("::")[0]].splitlines()
        src = files[trace["fallback"].split("::")[0]].splitlines()
        control = files[trace["bypass"].split("::")[0]].splitlines()
        require(
            control[14] == "import webcolors"
            and control[218].strip() == "normalized = webcolors.normalize_hex(hex_value)"
            and control[219].strip() == "assert normalized == webcolors.name_to_hex(color)",
            "Bypass usage drift",
        )
        bypass_bodies.append(
            {
                n.name: [ast.dump(stmt) for stmt in n.body]
                for n in ast.parse("\n".join(src)).body
                if isinstance(n, ast.FunctionDef) and n.name in {"normalize_hex", "name_to_hex"}
            }
        )
        bind = src[trace[side]["binding"] - 1]
        start, end = trace[side]["operation"]
        factory = "collections.namedtuple" if side == "base" else "NamedTuple"
        require(
            bind.startswith(f"IntegerRGB = {factory}(")
            and "normalize_hex(hex_value)" in src[start - 1]
            and "return IntegerRGB(" in src[end - 1]
            and test[trace["import_line"] - 1] == "import webcolors"
            and test[trace["call"] - 1].strip() == "result = webcolors.hex_to_rgb(hex_value)"
            and test[trace["read"] - 1].strip() == "assert isinstance(result, webcolors.IntegerRGB)"
            and test[trace["assertion"] - 1].strip() == "assert triplet == result",
            "Independent read drift",
        )
        tree = ast.parse("\n".join(test))
        rows = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign) and n.lineno == 66)
        require(
            [
                [text.value, [v.value for v in rgb.elts]]
                for text, rgb in (row.elts for row in rows.value.elts)
            ]
            == trace["rows"],
            "Literal row drift",
        )
    require(
        len(bypass_bodies[0]) == 2 and bypass_bodies[0] == bypass_bodies[1],
        "Bypass implementation drift",
    )


def inputs(directory=DATA, *, reverse=False, mirror=None):
    freeze = pinned(directory, "freeze.json", FREEZE)
    for root, files in [(directory, freeze["inputs"]), (budget.ROOT, freeze["runtime_sha256"])]:
        for path, digest in files.items():
            require(budget.file_hash(budget.safe_file(root, path)) == digest, f"Drift: {path}")
    case = budget.read(directory, "case.json")
    review = budget.read(directory, "labels.json")
    trace = budget.read(directory, "trace.json")
    chosen = check_search(budget.read(directory, "search.json"), case, mirror)
    records = review["records"]
    request, trees = budget.validate_inputs(case, records, freeze["settings"])
    require(
        trees == (None, None)
        and not review["unreviewed"]
        and not any(r["direct_edit"] for r in records.values())
        and records[trace["reader"]]["label"] == "affected"
        and records[trace["bypass"]]["label"] == "unaffected",
        "Review scope drift",
    )
    for side, snapshot in (("base", request.base), ("head", request.head)):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == chosen[side]
            and receipt["license"]["text"].encode() == (directory / "LICENSE").read_bytes(),
            "Revision or license drift",
        )
        if reverse:
            snapshot.files = dict(reversed(snapshot.files.items()))
    verify_trace(request, trace)
    return request, freeze["settings"], records, trace


def score_path(edges, incoming, *, resolved, revision):
    """Score only connected, same-revision hops from a validated report."""
    require(
        edges
        and all(a.source != a.target for a in edges)
        and all(a.target == b.source for a, b in pairwise(edges)),
        "Disconnected path",
    )
    sides = [side for side in ("before", "after") if all(getattr(e, side) for e in edges)]
    require(
        sides and ("both" if len(sides) == 2 else sides[0]) == revision, "Invalid path revision"
    )
    require(
        all(e.kind == "call" if resolved else e.kind in {"module", "import"} for e in edges),
        "Invalid evidence kind",
    )
    sources = sorted(set(incoming))
    require(edges[-1].source in sources, "Missing incoming source")
    start = 90 if resolved else 50
    return {
        "evidence_path": [edges[0].source, *(e.target for e in edges)],
        "evidence_edges": [e.id for e in edges],
        "path_revision": revision,
        "incoming": sources,
        "start": start,
        "distance": len(edges),
        "score": min(100, max(1, start - 10 * len(edges) + min(10, len(sources)))),
    }


def paths(request, settings, report, readers, *, trace=None, control=None):
    # Match analyze()'s original reverse graph before test-specific edges are added.
    indexes = [
        analyzer.build_index(
            snapshot,
            policy=settings["policy"],
            reexports=False,
            fixtures=False,
            runtime_imports=settings["runtime_imports"],
            equality=False,
            fresh_methods=False,
        )
        for snapshot in (request.base, request.head)
    ]
    active = set(analyzer.propagation_changes(*indexes, report.changed))
    edges = {e.id: e for e in report.edges}
    lookup = {(e.source, e.target, e.kind): e for e in report.edges}
    rows = {r.symbol: r for r in report.recommendations}
    results = {}
    for sid in readers:
        rec = rows[sid]
        specific = [edges[eid] for eid in rec.evidence_edges]
        target = rec.evidence_path[-1]
        module = sid.split("::")[0] + "::<module>"
        fallback = [lookup[sid, module, "module"]]
        if trace:
            fallback.append(lookup[module, trace["fallback"], "import"])
            require(
                target == trace["specific"]
                and rec.path_revision == "both"
                and rec.distance == 1
                and fallback[-1].target in active
                and all(
                    getattr(fallback[-1], side)[0].location.line == trace["import_line"]
                    and getattr(specific[0], side)[0].location.line == trace["call"]
                    for side in ("before", "after")
                ),
                "Reader or import drift",
            )
            # An existing module-only recommendation independently exercises
            # this exact import hop in the full graph.
            require(
                any(
                    r.path_revision == "both"
                    and r.evidence_edges[-1:] == [fallback[-1].id]
                    and r.evidence_path[1:] == [module, trace["fallback"]]
                    for r in rows.values()
                ),
                "Unconfirmed fallback route",
            )
        else:
            # Includes the aggregate test-module path previously selected on AnyTree.
            prior, current = control["changed_witnesses"][sid]
            require(
                rec.model_dump(mode="json") == {k: v for k, v in current.items() if k != "kind"}
                and prior["evidence_edges"] == [fallback[0].id],
                "Control witness drift",
            )
        endpoint = fallback[-1].target
        require(
            target in active and endpoint in report.changed and target != endpoint,
            "Missing independent changed endpoint",
        )
        sources = {s for idx in indexes for s, t, _ in idx.edges if t == target}
        if not trace:
            # The data rules credit the initiating unchanged tests, not intermediate helpers.
            sources.update(
                e.source
                for e in report.edges
                if e.target == target
                and e.kind == "module"
                and e.source in rows
                and e.source not in report.changed
            )
        imports = {s for idx in indexes for s, t, _ in idx.edges if t == endpoint}
        a = score_path(specific, sources, resolved=bool(trace), revision=rec.path_revision)
        b = score_path(fallback, imports, resolved=False, revision="both")
        require(
            a["score"] == rec.score and (trace or b["score"] == prior["score"]),
            "Score reconstruction drift",
        )
        results[sid] = {
            "specific": a,
            "fallback": b,
            "fallback_seed": "ordinary" if endpoint in active else "aggregate",
        }
    return results


def compare(labels, scores, alternatives, direct):
    """Change priority alone. Count set changes even beyond the named budgets."""
    require(
        alternatives.keys() <= scores.keys() <= labels.keys()
        and all(labels[s] == "affected" for s in alternatives),
        "Invalid focal set",
    )

    def order(values):
        return sorted(values, key=lambda s: (-values[s], s))

    before, after = order(scores), order(scores | alternatives)
    swaps = {}
    losses = []
    for k in range(1, len(before) + 1):
        entering = sorted(set(after[:k]) - set(before[:k]))
        if not entering:
            continue
        leaving = sorted(set(before[:k]) - set(after[:k]))
        swaps[str(k)] = {
            "entered": {s: labels[s] for s in entering},
            "displaced": {s: labels[s] for s in leaving},
            "direct_edits": sorted(direct.intersection(entering + leaving)),
        }
        if any(s in alternatives for s in entering) and any(
            labels[s] == "unaffected" for s in leaving
        ):
            losses.append(k)
    first = int(next(iter(swaps))) if swaps else None
    budgets = {}
    for k in sorted(set(budget.BUDGETS) | ({first} if first else set())):
        a, b = [budget.score_picks(labels, ids[:k], k) for ids in (before, after)]
        budgets[str(k)] = {"both": a} if a == b else {"published": a, "diagnostic": b}
    return dict(
        published=before,
        diagnostic=after,
        ranks={s: [before.index(s) + 1, after.index(s) + 1] for s in alternatives},
        first_changed_cutoff=first,
        affected_lost_to_unaffected=losses,
        changes=swaps,
        budgets=budgets,
        uncapped=metrics(labels, set(scores))["counts"],
    )


def measure_case(request, settings, records, readers, *, trace=None, control=None):
    report, graph = capture(analyzer, request, settings)
    if control:
        require(graph["report_sha256"] == control["report_sha256"][1], "Control report drift")
    audited = paths(request, settings, report, readers, trace=trace, control=control)
    witnesses = graph["witnesses"]
    used = {eid for w in witnesses.values() for eid in w["evidence_edges"]}
    used.update(eid for pair in audited.values() for eid in pair["fallback"]["evidence_edges"])
    direct = {s for s, r in records.items() if r["direct_edit"]}
    require(
        witnesses.keys() <= records.keys()
        and direct == {s for s, w in witnesses.items() if w["kind"] == "direct"},
        "Unexpected selection",
    )
    out = {
        "report_sha256": graph["report_sha256"],
        "paths": audited,
        "witnesses": witnesses,
        "edges": {eid: graph["evidence_edges"][eid] for eid in sorted(used)},
        "direct": sorted(direct),
        "uncertain": sorted(s for s, r in records.items() if r["label"] == "uncertain"),
        "unreviewed": 0,
    }
    for name, excluded in (("unchanged", direct), ("whole_head", set())):
        labels = {s: r["label"] for s, r in records.items() if s not in excluded}
        scores = {s: w["score"] for s, w in witnesses.items() if s in labels}
        fallback = {s: p["fallback"]["score"] for s, p in audited.items()}
        floor = {s: max(scores[s], v) for s, v in fallback.items()}
        require(
            floor == fallback or scores | floor == scores, "Mixed direction needs separate view"
        )
        out[name] = compare(labels, scores, fallback, direct)
        out[name]["score_floor_matches"] = "published" if scores | floor == scores else "diagnostic"
    return out


def measure(*, reverse=False, mirror=None):
    request, settings, records, trace = inputs(reverse=reverse, mirror=mirror)
    result = measure_case(request, settings, records, [trace["reader"]], trace=trace)
    req, opts, review, old = setup.prior.inputs(reverse=reverse)
    tree = measure_case(
        req,
        opts,
        review["records"],
        old["readers"],
        control=pinned(setup.DATA, "successor.json", setup.FIRST),
    )
    req, opts, records = local.original.inputs(reverse=reverse)
    traits = measure_case(
        req,
        opts,
        records,
        [
            local.original.CONFIG + "::TestConfigContainers." + n
            for n in ("test_config_default", "test_config_default_deprecated")
        ],
        control=pinned(local.DATA, "successor.json", local.FIRST),
    )
    return dict(
        freeze_sha256=FREEZE,
        independent_review="pending",
        runtime="unmeasured",
        webcolors=result,
        anytree=tree,
        traitlets=traits,
    )


def replay(*, reverse=False, mirror=None):
    expected = pinned(DATA, "first-result.json", FIRST)
    actual = measure(reverse=reverse, mirror=mirror)
    require(actual == expected, "Evidence priority drift")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--mirror", type=Path, help="Optional local bare Webcolors repository")
    report = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/evidence-priority-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    for case in ("webcolors", "anytree", "traitlets"):
        for scope in ("unchanged", "whole_head"):
            view = report[case][scope]
            print(
                case,
                scope,
                view["ranks"],
                "first change",
                view["first_changed_cutoff"],
                "losses to unaffected",
                view["affected_lost_to_unaffected"],
            )
