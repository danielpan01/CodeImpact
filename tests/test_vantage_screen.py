"""Offline checks for the Vantage sampling plan, private leads and sealed-pack verifier."""

import hashlib
import json
import re
import shutil
from collections import Counter

import pytest


@pytest.fixture(autouse=True)
def modules(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def sampling():
    from scripts import vantage_capture

    return vantage_capture


@pytest.fixture
def screen():
    from scripts import vantage_screen

    return vantage_screen


def oid(n):
    return f"{n:040x}"


def metadata_pin(index, theme="general", **extra):
    pin = dict(
        repository=f"group/project{index}",
        tip=oid(index),
        github_id=index,
        license="MIT",
        branch="main",
        test_files=1,
        commits=30,
        size=50,
        focus=theme,
    )
    return pin | extra


def ordered(pins):
    return sorted(
        pins, key=lambda p: hashlib.sha256(f"vantage-v1/{p['github_id']}".encode()).digest()
    )


# Sampling plan


def test_plan_matches_the_pinned_protocol(sampling, tmp_path, monkeypatch):
    protocol = (sampling.DATA / "PROTOCOL.md").read_text()
    digest = hashlib.sha256(protocol.encode()).hexdigest()
    assert sampling.SEARCH == {"PROTOCOL.md": digest}
    rows = re.findall(r"^\| (\d) \| (\d{4})(?:–(\d{4}))? \| (\d+)–(\d+) \|$", protocol, re.M)
    assert [int(r[0]) for r in rows] == list(range(len(sampling.PERIODS)))
    assert sampling.PERIODS == tuple(
        (int(lo), int(hi or lo), f"{a}..{b}") for _, lo, hi, a, b in rows
    )
    text = " ".join(protocol.split())
    for focus, limit in sampling.LIMITS.items():
        assert f"{focus} ({limit})" in text
    shutil.copy(sampling.DATA / "PROTOCOL.md", tmp_path)
    monkeypatch.setattr(sampling, "DATA", tmp_path)
    assert next(sampling.terms(0))[2].endswith("created:2014-01-01..2019-12-31 sort:updated")
    (tmp_path / "PROTOCOL.md").write_text(protocol + "\n")
    with pytest.raises(ValueError, match="protocol drift"):
        next(sampling.terms(0))


def test_frame_order_ignores_transport_completion(sampling):
    pins = [metadata_pin(i) for i in range(1, 10)]
    runners = ordered(metadata_pin(i, "runner") for i in range(10, 13))
    guards = ordered(metadata_pin(i, "guards") for i in range(13, 15))
    calls = [metadata_pin(15, "callable")]
    entries = [dict(pins=group[::-1]) for group in (guards, pins, runners, calls)]
    interleaved = [runners[0], calls[0], guards[0], runners[1], guards[1], runners[2]]
    for catalog in (entries, entries[::-1]):
        assert sampling.select(catalog, set())[0] == ordered(pins) + interleaved
    with pytest.raises(ValueError, match="pin"):
        sampling.select([dict(pins=[metadata_pin(1, repository="../unsafe")])], set())


def test_metadata_gate_and_repeats_are_counted(sampling):
    pins = [
        metadata_pin(1),
        metadata_pin(2, repository="Other/Project1"),
        metadata_pin(3, tip=oid(1)),
        metadata_pin(4, license="Apache-2.0"),
        metadata_pin(5, size=361),
        metadata_pin(6),
        metadata_pin(6),
        metadata_pin(6, "runner"),
    ]
    frame, excluded = sampling.select([dict(pins=pins)], sampling.capture.pin_keys(pins[0]))
    assert frame == [metadata_pin(6)]
    assert excluded == dict(prior=3, license=1, disk=1, repeat_hit=1, repeat_identity=1)


def test_every_meridian_identity_and_earlier_capture_is_excluded(sampling):
    old = sampling.meridian
    keys = sampling.published_keys()
    assert old.published_keys() <= keys
    observed = [
        *old.read(old.DATA, "frame.json"),
        *(p for q in old.read(old.DATA, "metadata.json")["queries"].values() for p in q["pins"]),
    ]
    assert observed and all(sampling.capture.pin_keys(pin) <= keys for pin in observed)
    for group in ("general", "enriched"):
        for record in old.read(old.DATA, f"search-{group}.json")["repositories"]:
            assert {"tip:" + c for c in (*record["chain"], *record["side_history"])} <= keys
    names, objects = sampling.earliest()
    assert {n for n in names if "/" in n} <= {k[5:] for k in keys if k.startswith("slug:")}
    assert {"tip:" + value for value in objects} <= keys

    known = observed[0]
    lookalikes = [
        known | {"focus": "general"},
        metadata_pin(1, repository="new-owner/" + known["repository"].split("/")[1].upper()),
        metadata_pin(2, tip=known["tip"]),
        metadata_pin(known["github_id"]),
    ]
    assert sampling.select([dict(pins=lookalikes)], keys) == ([], {"prior": 4})


def test_quota_and_period_stops(sampling, monkeypatch):
    pins = {
        "0": [metadata_pin(i) for i in range(1, 4)],
        "1": [metadata_pin(9, "runner")],
        "2": [],
    }
    monkeypatch.setattr(sampling, "PERIODS", sampling.PERIODS[:3])
    monkeypatch.setattr(sampling, "LIMITS", {"general": 2, "runner": 1})
    monkeypatch.setattr(sampling, "published_keys", set)
    monkeypatch.setattr(
        sampling,
        "terms",
        lambda panel: [(str(panel), "runner" if panel == 1 else "general", f"search {panel}")],
    )
    queries = {
        key: dict(query=f"search {key}", attempts=["ok"], pins=rows, excluded={})
        for key, rows in pins.items()
    }

    def metadata(panels, excluded):
        return dict(
            panels=panels,
            queries={str(k): queries[str(k)] for k in range(panels)},
            excluded=excluded,
            earlier_matches=[],
            earlier_inventory=sampling.inventory_gap(),
        )

    full = metadata(2, {"quota": 1})
    assert sampling.verify_metadata(full) == [*ordered(pins["0"])[:2], *pins["1"]]
    with pytest.raises(ValueError, match="stopping"):
        sampling.verify_metadata(metadata(1, {"quota": 1}))
    with pytest.raises(ValueError, match="Unnecessary"):
        sampling.verify_metadata(metadata(3, {"quota": 1}))
    with pytest.raises(ValueError, match="stopping"):
        sampling.verify_metadata(full | {"excluded": {}})
    with pytest.raises(ValueError, match="budget"):
        sampling.verify_metadata(full | {"panels": 4})
    missing = {k: v for k, v in full["queries"].items() if k != "1"}
    with pytest.raises(ValueError, match="Missing metadata query"):
        sampling.verify_metadata(full | {"queries": missing})
    with pytest.raises(ValueError, match="stopping"):
        sampling.verify_metadata(full | {"queries": full["queries"] | {"extra": queries["2"]}})
    with pytest.raises(ValueError, match="intersection"):
        sampling.verify_metadata(full | {"earlier_matches": ["tip:" + "a" * 40]})
    gap = full["earlier_inventory"]
    assert gap["available"] is False
    with pytest.raises(ValueError, match="gap"):
        sampling.verify_metadata(full | {"earlier_inventory": gap | {"available": True}})


def test_failed_queries_need_three_recorded_attempts(sampling, monkeypatch):
    monkeypatch.setattr(sampling, "terms", lambda panel: [(str(panel), "general", "search")])
    monkeypatch.setattr(sampling, "published_keys", set)
    failed = dict(query="search", attempts=["timeout"] * 3, pins=[], excluded={})
    count = len(sampling.PERIODS)
    metadata = dict(
        panels=count,
        queries={str(i): failed for i in range(count)},
        excluded={},
        earlier_matches=[],
        earlier_inventory=sampling.inventory_gap(),
    )
    assert sampling.verify_metadata(metadata) == []
    for record in (
        failed | {"attempts": ["timeout"] * 2},
        failed | {"attempts": ["refused"] * 3},
        failed | {"pins": [metadata_pin(1)]},
        failed | {"query": "another search"},
    ):
        with pytest.raises(ValueError, match="retrieval"):
            sampling.verify_metadata(metadata | {"queries": metadata["queries"] | {"0": record}})


def test_frozen_frame_refuses_altered_and_reordered_pins(sampling, tmp_path, monkeypatch):
    frame = sampling.projects()
    assert len(frame) == len({p["github_id"] for p in frame})
    assert [p for p in frame if p["focus"] == "general"] == frame[: sampling.LIMITS["general"]]
    metadata = sampling.read(sampling.DATA, "metadata.json")
    monkeypatch.setattr(sampling, "DATA", tmp_path)
    monkeypatch.setattr(sampling, "verify_metadata", lambda value: frame if value else None)
    for name in ("PROTOCOL.md", "metadata.json"):
        shutil.copy(sampling.ROOT / "datasets/vantage-v1/screen" / name, tmp_path)
    assert metadata["panels"] == sampling.read(tmp_path, "metadata.json")["panels"]
    altered = [frame[0] | {"tip": "a" * 40}, *frame[1:]]
    reordered = [frame[1], frame[0], *frame[2:]]
    for forged in (altered, reordered, frame[:-1]):
        path = tmp_path / "frame.json"
        path.write_text(json.dumps(forged))
        with pytest.raises(ValueError, match="Source drift in frame.json"):
            sampling.projects()
        # Even a matching digest cannot replace the frame that the metadata determines.
        with monkeypatch.context() as patch:
            patch.setitem(sampling.PLAN, "frame.json", sampling.file_hash(path))
            with pytest.raises(ValueError, match="Frame drift"):
                sampling.projects()


# Search ledger


def pair(head, base, *, screen="no_module_edit", **extra):
    ids = dict(head=oid(head), base=oid(base), head_tree=oid(head + 500), base_tree=oid(base + 500))
    return ids | {"screen": screen} | extra


def lead(head, base, decision="excluded", **extra):
    review = {"decision": decision, "reason": "Recorded source reason."} | extra
    return pair(head, base, screen={"path": "core.py"}, discoveries=[3, 4], review=review)


def eligible(head, base, case, *kinds):
    kinds = list(kinds or ["ordinary"])
    fields = dict(id=case, kind=kinds[0], mechanisms=kinds, fixtures=[])
    return lead(head, base, "eligible", **fields)


def captured(pin, *rows):
    commits = [rows[0]["head"], *(row["base"] for row in rows)]
    return pin | dict(
        attempts=["ok"],
        stop="root",
        overlap=False,
        pairs=list(rows),
        chain=commits,
        side_history=[],
    )


@pytest.fixture
def panel(sampling, monkeypatch):
    """Three general slots and one enriched slot over disjoint histories."""
    pins = [metadata_pin(100 * i, "general" if i < 4 else "runner") for i in range(1, 5)]
    monkeypatch.setattr(sampling, "projects", lambda: pins)
    monkeypatch.setattr(sampling, "previous", lambda: {oid(9000): "older/project"})
    monkeypatch.setattr(sampling, "earliest", lambda: (set(), {oid(9001)}))
    monkeypatch.setattr(sampling.capture, "older_receipts", lambda: (set(), set()))
    records = [
        captured(
            pins[0], lead(100, 101), eligible(101, 102, "vantage_001"), lead(102, 103, "skipped")
        ),
        captured(pins[1], pair(200, 201), eligible(201, 202, "vantage_002", "guard")),
        pins[2]
        | dict(attempts=["timeout"] * 3, stop="unavailable", reason="Exact tip unavailable."),
        captured(pins[3], eligible(400, 401, "vantage_004", "fixture", "guard")),
    ]
    return dict(repositories=records, selected=["vantage_001", "vantage_002", "vantage_004"])


def test_search_ledger_replays_order_stops_and_shortfall(screen, panel):
    selected, summary = screen.check_search(panel)
    assert list(selected) == panel["selected"]
    assert summary["stops"] == {"root": 3, "unavailable": 1}
    assert summary["decisions"] == {"excluded": 1, "eligible": 3, "skipped": 1}
    assert summary["unused"] == {"general": 10, "enriched": 11}
    assert summary["primary"]["enriched"] == {"fixture": 1}
    assert summary["pairs"] == 6 and summary["attempts"] == 6


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda r: r.reverse(), "Reordered or altered pin"),
        (lambda r: r[0].update(tip="a" * 40), "Reordered or altered pin"),
        (lambda r: r.pop(), "Incomplete frame"),
        (lambda r: r[1].update(overlap=True), "overlap"),
        (lambda r: r[1].update(attempts=["timeout"]), "attempts"),
        (lambda r: r[0]["pairs"][2]["review"].update(decision="excluded"), "review stop"),
        (lambda r: r[0]["pairs"][0]["review"].update(decision="skipped"), "review stop"),
        (lambda r: r[0]["pairs"][0]["review"].update(reason=" "), "reason"),
        (lambda r: r[0]["pairs"][1]["review"].update(id="meridian_001"), "Ineligible"),
        (lambda r: r[0]["pairs"][1].update(discoveries=[3, 19]), "Ineligible"),
        (lambda r: r[3]["pairs"][0]["review"].update(kind="guard"), "mechanism"),
        (lambda r: r[3]["pairs"][0]["review"].update(mechanisms=["ordinary"]), "mechanism"),
    ],
)
def test_search_ledger_refuses_changes(screen, panel, change, message):
    change(panel["repositories"])
    with pytest.raises(ValueError, match=message):
        screen.check_search(panel)


