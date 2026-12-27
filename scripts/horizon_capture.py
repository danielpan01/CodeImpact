"""Optional online preparation of the Horizon source panel, separate from offline CI."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import atlas_screen, lifecycle_screen, package_screen, semantic_screen
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file
from scripts.search_async_dispatch import tests

DATA = ROOT / "datasets/horizon-v1/screen"
SEARCH = {
    "PROTOCOL.md": "7c9526dc075b9bad52b13da3dad45a8204cd5281a395dabe0f513527ac1d2970",
    "queries.json": "512667380fe5f598091ed513a2b86756f14437b0d41b7c731ce68785741519d4",
}
STUDIES = (
    "argument-dispatch-v1",
    "atlas-v1",
    "batch-pipeline-v1",
    "exported-helper-v1",
    "http-dispatch-v1",
    "lifecycle-flow-v1",
    "module-scope-v1",
    "package-dispatch-v1",
    "receiver-dispatch-v1",
    "safe-runner-v1",
    "semantic-flow-v1",
)
REVIEW_LIMIT = 18
LIMITS = {"general": 140, "runner": 65, "callable": 65, "guards": 70}
PERIODS = ((2021, 2023), (2024, 2025), (2017, 2020), (2010, 2016))
GRAPHQL = """
query($term:String!) {
  search(type:REPOSITORY,query:$term,first:60) {
    nodes {
      ... on Repository {
        nameWithOwner databaseId isArchived isPrivate isFork diskUsage
        licenseInfo { spdxId }
        defaultBranchRef { name target { oid ...on Commit { history { totalCount } } } }
        tests:object(expression:"HEAD:tests") { ...on Tree { entries { name type } } }
        test:object(expression:"HEAD:test") { ...on Tree { entries { name type } } }
      }
    }
  }
}
"""


def store(path, data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    require(len(raw) <= 4_000_000, "Oversize ledger")
    with path.open("xb") as output:
        output.write(raw)


def terms(panel):
    for path, digest in SEARCH.items():
        require(file_hash(safe_file(DATA, path)) == digest, "Protocol drift")
    start, end = PERIODS[panel]
    for focus, topics in read(DATA, "queries.json").items():
        for i, topic in enumerate(topics):
            query = (
                f"{topic} language:Python size:12..500 fork:false archived:false is:public "
                f"stars:1..700 created:{start}-01-01..{end}-12-31 sort:stars"
            )
            yield f"{panel}-{focus}-{i:02}", focus, query


def pin_candidate(node, focus):
    if not node or any(node[k] is not False for k in ("isFork", "isPrivate", "isArchived")):
        return "public_identity"
    ref = node.get("defaultBranchRef")
    if not ref or "history" not in (ref.get("target") or {}):
        return "branch"
    if not 12 <= node["diskUsage"] <= 500:
        return "disk"
    license_id = (node["licenseInfo"] or {}).get("spdxId")
    if license_id not in ("MIT", "BSD-3-Clause", "Apache-2.0"):
        return "license"
    count = ref["target"]["history"]["totalCount"]
    if count < 21:
        return "history"
    found = sum(
        1
        for folder in ("test", "tests")
        for entry in (node[folder] or {}).get("entries", [])
        if entry["type"] == "blob" and re.fullmatch("test(_.+)?[.]py|.+_test[.]py", entry["name"])
    )
    if not 1 <= found <= 3:
        return "test_files"
    pin = dict(
        focus=focus,
        repository=node["nameWithOwner"],
        github_id=node["databaseId"],
        branch=ref["name"],
        tip=ref["target"]["oid"],
        commits=count,
        test_files=found,
        size=node["diskUsage"],
        license=license_id,
    )
    try:
        lifecycle_screen.validate_pin(pin)
    except ValueError:
        return "invalid"
    return pin


def query_one(focus, term):
    attempts = []
    for attempt in range(3):
        time.sleep(0.55 if not attempt else 3)
        try:
            result = subprocess.run(
                ["gh", "api", "graphql", "-f", "query=" + GRAPHQL, "-f", "term=" + term],
                timeout=45,
                capture_output=True,
                check=False,
            )
        except subprocess.TimeoutExpired:
            attempts.append("timeout")
            continue
        if result.returncode:
            attempts.append("query_error")
            continue
        nodes = json.loads(result.stdout)["data"]["search"]["nodes"]
        pins = [pin_candidate(node, focus) for node in nodes]
        exclusions = Counter(p for p in pins if isinstance(p, str))
        keep = [p for p in pins if isinstance(p, dict)]
        attempts.append("ok")
        return dict(query=term, attempts=attempts, pins=keep, excluded=exclusions)
    return dict(query=term, attempts=attempts, pins=[], excluded={})


def keys(name, tip, ident=None):
    name = name.casefold()
    return {
        "slug:" + name,
        "repo:" + name.split("/")[-1],
        "tip:" + tip,
        *([f"id:{ident}"] if ident else []),
    }


def previous():
    """Include rejected leads, depth-limited tails, side parents and unavailable tips."""
    old = atlas_screen.previous()
    for rec in read(atlas_screen.DATA, "search.json")["repositories"]:
        commits = {rec["tip"]} if rec["stop"] == "unavailable" else lifecycle_screen.history(rec)
        old.update(dict.fromkeys(commits, rec["repository"]))
    for group in ("group-a", "group-b"):
        study = ROOT / "datasets/policy-transfer-v1" / group
        for rec in read(study, "search.json")["repositories"]:
            old[rec["tip"]] = rec["repository"]
            for row in rec["pairs"]:
                old[row["head"]] = old[row["base"]] = rec["repository"]
    return old


def published_keys():
    prior = set()
    for study in STUDIES:
        frame = read(ROOT / "datasets" / study / "screen", "frame.json")
        if isinstance(frame, dict):
            frame = [p for group in frame.values() for p in group]
        for pin in frame:
            prior.update(keys(pin["repository"], pin["tip"], pin.get("github_id")))
    for oid, name in previous().items():
        prior.update(keys(name, oid))
    return prior


def pin_keys(pin):
    return keys(pin["repository"], pin["tip"], pin["github_id"])


def order_key(pin):
    return hashlib.sha256(f"horizon-v1/{pin['github_id']}".encode()).digest()


def select(catalog, previous_keys):
    """Rebuild the ordered frame from metadata without network access."""
    seen = set(previous_keys)
    lists = {k: [] for k in LIMITS}
    candidates = {k: {} for k in LIMITS}
    counts = Counter()
    for entry in catalog:
        for pin in entry["pins"]:
            lifecycle_screen.validate_pin(pin)
            require(12 <= pin["size"] <= 500 and pin["test_files"] <= 3, "Search bounds")
            if not seen.isdisjoint(pin_keys(pin)):
                counts["prior"] += 1
                continue
            group = candidates[pin["focus"]]
            if pin["github_id"] in group:
                counts["repeat_hit"] += 1
                continue
            group[pin["github_id"]] = pin
    for focus, limit in LIMITS.items():
        for pin in sorted(candidates[focus].values(), key=order_key):
            if not seen.isdisjoint(pin_keys(pin)):
                counts["repeat_identity"] += 1
            elif len(lists[focus]) >= limit:
                counts["quota"] += 1
            else:
                lists[focus].append(pin)
                seen.update(pin_keys(pin))
    frame = lists.pop("general")
    for row in zip_longest(*lists.values()):
        frame.extend(p for p in row if p)
    return frame, dict(counts)


def verify_metadata(metadata):
    periods = metadata["panels"]
    require(type(periods) is int and 1 <= periods <= len(PERIODS), "Search budget")
    blocked = published_keys() | set(metadata["earlier_matches"])
    entries = []
    for panel in range(periods):
        for key, focus, term in terms(panel):
            record = metadata["queries"][key]
            attempts = record["attempts"]
            ok = bool(attempts) and attempts[-1] == "ok"
            require(
                record["query"] == term
                and 1 <= len(attempts) <= 3
                and set(attempts[:-1] if ok else attempts) <= {"query_error", "timeout"}
                and (ok or (len(attempts) == 3 and not record["pins"] and not record["excluded"]))
                and all(v["focus"] == focus for v in record["pins"])
                and all(type(n) is int and n > 0 for n in record["excluded"].values())
                and len(record["pins"]) + sum(record["excluded"].values()) <= 60,
                "Metadata retrieval drift",
            )
            entries.append(record)
        frame, counts = select(entries, blocked)
        if panel < periods - 1:
            require(len(frame) < sum(LIMITS.values()), "Unnecessary metadata extension")
    require(
        len(entries) == len(metadata["queries"])
        and (periods == len(PERIODS) or len(frame) == sum(LIMITS.values()))
        and counts == metadata["excluded"],
        "Frame stopping drift",
    )
    return frame


def collect_panel(work, panel):
    # Parallelize only independent metadata calls. Reconstruct order from the plan.
    def fetch(item):
        key, focus, query = item
        path = work / f"{key}.json"
        if not path.exists():
            result = query_one(focus, query)
            store(path, result)
            print(key, len(result["pins"]), result["attempts"], flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, terms(panel)))


def build_frame(work, prior_catalog):
    """Optional collection needs a local inventory of earlier filename-only searches."""
    old = read(prior_catalog.parent, prior_catalog.name)
    prior_keys = set(old["keys"])
    require(prior_keys and old["files"], "Missing earlier metadata")
    blocked = published_keys() | prior_keys
    queries = {}
    for panel in range(len(PERIODS)):
        collect_panel(work, panel)
        for key, _, _ in terms(panel):
            queries[key] = read(work, key + ".json")
        frame, excluded = select(queries.values(), blocked)
        print("Frame after panel", panel, Counter(p["focus"] for p in frame), flush=True)
        if len(frame) == sum(LIMITS.values()):
            break
    observed = {k for v in queries.values() for pin in v["pins"] for k in pin_keys(pin)}
    metadata = dict(
        panels=panel + 1,
        queries=queries,
        excluded=excluded,
        earlier_matches=sorted(observed & prior_keys),
        earlier_inventory_sha256=file_hash(prior_catalog),
        earlier_files=old["files"],
    )
    require(frame == verify_metadata(metadata), "Frame drift")
    store(work / "metadata.json", metadata)
    store(work / "frame.json", frame)


GIT = (
    "git",
    "-c",
    "core.hooksPath=/dev/null",
    "-c",
    "protocol.allow=never",
    "-c",
    "protocol.https.allow=always",
    "-c",
    "http.followRedirects=false",
    "-c",
    "transfer.fsckobjects=true",
    "-c",
    "fetch.fsckobjects=true",
    "-c",
    "gc.auto=0",
)


def transport(repo, pin):
    """Create an isolated bare store. Only a validated HTTPS slug and object ID cross."""
    lifecycle_screen.validate_pin(pin)
    env = {
        "PATH": os.environ["PATH"],
        "LANG": "C",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_LFS_SKIP_SMUDGE": "1",
    }
    repo.mkdir(mode=0o700)
    subprocess.run([*GIT, "init", "--bare", "--template=", "-q", str(repo)], check=True, env=env)
    command = [
        *GIT,
        "--git-dir",
        str(repo),
        "fetch",
        "-q",
        "--no-tags",
        "--no-recurse-submodules",
        "--no-auto-maintenance",
        "--depth=41",
        "https://github.com/" + pin["repository"] + ".git",
        pin["tip"],
    ]
    attempts = []
    for attempt in range(3):
        if attempt:
            time.sleep(2 * attempt)
        try:
            result = subprocess.run(command, capture_output=True, timeout=65, env=env)
        except subprocess.TimeoutExpired:
            attempts.append("timeout")
            continue
        if result.returncode:
            attempts.append(f"exit_{result.returncode}")
        else:
            attempts.append("ok")
            break
    return attempts


def inspect_project(repo, pin, attempts):
    if attempts[-1] != "ok":
        return dict(**pin, attempts=attempts, stop="unavailable", reason="Exact tip unavailable.")
    pairs = list(package_screen.pairs(repo, pin["tip"]))
    leads = [row for row in pairs if isinstance(row["screen"], dict)]
    stop = (
        "lead_limit"
        if len(leads) == package_screen.LEADS
        else "history_limit"
        if len(pairs) == package_screen.HISTORY
        else "root"
    )
    chain = (
        package_screen.git(repo, "rev-list", "--first-parent", "--max-count=41", pin["tip"])
        .decode()
        .splitlines()
    )
    if stop == "root":
        raw = package_screen.git(repo, "cat-file", "commit", chain[-1])
        headers = raw.split(b"\n\n", 1)[0].splitlines()
        require(not any(line.startswith(b"parent ") for line in headers), "Truncated history")
    record = dict(**pin, attempts=attempts, stop=stop, pairs=pairs, chain=chain)
    record["side_history"] = semantic_screen.side_history(repo, record)
    lifecycle_screen.history(record)
    for index, row in enumerate(leads, 1):
        revisions = {
            side: package_screen.source_data.source(repo, row[side]) for side in ("base", "head")
        }
        sizes = [len(tests(revision)) for revision in revisions.values()]
        row["discoveries"] = sizes
        if max(sizes) <= REVIEW_LIMIT:
            texts = {
                side: {p: raw.decode() for p, raw in rev.items()} for side, rev in revisions.items()
            }
            store(repo.with_suffix(f".{index}.review"), texts)
    return record


LEGACY = (
    "annotation-impact-v1/holdout/search.json",
    "async-dispatch-v1/search.json",
    "branch-ranking-v1/search.json",
    "evidence-priority-v1/search.json",
    "export-reader-history-v1/search.json",
    "fixed-budget-v1/search.json",
    "fixture-getter-validation/search.json",
    "fixture-receiver-validation/search.json",
    "formatter-exports-v1/search.json",
    "guarded-typing-v1/search.json",
    "heldout-ranking-v1/search.json",
    "inherited-read-ties-v1/search.json",
    "initialization-impact-v1/search.json",
    "postponed-imports-v1/search.json",
    "real-bound-alias-v1/search.json",
    "real-consumed-generator-v1/search.json",
    "real-export-list-v1/search.json",
    "real-export-membership-v1/search.json",
    "real-fixture-instances-v1/search.json",
    "real-fixture-stream-v1/search.json",
    "real-fresh-method-v1/search.json",
    "real-inherited-members-v1/search.json",
    "real-v9/search.json",
    "retry-cells-v1/search.json",
    "retry-policy-v1/search.json",
    "retry-wrappers-v1/search.json",
    "returned-wrappers-v1/search.json",
    "subprocess-validation/search.json",
    "test-package-alias-v1/search.json",
)


def older_receipts():
    """Earlier, nonuniform search formats outside the chained screen index."""
    identities, objects = set(), set()
    for relative in LEGACY:
        raw = safe_file(ROOT / "datasets", relative).read_bytes()
        objects.update(
            v.decode() for v in re.findall(rb"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", raw)
        )
        for slug in re.findall(rb'"repository"\s*:\s*"([a-zA-Z0-9._-]+/[a-zA-Z0-9._-]+)"', raw):
            name = slug.decode().casefold()
            identities.update((name, name.split("/")[-1]))
    return identities, objects


def prior_rejection(pin, index):
    names, objects = index
    name = pin["repository"].casefold()
    if pin["tip"] in objects or not names.isdisjoint((name, name.split("/")[-1])):
        return dict(
            **pin,
            stop="prior_identity",
            attempts=[],
            reason="Historical search receipt matches project identity or tip.",
        )
    return None


def acquire(work, pins):
    """Acquire a locked frame only. Retain a receipt before scanning each bare store."""

    legacy = older_receipts()

    def one(item):
        i, pin = item
        repo = work / f"p{i:03}.git"
        receipt = repo.with_suffix(".attempts")
        ledger = repo.with_suffix(".ledger")
        if ledger.exists():
            return
        if rejection := prior_rejection(pin, legacy):
            store(ledger, rejection)
            return
        if not receipt.exists():
            store(receipt, dict(pin=pin, attempts=transport(repo, pin)))
        record = read(work, receipt.name)
        require(record["pin"] == pin and not repo.is_symlink(), "Unexpected local store")
        result = inspect_project(repo, pin, record["attempts"])
        store(ledger, result)
        print(i, result["stop"], record["attempts"], flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(one, enumerate(pins, 1)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Private directory outside the source tree")
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--prior-catalog", type=Path, help="Collect metadata only")
    actions.add_argument("--acquire", action="store_true", help="Fetch the frozen frame only")
    args = parser.parse_args()
    if args.prior_catalog:
        build_frame(args.work, args.prior_catalog)
    else:
        from scripts.horizon_screen import projects

        acquire(args.work, projects())
