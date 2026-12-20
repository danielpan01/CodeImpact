"""Validate the exhausted screen and the immutable review before replay."""

import argparse
from collections import Counter
from itertools import pairwise
from pathlib import Path

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_fixed_budget as budget
from scripts import search_guarded_typing as search
from scripts import search_package_alias as parent
from scripts.evaluate_data_read_ties import pinned
from scripts.guarded_controls import examples
from scripts.guarded_views import projections
from scripts.search_guarded_typing import DATA

FREEZE = "c1984914fcdd8d28026977f21c3f3afff3c3c841f16c2ad71349c182eccbd6df"
VALIDATION = "e07073aa479b609b4bea1ea3a5a0cba760bf43f5a29b3a5f69aecfc52dcb753a"


def settings():
    frozen = pinned(DATA, "freeze.json", FREEZE)
    validation = pinned(DATA, "validation-freeze.json", VALIDATION)
    for receipt in (frozen, validation):
        for path, sha in receipt["inputs"].items():
            require(
                budget.file_hash(budget.safe_file(budget.ROOT, path)) == sha, f"Input drift: {path}"
            )
    require(frozen["settings"] == parent.settings(), "Settings drift")
    return frozen["settings"]


def verify(ledger, mirrors=()):
    require(
        ledger["limit"] == search.LIMIT
        and ledger["cutoff"] == search.CUTOFF
        and not ledger["selected"]
        and not ledger["exclusions"],
        "Search scope drift",
    )
    counts = Counter()
    for (repo, branch, tip), run in zip(search.repositories(), ledger["repositories"], strict=True):
        rows = run["pairs"]
        require(
            (repo, branch, tip) == (run["repository"], run["branch"], run["tip"])
            and 0 < len(rows) <= search.LIMIT
            and run["status"] == ("budget" if len(rows) == search.LIMIT else "root")
            and all(a["base"] == b["head"] for a, b in pairwise(rows)),
            "History drift",
        )
        if mirrors:
            name = repo.split("/")[-1] + ".git"
            directory = next(d / name for d in mirrors if (d / name).is_dir())
            require(list(search.pairs(directory, tip)) == rows, "Bare history drift")
        for row in rows:
            require(
                isinstance(row["screen"], str)
                and row["screen"]
                in {
                    "limits",
                    "no_production_edit",
                    "not_postponed_on_both",
                    "no_guarded_import",
                    "no_matching_private_function",
                },
                "Unreviewed lead",
            )
            counts[row["screen"]] += 1
    require(counts == ledger["counts"] and sum(counts.values()) == 8136, "Count drift")
    return counts


def fresh(opts, mirrors=()):
    verify(budget.read(DATA, "search.json"), mirrors)
    review = budget.read(DATA, "labels.json")
    require(
        review["drafted_before_successor"] is True
        and review["independent_review"] == "pending"
        and not any(review[k] for k in ("transfer", "unreviewed", "removed"))
        and review["authored"] == {k: labels for k, (_, labels) in examples().items()},
        "Review drift",
    )
    require(
        review["derived"]
        == {
            q.label: dict(input_sha256=canonical_hash(q.model_dump(mode="json")), records=r)
            for q, r in projections(*parent.boundary(opts))
        },
        "Projection drift",
    )
    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, nargs="+", default=[])
    fresh(settings(), **vars(parser.parse_args()))
    print("No structural leads in the frozen window.")
