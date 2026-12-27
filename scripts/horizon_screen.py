"""Offline source provenance, prediction-blind review and adjudication for Horizon v1."""

import argparse
import ast
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import horizon_capture, lifecycle_screen, receiver_screen, semantic_screen
from scripts.evaluate_fixed_budget import ROOT, definition_lines, file_hash, read, safe_file
from scripts.helper_screen import capture
from scripts.horizon_capture import REVIEW_LIMIT, previous

DATA = ROOT / "datasets/horizon-v1/screen"
PLAN = {
    **horizon_capture.SEARCH,
    "metadata.json": "e2b4e9bd39b992efc99903f722dc94f15fd0089b6a0963290cd437382c897178",
    "frame.json": "589efbd6e48478c99a8898900e212d048b1d4634e1ab2b0143b4700f5534d701",
}
BLIND = "7b8c584f20cd5222df22ce8a6dc6d308a5163502760d26a6294551f3dc226e32"
FREEZE = "9aba9cee3a3cfdbf138b28e85c034eae951b10220556b4bedf40725201702ec1"
CAP = 14
KINDS = (
    "plugin",
    "nested",
    "decorator",
    "returned",
    "closure",
    "rejection",
    "export",
    "initialization",
    "guard",
    "shared",
)
GROUPS = ("general", "enriched")
AUTHOR = "Codex, Horizon source reviewer A"
SECOND = "Codex, Horizon source reviewer B"
STATUS = {"version": 1, "status": "draft", "human_review": "pending"}


def sealed(name, digest):
    require(file_hash(safe_file(DATA, name)) == digest, f"Source drift in {name}")


def projects():
    for name, digest in PLAN.items():
        sealed(name, digest)
    frame = read(DATA, "frame.json")
    require(frame == horizon_capture.verify_metadata(read(DATA, "metadata.json")), "Frame drift")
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
        if tag in tags and (group == "general" or counts[tag] < 5):
            return tag
    raise ValueError("No primary mechanism with remaining capacity")


def check_attempts(record):
    attempts = record["attempts"]
    ok = record["stop"] != "unavailable"
    require(
        1 <= len(attempts) <= 3
        and (attempts[-1] == "ok" if ok else len(attempts) == 3 and record["reason"].strip())
        and all(
            re.fullmatch("timeout|exit_-?[1-9][0-9]*", a)
            for a in (attempts[:-1] if ok else attempts)
        ),
        "Invalid acquisition attempts",
    )


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(
        set(ledger) == {"repositories", "selected"} and len(records) == len(pins),
        "Incomplete frame",
    )
    old = previous()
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
        cid = f"horizon_{number:03}"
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


def operation_key(case, operation):
    """Lexical AST pair at the nominated ranges, matching the historical comparison."""
    result = []
    for side in ("base", "head"):
        path, lo, hi = operation[side]
        text = case["inputs"][side]["files"][path]
        node = next(
            (
                n
                for n in ast.walk(ast.parse(text))
                if isinstance(n, (ast.stmt, ast.expr)) and (n.lineno, n.end_lineno) == (lo, hi)
            ),
            None,
        )
        require(node is not None, "Missing complete operation")
        result.append(ast.dump(node))
    require(result[0] != result[1], "Unchanged operation")
    return tuple(result)


def earlier_operations():
    result = set()
    for study in horizon_capture.STUDIES:
        folder = ROOT / "datasets" / study / "screen"
        if study == "http-dispatch-v1":
            continue  # No bilateral operation nominations in this earlier screen.
        for cid, note in read(folder, "annotations.json")["cases"].items():
            case = read(folder, cid + ".json")
            result.add(operation_key(case, note["operation"]))
    return result


def test_spans(case):
    """Plain source coordinates and edit flags. Neither review is read here."""
    per_revision = {}
    for side in ("base", "head"):
        files = case["inputs"][side]["files"]
        definitions = per_revision[side] = {}
        trees = {}
        for sid in case["discovery"][side]["discovered_ids"]:
            path, name = sid.split("::")
            if path not in trees:
                trees[path] = ast.parse(files[path])
            span = definition_lines(trees[path], name)
            require(span is not None, "Missing test definition")
            lo, hi = span
            definitions[sid] = (list(span), files[path].splitlines()[lo - 1 : hi])
    rows = {}
    for sid, (head, lines) in per_revision["head"].items():
        base, before = per_revision["base"].get(sid, (None, None))
        rows[sid] = dict(spans=dict(base=base, head=head), direct_edit=lines != before)
    return rows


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


def check_judgment(row):
    require(
        row["label"] in ("affected", "unaffected", "uncertain")
        and isinstance(row["rationale"], str)
        and row["rationale"].strip(),
        "Missing classification or rationale",
    )


def disagreements(first, other):
    require(first.keys() == other.keys(), "Unmatched cases")
    disputed = {}
    for cid, rows in first.items():
        require(rows.keys() == other[cid].keys(), "Incomplete review")
        for sid, row in rows.items():
            second = other[cid][sid]
            check_judgment(row)
            check_judgment(second)
            if row["label"] != second["label"]:
                disputed.setdefault(cid, {})[sid] = [row["label"], second["label"]]
    return disputed


def labels_only(rows):
    return {cid: {sid: row["label"] for sid, row in defs.items()} for cid, defs in rows.items()}


def reconcile(first, other, decisions):
    disputed = disagreements(first, other)
    require(disputed.keys() == decisions.keys(), "Adjudication cases differ")
    labels = labels_only(first)
    for cid, rows in disputed.items():
        require(rows.keys() == decisions[cid].keys(), "Adjudicate disagreements only")
        for sid in rows:
            row = decisions[cid][sid]
            check_judgment(row)
            labels[cid][sid] = row["label"]
    return labels