def test_shared_history_and_full_cohorts_close_admission(screen, sampling, panel, monkeypatch):
    # The second slot now contains a commit of the first, so its lead cannot be admitted.
    shared = panel["repositories"][1]
    shared["side_history"] = [oid(103)]
    shared["overlap"] = True
    with pytest.raises(ValueError, match="Ineligible"):
        screen.check_search(panel)
    shared["pairs"][1] = lead(201, 202)
    panel["selected"].remove("vantage_002")
    assert screen.check_search(panel)[1]["overlapping_projects"] == 1
    for known in ("previous", "earliest"):
        with monkeypatch.context() as patch:
            old = {oid(400): "older/project"} if known == "previous" else (set(), {oid(400)})
            patch.setattr(sampling, known, lambda value=old: value)
            with pytest.raises(ValueError, match="overlap"):
                screen.check_search(panel)
    monkeypatch.setattr(screen, "CAP", 0)
    with pytest.raises(ValueError, match="review stop|Ineligible"):
        screen.check_search(panel)


def test_enriched_categories_keep_meridian_order_and_capacity(screen):
    primary = screen.meridian_screen.primary
    assert primary(["guard", "receiver", "fixture"], "enriched", Counter()) == "fixture"
    assert primary(["receiver", "fixture"], "enriched", Counter(fixture=4)) == "receiver"
    with pytest.raises(ValueError, match="capacity"):
        primary(["guard", "companion"], "enriched", Counter(guard=4))


