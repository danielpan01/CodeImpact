"""Two pinned first-parent screens. Read bare objects as data and never run target code."""

import argparse
import ast
import base64
import difflib
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES, Snapshot
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_async_dispatch import tests as definitions
from scripts.search_fixture_receivers import digest, git, inventory, objects

DATA = budget.ROOT / "datasets/policy-transfer-v1"
HISTORY = 80
MAX_LEADS = 4
MAX_CASES = 4
FIRST = re.compile(rb"retry|retri|backoff|attempt", re.I)
DELTA = re.compile(
    FIRST.pattern + rb"|error|except|rais|status|sleep|fail|wait|policy|delay|limit", re.I
)


def projects(group):
    require(group in ("a", "b"), "Unknown group")
    pins = {"a": [], "b": []}
    seen = set()
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if not line.startswith(("| A |", "| B |")):
            continue
        _, g, n, repo, branch, tip, license_id, _ = map(str.strip, line.split("|"))
        rows = pins[g.lower()]
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+", repo) and re.fullmatch("[a-f0-9]{40}", tip),
            "Invalid pin",
        )
        require(
            repo.lower() not in seen and tip not in seen and int(n) == len(rows) + 1,
            "Duplicate or unordered project",
        )
        seen.update((repo.lower(), tip))
        rows.append(dict(repository=repo, branch=branch, tip=tip, license=license_id))
    require(len(pins["a"]) == len(pins["b"]) == 12, "Frame drift")
    return pins[group]


def screen(base, head):
    paths = []
    for path in sorted(base.keys() | head.keys()):
        a, b = base.get(path, b""), head.get(path, b"")
        if is_test_file(path) or a == b or not (FIRST.search(a) or FIRST.search(b)):
            continue
        lines = difflib.diff_bytes(difflib.unified_diff, a.splitlines(), b.splitlines(), n=0)
        if any(line[:1] in (b"+", b"-") and DELTA.search(line) for line in lines):
            paths.append(path)
    if not paths:
        return "no_retry_edit"
    for files in (base, head):
        if not any(is_test_file(p) and b"await" in b for p, b in files.items()):
            return "no_async_test"
    before, after = definitions(base), definitions(head)
    for items in (before, after):
        if isinstance(items, str):
            return items
        if len(items) > 64:
            return "review_size"
    same = before & after
    if len(same) < 2 or not any("await" in line for _, lines in same for line in lines):
        return "insufficient_unchanged"
    return paths


def source(directory, revision):
    files, licenses = inventory(directory, revision)
    if not licenses:
        return "no_license"
    sizes = [size for _, size in files.values()]
    if len(files) > 300 or max(sizes, default=0) > MAX_FILE_BYTES or sum(sizes) > MAX_TOTAL_BYTES:
        return "limits"
    blobs = objects(directory, [oid for oid, _ in files.values()])
    return {p: b for p, (_, b) in zip(files, blobs, strict=True)}


