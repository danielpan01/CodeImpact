"""Offline ULID comparison after the single-module bound-method search."""

import argparse
import ast
import hashlib
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_local_receiver as previous
from scripts.evaluate_branch_ranking import evidence
from scripts.evaluate_real_v8 import metrics
from scripts.frozen_v8 import bound_alias_analyzer as analyzer
from scripts.search_fixture_receivers import git

DATA = budget.ROOT / "datasets/real-bound-alias-v1"
FREEZE = "995dfe1c7c6d841e87affecd0c2e25a54fa5d10d142e2cc1a684e35ee27b8cbc"
FIRST = "5168a693a8772b11f0b8bf99cddc01235fd37e927cfcac204fb47f0a9520a6f7"
ENGINES = {
    "predecessor": ("c52e995118b8d23630e9e8ddc1e9fa25a458b6b6", previous.analyzer),
    "merged": ("54d54a0dd6f2307a5c936b59338a9c7568d85280", analyzer),
}
FOCAL = "tests/test_api_package.py::test_new_returns_ulid_instance"
BYPASS = "tests/test_api_package.py::test_package_has_dunder_all"
METHOD = "ulid/api/api.py::Api.new"


def check_engines(freeze):
    # Only the merged entry moved. Hash the byte-identical archive against
    # the original pin, and require that it is the module we actually run.
    entry_path = "src/codeimpact/analyzer.py"
    archive = "scripts/frozen_v8/bound_alias_analyzer.py"
    for path, sha in freeze["runtime_sha256"].items():
        path = archive if path == entry_path else path
        require(
            budget.file_hash(budget.safe_file(budget.ROOT, path)) == sha, f"Engine drift: {path}"
        )
    for key, (revision, engine) in ENGINES.items():
        pin = freeze["engines"][key]
        require(pin["revision"] == revision, "Revision drift")
        sources = pin["sources"]
        entry = sources["src/codeimpact/analyzer.py"]
        expected = archive if key == "merged" else entry["path"]
        require(Path(engine.__file__).resolve() == budget.ROOT / expected, "Entry drift")
        for original, record in sources.items():
            path = record["path"]
            sha = freeze["runtime_sha256"][path]
            if key == "predecessor" and original == "src/codeimpact/analyzer.py":
                # The archived entry redirects one import. Recover the original bytes.
                raw = (budget.ROOT / path).read_bytes()
                redirect = b"from scripts.frozen_v8.local_receivers import index_local_receivers\n"
                anchor = (
                    b"from codeimpact.lexer_rule import isolated_rule_edit, rule_dependencies\n"
                )
                prior = b"from codeimpact.local_receivers import index_local_receivers\n"
                require(raw.count(redirect) == 1, "Missing receiver redirect")
                raw = raw.replace(redirect, b"").replace(anchor, anchor + prior)
                sha = hashlib.sha256(raw).hexdigest()
            require(sha == record["sha256"], f"Original source drift: {original}")
    require(
        previous.analyzer.index_local_receivers is previous.local_receivers.index_local_receivers
        and analyzer.index_local_receivers is not previous.analyzer.index_local_receivers,
        "Receiver engine mismatch",
    )


def check_search(ledger, mirrors=None):
    """Optionally reconstruct the screened history from local bare Git objects."""
    require(
        ledger["single_module_selected"] is None
        and ledger["budget_per_repository"] == 100
        and ledger["supplement"] == {"position": 9, "repository": "ahawker/ulid"},
        "Selection drift",
    )
    order = ["ahawker/ulid", "pallets-eco/blinker"]
    for search, name in zip(ledger["searches"], order, strict=True):
        require(search["repository"] == name and len(search["pairs"]) == 100, "Search order drift")
        head = search["start"]
        if mirrors:
            repo = mirrors / (name.split("/")[1] + ".git")
            tip = git(
                repo,
                "rev-list",
                "--first-parent",
                "--max-count=1",
                "--before=" + ledger["cutoff"],
                search["default_tip"],
            )
            require(tip.decode().strip() == head, "Cutoff drift")
        for pos, pair in enumerate(search["pairs"], 1):
            require(
                pair["head"] == head and pair["position"] == pos and pair["reason"].strip(),
                "Incomplete search chain",
            )
            if mirrors:
                parent = git(repo, "rev-parse", head + "^1").decode().strip()
                paths = git(
                    repo,
                    "diff",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--no-renames",
                    "--name-only",
                    parent,
                    head,
                )
                require(
                    parent == pair["base"] and paths.decode().splitlines() == pair["changed_paths"],
                    "History drift",
                )
            head = pair["base"]
    return ledger["searches"][0]["pairs"][8]


