"""Offline source and label validation for the HTTP dispatch holdouts."""

import argparse
import ast
import difflib
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path

from codeimpact.discovery import is_test_file
from codeimpact.github import MAX_TREE_ENTRIES
from codeimpact.models import MAX_FILE_BYTES
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import transfer_sources as prior
from scripts.search_async_dispatch import tests as definitions
from scripts.search_fixture_receivers import git, objects, parse

DATA = budget.ROOT / "datasets/http-dispatch-v1/screen"
PLAN = {
    "PROTOCOL.md": "e4b2079e21860d3c1ef9fcef01f6bdf8a27e9075c014f3b6de95255d8972736b",
    "frame.json": "a97b338c57d2a3f55aa08f788fb981c3ae49e526080d8cd0baf2da7bf0b9088f",
}
HISTORY = 120
LEADS = 3
CAP = {"a": 4, "b": 6}
CONFIG = {
    "pytest.ini",
    "tox.ini",
    "pyproject.toml",
    "setup.cfg",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-test.txt",
    "Pipfile",
    ".python-version",
    "NOTICE",
    "NOTICE.txt",
}


def projects(group):
    require(group in CAP, "Unknown stage")
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Protocol or frame drift")
    frame = budget.read(DATA, "frame.json")
    seen = set()
    for g, n in (("a", 6), ("b", 12)):
        pins = frame[g]
        require(
            Counter(p["family"] for p in pins) == dict.fromkeys(("http", "sdk", "worker"), n),
            "Unbalanced frame",
        )
        for pin in pins:
            repo = pin["repository"].casefold()
            sha = pin["tip"]
            require(
                re.fullmatch(r"[\w.-]+/[\w.-]+", repo)
                and re.fullmatch("[a-f0-9]{40}", sha)
                and pin["license"] in {"MIT", "Apache-2.0", "BSD-3-Clause"}
                and repo not in seen
                and sha not in seen,
                "Invalid or duplicate pin",
            )
            seen.update((repo, sha))
    return frame[group]


def screen(base, head):
    """Apply the frozen mechanical screen, including ordinary synchronous tests."""
    paths = []
    for path in sorted(base.keys() & head.keys()):
        a, b = base[path], head[path]
        if is_test_file(path) or a == b or not (prior.FIRST.search(a) or prior.FIRST.search(b)):
            continue
        lines = difflib.diff_bytes(difflib.unified_diff, a.splitlines(), b.splitlines(), n=0)
        if not any(line[:1] in (b"+", b"-") and prior.DELTA.search(line) for line in lines):
            continue
        before, after = parse(a), parse(b)
        if before is None or after is None:
            return "parse_error"
        if ast.dump(before) != ast.dump(after):
            paths.append(path)
    if not paths:
        return "no_retry_edit"
    x, y = definitions(base), definitions(head)
    for result in (x, y):
        if isinstance(result, str):
            return result
    if len(x & y) < 2:
        return "insufficient_unchanged"
    return paths


def source(directory, sha):
    tree = git(directory, "ls-tree", "-rtz", sha)
    if tree.count(b"\0") > MAX_TREE_ENTRIES:
        return "limits"
    files = prior.source(directory, sha)
    if isinstance(files, dict):
        require(all(v is not None for v in files.values()), "Missing source blob")
    return files


