"""Verify the Atlas prospective panel as source data, independently of predictions."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import lifecycle_screen as prior
from scripts import receiver_screen, safescreen_study, semantic_screen
from scripts.evaluate_fixed_budget import ROOT, file_hash, read, safe_file
from scripts.helper_screen import capture

DATA = ROOT / "datasets/atlas-v1/screen"
PLAN = {
    "PROTOCOL.md": "c7c87475cce71c22d6775eac0f190366fc9fa2345d08e21573e410fab81a0413",
    "frame.json": "caba942ff8a5aadd4a1fb7d1f0b58126ddbd6bf88bc9486aa9a45b21b704a872",
}
FREEZE = "deaf944556c699360feb455741f459d8e03a1962729ca7d4c399792b1eb39aa0"
AUTHOR = "Codex source-only reviewer, Atlas v1"
CAP = 12
KINDS = ("plugin", "proxy", "registration", "framework", "generator", "argument")


def projects():
    for name, digest in PLAN.items():
        require(file_hash(safe_file(DATA, name)) == digest, "Plan drift")
    pins = read(DATA, "frame.json")
    require(
        [p["focus"] for p in pins]
        == ["general"] * 100 + ["fixtures", "receivers", "events", "arguments"] * 40,
        "Incomplete or reordered frame",
    )
    seen = set()
    for screen in (semantic_screen, prior, safescreen_study):
        for pin in read(screen.DATA, "frame.json"):
            name = pin["repository"].casefold()
            seen.update({name, name.split("/")[-1], pin["github_id"], pin["tip"]})
    sequences = defaultdict(list)
    for p in pins:
        prior.validate_pin(p)
        name = p["repository"].casefold()
        keys = {name, name.split("/")[-1], p["github_id"], p["tip"]}
        require(seen.isdisjoint(keys), "Repeated project identity")
        seen.update(keys)
        require(p["size"] <= 500 and p["test_files"] <= 3, "Metadata limit exceeded")
        key = hashlib.sha256(f"atlas-v1/{p['github_id']}".encode()).digest()
        sequences[p["focus"]].append(key)
    require(all(keys == sorted(keys) for keys in sequences.values()), "Project ordering drift")
    return pins


def previous():
    index = safescreen_study.previous()
    for record in read(safescreen_study.DATA, "search.json")["repositories"]:
        revisions = {record["tip"]}
        if record["stop"] != "unavailable":
            revisions.update(prior.history(record))
        index.update(dict.fromkeys(revisions, record["repository"]))
    return index


def primary(tags, group, counts):
    require(
        group in {"general", "enriched"}
        and isinstance(tags, list)
        and tags
        and all(isinstance(tag, str) for tag in tags)
        and len(set(tags)) == len(tags)
        and set(tags) <= set(KINDS) | set(prior.MECHANISMS) | {"companion"}
        and tags[0] != "companion"
        and ("ordinary" not in tags or set(tags) <= {"ordinary", "companion"}),
        "Invalid mechanism tags",
    )
    if group == "general":
        return tags[0]
    for tag in KINDS:
        if tag in tags and counts[tag] < 6:
            return tag
    raise ValueError("No supported enrichment with remaining capacity")


def check_search(ledger):
    require(set(ledger) == {"repositories", "selected"}, "Unexpected ledger fields")
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Incomplete frame")
    old = previous()
    names = {name.casefold() for name in old.values()}
    seen = set()
    selected = {}
    decisions, excluded, stops = Counter(), Counter(), Counter()
    kinds = {g: Counter() for g in ("general", "enriched")}
    first_parents = overlaps = 0
    for pin, record in zip(pins, records, strict=True):
        require({k: record[k] for k in pin} == pin, "Metadata mismatch")
        stops[record["stop"]] += 1
        if record["stop"] == "unavailable":
            require(
                set(record) == set(pin) | {"stop", "reason"} and record["reason"].strip(),
                "Missing fetch failure",
            )
            continue
        revisions = prior.history(record)
        overlap = not (revisions.isdisjoint(old) and revisions.isdisjoint(seen))
        require(
            record["overlap"] is overlap and pin["repository"].casefold() not in names,
            "History overlap drift",
        )
        first_parents += len(record["chain"])
        overlaps += overlap
        seen.update(revisions)
        group = semantic_screen.population(pin)
        counts = kinds[group]
        taken = False
        for row in record["pairs"]:
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            review = row["review"]
            action = review["decision"]
            decisions[action] += 1
            require(review["reason"].strip(), "Missing review reason")
            stop = taken or counts.total() == CAP
            if action == "eligible":
                require(not overlap and not stop, "Ineligible decision")
                require(
                    set(review) == {"id", "decision", "reason", "kind", "mechanisms", "fixtures"},
                    "Invalid eligible review",
                )
                cid = review["id"]
                require(
                    re.fullmatch("atlas_[a-z0-9_]+", cid) and cid not in selected, "Invalid case ID"
                )
                tags = review["mechanisms"]
                kind = primary(tags, group, counts)
                require(kind == tags[0] == review["kind"], "Incorrect primary mechanism")
                counts[kind] += 1
                taken = True
                selected[cid] = (pin, row)
            else:
                require(
                    action == ("skipped" if stop and not overlap else "excluded")
                    and set(review) == {"decision", "reason"},
                    "Unexpected decision",
                )
    require(ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(pins),
        first_parent_revisions=first_parents,
        all_revisions=len(seen),
        overlapping_projects=overlaps,
        pairs=decisions.total() + excluded.total(),
        leads=decisions.total(),
        reviewed=decisions.total() - decisions["skipped"],
        stops=dict(stops),
        decisions=dict(decisions),
        excluded=dict(excluded),
        eligible=len(selected),
        unused={g: CAP - v.total() for g, v in kinds.items()},
        primary={g: dict(v) for g, v in kinds.items()},
        selected=list(selected),
    )


def check_case(cid, pin, row, case, note):
    group = semantic_screen.population(pin)
    require(note["population"] == "atlas-" + group, "Incorrect population")
    require(
        row["review"]["decision"] == "eligible"
        and row["review"]["id"] == cid
        and note["kind"] == note["mechanisms"][0],
        "Detached source review",
    )
    # Keep the downstream cohort namespace distinct from earlier lifecycle studies.
    request, keys = prior.check_case(cid, pin, row, case, dict(note, population=group))
    for side in ("base", "head"):
        require(len(case["discovery"][side]["discovered_ids"]) <= 16, "Review cap exceeded")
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
    parser.add_argument("--mirrors", type=Path, help="Bare stores p001.git through p260.git")
    parser.add_argument("--review", help="Print a complete source-only review pack by case ID")
    args = parser.parse_args()
    result = review_pack(args.review) if args.review else verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, sort_keys=True, indent=2))
