"""The previous argument dispatch release is the tenth protected reference."""

from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import receiver_study

    return receiver_study


def test_score_protection(study):
    m = study.receiver_metrics
    assert m.REFERENCES == (
        "shipped",
        "async",
        "policy",
        "transfer",
        "http",
        "scope",
        "package",
        "batch",
        "exported",
        "arguments",
    )
    assert m.SLICES == ("stored", "validators", "superclass", "combined")
    row = dict(
        population="fresh",
        direct=["new"],
        orders={a: ["u", "m"] for a in m.ARMS},
        labels={"new": "affected", "x": "affected", "u": "uncertain", "m": "unaffected"},
        weaker=[],
    )
    row["orders"]["combined"] = ["x", "u"]
    assert m.decision({"a": row}, True)["eligible"]
    assert not m.decision({"a": row}, False)["eligible"]
    row["orders"]["arguments"] = ["x", "u", "m"]
    assert not m.decision({"a": row}, True)["eligible"]
    assert m.table(row, "unchanged", "all")["comparisons"]["arguments-combined"]["precision_win"]
    row["orders"]["combined"] = ["x"]
    assert m.decision({"a": row}, True)["protected_losses"]


def test_resource_gate(study):
    b = study.benchmark_receivers
    assert len(b.ARMS) == 11 and set(b.ARMS[:-1]) == set(study.receiver_metrics.REFERENCES)
    trial = {
        cid: dict(samples={a: [dict(ns=100, peak=100) for _ in range(22)] for a in b.ARMS})
        for cid in b.LIMITS
    }
    assert all(v["passed"] for v in b.assess(trial).values())
    for row in trial["riprova_timeout"]["samples"]["arguments"]:
        row["ns"] = 83
    assert not b.assess(trial)["riprova_timeout"]["passed"]
    trial["traitlets"]["samples"]["combined"].pop()
    with pytest.raises(ValueError):
        b.assess(trial)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("hazard", ["mangling", "decorator"])
def test_release_rejects_ambiguous_stored_binding(study, side, hazard):
    from codeimpact.models import AnalysisRequest
    from scripts import evaluate_receiver_dispatch as release

    files = {
        "test_client.py": "from lib import Reader\nload = Reader.read\n"
        "def test_reads(): assert load('x')\n",
        "lib.py": "class Reader:\n    @classmethod\n"
        "    def read(cls, text): return cls.handle(text)\n"
        "    @classmethod\n    def handle(cls, text): return len(text)\n",
    }
    pair = AnalysisRequest.model_validate({key: {"files": files} for key in ("base", "head")})
    path = ["test_client.py::test_reads", "lib.py::Reader.read", "lib.py::Reader.handle"]
    proof = {key: {"path": path.copy()} for key in ("before", "after")}
    release.check_binding(pair, proof)
    revision = getattr(pair, side)
    if hazard == "mangling":
        revision.files["lib.py"] = files["lib.py"].replace("def read", "def __read")
        revision.files["test_client.py"] = files["test_client.py"].replace(
            "Reader.read", "Reader.__read"
        )
        proof["before" if side == "base" else "after"]["path"][1] = "lib.py::Reader.__read"
    else:
        revision.files["lib.py"] = files["lib.py"].replace(
            "class Reader:\n",
            "class Reader:\n    @classmethod\n    def classmethod(cls, f): return f\n",
        )
    with pytest.raises(ValueError, match="stored method"):
        release.check_binding(pair, proof)


def test_seal_integrity(study, tmp_path, monkeypatch):
    monkeypatch.setattr(study, "DATA", tmp_path)
    monkeypatch.setattr(study, "manifest", lambda: {"code": "new"})
    monkeypatch.setattr(study, "source_pin", lambda: {"labels": "draft"})
    for f, fn in (("freeze.json", study.manifest), ("sources.json", study.source_pin)):
        (tmp_path / f).write_bytes(study.serialize(fn()))
    args = [study.digest(tmp_path / f) for f in ("freeze.json", "sources.json")]
    study.seals(*args)
    monkeypatch.setattr(study, "source_pin", lambda: {"labels": "changed"})
    with pytest.raises(ValueError):
        study.seals(*args)


def test_search_protocol(study):
    from scripts import receiver_screen as screen

    assert len(screen.projects()) == 56
    assert screen.CAP == {"stored": 2, "receiver": 2}
    with pytest.raises(ValueError):
        screen.check_search({"repositories": [], "selected": []})


def test_verified_capture(study):
    from scripts import receiver_screen as screen

    summary = screen.verify()
    assert summary["eligible"] == 3
    assert summary["labels"] == {"affected": 22, "unaffected": 12}
    ledger = screen.budget.read(screen.DATA, "search.json")
    cid = ledger["selected"][1]
    pin, row = screen.check_search(ledger)[0][cid]
    case = screen.budget.read(screen.DATA, cid + ".json")
    note = screen.annotations(cid)
    case["review_data"]["base"][row["review"]["fixtures"][0]] += " "
    with pytest.raises(ValueError, match="Fixture git mismatch"):
        screen.check_case(cid, pin, row, case, note)
    row["review"]["decision"] = "skipped"
    with pytest.raises(ValueError):
        screen.check_search(ledger)


def test_withheld_evidence_and_isolation(study):
    from scripts.compare_receivers import inspect_case

    witness = dict(evidence_edges=["e"], evidence_path=["x", "y"])
    row = dict.fromkeys(
        (
            "public",
            "registry",
            "batch_ledger",
            "formatter",
            "ledger",
            "factory",
            "prior_added",
            "arguments",
            "prior_withheld",
            "added",
            "witnesses",
        ),
        {},
    )
    row.update(
        labels={"x": "unaffected"},
        direct=[],
        changes=[],
        edges={"e": "site"},
        orders={
            k: [] if k in {"superclass", "combined"} else ["x"] for k in study.receiver_metrics.ARMS
        },
        receivers={
            "x": {
                "slice": "superclass",
                "reason": "other receiver",
                "before": {"receivers": []},
                "after": {"receivers": []},
            }
        },
        withheld={"x": witness},
    )

    def detail(arm):
        return inspect_case(row, "arguments", arm, "unchanged", "1", "x")["test"]

    assert detail("combined")["withheld"] == witness
    assert detail("combined")["witness"] is None
    assert detail("combined")["edges"] == ["site"]
    assert detail("validators")["witness"] == witness
    assert detail("validators")["withheld"] is None
    assert detail("combined")["receivers"]["after"] == {"receivers": []}