def check_case(cid, pin, row, case, note):
    group = semantic_screen.population(pin)
    require(note["population"] == "horizon-" + group, "Incorrect population")
    require(row["review"]["id"] == cid and row["review"]["decision"] == "eligible", "Detached case")
    require(
        [len(case["discovery"][s]["discovered_ids"]) for s in ("base", "head")]
        == row["discoveries"]
        and max(row["discoveries"]) <= REVIEW_LIMIT,
        "Review limit",
    )
    request, keys = lifecycle_screen.check_case(cid, pin, row, case, dict(note, population=group))
    return request, tuple(keys)


def check_context(case, context):
    """Additional bilateral supporting ranges separate from the test and operation spans."""
    require(
        set(context) == {"assumptions", "setup", "uncertainty", "ranges"}
        and all(context[k].strip() for k in ("assumptions", "setup", "uncertainty"))
        and context["ranges"],
        "Missing review context",
    )
    for role, path, base, head in context["ranges"]:
        require(
            role in ("import", "setup", "fixture", "invocation", "guard", "helper", "registration"),
            "Unknown supporting role",
        )
        for side, span in (("base", base), ("head", head)):
            lo, hi = span
            texts = case["inputs"][side]["files"] | case["review_data"][side]
            require(
                path in texts
                and type(lo) is type(hi) is int
                and 1 <= lo <= hi <= len(texts[path].splitlines()),
                "Missing supporting range",
            )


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
        and adjudication["disagreements"] == disputed,
        "Disagreement record drift",
    )
    return dict(
        first=labels_only(initial),
        second=labels_only(independent),
        adjudicated=reconcile(initial, independent, adjudication["decisions"]),
    )


def sealed_files():
    sealed("freeze.json", FREEZE)
    files = read(DATA, "freeze.json")["files"]
    for name, digest in files.items():
        sealed(name, digest)
    require(
        {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Source inventory drift",
    )
    return files


def _products():
    files = sealed_files()
    selected, summary = check_search(read(DATA, "search.json"))
    expected = set(PLAN) | {
        "TRACE.md",
        "search.json",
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


def review_text(pack):
    """Line-numbered text for a reviewer. The raw JSON keeps all original bytes."""
    source = pack["source"]
    case, note = source["case"], pack["annotations"]
    context = pack["context"]
    lines = [
        case["repository"],
        case["change_url"],
        note["attribution"],
        "Agent drafts · pending human review",
        "",
        note["operation"]["rationale"],
        context["setup"],
        context["assumptions"],
        context["uncertainty"],
    ]
    for side, index in (("base", 2), ("head", 3)):
        path, lo, hi = source["operation"][side]
        sites = [("operation", path, [lo, hi])]
        sites.extend((r[0], r[1], r[index]) for r in context["ranges"])
        texts = case["inputs"][side]["files"] | case["review_data"][side]
        for role, path, (lo, hi) in sites:
            lines.extend(["", f"{side} {role}  {path}  {lo}–{hi}"])
            lines.extend(
                f"{n:5}  {line}" for n, line in enumerate(texts[path].splitlines()[lo - 1 : hi], lo)
            )
    for sid, row in note["labels"].items():
        lines.extend(["", sid])
        for side, span in row["spans"].items():
            lines.append(f"{side}  {span[0]}–{span[1]}" if span else f"{side}  absent")
        second = pack["second"][sid]
        lines.append(f"A  {row['label']}  {row['rationale']}")
        lines.append(f"B  {second['label']}  {second['rationale']}")
        if decision := pack["adjudication"].get(sid):
            lines.append(f"Reconciled  {decision['label']}  {decision['rationale']}")
    # Do not interpret terminal escape sequences or bidi controls supplied by a project.
    return "\n".join(
        "".join(c if c.isprintable() else ascii(c)[1:-1] for c in line) for line in lines
    )


def replay_project(directory, record):
    """Recompute the mechanical screen, detailed review limit and selected source."""
    source = horizon_capture.package_screen.source_data.source
    require(
        semantic_screen.side_history(directory, record) == record["side_history"],
        "Side ancestry drift",
    )
    raw = [
        {k: v for k, v in row.items() if k not in {"review", "discoveries"}}
        for row in record["pairs"]
    ]
    receiver_screen.replay_project(directory, dict(record, pairs=raw))
    for row in record["pairs"]:
        if "review" not in row:
            continue
        sizes = [
            len(horizon_capture.tests(source(directory, row[side]))) for side in ("base", "head")
        ]
        require(sizes == row["discoveries"], "Mirror discovery counts changed")
        if cid := row["review"].get("id"):
            require(
                capture(directory, record, row, cid) == read(DATA, cid + ".json"),
                "Capture drift",
            )


def replay(mirrors):
    """Optional replay against existing private bare mirrors. No network calls."""
    for i, record in enumerate(read(DATA, "search.json")["repositories"], 1):
        if record["stop"] in ("unavailable", "prior_identity"):
            continue
        replay_project(mirrors / f"p{i:03}.git", record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--blind", metavar="CASE", help="Only authenticated source and ranges")
    action.add_argument("--worksheet", action="store_true", help="Blank second-agent review")
    action.add_argument("--human-worksheet", action="store_true", help="Blank unsigned review")
    action.add_argument("--read", metavar="CASE", help="Read line-numbered review notes")
    action.add_argument("--review", metavar="CASE", help="Include both drafts and adjudication")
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
        if args.mirrors:
            replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
