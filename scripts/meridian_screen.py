"""Authenticated Meridian source inventory and two prediction-blind draft reviews."""

import argparse
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from types import SimpleNamespace

from codeimpact.real_evaluate import require
from scripts import horizon_capture, lifecycle_screen, prism_screen, semantic_screen
from scripts import horizon_screen as predecessor
from scripts import meridian_screen_capture as sampling
from scripts.evaluate_fixed_budget import file_hash, read, safe_file
from scripts.horizon_capture import REVIEW_LIMIT
from scripts.horizon_screen import (
    STATUS,
    check_attempts,
    check_context,
    disagreements,
    labels_only,
    operation_key,
    reconcile,
    review_text,
    test_spans,
)

DATA = sampling.DATA
PLAN = {
    **sampling.SEARCH,
    "metadata.json": "ab841cbeeb314993142ac869140e3884bdfe9d4aa3c10e9c8114a4290dd6e097",
    "frame.json": "9d07d52541b26b2f103f8f292986dc16ea05ee8d8946a96eb0d117f3b8d2000d",
}
BLIND = "648a34a9b1de304c9129f0b3609cc1c5d0c96df1ca9a489649a80f0b01625eac"
FREEZE = "4adeae8cea4e64122e70ae389c5300f7357aae9eb0bcb010874834d230375ae2"
CAP = 12
KINDS = (
    "export",
    "fixture",
    "forwarding",
    "receiver",
    "returned",
    "decorator",
    "scoped",
    "rejection",
    "guard",
    "shared",
)
GROUPS = ("general", "enriched")
AUTHOR = "Codex, Meridian source reviewer A"
SECOND = "Codex, Meridian source reviewer B"


def earlier_operations():
    operations = prism_screen.earlier_operations()
    for cid, note in read(prism_screen.DATA, "annotations.json")["cases"].items():
        case = read(prism_screen.DATA, cid + ".json")
        operations.add(operation_key(case, note["operation"]))
    return operations


def ledger():
    """Retain all pairs while keeping each part within the historical input bound."""
    result = {"repositories": [], "selected": []}
    for group in GROUPS:
        part = read(DATA, f"search-{group}.json")
        require(
            set(part) == set(result)
            and all(semantic_screen.population(pin) == group for pin in part["repositories"]),
            "Cohort drift",
        )
        for key in result:
            result[key].extend(part[key])
    return result


def verify_layouts(search, records):
    """Recompute competing module identities even for skipped detailed leads.

    Only admitted records have full authenticated source snapshots. The others
    retain path lists bound to the screen digest and their precise Git pair.
    """
    from scripts.prism_events import layout

    detailed = [
        (repository["repository"], row)
        for repository in search["repositories"]
        for row in repository.get("pairs", [])
        if isinstance(row["screen"], dict) and max(row["discoveries"]) <= REVIEW_LIMIT
    ]
    require(len(records) == len(detailed), "Incomplete layout preflight")
    details = []
    for (repo, row), record in zip(detailed, records, strict=True):
        files = record["files"]
        key = dict(repository=repo, base=row["base"], head=row["head"])
        require(
            record == dict(**key, files=files)
            and files.keys() == {"base", "head"}
            and all(
                0 < len(paths) <= 300
                and paths == sorted(set(paths))
                and row["screen"]["path"] in paths
                and all(
                    path.endswith(".py")
                    and "\\" not in path
                    and path.isprintable()
                    and not PurePosixPath(path).is_absolute()
                    and ".." not in PurePosixPath(path).parts
                    and str(PurePosixPath(path)) == path
                    for path in paths
                )
                for paths in files.values()
            ),
            "Detached layout preflight",
        )
        pair = SimpleNamespace(
            **{k: SimpleNamespace(files=dict.fromkeys(v)) for k, v in files.items()}
        )
        if conflicts := layout(pair):
            require(row["review"]["decision"] != "eligible", "Ambiguous module admitted")
            details.append(dict(**key, discoveries=row["discoveries"], conflicts=conflicts))
        elif row["review"]["decision"] == "eligible":
            case = read(DATA, row["review"]["id"] + ".json")
            require(
                all(sorted(case["inputs"][s]["files"]) == paths for s, paths in files.items()),
                "Layout preflight differs from captured source",
            )
    return dict(checked=len(detailed), collisions=len(details), details=details)