def pairs(directory, tip):
    """Read a pinned bare history, stopping only at the fixed mechanical bounds."""
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    chain = (
        git(directory, "log", "--format=%H %T", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )
    head, leads = source(directory, tip), 0
    for h, b in pairwise(chain):
        newer, new_tree = h.split()
        older, old_tree = b.split()
        base = source(directory, older)
        if isinstance(head, str) or isinstance(base, str):
            result = head if isinstance(head, str) else base
        else:
            result = screen(base, head)
        yield dict(head=newer, base=older, head_tree=new_tree, base_tree=old_tree, screen=result)
        if isinstance(result, list):
            leads += 1
            if leads == LEADS:
                break
        head = base


def config_files(receipt):
    return {
        entry["path"]: entry
        for entry in receipt["tree"]["tree"]
        if entry["path"] in CONFIG and entry["mode"] in {"100644", "100755"}
    }


def capture(directory, pin, row, cid):
    case = prior.capture(directory, pin, row, cid)
    case["repository_url"] = f"https://github.com/{pin['repository']}"
    for side in ("base", "head"):
        for path, entry in config_files(case["revisions"][side]["receipt"]).items():
            require(entry["size"] <= MAX_FILE_BYTES, "Configuration too large")
            _, raw = objects(directory, [entry["sha"]])[0]
            case["review_data"][side][path] = raw.decode()
    return case


def check_search(group, ledger):
    pins = projects(group)
    repositories = ledger["repositories"]
    require(ledger["group"] == group and len(repositories) == len(pins), "Incomplete screen frame")
    rejected = Counter()
    seen = set()
    reviewed = 0
    selected = {}
    stops = Counter()
    for pin, record in zip(pins, repositories, strict=True):
        require({k: record[k] for k in pin} == pin, "Project order or pin drift")
        rows = record["pairs"]
        require(len(rows) <= HISTORY, "History overflow")
        head, tree, leads, chosen = pin["tip"], None, 0, False
        ancestry = {head}
        for row in rows:
            require(leads < LEADS, "Exceeded lead bound")
            require(
                all(
                    re.fullmatch("[a-f0-9]{40}", row[k])
                    for k in ("base", "head", "base_tree", "head_tree")
                ),
                "Invalid Git object",
            )
            require(head == row["head"] and tree in (None, row["head_tree"]), "History drift")
            head, tree = row["base"], row["base_tree"]
            key = (head, row["head"])
            require(head not in ancestry and key not in seen, "Duplicate or cyclic revision")
            ancestry.add(head)
            seen.add(key)
            result = row["screen"]
            if not isinstance(result, list):
                require(
                    result
                    in {
                        "limits",
                        "no_license",
                        "no_retry_edit",
                        "review_size",
                        "parse_error",
                        "insufficient_unchanged",
                    }
                    and "review" not in row,
                    "Invalid mechanical exclusion",
                )
                rejected[result] += 1
                continue
            require(
                result
                and result == sorted(set(result))
                and all(p.endswith(".py") and not is_test_file(p) for p in result),
                "Invalid lead paths",
            )
            leads += 1
            review = row["review"]
            require(review["reason"].strip(), "Missing source rationale")
            if chosen or len(selected) == CAP[group]:
                require(review["decision"] == "skipped" and "id" not in review, "Stop order drift")
                continue
            reviewed += 1
            if review["decision"] == "eligible":
                cid = review["id"]
                require(
                    re.fullmatch("[a-z][a-z0-9_]+", cid) and cid not in selected,
                    "Invalid or duplicate case ID",
                )
                selected[cid] = (pin, row)
                chosen = True
            else:
                require(review["decision"] == "excluded" and "id" not in review, "Review drift")
        stop = (
            "lead_limit" if leads == LEADS else "history_limit" if len(rows) == HISTORY else "root"
        )
        require(record["stop"] == stop, "Wrong history stop")
        stops[stop] += 1
    require(ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(pins),
        pairs=len(seen),
        leads=len(seen) - rejected.total(),
        reviewed=reviewed,
        eligible=len(selected),
        excluded=dict(rejected),
        stop_counts=dict(stops),
    )


def check_operation(case, records, operation):
    prior.check_trace(case, records)
    hit, bypass = case["trace"]["affected"], case["trace"]["bypass"]
    require(
        operation["operation"].strip()
        and operation["base"] == hit["base"]
        and operation["head"] == hit["head"]
        and operation["reaches"] == hit["test"]
        and operation["bypasses"] == bypass["test"],
        "Operation annotation drift",
    )
    require(
        hit["base"][0] == hit["head"][0] and not is_test_file(hit["base"][0]),
        "Expected changed production operation",
    )


def check_case(case, records, pin, row, cid, opts, operation):
    pair, _ = budget.validate_inputs(case, records, opts)
    url = f"https://github.com/{pin['repository']}"
    require(
        pair.label == cid
        and case["repository"] == pin["repository"]
        and case["repository_url"] == url
        and case["license"] == pin["license"]
        and case["change_url"] == f"{url}/commit/{row['head']}",
        "Case metadata drift",
    )
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["tree"]["sha"] == row[side + "_tree"]
            and config_files(receipt).keys() == case["review_data"][side].keys()
            and not case["discovery"][side]["unparseable_files"],
            "Case provenance drift",
        )
    raw = [
        {p: text.encode() for p, text in snapshot.files.items()}
        for snapshot in (pair.base, pair.head)
    ]
    require(screen(*raw) == row["screen"], "Source-only screen drift")
    require(
        all(not r["direct_edit"] or r["label"] == "affected" for r in records.values()),
        "Direct edit label drift",
    )
    check_operation(case, records, operation)
    return pair


