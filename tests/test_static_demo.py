"""The walkthrough publishes only three reproducible production reports."""

import json
from pathlib import Path

import pytest


@pytest.fixture
def static_demo(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import static_demo

    return static_demo


def read(path):
    return json.loads(path.read_bytes())


def test_recorded_cases(tmp_path, static_demo):
    static_demo.generate(tmp_path)
    assert {p.name for p in tmp_path.iterdir()} == {
        "checkout.json",
        "feed.json",
        "lookup.json",
        "NOTICE.txt",
    }
    checkout = read(tmp_path / "checkout.json")
    assert checkout["recommendations"][2]["evidence_path"] == [
        "tests/test_api.py::test_create_order",
        "shop/api.py::create_order",
        "shop/cart.py::checkout",
        "shop/pricing.py::discount",
    ]
    assert not any("test_health" in r["symbol"] for r in checkout["recommendations"])
    feed = read(tmp_path / "feed.json")
    added, unchanged = feed["recommendations"][:2]
    assert added["symbol"] == "tests/test_utils.py::UtilsTest.test_entry_without_link"
    assert added["path_revision"] == "after" and added["distance"] == 0
    assert unchanged["symbol"] not in feed["changed"]
    assert unchanged["evidence_path"] == [
        "tests/test_utils.py::UtilsTest.test_filter_categories",
        "rssfilter/utils.py::filter_feed",
    ]
    assert unchanged["path_revision"] == "both"
    assert {f["path"] for f in feed["source_files"]} == {
        "rssfilter/utils.py",
        "tests/test_utils.py",
    }
    assert "Copyright (c) Loopwerk" in (tmp_path / "NOTICE.txt").read_text()
    lookup = read(tmp_path / "lookup.json")
    assert [n["id"] for n in lookup["nodes"] if n["kind"] == "test"] == [
        "tests/test_rates.py::test_standard_rate"
    ]
    assert lookup["recommendations"] == [] and "rates.py::standard" in lookup["changed"]
    assert "Unresolved call rate: tests/test_rates.py:5" in lookup["warnings"]
    static_demo.verify(tmp_path)


def test_reject_unapproved_capture(tmp_path, static_demo):
    record = read(static_demo.CAPTURE)
    record["inputs"]["head"]["files"]["tests/test_utils.py"] += "# replaced\n"
    path = tmp_path / "capture.json"
    path.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="capture"):
        static_demo.feed_input(path)


def test_replay_rejects_changed_evidence_extra_files_and_missing_notice(tmp_path, static_demo):
    static_demo.generate(tmp_path)
    path = tmp_path / "checkout.json"
    report = read(path)
    edge = report["recommendations"][0]["evidence_edges"]
    edge[0] = "forged"
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="checkout"):
        static_demo.verify(tmp_path)
    static_demo.generate(tmp_path)
    (tmp_path / "NOTICE.txt").write_text("MIT")
    with pytest.raises(ValueError, match="notice"):
        static_demo.verify(tmp_path)
    (tmp_path / "private.json").write_text("{}")
    with pytest.raises(ValueError, match="Unexpected"):
        static_demo.verify(tmp_path)


@pytest.mark.parametrize("clock", [-1, True, None])
def test_invalid_elapsed_time_is_not_ignored(tmp_path, static_demo, clock):
    static_demo.generate(tmp_path)
    path = tmp_path / "checkout.json"
    report = read(path)
    report["stats"]["elapsed_ms"] = clock
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="elapsed time"):
        static_demo.verify(tmp_path)
