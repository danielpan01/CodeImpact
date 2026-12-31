"""Authenticate Compass sources and inventory, with separate blind and labeled access."""

import argparse
import warnings
from collections import Counter
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require
from scripts import (
    batch_paths,
    compass_capture,
    helper_screen,
    horizon_capture,
    horizon_screen,
    lifecycle_screen,
    meridian_screen,
    runner_settings,
    vantage_capture,
    vantage_screen,
)
from scripts.evaluate_fixed_budget import file_hash, read, safe_file

DATA = compass_capture.DATA
BLIND = "ee793f2bc775f3ffe2b7aefb534554605faca2bad96ed2bd9d6ad70a23324c64"
SEAL = "1b15ffae9303c5d3b3ece2969139d4eeb9067683a5a90e6d181765c586b76760"
DRAFT = "GPT-6, Compass admitting agent"
FAMILIES = ("metaclass", "fixture", "shared", "constructor")
LIMIT = 6
SIDES = ("base", "head")
EXTRA = {
    "Makefile",
    ".circleci/config.yml",
    ".pre-commit-hooks.yaml",
    "poetry.lock",
    "uv.lock",
    "pdm.lock",
    "Pipfile.lock",
    "hatch.toml",
    "pixi.toml",
    "pixi.lock",
    "pytest.ini",
    ".coveragerc",
    "MANIFEST.in",
    ".travis.yml",
    "appveyor.yml",
    ".pre-commit-config.yaml",
    "tox.toml",
    "tox.yaml",
    "setup.cfg",
    "constraints.txt",
    "requires.txt",
    "conda.yml",
}


def settings(entries):
    """Return every captured non-Python runner text and reject partial inventories."""
    ordered = {}
    for row in entries:
        path = row["path"]
        pos = PurePosixPath(path)
        require(
            path
            and str(pos) == path
            and not pos.is_absolute()
            and "\\" not in path
            and ":" not in path
            and ".." not in pos.parts
            and path.isprintable(),
            "Unsafe source path",
        )
        if row["mode"] == "040000":
            continue
        if (
            path in helper_screen.source_data.CONFIG | EXTRA
            or pos.name in runner_settings.RUNNER
            or runner_settings.LISTS.fullmatch(path)
            or path.startswith(".github/workflows/")
            and pos.suffix.lower() in (".yml", ".yaml")
        ):
            require(
                row["type"] == "blob"
                and row["mode"] in ("100644", "100755")
                and type(row["size"]) is int
                and 0 <= row["size"] <= 32768
                and path not in ordered,
                "Runner file type or size",
            )
            ordered[path] = row
    require(
        len(ordered) <= 16 and sum(e["size"] for e in ordered.values()) <= 131072,
        "Runner inventory limit",
    )
    return ordered


def verify_texts(case):
    for side in SIDES:
        receipt = case["revisions"][side]["receipt"]
        accepted = settings(receipt["tree"]["tree"])
        files = case["review_data"][side]
        require(files.keys() == accepted.keys(), "Incomplete runner file list")
        expected = {
            k: helper_screen.fixture_record(entry, files[k]) for k, entry in accepted.items()
        }
        require(
            case["settings_sha256"][side] == {k: e["sha256"] for k, e in expected.items()},
            "Detached runner SHA-256",
        )


def collect_case(work, position, rec, row):
    """Generate a complete inert source file from a private bare store."""
    from scripts.search_fixture_receivers import objects

    repo = work / f"p{position:03}.git"
    cid = f"compass_{position:03}"
    blank = dict(row, review=dict(kind="candidate", fixtures=[]))
    case = helper_screen.capture(repo, rec, blank, cid)
    case["settings_sha256"] = {}
    for side in SIDES:
        receipt = case["revisions"][side]["receipt"]
        entries = settings(receipt["tree"]["tree"])
        files = case["review_data"][side]
        hashes = case["settings_sha256"][side] = {}
        for path, entry in entries.items():
            if path not in files:
                raw = objects(repo, [entry["sha"]])[0][1]
                files[path] = raw.decode("utf-8")
            hashes[path] = helper_screen.fixture_record(entry, files[path])["sha256"]
    verify_texts(case)
    return case


def check_case(cid, record, row, case, note):
    """Reapply inherited controls plus the extended config and source requirements."""
    population = "compass-" + record["focus"]
    require(note["population"] == population and cid == case["id"], "Detached selection")
    verify_texts(case)
    original_files = {
        side: {k: v for k, v in texts.items() if k in helper_screen.source_data.CONFIG}
        for side, texts in case["review_data"].items()
    }
    original = dict(case, review_data=original_files)
    pair, keys = meridian_screen.check_case(
        cid, record, row, original, dict(note, population="meridian-" + record["focus"])
    )
    batch_paths.authenticate(pair, case)
    vantage_screen.check_ranges(case, note["labels"])
    for sid, details in note["labels"].items():
        require(
            set(details) == set(vantage_screen.JUDGMENT) | {"direct_edit", "spans"},
            "Incomplete source judgment",
        )
        path = sid.split("::", 1)[0]
        lo, hi = details["spans"]["head"]
        require(details["range"] == f"{path}:{lo}-{hi}", "Detached source site")
    return pair, keys


