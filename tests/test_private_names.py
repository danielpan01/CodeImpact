"""Private identifiers in an inherited decorator path and an earlier guard."""

from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_raw_keyword_is_not_a_private_parameter():
    from scripts import evaluate_package_safety as packages
    from scripts.check_prism import original

    sid, pair = original("child")
    for rev in (pair.base, pair.head):
        rev.files["shop/aux.py"] = "class Adapter:\n def __init__(self): pass\n"
        rev.files.pop("shop/Shelf.py")
        rev.files["shop/store.py"] = rev.files["shop/store.py"].replace(
            "connect(self)", "connect(self, __role)"
        )
        rev.files["test_storage.py"] = rev.files["test_storage.py"].replace(
            "connect()", "connect(__role='ok')"
        )
    inputs, runner = packages.parent(sid, pair)
    prior = packages.compare(*inputs, **runner)
    assert prior["order"] == [sid] and prior["checks"][sid]["action"] == "keep"
    from scripts import evaluate_private_names as names

    result = names.compare(pair, inputs[1], prior, inputs[4], {}, **runner)
    assert not result["order"]
    assert result["checks"][sid]["reason"] == "private keyword mismatch"


@pytest.mark.parametrize(
    "owner,parameter,argument,reason",
    [
        ("Shelf", "__role", "'ok'", "verified"),
        ("Shelf", "__role__", "__role__='ok'", "verified"),
        ("Shelf", "_role", "_role='ok'", "verified"),
        ("_", "__role", "__role='ok'", "verified"),
        ("_Rack", "__role", "__role='ok'", "private keyword mismatch"),
        ("Depot", "__tag", "__tag='ok'", "private keyword mismatch"),
        ("Shelf", "__role='ok', **kwargs", "_Shelf__role='bad'", "private keyword mismatch"),
        ("Shelf", "__role, _Shelf__role", "'ok','bad'", "duplicate parameter after mangling"),
        ("Shelf", "__role", "**{'__role':'ok'}", "unsupported: Expanded private call"),
        ("Shelf", "__role", "*['ok']", "unsupported: Expanded private call"),
    ],
)
def test_names_and_unverified_arguments(owner, parameter, argument, reason):
    from scripts import evaluate_private_names as names

    sid, pair = names.example(argument, parameter=parameter, owner=owner)
    inputs, args = names.positive(sid, pair)
    result = names.compare(*inputs, **args)
    assert result["checks"][sid]["reason"] == reason
    assert result["order"] == ([sid] if reason == "verified" else [])
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert result == names.compare(*inputs, **args)


@pytest.mark.parametrize("label", ["__role=", ""])
def test_forwarded_private_parameter(label):
    from scripts import evaluate_private_names as names

    sid, pair = names.example("")
    for snap in (pair.base, pair.head):
        snap.files["shop/store.py"] = snap.files["shop/store.py"].replace(
            " def connect(self, __role):",
            f" def connect(self): return self.next({label}'ok')\n def next(self, __role):",
        )
    inputs, args = names.positive(sid, pair)
    result = names.compare(*inputs, **args)
    assert result["checks"][sid]["reason"] == ("private keyword mismatch" if label else "verified")
    calls = result["receipts"][sid]["head"]["facts"]
    assert calls[1]["parameters"][1][:2] == ["__role", "_Shelf__role"]
    assert calls[1]["call"][0] == 2 and calls[1]["declaration"][0] == 3


