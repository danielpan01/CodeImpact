"""Authenticate the product transfer panel without reading recommendations."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import horizon_capture, horizon_screen, lifecycle_screen, package_screen, scope_screen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/product-transfer-v1"
PLAN = "7ff38c1a675d50219b656a953e949763ccd9ab3c31d296537bf52044e8e5896c"
SIDES = ("base", "head")


def encode(value):
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    require(path.is_file() and not path.is_symlink(), "Missing regular file")
    return sha(path.read_bytes())


def exclusive(path, value):
    with path.open("xb") as stream:
        stream.write(encode(value))


def read(path):
    return json.loads(path.read_bytes())


def ordered_pins(metadata):
    """Replay the first-hit and prior-identity filters using the saved intersection."""
    require(digest(DATA / "PROTOCOL.md") == PLAN, "Source plan changed")
    terms = [
        (line.split()[1], term)
        for line in (DATA / "PROTOCOL.md").read_text().splitlines()
        if line.startswith("* ")
        for term in line.split(" — ")[1].split()
    ]
    blocked = set(metadata["blocked"])
    seen, accepted, rejected = set(), [], Counter()
    queries = iter(metadata["queries"])
    for condition in ("stars:1..1500 sort:stars", "stars:0 sort:updated"):
        for start in range(0, len(terms), 20):
            for group, term in terms[start : start + 20]:
                row = next(queries, None)
                text = (
                    f"{term} language:Python size:12..260 fork:false archived:false "
                    f"is:public license:mit {condition}"
                )
                require(row and row["query"] == text, "Missing or reordered query")
                attempts = row["attempts"]
                ok = attempts and attempts[-1] == "ok"
                require(
                    1 <= len(attempts) <= 3
                    and set(attempts[:-1] if ok else attempts) <= {"timeout", "query_error"}
                    and (ok or (len(attempts) == 3 and not row["pins"] and not row["excluded"]))
                    and all(type(v) is int and v > 0 for v in row["excluded"].values())
                    and len(row["pins"]) + sum(row["excluded"].values()) <= 60,
                    "Bad query receipt",
                )
                for pin in row["pins"]:
                    lifecycle_screen.validate_pin(pin)
                    require(pin["focus"] == group and pin["test_files"] <= 3, "Detached pin")
                    keys = horizon_capture.pin_keys(pin)
                    if pin["license"] != "MIT" or not 12 <= pin["size"] <= 260:
                        rejected["format"] += 1
                    elif keys & blocked:
                        rejected["prior"] += 1
                    elif keys & seen:
                        rejected["repeated"] += 1
                    else:
                        accepted.append(pin)
                        seen.update(keys)
            if len(accepted) >= 360:
                break
        if len(accepted) >= 360:
            break
    require(next(queries, None) is None and dict(rejected) == metadata["rejected"], "Search drift")
    return sorted(accepted, key=lambda p: sha(f"product-transfer-v1/{p['github_id']}".encode()))


def validate_case(case, note, pin, row):
    labels = note["labels"]
    request, _ = budget.validate_inputs(case, labels, {"policy": budget.CURRENT_POLICY})
    require(
        case["repository"] == pin["repository"]
        and case["license"] == pin["license"] == "MIT"
        and case["change_url"]
        == "https://github.com/" + pin["repository"] + "/commit/" + row["head"],
        "Detached repository",
    )
    sources = []
    for side in SIDES:
        rev = case["revisions"][side]["receipt"]
        require(
            rev["commit"]["sha"] == row[side] and rev["tree"]["sha"] == row[side + "_tree"],
            "Different change",
        )
        require(
            case["settings_sha256"][side]
            == {k: sha(v.encode()) for k, v in case["review_data"][side].items()},
            "Changed runner texts",
        )
        sources.append({k: v.encode() for k, v in getattr(request, side).files.items()})
    require(
        package_screen.screen(*sources) == row["screen"]
        and [len(case["discovery"][s]["discovered_ids"]) for s in SIDES] == row["discoveries"]
        and max(row["discoveries"]) <= 12,
        "Out of scope",
    )
    require(
        all(not v["direct_edit"] or v["label"] == "affected" for v in labels.values()),
        "Bad direct label",
    )
    require(
        note["operation"]["bypasses"] is not None
        and (note["population"] == "general" or note["kind"] in {"helper", "dispatch", "branch"}),
        "Missing contrast or mechanism",
    )
    return tuple(scope_screen.check_operation(case, note, dict(row["screen"], kind=note["kind"])))


def panel():
    metadata = read(DATA / "metadata.json")
    frame = read(DATA / "frame.json")
    require(
        frame
        == dict(plan=PLAN, metadata=digest(DATA / "metadata.json"), pins=ordered_pins(metadata)),
        "Frame drift",
    )
    review = read(DATA / "review.json")
    notes = review["cases"]
    require(review["status"] == "draft" and review["human_review"] == "pending", "Review status")
    history = set(review["prior_commits"])
    operations = set(review["prior_operations"])
    ids = []
    records = read(DATA / "search.json")
    require(len(records) <= len(frame["pins"]), "Extra slot")
    for i, rec in enumerate(records, 1):
        pin = frame["pins"][i - 1]
        require(all(rec[k] == v for k, v in pin.items()), "Reordered slot")
        horizon_screen.check_attempts(rec)
        if rec["stop"] == "unavailable":
            require(not rec.get("pairs"), "Unavailable with pairs")
            continue
        commits = lifecycle_screen.history(rec)
        overlap = bool(history & commits)
        require(rec["overlap"] is overlap, "History overlap")
        history.update(commits)
        cid = f"transfer_{i:03}"
        for row in rec["pairs"]:
            if isinstance(row["screen"], str):
                continue
            decision = row["review"]
            require(decision["reason"].strip(), "Missing explanation")
            must_skip = cid in ids or len(ids) >= 24
            if decision["decision"] != "eligible":
                require(
                    decision["decision"] == ("skipped" if must_skip else "excluded"), "Bad stop"
                )
                continue
            require(not must_skip and not overlap and decision["id"] == cid, "Reused project")
            note = notes[cid]
            require(note["population"] == ("general" if len(ids) < 12 else "enriched"), "Stratum")
            case = read(DATA / (cid + ".json"))
            require(case["id"] == cid, "Different source ID")
            signature = sha(encode(validate_case(case, note, pin, row)))
            require(signature not in operations, "Repeated operation")
            operations.add(signature)
            ids.append(cid)
    require(len(ids) == 24 and ids == sorted(notes), "Incomplete panel")
    return notes
