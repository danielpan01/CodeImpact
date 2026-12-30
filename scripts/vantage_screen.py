"""Authenticated Vantage source inventory and two prediction-blind draft reviews."""

import argparse
import json
import re
import warnings
from collections import Counter
from pathlib import Path
from typing import Any

from codeimpact.real_evaluate import require
from scripts import helper_screen, horizon_capture, meridian_screen, semantic_screen
from scripts import horizon_screen as shared
from scripts import vantage_capture as sampling
from scripts.evaluate_fixed_budget import file_hash, read, safe_file
from scripts.horizon_capture import REVIEW_LIMIT
from scripts.horizon_screen import STATUS

Record = sampling.Record

DATA = sampling.DATA
PLAN = sampling.PLAN
# The source and span seal, then the seal over every file. No reader runs with an empty digest.
BLIND = "bef1ea80b49d94c9d7e898e75292b46d1c5decf1a0b3c40fba69c14aaeec2cac"
FREEZE = "5d8036ce09ac6c4b0a72bbf63dbf5933809f0bef0bad1bad3aee9bb765a2dd15"
CAP = 12
GROUPS = meridian_screen.GROUPS
AUTHOR = "Claude, Vantage source reviewer A"
SECOND = "Claude, Vantage source reviewer B"
# Every judgment names the head lines that were read and how sure the reader is.
JUDGMENT = ("label", "rationale", "range", "confidence")
CONFIDENCE = ("high", "medium", "low")


def sealed(name: str, digest: str) -> None:
    require(bool(digest), f"The Vantage pack is not sealed. No digest is pinned for {name}")
    require(file_hash(safe_file(DATA, name)) == digest, f"Source drift in {name}")


def earlier_operations() -> set[tuple[str, ...]]:
    operations = meridian_screen.earlier_operations()
    for cid, note in read(meridian_screen.DATA, "annotations.json")["cases"].items():
        case = read(meridian_screen.DATA, cid + ".json")
        operations.add(shared.operation_key(case, note["operation"]))
    return operations


def ledger() -> Record:
    """Both cohorts in frame order. Each part stays within the input bound."""
    result: Record = {"repositories": [], "selected": []}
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


def admitted(
    row: Record, cid: str, group: str, counts: Counter[str], *, skip: bool, overlap: bool
) -> bool:
    """Check one recorded decision against the stopping rule. True for an eligible pair."""
    sizes, review = row["discoveries"], row["review"]
    require(
        len(sizes) == 2 and all(type(v) is int and 2 <= v <= 64 for v in sizes),
        "Discovery bounds",
    )
    require(review["reason"].strip(), "Empty reason")
    action = review["decision"]
    if action != "eligible":
        require(
            set(review) == {"reason", "decision"}
            and action == ("skipped" if skip and not overlap else "excluded"),
            "Invalid review stop",
        )
        return False
    require(
        not skip
        and not overlap
        and max(sizes) <= REVIEW_LIMIT
        and set(review) == {"id", "decision", "reason", "kind", "mechanisms", "fixtures"}
        and review["id"] == cid,
        "Ineligible selection",
    )
    # The protocol keeps Meridian's categories, their order and the enriched limit of four.
    kind = meridian_screen.primary(review["mechanisms"], group, counts)
    require(kind == review["kind"] == review["mechanisms"][0], "Wrong primary mechanism")
    counts[kind] += 1
    return True


