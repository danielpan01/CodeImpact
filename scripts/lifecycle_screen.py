"""Verify and inspect prospective source labels independently of recommendation engines."""

import argparse
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import receiver_screen, semantic_screen
from scripts.helper_screen import capture

DATA = budget.ROOT / "datasets/lifecycle-flow-v1/screen"
FREEZE = "4338efeba37e3389447b739727512f48ab15826faabcb0280739ab8214dae435"
PLAN = {
    "PROTOCOL.md": "c41e11a2ef3ca6a555ed7fa0040d08694702fe5c43f34e4a3d8531ab6ad88d09",
    "frame.json": "e91d01310e4cc842892d748415ff61b54d6926ee34554d82fd15fe695ac81c82",
}
CAP = {"general": 12, "enriched": 16}
FOCI = ["fixtures", "receivers", "arguments", "events"]
MECHANISMS = (
    "stored",
    "closure",
    "setup",
    "fixture",
    "inherited",
    "factory",
    "callback",
    "descriptor",
    "async",
    "collection",
    "parser",
    "exception",
    "receiver",
    "argument",
    "ordinary",
)
AUTHOR = "Codex prospective source reviewer"


def validate_pin(pin):
    require(
        set(pin)
        == {
            "repository",
            "tip",
            "github_id",
            "license",
            "test_files",
            "branch",
            "commits",
            "size",
            "focus",
        }
        and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", pin["repository"])
        and not {".", ".."}.intersection(pin["repository"].split("/"))
        and re.fullmatch("[a-f0-9]{40}", pin["tip"])
        and pin["branch"]
        and pin["branch"].isprintable()
        and all(
            type(pin[f]) is int and pin[f] > 0
            for f in ("github_id", "test_files", "size", "commits")
        )
        and pin["size"] < 1800
        and pin["commits"] >= 21
        and pin["license"] in {"MIT", "BSD-3-Clause", "Apache-2.0"},
        "Invalid metadata pin",
    )


def stratum(n):
    return 0 if n <= 2 else 1 if n <= 6 else 2


def projects():
    for name, digest in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == digest, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require([p["focus"] for p in pins] == ["general"] * 112 + FOCI * 36, "Frame order drift")
    for pin in pins:
        validate_pin(pin)
    for key in ("github_id", "repository", "tip"):
        require(
            len({str(p[key]).casefold() for p in pins}) == len(pins), "Repeated project identity"
        )
    require(
        len({p["repository"].split("/")[1].casefold() for p in pins}) == len(pins), "Repeated name"
    )
    for group in ["general", *FOCI]:
        rows = [p for p in pins if p["focus"] == group]
        order = [
            hashlib.sha256(f"lifecycle-flow-v1/{p['github_id']}".encode()).digest() for p in rows
        ]
        sizes = Counter(stratum(p["test_files"]) for p in rows)
        require(
            order == sorted(order)
            and tuple(sizes[i] for i in range(3))
            == ((60, 40, 12) if group == "general" else (20, 12, 4)),
            "Frame stratum drift",
        )
    return pins


def previous():
    index = semantic_screen.previous()
    for rec in budget.read(semantic_screen.DATA, "search.json")["repositories"]:
        index.update(dict.fromkeys([*rec["chain"], *rec["side_history"]], rec["repository"]))
    return index


def history(record):
    chain = semantic_screen.check_chain(record)
    side = record["side_history"]
    require(
        side == sorted(set(side))
        and set(chain).isdisjoint(side)
        and len(side) + len(chain) <= 10_000
        and all(re.fullmatch("[a-f0-9]{40}", oid) for oid in side),
        "Invalid side history",
    )
    return set(chain).union(side)