# Sealed pack


def test_unsealed_pack_is_refused(screen, monkeypatch):
    for name in ("BLIND", "FREEZE"):
        monkeypatch.setattr(screen, name, "")
    readers = (
        screen.checked,
        screen.label_sets,
        screen.blind_cases,
        screen.verify_source,
        screen.worksheet,
    )
    for reader in readers:
        with pytest.raises(ValueError, match="not sealed"):
            reader()
    with pytest.raises(ValueError, match="not sealed"):
        screen.blind_pack("vantage_007")


def test_layouts_refuse_collisions_and_detached_captures(screen, tmp_path, monkeypatch):
    monkeypatch.setattr(screen, "DATA", tmp_path)
    row = eligible(1, 2, "vantage_001")
    search = dict(repositories=[dict(repository="new/name", pairs=[row, pair(2, 3)])])
    files = dict(base=["core.py", "test_core.py"], head=["core.py", "test_core.py"])
    record = dict(repository="new/name", base=row["base"], head=row["head"], files=files)
    case = dict(
        inputs={side: dict(files=dict.fromkeys(paths, "")) for side, paths in files.items()}
    )
    (tmp_path / "vantage_001.json").write_text(json.dumps(case))
    assert screen.verify_layouts(search, [record]) == dict(checked=1, collisions=0, details=[])
    with pytest.raises(ValueError, match="Incomplete layout"):
        screen.verify_layouts(search, [])
    for side in files:
        twin = record | {"files": files | {side: ["core.py", "src/core.py", "test_core.py"]}}
        with pytest.raises(ValueError, match="admitted"):
            screen.verify_layouts(search, [twin])
        extra = record | {"files": files | {side: ["core.py", "other.py", "test_core.py"]}}
        with pytest.raises(ValueError, match="differs"):
            screen.verify_layouts(search, [extra])
    row["review"] = {"decision": "excluded", "reason": "Two owners."}
    assert screen.verify_layouts(search, [twin])["collisions"] == 1