def seen_operations():
    result = vantage_screen.earlier_operations()
    for cid, row in read(vantage_capture.DATA, "annotations.json")["cases"].items():
        result.add(
            horizon_screen.operation_key(
                read(vantage_capture.DATA, cid + ".json"), row["operation"]
            )
        )
    return result


def blind_cases():
    require(BLIND and file_hash(safe_file(DATA, "blind.json")) == BLIND, "Blind pack drift")
    manifest = read(DATA, "blind.json")
    require(
        manifest["protocol"] == compass_capture.PLAN and manifest["version"] == 1,
        "Detached protocol",
    )
    return manifest["cases"]


def blind_pack(cid):
    details = blind_cases()[cid]
    require(file_hash(safe_file(DATA, cid + ".json")) == details["sha256"], "Changed source")
    case = read(DATA, cid + ".json")
    return dict(
        case=case,
        operation=details["operation"],
        tests=horizon_screen.test_spans(case),
        blind_sha256=BLIND,
    )


def verified_ledger(pins, records):
    require(len(records) == len(pins), "Incomplete ledger")
    legacy = horizon_capture.older_receipts()
    seen = compass_capture.history()
    totals = Counter()
    kinds = Counter()
    selected = {}
    for i, (pin, record) in enumerate(zip(pins, records, strict=True), 1):
        require(all(record[k] == v for k, v in pin.items()), "Detached pin")
        if rejection := horizon_capture.prior_rejection(pin, legacy):
            require(record == rejection, "Earlier project reached transport")
            continue
        horizon_screen.check_attempts(record)
        if record["stop"] == "unavailable":
            require(not record.get("pairs"), "Pairs without objects")
            continue
        history = lifecycle_screen.history(record)
        overlap = not seen.isdisjoint(history)
        require(overlap is record["overlap"], "History overlap mismatch")
        seen.update(history)
        group = pin["focus"]
        cid = f"compass_{i:03}"
        for row in record["pairs"]:
            if type(row["screen"]) is str:
                continue
            why = row["review"]
            require(why["reason"].strip(), "Missing review record")
            must_skip = cid in selected or totals[group] >= LIMIT
            if why["decision"] == "eligible":
                require(
                    not overlap
                    and not must_skip
                    and max(row["discoveries"]) <= 18
                    and why["id"] == cid,
                    "Eligibility limit",
                )
                if group == "enriched":
                    tags = why["mechanisms"]
                    first = next((x for x in FAMILIES if x in tags and kinds[x] < 4), None)
                    require(first and first == why["kind"], "Enrichment cap")
                    kinds[first] += 1
                selected[cid] = (record, row)
                totals[group] += 1
            else:
                require(
                    why["decision"] == ("skipped" if must_skip else "excluded"),
                    "Wrong admission status",
                )
    return selected


def checked():
    """Inputs match semantic_inputs.screened. This reader has no prediction dependency."""
    require(
        SEAL and file_hash(safe_file(DATA, "freeze.json")) == SEAL,
        "Source freeze drift",
    )
    freeze = read(DATA, "freeze.json")
    require(
        {p.name for p in DATA.iterdir()} == freeze.keys() | {"freeze.json"},
        "Unexpected files",
    )
    for path, digest in freeze.items():
        require(file_hash(safe_file(DATA, path)) == digest, "Source manifest drift")
    pins = compass_capture.frame(read(DATA, "metadata.json"))
    require(pins == read(DATA, "frame.json"), "Frame drift")
    records = read(DATA, "search.json")
    selected = verified_ledger(pins, records)
    draft = read(DATA, "annotations.json")
    require(
        draft
        == dict(
            **horizon_screen.STATUS,
            author=DRAFT,
            blind_sha256=BLIND,
            cases=draft["cases"],
        ),
        "Draft status",
    )
    notes = draft["cases"]
    require(selected.keys() == notes.keys() == blind_cases().keys(), "Missing admissions")
    operations = seen_operations()
    captures = []
    review = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for cid, (record, row) in selected.items():
            blind = blind_pack(cid)
            case = blind["case"]
            note = notes[cid]
            require(
                blind["operation"] == {s: note["operation"][s] for s in SIDES},
                "Detached operation",
            )
            request, key = check_case(cid, record, row, case, note)
            require(key not in operations, "Duplicate operation")
            operations.add(key)
            review[cid] = case["review_data"]
            captures.append((cid, request, {sid: v["label"] for sid, v in note["labels"].items()}))
    return captures, notes, dict(selected=list(selected), projects=len(records)), review


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", metavar="CASE")
    args = parser.parse_args()
    if args.blind:
        import json

        print(json.dumps(blind_pack(args.blind), sort_keys=True))
    else:
        print(checked()[2])
