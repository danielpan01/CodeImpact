"""Reproduce the first fresh package export-list ranking from local data."""

import argparse
import ast
import json
import re
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file, validate_inputs
from scripts.evaluate_real_bound_alias import competition, evidence
from scripts.frozen_v8 import export_list_analyzer, module_fixture_analyzer
from scripts.search_fixture_receivers import git

DATA = ROOT / "datasets/real-export-list-v1"
FREEZE = "d367c6b62a4b4dfeabcd944cc0b4df45ed0d6243e040d273bf3d3d0a8439ea52"
FIRST = "b51a7ac9d6b7cb0ac9e0ed88d451ef7772b6b4a0a7af6fe578d2283a6d498849"
ENGINES = {
    "predecessor": ("0c5045d9a5655894cba40378b3581dbb8cf7117a", module_fixture_analyzer),
    "merged": ("2c7f5de9e337e497c67bca4971d7038f8bbe4b8a", export_list_analyzer),
}
PACKAGE = "multidict/__init__.py"
READER = "tests/test_multidict.py::test_exposed_names"
BYPASS = "tests/test_abc.py::test_abc_inheritance"


def check_engines(freeze):
    """The archived entry is byte-identical to the predecessor's analyzer."""
    for kind, (revision, engine) in ENGINES.items():
        pin = freeze["engines"][kind]
        require(pin["revision"] == revision, "Engine revision drift")
        for name, source in pin["sources"].items():
            path = source["path"]
            # Only the merged entry has moved since the freeze. Verify the
            # archived bytes against both original hashes before running it.
            if kind == "merged" and name == "src/codeimpact/analyzer.py":
                path = "scripts/frozen_v8/export_list_analyzer.py"
            runtime = safe_file(ROOT, path)
            require(
                file_hash(runtime) == source["sha256"] == freeze["runtime_sha256"][source["path"]],
                f"Engine source drift: {name}",
            )
            if name == "src/codeimpact/analyzer.py":
                require(runtime == Path(engine.__file__).resolve(), "Analyzer entry drift")


def check_search(ledger, protocol, mirrors=None):
    """Check the stopping point and optionally reconstruct history from bare objects."""
    order = re.findall(r"^\d+\. ([\w/-]+)$", protocol, re.M)
    searches = ledger["searches"]
    selected = ledger["selected"]
    require(
        bool(searches)
        and [s["repository"] for s in searches] == order[: len(searches)]
        and searches[-1]["repository"] == selected["repository"]
        and 0 < len(searches[-1]["pairs"]) == selected["position"]
        and ledger["budget_per_repository"] == 300,
        "Search order or stopping point drift",
    )
    selection = searches[-1]["pairs"][-1]
    for search in searches:
        pairs = search["pairs"]
        require(0 < len(pairs) <= 300, "Search budget exceeded")
        head = search["start"]
        for pair in pairs:
            require(
                pair["head"] == head
                and pair["reason"].strip()
                and pair["reason"].startswith("Selected.") == (pair is selection),
                "Invalid search chain",
            )
            head = pair["base"]
        if mirrors:
            repo = mirrors / (search["repository"].split("/")[1] + ".git")
            history = (
                git(
                    repo,
                    "rev-list",
                    "--first-parent",
                    "--max-count=301",
                    "--before=" + ledger["cutoff"],
                    search["default_tip"],
                )
                .decode()
                .splitlines()
            )
            expected = [search["start"], *(p["base"] for p in pairs)]
            if search is searches[-1]:
                history = history[: len(expected)]
            require(history == expected, "First-parent history drift")
            for pair in pairs:
                paths = (
                    git(
                        repo,
                        "diff",
                        "--no-renames",
                        "--no-textconv",
                        "--no-ext-diff",
                        "--name-only",
                        "-z",
                        pair["base"],
                        pair["head"],
                    )
                    .decode()
                    .split("\0")
                )
                require(
                    [p for p in paths if p.endswith("/__init__.py")] == pair["initializers"],
                    "Initializer inventory drift",
                )
    return selection


def check_case(case, review, pair, license_text):
    """Check the review against the two captures before constructing either projection."""
    require(
        review["status"] == "source drafts"
        and review["independent_review"] == "pending"
        and review["unreviewed"] == [],
        "Review status drift",
    )
    inventories = []
    exports = []
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == pair[side] and receipt["license"]["text"] == license_text,
            "Selected revision or license drift",
        )
        inventories.append(
            {
                f["path"]: (f["mode"], f["sha"])
                for f in receipt["tree"]["tree"]
                if f["type"] != "tree"
            }
        )
        files = case["inputs"][side]["files"]
        for span in review["ranges"].values():
            start, end = span[side]
            require(1 <= start <= end <= len(files[span["path"]].splitlines()), "Invalid range")
        (assignment,) = [
            stmt
            for stmt in ast.parse(files[PACKAGE]).body
            if isinstance(stmt, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "__all__" for t in stmt.targets)
        ]
        require(
            isinstance(assignment.value, ast.Tuple)
            and all(
                isinstance(n, ast.Constant) and isinstance(n.value, str)
                for n in assignment.value.elts
            )
            and [assignment.lineno, assignment.end_lineno] == review["ranges"]["exports"][side],
            "Invalid export declaration",
        )
        exports.append([n.value for n in assignment.value.elts])
    base, head = inventories
    changed = sorted(p for p in base.keys() | head.keys() if base.get(p) != head.get(p))
    require(
        changed == pair["changed_paths"]
        and [p for p in changed if p.endswith(".py")] == pair["production"] == [PACKAGE]
        and exports[0] != exports[1]
        and sorted(exports[0]) == sorted(exports[1]),
        "Unexpected projection or export change",
    )
    records = review["records"]
    require(
        set(records) == set(case["discovery"]["head"]["discovered_ids"])
        and all(
            r["trace"] and set(r["trace"]) <= review["ranges"].keys() and r["direct_edit"] is False
            for r in records.values()
        )
        and records[READER]["label"] == "affected"
        and records[BYPASS]["label"] == "unaffected",
        "Invalid source review",
    )