def check_capture(case, review, pair, license_text):
    require(
        review["status"] == "source drafts"
        and review["independent_review"] == "pending"
        and not review["unreviewed"],
        "Review status drift",
    )
    records = review["records"]
    all_ids = set()
    blobs = {}
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(receipt["commit"]["sha"] == pair[side], "Selected revision drift")
        require(receipt["license"]["text"] == license_text, "License drift")
        files = case["inputs"][side]["files"]
        blobs[side] = {
            e["path"]: (e["mode"], e["sha"]) for e in receipt["tree"]["tree"] if e["type"] == "blob"
        }
        require(
            blobs[side].keys() == files.keys() | case["review_data"][side].keys() | {"LICENSE"},
            "Incomplete capture",
        )
        ids = set(case["discovery"][side]["discovered_ids"])
        all_ids.update(ids)
        require(ids == {sid for sid, r in records.items() if r["spans"][side]}, "Incomplete labels")
        # Both sides matter here. Two prior tests are absent from the full head.
        parsed = {}
        for sid in ids:
            path, name = sid.split("::")
            if path not in parsed:
                parsed[path] = ast.parse(files[path])
            r = records[sid]
            require(
                r["label"] in {"affected", "unaffected", "uncertain"}
                and r["rationale"].strip()
                and r["trace"]
                and set(r["trace"]) <= review["ranges"].keys()
                and tuple(r["spans"][side]) == budget.definition_lines(parsed[path], name),
                f"Invalid label or definition: {sid}",
            )
        for span in review["ranges"].values():
            if span[side] is not None:
                start, end = span[side]
                require(1 <= start <= end <= len(files[span["path"]].splitlines()), "Invalid range")
    require(all_ids == records.keys(), "Unknown review ID")
    a, b = blobs["base"], blobs["head"]
    changed = sorted(p for p in a.keys() | b.keys() if a.get(p) != b.get(p))
    require(
        changed == pair["changed_paths"]
        and [p for p in changed if p.startswith("ulid/")] == pair["production"]
        and all(p.startswith(("ulid/", "tests/")) for p in changed),
        "Production projection drift",
    )


def inputs(directory, reverse, mirrors=None):
    require(budget.file_hash(budget.safe_file(directory, "freeze.json")) == FREEZE, "Freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for name, sha in freeze["inputs"].items():
        require(budget.file_hash(budget.safe_file(directory, name)) == sha, f"Input drift: {name}")
    check_engines(freeze)
    case = budget.read(directory, "case.json")
    review = budget.read(directory, "labels.json")
    pair = check_search(budget.read(directory, "search.json"), mirrors)
    check_capture(case, review, pair, (directory / "LICENSE").read_text())
    records = review["records"]
    head = {i: r for i, r in records.items() if r["spans"]["head"]}
    request, trees = budget.validate_inputs(case, head, freeze["settings"])
    require(trees == (None, None), "Unexpected vendor scope")
    isolated = request.model_copy(deep=True)
    isolated.head.files = request.base.files | {
        p: request.head.files[p] for p in pair["production"]
    }
    require(
        budget.source_inventory(isolated.head, policy=freeze["settings"]["policy"])
        == case["discovery"]["base"],
        "Production-only discovery drift",
    )
    if reverse:
        for req in (request, isolated):
            for snap in (req.base, req.head):
                snap.files = dict(reversed(snap.files.items()))
    return freeze["settings"], records, {"full": request, "production_only": isolated}


def competition(labels, witnesses):
    picks = sorted(witnesses.keys() & labels.keys(), key=lambda s: (-witnesses[s]["score"], s))
    return {
        "ranked_ids": picks,
        "uncapped": metrics(labels, set(picks)),
        "budgets": {str(k): budget.score_picks(labels, picks[:k], k) for k in budget.BUDGETS},
        "first": witnesses[picks[0]] if picks else None,
    }


def measure(directory=DATA, *, reverse=False, mirrors=None):
    settings, records, requests = inputs(directory, reverse, mirrors)
    common = {i: r["label"] for i, r in records.items() if not r["direct_edit"]}
    results = {}
    engines = {}
    for key, (rev, engine) in ENGINES.items():
        outputs = {}
        for scope, req in requests.items():
            side = "head" if scope == "full" else "base"
            labels = {i: r["label"] for i, r in records.items() if r["spans"][side]}
            graph = evidence(
                req, engine.analyze, settings, (None, None), indexer=engine.build_index
            )
            rows = graph["witnesses"]
            require(rows.keys() <= labels.keys(), "Unknown recommendation")
            direct = sorted(i for i, w in rows.items() if w["kind"] == "direct")
            require(
                direct == (sorted(labels.keys() - common.keys()) if scope == "full" else []),
                "Direct test evidence drift",
            )
            incoming = {}
            for revision, snapshot in (("before", req.base), ("after", req.head)):
                index = engine.build_index(snapshot, policy=settings["policy"])
                incoming[revision] = sorted(
                    src for src, dst, kind in index.edges if dst == METHOD and kind == "call"
                )
            result = graph | {
                "direct_tests": direct,
                "incoming_api_new": incoming,
                "unchanged": competition(common, rows),
                "whole_head": competition(labels, rows),
            }
            # Always run both engines. Share identical validated reports only.
            digest = graph["report_sha256"]
            require(results.setdefault(digest, result) == result, "Inconsistent report digest")
            outputs[scope] = digest
        engines[key] = {"revision": rev, "reports": outputs}
    return {
        "freeze_sha256": FREEZE,
        "isolated_comparison": "unmeasured",
        "sample": "ULID multi-file supplement",
        "unreviewed": [],
        "engines": engines,
        "reports": results,
    }


def replay(directory=DATA, *, reverse=False, mirrors=None):
    require(
        budget.file_hash(budget.safe_file(directory, "first-result.json")) == FIRST,
        "First result drift",
    )
    result = measure(directory, reverse=reverse, mirrors=mirrors)
    require(result == budget.read(directory, "first-result.json"), "Ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument(
        "--mirrors", type=Path, help="Verify all screened pairs from local bare repositories"
    )
    args = parser.parse_args()
    result = replay(reverse=args.reverse, mirrors=args.mirrors)
    out = budget.ROOT / "reports/real-bound-alias-v1.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("Single-module search unmeasured. ULID multi-file supplement")
    for name, pin in result["engines"].items():
        for scope, digest in pin["reports"].items():
            report = result["reports"][digest]
            for view in ("unchanged", "whole_head"):
                data = report[view]
                print(name, scope, view, data["uncapped"]["counts"])
                for k, record in data["budgets"].items():
                    print("K=" + k, record["picks"], "missed", record["missed_affected"])
    print(out)