def sealed(name, digest):
    require(file_hash(safe_file(DATA, name)) == digest, f"Source drift in {name}")


def projects():
    for name, digest in PLAN.items():
        sealed(name, digest)
    frame = read(DATA, "frame.json")
    require(frame == sampling.verify_metadata(read(DATA, "metadata.json")), "Frame drift")
    return frame


def primary(tags, group, counts):
    require(
        group in GROUPS
        and isinstance(tags, list)
        and tags
        and all(isinstance(tag, str) for tag in tags)
        and len(set(tags)) == len(tags)
        and set(tags) <= set(KINDS) | {"ordinary", "companion"}
        and (
            "ordinary" not in tags
            or (group == "general" and set(tags) <= {"ordinary", "companion"})
        ),
        "Unknown or inapplicable mechanism",
    )
    for tag in (*KINDS, "ordinary"):
        if tag in tags and (group == "general" or counts[tag] < 4):
            return tag
    raise ValueError("No primary mechanism with remaining capacity")


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(
        set(ledger) == {"repositories", "selected"} and len(records) == len(pins),
        "Incomplete frame",
    )
    old = sampling.previous()
    legacy = horizon_capture.older_receipts()
    earlier_ids = legacy[1]
    seen, selected = set(), {}
    stops, decisions, excluded = Counter(), Counter(), Counter()
    primary_counts = {g: Counter() for g in GROUPS}
    first_parents = overlaps = attempts = 0
    for number, (pin, rec) in enumerate(zip(pins, records, strict=True), 1):
        require({k: rec[k] for k in pin} == pin, "Reordered or altered pin")
        if rejection := horizon_capture.prior_rejection(pin, legacy):
            require(rec == rejection, "Known project must not be fetched")
            stops[rec["stop"]] += 1
            continue
        check_attempts(rec)
        stops[rec["stop"]] += 1
        attempts += len(rec["attempts"])
        if rec["stop"] == "unavailable":
            require(set(rec) == set(pin) | {"reason", "stop", "attempts"}, "Missing capture")
            continue
        revisions = lifecycle_screen.history(rec)
        overlap = not (
            revisions.isdisjoint(old)
            and revisions.isdisjoint(seen)
            and revisions.isdisjoint(earlier_ids)
        )
        require(rec["overlap"] is overlap, "History overlap drift")
        overlaps += overlap
        first_parents += len(rec["chain"])
        seen.update(revisions)
        group = semantic_screen.population(pin)
        counts = primary_counts[group]
        cid = f"meridian_{number:03}"
        for row in rec["pairs"]:
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            sizes = row["discoveries"]
            require(
                len(sizes) == 2 and all(type(v) is int and 2 <= v <= 64 for v in sizes),
                "Discovery bounds",
            )
            review = row["review"]
            action = review["decision"]
            require(review["reason"].strip(), "Empty reason")
            decisions[action] += 1
            skip = cid in selected or counts.total() >= CAP
            if action != "eligible":
                require(
                    set(review) == {"reason", "decision"}
                    and action == ("skipped" if skip and not overlap else "excluded"),
                    "Invalid review stop",
                )
                continue
            require(
                not skip
                and not overlap
                and max(sizes) <= REVIEW_LIMIT
                and set(review) == {"id", "decision", "reason", "kind", "mechanisms", "fixtures"}
                and review["id"] == cid,
                "Ineligible selection",
            )
            kind = primary(review["mechanisms"], group, counts)
            require(kind == review["kind"] == review["mechanisms"][0], "Wrong primary mechanism")
            counts[kind] += 1
            selected[cid] = (pin, row)
    require(ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(pins),
        first_parent_revisions=first_parents,
        all_revisions=len(seen),
        overlapping_projects=overlaps,
        attempts=attempts,
        pairs=decisions.total() + excluded.total(),
        leads=decisions.total(),
        reviewed=decisions.total() - decisions["skipped"],
        stops=dict(stops),
        decisions=dict(decisions),
        excluded=dict(excluded),
        eligible=len(selected),
        unused={g: CAP - v.total() for g, v in primary_counts.items()},
        primary={g: dict(v) for g, v in primary_counts.items()},
        selected=list(selected),
    )


