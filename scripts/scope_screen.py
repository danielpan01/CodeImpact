"""Read and verify the locked, source-only module scope holdout. No target code runs."""

import argparse
import ast
import json
import re
from collections import Counter
from copy import deepcopy
from itertools import pairwise
from pathlib import Path, PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import http_screen as source_data
from scripts.search_async_dispatch import tests as definitions
from scripts.search_fixture_receivers import git, parse

DATA = budget.ROOT / "datasets/module-scope-v1/screen"
FREEZE = "2cd7c3d24c4745e600fe8bfeb11439917952957a4cfa55b51fbd0943ac6e8b6f"
PLAN = {
    "PROTOCOL.md": "384e4a783b4a1e2b862a3c53021a5006f4d1ffe6ceb30cb7891305a73c357811",
    "frame.json": "dd7b6786e94969d99aa5ca2404ccc81b0c71400b27868f88ef6e78ab397ecb10",
}
HISTORY = 36
LEADS = 3
CAP = {"body": 3, "initialization": 2}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def projects():
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require(len(pins) == 14, "Incomplete frame")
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


def target(path):
    p = PurePosixPath(path)
    return (
        not is_test_file(path)
        and p.name not in {"setup.py", "conftest.py"}
        and not {"docs", "examples"}.intersection(p.parts)
    )


def declarations(tree):
    for node in tree.body:
        if isinstance(node, FUNCTIONS):
            yield node
        if isinstance(node, ast.ClassDef):
            yield from (item for item in node.body if isinstance(item, FUNCTIONS))


def masked(tree):
    clone = deepcopy(tree)
    for fn in declarations(clone):
        fn.body = []
    return ast.dump(clone)


def initialization(tree):
    result = []
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            names = node.targets if isinstance(node, ast.Assign) else [node.target]
            if not all(
                isinstance(name, ast.Name) and name.id.casefold() in {"__version__", "version"}
                for name in names
            ):
                result.append(ast.dump(node))
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            result.append(ast.dump(node))
    for node in [*declarations(tree), *(n for n in tree.body if isinstance(n, ast.ClassDef))]:
        result.extend((node.name, ast.dump(deco)) for deco in node.decorator_list)
    return result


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
        if ast.dump(left) != ast.dump(right):
            changes[path] = (left, right)
    if len(changes) != 1:
        return "multiple_modules" if changes else "no_module_edit"
    path, (left, right) = changes.popitem()
    if masked(left) == masked(right):
        kind = "body"
    elif initialization(left) != initialization(right):
        kind = "initialization"
    else:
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
        if len(result) > 48:
            return "review_size"
    if len(before & after) < 2:
        return "insufficient_unchanged"
    return {"kind": kind, "path": path}


