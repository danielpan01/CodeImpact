"""Adversarial checks for the inert, prediction-blind source screen."""

import hashlib

import pytest


@pytest.fixture(autouse=True)
def modules(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def sampling():
    from scripts import meridian_screen_capture

    return meridian_screen_capture


def metadata_pin(index, theme="general", **extra):
    pin = dict(
        repository=f"group/project{index}",
        tip=f"{index:040x}",
        github_id=index,
        license="MIT",
        branch="main",
        test_files=1,
        commits=30,
        size=50,
        focus=theme,
    )
    return pin | extra


def test_screen_excludes_seen_and_ambiguous_identities_before_transport(sampling):
    pins = [
        metadata_pin(1),
        metadata_pin(2, repository="Other/Project1"),
        metadata_pin(3, tip=f"{1:040x}"),
        metadata_pin(4, license="Apache-2.0"),
        metadata_pin(5, size=361),
        metadata_pin(6),
        metadata_pin(6),
        metadata_pin(6, "runner"),
    ]
    frame, excluded = sampling.select([dict(pins=pins)], sampling.capture.pin_keys(pins[0]))
    assert frame == [metadata_pin(6)]
    assert excluded == dict(prior=3, license=1, disk=1, repeat_hit=1, repeat_identity=1)


def test_order_is_independent_of_transport_completion(sampling):
    pins = [metadata_pin(i) for i in range(1, 10)]
    expected = sorted(
        pins, key=lambda p: hashlib.sha256(f"meridian-v1/{p['github_id']}".encode()).digest()
    )
    entries = [
        dict(pins=pins[::-1]),
        dict(pins=[metadata_pin(11, "guards"), metadata_pin(10, "runner")]),
    ]
    assert sampling.select(entries, set())[0] == expected + [
        metadata_pin(10, "runner"),
        metadata_pin(11, "guards"),
    ]
    with pytest.raises(ValueError):
        sampling.select([dict(pins=[metadata_pin(1, repository="../unsafe")])], set())


def test_enrichment_order_caps_and_ordinary_controls():
    from collections import Counter

    from scripts import meridian_screen as screen

    assert screen.primary(["guard", "receiver", "fixture"], "enriched", Counter()) == "fixture"
    assert screen.primary(["receiver", "fixture"], "enriched", Counter(fixture=4)) == "receiver"
    with pytest.raises(ValueError, match="capacity"):
        screen.primary(["guard", "companion"], "enriched", Counter(guard=4))
    with pytest.raises(ValueError, match="mechanism"):
        screen.primary(["ordinary"], "enriched", Counter())
    assert screen.primary(["ordinary", "companion"], "general", Counter()) == "ordinary"


def test_dual_layout_checks_refuse_either_collision():
    from scripts import meridian_screen as screen

    row = dict(
        screen={"path": "core.py"},
        discoveries=[3, 4],
        base="a",
        head="b",
        review={"decision": "excluded"},
    )
    ledger = dict(repositories=[dict(repository="new/name", pairs=[row])])
    for side in ("base", "head"):
        files = dict(base=["core.py"], head=["core.py"])
        files[side].append("src/core.py")
        receipts = [dict(repository="new/name", base="a", head="b", files=files)]
        assert screen.verify_layouts(ledger, receipts)["collisions"] == 1
        row["review"]["decision"] = "eligible"
        with pytest.raises(ValueError, match="admitted"):
            screen.verify_layouts(ledger, receipts)
        row["review"]["decision"] = "excluded"


def test_review_limit_keeps_blind_pack_free_of_draft_answers():
    from scripts import meridian_screen as screen

    cases = screen.blind_cases()
    worksheet = screen.worksheet(human=True)
    assert worksheet["author"] == ""
    assert set(worksheet["cases"]) == set(cases)
    for cid in cases:
        pack = screen.blind_pack(cid)
        assert set(pack) == {"case", "operation", "tests", "blind_sha256"}
        assert set(pack["operation"]) == {"base", "head"}
        assert 2 <= len(pack["tests"]) <= screen.REVIEW_LIMIT
        assert all(set(info) == {"spans", "direct_edit"} for info in pack["tests"].values())
        assert worksheet["cases"][cid] == {k: dict(label="", rationale="") for k in pack["tests"]}
    with pytest.raises(ValueError, match="Unknown case"):
        screen.blind_pack("../annotations")


def test_metadata_verification_rejects_short_or_tampered_search(sampling, monkeypatch):
    monkeypatch.setattr(sampling, "terms", lambda index: [(str(index), "general", "search")])
    monkeypatch.setattr(sampling, "published_keys", set)
    index = sampling.read(sampling.capture.DATA, "metadata.json")["earlier_inventory_sha256"]
    failed = dict(query="search", attempts=["timeout"] * 3, pins=[], excluded={})
    metadata = dict(
        earlier_inventory_sha256=index,
        earlier_matches=[],
        queries={"0": failed},
        panels=1,
        excluded={},
    )
    with pytest.raises(ValueError, match="stopping"):
        sampling.verify_metadata(metadata)
    metadata.update(
        queries={str(i): failed for i in range(len(sampling.PERIODS))}, panels=len(sampling.PERIODS)
    )
    assert sampling.verify_metadata(metadata) == []
    with pytest.raises(ValueError, match="inventory"):
        sampling.verify_metadata(metadata | {"earlier_inventory_sha256": "x"})
    with pytest.raises(ValueError, match="intersection"):
        sampling.verify_metadata(metadata | {"earlier_matches": ["tip:" + "a" * 40]})


def test_drafts_and_disagreements_are_bound_to_source_seal():
    from scripts import meridian_screen as screen

    first, second, reconciled = [
        screen.read(screen.DATA, f"{name}.json")
        for name in ("annotations", "second", "adjudication")
    ]
    labels = screen.verify_reviews(first, second, reconciled)
    assert labels.keys() == {"first", "second", "adjudicated"}
    cid = next(iter(first["cases"]))
    sid = next(iter(first["cases"][cid]["labels"]))
    assert cid in labels["second"] and sid in labels["second"][cid]
    with pytest.raises(ValueError):
        screen.verify_reviews(
            first, second, reconciled | {"disagreements": {cid: {sid: ["affected", "uncertain"]}}}
        )
    second["cases"][cid][sid]["rationale"] = "replaced draft"
    with pytest.raises(ValueError, match="Detached"):
        screen.verify_reviews(first, second, reconciled)


def test_private_receipts_rebuild_admitted_pairs_and_bind_every_slot(tmp_path, monkeypatch):
    import json

    from scripts import meridian_screen as screen

    data = tmp_path / "published"
    data.mkdir()
    private = tmp_path / "private"
    private.mkdir()
    pin = metadata_pin(1)
    cid = "meridian_001"
    source = {"base": {"core.py": "a"}, "head": {"core.py": "b"}}
    case = {"inputs": {side: {"files": texts} for side, texts in source.items()}}
    pair = dict(screen={"path": "core.py"}, discoveries=[3, 4], base="a", head="b")
    skipped = dict(screen="no_module_edit")
    raw = dict(**pin, attempts=["ok"], stop="root", pairs=[skipped, pair])
    full = raw | {"overlap": False, "pairs": [skipped, pair | {"review": {"id": cid}}]}
    layouts = [
        dict(
            repository=pin["repository"], base="a", head="b", files={s: ["core.py"] for s in source}
        )
    ]

    def put(root, path, value):
        (root / path).write_text(json.dumps(value))

    put(data, "layout.json", layouts)
    put(data, cid + ".json", case)
    put(private, "p001.ledger", raw)
    put(private, "p001.attempts", dict(pin=pin, attempts=["ok"]))
    put(private, "p001.1.review", source)
    git = private / "p001.git"
    git.mkdir()
    monkeypatch.setattr(screen, "DATA", data)
    monkeypatch.setattr(screen, "sealed_files", lambda: {})
    monkeypatch.setattr(screen, "projects", lambda: [pin])
    monkeypatch.setattr(screen, "ledger", lambda: {"repositories": [full], "selected": [cid]})

    def capture(store, rec, row, case_id):
        assert (store, rec, row, case_id) == (git, full, full["pairs"][1], cid)
        return case

    monkeypatch.setattr(screen.predecessor, "capture", capture)
    assert screen.receipts(private) == {"ledgers": 1, "layouts": 1, "captures": 1}

    put(private, "p001.ledger", raw | {"pairs": [pair]})
    with pytest.raises(ValueError, match="ledger"):
        screen.receipts(private)
    put(private, "p001.ledger", raw)
    put(private, "p001.1.review", source | {"base": {"core.py": "changed"}})
    with pytest.raises(ValueError, match="source"):
        screen.receipts(private)
    put(private, "p001.1.review", source)
    put(data, cid + ".json", case | {"forged": True})
    with pytest.raises(ValueError, match="Capture"):
        screen.receipts(private)
    git.rename(private / "target.git")
    git.symlink_to(private / "target.git", target_is_directory=True)
    with pytest.raises(ValueError, match="store"):
        screen.receipts(private)
