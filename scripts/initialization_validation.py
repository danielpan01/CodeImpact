"""Check the initialization screen, previous Git window and source review offline."""

import argparse
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_fixed_budget as budget
from scripts import guarded_validation as prior
from scripts import search_guarded_typing as history
from scripts import search_initialization as search
from scripts import search_package_alias as humanize
from scripts.evaluate_data_read_ties import pinned
from scripts.initialization_controls import examples, projections
from scripts.search_initialization import DATA

FREEZE = "a98a528ec41eab592134880a666004b32f37476498adb209667e76f8226ff223"
VALIDATION = "a3b1b76ece0b55483ce3e1e6aece0a7a1764b456a284ec5cdea47ec282d98146"


def settings():
    locked = pinned(DATA, "freeze.json", FREEZE)
    reviewed = pinned(DATA, "validation-freeze.json", VALIDATION)
    for lock in (locked, reviewed):
        for path, digest in lock["inputs"].items():
            require(
                budget.file_hash(budget.safe_file(budget.ROOT, path)) == digest,
                f"Input drift: {path}",
            )
    require(locked["settings"] == prior.settings(), "Settings drift")
    return locked["settings"]


def verify(ledger, mirrors=()):
    original = budget.read(history.DATA, "search.json")
    prior.verify(original)
    require(
        ledger["cutoff"] == history.CUTOFF
        and ledger["limit"] == history.LIMIT
        and ledger["selected"] == ledger["reviewed"] == [],
        "Search scope drift",
    )
    counts = Counter()
    for a, b in zip(original["repositories"], ledger["repositories"], strict=True):
        require(all(a[k] == b[k] for k in ("repository", "branch", "tip", "status")), "Pin drift")
        for previous, row in zip(a["pairs"], b["pairs"], strict=True):
            require(
                previous["base"] == row["base"] and previous["head"] == row["head"], "Window drift"
            )
            require(
                isinstance(row["screen"], str)
                and row["screen"]
                in {
                    "not_single_production_edit",
                    "not_single_statement",
                    "no_reader",
                    "parse_error",
                    "limits",
                    "other_statement",
                    "no_inactive_imports",
                },
                "Unreviewed lead",
            )
            counts[row["screen"]] += 1
        if mirrors:
            name = a["repository"].split("/")[-1] + ".git"
            directory = next(d / name for d in mirrors if (d / name).is_dir())
            require(list(search.pairs(directory, a["pairs"])) == b["pairs"], "Bare history drift")
    require(counts == ledger["counts"], "Exclusion count drift")
    return counts


def fresh(opts, mirrors=()):
    verify(budget.read(DATA, "search.json"), mirrors)
    labels = budget.read(DATA, "labels.json")
    require(
        labels["independent_review"] == "pending"
        and labels["drafted_before_successor"] is True
        and labels["authored"] == {k: r for k, (_, r) in examples().items()}
        and not any(labels[k] for k in ("transfer", "removed", "unreviewed")),
        "Draft label drift",
    )
    require(
        labels["derived"]
        == {
            q.label: dict(input_sha256=canonical_hash(q.model_dump(mode="json")), records=records)
            for q, records in projections(*humanize.boundary(opts))
        },
        "Projected pair drift",
    )
    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, nargs="+", default=[])
    fresh(settings(), **vars(parser.parse_args()))
    print("All 8,136 decisions verified. No eligible new pair.")