def blind_cases():
    sealed("blind.json", BLIND)
    manifest = read(DATA, "blind.json")
    require(manifest["plan"] == PLAN and manifest["version"] == 1, "Blind plan drift")
    return manifest["cases"]


def blind_pack(cid):
    cases = blind_cases()
    require(cid in cases, "Unknown case")
    record = cases[cid]
    sealed(cid + ".json", record["sha256"])
    case = read(DATA, cid + ".json")
    return dict(
        case=case, operation=record["operation"], tests=test_spans(case), blind_sha256=BLIND
    )


def worksheet(*, human=False):
    return dict(
        **STATUS,
        author="" if human else SECOND,
        blind_sha256=BLIND,
        cases={
            cid: {sid: dict(label="", rationale="") for sid in blind_pack(cid)["tests"]}
            for cid in blind_cases()
        },
    )


def check_case(cid, pin, row, case, note):
    group = semantic_screen.population(pin)
    require(note["population"] == "meridian-" + group, "Incorrect population")
    require(row["review"]["id"] == cid and row["review"]["decision"] == "eligible", "Detached case")
    require(
        [len(case["discovery"][s]["discovered_ids"]) for s in ("base", "head")]
        == row["discoveries"]
        and max(row["discoveries"]) <= REVIEW_LIMIT,
        "Review limit",
    )
    require(
        {
            sid: dict(spans=meta["spans"], direct_edit=meta["direct_edit"])
            for sid, meta in note["labels"].items()
        }
        == test_spans(case),
        "Detached test definition or edit flag",
    )
    request, keys = lifecycle_screen.check_case(cid, pin, row, case, dict(note, population=group))
    from scripts.prism_events import layout

    require(not layout(request), "Duplicate module in selected project")
    return request, tuple(keys)


def verify_reviews(first, other, adjudication):
    for draft, author in ((first, AUTHOR), (other, SECOND)):
        require(
            set(draft) == set(STATUS) | {"author", "blind_sha256", "cases"}
            and {k: draft[k] for k in STATUS} == STATUS
            and draft["blind_sha256"] == BLIND
            and draft["author"] == author
            and bool(draft["cases"]),
            "Reviewer metadata drift",
        )
    require(
        first == read(DATA, "annotations.json") and other == read(DATA, "second.json"),
        "Detached reviewer record",
    )
    initial = {cid: note["labels"] for cid, note in first["cases"].items()}
    independent = other["cases"]
    disputed = disagreements(initial, independent)
    for cid, rows in independent.items():
        for sid, row in rows.items():
            require(
                set(row) == {"label", "rationale"}
                and (not initial[cid][sid]["direct_edit"] or row["label"] == "affected"),
                "Invalid second review",
            )
    require(
        set(adjudication) == set(STATUS) | {"blind_sha256", "drafts", "disagreements", "decisions"}
        and {k: adjudication[k] for k in STATUS} == STATUS
        and adjudication["blind_sha256"] == BLIND
        and adjudication["drafts"]
        == {name: file_hash(safe_file(DATA, name)) for name in ("annotations.json", "second.json")}
        and adjudication["disagreements"] == disputed
        and all(
            set(row) == {"label", "rationale"}
            for tests in adjudication["decisions"].values()
            for row in tests.values()
        ),
        "Disagreement record drift",
    )
    return dict(
        first=labels_only(initial),
        second=labels_only(independent),
        adjudicated=reconcile(initial, independent, adjudication["decisions"]),
    )


