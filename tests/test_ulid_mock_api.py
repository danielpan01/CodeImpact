"""Keep fixture-source observations distinct from the scored graph."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_ulid_mock_api")


@pytest.fixture
def case(gate):
    return gate.budget.read(gate.ulid.DATA, "case.json")


def test_frozen_receiver_audit(gate):
    result = gate.replay(reverse=True)
    assert result["runtime"] == "unmeasured"
    traces = result["sources"]
    base = traces["shared_base"]
    projected = traces["production_only_head"]
    head = traces["full_head"]
    for name in ("mock_api", "mock_provider", "calls"):
        assert base[name] == projected[name]
    assert base["Api.new"]["range"] == [51, 63]
    assert projected["Api.new"] == head["Api.new"]
    assert projected["Api.new"]["range"] == [51, 62]
    assert "new" not in base["provider_methods"]["base.Provider"]
    assert projected["provider_methods"]["base.Provider"]["new"] == [20, 29]
    assert not projected["provider_new_explicitly_configured"]
    assert head["provider_new_explicitly_configured"]
    assert head["calls"][gate.NEW]["statements"][0]["line"] == 64

    isolated = result["whole_head"]["production_only"]
    for sid, rank, line in zip(gate.OLD, (13, 14), (71, 62), strict=True):
        assert projected["calls"][sid]["statements"][0] == {"line": line, "text": "mock_api.new()"}
        row = isolated["witnesses"][sid]
        assert (row["rank"], row["score"], row["path_revision"]) == (rank, 40, "both")
        assert row["evidence_path"] == [
            sid,
            gate.CLIENT + "::<module>",
            "ulid/__init__.py::<module>",
        ]
        first, second = [isolated["graph_edges"][eid] for eid in row["evidence_edges"]]
        assert (first["kind"], second["kind"]) == ("module", "import")
        for side in ("before", "after"):
            assert second[side][0]["location"]["line"] == 9
    assert isolated["budgets"]["10"]["missed_affected"] == gate.OLD
    assert isolated["uncapped"]["fn"] == 0
    full = result["whole_head"]["full"]
    assert all(full["changes"][sid]["status"] == "removed" for sid in gate.OLD)
    replacement = full["witnesses"][gate.NEW]
    assert (replacement["rank"], replacement["score"], replacement["path_revision"]) == (
        1,
        90,
        "after",
    )
    assert replacement["evidence_path"] == [gate.NEW]


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    ("path", "addition", "error"),
    [
        ("tests/test_api_api.py", "@pytest.fixture(name='mock_api')\ndef other(): pass", "fixture"),
        ("tests/test_api_api.py", "@pytest.fixture\ndef mock_provider(): pass", "fixture"),
        ("tests/conftest.py", "@pytest.fixture\ndef mocker(): pass", "fixture"),
        ("tests/test_api_api.py", "Api.new = replacement", "Api"),
        ("ulid/api/api.py", "Api.new = replacement", "Api"),
    ],
)
def test_ambiguous_setup_or_method_replacement(gate, case, side, path, addition, error):
    snapshot = getattr(AnalysisRequest(**case["inputs"]), side)
    snapshot.files[path] += "\n" + addition + "\n"
    origin = gate.BASE if side == "base" else gate.HEAD
    with pytest.raises(ValueError, match=error):
        gate.trace(snapshot, production=origin, tests=origin)


def test_reject_intervening_replacement_at_call(gate, case):
    snapshot = AnalysisRequest(**case["inputs"]).base
    snapshot.files[gate.CLIENT] = snapshot.files[gate.CLIENT].replace(
        "    mock_api.new()", "    mock_api.new = other\n    mock_api.new()", 1
    )
    # The attribute write already invalidates the module's mock_api binding.
    with pytest.raises(ValueError, match="ambiguous function binding"):
        gate.trace(snapshot, production=gate.BASE, tests=gate.BASE)


def test_reject_replaced_method_body(gate, case):
    snapshot = AnalysisRequest(**case["inputs"]).head
    snapshot.files[gate.OWNER] = snapshot.files[gate.OWNER].replace(
        "self.provider.new()", "replacement()"
    )
    with pytest.raises(ValueError, match="dispatch in new"):
        gate.trace(snapshot, production=gate.HEAD, tests=gate.HEAD)


@pytest.mark.parametrize("drift", ["commit", "parent", "tests", "method"])
def test_reject_revision_drift(gate, case, drift):
    full = AnalysisRequest(**case["inputs"])
    isolated = full.model_copy(deep=True)
    isolated.head.files = full.base.files | {
        p: t for p, t in full.head.files.items() if p.startswith("ulid/")
    }
    commit = case["revisions"]["head"]["receipt"]["commit"]
    if drift == "commit":
        commit["sha"] = gate.BASE
    elif drift == "parent":
        commit["parents"][0]["sha"] = gate.HEAD
    elif drift == "tests":
        isolated.head.files[gate.CLIENT] = full.head.files[gate.CLIENT]
    else:
        isolated.head.files[gate.OWNER] = full.base.files[gate.OWNER]
    with pytest.raises(ValueError, match="Revision|Projection"):
        gate.sources(case, {"full": full, "production_only": isolated})


def test_reject_receipt_change(gate, monkeypatch, tmp_path):
    (tmp_path / "audit.json").write_bytes((gate.DATA / "audit.json").read_bytes() + b" ")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()
