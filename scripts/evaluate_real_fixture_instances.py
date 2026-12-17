"""Replay the first eligible Cacheout local-fixture change without upstream execution."""

import argparse
import ast
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_fixture_instances as ulid
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_real_bound_alias import competition
from scripts.search_fixture_receivers import git, inventory

DATA = budget.ROOT / "datasets/real-fixture-instances-v1"
FREEZE = "683f1a054e55318484928bcf3601abab389dd5c291e04616a9c5f702bc67a81c"
FIRST = "994924abb35da40cd16f7615ac039cde8506cb07796c395e4bf4b9e9b3a0d890"
ENGINES = {
    "predecessor": ("41420bf07f20e4b324516e0e6c7204ca2f5e8abe", ulid.audit.analyzer),
    "merged": ("39cbf83ca459101abea0fe6301bd26e7da973adf", ulid.analyzer),
}
CLIENT = "tests/test_cache.py"
OWNER = "src/cacheout/cache.py"
POSITIVE = CLIENT + "::test_cache_delete_many"
SIBLING = CLIENT + "::test_cache_add"
METHOD = OWNER + "::Cache.set_many"


def check_search(ledger, mirror=None):
    """The ledger is hash-pinned. Optionally verify the walk against local bare objects."""
    pairs = ledger["pairs"]
    require(
        ledger["repository"] == "dgilland/cacheout"
        and len(pairs) == 60 <= ledger["budget"]
        and ledger["chosen"] == {"positive": POSITIVE, "sibling": SIBLING, "target": METHOD},
        "Selection drift",
    )
    chain = [ledger["start"]] + [p["base"] for p in pairs]
    for i, pair in enumerate(pairs):
        reason = pair["reason"]
        require(
            pair["head"] == chain[i]
            and reason.strip()
            and reason.startswith("Selected.") == (i == len(pairs) - 1),
            "Search order or stopping rule drift",
        )
    if mirror:
        start = git(
            mirror,
            "rev-list",
            "--first-parent",
            "-1",
            "--before=" + ledger["cutoff"],
            ledger["default_tip"],
        )
        history = git(mirror, "rev-list", "--first-parent", "-61", chain[0])
        require(
            start.decode().strip() == chain[0] and history.decode().splitlines() == chain,
            "First-parent history drift",
        )
        files, _ = inventory(mirror, chain[0])
        for pair in pairs:
            older, _ = inventory(mirror, pair["base"])
            changed = sorted(p for p in files.keys() | older.keys() if files.get(p) != older.get(p))
            require(changed == pair["python_changes"], "Screened file drift")
            files = older
    return pairs[-1]


def check_engines(freeze):
    hashes = freeze["runtime_sha256"]
    entry = "src/codeimpact/analyzer.py"
    archived = "scripts/frozen_v8/fixture_instances_analyzer.py"
    for path, sha in hashes.items():
        source = archived if path == entry else path
        require(
            budget.file_hash(budget.safe_file(budget.ROOT, source)) == sha, f"Engine drift: {path}"
        )
    for key, (revision, engine) in ENGINES.items():
        pin = freeze["engines"][key]
        source = archived if pin["entry"] == entry else pin["entry"]
        require(
            pin["revision"] == revision
            and pin["sha256"] == hashes[pin["entry"]]
            and Path(engine.__file__).resolve() == budget.ROOT / source,
            f"Engine identity drift: {key}",
        )


def inputs(*, reverse=False, mirror=None):
    freeze = pinned(DATA, "freeze.json", FREEZE)
    for name, sha in freeze["inputs"].items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == sha, f"Input drift: {name}")
    check_engines(freeze)
    case = budget.read(DATA, "case.json")
    review = budget.read(DATA, "labels.json")
    pair = check_search(budget.read(DATA, "search.json"), mirror)
    records = review["records"]
    request, trees = budget.validate_inputs(case, records, freeze["settings"])
    require(
        trees == (None, None)
        and case["repository"] == "dgilland/cacheout"
        and case["change_url"] == "https://github.com/dgilland/cacheout/commit/" + pair["head"],
        "Capture identity drift",
    )
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == pair[side]
            and receipt["license"]["text"].encode() == (DATA / "LICENSE.rst").read_bytes(),
            "Revision or license drift",
        )
    # Applying only the production edit to the base reproduces the entire head.
    require(
        request.base.files | {OWNER: request.head.files[OWNER]} == request.head.files
        and pair["python_changes"] == [OWNER]
        and request.base.files[OWNER] != request.head.files[OWNER]
        and case["discovery"]["base"] == case["discovery"]["head"]
        and not any(r["direct_edit"] for r in records.values()),
        "Production projection or test edit drift",
    )
    if reverse:
        for snap in (request.base, request.head):
            snap.files = dict(reversed(snap.files.items()))
    return request, freeze["settings"], review


