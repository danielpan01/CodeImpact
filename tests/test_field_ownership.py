"""Inert field reads and writes on verified predecessor snapshots."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_registration_can_read_a_different_receiver():
    from scripts import evaluate_private_names as names
    from scripts.evaluate_field_ownership import example

    sid, pair = example("other", local=True)
    inputs, runner = names.positive(sid, pair)
    prior = names.compare(*inputs, **runner)
    assert prior["order"] == [sid] and sid not in inputs[1].order
    from scripts import evaluate_field_ownership as fields

    result = fields.compare(pair, inputs[1], prior, inputs[3], {}, **runner)
    assert not result["order"]
    assert result["checks"][sid]["reason"] == "different registration receiver"


@pytest.mark.parametrize("side", ["base", "head", "both", "neither"])
@pytest.mark.parametrize("rename", [True, False])
def test_value_belongs_to_allocation_not_parameter_spelling(side, rename):
    from scripts import evaluate_field_ownership as fields

    sid, pair = fields.example(initializer="owner" if rename else "this")
    for key in ("base", "head"):
        rev = getattr(pair, key)
        if side in (key, "both"):
            rev.files["shop/store.py"] = (
                rev.files["shop/store.py"]
                .replace("provide(self,", "provide(other,")
                .replace("scope=Scope):", "scope=Scope, self=None):")
            )
        if rename:
            rev.files = {
                p: s.replace("Shelf", "Rack").replace("provide(", "register(")
                for p, s in rev.files.items()
            }
    inputs, runner = fields.prepare(sid, pair)
    result = fields.compare(*inputs, **runner)
    assert result["checks"][sid]["reason"] == (
        "verified" if side == "neither" else "different registration receiver"
    )
    assert result["order"] == ([sid] if side == "neither" else [])
    for key in ("base", "head"):
        reg = result["receipts"][sid][key]["registration"]
        assert reg["initializer"][0] == ("owner" if rename else "this")
        assert reg["call"][0] == 3 and reg["allocation"][0] == "conftest.py::<module>"
        assert [s["step"] for s in reg["sites"]] == list(range(6))
        for event in reg["sites"]:
            if side in (key, "both"):
                assert event["write"] is None
            else:
                assert event["write"][0] == (4 if event["field"] == "providers" else 5)
    for rev in (pair.base, pair.head):
        rev.files = dict(reversed(rev.files.items()))
    assert result == fields.compare(*inputs, **runner)


def test_map_items_do_not_replace_receiver_fields():
    from scripts import evaluate_field_ownership as fields

    sid, pair = fields.example()
    for snap in (pair.base, pair.head):
        snap.files["test_storage.py"] = snap.files["test_storage.py"].replace(
            "provide(feature)", "provide(feature, aliases=('a', 'b'))"
        )
    inputs, args = fields.prepare(sid, pair)
    result = fields.compare(*inputs, **args)
    assert result["order"] == [sid]
    sites = result["receipts"][sid]["head"]["registration"]["sites"]
    assert [s["action"] for s in sites] == ["read"] * 4 + ["item store"] * 2
    assert [s["write"] for s in sites[:2]] == [s["write"] for s in sites[-2:]]


def test_detached_evidence_never_supports_a_call(monkeypatch):
    from copy import deepcopy

    from scripts import (
        evaluate_field_ownership as fields,
    )
    from scripts import (
        field_ownership,
        meridian_ownership,
    )
    from scripts import (
        field_ownership_check as check,
    )

    sid, pair = fields.example()
    inputs, args = fields.prepare(sid, pair)
    proof = fields.compare(*inputs, **args)["receipts"][sid]

    def forbidden(*args, **kwargs):
        raise AssertionError("Consulted forward evidence")

    for method in ("propose", "holders", "registration"):
        monkeypatch.setattr(field_ownership, method, forbidden)
    monkeypatch.setattr(meridian_ownership, "inspect", forbidden)

    def project(receipts, runner=args):
        return check.project(*inputs, receipts, **runner)["order"]

    assert project({sid: proof}) == [sid]
    assert not project({})
    for bad in (
        None,
        {"verified": True},
        dict(proof, head=proof["base"]),
        dict(proof, test="wrong"),
    ):
        assert not project({sid: bad})
    for side in ("base", "head"):
        for k in (
            "allocation",
            "initializer",
            "parameter",
            "receiver",
            "call",
            "method",
            "owner",
            "sites",
        ):
            altered = deepcopy(proof)
            del altered[side]["registration"][k]
            assert not project({sid: altered})
        for k in ("write", "action", "step", "site", "field", "name"):
            altered = deepcopy(proof)
            altered[side]["registration"]["sites"][0][k] = "forged"
            assert not project({sid: altered})
        altered = deepcopy(proof)
        altered[side]["registration"]["sites"].reverse()
        assert not project({sid: altered})
        bad = deepcopy(args)
        bad["revisions"][side] = None
        assert not project({sid: proof}, bad)
    assert not project(
        {sid: proof},
        dict(args, revisions=dict.fromkeys(("base", "head"), args["revisions"]["base"])),
    )
    pair.head.files["shop/store.py"] += "\n"
    assert not project({sid: proof})


@pytest.mark.parametrize("base", ["", "(object)", "(Base)", "(Mid)"])
def test_inherited_assignment_is_not_necessarily_a_separate_object(base):
    from scripts import field_ownership, field_ownership_check, meridian_ownership, meridian_recheck

    src = (
        "class Base:\n def __init__(this, job=None): this.run=job\n"
        "class Mid(Base): pass\n"
        f"class Task{base}:\n def run(self): return 2\n"
        "def test_case():\n t=Task()\n t.run()\n"
    )
    files = {"jobs.py": src}
    args = (files, "jobs.py::test_case", "prefix", "jobs.py", ())
    before = meridian_ownership.inspect(*args)
    other = meridian_recheck.inspect(*args)
    assert before == other and before["blocked"] is None
    records, issues = field_ownership_check.holders(files, other)
    assert records == field_ownership.holders(files, before)
    assert records[0]["owner"] == "jobs.py::Base"
    assert records[0]["methods"][0]["owner"] == "jobs.py::Task"
    assert bool(issues) == (base in ("(Base)", "(Mid)"))


def withdrawal(inherits=False):
    from scripts import check_prism, meridian_engine

    sid, pair = check_prism.original("observer")
    for rev in (pair.base, pair.head):
        path = "src/books/io.py"
        rev.files[path] = rev.files[path].replace(
            "def snapshot(): return open(__file__).read()",
            "class Box:\n def __init__(this, path): this.path=path\n"
            + ("class Task(Box):\n def path(self): return 1\n" if inherits else "")
            + "def snapshot(): return open('data.txt').read()",
        )
    old, atlas = check_prism.control(pair, sid)
    args = check_prism.authored_runner(pair)
    horizon, prism = meridian_engine.ancestors(
        pair, old, (sid,), atlas, None, None, **args, cold=True
    )
    opts = dict(previous=horizon, prism=prism, **args)
    m = meridian_engine.infer(pair, old, (sid,), atlas, **opts)
    meridian_engine.verify(pair, old, (sid,), atlas, m, **opts)
    prior = dict(order=m["orders"]["combined"], categories=m["categories"]["combined"])
    assert sid in old.order and sid not in prior["order"]
    return sid, (pair, old, prior, {}, {sid: horizon["decisions"][sid]}), args


@pytest.mark.parametrize("inherits", [False, True])
def test_unsupported_cut_restores_original_rank_and_kind(inherits):
    from dataclasses import replace

    from scripts import evaluate_field_ownership as fields
    from scripts import field_ownership_check as check

    sid, (pair, old, prior, adds, cuts), args = withdrawal(inherits)
    kinds = {"before": "resolved", "after": "conservative"}
    old = replace(old, order=("before", sid, "after"), evidence=old.evidence | kinds)
    prior = dict(order=list(kinds), categories=kinds)
    inputs = pair, old, prior, adds, cuts
    result = fields.compare(*inputs, **args)
    assert result["checks"][sid]["reason"] == (
        "method owner may inherit field" if inherits else "verified"
    )
    assert result["order"] == (list(old.order) if inherits else list(kinds))
    proof = result["receipts"][sid]
    proof["base"]["holders"][0]["receiver"] = "other"
    for evidence in ({}, {sid: proof}):
        restored = check.project(*inputs, evidence, **args)
        assert restored["order"] == list(old.order) and restored["categories"] == old.evidence
        assert restored["checks"][sid]["reason"].startswith("unsupported")


def test_repeated_assignment_loses_unique_write():
    from scripts import field_ownership_check, meridian_recheck

    files = {
        "job.py": (
            "class Box:\n def __init__(self,first,last):\n"
            "  self.path=first\n  self.path=last\nopen(p)"
        )
    }
    inv = meridian_recheck.inspect(files, "job.py::test", "bypass", "job.py", ())
    with pytest.raises(ValueError, match="Repeated initializer write"):
        field_ownership_check.holders(files, inv)


def test_replay_in_both_input_orders():
    from scripts.evaluate_field_ownership import examples

    report = examples(False, None)
    assert report == examples(True, None)
    assert report["bound"]["action"] == "keep"
    assert report["different"]["action"] == "withhold"
