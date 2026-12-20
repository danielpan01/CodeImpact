"""Check the frozen source sample, optionally against local bare Git objects."""

import ast
from itertools import islice, pairwise
from pathlib import Path

from codeimpact.models import Snapshot
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import search_postponed_imports as search
from scripts.evaluate_data_read_ties import pinned
from scripts.search_postponed_imports import DATA

FREEZE = "8cde1ad0165b04af907ae472c18b62baa2d350bbeaafe1f566b41daca1fd4efe"
HOLDOUT = "b622a9822e42497605f7f34c954bcf42fc66edfe894a9d4e98b04cd90981f067"


def settings():
    frozen = pinned(DATA, "freeze.json", FREEZE)
    holdout = pinned(DATA, "holdout-freeze.json", HOLDOUT)
    for root, receipt in ((budget.ROOT, frozen), (DATA, holdout)):
        for name, digest in receipt["inputs"].items():
            require(
                budget.file_hash(budget.safe_file(root, name)) == digest, f"Input drift: {name}"
            )
    return frozen["settings"]


def selection(ledger, mirrors=None):
    require(
        ledger["cutoff"] == search.CUTOFF and ledger["limit"] == search.LIMIT, "Search budget drift"
    )
    rejected = ledger["manual_exclusions"]
    seen = set()
    selected = []
    for (repo, branch, tip), run in zip(search.repositories(), ledger["repositories"], strict=True):
        rows = run["pairs"]
        require(
            (repo, branch, tip) == (run["repository"], run["branch"], run["tip"])
            and 0 < len(rows) <= run["batched_pairs"] <= search.LIMIT
            and all(a["base"] == b["head"] for a, b in pairwise(rows)),
            "History drift",
        )
        stop = "budget" if len(rows) == search.LIMIT else "root"
        if mirrors:
            directory = mirrors / (repo.split("/")[1] + ".git")
            stream = search.pairs(directory, tip)
            actual = (
                list(islice(stream, len(rows)))
                if run["status"] == "repository cap"
                else list(stream)
            )
            require(actual == rows, "Bare history or screen drift")
        for i, row in enumerate(rows, 1):
            if not isinstance(row["screen"], list):
                continue
            key = row["head"]
            if key in rejected:
                counts = rejected[key]["counts"]
                require(
                    len(counts) == 2 and min(counts) > 80 and rejected[key]["reason"],
                    "Missing exclusion rationale",
                )
                if mirrors:
                    for side, count in zip(("base", "head"), counts, strict=True):
                        files = search.inventory(directory, row[side])[0]
                        blobs = search.objects(directory, [oid for oid, _ in files.values()])
                        raw = {p: b.decode() for p, (_, b) in zip(files, blobs, strict=True)}
                        snap = Snapshot(files=raw)
                        inv = budget.source_inventory(snap, policy=budget.CURRENT_POLICY)
                        require(len(inv["discovered_ids"]) == count, "Excluded population drift")
                seen.add(key)
            else:
                require(i == len(rows) and key in ledger["selected"], "Unreviewed lead")
                stop = "repository cap"
                selected.append((repo, row))
        require(
            run["status"] == stop
            and (stop == "repository cap" or len(rows) == run["batched_pairs"]),
            "Search stop drift",
        )
    require(
        seen == rejected.keys() and len(selected) == len(ledger["selected"]) == 1,
        "Holdout selection drift",
    )
    return selected[0]


def check_sites(snapshot, review, side, lead):
    trees = {p: ast.parse(t) for p, t in snapshot.files.items()}
    package = trees["src/tomli/__init__.py"]
    tests = trees["tests/__init__.py"]
    child, name = lead["target"].split("::")
    stmt = next(n for n in package.body if isinstance(n, ast.ImportFrom))
    require(
        stmt.level == 1 and stmt.module == "_parser" and all(not a.asname for a in stmt.names),
        "Expected direct re-exports",
    )
    alias = next(n for n in tests.body if isinstance(n, ast.Import))
    require([(a.name, a.asname) for a in alias.names] == [("tomli", "tomllib")], "Test alias drift")
    for sid, record in review["records"].items():
        path = sid.split("::")[0]
        site = record["sites"][side]
        start, end = record["spans"][side]
        calls = sorted(
            n.lineno
            for n in ast.walk(trees[path])
            if isinstance(n, ast.Call)
            and start <= n.lineno <= end
            and ast.unparse(n.func) == "tomllib." + record["member"]
        )
        require(
            site["calls"]
            and site["calls"] == calls
            and record["member"] in {a.name for a in stmt.names}
            and site["alias"] == alias.lineno
            and site["package_export"] == stmt.lineno
            and any(
                isinstance(n, ast.ImportFrom)
                and n.lineno == site["test_import"]
                and n.level == 1
                and n.module is None
                and any(a.name == "tomllib" and not a.asname for a in n.names)
                for n in trees[path].body
            ),
            "Caller trace drift",
        )
    facts = search.definitions(trees[child])
    require(facts and facts[2][name][2] == lead[side], "Target drift")
    return facts[2][name][:2]


def fresh(opts, mirrors=None):
    ledger = budget.read(DATA, "search.json")
    repo, row = selection(ledger, mirrors)
    cid = ledger["selected"][row["head"]]
    case = budget.read(DATA, cid + ".json")
    review = budget.read(DATA, "labels.json")
    (lead,) = row["screen"]
    require(
        cid == case["id"] == review["id"]
        and case["repository"] == repo
        and case["change_url"] == f"https://github.com/{repo}/commit/{row['head']}"
        and review["drafted_before_analysis"] is True
        and review["independent_review"] == "pending"
        and review["target"] == lead["target"]
        and review["caller"] == min(review["records"])
        and not review["unreviewed"]
        and not review["removed"],
        "Review drift",
    )
    pair, trees = budget.validate_inputs(case, review["records"], opts)
    require(trees == (None, None), "Unexpected import data")
    sides = []
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        discovery = case["discovery"][side]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["license"]["text"].encode() == (DATA / "tomli.LICENSE").read_bytes()
            and not discovery["unparseable_files"]
            and set(discovery["discovered_ids"]) == review["records"].keys()
            and 1 <= len(review["records"]) <= 80,
            "Snapshot drift",
        )
        sides.append(check_sites(getattr(pair, side), review, side, lead))
    require(sides[0][0] != sides[1][0] and sides[0][1] == sides[1][1], "Executable change in load")
    return pair, review["records"]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path)
    q, records = fresh(settings(), **vars(parser.parse_args()))
    print(q.label, len(records), "reviewed definitions")