def test_drafts_are_bound_to_the_seal_and_the_stored_files(screen, tmp_path, monkeypatch):
    monkeypatch.setattr(screen, "DATA", tmp_path)
    monkeypatch.setattr(screen, "BLIND", "b" * 64)
    status = dict(screen.STATUS, blind_sha256="b" * 64)
    read = dict(range="core.py:1-2", confidence="high")
    place = dict(read, direct_edit=False, spans=dict(base=[1, 2], head=[1, 2]))
    labels = {
        "test_core.py::test_a": dict(label="affected", rationale="Reaches it.", **place),
        "test_core.py::test_b": dict(label="uncertain", rationale="Unresolved.", **place),
    }
    other = {
        "test_core.py::test_a": dict(label="affected", rationale="Same path.", **read),
        "test_core.py::test_b": dict(label="unaffected", rationale="Closed path.", **read),
    }
    first = dict(status, author=screen.AUTHOR, cases={"vantage_001": {"labels": labels}})
    second = dict(status, author=screen.SECOND, cases={"vantage_001": other})
    drafts = {}
    for name, draft in (("annotations.json", first), ("second.json", second)):
        (tmp_path / name).write_text(json.dumps(draft))
        drafts[name] = screen.file_hash(tmp_path / name)
    disputed = "test_core.py::test_b"
    decision = dict(label="unaffected", rationale="The guard returns first.", **read)
    adjudication = dict(
        status,
        drafts=drafts,
        disagreements={"vantage_001": {disputed: ["uncertain", "unaffected"]}},
        decisions={"vantage_001": {disputed: decision}},
    )
    sets = screen.verify_reviews(first, second, adjudication)
    assert sets["first"]["vantage_001"][disputed] == "uncertain"
    assert sets["adjudicated"]["vantage_001"][disputed] == "unaffected"
    with pytest.raises(ValueError, match="Disagreement"):
        screen.verify_reviews(first, second, adjudication | {"disagreements": {}})
    with pytest.raises(ValueError, match="Reviewer"):
        screen.verify_reviews(first | {"author": screen.SECOND}, second, adjudication)
    with pytest.raises(ValueError, match="Reviewer"):
        screen.verify_reviews(first, second | {"blind_sha256": "c" * 64}, adjudication)
    other[disputed]["rationale"] = "Replaced after the seal."
    with pytest.raises(ValueError, match="Detached"):
        screen.verify_reviews(first, second, adjudication)
    del other[disputed]["confidence"]
    (tmp_path / "second.json").write_text(json.dumps(second))
    with pytest.raises(ValueError, match="draft row"):
        screen.verify_reviews(first, second, adjudication)