def check_search(ledger: Record) -> tuple[dict[str, tuple[Record, Record]], Record]:
    pins = sampling.projects()
    records = ledger["repositories"]
    require(
        set(ledger) == {"repositories", "selected"} and len(records) == len(pins),
        "Incomplete frame",
    )
    legacy = horizon_capture.older_receipts()
    ancestry = sampling.Ancestry()
    selected: dict[str, tuple[Record, Record]] = {}
    stops: Counter[str] = Counter()
    decisions: Counter[str] = Counter()
    excluded: Counter[str] = Counter()
    kinds: dict[str, Counter[str]] = {g: Counter() for g in GROUPS}
    first_parents = overlaps = attempts = 0
    for number, (pin, rec) in enumerate(zip(pins, records, strict=True), 1):
        require({k: rec[k] for k in pin} == pin, "Reordered or altered pin")
        stops[rec["stop"]] += 1
        if rejection := horizon_capture.prior_rejection(pin, legacy):
            require(rec == rejection, "Known project must not be fetched")
            continue
        shared.check_attempts(rec)
        attempts += len(rec["attempts"])
        if rec["stop"] == "unavailable":
            require(set(rec) == set(pin) | {"reason", "stop", "attempts"}, "Missing capture")
            continue
        overlap = ancestry.add(rec)
        require(rec["overlap"] is overlap, "History overlap drift")
        overlaps += overlap
        first_parents += len(rec["chain"])
        group = semantic_screen.population(pin)
        cid = f"vantage_{number:03}"
        for row in rec["pairs"]:
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            skip = cid in selected or kinds[group].total() >= CAP
            if admitted(row, cid, group, kinds[group], skip=skip, overlap=overlap):
                selected[cid] = (pin, row)
            decisions[row["review"]["decision"]] += 1
    require(ledger["selected"] == list(selected), "Selection drift")
    return selected, dict(
        projects=len(pins),
        first_parent_revisions=first_parents,
        all_revisions=len(ancestry.seen),
        overlapping_projects=overlaps,
        attempts=attempts,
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


def verify_layouts(search: Record, records: list[Record]) -> Record:
    """Meridian's path and identity checks, then every admitted pair against its capture."""
    # The shared check opens admitted captures in Meridian's folder, so hide admissions from it.
    neutral = {"decision": "excluded"}
    result = meridian_screen.verify_layouts(
        dict(
            repositories=[
                dict(r, pairs=[dict(p, review=neutral) for p in r.get("pairs", [])])
                for r in search["repositories"]
            ]
        ),
        records,
    )
    ambiguous = [(d["repository"], d["base"], d["head"]) for d in result["details"]]
    paths = {(r["repository"], r["base"], r["head"]): r["files"] for r in records}
    for repository in search["repositories"]:
        for row in repository.get("pairs", []):
            if row.get("review", {}).get("decision") != "eligible":
                continue
            key = (repository["repository"], row["base"], row["head"])
            require(key in paths and key not in ambiguous, "Ambiguous module admitted")
            inputs = read(DATA, row["review"]["id"] + ".json")["inputs"]
            require(
                {side: sorted(inputs[side]["files"]) for side in ("base", "head")} == paths[key],
                "Layout preflight differs from captured source",
            )
    return result


def blind_cases() -> Record:
    sealed("blind.json", BLIND)
    manifest = read(DATA, "blind.json")
    require(manifest["plan"] == PLAN and manifest["version"] == 1, "Blind plan drift")
    return manifest["cases"]


def blind_pack(cid: str) -> Record:
    """Source, operation spans and definition ranges only. No draft answer."""
    cases = blind_cases()
    require(cid in cases, "Unknown case")
    record = cases[cid]
    sealed(cid + ".json", record["sha256"])
    case = read(DATA, cid + ".json")
    return dict(
        case=case,
        operation=record["operation"],
        tests=shared.test_spans(case),
        blind_sha256=BLIND,
    )


def worksheet(*, human: bool = False) -> Record:
    return dict(
        **STATUS,
        author="" if human else SECOND,
        blind_sha256=BLIND,
        cases={
            cid: {sid: dict.fromkeys(JUDGMENT, "") for sid in blind_pack(cid)["tests"]}
            for cid in blind_cases()
        },
    )


def check_ranges(case: Record, rows: Record) -> None:
    """Each judgment points to an inclusive `path:start-end` of the captured head."""
    texts = case["inputs"]["head"]["files"] | case["review_data"]["head"]
    for row in rows.values():
        found = re.fullmatch(r"(.+):([1-9]\d{0,5})-([1-9]\d{0,5})", row["range"])
        require(
            found is not None
            and found[1] in texts
            and int(found[2]) <= int(found[3]) <= len(texts[found[1]].splitlines())
            and row["confidence"] in CONFIDENCE,
            "Missing reviewed range or confidence",
        )


def check_case(cid: str, pin: Record, row: Record, case: Record, note: Record) -> tuple[Any, ...]:
    """Receipts, discovery, test spans, operation spans and module identity."""
    group = semantic_screen.population(pin)
    require(note["population"] == "vantage-" + group, "Incorrect population")
    renamed = dict(note, population="meridian-" + group)
    return meridian_screen.check_case(cid, pin, row, case, renamed)


def verify_reviews(first: Record, other: Record, adjudication: Record) -> Record:
    """Bind both drafts and the reconciliation to the stored files and the source seal."""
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
    disputed = shared.disagreements(initial, independent)
    require(
        all(
            set(initial[cid][sid]) == {*JUDGMENT, "spans", "direct_edit"}
            and set(row) == set(JUDGMENT)
            and (not initial[cid][sid]["direct_edit"] or row["label"] == "affected")
            for cid, rows in independent.items()
            for sid, row in rows.items()
        ),
        "Invalid draft row",
    )
    require(
        set(adjudication) == set(STATUS) | {"blind_sha256", "drafts", "disagreements", "decisions"}
        and {k: adjudication[k] for k in STATUS} == STATUS
        and adjudication["blind_sha256"] == BLIND
        and adjudication["drafts"]
        == {name: file_hash(safe_file(DATA, name)) for name in ("annotations.json", "second.json")}
        and adjudication["disagreements"] == disputed
        and all(
            set(row) == set(JUDGMENT)
            for tests in adjudication["decisions"].values()
            for row in tests.values()
        ),
        "Disagreement record drift",
    )
    return dict(
        first=shared.labels_only(initial),
        second=shared.labels_only(independent),
        adjudicated=shared.reconcile(initial, independent, adjudication["decisions"]),
    )


def sealed_files() -> dict[str, str]:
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


def _source() -> tuple[dict[str, tuple[Record, Record]], dict[str, tuple[str, ...]], Record]:
    """Ledgers, layouts, captures and unique operations. No draft and no label is opened."""
    search, blind = ledger(), blind_cases()
    selected, summary = check_search(search)
    require(blind.keys() == selected.keys(), "Case inventory drift")
    packs = {cid: blind_pack(cid) for cid in selected}
    layouts = verify_layouts(search, read(DATA, "layout.json"))
    # The summary is read before predictions, so it names no project, path or test.
    summary["layouts"] = {k: layouts[k] for k in ("checked", "collisions")}
    summary["definitions"] = sum(len(pack["tests"]) for pack in packs.values())
    operations = {
        cid: shared.operation_key(pack["case"], pack["operation"]) for cid, pack in packs.items()
    }
    found = set(operations.values())
    require(
        len(found) == len(operations) and found.isdisjoint(earlier_operations()),
        "Repeated operation",
    )
    return selected, operations, summary


def verify_source() -> Record:
    """The part of the pack that exists before any draft, bound by the blind digest."""
    with warnings.catch_warnings(action="ignore", category=SyntaxWarning):
        return _source()[2] | dict(blind_sha256=BLIND)


def _products() -> tuple[list[tuple[str, Any, Record]], Record, Record, Record]:
    files = sealed_files()
    selected, operations, summary = _source()
    fixed = {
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
        set(files) == set(PLAN) | fixed | {cid + ".json" for cid in selected},
        "Source inventory drift",
    )
    initial = read(DATA, "annotations.json")
    notes, blind, context = initial["cases"], blind_cases(), read(DATA, "context.json")
    require(
        notes.keys() == selected.keys() == blind.keys() == context.keys(), "Case inventory drift"
    )
    other, adjudication = read(DATA, "second.json"), read(DATA, "adjudication.json")
    labels = verify_reviews(initial, other, adjudication)["first"]
    captures, reviews = [], {}
    counts: Counter[str] = Counter()
    coverage: Counter[str] = Counter()
    direct = 0
    for cid, (pin, row) in selected.items():
        case, note = read(DATA, cid + ".json"), notes[cid]
        request, keys = check_case(cid, pin, row, case, note)
        require(keys == operations[cid], "Operation drift")
        for rows in (note["labels"], other["cases"][cid], adjudication["decisions"].get(cid, {})):
            check_ranges(case, rows)
        require(
            blind[cid]
            == dict(
                sha256=files[cid + ".json"],
                operation={side: note["operation"][side] for side in ("base", "head")},
            ),
            "Source view differs from original review",
        )
        shared.check_context(case, context[cid])
        counts.update(labels[cid].values())
        coverage.update(note["mechanisms"])
        direct += sum(r["direct_edit"] for r in note["labels"].values())
        captures.append((cid, request, labels[cid]))
        reviews[cid] = case["review_data"]
    disputed = sum(len(tests) for tests in adjudication["decisions"].values())
    summary.update(
        labels=dict(counts),
        direct_edits=direct,
        coverage=dict(coverage),
        independent_review="agent",
        human_review="pending",
        disagreements=disputed,
        agreements=counts.total() - disputed,
        unclassified=[],
        freeze_sha256=FREEZE,
    )
    return captures, notes, summary, reviews


def checked() -> tuple[list[tuple[str, Any, Record]], Record, Record, Record]:
    """Inputs, notes, summary and review text. Only the primary draft supplies labels."""
    # Python can warn about upstream text and print its file name.
    with warnings.catch_warnings(action="ignore", category=SyntaxWarning):
        return _products()


def label_sets() -> Record:
    """All three label sets for sensitivity only, keyed by case and stable test ID."""
    sealed_files()
    return verify_reviews(
        read(DATA, "annotations.json"),
        read(DATA, "second.json"),
        read(DATA, "adjudication.json"),
    )


def load() -> list[tuple[str, Any, Record]]:
    return checked()[0]


def verify() -> Record:
    return checked()[2]


def annotations(cid: str) -> Record:
    return checked()[1][cid]


def review_data(cid: str) -> Record:
    return checked()[3][cid]


def review_pack(cid: str) -> Record:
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


def receipts(work: Path, *, replay: bool = False) -> dict[str, int]:
    """Match the private ledgers and rebuild the admitted Git pairs. No network calls."""
    sealed_files()
    search = ledger()
    private = sampling.slots(work)
    published = [
        dict(r, pairs=[{k: v for k, v in p.items() if k != "review"} for p in r["pairs"]])
        if "pairs" in r
        else r
        for r in search["repositories"]
    ]
    require(private == published, "Private acquisition ledger drift")
    layouts = sampling.layouts(work, private)
    require(layouts == read(DATA, "layout.json"), "Private layout drift")
    captured = []
    for number, record in enumerate(search["repositories"], 1):
        if "pairs" not in record:
            continue
        store = work / f"p{number:03}.git"
        require(store.is_dir() and not store.is_symlink(), "Missing or unsafe bare store")
        if replay:
            # The shared replay would look up an admitted ID in Horizon's archive.
            rows = [dict(p, review={}) if "review" in p else p for p in record["pairs"]]
            shared.replay_project(store, dict(record, pairs=rows))
        for row in record["pairs"]:
            if cid := row.get("review", {}).get("id"):
                case = helper_screen.capture(store, record, row, cid)
                require(case == read(DATA, cid + ".json"), "Capture drift")
                captured.append(cid)
    require(captured == search["selected"], "Private selection drift")
    return dict(ledgers=len(private), layouts=len(layouts), captures=len(captured))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--source", action="store_true", help="Check the part before any draft")
    action.add_argument("--blind", metavar="CASE", help="Only authenticated source and ranges")
    action.add_argument("--worksheet", action="store_true", help="Blank second-agent review")
    action.add_argument("--human-worksheet", action="store_true", help="Blank unsigned review")
    action.add_argument("--read", metavar="CASE", help="Read line-numbered review notes")
    action.add_argument("--review", metavar="CASE", help="Include both drafts and adjudication")
    action.add_argument("--receipts", type=Path, help="Check private ledgers and admitted pairs")
    action.add_argument("--mirrors", type=Path, help="Also replay the screen on the bare stores")
    args = parser.parse_args()
    warnings.simplefilter("ignore", SyntaxWarning)
    if args.source:
        result = verify_source()
    elif args.blind:
        result = blind_pack(args.blind)
    elif args.worksheet or args.human_worksheet:
        result = worksheet(human=args.human_worksheet)
    elif args.read:
        print(shared.review_text(review_pack(args.read)))
        raise SystemExit
    elif args.review:
        result = review_pack(args.review)
    else:
        result = verify()
        if work := args.receipts or args.mirrors:
            result["private_receipts"] = receipts(work, replay=bool(args.mirrors))
    print(json.dumps(result, indent=2, sort_keys=True))