def inputs(directory, reverse=False, mirrors=None):
    require(file_hash(safe_file(directory, "freeze.json")) == FREEZE, "Freeze drift")
    freeze = read(directory, "freeze.json")
    for name, sha in freeze["inputs"].items():
        require(file_hash(safe_file(directory, name)) == sha, f"Input drift: {name}")
    check_engines(freeze)
    ledger = read(directory, "search.json")
    pair = check_search(ledger, (directory / "PROTOCOL.md").read_text(), mirrors)
    case = read(directory, "case.json")
    review = read(directory, "labels.json")
    require(case["repository"] == ledger["selected"]["repository"], "Repository drift")
    check_case(case, review, pair, (directory / "LICENSE").read_text())
    settings = freeze["settings"]
    request, trees = validate_inputs(case, review["records"], settings)
    require(case["discovery"]["base"] == case["discovery"]["head"], "Inventory drift")
    projection = request.model_copy(deep=True)
    projection.head.files = request.base.files | {PACKAGE: request.head.files[PACKAGE]}
    require(projection == request, "Unexpected companion edit")
    requests = {"full": request, "production_only": projection}
    if reverse:
        for req in requests.values():
            for snapshot in (req.base, req.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
    labels = {sid: r["label"] for sid, r in review["records"].items()}
    return requests, trees, settings, labels


def measure(directory=DATA, *, reverse=False, mirrors=None):
    requests, trees, settings, labels = inputs(directory, reverse, mirrors)
    results = {}
    engines = {}
    for key, (revision, engine) in ENGINES.items():
        digests = {}
        for scope, request in requests.items():
            graph = evidence(request, engine.analyze, settings, trees, indexer=engine.build_index)
            rows = graph["witnesses"]
            require(rows.keys() <= labels.keys(), "Unknown recommended test")
            require(all(r["kind"] != "direct" for r in rows.values()), "Unexpected direct edit")
            # Every definition is unchanged, so a single ranking covers both populations.
            ranking = competition(labels, rows)
            ids = ranking["ranked_ids"]
            ranks = {sid: ids.index(sid) + 1 if sid in ids else None for sid in (READER, BYPASS)}
            report = graph | {"ranking": ranking, "ranks": ranks}
            digest = graph["report_sha256"]
            require(results.setdefault(digest, report) == report, "Inconsistent stable report")
            digests[scope] = digest
        require(digests["full"] == digests["production_only"], "Identical input drift")
        engines[key] = {"revision": revision, "reports": digests}
    old, new = [results[engines[k]["reports"]["full"]]["ranking"]["budgets"] for k in ENGINES]
    changes = {
        k: {
            "added": [i for i in new[k]["picks"] if i not in old[k]["picks"]],
            "displaced": [i for i in old[k]["picks"] if i not in new[k]["picks"]],
        }
        for k in old
    }
    return {
        "freeze_sha256": FREEZE,
        "engines": engines,
        "reports": results,
        "unchanged_equals_whole_head": True,
        "unreviewed": [],
        "budget_changes": changes,
    }


def replay(directory=DATA, *, reverse=False, mirrors=None):
    require(
        file_hash(safe_file(directory, "first-result.json")) == FIRST, "First measurement drift"
    )
    result = measure(directory, reverse=reverse, mirrors=mirrors)
    require(result == read(directory, "first-result.json"), "Ranking or evidence drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--mirrors", type=Path, help="Also verify history from local bare repos")
    args = parser.parse_args()
    result = replay(reverse=args.reverse, mirrors=args.mirrors)
    output = ROOT / "reports/real-export-list-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, engine in result["engines"].items():
        for scope, digest in engine["reports"].items():
            report = result["reports"][digest]
            print(name, scope, digest, report["ranks"])
    for digest, report in result["reports"].items():
        ranking = report["ranking"]
        print(digest, ranking["uncapped"]["counts"])
        for k, row in ranking["budgets"].items():
            print(
                "K=" + k,
                row["picks"],
                "missed",
                row["missed_affected"],
                "uncertain",
                row["uncertain_picks"],
                "precision",
                row["precision"],
                "recall",
                row["recall"],
                result["budget_changes"][k],
            )
    print(output)
