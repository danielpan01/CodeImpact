"""Optional, networked Compass source sampling. No recommendations or labeled inputs."""

import argparse
import hashlib
import warnings
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import horizon_capture as capture
from scripts import lifecycle_screen
from scripts import vantage_capture as prior
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file

DATA = ROOT / "datasets" / "compass-fresh-v1" / "screen"
PLAN = "ad940dc4affc7b9a353e1631cdaf5f8dccf05cceeb2e7ac7f103ae997d722586"
LIMIT = 240


def terms(panel):
    path = safe_file(DATA, "PROTOCOL.md")
    require(file_hash(path) == PLAN, "Compass plan drift")
    words = path.read_text().split("Terms (space-delimited, in order)\n\n")[1].split("\n\n")[0]
    period = ("", " created:2017-01-01..2022-12-31", " created:2023-01-01..2026-12-31")[panel]
    for i, word in enumerate(dict.fromkeys(words.split())):
        yield (
            f"q{panel}_{i:03}",
            (
                f"{word} language:Python size:12..260 fork:false archived:false "
                f"is:public license:mit stars:1..1500{period} sort:stars"
            ),
        )


def history():
    seen = prior.Ancestry().old
    for cohort in ["general", "enriched"]:
        for row in read(prior.DATA, "search-" + cohort + ".json")["repositories"]:
            if row["stop"] not in ("unavailable", "prior_identity"):
                seen.update(lifecycle_screen.history(row))
    return seen


def blocked_keys():
    result = prior.published_keys() | prior.inherited_matches()
    for query in read(prior.DATA, "metadata.json")["queries"].values():
        for pin in query["pins"]:
            result.update(capture.pin_keys(pin))
    result.update("tip:" + x for x in history())
    return result


def ordered(queries, blocked):
    accepted = []
    used = set()
    counts = Counter()
    for item in queries:
        for p in item["pins"]:
            lifecycle_screen.validate_pin(p)
            keys = capture.pin_keys(p)
            if p["license"] != "MIT" or not 12 <= p["size"] <= 260 or p["test_files"] > 3:
                counts["outside"] += 1
            elif not blocked.isdisjoint(keys):
                counts["blocked"] += 1
            elif not used.isdisjoint(keys):
                counts["repeat"] += 1
            else:
                accepted.append(p)
                used.update(keys)

    def order(p):
        return hashlib.sha256(f"compass-fresh-v1/{p['github_id']}".encode()).digest()

    counts["quota"] = max(0, len(accepted) - LIMIT)
    return [
        dict(p, focus="enriched" if i % 2 else "general")
        for i, p in enumerate(sorted(accepted, key=order)[:LIMIT])
    ], dict(counts)


def frame(meta):
    blocked = blocked_keys()
    queries = []
    expected = []
    n = meta["panels"]
    require(type(n) is int and 1 <= n <= 3, "Search bounds")
    for panel in range(n):
        for name, term in terms(panel):
            q = meta["queries"][name]
            require(term == q["query"] and 1 <= len(q["attempts"]) <= 3, "Query drift")
            require(
                (q["attempts"][-1] == "ok" or not q["pins"])
                and len(q["pins"]) + sum(q["excluded"].values()) <= 60,
                "Hit count",
            )
            expected.append(name)
            queries.append(q)
        pins, counts = ordered(queries, blocked)
        require((len(pins) == LIMIT or panel == 2) == (panel == n - 1), "Stop drift")
    require(
        sorted(meta["queries"]) == expected and counts == meta["excluded"],
        "Ledger drift",
    )
    return pins


def collect(work):
    blocked = blocked_keys()
    queries = {}

    def fetch(row):
        name, term = row
        path = work / (name + ".json")
        if not path.exists():
            capture.store(path, capture.query_one("general", term))
        hit = read(work, path.name)
        require(hit["query"] == term, "Detached search")
        print(name, len(hit["pins"]), hit["attempts"], flush=True)
        return name, hit

    for panel in range(3):
        with ThreadPoolExecutor(max_workers=2) as pool:
            queries.update(pool.map(fetch, terms(panel)))
        pins, counts = ordered(queries.values(), blocked)
        print("Slots", len(pins), counts, flush=True)
        if len(pins) == LIMIT:
            break
    meta = dict(queries=queries, panels=panel + 1, excluded=counts)
    require(pins == frame(meta), "Frame drift")
    capture.store(work / "metadata.json", meta)
    capture.store(work / "frame.json", pins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("action", choices=["metadata", "acquire"])
    args = parser.parse_args()
    warnings.simplefilter("ignore", SyntaxWarning)
    if args.action == "metadata":
        collect(args.work)
    else:
        pins = frame(read(args.work, "metadata.json"))
        require(read(args.work, "frame.json") == pins, "Unbound frame")
        capture.acquire(args.work, pins)