@pytest.mark.parametrize(
    "change",
    [
        dict(range="core.py:0-1"),
        dict(range="core.py:2-1"),
        dict(range="core.py:1-3"),
        dict(range="core.py"),
        dict(range="other.py:1-1"),
        dict(confidence="certain"),
    ],
)
def test_judgments_name_a_captured_head_range(screen, change):
    texts = {"base": {"other.py": "a\n"}, "head": {"core.py": "a\nb\n"}}
    case = dict(
        inputs={side: dict(files=files) for side, files in texts.items()},
        review_data=dict(base={}, head={"data.txt": "one\n"}),
    )
    row = dict(label="affected", rationale="Reaches it.", range="core.py:1-2", confidence="low")
    screen.check_ranges(case, {"a": row, "b": row | {"range": "data.txt:1-1"}})
    with pytest.raises(ValueError, match="range or confidence"):
        screen.check_ranges(case, {"a": row | change})


@pytest.fixture
def complete(screen, sampling, tmp_path, monkeypatch):
    """The sealed Meridian pack under Vantage names, resealed so the whole verifier can run."""
    old = screen.meridian_screen
    data = tmp_path / "pack"
    data.mkdir()
    drafts = {"annotations.json": screen.AUTHOR, "second.json": screen.SECOND}

    def put(name, value):
        (data / name).write_text(json.dumps(value))
        return screen.file_hash(data / name)

    def renamed(name):
        text = (old.DATA / name).read_text()
        return re.sub(r"meridian([_-])(\d{3}|general|enriched)", r"vantage\1\2", text)

    late = {"freeze.json", "blind.json", "adjudication.json", *drafts}
    for source in old.DATA.iterdir():
        if source.name not in late:
            target = source.name.replace("meridian_", "vantage_")
            (data / target).write_text(renamed(source.name))
    plan = {name: screen.file_hash(data / name) for name in sampling.PLAN}
    blind = json.loads(renamed("blind.json"))
    for cid, row in blind["cases"].items():
        row["sha256"] = screen.file_hash(data / f"{cid}.json")
    seal = put("blind.json", blind | {"plan": plan})
    found = {name: json.loads(renamed(name)) for name in (*drafts, "adjudication.json")}
    notes = {cid: note["labels"] for cid, note in found["annotations.json"]["cases"].items()}
    # Meridian kept neither the head range nor the confidence of a judgment.
    for judged in (notes, found["second.json"]["cases"], found["adjudication.json"]["decisions"]):
        for cid, tests in judged.items():
            for sid, judgment in tests.items():
                lo, hi = notes[cid][sid]["spans"]["head"]
                judgment.update(range=f"{sid.split('::')[0]}:{lo}-{hi}", confidence="high")
    digests = {
        name: put(name, found[name] | dict(author=author, blind_sha256=seal))
        for name, author in drafts.items()
    }
    put("adjudication.json", found["adjudication.json"] | dict(blind_sha256=seal, drafts=digests))
    files = {path.name: screen.file_hash(path) for path in data.iterdir()}
    monkeypatch.setattr(screen, "FREEZE", put("freeze.json", dict(version=1, files=files)))
    monkeypatch.setattr(screen, "BLIND", seal)
    monkeypatch.setattr(screen, "PLAN", plan)
    monkeypatch.setattr(screen, "DATA", data)
    monkeypatch.setattr(sampling, "projects", lambda: old.read(old.DATA, "frame.json"))
    monkeypatch.setattr(sampling, "previous", old.sampling.previous)
    monkeypatch.setattr(sampling, "earliest", sampling.capture.older_receipts)
    return data