FREEZE = {"a": "1e701b42ba9c7da5715def3495b05a2e4736db27d7380e78bcdb9316f749df18"}


def frozen(group):
    require(group in CAP, "Unknown stage")
    root = DATA / ("group-" + group)
    if group == "a":
        expected = FREEZE["a"]
    else:
        # The candidate is frozen before this source manifest can exist.
        # The first-result receipt independently pins the same group digest.
        path = budget.safe_file(DATA, "group-b.sha256")
        require(path.stat().st_size == 65, "Invalid validation manifest")
        expected = path.read_text(encoding="ascii").strip()

    require(
        budget.file_hash(budget.safe_file(root, "freeze.json")) == expected,
        "Stage freeze drift",
    )
    lock = budget.read(root, "freeze.json")
    require(lock["plan"] == PLAN, "Wrong plan for stage")
    for name, sha in lock["files"].items():
        require(budget.file_hash(budget.safe_file(root, name)) == sha, "Frozen source drift")
    require(
        {path.name for path in root.iterdir()} == set(lock["files"]) | {"freeze.json"},
        "Unexpected input outside stage freeze",
    )
    return root, lock, expected


def checked(group, opts):
    root, lock, freeze = frozen(group)
    selected, summary = check_search(group, budget.read(root, "search.json"))
    require(
        set(lock["files"])
        == {"TRACE.md", "labels.json", "search.json", "operations.json"}
        | {cid + ".json" for cid in selected},
        "Incomplete source freeze",
    )
    labels = budget.read(root, "labels.json")
    operations = budget.read(root, "operations.json")
    require(
        labels["status"] == "draft"
        and labels["drafted_before_ranking"] is True
        and labels["independent_review"] == "pending"
        and labels["unclassified"] == []
        and labels["fresh"].keys() == selected.keys() == operations["cases"].keys()
        and operations["version"] == "1",
        "Review metadata drift",
    )
    # Reject duplicate revisions and exact operation-provider implementations
    # across both stages and the two earlier HTTP development projects.
    cases = [
        budget.read(prior.DATA / "group-a", "aiohttp_methods.json"),
        budget.read(prior.DATA / "group-b", "httpx_retry_sleep.json"),
    ]
    if group == "b":
        earlier, _, _ = frozen("a")
        for cid in budget.read(earlier, "search.json")["selected"]:
            require(cid not in selected, "Duplicate case across stages")
            cases.append(budget.read(earlier, cid + ".json"))
    rows = []
    counts = Counter()
    for cid, (pin, row) in selected.items():
        case = budget.read(root, cid + ".json")
        records = labels["fresh"][cid]
        pair = check_case(case, records, pin, row, cid, opts, operations["cases"][cid])
        cases.append(case)
        counts.update(r["label"] for r in records.values())
        rows.append((cid, "fresh", pair, records, case["review_data"]))
    prior.distinct_providers(cases)
    summary.update(
        labels=dict(counts),
        unclassified=labels["unclassified"],
        independent_review=labels["independent_review"],
        selected=list(selected),
        freeze_sha256=freeze,
    )
    return rows, summary


def verify(group):
    return checked(group, {"policy": budget.CURRENT_POLICY})[1]


def inputs(group, opts):
    yield from checked(group, opts)[0]


def mirror_check(group, mirrors):
    """Optionally replay the mechanical ledger from local, pinned bare Git objects."""
    root = DATA / ("group-" + group)
    records = budget.read(root, "search.json")["repositories"]
    for i, pin in enumerate(projects(group), 1):
        directory = mirrors / f"{group}{i:02}.git"
        record = records[i - 1]
        for row, actual in zip(record["pairs"], pairs(directory, pin["tip"]), strict=True):
            require(
                actual == {k: v for k, v in row.items() if k != "review"}, "Mirror screen drift"
            )
            if cid := row.get("review", {}).get("id"):
                stored = budget.read(root, cid + ".json")
                del stored["trace"]
                require(capture(directory, pin, row, cid) == stored, "Mirror capture drift")
        if record["stop"] == "root":
            last = record["pairs"][-1]["base"] if record["pairs"] else pin["tip"]
            headers = git(directory, "cat-file", "commit", last).split(b"\n\n", 1)[0]
            require(
                not any(line.startswith(b"parent ") for line in headers.splitlines()),
                "Incomplete first-parent chain",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=sorted(CAP))
    parser.add_argument("--mirrors", type=Path)
    args = parser.parse_args()
    result = verify(args.group)
    if args.mirrors:
        mirror_check(args.group, args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
