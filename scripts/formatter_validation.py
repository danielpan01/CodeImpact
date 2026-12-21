"""Check the source-only search and the two freezes without measuring recommendations."""

import argparse
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_initialization_impact as previous
from scripts import guarded_validation as history
from scripts import search_formatter_exports as search
from scripts import search_guarded_typing as pins
from scripts import search_package_alias as source
from scripts.evaluate_data_read_ties import pinned
from scripts.formatter_controls import examples
from scripts.search_formatter_exports import DATA

FREEZE = "5b5683892d5f3684d794af8d0779907631d6589fc10647957ae4dbf8286e7436"
VALIDATION = "8089eab8b40845c0b847f9e71da96a88e7a5f4f467acf0a821115cbc4a3abba9"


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
    original = budget.read(pins.DATA, "search.json")
    history.verify(original)
    require(ledger["cutoff"] == pins.CUTOFF and ledger["limit"] == pins.LIMIT, "Search scope drift")
    counts = Counter()
    leads = []
    for ref, record in zip(original["repositories"], ledger["repositories"], strict=True):
        require(
            all(ref[k] == record[k] for k in ("repository", "tip", "branch", "status")), "Pin drift"
        )
        for a, b in zip(ref["pairs"], record["pairs"], strict=True):
            require(all(a[k] == b[k] for k in ("base", "head")), "Pair drift")
            reason = b["screen"]
            if isinstance(reason, list) and reason:
                leads.append((ref["repository"], b["base"], b["head"]))
                reason = "lead"
            else:
                require(
                    isinstance(reason, str)
                    and reason
                    in {
                        "limits",
                        "no_edited_child",
                        "no_export_body_edit",
                        "no_unchanged_caller",
                        "review_limit",
                        "parse_error",
                    },
                    "Missing decision",
                )
            counts[reason] += 1
        if mirrors:
            name = ref["repository"].split("/")[-1] + ".git"
            directory = next(d / name for d in mirrors if (d / name).is_dir())
            require(
                list(search.pairs(directory, ref["pairs"])) == record["pairs"], "Bare replay drift"
            )
    require(
        counts == ledger["counts"] and ledger["unreviewed_leads"] == len(leads) - 1, "Counts drift"
    )
    (review,) = ledger["reviewed"]
    require(
        (review["repository"], review["base"], review["head"]) == leads[0]
        and review["decision"] == "eligible"
        and ledger["selected"] == [review["id"]],
        "Search stop drift",
    )
    return review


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
            and 2 <= len(info["discovered_ids"]) <= 80
            and budget.file_hash(DATA / "cachetools.LICENSE") == receipt["license"]["sha256"],
            "Source drift",
        )
    yield cid, "fresh", pair, records, case["review_data"]


def inputs(opts):
    # Projections only change Python. The original build records apply to all five views.
    build = budget.read(source.DATA, "humanize_private.json")["review_data"]
    require(build["base"]["pyproject.toml"] == build["head"]["pyproject.toml"], "Build drift")
    for row in previous.development(opts):
        metadata = (
            build
            if row[0]
            in {
                "humanize_private",
                "humanize_annotation",
                "humanize_companions",
                "init_guard",
                "init_companions",
            }
            else {}
        )
        yield *row, metadata
    for key, (pair, labels) in examples().items():
        yield "export-" + key, "authored", pair, previous.audit.source_records(pair, labels), {}
    yield from fresh(opts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, nargs="+", default=[])
    for cid, _, _, records, _ in fresh(settings(), **vars(parser.parse_args())):
        print(cid, len(records), "draft labels checked")