def test_complete_pack_yields_four_products_and_a_blind_summary(screen, complete, monkeypatch):
    # The stand-in repeats every Meridian operation, which the uniqueness check has to notice.
    with pytest.raises(ValueError, match="Repeated operation"):
        screen.checked()
    with pytest.raises(ValueError, match="Repeated operation"):
        screen.verify_source()
    monkeypatch.setattr(screen, "earlier_operations", screen.meridian_screen.earlier_operations)
    captures, notes, summary, reviews = screen.checked()
    assert [cid for cid, _, _ in captures] == list(notes) == summary["selected"] == list(reviews)
    for cid, request, labels in captures:
        assert request.label == cid
        assert labels == {sid: row["label"] for sid, row in notes[cid]["labels"].items()}
    assert (summary["projects"], summary["pairs"], summary["leads"]) == (400, 12369, 340)
    assert (summary["agreements"], summary["disagreements"]) == (251, 7)
    assert summary["layouts"] == {"checked": 234, "collisions": 2}
    assert not any(pin["repository"] in str(summary) for pin in screen.sampling.projects())

    cid = summary["selected"][0]
    pack = screen.blind_pack(cid)
    assert set(pack) == {"case", "operation", "tests", "blind_sha256"}
    assert all(set(row) == {"spans", "direct_edit"} for row in pack["tests"].values())
    blank = screen.worksheet()["cases"][cid]
    assert blank == {sid: dict.fromkeys(screen.JUDGMENT, "") for sid in pack["tests"]}
    with pytest.raises(ValueError, match="Unknown case"):
        screen.blind_pack("../annotations")
    assert screen.label_sets()["first"][cid] == captures[0][2]
    (complete / "extra.json").write_text("{}")
    with pytest.raises(ValueError, match="inventory"):
        screen.checked()
    (complete / "extra.json").unlink()
    # The source part needs no draft, and a changed capture breaks both checks.
    for name in ("annotations.json", "second.json", "adjudication.json", "freeze.json"):
        (complete / name).rename(complete.parent / name)
    source = screen.verify_source()
    assert source == {k: summary[k] for k in source.keys() - {"blind_sha256"}} | {
        "blind_sha256": screen.BLIND
    }
    assert source["definitions"] == 258 and "labels" not in source
    for name in ("annotations.json", "second.json", "adjudication.json", "freeze.json"):
        (complete.parent / name).rename(complete / name)
    (complete / f"{cid}.json").write_text("{}")
    for check in (screen.checked, screen.verify_source):
        with pytest.raises(ValueError, match=f"Source drift in {cid}"):
            check()


