"""Prospective screening must be invariant to file order and independent of prediction."""

from collections import Counter
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.prism_screen")


def test_search_rejects_short_panel_and_changed_prior(screen, monkeypatch):
    module = screen.sampling
    index = module.read(module.capture.DATA, "metadata.json")["earlier_inventory_sha256"]
    monkeypatch.setattr(module, "published_keys", set)
    monkeypatch.setattr(module, "terms", lambda i: [(str(i), "general", "query")])
    failure = dict(query="query", attempts=["timeout"] * 3, pins=[], excluded={})
    metadata = dict(
        earlier_inventory_sha256=index,
        earlier_matches=[],
        queries={"0": failure},
        panels=1,
        excluded={},
    )
    with pytest.raises(ValueError, match="stopping"):
        module.verify_metadata(metadata)
    metadata.update(
        panels=len(module.PERIODS), queries={str(i): failure for i in range(len(module.PERIODS))}
    )
    assert module.verify_metadata(metadata) == []
    with pytest.raises(ValueError, match="inventory"):
        module.verify_metadata(metadata | {"earlier_inventory_sha256": "0" * 64})
    metadata["queries"]["0"] = failure | {"attempts": ["timeout"]}
    with pytest.raises(ValueError, match="retrieval"):
        module.verify_metadata(metadata)


def test_identity_repeats_and_cohort_order(screen):
    module = screen.sampling

    def pin(i, group="general"):
        return dict(
            repository=f"owner/name{i}",
            tip=f"{i:040x}",
            github_id=i,
            license="MIT",
            test_files=2,
            branch="main",
            commits=30,
            size=121,
            focus=group,
        )

    rows = [
        pin(1),
        pin(1),
        pin(2),
        pin(4, "guards"),
        pin(3, "runner"),
        pin(5, "callable") | {"repository": "author/NAME2"},
        pin(6) | {"size": 241},
    ]
    blocked = {"slug:owner/name1"}
    for seq in (rows, list(reversed(rows))):
        pins, counts = module.select([{"pins": seq}], blocked)
        assert [p["github_id"] for p in pins] == [2, 3, 4]
        assert counts == {"prior": 2, "repeat_identity": 1, "disk": 1}
    assert screen.primary(["guard", "receiver"], "enriched", Counter()) == "receiver"
    assert screen.primary(["guard", "receiver"], "enriched", Counter(receiver=5)) == "guard"
    with pytest.raises(ValueError, match="mechanism"):
        screen.primary(["ordinary"], "enriched", Counter())


def test_detached_draft_cannot_silently_change_shared_labels(screen, monkeypatch):
    # Keeping both judgments equal leaves the disagreement list unchanged.
    # Digest fields alone do not bind an arbitrary in-memory row.
    sid = "test_flow.py::test_trace"
    judgment = dict(label="affected", rationale="Calls the edited helper.")
    first = dict(
        **screen.STATUS,
        blind_sha256=screen.BLIND,
        author=screen.AUTHOR,
        cases={"c": {"labels": {sid: judgment | {"direct_edit": False}}}},
    )
    other = dict(
        **screen.STATUS,
        blind_sha256=screen.BLIND,
        author=screen.SECOND,
        cases={"c": {sid: judgment}},
    )
    digests = {"annotations.json": "a" * 64, "second.json": "b" * 64}
    reconciled = dict(
        **screen.STATUS,
        blind_sha256=screen.BLIND,
        drafts=digests,
        disagreements={},
        decisions={},
    )
    monkeypatch.setattr(screen, "file_hash", lambda p: digests[p])
    monkeypatch.setattr(screen, "safe_file", lambda directory, name: name)
    monkeypatch.setattr(screen, "read", lambda directory, name: {"cases": {"c": "different"}})
    with pytest.raises(ValueError, match="Detached"):
        screen.verify_reviews(first, other, reconciled)


def test_exclusion_requires_actual_mechanical_or_review_reason(screen, monkeypatch):
    pin = dict(repository="owner/example", tip="a" * 40, focus="general")
    rec = pin | dict(
        attempts=["ok"],
        stop="root",
        chain=[pin["tip"], "b" * 40],
        side_history=[],
        overlap=False,
        pairs=[
            dict(
                head=pin["tip"],
                base="b" * 40,
                base_tree="c" * 40,
                head_tree="d" * 40,
                screen={"path": "pkg/main.py"},
                discoveries=[6, 2],
                review={"decision": "excluded", "reason": " "},
            )
        ],
    )
    monkeypatch.setattr(screen, "projects", lambda: [pin])
    monkeypatch.setattr(screen.sampling, "previous", set)
    monkeypatch.setattr(screen.horizon_capture, "older_receipts", lambda: (set(), set()))
    ledger = {"repositories": [rec], "selected": []}
    with pytest.raises(ValueError, match="Empty reason"):
        screen.check_search(ledger)
    rec["pairs"][0]["review"] = {"decision": "skipped", "reason": "Would rather skip."}
    with pytest.raises(ValueError, match="Invalid review stop"):
        screen.check_search(ledger)