def pairs(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    chain = (
        git(directory, "log", "--format=%H %T", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )
    head = source_data.source(directory, tip)
    leads = Counter()
    for newer, older in pairwise(chain):
        head_id, head_tree = newer.split()
        base_id, base_tree = older.split()
        base = source_data.source(directory, base_id)
        if isinstance(head, str) or isinstance(base, str):
            result = head if isinstance(head, str) else base
        else:
            result = screen(base, head)
        if isinstance(result, dict):
            kind = result["kind"]
            if leads[kind] == LEADS:
                result = kind + "_limit"
            else:
                leads[kind] += 1
        yield dict(
            head=head_id, head_tree=head_tree, base=base_id, base_tree=base_tree, screen=result
        )
        if leads.total() == len(CAP) * LEADS:
            return
        head = base


def extra_data(receipt):
    """Find test configuration, attribution and optional file-format review evidence."""
    text = {}
    prefixes = {}
    for entry in receipt["tree"]["tree"]:
        if entry["mode"] not in {"100644", "100755"}:
            continue
        path = entry["path"]
        p = PurePosixPath(path)
        if "tests" not in p.parts:
            continue
        if p.match("test*.ini") or p.name.upper() in {"LICENSE", "COPYING"}:
            text[path] = entry["sha"]
        elif (
            "fixtures" in p.parts
            and entry["size"] <= 300_000
            and p.suffix not in {".mp4", ".mov", ".m4a"}
        ):
            # Only the first 24 signature bytes are review evidence. None of
            # these non-Python inputs become part of the analysis request.
            prefixes[path] = entry["sha"]
    return text, prefixes


def capture(directory, pin, row, cid):
    case = source_data.capture(directory, pin, row, cid)
    case["fixture_signatures"] = {}
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        files, prefixes = extra_data(receipt)
        signatures = case["fixture_signatures"][side] = {}
        for path, oid in files.items():
            case["review_data"][side][path] = source_data.objects(directory, [oid])[0][1].decode()
        for path, oid in prefixes.items():
            signatures[path] = source_data.objects(directory, [oid])[0][1][:24].hex()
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
    "body_limit",
    "initialization_limit",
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
        leads = Counter()
        represented = False
        head, tree = pin["tip"], None
        ancestry = {head}
        for row in rows:
            require(leads.total() < len(CAP) * LEADS, "Lead overflow")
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
                if result.endswith("_limit"):
                    require(leads[result.removesuffix("_limit")] == LEADS, "Premature cutoff")
                excluded[result] += 1
                continue
            kind = result["kind"]
            require(
                kind in CAP
                and leads[kind] < LEADS
                and result["path"].endswith(".py")
                and target(result["path"]),
                "Bad lead",
            )
            leads[kind] += 1
            decision = row["review"]
            require(decision["reason"].strip(), "Missing reason")
            if represented or accepted[kind] >= CAP[kind]:
                require(decision["decision"] == "skipped" and "id" not in decision, "Stop drift")
                continue
            reviewed += 1
            if decision["decision"] == "eligible":
                cid = decision["id"]
                require(re.fullmatch("scope_[a-z0-9_]+", cid) and cid not in chosen, "Bad case ID")
                chosen[cid] = (pin, row)
                accepted[kind] += 1
                represented = True
            else:
                require(decision["decision"] == "excluded" and "id" not in decision, "Bad decision")
        stop = (
            "lead_limit"
            if leads.total() == len(CAP) * LEADS
            else "history_limit"
            if len(rows) == HISTORY
            else "root"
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


def check_operation(case, annotation, lead):
    operation = annotation["operation"]
    records = annotation["labels"]
    require(annotation["kind"] == lead["kind"] and operation["rationale"].strip(), "Missing trace")
    reaches, bypass = operation["reaches"], operation["bypasses"]
    require(
        reaches in records
        and not records[reaches]["direct_edit"]
        and records[reaches]["label"] == "affected",
        "Missing reaching control",
    )
    if annotation["kind"] == "body" or bypass is not None:
        require(
            bypass in records
            and not records[bypass]["direct_edit"]
            and records[bypass]["label"] == "unaffected",
            "Missing unaffected control",
        )
    key = []
    for side in ("base", "head"):
        path, start, end = operation[side]
        require(path == lead["path"], "Wrong operation provider")
        text = case["inputs"][side]["files"][path]
        require(
            type(start) is type(end) is int and 1 <= start <= end <= len(text.splitlines()),
            "Invalid operation span",
        )
        tree = ast.parse(text)
        candidates = [
            node
            for node in ast.walk(tree)
            if isinstance(node, (ast.stmt, ast.expr))
            and (node.lineno, node.end_lineno) == (start, end)
        ]
        require(candidates, "Expected a complete operation")
        key.append(ast.dump(candidates[0]))
    require(key[0] != key[1], "No syntax change at operation")
    return key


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
        files, prefixes = extra_data(receipt)
        signatures = case["fixture_signatures"][side]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["tree"]["sha"] == row[side + "_tree"]
            and source_data.config_files(receipt).keys() | files.keys()
            == case["review_data"][side].keys()
            and prefixes.keys() == signatures.keys()
            and all(re.fullmatch("[0-9a-f]{48}", value) for value in signatures.values())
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
    return request, check_operation(case, annotation, row["screen"])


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
        directory = mirrors / f"m{i:02}.git"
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