def sealed_files():
    sealed("freeze.json", FREEZE)
    freeze = read(DATA, "freeze.json")
    require(set(freeze) == {"version", "files"} and freeze["version"] == 1, "Bad source seal")
    files = freeze["files"]
    for name, digest in files.items():
        sealed(name, digest)
    require(
        {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Source inventory drift",
    )
    return files


def _products():
    files = sealed_files()
    search = ledger()
    selected, summary = check_search(search)
    summary["layouts"] = verify_layouts(search, read(DATA, "layout.json"))
    expected = set(PLAN) | {
        "TRACE.md",
        "layout.json",
        "search-general.json",
        "search-enriched.json",
        "blind.json",
        "annotations.json",
        "context.json",
        "second.json",
        "adjudication.json",
    }
    require(
        set(files) == expected | {cid + ".json" for cid in selected},
        "Source inventory drift",
    )
    initial = read(DATA, "annotations.json")
    notes = initial["cases"]
    blind = blind_cases()
    context = read(DATA, "context.json")
    require(
        notes.keys() == selected.keys() == blind.keys() == context.keys(), "Case inventory drift"
    )
    adjudication = read(DATA, "adjudication.json")
    labels = verify_reviews(initial, read(DATA, "second.json"), adjudication)
    captures, reviews = [], {}
    operations = earlier_operations()
    counts, coverage = Counter(), Counter()
    direct = 0
    for cid, (pin, row) in selected.items():
        case = read(DATA, cid + ".json")
        note = notes[cid]
        request, keys = check_case(cid, pin, row, case, note)
        require(keys not in operations, "Repeated operation")
        operations.add(keys)
        require(
            blind[cid]
            == dict(
                sha256=files[cid + ".json"],
                operation={s: note["operation"][s] for s in ("base", "head")},
            ),
            "Source view differs from original review",
        )
        check_context(case, context[cid])
        counts.update(labels["first"][cid].values())
        coverage.update(note["mechanisms"])
        direct += sum(r["direct_edit"] for r in note["labels"].values())
        captures.append((cid, request, labels["first"][cid]))
        reviews[cid] = case["review_data"]
    n = sum(len(tests) for tests in adjudication["decisions"].values())
    summary.update(
        labels=dict(counts),
        direct_edits=direct,
        coverage=dict(coverage),
        independent_review="agent",
        human_review="pending",
        disagreements=n,
        agreements=counts.total() - n,
        unclassified=[],
        freeze_sha256=FREEZE,
    )
    return (captures, notes, summary, reviews), labels


def checked():
    """Same four products as Atlas. Only the initial draft feeds the primary evaluation."""
    return _products()[0]


def label_sets():
    """Alternate drafts for downstream sensitivity only, keyed by case and stable test ID."""
    sealed_files()
    return verify_reviews(
        read(DATA, "annotations.json"),
        read(DATA, "second.json"),
        read(DATA, "adjudication.json"),
    )


def load():
    return checked()[0]


def verify():
    return checked()[2]


def annotations(cid):
    return checked()[1][cid]


def review_data(cid):
    return checked()[3][cid]


def review_pack(cid):
    notes = checked()[1]
    require(cid in notes, "Unknown case")
    return dict(
        **STATUS,
        author=AUTHOR,
        second_author=SECOND,
        source=blind_pack(cid),
        annotations=notes[cid],
        context=read(DATA, "context.json")[cid],
        second=read(DATA, "second.json")["cases"][cid],
        adjudication=read(DATA, "adjudication.json")["decisions"].get(cid, {}),
        freeze_sha256=FREEZE,
    )


def receipts(mirrors):
    """Match original private ledgers and rebuild only admitted Git pairs.

    This supplements offline verification. Unlike replay(), it compares the
    original rejection records without repeating every mechanical exclusion.
    """
    sealed_files()
    search = ledger()

    def check(slot):
        number, (pin, record) = slot
        store = mirrors / f"p{number:03}.git"
        raw = read(mirrors, store.with_suffix(".ledger").name)
        original = {k: v for k, v in record.items() if k != "overlap"}
        if "pairs" in record:
            original["pairs"] = [
                {k: v for k, v in row.items() if k != "review"} for row in record["pairs"]
            ]
        require(raw == original, "Private acquisition ledger drift")
        if record["stop"] == "prior_identity":
            return [], []
        require(
            read(mirrors, store.with_suffix(".attempts").name)
            == dict(pin=pin, attempts=record["attempts"]),
            "Private transport receipt drift",
        )
        if record["stop"] == "unavailable":
            return [], []
        require(store.is_dir() and not store.is_symlink(), "Missing or unsafe bare store")
        layouts, selected = [], []
        leads = (row for row in record["pairs"] if isinstance(row["screen"], dict))
        for index, row in enumerate(leads, 1):
            if max(row["discoveries"]) > REVIEW_LIMIT:
                continue
            source = read(mirrors, store.with_suffix(f".{index}.review").name)
            layouts.append(
                dict(
                    repository=record["repository"],
                    base=row["base"],
                    head=row["head"],
                    files={k: sorted(v) for k, v in source.items()},
                )
            )
            if cid := row["review"].get("id"):
                case = predecessor.capture(store, record, row, cid)
                require(case == read(DATA, cid + ".json"), "Capture drift")
                require(
                    {k: v["files"] for k, v in case["inputs"].items()} == source,
                    "Private review source drift",
                )
                selected.append(cid)
        return layouts, selected

    slots = enumerate(zip(projects(), search["repositories"], strict=True), 1)
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(check, slots))
    layouts = [record for checks, _ in rows for record in checks]
    selected = [cid for _, captures in rows for cid in captures]
    require(layouts == read(DATA, "layout.json"), "Private layout drift")
    require(selected == search["selected"], "Private selection drift")
    return dict(ledgers=len(rows), layouts=len(layouts), captures=len(selected))


