"""Restored fallback evidence belongs to the verified successor inventory."""

from copy import deepcopy
from pathlib import Path

import pytest

SID = "tests/test_reader.py::test_wrapped"


@pytest.fixture
def review_view(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.review_lifecycle_flow import review_view

    return review_view


@pytest.fixture
def restored():
    witness = dict(symbol=SID, kind="conservative", path_revision="both", evidence_edges=["e"])
    edges = {"e": [SID, "uses", "reader.py::<module>", [[1, 1, 1, 2]], [[1, 1, 1, 2]]]}
    return dict(
        lifecycle={SID: dict(action="retain", kind="fields", reason="Unverified annotation")},
        prior=dict(
            witnesses={},
            withheld={SID: deepcopy(witness)},
            receiver_witnesses={SID: deepcopy(witness)},
            receiver_edges=deepcopy(edges),
            edges={},
        ),
        witnesses={SID: witness},
        edges=edges,
        direct=[],
        orders={"source": [SID], "setup": [SID], "combined": [SID], "semantic": []},
    )


@pytest.mark.parametrize("arm", ["source", "setup", "combined"])
def test_restoration_in_every_slice(restored, arm, review_view):
    active, withheld, note, edges = review_view(restored, arm, SID)
    assert active is restored["witnesses"][SID]
    assert withheld is None
    assert note == restored["lifecycle"][SID]
    assert edges is restored["edges"]


@pytest.mark.parametrize("break_at", ["edges", "withheld", "receiver", "action", "direct", "kind"])
def test_reject_detached_restoration(restored, break_at, review_view):
    if break_at == "edges":
        restored["edges"]["e"][3].clear()
    elif break_at == "withheld":
        restored["prior"]["withheld"].clear()
    elif break_at == "receiver":
        restored["prior"]["receiver_witnesses"].clear()
    elif break_at == "action":
        restored["lifecycle"][SID]["action"] = "remove"
    elif break_at == "direct":
        restored["direct"].append(SID)
    else:
        restored["witnesses"][SID]["kind"] = "resolved"
    with pytest.raises(ValueError, match="restoration"):
        review_view(restored, "setup", SID)


@pytest.fixture
def history(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.review_lifecycle_flow import reference_view

    return reference_view


def test_show_exact_prior_suppression(restored, history):
    old = restored["prior"]
    old.update(
        semantic={SID: {"kind": "isolation", "action": "remove", "reason": "unused"}},
        receiver_withheld={},
    )
    active, withheld, note, edges = history("sample", restored, "semantic", SID)
    assert active is None
    assert withheld is old["withheld"][SID]
    assert note is old["semantic"][SID]
    assert edges is old["receiver_edges"]


def test_no_borrowed_edges_from_newer_engine(restored, history, monkeypatch):
    from scripts import export_semantic_comparison as archive

    monkeypatch.setattr(archive, "historical", lambda *args: (None, None))
    assert history("sample", restored, "shipped", SID) == (None, None, None, {})


def test_cli_verifies_explicit_materialization(monkeypatch, capsys, history):
    from scripts import compare_lifecycle_flow as cli
    from scripts import export_lifecycle_comparison as exporter

    def fail(cid, fast):
        assert cid == "example" and fast
        raise ValueError("Report identity mismatch")

    monkeypatch.setattr(exporter, "load_case", fail)
    with pytest.raises(SystemExit) as error:
        cli.main(["--case", "example", "--materialized"])
    assert error.value.code == 2
    assert "Report identity mismatch" in capsys.readouterr().err
