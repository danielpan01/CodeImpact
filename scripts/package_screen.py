"""Read and verify the locked, source-only package dispatch holdout. No target code runs."""

import argparse
import ast
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path, PurePosixPath

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import http_screen as source_data
from scripts.scope_screen import check_operation, masked, target
from scripts.search_async_dispatch import tests as definitions
from scripts.search_fixture_receivers import git, parse

DATA = budget.ROOT / "datasets/package-dispatch-v1/screen"
FREEZE = "92feed5178a1c0e3c9b33c570d8ca5b5d33c2158220eb07f7f1b7570d87f564c"
PLAN = {
    "PROTOCOL.md": "9f03cfa3590cc1110ea7e85b56b0c4f7acf21cf6f826effed499d6ac09a48cb6",
    "frame.json": "380471ba0cf3de46d09a3779532b350c2818230adfe3b1a85e92df16c2edb0ba",
}
HISTORY = 40
LEADS = 4
CAP = {"registry": 1, "wildcard": 2, "explicit": 3}


def projects():
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require(len(pins) == 20, "Incomplete frame")
    for field in ("repository", "tip", "github_id"):
        require(len({str(p[field]).casefold() for p in pins}) == len(pins), "Repeated pin")
    for pin in pins:
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+", pin["repository"])
            and re.fullmatch("[a-f0-9]{40}", pin["tip"])
            and pin["license"] in {"MIT", "Apache-2.0", "BSD-3-Clause"},
            "Invalid pin",
        )
    return pins


def literal_version(node):
    if not isinstance(node, (ast.Assign, ast.AnnAssign)):
        return False
    names = node.targets if isinstance(node, ast.Assign) else [node.target]
    value = node.value
    literal = isinstance(value, ast.Constant) or (
        isinstance(value, (ast.Tuple, ast.List))
        and all(isinstance(item, ast.Constant) for item in value.elts)
    )
    return literal and all(
        isinstance(name, ast.Name) and name.id.casefold() in {"__version__", "version"}
        for name in names
    )


def screen(base, head):
    changes = {}
    for path in sorted(set(base) | set(head)):
        if not target(path) or base.get(path) == head.get(path):
            continue
        if path not in base or path not in head:
            return "layout"
        left, right = parse(base[path]), parse(head[path])
        if left is None or right is None:
            return "parse_error"
        for tree in (left, right):
            tree.body = [node for node in tree.body if not literal_version(node)]
        if ast.dump(left) != ast.dump(right):
            changes[path] = (left, right)
    if len(changes) != 1:
        return "multiple_modules" if changes else "no_module_edit"
    path, (left, right) = changes.popitem()
    if masked(left) != masked(right):
        return "other_edit"
    try:
        before, after = definitions(base), definitions(head)
    except ValueError as exc:
        if str(exc).startswith("Ambiguous duplicate head test: "):
            return "ambiguous"
        raise
    for result in (before, after):
        if isinstance(result, str):
            return result
        if len(result) > 64:
            return "review_size"
    if len(before & after) < 2:
        return "insufficient_unchanged"
    return {"path": path}


