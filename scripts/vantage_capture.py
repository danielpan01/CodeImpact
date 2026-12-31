"""Metadata-only Vantage sampling and optional pinned Git object capture. No predictions."""

import argparse
import hashlib
import re
import warnings
from collections import Counter
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from codeimpact.real_evaluate import require
from scripts import helper_screen, lifecycle_screen, prism_screen_capture, semantic_screen
from scripts import horizon_capture as capture
from scripts import meridian_screen_capture as meridian
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file

Record = dict[str, Any]

DATA = ROOT / "datasets/vantage-v1/screen"
SEARCH = {"PROTOCOL.md": "b2663aed7aaf8bf0a9f516b807e7d4aab85a90340603a8ea59c755db1b9d244d"}
PLAN = {
    **SEARCH,
    "metadata.json": "069440026c68c4eb51afdc13d7623590a6032d9a91c686136b7c8485c0e1b8d9",
    "frame.json": "575f02435b69444bb91e29cc99c131c5223383a2c6a1c75187bbbe27e1c62ed8",
}
# Meridian opened 2020-2025 with 0..100 stars. These are the periods it never searched.
PERIODS = (
    (2014, 2019, "0..100"),
    (2026, 2026, "0..100"),
    (2020, 2025, "101..1500"),
    (2014, 2019, "101..1500"),
    (2026, 2026, "101..1500"),
    (2008, 2013, "0..100"),
    (2008, 2013, "101..1500"),
)
LIMITS = {"general": 260, "runner": 70, "callable": 90, "guards": 100}
# The first captures, read neither by the chained history index nor by capture.LEGACY.
EARLIEST = (
    "corpus/real/selection.json",
    "corpus/real-v2/selection.json",
    "corpus/real-v3/selection.json",
    "corpus/real-v4/selection.json",
    "datasets/real-v5/selection.json",
    "datasets/real-v6/candidates.json",
    "datasets/real-v7/candidates.json",
    "datasets/real-v8/selection.json",
    "datasets/branch-ranking-v1/case.json",
    "datasets/fixed-budget-v1/cli_binary_input.json",
    "datasets/fixed-budget-v1/isort_indentation.json",
    "datasets/heldout-ranking-v1/case.json",
    "datasets/schema-validation/snapshot.json",
)
GAP = {
    "available": False,
    "substitute": "Published earlier_matches of the Horizon, Prism and Meridian metadata",
    "consequence": "A project known only to the private filename inventory could return.",
}


def terms(panel: int) -> Iterator[tuple[str, str, str]]:
    for name, digest in SEARCH.items():
        require(file_hash(safe_file(DATA, name)) == digest, "Vantage protocol drift")
    old = prism_screen_capture.DATA
    require(
        file_hash(safe_file(old, "queries.json")) == prism_screen_capture.SEARCH["queries.json"],
        "Topic drift",
    )
    start, end, stars = PERIODS[panel]
    for focus, topics in read(old, "queries.json").items():
        for i, topic in enumerate(topics):
            query = (
                f"{topic} language:Python size:12..360 fork:false archived:false is:public "
                f"license:mit stars:{stars} created:{start}-01-01..{end}-12-31 sort:updated"
            )
            yield f"{panel}-{focus}-{i:02}", focus, query


def previous() -> dict[str, str]:
    """Observed commit to project, for the chained studies and all of Meridian."""
    old = meridian.previous()
    for group in ("general", "enriched"):
        for rec in read(meridian.DATA, f"search-{group}.json")["repositories"]:
            commits = (
                {rec["tip"]}
                if rec["stop"] in ("unavailable", "prior_identity")
                else lifecycle_screen.history(rec)
            )
            old.update(dict.fromkeys(commits, rec["repository"]))
    return old


def earliest() -> tuple[set[str], set[str]]:
    """Names and objects in the receipts that predate the chained history index."""
    names, objects = capture.older_receipts()
    for relative in EARLIEST:
        raw = safe_file(ROOT, relative).read_bytes()
        objects.update(
            v.decode() for v in re.findall(rb"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", raw)
        )
        for slug in re.findall(
            rb'"repository"\s*:\s*"(?:https://github\.com/)?([\w.-]+/[\w.-]+)"', raw
        ):
            name = slug.decode().casefold()
            names.update((name, name.split("/")[-1]))
    return names, objects


