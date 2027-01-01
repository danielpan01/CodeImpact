"""Source-only tests for the Relay panel."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_frame_respects_prior_identity_and_order():
    from scripts import relay_fresh_capture as capture

    def pin(i, group):
        return dict(
            focus=group,
            branch="main",
            test_files=1,
            github_id=i,
            commits=21,
            repository=f"vendor/X{i}",
            tip=f"{i:040x}",
            size=80,
            license="MIT",
        )

    hits = [
        ("general", [pin(i, "general") for i in (1, 2, 3, 2)]),
        ("web", [pin(i, "web") for i in (1, 2, 4)]),
    ]
    result, excluded = capture.order(hits, {"repo:x1"})
    assert {p["github_id"] for p in result[:2]} == {2, 3}
    assert result[2:] == [pin(4, "web")]
    assert excluded == {"blocked": 3, "repeat": 1}
    hits[0][1][0]["repository"] = "../invalid"
    with pytest.raises(ValueError, match="Invalid metadata"):
        capture.order(hits, set())


def test_operation_binds_coordinates_owner_and_both_sides():
    from scripts import relay_fresh_screen as screen

    def example(before, after):
        return {
            "inputs": {
                side: {"files": {"m.py": text}}
                for side, text in (("base", before), ("head", after))
            }
        }

    source = "class A:\n    def get(self):\n        return 1\n"
    arms = {side: ["m.py", 3, 3] for side in ("base", "head")}
    a = screen.identity(example(source, source.replace("1", "2")), arms)
    assert a["head"]["owner"] == "A.get"
    assert a["head"]["coordinates"] == [3, 8, 3, 16]
    assert a["base"]["syntax"] != a["head"]["syntax"]
    with pytest.raises(ValueError, match="owner"):
        screen.identity(example(source, source.replace("A:", "B:").replace("1", "2")), arms)
    with pytest.raises(ValueError, match="Unchanged"):
        screen.identity(example(source, source), arms)
    sequence = "def f():\n    save(1); save(1)\n"
    with pytest.raises(ValueError, match="ambiguous"):
        screen.identity(
            example(sequence, sequence.replace("1", "2")),
            {side: ["m.py", 2, 2] for side in ("base", "head")},
        )


def test_stale_search_hit_does_not_override_size_or_license():
    from scripts import relay_fresh_capture as capture

    pin = dict(
        focus="general",
        branch="main",
        test_files=1,
        github_id=1,
        commits=21,
        repository="vendor/project",
        tip="1" * 40,
        size=80,
        license="MIT",
    )
    hits = [("general", [dict(pin, size=261), dict(pin, license="BSD-3-Clause"), pin])]
    assert capture.order(hits, set()) == ([pin], {"outside": 2})


def test_batched_tree_reader_respects_limits_and_exclusions():
    from scripts import relay_fresh_objects as objects

    tree = {
        "0": b"100644 LICENSE\0"
        + b"a" * 20
        + b"40000 tests\0"
        + b"b" * 20
        + b"40000 vendor\0"
        + b"c" * 20,
        (b"b" * 20).hex(): b"100644 test_f.py\0" + b"d" * 20,
        (b"c" * 20).hex(): b"100644 ignore.py\0" + b"x" * 20,
    }

    def get(oid, kind):
        return tree[oid] if kind == "tree" else b"pass"

    assert objects.snapshot(get, "0") == {"tests/test_f.py": b"pass"}
    tree["0"] = b"100644 a.py\0" + b"x" * 20
    assert objects.snapshot(get, "0") == "no_license"


def test_blind_pack_independent_of_labels_rejects_tampering(monkeypatch, tmp_path):
    from scripts import relay_fresh_screen as screen

    manifest = screen.blind_cases()
    cid = next(iter(manifest))
    for filename in ("blind.json", cid + ".json"):
        (tmp_path / filename).write_bytes((screen.DATA / filename).read_bytes())
    monkeypatch.setattr(screen, "DATA", tmp_path)
    pack = screen.blind_pack(cid)
    assert set(pack) == {"case", "operation", "tests", "identity", "blind_sha256"}
    assert set(pack["operation"]) == {"base", "head"}
    assert pack["identity"] == manifest[cid]["identity"]
    assert all(set(row) == {"spans", "direct_edit"} for row in pack["tests"].values())
    with pytest.raises(KeyError):
        screen.blind_pack("../annotations")
    (tmp_path / (cid + ".json")).write_text("{}")
    with pytest.raises(ValueError, match="Changed source"):
        screen.blind_pack(cid)
    (tmp_path / "blind.json").write_text("{}")
    with pytest.raises(ValueError, match="Blind pack drift"):
        screen.blind_pack(cid)


def test_source_manifest_rejects_additions_and_omissions(tmp_path, monkeypatch):
    from scripts import relay_fresh_screen as screen

    (tmp_path / "freeze.json").write_bytes((screen.DATA / "freeze.json").read_bytes())
    monkeypatch.setattr(screen, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Unexpected source inventory"):
        screen.checked()
    (tmp_path / "freeze.json").write_text("{}")
    with pytest.raises(ValueError, match="Relay source drift"):
        screen.checked()


def test_source_verification_rejects_missing_controls_and_unbound_snapshots():
    from scripts import relay_fresh_screen as screen

    notes = screen.read(screen.DATA, "annotations.json")["cases"]
    record = next(
        rec
        for rec in screen.read(screen.DATA, "search.json")
        if any(row.get("review", {}).get("decision") == "eligible" for row in rec["pairs"])
    )
    row = next(r for r in record["pairs"] if r.get("review", {}).get("decision") == "eligible")
    cid = row["review"]["id"]
    note = notes[cid]
    case = screen.blind_pack(cid)["case"]
    screen.check_case(cid, record, row, case, note)
    control = note["operation"]["bypasses"]
    tampered = dict(note, labels={sid: v for sid, v in note["labels"].items() if sid != control})
    with pytest.raises(ValueError):
        screen.check_case(cid, record, row, case, tampered)
    case["inputs"]["base"]["files"][row["screen"]["path"]] += " "
    with pytest.raises(ValueError):
        screen.check_case(cid, record, row, case, note)
