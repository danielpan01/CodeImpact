"""Verify the locked, source-only receiver dispatch holdout. No target code runs."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import argument_screen
from scripts import evaluate_fixed_budget as budget
from scripts.helper_screen import capture, check_fixtures
from scripts.package_screen import EXCLUSIONS, pairs, screen
from scripts.scope_screen import check_operation, target
from scripts.search_fixture_receivers import git

DATA = budget.ROOT / "datasets/receiver-dispatch-v1/screen"
FREEZE = "5a9b43a86bbb933204ca48bcfe575c2235c38312e040adeb5a03809fba7276a7"
PLAN = {
    "PROTOCOL.md": "39e723ee8e97ef10609b3ee59fc2120410b0e92d223057b484a1d149b58e0f2c",
    "frame.json": "f73fb3017132a1c53228f5d5ad493d4d60fcde6e61154293de51b3f835328007",
}
HISTORY = 40
LEADS = 4
CAP = {"stored": 2, "receiver": 2}


def projects():
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require(len(pins) == 56, "Incomplete frame")
    require([pin["focus"] for pin in pins] == ["stored"] * 28 + ["receiver"] * 28, "Focus drift")
    for field in ("repository", "tip", "github_id"):
        require(len({str(p[field]).casefold() for p in pins}) == len(pins), "Repeated pin")
    for pin in pins:
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+", pin["repository"])
            and re.fullmatch("[a-f0-9]{40}", pin["tip"])
            and pin["license"] in {"MIT", "Apache-2.0", "BSD-3-Clause"},
            "Invalid pin",
        )
    return pins


def previous():
    index = argument_screen.previous()
    for rec in budget.read(argument_screen.DATA, "search.json")["repositories"]:
        index.update(dict.fromkeys(argument_screen.history(rec), rec["repository"]))
    return index


def first_parents(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    return (
        git(directory, "rev-list", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )


def history(record):
    # Source screening can stop before the ancestry check.
    chain = record["chain"]
    prefix = [record["tip"], *(row["base"] for row in record["pairs"])]
    require(chain[: len(prefix)] == prefix, "Bad history")
    return chain


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Incomplete search frame")
    chosen = {}
    accepted = Counter()
    excluded = Counter()
    seen = set()
    reviewed = 0
    prior = previous()
    histories = set()
    known = {name.casefold() for name in prior.values()}
    for pin, record in zip(pins, records, strict=True):
        require({k: record[k] for k in pin} == pin, "Repository or order drift")
        rows = record["pairs"]
        require(len(rows) <= HISTORY, "History overflow")
        chain = history(record)
        require(
            len(chain) == len(set(chain)) <= HISTORY + 1
            and histories.isdisjoint(chain)
            and all(re.fullmatch("[a-f0-9]{40}", rev) for rev in chain),
            "Invalid ancestry",
        )
        histories.update(chain)
        require(
            pin["repository"].casefold() not in known and prior.keys().isdisjoint(chain),
            "Previously used history",
        )
        leads = 0
        represented = False
        head, tree = pin["tip"], None
        ancestry = {head}
        for row in rows:
            require(leads < LEADS, "Lead overflow")
            require(
                all(
                    re.fullmatch("[a-f0-9]{40}", row[k])
                    for k in ("base", "head", "base_tree", "head_tree")
                )
                and row["head"] == head
                and (tree is None or row["head_tree"] == tree)
                and row["base"] not in ancestry
                and head not in seen,
                "Discontinuous or repeated revision",
            )
            seen.add(head)
            head, tree = row["base"], row["base_tree"]
            ancestry.add(head)
            result = row["screen"]
            if isinstance(result, str):
                require(result in EXCLUSIONS and "review" not in row, "Bad screen exclusion")
                excluded[result] += 1
                continue
            require(result["path"].endswith(".py") and target(result["path"]), "Bad lead")
            leads += 1
            review = row["review"]
            require(review["reason"].strip(), "Missing reason")
            decision = review["decision"]
            if represented or all(accepted[g] == CAP[g] for g in CAP):
                require(decision == "skipped" and "id" not in review, "Stop drift")
                continue
            reviewed += 1
            if decision == "excluded":
                require("id" not in review, "Excluded case")
                continue
            kind = review["kind"]
            require(kind in CAP and accepted[kind] < CAP[kind], "Bad group")
            require(decision == "eligible", "Premature cutoff")
            cid = review["id"]
            require(re.fullmatch("recv_[a-z0-9_]+", cid) and cid not in chosen, "Bad case ID")
            chosen[cid] = (pin, row)
            accepted[kind] += 1
            represented = True
        stop = (
            "lead_limit" if leads == LEADS else "history_limit" if len(rows) == HISTORY else "root"
        )
        require(
            record["stop"] == stop and (len(chain) == len(rows) + 1 or stop == "lead_limit"),
            "History stop drift",
        )
    require(ledger["selected"] == list(chosen), "Selection drift")
    summary = dict(
        projects=len(pins),
        overlapping_projects=0,
        first_parent_revisions=len(histories),
        pairs=len(seen),
        leads=len(seen) - excluded.total(),
        reviewed=reviewed,
        eligible=len(chosen),
        kinds={kind: accepted[kind] for kind in CAP},
        excluded=dict(excluded),
        selected=list(chosen),
    )
    return chosen, summary


def check_case(cid, pin, row, case, annotation):
    mechanisms = annotation["mechanisms"]
    require(
        isinstance(mechanisms, list)
        and mechanisms
        and mechanisms[0] == row["review"]["kind"]
        and len(mechanisms) == len(set(mechanisms))
        and set(mechanisms).issubset(CAP),
        "Bad mechanism coverage",
    )
    delivery = annotation["delivery"]
    require(
        delivery in {"none", "direct_path", "test_helper", "pytest_fixture", "setup", "stream"}
        and (delivery != "none") == bool(row["review"]["fixtures"]),
        "Bad fixture delivery",
    )
    check_fixtures(case, row["review"])
    if delivery != "none":
        require(
            all(
                any(item["bytes"] for item in items.values())
                for items in case["supplemental"].values()
            ),
            "Empty fixture",
        )
    request, _ = budget.validate_inputs(
        case, annotation["labels"], {"policy": budget.CURRENT_POLICY}
    )
    url = "https://github.com/" + pin["repository"]
    require(
        request.label == cid
        and case["repository"] == pin["repository"]
        and case["license"] == pin["license"]
        and case["repository_url"] == url
        and case["change_url"] == url + "/commit/" + row["head"],
        "Case provenance drift",
    )
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["tree"]["sha"] == row[side + "_tree"]
            and not case["discovery"][side]["unparseable_files"]
            and len(case["discovery"][side]["discovered_ids"]) <= 24,
            "Incomplete receipt",
        )
    require(
        all(
            not r["direct_edit"] or r["label"] == "affected" for r in annotation["labels"].values()
        ),
        "Direct edit drift",
    )
    raw = [
        {p: text.encode() for p, text in rev.files.items()} for rev in (request.base, request.head)
    ]
    require(screen(*raw) == row["screen"], "Mechanical screen drift")
    require(annotation["operation"]["bypasses"] is not None, "Missing bypass")
    return request, check_operation(
        case, annotation, dict(row["screen"], kind=row["review"]["kind"])
    )


def checked():
    require(budget.file_hash(budget.safe_file(DATA, "freeze.json")) == FREEZE, "Freeze drift")
    files = budget.read(DATA, "freeze.json")["files"]
    for name, sha in files.items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == sha, "Frozen input drift")
    chosen, summary = check_search(budget.read(DATA, "search.json"))
    require(
        set(files)
        == set(PLAN)
        | {"TRACE.md", "search.json", "annotations.json"}
        | {cid + ".json" for cid in chosen}
        and {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Unexpected input inventory",
    )
    data = budget.read(DATA, "annotations.json")
    require(
        data["version"] == 1
        and data["status"] == "draft"
        and data["independent_review"] == "pending"
        and data["unclassified"] == []
        and data["cases"].keys() == chosen.keys(),
        "Annotation drift",
    )
    cases = []
    reviews = {}
    operations = set()
    counts = Counter()
    edits = 0
    for cid, (pin, row) in chosen.items():
        case = budget.read(DATA, cid + ".json")
        annotation = data["cases"][cid]
        request, keys = check_case(cid, pin, row, case, annotation)
        require(operations.isdisjoint(keys), "Repeated operation")
        operations.update(keys)
        labels = {sid: item["label"] for sid, item in annotation["labels"].items()}
        counts.update(labels.values())
        edits += sum(item["direct_edit"] for item in annotation["labels"].values())
        cases.append((cid, request, labels))
        reviews[cid] = case["review_data"]
    summary.update(
        labels=dict(counts),
        coverage={
            kind: sum(kind in a["mechanisms"] for a in data["cases"].values()) for kind in CAP
        },
        direct_edits=edits,
        independent_review=data["independent_review"],
        unclassified=data["unclassified"],
        freeze_sha256=FREEZE,
    )
    return cases, data["cases"], summary, reviews


def load():
    """Return (case ID, AnalysisRequest, labels keyed by stable test ID) in selection order."""
    return checked()[0]


def annotations(case_id):
    return checked()[1][case_id]


def review_data(case_id):
    """Verified text by revision and path, kept outside the Python snapshots."""
    return checked()[3][case_id]


def verify():
    return checked()[2]


def replay_project(directory, record):
    require(history(record) == first_parents(directory, record["tip"]), "Mirror history drift")
    for row, observed in zip(record["pairs"], pairs(directory, record["tip"]), strict=True):
        require(observed == {k: v for k, v in row.items() if k != "review"}, "Mirror ledger drift")
        if cid := row.get("review", {}).get("id"):
            stored = budget.read(DATA, cid + ".json")
            require(capture(directory, record, row, cid) == stored, "Mirror capture drift")
    if record["stop"] == "root":
        last = record["pairs"][-1]["base"] if record["pairs"] else record["tip"]
        headers = git(directory, "cat-file", "commit", last).split(b"\n\n", 1)[0]
        require(
            not any(line.startswith(b"parent ") for line in headers.splitlines()),
            "Incomplete first-parent chain",
        )


def replay(mirrors):
    records = budget.read(DATA, "search.json")["repositories"]
    for i, record in enumerate(records, 1):
        directory = mirrors / f"b{i:02}.git"
        replay_project(directory, record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path)
    args = parser.parse_args()
    result = verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