def published_keys() -> set[str]:
    """Meridian's exclusions, everything Meridian observed and the earliest captures."""
    seen = meridian.published_keys()
    # The Meridian frame is a subset of its metadata pins.
    for query in read(meridian.DATA, "metadata.json")["queries"].values():
        for pin in query["pins"]:
            seen.update(capture.pin_keys(pin))
    for oid, name in previous().items():
        seen.update(capture.keys(name, oid))
    names, objects = earliest()
    seen.update(("slug:" if "/" in name else "repo:") + name for name in names)
    seen.update("tip:" + oid for oid in objects)
    return seen


def inherited_matches() -> set[str]:
    """Stands in for the private inventory that Horizon authenticated."""
    return {
        key
        for study in (capture, prism_screen_capture, meridian)
        for key in read(study.DATA, "metadata.json")["earlier_matches"]
    }


def inventory_gap() -> Record:
    digest = read(capture.DATA, "metadata.json")["earlier_inventory_sha256"]
    return dict(GAP, sha256=digest, substitute_keys=len(inherited_matches()))


def order_key(pin: Record) -> bytes:
    return hashlib.sha256(f"vantage-v1/{pin['github_id']}".encode()).digest()


def select(catalog: Iterable[Record], previous_keys: set[str]) -> tuple[list[Record], Record]:
    """Rebuild the ordered frame from metadata without network access."""
    seen = set(previous_keys)
    lists: dict[str, list[Record]] = {k: [] for k in LIMITS}
    candidates: dict[str, dict[int, Record]] = {k: {} for k in LIMITS}
    counts: Counter[str] = Counter()
    for entry in catalog:
        for pin in entry["pins"]:
            lifecycle_screen.validate_pin(pin)
            require(12 <= pin["size"] <= 500 and pin["test_files"] <= 3, "Search bounds")
            if pin["license"] != "MIT":
                counts["license"] += 1
            elif pin["size"] > 360:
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


def verify_metadata(metadata: Record) -> list[Record]:
    """Replay the search plan offline and return the frame it determines."""
    require(metadata["earlier_inventory"] == inventory_gap(), "Inventory gap record drift")
    periods = metadata["panels"]
    require(type(periods) is int and 1 <= periods <= len(PERIODS), "Search budget")
    substitute = inherited_matches()
    blocked = published_keys() | substitute
    entries = []
    for panel in range(periods):
        for key, focus, term in terms(panel):
            require(key in metadata["queries"], "Missing metadata query")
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
    observed = {k for entry in entries for pin in entry["pins"] for k in capture.pin_keys(pin)}
    require(
        metadata["earlier_matches"] == sorted(observed & substitute),
        "Prior identity intersection drift",
    )
    return frame


def collect_panel(work: Path, panel: int) -> None:
    def fetch(item: tuple[str, str, str]) -> None:
        key, focus, query = item
        path = work / f"{key}.json"
        if not path.exists():
            result = capture.query_one(focus, query)
            capture.store(path, result)
            print(key, len(result["pins"]), result["attempts"], flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, terms(panel)))


def build_frame(work: Path) -> None:
    substitute = inherited_matches()
    blocked = published_keys() | substitute
    queries: Record = {}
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
        earlier_matches=sorted(observed & substitute),
        earlier_inventory=inventory_gap(),
    )
    require(verify_metadata(metadata) == frame, "Frame drift")
    capture.store(work / "metadata.json", metadata)
    capture.store(work / "frame.json", frame)


def projects() -> list[Record]:
    """The frozen frame, authenticated and rebuilt from its metadata."""
    for name, digest in PLAN.items():
        require(file_hash(safe_file(DATA, name)) == digest, f"Source drift in {name}")
    frame = read(DATA, "frame.json")
    require(frame == verify_metadata(read(DATA, "metadata.json")), "Frame drift")
    return frame


class Ancestry:
    """Commits observed by earlier studies, then by each slot in frame order."""

    def __init__(self) -> None:
        self.old = set(previous()) | earliest()[1]
        self.seen: set[str] = set()

    def add(self, record: Record) -> bool:
        """Remember one captured slot. True when it shares history with anything before it."""
        revisions = lifecycle_screen.history(record)
        shared = not (revisions.isdisjoint(self.old) and revisions.isdisjoint(self.seen))
        self.seen.update(revisions)
        return shared