def test_published_panel_verifies_under_its_own_digests(screen):
    """Label counts are left out here, because the first prediction comes later."""
    summary = screen.verify()
    assert (summary["projects"], summary["pairs"], summary["leads"]) == (520, 15612, 498)
    assert summary["eligible"] == 24 and summary["unused"] == dict(general=0, enriched=0)
    assert max(summary["primary"]["enriched"].values()) <= 4
    assert summary["layouts"] == dict(checked=319, collisions=7)
    assert (summary["definitions"], summary["direct_edits"]) == (274, 24)
    assert (summary["agreements"], summary["disagreements"]) == (268, 6)
    sets = screen.label_sets()
    assert {name: sum(map(len, cases.values())) for name, cases in sets.items()} == dict(
        first=274, second=274, adjudicated=274
    )


# Private folder


@pytest.fixture
def private(sampling, tmp_path, monkeypatch):
    """One slot with a plain edit, a lead past the review limit and a reviewable lead."""
    pin = metadata_pin(1)
    source = {
        side: {"core.py": f"VALUE = {n}\n", "test_core.py": ""}
        for n, side in enumerate(("base", "head"))
    }
    rows = [
        pair(1, 2),
        pair(2, 3, screen={"path": "core.py"}, discoveries=[19, 19]),
        pair(3, 4, screen={"path": "core.py"}, discoveries=[2, 2]),
    ]
    record = captured(pin, *rows)
    del record["overlap"]
    work = tmp_path / "work"
    (work / "p001.git").mkdir(parents=True)

    def put(name, value):
        (work / name).write_text(json.dumps(value))

    put("p001.ledger", record)
    put("p001.attempts", dict(pin=pin, attempts=["ok"]))
    put("p001.2.review", source)
    monkeypatch.setattr(sampling, "projects", lambda: [pin])
    monkeypatch.setattr(sampling, "previous", dict)
    monkeypatch.setattr(sampling, "earliest", lambda: (set(), set()))

    def fetch(store, rec, row, cid):
        assert store == work / "p001.git" and row["review"]["fixtures"] == []
        found = {"discovered_ids": ["test_core.py::test_a", "test_core.py::test_b"]}
        notice = dict(path="LICENSE", text="MIT terms")
        return dict(
            inputs={side: dict(files=files) for side, files in source.items()},
            discovery=dict(base=found, head=found),
            review_data=dict(base={"setup.cfg": ""}, head={"tox.ini": "", "setup.cfg": ""}),
            revisions={side: dict(receipt=dict(license=notice)) for side in source},
        )

    monkeypatch.setattr(sampling.helper_screen, "capture", fetch)
    return work, put, record, source