def replay(mirrors):
    """Optional replay against existing private bare mirrors. No network calls."""
    layouts = []
    source = horizon_capture.package_screen.source_data.source
    for i, record in enumerate(ledger()["repositories"], 1):
        if record["stop"] in ("unavailable", "prior_identity"):
            continue
        store = mirrors / f"p{i:03}.git"
        require(store.is_dir() and not store.is_symlink(), "Missing or unsafe bare store")
        # Horizon can replay all the mechanical work, including discovery. Passing
        # a selection ID there would look up the snapshot in Horizon's archive.
        rows = [
            dict(row, review={k: v for k, v in row["review"].items() if k != "id"})
            if "review" in row
            else row
            for row in record["pairs"]
        ]
        predecessor.replay_project(store, dict(record, pairs=rows))
        for row in record["pairs"]:
            if cid := row.get("review", {}).get("id"):
                require(
                    predecessor.capture(store, record, row, cid) == read(DATA, cid + ".json"),
                    "Capture drift",
                )
            if isinstance(row["screen"], dict) and max(row["discoveries"]) <= REVIEW_LIMIT:
                layouts.append(
                    dict(
                        repository=record["repository"],
                        base=row["base"],
                        head=row["head"],
                        files={k: sorted(source(store, row[k])) for k in ("base", "head")},
                    )
                )
    require(layouts == read(DATA, "layout.json"), "Mirror path inventory drift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--blind", metavar="CASE", help="Only authenticated source and ranges")
    action.add_argument("--worksheet", action="store_true", help="Blank second-agent review")
    action.add_argument("--human-worksheet", action="store_true", help="Blank unsigned review")
    action.add_argument("--read", metavar="CASE", help="Read line-numbered review notes")
    action.add_argument("--review", metavar="CASE", help="Include both drafts and adjudication")
    action.add_argument(
        "--receipts", type=Path, help="Check private ledgers and selected Git pairs"
    )
    action.add_argument("--mirrors", type=Path, help="Verify local bare object stores")
    args = parser.parse_args()
    if args.blind:
        result = blind_pack(args.blind)
    elif args.worksheet or args.human_worksheet:
        result = worksheet(human=args.human_worksheet)
    elif args.read:
        print(review_text(review_pack(args.read)))
        raise SystemExit
    elif args.review:
        result = review_pack(args.review)
    else:
        result = verify()
        if args.receipts:
            result["private_receipts"] = receipts(args.receipts)
        if args.mirrors:
            replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
