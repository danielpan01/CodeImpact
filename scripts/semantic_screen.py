"""Replay the preregistered semantic flow sample. Read repositories as data only."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import receiver_screen
from scripts.helper_screen import capture, check_fixtures
from scripts.package_screen import EXCLUSIONS, HISTORY, LEADS, screen
from scripts.receiver_screen import history
from scripts.scope_screen import check_operation, target
from scripts.search_fixture_receivers import git

DATA = budget.ROOT / "datasets/semantic-flow-v1/screen"
FREEZE = "8748786a618a4b9b17ed790885f32d54b1f02ebf7452aa7bddf88be3cb8370ed"
PLAN = {
    "PROTOCOL.md": "0c2194401e2de1c3c71e1269c9fdbacc584840ad9f206b7c26833b347b4d4182",
    "frame.json": "be200db8f28b3e3f1b251abd1b639d363d79e01fc98019020f9a6f48c86b42fc",
}
CAP = {"general": 8, "enriched": 10}
FOCI = ["construction", "async", "syntax", "binding"]
MECHANISMS = (
    "stored",
    "returned",
    "class_factory",
    "factory",
    "registration",
    "async",
    "parser",
    "exception",
    "external",
    "companion",
    "receiver",
    "argument",
    "ordinary",
)


def population(pin):
    return "general" if pin["focus"] == "general" else "enriched"


def projects():
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require([p["focus"] for p in pins] == ["general"] * 48 + FOCI * 24, "Frame order drift")
    for field in ("repository", "tip", "github_id"):
        require(len({str(p[field]).casefold() for p in pins}) == len(pins), "Repeated pin")
    require(
        len({p["repository"].split("/")[-1].casefold() for p in pins}) == len(pins),
        "Repeated project",
    )
    for pin in pins:
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+", pin["repository"])
            and re.fullmatch("[a-f0-9]{40}", pin["tip"])
            and pin["test_files"] > 0
            and pin["license"] in {"MIT", "Apache-2.0", "BSD-3-Clause"},
            "Invalid pin",
        )
    for focus in ["general", *FOCI]:
        group = [p for p in pins if p["focus"] == focus]
        hashes = [
            hashlib.sha256(f"semantic-flow-v1/{p['github_id']}".encode()).digest() for p in group
        ]
        sizes = Counter(
            1 if p["test_files"] <= 3 else 2 if p["test_files"] <= 7 else 3 for p in group
        )
        quota = (20, 20, 8) if focus == "general" else (12, 8, 4)
        require(
            hashes == sorted(hashes) and tuple(sizes[i] for i in (1, 2, 3)) == quota,
            "Frame strata drift",
        )
    return pins


def previous():
    index = receiver_screen.previous()
    for rec in budget.read(receiver_screen.DATA, "search.json")["repositories"]:
        index.update(dict.fromkeys(history(rec), rec["repository"]))
    return index


def primary(mechanisms, group, counts):
    require(
        isinstance(mechanisms, list)
        and mechanisms
        and len(mechanisms) == len(set(mechanisms))
        and set(mechanisms).issubset(MECHANISMS)
        and ("ordinary" not in mechanisms or (group == "general" and len(mechanisms) == 1)),
        "Bad mechanism coverage",
    )
    for kind in MECHANISMS:
        if kind in mechanisms and (group == "general" or counts[kind] < 2):
            return kind
    raise ValueError("No remaining primary mechanism")


def check_chain(record):
    rows = record["pairs"]
    chain = history(record)
    require(
        len(rows) <= HISTORY
        and len(chain) == len(set(chain)) <= HISTORY + 1
        and all(re.fullmatch("[a-f0-9]{40}", rev) for rev in chain),
        "Invalid ancestry",
    )
    tree = None
    leads = 0
    for i, row in enumerate(rows):
        require(
            leads < LEADS
            and row["head"] == chain[i]
            and (tree is None or row["head_tree"] == tree)
            and all(re.fullmatch("[a-f0-9]{40}", row[k]) for k in ("base_tree", "head_tree")),
            "Discontinuous history",
        )
        tree = row["base_tree"]
        result = row["screen"]
        if isinstance(result, str):
            require(result in EXCLUSIONS and "review" not in row, "Bad screen exclusion")
        else:
            require(result["path"].endswith(".py") and target(result["path"]), "Bad lead")
            leads += 1
    stop = "lead_limit" if leads == LEADS else "history_limit" if len(rows) == HISTORY else "root"
    require(
        record["stop"] == stop and (len(chain) == len(rows) + 1 or stop == "lead_limit"),
        "History stop drift",
    )
    return chain


def side_history(directory, record):
    """Additional commits in the depth-41 bare fetch, including second parents."""
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    chain = history(record)
    ids = git(directory, "rev-list", "--max-count=10001", record["tip"]).decode().splitlines()
    require(len(ids) <= 10000 and set(chain) <= set(ids), "Unexpected mirror depth")
    return sorted(set(ids) - set(chain))


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Incomplete frame")
    prior = previous()
    known = {name.casefold() for name in prior.values()}
    histories = set()
    chosen = {}
    accepted = Counter()
    kinds = {group: Counter() for group in CAP}
    excluded = Counter()
    decisions = Counter()
    pairs = 0
    for pin, record in zip(pins, records, strict=True):
        require({key: record[key] for key in pin} == pin, "Repository or order drift")
        chain = check_chain(record)
        side = record["side_history"]
        require(
            side == sorted(set(side))
            and not set(chain).intersection(side)
            and all(re.fullmatch("[a-f0-9]{40}", rev) for rev in side),
            "Bad side ancestry",
        )
        revisions = set(chain).union(side)
        require(
            pin["repository"].casefold() not in known
            and prior.keys().isdisjoint(revisions)
            and histories.isdisjoint(revisions),
            "Repeated project or history",
        )
        histories.update(revisions)
        group = population(pin)
        represented = False
        for row in record["pairs"]:
            pairs += 1
            if isinstance(row["screen"], str):
                excluded[row["screen"]] += 1
                continue
            review = row["review"]
            require(review["reason"].strip(), "Missing review reason")
            decision = review["decision"]
            decisions[decision] += 1
            if represented or accepted[group] == CAP[group]:
                require(decision == "skipped" and "id" not in review, "Stop drift")
                continue
            if decision == "excluded":
                require("id" not in review, "Excluded case")
                continue
            require(decision == "eligible", "Premature cutoff")
            cid = review["id"]
            require(re.fullmatch("sem_[a-z0-9_]+", cid) and cid not in chosen, "Bad case ID")
            kind = primary(review["mechanisms"], group, kinds[group])
            require(review["kind"] == kind, "Primary mechanism drift")
            chosen[cid] = (pin, row)
            accepted[group] += 1
            kinds[group][kind] += 1
            represented = True
    require(ledger["selected"] == list(chosen), "Selection drift")
    summary = dict(
        projects=len(pins),
        overlapping_projects=0,
        first_parent_revisions=sum(len(rec["chain"]) for rec in records),
        all_revisions=len(histories),
        pairs=pairs,
        leads=decisions.total(),
        reviewed=decisions.total() - decisions["skipped"],
        decisions=dict(decisions),
        excluded=dict(excluded),
        eligible=len(chosen),
        populations=dict(accepted),
        unused={g: n - accepted[g] for g, n in CAP.items()},
        primary_by_population={g: dict(c) for g, c in kinds.items()},
        selected=list(chosen),
    )
    return chosen, summary


def check_case(cid, pin, row, case, annotation):
    review = row["review"]
    require(
        annotation["population"] == population(pin)
        and annotation["mechanisms"] == review["mechanisms"]
        and annotation["kind"] == review["kind"],
        "Population or mechanism drift",
    )
    delivery = annotation["delivery"]
    require(
        delivery in {"none", "direct_path", "test_helper", "pytest_fixture", "setup", "stream"}
        and (delivery != "none") == bool(review["fixtures"]),
        "Bad fixture delivery",
    )
    check_fixtures(case, review)
    if delivery != "none":
        require(
            all(
                item["bytes"] for items in case["supplemental"].values() for item in items.values()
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
            and len(case["discovery"][side]["discovered_ids"]) <= 48,
            "Incomplete receipt",
        )
    edits = [item for item in annotation["labels"].values() if item["direct_edit"]]
    require(
        all(item["label"] == "affected" for item in edits)
        and bool(edits) == ("companion" in annotation["mechanisms"]),
        "Direct edit drift",
    )
    raw = [
        {p: text.encode() for p, text in rev.files.items()} for rev in (request.base, request.head)
    ]
    require(screen(*raw) == row["screen"], "Mechanical screen drift")
    require(annotation["operation"]["bypasses"] is not None, "Missing bypass")
    return request, check_operation(case, annotation, dict(row["screen"], kind=review["kind"]))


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
        require(tuple(keys) not in operations, "Repeated operation")
        operations.add(tuple(keys))
        labels = {sid: item["label"] for sid, item in annotation["labels"].items()}
        counts.update(labels.values())
        edits += sum(item["direct_edit"] for item in annotation["labels"].values())
        cases.append((cid, request, labels))
        reviews[cid] = case["review_data"]
    summary.update(
        labels=dict(counts),
        direct_edits=edits,
        independent_review=data["independent_review"],
        coverage={k: sum(k in a["mechanisms"] for a in data["cases"].values()) for k in MECHANISMS},
        kinds={k: sum(k == a["kind"] for a in data["cases"].values()) for k in MECHANISMS},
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
    return checked()[3][case_id]


def verify():
    return checked()[2]


def replay_project(directory, record):
    # Replay the shared mechanical protocol before checking this study's decisions and data.
    require(side_history(directory, record) == record["side_history"], "Side history drift")
    raw = [{k: v for k, v in row.items() if k != "review"} for row in record["pairs"]]
    receiver_screen.replay_project(directory, dict(record, pairs=raw))
    for row in record["pairs"]:
        if cid := row.get("review", {}).get("id"):
            require(
                capture(directory, record, row, cid) == budget.read(DATA, cid + ".json"),
                "Mirror capture drift",
            )


def replay(mirrors):
    records = budget.read(DATA, "search.json")["repositories"]
    for i, record in enumerate(records, 1):
        replay_project(mirrors / f"b{i:02}.git", record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mirrors",
        type=Path,
        help="Directory containing depth-41 b01.git ... b144.git bare snapshots, one tip each",
    )
    args = parser.parse_args()
    result = verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