def primary(tags, group, counts):
    require(
        isinstance(tags, list)
        and tags
        and len(set(tags)) == len(tags)
        and set(tags) <= set(MECHANISMS) | {"companion"}
        and (
            "ordinary" not in tags
            or (group == "general" and set(tags) <= {"ordinary", "companion"})
        ),
        "Invalid mechanism",
    )
    for kind in MECHANISMS:
        if kind in tags and (group == "general" or counts[kind] < 3):
            return kind
    raise ValueError("No remaining primary mechanism")


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Frame incomplete")
    prior = previous()
    names = {name.casefold() for name in prior.values()}
    seen = set()
    decisions = Counter()
    excluded = Counter()
    accepted = Counter()
    stops = Counter()
    kinds = {g: Counter() for g in CAP}
    selected = {}
    pairs = first_parents = overlaps = 0
    for pin, record in zip(pins, records, strict=True):
        require({k: record[k] for k in pin} == pin, "Pin order drift")
        stops[record["stop"]] += 1
        if record["stop"] == "unavailable":
            require(
                set(record) == set(pin) | {"stop", "reason"} and record["reason"].strip(),
                "Bad acquisition failure",
            )
            continue
        revisions = history(record)
        repeated = not revisions.isdisjoint(prior) or not revisions.isdisjoint(seen)
        require(
            pin["repository"].casefold() not in names and record["overlap"] is repeated,
            "History overlap drift",
        )
        seen.update(revisions)
        first_parents += len(record["chain"])
        overlaps += repeated
        represented = False
        group = semantic_screen.population(pin)
        for row in record["pairs"]:
            pairs += 1
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            review = row["review"]
            require(review["reason"].strip(), "Empty reason")
            decision = review["decision"]
            decisions[decision] += 1
            if repeated or represented or accepted[group] >= CAP[group]:
                require(
                    decision == ("excluded" if repeated else "skipped")
                    and set(review) == {"decision", "reason"},
                    "Review stop drift",
                )
                continue
            if decision == "excluded":
                require(set(review) == {"decision", "reason"}, "Unexpected exclusion fields")
                continue
            require(decision == "eligible", "Premature cutoff")
            cid = review["id"]
            require(re.fullmatch("life_[a-z0-9_]+", cid) and cid not in selected, "Bad case ID")
            tags = review["mechanisms"]
            kind = primary(tags, group, kinds[group])
            require(kind == review["kind"] == tags[0], "Primary mechanism drift")
            if (
                group == "enriched"
                and accepted[group] == CAP[group] - 1
                and kinds[group]["stored"] == 0
            ):
                require(kind == "stored", "Last place reserved for stored invocation")
            selected[cid] = (pin, row)
            accepted[group] += 1
            kinds[group][kind] += 1
            represented = True
    require(ledger["selected"] == list(selected), "Selection drift")
    summary = dict(
        projects=len(pins),
        overlapping_projects=overlaps,
        first_parent_revisions=first_parents,
        all_revisions=len(seen),
        pairs=pairs,
        leads=decisions.total(),
        reviewed=decisions.total() - decisions["skipped"],
        stops=dict(stops),
        decisions=dict(decisions),
        excluded=dict(excluded),
        eligible=len(selected),
        populations=dict(accepted),
        unused={g: n - accepted[g] for g, n in CAP.items()},
        primary_by_population={g: dict(c) for g, c in kinds.items()},
        selected=list(selected),
    )
    return selected, summary


def check_case(cid, pin, row, case, note):
    require(
        set(note)
        == {"labels", "kind", "delivery", "population", "mechanisms", "operation", "attribution"}
        and isinstance(note["attribution"], str)
        and note["attribution"].strip()
        and set(note["operation"]) == {"base", "head", "reaches", "bypasses", "rationale"}
        and note["operation"]["rationale"] == row["review"]["reason"],
        "Invalid source judgment metadata",
    )
    request, keys = semantic_screen.check_case(cid, pin, row, case, note)
    owners = []
    for side in ("base", "head"):
        require(len(case["discovery"][side]["discovered_ids"]) <= 36, "Review cap")
        path, start, end = note["operation"][side]
        tree = ast.parse(getattr(request, side).files[path])
        enclosing = [
            node
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and node.body[0].lineno <= start <= end <= node.end_lineno
        ]
        require(
            enclosing and not isinstance(enclosing[-1], ast.ClassDef),
            "Operation outside executable body",
        )
        owners.append(tuple((type(node), node.name) for node in enclosing))
    require(owners[0] == owners[1], "Unrelated operation providers")
    return request, keys