def slots(work: Path) -> list[Record]:
    """Private mechanical ledgers in frame order, with the shared-history flag added."""
    ancestry = Ancestry()
    records = []
    for number, pin in enumerate(projects(), 1):
        name = f"p{number:03}"
        record = read(work, name + ".ledger")
        require({k: record[k] for k in pin} == pin, "Reordered or altered pin")
        if record["stop"] != "prior_identity":
            receipt = dict(pin=pin, attempts=record["attempts"])
            require(read(work, name + ".attempts") == receipt, "Private transport receipt drift")
        if record["stop"] not in ("prior_identity", "unavailable"):
            record["overlap"] = ancestry.add(record)
        records.append(record)
    return records


def detailed(
    work: Path, records: list[Record]
) -> Iterator[tuple[int, int, Record, Record, dict[str, dict[str, str]]]]:
    """Slot, pair, record, row and source of every lead within the review limit."""
    for number, record in enumerate(records, 1):
        lead = 0
        for pair, row in enumerate(record.get("pairs", []), 1):
            if isinstance(row["screen"], str):
                continue
            lead += 1
            if max(row["discoveries"]) <= capture.REVIEW_LIMIT:
                yield number, pair, record, row, read(work, f"p{number:03}.{lead}.review")


def layouts(work: Path, records: list[Record]) -> list[Record]:
    """Path inventories for the module identity check, admitted or not."""
    return [
        dict(
            repository=record["repository"],
            base=row["base"],
            head=row["head"],
            files={side: sorted(texts) for side, texts in source.items()},
        )
        for _, _, record, row, source in detailed(work, records)
    ]


def write_leads(work: Path) -> None:
    """One inert file per reviewable lead. Nothing here judges eligibility."""
    from scripts.prism_events import layout

    records = slots(work)
    for group in ("general", "enriched"):
        part = [r for r in records if semantic_screen.population(r) == group]
        capture.store(work / f"search-{group}.json", dict(repositories=part, selected=[]))
    capture.store(work / "layout.json", layouts(work, records))
    folder = work / "leads"
    folder.mkdir(mode=0o700)
    index = []
    for number, pair, record, row, source in detailed(work, records):
        snapshots = {side: SimpleNamespace(files=files) for side, files in source.items()}
        if record["overlap"] or layout(SimpleNamespace(**snapshots)):
            continue
        blank = dict(row, review=dict(kind="", fixtures=[]))
        case = helper_screen.capture(work / f"p{number:03}.git", record, blank, "lead")
        require({k: v["files"] for k, v in case["inputs"].items()} == source, "Source drift")
        entry = dict(
            slot=number,
            pair=pair,
            stratum=semantic_screen.population(record),
            base=row["base"],
            head=row["head"],
            module=row["screen"]["path"],
        )
        name = f"{number:03}-{pair:02}.json"
        licenses = {k: v["receipt"]["license"] for k, v in case["revisions"].items()}
        capture.store(
            folder / name,
            dict(
                **entry,
                files=source,
                discovery={k: v["discovered_ids"] for k, v in case["discovery"].items()},
                configuration={k: sorted(v) for k, v in case["review_data"].items()},
                # Declared environment and attribution, which admission also has to check.
                root_text={
                    k: v | {licenses[k]["path"]: licenses[k]["text"]}
                    for k, v in case["review_data"].items()
                },
            ),
        )
        digest = file_hash(folder / name)
        index.append(dict(**entry, file=name, discoveries=row["discoveries"], sha256=digest))
    capture.store(folder / "index.json", index)
    print("Leads", Counter(entry["stratum"] for entry in index), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Private directory outside the source tree")
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--metadata", action="store_true", help="Collect metadata only")
    actions.add_argument("--acquire", action="store_true", help="Fetch the frozen frame only")
    actions.add_argument("--leads", action="store_true", help="Write private reviewable leads")
    args = parser.parse_args()
    # Python can warn about upstream text and print its file name.
    warnings.simplefilter("ignore", SyntaxWarning)
    if args.metadata:
        build_frame(args.work)
    elif args.acquire:
        capture.acquire(args.work, projects())
    else:
        write_leads(args.work)
