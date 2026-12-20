"""Validate the exhausted search and the one separate, in-limit boundary control."""

import argparse
import ast
from itertools import pairwise
from pathlib import Path

from codeimpact.models import Snapshot
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import search_postponed_imports as search
from scripts.evaluate_data_read_ties import pinned
from scripts.search_fixture_receivers import digest

DATA = budget.ROOT / "datasets/test-package-alias-v1"
FREEZE = "3dba4b598b781d83ae25351e29a43572a320673541e526df3fb889db38a801ab"
VALIDATION = "6970b1cae5bb71a3452e72b3a98102ea3ebff201abead38452c35e93443bcedf"


def settings():
    frozen = pinned(DATA, "freeze.json", FREEZE)
    reviewed = pinned(DATA, "validation-freeze.json", VALIDATION)
    for folder, receipt in [(budget.ROOT, frozen), (DATA, reviewed)]:
        for name, sha in receipt["inputs"].items():
            require(budget.file_hash(budget.safe_file(folder, name)) == sha, f"Input drift: {name}")
    return frozen["settings"]


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if line.startswith("| ") and "/" in line:
            _, repo, branch, tip, _ = map(str.strip, line.split("|"))
            yield repo, branch, tip


def check_exclusion(texts, count, lead, receipt):
    path, member = lead["target"].split("::")
    package = path.rsplit("/", 1)[0] + "/__init__.py"
    require(
        receipt
        == dict(
            tests=count,
            package=package,
            package_sha256=digest(texts[package].encode()),
            exported=False,
        )
        and member not in texts[package]
        and not any(
            a.name == "*"
            for n in ast.walk(ast.parse(texts[package]))
            if isinstance(n, ast.ImportFrom)
            for a in n.names
        ),
        "Exclusion drift",
    )


def verify_search(ledger, mirrors=None):
    require(
        not ledger["selected"]
        and ledger["cutoff"] == search.CUTOFF
        and ledger["limit"] == search.LIMIT,
        "Search scope drift",
    )
    excluded = ledger["manual_exclusions"]
    seen = set()
    controls = []
    for (repo, branch, tip), run in zip(repositories(), ledger["repositories"], strict=True):
        rows = run["pairs"]
        require(
            (repo, branch, tip) == (run["repository"], run["branch"], run["tip"])
            and 0 < len(rows) <= search.LIMIT
            and run["status"] == ("budget" if len(rows) == search.LIMIT else "root")
            and all(a["base"] == b["head"] for a, b in pairwise(rows)),
            "History drift",
        )
        if mirrors:
            directory = mirrors / (repo.split("/")[1] + ".git")
            require(list(search.pairs(directory, tip)) == rows, "Bare history drift")
        for row in rows:
            if not isinstance(row["screen"], list):
                continue
            require(row["head"] in excluded and len(row["screen"]) == 1, "Unreviewed lead")
            seen.add(row["head"])
            rejection = excluded[row["head"]]
            reasons = ["no explicit re-export"]
            if max(rejection[side]["tests"] for side in ("base", "head")) > 120:
                reasons.append("more than 120 tests")
            else:
                controls.append((repo, row, rejection))
            require(reasons == rejection["reasons"], "Exclusion reason drift")
            if mirrors:
                for side in ("base", "head"):
                    files = search.inventory(directory, row[side])[0]
                    blobs = search.objects(directory, [oid for oid, _ in files.values()])
                    texts = {p: b.decode() for p, (_, b) in zip(files, blobs, strict=True)}
                    inv = budget.source_inventory(
                        Snapshot(files=texts), policy=budget.CURRENT_POLICY
                    )
                    check_exclusion(
                        texts, len(inv["discovered_ids"]), row["screen"][0], rejection[side]
                    )
    require(len(seen) == 4 and seen == excluded.keys() and len(controls) == 1, "Lead scope drift")
    return controls[0]


def boundary(settings, mirrors=None):
    repo, row, exclusion = verify_search(budget.read(DATA, "search.json"), mirrors)
    review = budget.read(DATA, "labels.json")
    require(
        review["drafted_before_analysis"] is True
        and review["independent_review"] == "pending"
        and not any(review[k] for k in ("transfer", "unreviewed", "removed")),
        "Review drift",
    )
    case = budget.read(DATA, "humanize_private.json")
    records = review["cases"]["humanize_private"]
    q, trees = budget.validate_inputs(case, records, settings)
    require(
        q.label == "humanize_private"
        and case["repository"] == repo
        and trees == (None, None)
        and case["change_url"] == f"https://github.com/{repo}/commit/{row['head']}",
        "Control identity drift",
    )
    lead = row["screen"][0]
    path, name = lead["target"].split("::")
    signatures = []
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        inv = case["discovery"][side]
        require(
            receipt["commit"]["sha"] == row[side]
            and not inv["unparseable_files"]
            and not inv["outside_discovery"]
            and set(inv["discovered_ids"]) == records.keys()
            and receipt["license"]["text"].encode() == (DATA / "humanize.LICENSE").read_bytes(),
            "Control discovery, license or revision drift",
        )
        texts = getattr(q, side).files
        check_exclusion(texts, len(records), lead, exclusion[side])
        sig = search.definitions(ast.parse(texts[path]))[2][name]
        require(sig[2] == lead[side], "Helper span drift")
        signatures.append(sig)
    (a, x, _), (b, y, _) = signatures
    require(a != b and x == y, "Helper body drift")
    return q, records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path)
    q, records = boundary(settings(), **vars(parser.parse_args()))
    print("No eligible validation pairs. Separate control", q.label, len(records))