def pairs(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    history = (
        git(directory, "log", "--format=%H %T", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )
    head = source(directory, tip)
    for h, b in pairwise(history):
        newer, new_tree = h.split()
        older, old_tree = b.split()
        base = source(directory, older)
        if isinstance(head, str) or isinstance(base, str):
            reason = head if isinstance(head, str) else base
        else:
            reason = screen(base, head)
        yield dict(base=older, head=newer, base_tree=old_tree, head_tree=new_tree, screen=reason)
        head = base


def capture(directory, pin, row, cid):
    """Optional reconstruction from pinned mirrors, independent of labels."""
    item = dict(
        id=cid,
        repository=pin["repository"],
        license=pin["license"],
        change_url=f"https://github.com/{pin['repository']}/commit/{row['head']}",
        revisions={},
        inputs={},
        discovery={},
        review_data={"base": {}, "head": {}},
    )
    for side in ("base", "head"):
        sha = row[side]
        tree = row[side + "_tree"]
        raw = git(directory, "cat-file", "commit", sha)
        headers, message = raw.split(b"\n\n", 1)
        parents = [
            dict(sha=h[7:].decode()) for h in headers.splitlines() if h.startswith(b"parent ")
        ]
        entries = []
        for record in git(directory, "ls-tree", "-r", "-t", "-l", "-z", sha).split(b"\0"):
            if record:
                meta, path = record.split(b"\t", 1)
                mode, kind, oid, size = meta.decode().split()
                entries.append(
                    dict(
                        path=path.decode(),
                        mode=mode,
                        type=kind,
                        sha=oid,
                        size=None if size == "-" else int(size),
                    )
                )
        blobs = source(directory, sha)
        snapshot = Snapshot(files={p: b.decode() for p, b in blobs.items()})
        license_path, license_oid = next(iter(inventory(directory, sha)[1].items()))
        license_raw = objects(directory, [license_oid])[0][1]
        receipt = dict(
            commit=dict(sha=sha, tree=dict(sha=tree), parents=parents, message=message.decode()),
            tree=dict(sha=tree, truncated=False, tree=entries),
            source_sha256={p: digest(b) for p, b in blobs.items()},
            license=dict(
                path=license_path,
                spdx=pin["license"],
                text=license_raw.decode(),
                sha256=digest(license_raw),
            ),
        )
        item["inputs"][side] = snapshot.model_dump()
        item["revisions"][side] = dict(
            receipt=receipt, raw_commit_base64=base64.b64encode(raw).decode()
        )
        item["discovery"][side] = budget.source_inventory(snapshot, policy=budget.CURRENT_POLICY)
    return item


def bounded_pairs(directory, tip):
    leads = 0
    for row in pairs(directory, tip):
        yield row
        if isinstance(row["screen"], list):
            leads += 1
            if leads == MAX_LEADS:
                break


def check_search(group, ledger):
    counts = Counter()
    selected = {}
    seen = set()
    reviewed = 0
    require(ledger["group"] == group, "Group drift")
    for pin, record in zip(projects(group), ledger["repositories"], strict=True):
        require({k: record[k] for k in pin} == pin, "Project order or pin drift")
        rows = record["pairs"]
        require(len(rows) <= HISTORY, "History overflow")
        head, tree = pin["tip"], None
        chosen = False
        leads = 0
        for row in rows:
            require(leads < MAX_LEADS, "Exceeded review limit")
            require(
                all(
                    re.fullmatch("[a-f0-9]{40}", row[k])
                    for k in ("head", "base", "head_tree", "base_tree")
                ),
                "Malformed Git object",
            )
            require(row["head"] == head and tree in (None, row["head_tree"]), "History order drift")
            head, tree = row["base"], row["base_tree"]
            require((head, row["head"]) not in seen, "Repeated history")
            seen.add((head, row["head"]))
            reason = row["screen"]
            if isinstance(reason, list):
                leads += 1
                require(reason and leads <= MAX_LEADS, "Lead budget")
                review = row["review"]
                require(review["reason"].strip(), "Missing rationale")
                if chosen:
                    require(review["decision"] == "skipped", "Project stop drift")
                    continue
                reviewed += 1
                if review["decision"] == "eligible":
                    cid = review["id"]
                    require(
                        re.fullmatch(r"[a-z][a-z0-9_]+", cid) and cid not in selected,
                        "Duplicate case",
                    )
                    chosen = True
                    selected[cid] = (pin, row)
                else:
                    require(review["decision"] == "excluded", "Missing review")
            else:
                require(
                    reason
                    in {
                        "no_license",
                        "limits",
                        "no_retry_edit",
                        "no_async_test",
                        "parse_error",
                        "review_size",
                        "insufficient_unchanged",
                    },
                    "Screen drift",
                )
                counts[reason] += 1
    require(len(selected) <= MAX_CASES and ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(ledger["repositories"]),
        pairs=len(seen),
        leads=len(seen) - sum(counts.values()),
        reviewed=reviewed,
        eligible=len(selected),
        excluded=dict(counts),
    )


def check_trace(case, records):
    trace = case["trace"]
    require(
        set(trace) == {"affected", "bypass"}
        and trace["affected"]["test"] != trace["bypass"]["test"],
        "Missing separate bypass",
    )
    for role, row in trace.items():
        sid = row["test"]
        require(
            sid in records and not records[sid]["direct_edit"] and row["rationale"].strip(),
            "Changed or missing witness",
        )
        if role == "affected":
            require(records[sid]["label"] == "affected", "Missing positive")
        spans = []
        for side in ("base", "head"):
            path, start, end = row[side]
            files = case["inputs"][side]["files"]
            require(
                path in files
                and type(start) is type(end) is int
                and 1 <= start <= end <= len(files[path].splitlines()),
                "Invalid operation range",
            )
            spans.append(files[path].splitlines()[start - 1 : end])
        if role == "affected":
            require(spans[0] != spans[1], "Unchanged operation")


def distinct_providers(cases):
    """Backstop the source review with exact ancestry and AST duplicate checks."""
    seen = set()
    for case in cases:
        keys = set()
        for side in ("base", "head"):
            commit = case["revisions"][side]["receipt"]["commit"]
            keys.add(commit["sha"])
            path, start, end = case["trace"]["affected"][side]
            tree = ast.parse(case["inputs"][side]["files"][path])
            scopes = [
                n
                for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.lineno <= start <= end <= n.end_lineno
            ]
            provider = min(scopes, key=lambda n: n.end_lineno - n.lineno, default=tree)
            keys.add(digest(ast.dump(provider).encode()))
        require(seen.isdisjoint(keys), "Shared retry implementation or revision")
        seen.update(keys)


def checked(group, opts):
    require(group in {"a", "b"}, "Unknown group")
    root = DATA / ("group-" + group)
    lock = budget.read(root, "freeze.json")
    require(lock["protocol"] == budget.file_hash(DATA / "PROTOCOL.md"), "Protocol drift")
    for name, sha in lock["files"].items():
        require(budget.file_hash(budget.safe_file(root, name)) == sha, "Source freeze drift")
    selected, summary = check_search(group, budget.read(root, "search.json"))
    require(
        set(lock["files"])
        == {"TRACE.md", "search.json", "labels.json"} | {k + ".json" for k in selected},
        "Incomplete source freeze",
    )
    labels = budget.read(root, "labels.json")
    require(
        labels["status"] == "draft"
        and labels["independent_review"] == "pending"
        and labels["drafted_before_ranking"] is True
        and labels["unclassified"] == []
        and set(labels["fresh"]) == selected.keys(),
        "Draft drift",
    )
    cases = []
    if group == "b":
        prior = DATA / "group-a"
        cases.extend(
            budget.read(prior, cid + ".json")
            for cid in budget.read(prior, "search.json")["selected"]
        )
    rows = []
    counts = Counter()
    for cid, (pin, row) in selected.items():
        case = budget.read(root, cid + ".json")
        records = labels["fresh"][cid]
        pair, _ = budget.validate_inputs(case, records, opts)
        require(
            pair.label == cid
            and case["repository"] == pin["repository"]
            and case["license"] == pin["license"]
            and case["change_url"]
            == f"https://github.com/{pin['repository']}/commit/{row['head']}",
            "Case drift",
        )
        for side in ("base", "head"):
            receipt = case["revisions"][side]["receipt"]
            require(
                receipt["commit"]["sha"] == row[side]
                and receipt["tree"]["sha"] == row[side + "_tree"]
                and not case["discovery"][side]["unparseable_files"],
                "Provenance drift",
            )
        raw = [{p: s.encode() for p, s in snap.files.items()} for snap in (pair.base, pair.head)]
        require(screen(*raw) == row["screen"], "Candidate screen drift")
        check_trace(case, records)
        cases.append(case)
        counts.update(r["label"] for r in records.values())
        rows.append((cid, "fresh", pair, records, case["review_data"]))
    distinct_providers(cases)
    summary.update(
        labels=dict(counts),
        unclassified=labels["unclassified"],
        independent_review=labels["independent_review"],
        selected=list(selected),
        freeze_sha256=budget.file_hash(root / "freeze.json"),
    )
    return rows, summary


def verify(group):
    return checked(group, {"policy": budget.CURRENT_POLICY})[1]


def inputs(group, opts):
    yield from checked(group, opts)[0]


def mirror_check(group, mirrors):
    """Optional independent replay with bare mirrors named a01.git to b12.git."""
    root = DATA / ("group-" + group)
    records = budget.read(root, "search.json")["repositories"]
    for index, pin in enumerate(projects(group), 1):
        directory = mirrors / f"{group}{index:02}.git"
        project = records[index - 1]
        for actual, row in zip(bounded_pairs(directory, pin["tip"]), project["pairs"], strict=True):
            require(
                actual == {k: v for k, v in row.items() if k != "review"}, "Mirror search drift"
            )
            if cid := row.get("review", {}).get("id"):
                stored = budget.read(root, cid + ".json")
                del stored["trace"]
                require(stored == capture(directory, pin, row, cid), "Mirror capture drift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=["a", "b"])
    parser.add_argument("--mirrors", type=Path)
    args = parser.parse_args()
    result = verify(args.group)
    if args.mirrors:
        mirror_check(args.group, args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
