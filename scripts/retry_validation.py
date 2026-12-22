"""Check the source-only search and the two freezes without measuring recommendations."""

import argparse
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_returned_wrappers as previous
from scripts.evaluate_data_read_ties import pinned
from scripts.retry_controls import examples

DATA = budget.ROOT / "datasets/retry-wrappers-v1"

FREEZE = "7ad485a0260f3e0c89a109de41698026e6410b2de63a6515c2ecd50b5ac7d1be"
VALIDATION = "1e6a9e155235f31d426ba68ae388bd3c108ba539501c6a894e692a2809898d82"


def settings():
    locked = pinned(DATA, "freeze.json", FREEZE)
    reviewed = pinned(DATA, "validation-freeze.json", VALIDATION)
    for lock in (locked, reviewed):
        for path, digest in lock["inputs"].items():
            require(
                budget.file_hash(budget.safe_file(budget.ROOT, path)) == digest, f"Drift: {path}"
            )
    require(
        locked["settings"] == previous.validation.settings()
        and locked["previous_sha256"] == previous.FIRST,
        "Reference drift",
    )
    return locked["settings"]


def verify(ledger, mirrors=()):
    source = budget.read(previous.DATA, "search.json")
    previous.validation.verify(source, mirrors)
    prior = len(source["reviewed"])
    leads = [
        (g["repository"], row["base"], row["head"])
        for g in source["repositories"]
        for row in g["pairs"]
        if isinstance(row["screen"], list)
    ][prior:]
    reviews = ledger["reviewed"]
    require(
        ledger["previous"] == "returned-wrappers-v1/search.json"
        and ledger["excluded_prior"] == prior
        and len(leads) == ledger["limit"] == 12
        and 0 < len(reviews) <= len(leads)
        and ledger["unreviewed_leads"] == len(leads) - len(reviews),
        "Search scope drift",
    )
    for index, review in enumerate(reviews):
        require(
            (review["repository"], review["base"], review["head"]) == leads[index]
            and review["decision"] == ("eligible" if index == len(reviews) - 1 else "excluded")
            and bool(review["reason"]),
            "Search stop drift",
        )
    require(ledger["selected"] == [reviews[-1]["id"]], "Selected pair drift")
    return reviews[-1]


def fresh(opts, mirrors=()):
    review = verify(budget.read(DATA, "search.json"), mirrors)
    labels = budget.read(DATA, "labels.json")
    cid = review["id"]
    require(
        labels["drafted_before_successor"] is True
        and labels["independent_review"] == "pending"
        and not labels["unreviewed"]
        and not labels["removed"]
        and set(labels["fresh"]) == {cid}
        and labels["authored"] == {k: v for k, (_, v) in examples().items()},
        "Draft drift",
    )
    case = budget.read(DATA, cid + ".json")
    records = labels["fresh"][cid]
    pair, trees = budget.validate_inputs(case, records, opts)
    require(
        trees == (None, None)
        and pair.label == cid
        and case["repository"] == review["repository"]
        and case["change_url"]
        == f"https://github.com/{review['repository']}/commit/{review['head']}",
        "Case drift",
    )
    for side in ("base", "head"):
        info = case["discovery"][side]
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == review[side]
            and not info["unparseable_files"]
            and 2 <= len(info["discovered_ids"]) <= 100
            and budget.file_hash(DATA / "backoff.LICENSE") == receipt["license"]["sha256"],
            "Source drift",
        )
    yield cid, "fresh", pair, records, case["review_data"]


def inputs(opts):
    for cid, population, pair, records, metadata in previous.validation.inputs(opts):
        yield cid, "regression" if population == "fresh" else population, pair, records, metadata
    for key, (pair, labels) in examples().items():
        yield "retry-" + key, "authored", pair, previous.audit.source_records(pair, labels), {}
    yield from fresh(opts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, nargs="+", default=[])
    for cid, _, _, records, _ in fresh(settings(), **vars(parser.parse_args())):
        print(cid, len(records), "draft labels checked")