def test_layout_reports_owned_bilateral_conflicts_and_rejects_missing_side(screen):
    row = dict(
        screen={"path": "src/tool.py"},
        discoveries=[4, 5],
        base="c" * 40,
        head="d" * 40,
        review={"decision": "excluded", "reason": "Duplicate module."},
    )
    ledger = {"repositories": [{"repository": "org/tools", "pairs": [row]}]}
    names = {
        "base": ["src/tool.py", "tests/test_tool.py", "tool/__init__.py"],
        "head": ["src/tool.py", "tests/test_tool.py"],
    }
    comparison = dict(base=row["base"], head=row["head"], repository="org/tools", files=names)
    output = screen.verify_layouts(ledger, [comparison])
    assert output["checked"] == output["collisions"] == 1
    assert output["details"] == [
        dict(
            repository="org/tools",
            base=row["base"],
            head=row["head"],
            discoveries=[4, 5],
            conflicts={"base": {"tool": ["src/tool.py", "tool/__init__.py"]}},
        )
    ]
    with pytest.raises(ValueError, match="preflight"):
        screen.verify_layouts(ledger, [])
    with pytest.raises(ValueError, match="preflight"):
        screen.verify_layouts(ledger, [comparison | {"base": row["head"]}])
    with pytest.raises(ValueError, match="preflight"):
        screen.verify_layouts(ledger, [comparison | {"files": {"head": names["head"]}}])
    row["review"]["decision"] = "eligible"
    with pytest.raises(ValueError, match="admitted"):
        screen.verify_layouts(ledger, [comparison])


def test_replay_uses_successor_archive_and_mirror_only(screen, monkeypatch, tmp_path):
    """The predecessor has the same row shape but its own sealed capture directory."""
    pair = dict(screen={"path": "app.py"}, discoveries=[3, 3], base="a", head="b")
    selection = dict(pair, review={"id": "prism_001"})
    record = dict(stop="root", repository="org/app", pairs=[selection])
    source = {"app.py": "", "tests/test_one.py": ""}
    fake_layout = [
        dict(
            repository="org/app",
            base="a",
            head="b",
            files={"base": sorted(source), "head": sorted(source)},
        )
    ]
    calls = []
    monkeypatch.setattr(screen, "ledger", lambda: {"repositories": [record]})
    monkeypatch.setattr(
        screen.predecessor, "replay_project", lambda directory, rec: calls.append(rec)
    )
    monkeypatch.setattr(
        screen.horizon_capture.package_screen.source_data, "source", lambda *_: source
    )
    monkeypatch.setattr(screen.predecessor, "capture", lambda *_: {"id": "prism_001"})
    monkeypatch.setattr(
        screen,
        "read",
        lambda directory, name: (
            fake_layout
            if name == "layout.json"
            else {"id": "prism_001"}
            if directory == screen.DATA
            else None
        ),
    )
    screen.replay(tmp_path)
    assert calls and "id" not in calls[0]["pairs"][0]["review"]
    assert record["pairs"][0]["review"]["id"] == "prism_001"
    monkeypatch.setattr(screen.predecessor, "capture", lambda *_: {"id": "other"})
    with pytest.raises(ValueError, match="Capture drift"):
        screen.replay(tmp_path)


def test_two_drafts_are_blind_and_cannot_be_altered_in_memory(screen):
    first, other, decisions = (
        screen.read(screen.DATA, path)
        for path in ("annotations.json", "second.json", "adjudication.json")
    )
    sets = screen.verify_reviews(first, other, decisions)
    assert all(len(panel) == 28 and sum(map(len, panel.values())) == 256 for panel in sets.values())
    assert sum(map(len, decisions["decisions"].values())) == 3
    pack = screen.blind_pack("prism_310")
    assert set(pack) == {"case", "tests", "operation", "blind_sha256"}
    assert all("label" not in test for test in pack["tests"].values())
    next(iter(other["cases"]["prism_310"].values()))["rationale"] = "revised"
    with pytest.raises(ValueError, match="Detached reviewer"):
        screen.verify_reviews(first, other, decisions)