@pytest.mark.parametrize("collision", [True, False])
@pytest.mark.parametrize("owner", ["T", "_Team"])
def test_last_local_write_and_relative_order(collision, owner):
    from dataclasses import replace

    from scripts import check_prism
    from scripts import evaluate_private_names as names

    sid, pair = check_prism.original("reproduce")
    sid = sid.replace("T.", owner + ".")
    key = "_" + owner.lstrip("_") + "__role"
    for snap in (pair.base, pair.head):
        source = snap.files["test_book.py"].replace("class T(", "class " + owner + "(")
        snap.files["test_book.py"] = source.replace("_T__role", key if collision else "unrelated")
    (pair, old, prior, adds, cuts), args = names.guard(sid, pair)
    kinds = dict(first="resolved", last="conservative")
    old = replace(old, order=("first", sid, "last"), evidence=kinds | old.evidence)
    prior = dict(order=["first", "last"], categories=kinds)
    result = names.compare(pair, old, prior, adds, cuts, **args)
    assert result["order"] == (list(old.order) if collision else prior["order"])
    assert result["categories"] == (old.evidence if collision else kinds)
    assert result["checks"][sid]["reason"] == (
        "private local overwritten" if collision else "verified"
    )
    events = result["receipts"][sid]["base"]["facts"]["events"]
    assert [e["action"] for e in events] == ["write", "write", "callee", "read"]
    assert events[0]["key"] == events[-1]["key"] == key
    assert events[-1]["previous"] == events[int(collision)]["site"]


def test_checker_does_not_consult_producer_and_rejects_mutations(monkeypatch):
    from scripts import (
        evaluate_private_names as names,
    )
    from scripts import (
        private_names as producer,
    )
    from scripts import (
        private_names_check as checker,
    )

    sid, pair = names.example("'ok'")
    inputs, args = names.positive(sid, pair)
    proof = names.compare(*inputs, **args)["receipts"][sid]

    def forbidden(*args, **kwargs):
        raise AssertionError("Verifier called producer")

    for name in ("factories", "runtime_key", "propose"):
        monkeypatch.setattr(producer, name, forbidden)

    def project(receipts, runner=args):
        return checker.project(*inputs, receipts, **runner)

    assert project({sid: proof})["order"] == [sid]
    assert not project({})["order"]
    for bad in (
        None,
        {},
        {"verified": True},
        dict(proof, claim="forged"),
        dict(proof, base=proof["head"]),
    ):
        assert not project({sid: bad})["order"]
    for side in ("base", "head"):
        for field in (
            "parameters",
            "keywords",
            "positional",
            "owner",
            "call",
            "declaration",
            "step",
        ):
            altered = deepcopy(proof)
            altered[side]["facts"][0][field] = "forged"
            assert not project({sid: altered})["order"]
        for mutate in (
            lambda data: data["facts"].clear(),
            lambda data: data["facts"][0]["parameters"].reverse(),
            lambda data: data["facts"][0]["parameters"][1].__setitem__(1, "__role"),
            lambda data: data.update(commit="bogus"),
        ):
            altered = deepcopy(proof)
            mutate(altered[side])
            assert not project({sid: altered})["order"]
        missing = deepcopy(args)
        missing["revisions"][side] = None
        assert not project({sid: proof}, missing)["order"]
    mixed = dict(args, revisions=dict.fromkeys(("base", "head"), args["revisions"]["base"]))
    assert not project({sid: proof}, mixed)["order"]
    pair.head.files["test_storage.py"] = pair.head.files["test_storage.py"].replace(
        "'ok'", "__role='ok'"
    )
    assert not project({sid: proof})["order"]


def test_unsupported_cut_restores_and_preserves_witness():
    from scripts import check_prism
    from scripts import evaluate_private_names as names
    from scripts import private_names_check as checker

    sid, pair = check_prism.original("reproduce")
    for snap in (pair.base, pair.head):
        snap.files["test_book.py"] = snap.files["test_book.py"].replace("_T__role", "unrelated")
    inputs, args = names.guard(sid, pair)
    row = names.compare(*inputs, **args)
    assert not row["order"]
    corrupted = deepcopy(row["receipts"])
    corrupted[sid]["head"]["facts"]["events"][-1]["previous"] = None
    for proof in ({}, corrupted):
        restored = checker.project(*inputs, proof, **args)
        assert restored["order"] == [sid] and restored["categories"][sid] == "resolved"
        assert restored["checks"][sid]["reason"].startswith("unsupported")


def test_controls_repeat_in_both_directions():
    from scripts.evaluate_private_names import examples

    first = examples(False, None)
    assert first == examples(True, None)
    assert first["keyword"]["candidate"] == []
    assert first["local"]["action"] == "restore"
    assert first["positional"]["candidate"] == first["keyword"]["prior"]
