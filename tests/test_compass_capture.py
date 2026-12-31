"""Source sampling and blind pack invariants, independent of selection."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def pin(i):
    return dict(
        repository=f"example/widget{i}",
        github_id=i,
        license="MIT",
        focus="general",
        branch="main",
        size=35,
        tip=f"{i:040x}",
        test_files=1,
        commits=35,
    )


def test_block_and_deduplicate():
    from scripts.compass_capture import ordered

    candidates = [pin(1), pin(2), pin(3), pin(4), pin(5), pin(6), pin(7), pin(8)]
    candidates.extend(
        [
            pin(3),
            pin(2) | dict(repository="other/RENAMED"),
            pin(9) | dict(repository="other/WIDGET3"),
        ]
    )
    pairs, counts = ordered(
        [dict(pins=candidates)],
        {"id:1", "tip:" + pin(6)["tip"], "slug:example/widget5", "repo:widget8"},
    )
    assert sorted(p["github_id"] for p in pairs) == [2, 3, 4, 7]
    assert [p["focus"] for p in pairs] == ["general", "enriched"] * 2
    assert counts["blocked"] == 4 and counts["repeat"] == 3


def test_review_entries_cover_declared_sources():
    from scripts.compass_capture_screen import settings

    names = [
        "Makefile",
        ".circleci/config.yml",
        ".pre-commit-hooks.yaml",
        "foo/.pytest.ini",
        "requirements/unit.in",
        "dev-requirements.txt",
        "pytest.toml",
        "setup.cfg",
        "tox.ini",
        "pyproject.toml",
        "Pipfile",
        "requirements/base.txt",
        "requirements.txt",
        ".github/workflows/tests.yaml",
    ]
    rows = [
        dict(path=p, mode="100644", type="blob", size=6) for p in [*names, "code.py", "setup.py"]
    ]
    assert sorted(settings(rows)) == sorted(names)
    for patch in (
        dict(size=32769),
        dict(mode="120000"),
        dict(size=-1),
        dict(type="commit"),
    ):
        with pytest.raises(ValueError):
            settings(rows[:-1] + [dict(rows[0], **patch)])
    with pytest.raises(ValueError):
        settings([dict(rows[0], path=f"{i}/pytest.ini") for i in range(17)])
    with pytest.raises(ValueError):
        settings([dict(rows[0], path=f"{i}/pytest.ini", size=32000) for i in range(5)])


def test_missing_earlier_share():
    from scripts.compass_capture_screen import settings

    for bad in ["/setup.cfg", "../pytest.ini", "..\\requirements.txt", "a:b/setup.cfg"]:
        with pytest.raises(ValueError):
            settings([dict(path=bad, mode="100644", type="blob", size=6)])


def test_no_partial_manifests_or_unowned_dependencies():
    import hashlib
    from copy import deepcopy

    from codeimpact.real_evaluate import blob_hash
    from scripts.compass_capture_screen import verify_texts

    raw = b"pytest>=8\n"
    path = "ci/test-requirements.txt"
    entry = dict(path=path, type="blob", mode="100644", size=len(raw), sha=blob_hash(raw))
    sides = ("base", "head")
    case = dict(
        revisions={k: dict(receipt=dict(tree=dict(tree=[entry]))) for k in sides},
        settings_sha256={k: {path: hashlib.sha256(raw).hexdigest()} for k in sides},
        review_data={k: {path: raw.decode()} for k in sides},
    )
    verify_texts(case)
    for side in sides:
        for area in ("review_data", "settings_sha256"):
            broken = deepcopy(case)
            broken[area][side][path] = "wrong"
            with pytest.raises(ValueError):
                verify_texts(broken)
            del broken[area][side][path]
            with pytest.raises(ValueError):
                verify_texts(broken)


def test_no_detached_blind_cases(monkeypatch, tmp_path):
    import json

    from scripts import compass_capture_screen as capture

    monkeypatch.setattr(capture, "DATA", tmp_path)
    monkeypatch.setattr(capture, "BLIND", "0" * 64)
    (tmp_path / "blind.json").write_text(json.dumps({"cases": {}}))
    with pytest.raises(ValueError):
        capture.blind_cases()


def test_blind_pack_is_bound_without_draft_or_results(monkeypatch, tmp_path):
    import shutil

    from scripts import compass_capture_screen as capture

    cid = "compass_003"
    for filename in ["blind.json", cid + ".json"]:
        shutil.copyfile(capture.DATA / filename, tmp_path / filename)
    monkeypatch.setattr(capture, "DATA", tmp_path)
    bundle = capture.blind_pack(cid)
    assert set(bundle) == {"case", "operation", "tests", "blind_sha256"}
    assert set(bundle["operation"]) == {"base", "head"}
    assert all(set(row) == {"direct_edit", "spans"} for row in bundle["tests"].values())
    assert len(bundle["tests"]) == 10
    (tmp_path / (cid + ".json")).write_text("{}")
    with pytest.raises(ValueError, match="Changed source"):
        capture.blind_pack(cid)


def test_sealed_files_are_exhaustive(monkeypatch, tmp_path):
    import shutil

    from scripts import compass_capture_screen as capture

    shutil.copytree(capture.DATA, tmp_path, dirs_exist_ok=True)
    monkeypatch.setattr(capture, "DATA", tmp_path)
    extra = tmp_path / "unreviewed.json"
    extra.write_text("{}")
    with pytest.raises(ValueError, match="Unexpected files"):
        capture.checked()
    extra.unlink()
    (tmp_path / "annotations.json").write_text("{}")
    with pytest.raises(ValueError, match="Source manifest drift"):
        capture.checked()
