"""Optional network preparation of the Relay source-only panel."""

import argparse
import hashlib
import json
import re
import warnings
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from operator import itemgetter

from codeimpact.real_evaluate import require
from scripts import compass_capture, horizon_capture, lifecycle_screen, relay_fresh_objects
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file

DATA = ROOT / "datasets" / "relay-fresh-v1" / "screen"
WORK = ROOT / "reports" / "relay-fresh-work"
PLAN = "bcedf5db95d19e3f329402a697c48c9124cf48e0007eed103bfe632a48f150e1"
LIMITS = {"general": 60, "web": 96, "object": 72, "fixture": 72}


def terms():
    path = safe_file(DATA, "PROTOCOL.md")
    require(file_hash(path) == PLAN, "Relay protocol drift")
    panels = re.findall(r"^\* (\w+) (\d+) — (.+)$", path.read_text(), re.MULTILINE)
    require([(group, int(n)) for group, n, _ in panels] == list(LIMITS.items()), "Panel drift")
    for group, _, words in panels:
        for i, word in enumerate(words.split()):
            yield (
                f"{group}_{i:02}",
                group,
                f"{word} language:Python size:12..260 fork:false archived:false "
                "is:public license:mit stars:1..1500 sort:stars",
            )


def earlier():
    blocked = compass_capture.blocked_keys()
    for record in read(compass_capture.DATA, "search.json"):
        if record["stop"] not in {"unavailable", "prior_identity"}:
            blocked.update("tip:" + oid for oid in lifecycle_screen.history(record))
    for item in read(compass_capture.DATA, "metadata.json")["queries"].values():
        for pin in item["pins"]:
            blocked.update(horizon_capture.pin_keys(pin))
    return blocked


def order(hits, prior):
    def rank(pin):
        return hashlib.sha256(f"relay-fresh-v1/{pin['github_id']}".encode()).digest()

    taken = set(prior)
    pins = []
    excluded = Counter()
    for group, panel in groupby(hits, key=itemgetter(0)):
        seen = set()
        eligible = []
        for _, rows in panel:
            for pin in rows:
                lifecycle_screen.validate_pin(pin)
                require(pin["focus"] == group, "Detached hit")
                if pin["license"] != "MIT" or not 12 <= pin["size"] <= 260 or pin["test_files"] > 3:
                    excluded["outside"] += 1
                    continue
                keys = horizon_capture.pin_keys(pin)
                if not taken.isdisjoint(keys):
                    excluded["blocked"] += 1
                elif not seen.isdisjoint(keys):
                    excluded["repeat"] += 1
                else:
                    seen.update(keys)
                    eligible.append(pin)
        for i, pin in enumerate(sorted(eligible, key=rank)):
            if i < LIMITS[group]:
                pins.append(pin)
                taken.update(horizon_capture.pin_keys(pin))
            else:
                excluded["quota"] += 1
    return pins, dict(excluded)


def frame(queries, prior=None):
    hits = []
    for name, group, term in terms():
        item = queries[name]
        attempts = item["attempts"]
        ok = attempts and attempts[-1] == "ok"
        require(
            item["query"] == term
            and 1 <= len(attempts) <= 3
            and set(attempts[:-1] if ok else attempts) <= {"timeout", "query_error"}
            and (ok or (len(attempts) == 3 and not item["pins"] and not item["excluded"]))
            and all(type(n) is int and n > 0 for n in item["excluded"].values())
            and len(item["pins"]) + sum(item["excluded"].values()) <= 60,
            "Detached metadata query",
        )
        hits.append((group, item["pins"]))
    require(len(queries) == len(hits), "Extra queries")
    pins, excluded = order(hits, earlier() if prior is None else prior)
    return dict(pins=pins, excluded=excluded, protocol=PLAN)


def panel_seals(queries, prior):
    """Recompute the metadata and frame prefix locked before reading each panel."""

    def digest(data):
        raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        return hashlib.sha256(raw).hexdigest()

    panels = {}
    metadata = {}
    hits = []
    for group, panel in groupby(terms(), key=itemgetter(1)):
        for name, _, _ in panel:
            metadata[name] = queries[name]
            hits.append((group, queries[name]["pins"]))
        pins, excluded = order(hits, prior)
        panels[group] = dict(
            metadata=digest(metadata),
            frame=digest(dict(pins=pins, excluded=excluded, protocol=PLAN)),
        )
    return panels


def collect():
    require(not (DATA / "metadata.json").exists(), "Metadata already frozen")

    def query(row):
        name, group, term = row
        path = WORK / (name + ".json")
        if not path.exists():
            horizon_capture.store(path, horizon_capture.query_one(group, term))
        hit = read(WORK, path.name)
        print(name, len(hit["pins"]), hit["attempts"], flush=True)
        return name, hit

    with ThreadPoolExecutor(max_workers=2) as pool:
        metadata = dict(pool.map(query, terms()))
    prior = earlier()
    panel = frame(metadata, prior)
    horizon_capture.store(DATA / "metadata.json", metadata)
    horizon_capture.store(DATA / "frame.json", panel)
    horizon_capture.store(DATA / "panels.json", panel_seals(metadata, prior))
    print(Counter(pin["focus"] for pin in panel["pins"]), panel["excluded"])


def acquire(pins):
    """Resume the sealed frame serially. Reopening a mirror rechecks its ledger."""
    legacy = horizon_capture.older_receipts()
    for i, pin in enumerate(pins, 1):
        repo = WORK / f"p{i:03}.git"
        receipt = repo.with_suffix(".attempts")
        ledger = repo.with_suffix(".ledger")
        result = horizon_capture.prior_rejection(pin, legacy)
        if not result:
            if not receipt.exists():
                attempts = horizon_capture.transport(repo, pin)
                horizon_capture.store(receipt, dict(pin=pin, attempts=attempts))
            record = read(WORK, receipt.name)
            require(record["pin"] == pin and not repo.is_symlink(), "Unexpected local store")
            result = relay_fresh_objects.inspect_project(repo, pin, record["attempts"])
        if not ledger.exists():
            horizon_capture.store(ledger, result)
        require(read(WORK, ledger.name) == result, "Local search drift")
        print(i, result["stop"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["metadata", "acquire"])
    args = parser.parse_args()
    warnings.simplefilter("ignore", SyntaxWarning)
    WORK.mkdir(mode=0o700, exist_ok=True)
    require(WORK.resolve() == WORK, "Unsafe work directory")
    if args.action == "metadata":
        collect()
    else:
        frozen = read(DATA, "frame.json")
        require(frozen == frame(read(DATA, "metadata.json")), "Frame drift")
        acquire(frozen["pins"])
