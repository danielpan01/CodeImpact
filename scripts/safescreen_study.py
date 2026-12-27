"""Validate safe-runner v1 prospective judgments without generating recommendations."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import lifecycle_screen as prior
from scripts import receiver_screen, semantic_screen
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file
from scripts.helper_screen import capture

DATA = ROOT / "datasets/safe-runner-v1/screen"
PLAN = {
    "PROTOCOL.md": "406d451d7136c19bae0380dddb6fb005abf892358967567d8a1f43bb0c1575dc",
    "frame.json": "a2031ecedd123cf2a12bfad74d8dc1755d9d30655c71fd3de160f9e98a7943a4",
}
FREEZE = "ec61053092a88bb1f37e17b6e601088a2ac9d38ca6e510dbc6233a91c55205b2"
AUTHOR = "Codex source reviewer, safe-runner v1"
PRIORITY = ("ini", "toml", "cfg")
CAP = 6


def projects():
    """Authenticate the source-independent order before considering any labels."""
    for filename, digest in PLAN.items():
        require(file_hash(safe_file(DATA, filename)) == digest, "Plan drift")
    pins = read(DATA, "frame.json")
    require(len(pins) == 36, "Incomplete frame")
    order = []
    old = read(prior.DATA, "frame.json")
    identities = set()
    for p in [*old, *pins]:
        name = p["repository"].casefold()
        keys = {name, "/" + name.split("/")[-1], p["github_id"], p["tip"]}
        require(identities.isdisjoint(keys), "Repeated project identity")
        identities.update(keys)
    for p in pins:
        prior.validate_pin(p)
        require(
            p["size"] <= 500 and p["test_files"] <= 5 and p["focus"] in PRIORITY,
            "Invalid runner metadata",
        )
        key = hashlib.sha256(f"safe-runner-v1/{p['github_id']}".encode()).digest()
        order.append((PRIORITY.index(p["focus"]), key))
    require(sorted(order) == order, "Frame order drift")
    return pins


def previous():
    index = prior.previous()
    for record in read(prior.DATA, "search.json")["repositories"]:
        revisions = {record["tip"]}
        if record["stop"] != "unavailable":
            revisions.update(prior.history(record))
        index.update(dict.fromkeys(revisions, record["repository"]))
    return index


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(pins) == len(records), "Incomplete frame")
    old = previous()
    names = {name.casefold() for name in old.values()}
    seen = set()
    selected = {}
    decisions = Counter()
    excluded = Counter()
    stops = Counter()
    first_parents = overlap_count = 0
    for pin, record in zip(pins, records, strict=True):
        require({key: record[key] for key in pin} == pin, "Mismatched metadata")
        stops[record["stop"]] += 1
        if record["stop"] == "unavailable":
            require(
                set(record) == set(pin) | {"stop", "reason"} and record["reason"].strip(),
                "Missing acquisition failure",
            )
            continue
        revisions = prior.history(record)
        overlap = not (revisions.isdisjoint(old) and revisions.isdisjoint(seen))
        require(
            record["overlap"] is overlap and pin["repository"].casefold() not in names,
            "History overlap drift",
        )
        overlap_count += overlap
        first_parents += len(record["chain"])
        seen.update(revisions)
        chosen = False
        for row in record["pairs"]:
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            review = row["review"]
            decision = review["decision"]
            decisions[decision] += 1
            require(review["reason"].strip(), "Empty source review")
            if decision == "eligible":
                require(not (overlap or chosen) and len(selected) < CAP, "Ineligible decision")
                cid = review["id"]
                require(re.fullmatch("safe_[a-z0-9_]+", cid) and cid not in selected, "Bad ID")
                tags = review["mechanisms"]
                require(
                    tags
                    and tags[0] == review["kind"]
                    and tags[0] in prior.MECHANISMS
                    and len(tags) == len(set(tags))
                    and set(tags) <= set(prior.MECHANISMS) | {"companion"},
                    "Invalid mechanism",
                )
                selected[cid] = (pin, row)
                chosen = True
            else:
                skip = not overlap and (chosen or len(selected) == CAP)
                require(
                    decision == ("skipped" if skip else "excluded")
                    and set(review) == {"decision", "reason"},
                    "Unexpected decision",
                )
    require(ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(pins),
        first_parent_revisions=first_parents,
        all_revisions=len(seen),
        overlapping_projects=overlap_count,
        pairs=decisions.total() + excluded.total(),
        leads=decisions.total(),
        reviewed=decisions.total() - decisions["skipped"],
        stops=dict(stops),
        decisions=dict(decisions),
        excluded=dict(excluded),
        eligible=len(selected),
        unused=CAP - len(selected),
        selected=list(selected),
    )


def check_case(cid, pin, row, case, note):
    request, keys = prior.check_case(cid, pin, row, case, note)
    for side in ("base", "head"):
        require(len(case["discovery"][side]["discovered_ids"]) <= 18, "Review cap exceeded")
    return request, keys


def checked():
    """Return the same four source-only products as the lifecycle screen."""
    require(file_hash(safe_file(DATA, "freeze.json")) == FREEZE, "Source freeze drift")
    files = read(DATA, "freeze.json")["files"]
    for name, digest in files.items():
        require(file_hash(safe_file(DATA, name)) == digest, "Frozen input drift")
    selected, summary = check_search(read(DATA, "search.json"))
    require(
        set(files)
        == set(PLAN)
        | {"TRACE.md", "annotations.json", "search.json"}
        | {cid + ".json" for cid in selected}
        and {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Source inventory drift",
    )
    data = read(DATA, "annotations.json")
    notes = data["cases"]
    require(
        data["version"] == 1
        and data["status"] == "draft"
        and data["author"] == AUTHOR
        and data["independent_review"] == "pending"
        and data["unclassified"] == []
        and notes.keys() == selected.keys(),
        "Review metadata drift",
    )
    captures = []
    reviews = {}
    operations = set()
    counts = Counter()
    direct = 0
    coverage = Counter()
    for cid, (pin, row) in selected.items():
        case = read(DATA, cid + ".json")
        note = notes[cid]
        request, keys = check_case(cid, pin, row, case, note)
        require(tuple(keys) not in operations, "Repeated operation")
        operations.add(tuple(keys))
        labels = {sid: v["label"] for sid, v in note["labels"].items()}
        counts.update(labels.values())
        coverage.update(note["mechanisms"])
        direct += sum(v["direct_edit"] for v in note["labels"].values())
        captures.append((cid, request, labels))
        reviews[cid] = case["review_data"]
    summary.update(
        labels=dict(counts),
        direct_edits=direct,
        coverage=dict(coverage),
        independent_review=data["independent_review"],
        unclassified=data["unclassified"],
        freeze_sha256=FREEZE,
    )
    return captures, notes, summary, reviews


def load():
    return checked()[0]


def annotations(cid):
    return checked()[1][cid]


def verify():
    return checked()[2]


def review_data(cid):
    return checked()[3][cid]


def review_pack(cid):
    notes = checked()[1]
    require(cid in notes, "Unknown case")
    return dict(
        status="draft",
        author=AUTHOR,
        independent_review="pending",
        annotations=notes[cid],
        case=read(DATA, cid + ".json"),
        freeze_sha256=FREEZE,
    )


def replay(mirrors):
    """Optional source replay against private, depth-41 bare Git object stores."""
    for i, record in enumerate(read(DATA, "search.json")["repositories"], 1):
        if record["stop"] == "unavailable":
            continue
        directory = mirrors / f"p{i:03}.git"
        require(
            semantic_screen.side_history(directory, record) == record["side_history"],
            "Side ancestry drift",
        )
        raw = [{k: v for k, v in row.items() if k != "review"} for row in record["pairs"]]
        receiver_screen.replay_project(directory, dict(record, pairs=raw))
        for row in record["pairs"]:
            if cid := row.get("review", {}).get("id"):
                require(
                    capture(directory, record, row, cid) == read(DATA, cid + ".json"),
                    "Source capture drift",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, help="Bare stores p001.git through p036.git")
    parser.add_argument("--review", help="Print a complete source-only review pack by case ID")
    args = parser.parse_args()
    result = review_pack(args.review) if args.review else verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, sort_keys=True, indent=2))