def pairs(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    chain = (
        git(directory, "log", "--format=%H %T", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )
    head = source_data.source(directory, tip)
    leads = 0
    for newer, older in pairwise(chain):
        head_id, head_tree = newer.split()
        base_id, base_tree = older.split()
        base = source_data.source(directory, base_id)
        if isinstance(head, str) or isinstance(base, str):
            result = head if isinstance(head, str) else base
        else:
            result = screen(base, head)
        if isinstance(result, dict):
            leads += 1
        yield dict(
            head=head_id, head_tree=head_tree, base=base_id, base_tree=base_tree, screen=result
        )
        if leads == LEADS:
            return
        head = base


def review_fixtures(receipt):
    """Pin small line and JSON inputs for source judgments outside the Python trees."""
    result = {}
    for item in receipt["tree"]["tree"]:
        path = PurePosixPath(item["path"])
        if (
            item["mode"] in {"100644", "100755"}
            and path.parts[0] == "tests"
            and path.suffix in {"", ".json"}
            and item["size"] <= 32768
        ):
            result[item["path"]] = item["sha"]
    return result


def capture(directory, pin, row, cid):
    case = source_data.capture(directory, pin, row, cid)
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        for path, oid in review_fixtures(receipt).items():
            case["review_data"][side][path] = source_data.objects(directory, [oid])[0][1].decode()
    return case


EXCLUSIONS = {
    "limits",
    "no_license",
    "layout",
    "multiple_modules",
    "no_module_edit",
    "parse_error",
    "review_size",
    "other_edit",
    "ambiguous",
    "insufficient_unchanged",
}


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Incomplete search frame")
    chosen = {}
    accepted = Counter()
    excluded = Counter()
    seen = set()
    reviewed = 0
    for pin, record in zip(pins, records, strict=True):
        require({k: record[k] for k in pin} == pin, "Repository or order drift")
        rows = record["pairs"]
        require(len(rows) <= HISTORY, "History overflow")
        leads = 0
        represented = False
        head, tree = pin["tip"], None
        ancestry = {head}
        for row in rows:
            require(leads < LEADS, "Lead overflow")
            require(
                all(
                    re.fullmatch("[a-f0-9]{40}", row[k])
                    for k in ("base", "head", "base_tree", "head_tree")
                )
                and row["head"] == head
                and (tree is None or row["head_tree"] == tree)
                and row["base"] not in ancestry
                and head not in seen,
                "Discontinuous or repeated revision",
            )
            seen.add(head)
            head, tree = row["base"], row["base_tree"]
            ancestry.add(head)
            result = row["screen"]
            if isinstance(result, str):
                require(result in EXCLUSIONS and "review" not in row, "Bad screen exclusion")
                excluded[result] += 1
                continue
            require(result["path"].endswith(".py") and target(result["path"]), "Bad lead")
            leads += 1
            review = row["review"]
            require(review["reason"].strip(), "Missing reason")
            decision = review["decision"]
            if represented or accepted == CAP:
                require(decision == "skipped" and "id" not in review, "Stop drift")
                continue
            reviewed += 1
            if decision == "excluded":
                require("id" not in review, "Excluded case")
                continue
            kind = review["kind"]
            require(kind in CAP, "Unknown category")
            if accepted[kind] == CAP[kind]:
                require(decision == "capacity" and "id" not in review, "Category overflow")
                continue
            require(decision == "eligible", "Premature cutoff")
            cid = review["id"]
            require(re.fullmatch("pkg_[a-z0-9_]+", cid) and cid not in chosen, "Bad case ID")
            chosen[cid] = (pin, row)
            accepted[kind] += 1
            represented = True
        stop = (
            "lead_limit" if leads == LEADS else "history_limit" if len(rows) == HISTORY else "root"
        )
        require(record["stop"] == stop, "History stop drift")
    require(ledger["selected"] == list(chosen), "Selection drift")
    summary = dict(
        projects=len(pins),
        pairs=len(seen),
        leads=len(seen) - excluded.total(),
        reviewed=reviewed,
        eligible=len(chosen),
        kinds=dict(accepted),
        excluded=dict(excluded),
        selected=list(chosen),
    )
    return chosen, summary


def check_case(cid, pin, row, case, annotation):
    request, _ = budget.validate_inputs(
        case, annotation["labels"], {"policy": budget.CURRENT_POLICY}
    )
    url = "https://github.com/" + pin["repository"]
    require(
        request.label == cid
        and case["repository"] == pin["repository"]
        and case["license"] == pin["license"]
        and case["repository_url"] == url
        and case["change_url"] == url + "/commit/" + row["head"],
        "Case provenance drift",
    )
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["tree"]["sha"] == row[side + "_tree"]
            and source_data.config_files(receipt).keys() | review_fixtures(receipt).keys()
            == case["review_data"][side].keys()
            and not case["discovery"][side]["unparseable_files"],
            "Incomplete receipt",
        )
    require(
        all(
            not r["direct_edit"] or r["label"] == "affected" for r in annotation["labels"].values()
        ),
        "Direct edit drift",
    )
    raw = [
        {p: text.encode() for p, text in rev.files.items()} for rev in (request.base, request.head)
    ]
    require(screen(*raw) == row["screen"], "Mechanical screen drift")
    require(annotation["operation"]["bypasses"] is not None, "Missing bypass")
    return request, check_operation(
        case, annotation, dict(row["screen"], kind=row["review"]["kind"])
    )


def checked():
    require(budget.file_hash(budget.safe_file(DATA, "freeze.json")) == FREEZE, "Freeze drift")
    files = budget.read(DATA, "freeze.json")["files"]
    for name, sha in files.items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == sha, "Frozen input drift")
    chosen, summary = check_search(budget.read(DATA, "search.json"))
    require(
        set(files)
        == set(PLAN)
        | {"TRACE.md", "search.json", "annotations.json"}
        | {cid + ".json" for cid in chosen}
        and {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Unexpected input inventory",
    )
    data = budget.read(DATA, "annotations.json")
    require(
        data["version"] == 1
        and data["status"] == "draft"
        and data["independent_review"] == "pending"
        and data["unclassified"] == []
        and data["cases"].keys() == chosen.keys(),
        "Annotation drift",
    )
    cases = []
    operations = set()
    counts = Counter()
    edits = 0
    for cid, (pin, row) in chosen.items():
        case = budget.read(DATA, cid + ".json")
        annotation = data["cases"][cid]
        request, keys = check_case(cid, pin, row, case, annotation)
        require(operations.isdisjoint(keys), "Repeated operation")
        operations.update(keys)
        labels = {sid: item["label"] for sid, item in annotation["labels"].items()}
        counts.update(labels.values())
        edits += sum(item["direct_edit"] for item in annotation["labels"].values())
        cases.append((cid, request, labels))
    summary.update(
        labels=dict(counts),
        direct_edits=edits,
        independent_review=data["independent_review"],
        unclassified=data["unclassified"],
        freeze_sha256=FREEZE,
    )
    return cases, data["cases"], summary


def load():
    """Return (case ID, AnalysisRequest, labels keyed by stable test ID) in selection order."""
    return checked()[0]


def annotations(case_id):
    return checked()[1][case_id]


def verify():
    return checked()[2]


def replay(mirrors):
    records = budget.read(DATA, "search.json")["repositories"]
    for i, record in enumerate(records, 1):
        directory = mirrors / f"p{i:02}.git"
        for row, observed in zip(record["pairs"], pairs(directory, record["tip"]), strict=True):
            require(
                observed == {k: v for k, v in row.items() if k != "review"}, "Mirror ledger drift"
            )
            if cid := row.get("review", {}).get("id"):
                stored = budget.read(DATA, cid + ".json")
                require(capture(directory, record, row, cid) == stored, "Mirror capture drift")
        if record["stop"] == "root":
            last = record["pairs"][-1]["base"] if record["pairs"] else record["tip"]
            headers = git(directory, "cat-file", "commit", last).split(b"\n\n", 1)[0]
            require(
                not any(line.startswith(b"parent ") for line in headers.splitlines()),
                "Incomplete first-parent chain",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path)
    args = parser.parse_args()
    result = verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
