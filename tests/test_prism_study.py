import copy
from itertools import chain
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def source(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def example():
    from scripts.prism_inputs import ARMS

    row = dict(
        labels=dict(a="affected", b="uncertain", c="unaffected", d="affected", e="unclassified"),
        direct=["a"],
        population="prism-general",
        repository="example/a",
        decisions={},
        vetoes={},
        safety={},
        orders={},
        categories={},
        reference=dict(reference=dict(reference=dict(prior_exclusions=[], weaker=[]))),
    )
    for key in ARMS:
        row["orders"][key] = list("abced" if key == "combined" else "abce")
        row["categories"][key] = {
            s: "direct" if s == "a" else "resolved" for s in row["orders"][key]
        }
    return row


def test_occupied_budget():
    from scripts import prism_metrics as metrics

    m = metrics.matrix(example())
    r = metrics.view(m, "combined", "unchanged", "1")
    assert r["picks"] == ["b"] and r["tp"] == 0 and r["uncertain_selected"] == 1
    assert r["precision"]["value"] is None and r["recall"]["value"] == 0
    assert metrics.view(m, "combined", "whole_head", "1")["picks"] == ["a"]
    assert metrics.view(m, "combined", "unchanged", "all")["first_affected_rank"] == 4
    assert metrics.view(m, "combined", "unchanged", "3")["picks"] == list("bce")
    assert metrics.view(m, "combined", "unchanged", "3")["unclassified_selected"] == 1


def test_strict_same_case_and_cut():
    from scripts import prism_metrics as metrics

    a = example()
    b = copy.deepcopy(a)
    b["repository"] = "example/b"
    cases = {"a": a, "b": b}

    def result():
        return metrics.gate(
            cases, {cid: metrics.matrix(c) for cid, c in cases.items()}, set(cases), "combined"
        )

    assert result()["strict_fresh_gains"]
    a["orders"]["horizon"] = b["orders"]["atlas"] = list("abced")
    a["categories"]["horizon"] = b["categories"]["atlas"] = dict(a["categories"]["combined"])
    assert not result()["strict_fresh_gains"]
    a["orders"]["combined"].remove("b")
    del a["categories"]["combined"]["b"]
    assert result()["protected_losses"]


def test_first_reservation_precedes_prediction(tmp_path):
    from scripts import evaluate_prism

    path = tmp_path / "first"

    def interrupt():
        assert path.is_file()
        raise RuntimeError("interruption")

    with pytest.raises(RuntimeError):
        evaluate_prism.reserve(path, interrupt)
    with pytest.raises(FileExistsError):
        evaluate_prism.reserve(path, lambda: None)


def test_timing_schedule():
    from scripts import benchmark_prism as timing

    warm, *samples = timing.schedule()
    assert len(warm) == len(set(warm)) == 17 and len(samples) == 34
    assert len(list(chain.from_iterable(samples))) == 578
    assert all(samples[i] == samples[i + 17][::-1] for i in range(17))
    for pos in range(17):
        for k in warm:
            assert sum(s[pos] == k for s in samples) == 2
    assert timing.time_pass(120, 100, 20)
    assert not timing.time_pass(120000001, 100000000, 20)


@pytest.mark.parametrize(
    "paths",
    [
        ["pkg.py", "pkg/__init__.py"],
        ["src/stuff.py", "stuff.py"],
        ["src/__init__.py", "__init__.py"],
        ["a.b.py", "a/b.py"],
        ["a/src/v.py", "src/a/src/v.py"],
        [".x.py", "x.py"],
        [".py", "__init__.py"],
        ["src.py", "src/src.py"],
    ],
)
def test_fast_layout_matches_production(paths):
    from codeimpact.analyzer import module_name
    from scripts.prism_events import groups

    expected = {}
    for p in sorted(paths):
        expected.setdefault(module_name(p), []).append(p)
    assert groups(paths) == expected


def test_abstention_is_not_a_claim():
    from scripts import check_prism, prism_engine

    sid, pair = check_prism.original("starred")
    old, prior = check_prism.control(pair, sid)
    result = prism_engine.infer(pair, old, (sid,), prior)
    assert not set(result["unsupported"]) & result["decisions"].keys()
    # No extra edge can be fabricated by writing a blocker.
    result["unsupported"][sid] = "Something went wrong"
    with pytest.raises(ValueError):
        prism_engine.verify(pair, old, (sid,), prior, result)


def test_manifest_requires_named_inputs(tmp_path):
    from scripts.evaluate_prism import required_files

    with pytest.raises(ValueError, match="Missing"):
        required_files([tmp_path / "absent"])


def test_same_signature_different_workload(monkeypatch):
    from scripts import benchmark_prism as timing

    old = dict(input_sha256="one", hashes={"combined": {"digest": 3}})
    case = dict(
        input_sha256="one",
        hashes={"horizon": {"digest": 3}, "combined": {"parent": {"digest": 3}, "prism": "f" * 64}},
    )
    monkeypatch.setattr(timing, "signature", lambda c: "f" * 64)
    timing.compare(case, old, dict(inputs_sha256="one"))
    with pytest.raises(ValueError):
        timing.compare(case, old, dict(inputs_sha256="two"))


def test_two_positive_projects_cannot_substitute_for_panel():
    from scripts import prism_metrics as metrics

    a, b = example(), example()
    b["repository"] = "example/b"
    cases = {"a": a, "b": b}
    result = metrics.gate(
        cases, {i: metrics.matrix(v) for i, v in cases.items()}, set(cases), "combined"
    )
    assert result["fresh_benefits"] and "Insufficient prospective coverage" in result["blockers"]


def test_empty_first_cannot_start_replay(monkeypatch, tmp_path):
    from scripts import evaluate_prism as study

    monkeypatch.setattr(study, "DATA", tmp_path)
    (tmp_path / "freeze.json").write_text("{}")
    (tmp_path / "fresh-first.json").write_bytes(b"")

    def unexpected(*args, **kwargs):
        pytest.fail("Prediction attempted after interruption")

    monkeypatch.setattr(study, "observe", unexpected)
    with pytest.raises(ValueError):
        study.replay(record=True)


def test_independent_veto_survives_an_otherwise_passing_trial(monkeypatch):
    from scripts import verify_prism as auditor

    gates = {"source": {"resource_status": "pending", "blockers": []}}
    review = {"safe": False, "vetoes": {"example": {"veto": True}}}
    monkeypatch.setattr(auditor, "safety_review", lambda: review)
    monkeypatch.setattr(auditor, "checked", lambda *_: b"{}")
    monkeypatch.setattr(auditor.benchmark_prism, "verify", lambda *_: {"sample": {"passed": True}})
    decision = auditor.release({}, gates, "sample-trial")
    assert decision["review"] == review
    assert not decision["projections"]["source"]["eligible_for_review"]
    assert "Post-freeze safety veto" in decision["projections"]["source"]["blockers"]
    assert gates["source"] == {"resource_status": "pending", "blockers": []}
