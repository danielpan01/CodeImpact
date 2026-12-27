"""Independent release checks must join the actual historical input provider."""

from pathlib import Path

import pytest


@pytest.fixture
def release(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import verify_atlas

    monkeypatch.setattr(verify_atlas.inputs, "historical_reference", lambda: {"d": {"k": 1}})
    return verify_atlas


def test_materialized_join(release):
    before = {"reference": {"k": 1}}
    panel = {"f": {"reference": {"k": 2}}}
    assert release.development({"d": before, **panel}, panel, ["f"]) == {"d": before}


@pytest.mark.parametrize("bad", ("history", "fresh", "overlap", "missing", "duplicate"))
def test_materialized_join_rejects_drift(release, bad):
    cases = {"d": {"reference": {"k": 1}}, "f": {"reference": {"k": 2}}}
    panel = {"f": cases["f"]}
    keys = ["f"]
    if bad == "history":
        cases["d"]["reference"]["k"] = 3
    elif bad == "fresh":
        panel["f"] = {"reference": {"k": 3}}
    elif bad == "overlap":
        panel["d"] = cases["d"]
        keys.append("d")
    elif bad == "missing":
        del cases["f"]
    else:
        keys.append("f")
    with pytest.raises(ValueError):
        release.development(cases, panel, keys)


@pytest.mark.parametrize(
    "evidence",
    [
        "direct",
        "resolved",
        "expression",
        "setup argument",
        "lifecycle",
        "conditional",
        "prior operation",
        "prerequisite",
    ],
)
def test_independent_check_catches_local_downgrade(release, evidence):
    refs = {arm: {"s": evidence} for arm in release.metrics.ARMS}
    cases = {"case": {"categories": refs}}
    assert release.retained(cases) == []
    refs["combined"]["s"] = "conservative"
    findings = release.retained(cases)
    assert len(findings) == len(release.metrics.REFERENCES)
    assert all(
        x[0] == "case" and x[2:] == ("combined", "s", evidence, "conservative") for x in findings
    )


def test_cli_missing_receipt(monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import compare_atlas

    def missing():
        raise FileNotFoundError("analysis receipt missing")

    monkeypatch.setattr(compare_atlas.evaluate_atlas, "load", missing)
    monkeypatch.setattr("sys.argv", ["compare_atlas"])
    with pytest.raises(SystemExit) as error:
        compare_atlas.command()
    assert error.value.code == 2
    assert "make evaluate-atlas" in capsys.readouterr().err


def test_only_adapter_changed_after_interrupted_join(release):
    release.check_attempt("57b7ec1d113290562d29652f4d11a5e6fabb85c4113a2f4475634083eeaee7f0")


@pytest.mark.parametrize(
    "name",
    ["error.txt", "atlas_inputs.py.txt", "fresh-first.json", "freeze.json", "../freeze.json"],
)
def test_attempt_tampering(release, tmp_path, name):
    import shutil

    directory = tmp_path / "attempt-1"
    shutil.copytree(release.inputs.DATA / "attempt-1", directory)
    shutil.copy(release.inputs.DATA / "freeze.json", tmp_path)
    path = directory / name
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError):
        release.check_attempt(
            "57b7ec1d113290562d29652f4d11a5e6fabb85c4113a2f4475634083eeaee7f0", tmp_path
        )
