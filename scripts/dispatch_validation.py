"""Check the source-only search and the two freezes without measuring recommendations."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_retry_cells as previous
from scripts import search_async_dispatch as search
from scripts.dispatch_controls import examples
from scripts.evaluate_data_read_ties import pinned
from scripts.search_async_dispatch import DATA

FREEZE = "ac43170cc40c72cd4d8116ae592744dc6281fcae3eb6e9b5252a2b41e61a7f76"
VALIDATION = "44009efb110745adc993be27c863926d2f2246d26da9819d71dcc945fa8767a3"
REVIEWED_CLIENT = "b0c5a02de195a54cc1976bdf9a60226ab6b6bbbfb15db0a63e23c7c7e1366962"


def settings():
    locked = pinned(DATA, "freeze.json", FREEZE)
    reviewed = pinned(DATA, "validation-freeze.json", VALIDATION)
    for lock in (locked, reviewed):
        for path, digest in lock["inputs"].items():
            source = budget.safe_file(budget.ROOT, path)
            current = budget.file_hash(source)
            if path == "scripts/dispatch_calls.py":
                # Only the fixture driver proves the imports for every accepted raises block.
                # Pin the post-review guard and verify the exact original source without it.
                require(current == REVIEWED_CLIENT, "Client guard drift")
                original = source.read_bytes().replace(
                    b'        require(driver == "run_coro")\n', b"", 1
                )
                current = hashlib.sha256(original).hexdigest()
            require(current == digest, f"Drift: {path}")
    require(
        locked["settings"] == previous.validation.settings()
        and locked["previous_sha256"] == previous.FIRST,
        "Reference drift",
    )
    return locked["settings"]


def verify(ledger, mirrors=()):
    require(ledger["limit"] == search.LIMIT, "Search scope drift")
    counts = Counter()
    leads = []
    unique = set()
    for ref, record in zip(search.repositories(), ledger["repositories"], strict=True):
        require(
            record["repository"] == ref and record["branch"] and len(record["tip"]) == 40,
            "Pin drift",
        )
        repo, tip = ref, record["tip"]
        expected = tip
        require(len(record["pairs"]) <= search.LIMIT, "Pair limit")
        for pair in record["pairs"]:
            require(expected == pair["head"], "Pair order drift")
            unique.add((pair["base"], pair["head"]))
            expected = pair["base"]
            reason = pair["screen"]
            if isinstance(reason, list) and reason:
                leads.append((repo, pair["base"], pair["head"]))
                reason = "lead"
            else:
                require(
                    isinstance(reason, str)
                    and reason
                    in {
                        "limits",
                        "no_changed_source",
                        "no_async_edit",
                        "insufficient_unchanged",
                        "review_size",
                        "parse_error",
                    },
                    "Missing decision",
                )
            counts[reason] += 1
        if mirrors:
            name = repo.split("/")[-1] + ".git"
            directory = next(d / name for d in mirrors if (d / name).is_dir())
            require(list(search.pairs(directory, tip)) == record["pairs"], "Bare replay drift")
    reviews = ledger["reviewed"]
    require(
        counts == ledger["counts"]
        and len(unique) == ledger["unique_pairs"]
        and 0 < len(reviews) <= min(search.REVIEWS, len(leads))
        and ledger["unreviewed_leads"] == len(leads) - len(reviews),
        "Counts drift",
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
            and budget.file_hash(DATA / "aioretry.LICENSE") == receipt["license"]["sha256"],
            "Source drift",
        )
    files = [{p: t.encode() for p, t in snap.files.items()} for snap in (pair.base, pair.head)]
    require(
        isinstance(search.screen(*files), list)
        and {"policy_call", "bypass"}
        <= {v["stage"] for v in records.values() if not v["direct_edit"]},
        "Missing caller or bypass",
    )
    yield cid, "fresh", pair, records, case["review_data"]


def inputs(opts):
    for cid, population, pair, records, metadata in previous.validation.inputs(opts):
        yield cid, "regression" if population == "fresh" else population, pair, records, metadata
    for key, (pair, labels) in examples().items():
        yield "dispatch-" + key, "authored", pair, previous.audit.source_records(pair, labels), {}
    yield from fresh(opts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, nargs="+", default=[])
    for cid, _, _, records, _ in fresh(settings(), **vars(parser.parse_args())):
        print(cid, len(records), "draft labels checked")
