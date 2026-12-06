"""Source-only controls for a fixture-first search with a potentially empty denominator."""

import ast
import hashlib
import json
import re
from importlib import import_module
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/fixture-receiver-validation"


@pytest.fixture
def search(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.search_fixture_receivers")


def test_direct_and_aliased_fixtures_are_distinct_from_other_receivers(search):
    tree = ast.parse(
        "from functools import cached_property as lazy\n"
        "from pytest import fixture as setup\n"
        "class Jar:\n @lazy\n def shade(self): return 1\n"
        "@setup(name='ink')\ndef supply(jar):\n"
        " local = jar\n outside.shade\n local.shade\n jar.shade = 3\n"
    )
    assert set(search.getters(tree)) == {("Jar", "shade")}
    fn = tree.body[-1]
    assert search.decorated(fn, search.decorator_names(tree, search.FIXTURES))
    assert [(ast.unparse(n), supplied) for n, supplied in search.receiver_reads(fn)] == [
        ("outside.shade", False),
        ("local.shade", True),
    ]


def test_history_compares_with_actual_first_parent_and_excludes_docstrings(search, monkeypatch):
    def source(value, doc):
        text = f"class Jar:\n @cached_property\n def shade(self):\n  {doc!r}\n  return {value}\n"
        return text.encode()

    data = {
        "merge": source(2, "new"),
        "first": source(1, "old"),
        "second": source(2, "old"),
        "earlier": source(1, "previous"),
    }

    def read_git(_repo, *args):
        if args[0] == "log":
            return b"merge\nfirst\n"
        assert args[:3] == ("rev-list", "--parents", "-1")
        return {"merge": b"merge first second", "first": b"first earlier"}[args[3]]

    def read_objects(_repo, refs):
        return [(rev, data[rev]) for rev, _ in (r.split(":") for r in refs)]

    monkeypatch.setattr(search, "git", read_git)
    monkeypatch.setattr(search, "objects", read_objects)
    row = search.history("objects-only", "merge", "tints.py", "Jar", "shade")
    assert row["file_commits"] == 2
    assert [(e["base"], e["head"]) for e in row["edits"]] == [("first", "merge")]


def test_corrupt_blob_rejected_and_absence_explicit(search, monkeypatch):
    monkeypatch.setattr(search, "git", lambda *a, **k: b"parent:missing.py missing\n")
    assert search.objects("repo", ["parent:missing.py"]) == [(None, None)]
    monkeypatch.setattr(search, "git", lambda *a, **k: b"0" * 40 + b" blob 1\nx\n")
    with pytest.raises(ValueError, match="Invalid Git blob"):
        search.objects("repo", ["0" * 40])


def test_unreadable_blobs_cannot_supply_fixture_evidence(search):
    assert all(
        search.parse(blob) is None
        for blob in (
            None,
            b"def broken(",
            b"\xff",
            b"x" * (search.MAX_FILE_BYTES + 1),
        )
    )


def test_empty_search_preserves_order_and_real_denominator():
    ledger = json.loads((DATA / "search.json").read_bytes())
    protocol = (DATA / "PROTOCOL.md").read_bytes()
    assert hashlib.sha256(protocol).hexdigest() == ledger["protocol_sha256"]
    order = re.findall(r"^\d+\. ([-\w]+/[-\w]+)$", protocol.decode(), re.M)
    assert [r["requested_repository"] for r in ledger["repositories"]] == order
    assert len(set(order)) == 16
    trees = [t for r in ledger["repositories"] for t in r["cutoffs"]]
    assert len(trees) == 32 and all(len(t["commit"]) == len(t["tree"]) == 40 for t in trees)
    assert sum(t["receiver_sites"] for t in trees) == 0
    assert sum(t["matched_sites"] for t in trees) == 1
    assert all(t["licenses"] and t["disposition"] for t in trees)
    assert ledger["selected_cases"] == [] and ledger["fresh_comparison"] is None