def checked():
    """Return inputs, annotations, summary and non-Python review data without prediction."""
    require(budget.file_hash(budget.safe_file(DATA, "freeze.json")) == FREEZE, "Freeze drift")
    files = budget.read(DATA, "freeze.json")["files"]
    for name, digest in files.items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == digest, "Frozen input drift")
    selected, summary = check_search(budget.read(DATA, "search.json"))
    require(
        set(files)
        == set(PLAN)
        | {"annotations.json", "search.json", "TRACE.md"}
        | {cid + ".json" for cid in selected}
        and {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Input inventory drift",
    )
    data = budget.read(DATA, "annotations.json")
    require(
        data["version"] == 1
        and data["status"] == "draft"
        and data["author"] == AUTHOR
        and data["independent_review"] == "pending"
        and data["unclassified"] == []
        and data["cases"].keys() == selected.keys(),
        "Annotation drift",
    )
    cases = []
    reviews = {}
    operations = set()
    counts = Counter()
    direct = 0
    for cid, (pin, row) in selected.items():
        case = budget.read(DATA, cid + ".json")
        note = data["cases"][cid]
        request, keys = check_case(cid, pin, row, case, note)
        require(tuple(keys) not in operations, "Duplicate operation")
        operations.add(tuple(keys))
        labels = {sid: v["label"] for sid, v in note["labels"].items()}
        counts.update(labels.values())
        direct += sum(v["direct_edit"] for v in note["labels"].values())
        cases.append((cid, request, labels))
        reviews[cid] = case["review_data"]
    summary.update(
        labels=dict(counts),
        direct_edits=direct,
        independent_review=data["independent_review"],
        coverage={
            k: sum(k in note["mechanisms"] for note in data["cases"].values())
            for k in (*MECHANISMS, "companion")
        },
        kinds={k: sum(k == note["kind"] for note in data["cases"].values()) for k in MECHANISMS},
        unclassified=data["unclassified"],
        freeze_sha256=FREEZE,
    )
    return cases, data["cases"], summary, reviews


def load():
    return checked()[0]


def verify():
    return checked()[2]


def annotations(case_id):
    return checked()[1][case_id]


def review_data(case_id):
    return checked()[3][case_id]


def review_pack(case_id):
    """Use only an authenticated in-frame case ID. No paths from the CLI or upstream."""
    notes = checked()[1]
    require(case_id in notes, "Unknown source case")
    return dict(
        status="draft",
        author=AUTHOR,
        independent_review="pending",
        annotations=notes[case_id],
        case=budget.read(DATA, case_id + ".json"),
        freeze_sha256=FREEZE,
    )


def replay_project(directory, record):
    require(
        semantic_screen.side_history(directory, record) == record["side_history"],
        "Side history drift",
    )
    raw = [{k: v for k, v in row.items() if k != "review"} for row in record["pairs"]]
    receiver_screen.replay_project(directory, dict(record, pairs=raw))
    for row in record["pairs"]:
        if cid := row.get("review", {}).get("id"):
            require(
                capture(directory, record, row, cid) == budget.read(DATA, cid + ".json"),
                "Mirror capture drift",
            )


def replay(mirrors):
    for i, record in enumerate(budget.read(DATA, "search.json")["repositories"], 1):
        if record["stop"] != "unavailable":
            replay_project(mirrors / f"p{i:03}.git", record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mirrors", type=Path, help="Private bare p001.git through p256.git at depth 41"
    )
    parser.add_argument(
        "--review", help="Emit a single source review pack including labels and raw receipts"
    )
    args = parser.parse_args()
    result = review_pack(args.review) if args.review else verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, sort_keys=True, indent=2))