def method_entry(request, edges):
    """Keep manual source expectations separate from typed graph evidence."""
    observations = {}
    for side, snapshot in (("before", request.base), ("after", request.head)):
        client = ast.parse(snapshot.files[CLIENT])
        (fn,) = [
            n
            for n in client.body
            if isinstance(n, ast.FunctionDef) and n.name == POSITIVE.split("::")[1]
        ]
        call = fn.body[1]
        target = budget.definition_lines(ast.parse(snapshot.files[OWNER]), "Cache.set_many")
        require(
            ast.get_docstring(fn) is not None
            and ast.unparse(call) == "cache.set_many(items)"
            and call.lineno == call.end_lineno == 290
            and target == (317, 326),
            "Source invocation or method drift",
        )
        sites = []
        for edge in edges.values():
            if edge["source"] not in (POSITIVE, SIBLING) or edge["target"] != METHOD:
                continue
            require(
                edge["source"] == POSITIVE and edge["kind"] == "call",
                "Unexpected sibling or method edge",
            )
            for site in edge[side]:
                loc, dst = site["location"], site["target_location"]
                require(
                    (loc["path"], loc["line"], loc["end_line"]) == (CLIENT, 290, 290)
                    and (dst["path"], dst["line"], dst["end_line"]) == (OWNER, *target),
                    "Method entry evidence drift",
                )
                sites.append(site)
        observations[side] = {
            "source_line": call.lineno,
            "target_range": list(target),
            "call_evidence": sites,
        }
    return observations


def summarize(request, records, graph):
    rows = graph["witnesses"]
    edges = graph["evidence_edges"]
    labels = {sid: r["label"] for sid, r in records.items()}
    require(
        rows.keys() <= labels.keys() and all(r["kind"] != "direct" for r in rows.values()),
        "Unknown or directly edited pick",
    )
    view = competition(labels, rows)
    ranked = view["ranked_ids"]
    used = {eid for r in rows.values() for eid in r["evidence_edges"]}
    used.update(eid for eid, edge in edges.items() if edge["source"] in (POSITIVE, SIBLING))
    return {
        **view,
        "report_sha256": graph["report_sha256"],
        "witnesses": rows,
        "evidence_edges": {k: edges[k] for k in sorted(used)},
        "method_entry": method_entry(request, edges),
        "ranks": {
            sid: ranked.index(sid) + 1 if sid in ranked else None for sid in (POSITIVE, SIBLING)
        },
    }


def comparison(request, review, graphs):
    runs = {key: summarize(request, review["records"], graph) for key, graph in graphs.items()}
    changes = {}
    for k, old in runs["predecessor"]["budgets"].items():
        prior = old["picks"]
        current = runs["merged"]["budgets"][k]["picks"]
        changes[k] = {
            "entered": [s for s in current if s not in prior],
            "displaced": [s for s in prior if s not in current],
        }
    return {
        "freeze_sha256": FREEZE,
        "review": review["review"],
        "independent_review": review["independent_review"],
        "runtime": review["runtime"],
        "direct_edits": [],
        "populations": ["whole_head", "unchanged"],
        "projections": ["full", "production_only"],
        "target": METHOD,
        "engines": runs,
        "changes": changes,
    }


def replay(*, reverse=False, mirror=None):
    expected = pinned(DATA, "first-result.json", FIRST)
    request, settings, review = inputs(reverse=reverse, mirror=mirror)
    graphs = {
        key: ulid.capture(engine, request, settings)[1] for key, (_, engine) in ENGINES.items()
    }
    result = comparison(request, review, graphs)
    require(result == expected, "Cacheout measurement drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--mirror", type=Path, help="Optional local bare Cacheout history")
    args = parser.parse_args()
    result = replay(reverse=args.reverse, mirror=args.mirror)
    output = budget.ROOT / "reports/real-fixture-instances-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, run in result["engines"].items():
        print(name, run["ranks"], run["uncapped"]["counts"])
        for k, row in run["budgets"].items():
            print(f"K={k}", row["picks"], "missed", row["missed_affected"], result["changes"][k])
    print(output)