def test_leads_keep_frame_order_and_only_reviewable_pairs(sampling, private):
    work, _, record, source = private
    sampling.write_leads(work)
    [entry] = json.loads((work / "leads/index.json").read_text())
    saved = json.loads((work / "leads" / entry["file"]).read_text())
    assert entry["file"] == "001-03.json" and entry["discoveries"] == [2, 2]
    assert entry["sha256"] == sampling.file_hash(work / "leads/001-03.json")
    assert saved["slot"] == 1 and saved["pair"] == 3 and saved["stratum"] == "general"
    assert saved["base"] == oid(4) and saved["head"] == oid(3) and saved["module"] == "core.py"
    assert saved["files"] == source
    assert saved["configuration"] == dict(base=["setup.cfg"], head=["setup.cfg", "tox.ini"])
    assert saved["root_text"]["base"] == {"setup.cfg": "", "LICENSE": "MIT terms"}
    assert len(saved["discovery"]["head"]) == 2
    general = json.loads((work / "search-general.json").read_text())
    assert general == dict(repositories=[record | {"overlap": False}], selected=[])
    [layout] = json.loads((work / "layout.json").read_text())
    assert layout["files"] == {side: ["core.py", "test_core.py"] for side in source}


def test_leads_skip_shared_history_and_competing_modules(sampling, private, monkeypatch):
    work, put, _, source = private
    with monkeypatch.context() as patch:
        patch.setattr(sampling, "previous", lambda: {oid(4): "older/project"})
        sampling.write_leads(work)
    assert json.loads((work / "leads/index.json").read_text()) == []
    shutil.rmtree(work / "leads")
    for name in ("search-general.json", "search-enriched.json", "layout.json"):
        (work / name).unlink()
    source["head"]["src/core.py"] = ""
    put("p001.2.review", source)
    sampling.write_leads(work)
    assert json.loads((work / "leads/index.json").read_text()) == []
    assert len(json.loads((work / "layout.json").read_text())) == 1


def test_private_ledgers_are_bound_to_the_frame_and_the_transport(sampling, private):
    work, put, record, _ = private
    assert sampling.slots(work) == [record | {"overlap": False}]
    put("p001.attempts", dict(pin=metadata_pin(1), attempts=["timeout", "ok"]))
    with pytest.raises(ValueError, match="transport"):
        sampling.slots(work)
    put("p001.ledger", record | {"tip": oid(7)})
    with pytest.raises(ValueError, match="altered pin"):
        sampling.slots(work)


def test_receipts_rebuild_admitted_pairs(sampling, screen, private, tmp_path, monkeypatch):
    work, put, record, source = private
    data = tmp_path / "published"
    data.mkdir()
    cid = "vantage_001"
    review = dict(id=cid, fixtures=[])
    rows = [*record["pairs"][:1], *(dict(p, review={}) for p in record["pairs"][1:])]
    rows[2] = dict(rows[2], review=review)
    published = dict(repositories=[record | {"overlap": False, "pairs": rows}], selected=[cid])
    case = dict(inputs=source)
    (data / f"{cid}.json").write_text(json.dumps(case))
    layout = sampling.layouts(work, sampling.slots(work))
    (data / "layout.json").write_text(json.dumps(layout))
    monkeypatch.setattr(screen, "DATA", data)
    monkeypatch.setattr(screen, "sealed_files", dict)
    monkeypatch.setattr(screen, "ledger", lambda: published)
    monkeypatch.setattr(screen.helper_screen, "capture", lambda *args: dict(inputs=source))
    assert screen.receipts(work) == dict(ledgers=1, layouts=1, captures=1)
    (data / f"{cid}.json").write_text(json.dumps(case | {"forged": True}))
    with pytest.raises(ValueError, match="Capture"):
        screen.receipts(work)
    put("p001.ledger", record | {"side_history": [oid(77)]})
    with pytest.raises(ValueError, match="ledger"):
        screen.receipts(work)
    put("p001.ledger", record)
    (work / "p001.git").rename(work / "target.git")
    (work / "p001.git").symlink_to(work / "target.git", target_is_directory=True)
    with pytest.raises(ValueError, match="store"):
        screen.receipts(work)
