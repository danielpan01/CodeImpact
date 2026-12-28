"""Metadata-only Prism sampling and optional pinned Git object capture. No predictions."""

import argparse
import hashlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import horizon_capture as capture
from scripts import lifecycle_screen
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file

DATA = ROOT / "datasets/prism-v1/screen"
SEARCH = {
    "PROTOCOL.md": "9a0949d4203c6a56d6a676a2aa07c66088d0b83dc9262689070ca24a5a03a762",
    "queries.json": "6d1a2ab0d51e552d9ce9d5950d398e83b851601792ce8a40fbb00c177993bc69",
}
PERIODS = ((2019, 2023), (2024, 2025), (2015, 2018), (2026, 2026), (2010, 2014))
LIMITS = {"general": 210, "runner": 65, "callable": 80, "guards": 95}


def terms(panel):
    for name, digest in SEARCH.items():
        require(file_hash(safe_file(DATA, name)) == digest, "Prism protocol drift")
    start, end = PERIODS[panel]
    for focus, topics in read(DATA, "queries.json").items():
        for i, topic in enumerate(topics):
            query = (
                f"{topic} language:Python size:12..240 fork:false archived:false is:public "
                f"stars:1..700 created:{start}-01-01..{end}-12-31 sort:stars"
            )
            yield f"{panel}-{focus}-{i:02}", focus, query


def previous():
    old = capture.previous()
    for rec in read(capture.DATA, "search.json")["repositories"]:
        commits = (
            {rec["tip"]}
            if rec["stop"] in ("unavailable", "prior_identity")
            else lifecycle_screen.history(rec)
        )
        old.update(dict.fromkeys(commits, rec["repository"]))
    return old


def published_keys():
    seen = capture.published_keys()
    for query in read(capture.DATA, "metadata.json")["queries"].values():
        for pin in query["pins"]:
            seen.update(capture.pin_keys(pin))
    return seen


def order_key(pin):
    return hashlib.sha256(f"prism-v1/{pin['github_id']}".encode()).digest()


def select(catalog, previous_keys):
    seen = set(previous_keys)
    lists = {k: [] for k in LIMITS}
    candidates = {k: {} for k in LIMITS}
    counts = Counter()
    for entry in catalog:
        for pin in entry["pins"]:
            lifecycle_screen.validate_pin(pin)
            require(12 <= pin["size"] <= 500 and pin["test_files"] <= 3, "Search bounds")
            if pin["size"] > 240:
                counts["disk"] += 1
            elif not seen.isdisjoint(capture.pin_keys(pin)):
                counts["prior"] += 1
            elif pin["github_id"] in candidates[pin["focus"]]:
                counts["repeat_hit"] += 1
            else:
                candidates[pin["focus"]][pin["github_id"]] = pin
    for focus, limit in LIMITS.items():
        for pin in sorted(candidates[focus].values(), key=order_key):
            if not seen.isdisjoint(capture.pin_keys(pin)):
                counts["repeat_identity"] += 1
            elif len(lists[focus]) >= limit:
                counts["quota"] += 1
            else:
                lists[focus].append(pin)
                seen.update(capture.pin_keys(pin))
    frame = lists.pop("general")
    for row in zip_longest(*lists.values()):
        frame.extend(p for p in row if p)
    return frame, dict(counts)


def verify_metadata(metadata):
    require(
        metadata["earlier_inventory_sha256"]
        == read(capture.DATA, "metadata.json")["earlier_inventory_sha256"],
        "Historical inventory identity drift",
    )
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
    def fetch(item):
        key, focus, query = item
        path = work / f"{key}.json"
        if not path.exists():
            result = capture.query_one(focus, query)
            capture.store(path, result)
            print(key, len(result["pins"]), result["attempts"], flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, terms(panel)))


def build_frame(work, prior_catalog):
    old = read(prior_catalog.parent, prior_catalog.name)
    prior_keys = set(old["keys"])
    digest = file_hash(prior_catalog)
    require(
        digest == read(capture.DATA, "metadata.json")["earlier_inventory_sha256"],
        "Earlier metadata missing or changed",
    )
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
    observed = {k for v in queries.values() for pin in v["pins"] for k in capture.pin_keys(pin)}
    metadata = dict(
        panels=panel + 1,
        queries=queries,
        excluded=excluded,
        earlier_matches=sorted(observed & prior_keys),
        earlier_inventory_sha256=digest,
    )
    require(verify_metadata(metadata) == frame, "Frame drift")
    capture.store(work / "metadata.json", metadata)
    capture.store(work / "frame.json", frame)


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
        from scripts.prism_screen import projects

        capture.acquire(args.work, projects())
