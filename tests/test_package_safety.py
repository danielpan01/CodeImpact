"""Eager class imports may replace a package export before a consumer binds it."""

from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def example(body, **options):
    from scripts.evaluate_package_safety import example as control

    return control(body, **options)


def parent(sid, pair):
    from scripts.evaluate_package_safety import parent as replay_parent

    return replay_parent(sid, pair)


def test_inherited_passes_miss_an_eager_import():
    from scripts import check_prism, meridian_engine, prism_events, prism_guard

    sid, pair = example("import shop.Shelf")
    old, atlas = check_prism.control(pair, sid)
    args = check_prism.authored_runner(pair)
    prior = meridian_engine.infer(pair, old, (sid,), atlas, **args)
    meridian_engine.verify(pair, old, (sid,), atlas, prior, **args)
    assert prior["orders"]["combined"] == [sid] and sid not in old.order
    files = pair.head.files
    assert prism_events.resolve(files, "conftest.py").names["Shelf"] == "shop/store.py::Shelf"
    prism_guard.check_import(files, "conftest.py", "Shelf", "shop/store.py::Shelf")
    from scripts import package_safety

    timeline = package_safety.trace(files, "conftest.py", "head")
    assert timeline[-2]["value"] == "shop/Shelf.py::<module>"


@pytest.mark.parametrize(
    "body,action",
    [
        ("import shop.Shelf", "withhold"),
        ("from ..Shelf import Other", "withhold"),
        ("def later(self): import shop.Shelf", "keep"),
    ],
)
@pytest.mark.parametrize("rename", [True, False])
def test_eager_and_deferred(body, action, rename):
    from scripts.evaluate_package_safety import compare

    sid, pair = example(body, rename=rename)
    inputs, args = parent(sid, pair)
    result = compare(*inputs, **args)
    check = result["checks"][sid]
    assert check["action"] == action, check
    assert check["reason"] == ("verified" if action == "keep" else "replaced export"), check
    assert result["order"] == ([sid] if action == "keep" else [])
    assert result == compare(*deepcopy(inputs), **deepcopy(args))
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert result == compare(*inputs, **args)


@pytest.mark.parametrize(
    "handler,expected",
    [
        ("import shop.calculate", "shop/calculate.py::<module>"),
        ("class C:\n import shop.calculate", "shop/calculate.py::<module>"),
        ("class C:\n def later(self): import shop.calculate", "shop/impl.py::calculate"),
    ],
)
def test_entire_request_precedes_first_alias(handler, expected):
    from scripts import check_prism, package_safety, package_safety_check

    files = check_prism.fromlist()
    files["shop/handler.py"] = handler
    steps = package_safety.trace(files, "test_sale.py", "base")
    names = package_safety_check.verify_trace(files, "test_sale.py", "base", steps)
    assert names["test_sale.py"]["cost"] == expected
    assert steps[0]["members"] == [["calculate", "cost"], ["handler", None]]
    assert [e["key"] for e in steps[-2:]] == ["cost", "handler"]
    if "::<module>" in expected:
        [event] = [e for e in steps if e["action"] == "publish" and e["key"] == "calculate"]
        assert event["previous"] == "shop/impl.py::calculate"
        assert event["site_file"] == "shop/handler.py"
        assert event["owner"] == "shop/__init__.py"
        assert event["step"] < steps[-2]["step"]


def test_class_local_does_not_replace_module_local_or_publish_twice():
    from scripts import check_prism, package_safety, package_safety_check

    files = check_prism.fromlist()
    files["shop/handler.py"] = (
        "class C:\n import shop.calculate as temp\n import shop.calculate as repeat\n"
    )
    steps = package_safety.trace(files, "test_sale.py", "head")
    names = package_safety_check.verify_trace(files, "test_sale.py", "head", steps)
    assert "temp" not in names["shop/handler.py"]
    assert names["shop/handler.py::C"]["temp"] == "shop/calculate.py::<module>"
    assert sum(e["action"] == "publish" and e["key"] == "calculate" for e in steps) == 1


@pytest.mark.parametrize(
    "handler",
    [
        "class C:\n if ready: import shop.calculate",
        "class C:\n from shop import *",
        "class C:\n import shop.missing",
        "class C:\n import shop.handler",
        "class C:\n global value\n import shop.calculate",
        "class C:\n def later(self, v=load()): pass",
        "class C(Base):\n import shop.calculate",
    ],
)
def test_unsupported_initialization(handler):
    from scripts import check_prism, package_safety_check

    files = check_prism.fromlist()
    files["shop/handler.py"] = handler
    with pytest.raises(ValueError):
        package_safety_check.reconstruct(files, "test_sale.py", "base")


def test_missing_mutated_and_cross_revision_steps_veto_a_positive(monkeypatch):
    from scripts import package_safety, package_safety_check, prism_effects, prism_events

    sid, pair = example("import shop.store")
    inputs, args = parent(sid, pair)
    proof = package_safety.propose(pair, sid, inputs[4][sid], **args)

    def project(receipts, runner=args):
        return package_safety_check.project(*inputs, receipts, **runner)

    def forbidden(*args, **kwargs):
        raise AssertionError("Verifier consulted the forward pass")

    monkeypatch.setattr(prism_events.Timeline, "load", forbidden)
    monkeypatch.setattr(prism_effects, "premise", forbidden)
    monkeypatch.setattr(package_safety, "propose", forbidden)
    assert project({sid: proof})["order"] == [sid]
    assert not project({})["order"]
    assert not project({sid: {"verified": True}})["order"]
    for field in (
        "step",
        "revision",
        "owner",
        "site_file",
        "site",
        "action",
        "key",
        "value",
        "previous",
    ):
        altered = deepcopy(proof)
        event = next(e for e in altered["events"]["head"] if e["action"] == "publish")
        event[field] = "forged"
        assert not project({sid: altered})["order"], field
    for mutate in (
        lambda p: p["events"]["head"].pop(),
        lambda p: p["events"]["head"][0]["members"].clear(),
        lambda p: p["events"]["head"].reverse(),
        lambda p: p["events"].update(head=p["events"]["base"]),
        lambda p: p.update(claim="forged"),
        lambda p: p["commits"].update(head=p["commits"]["base"]),
        lambda p: p["sites"]["head"].update(allocation=[1, 0, 1, 1]),
    ):
        altered = deepcopy(proof)
        mutate(altered)
        assert not project({sid: altered})["order"]
    for bad in (
        None,
        {},
        {"head": args["revisions"]["head"]},
        dict.fromkeys(("base", "head"), args["revisions"]["base"]),
    ):
        assert not project({sid: proof}, dict(args, revisions=bad))["order"]
    pair.head.files["shop/hooks/__init__.py"] = "class Loader:\n import shop.Shelf\n"
    assert not project({sid: proof})["order"]


def test_only_head_replaced():
    from scripts.evaluate_package_safety import compare

    sid, pair = example("import shop.Shelf")
    pair.base.files["shop/hooks/__init__.py"] = (
        "class Loader:\n def later(self): import shop.Shelf\n"
    )
    inputs, args = parent(sid, pair)
    result = compare(*inputs, **args)
    assert not result["order"]
    check = result["checks"][sid]
    assert check["bindings"]["base"]["observed"] == "shop/store.py::Shelf"
    assert check["bindings"]["head"]["observed"] == "shop/Shelf.py::<module>"


def test_atlas_collision_restores_original_relative_order():
    from dataclasses import replace

    from scripts import check_prism
    from scripts.evaluate_package_safety import compare

    sid, pair = check_prism.original("atlas")
    old, atlas = check_prism.control(pair, sid)
    row = atlas["decisions"][sid]
    assert sid not in atlas["orders"]["combined"]
    kinds = {"first": "resolved", "last": "conservative"}
    old = replace(old, order=("first", sid, "last"), evidence={**kinds, **old.evidence})
    result = compare(
        pair,
        old,
        ["first", "last"],
        kinds,
        {},
        {sid: (row, {})},
        **check_prism.authored_runner(pair),
    )
    assert result["order"] == list(old.order)
    assert result["categories"] == old.evidence
    check = result["checks"][sid]
    assert check["action"] == "restore"
    assert "child" in check["detail"]


def test_detached_noncolliding_withdrawal_restores():
    from scripts import check_prism, horizon_package, package_safety, package_safety_check
    from scripts.atlas_core import Context

    sid, pair = check_prism.original("atlas")
    for snap in (pair.base, pair.head):
        for path in ("market/compute.py", "tests/test_volume.py"):
            snap.files[path] = snap.files[path].replace("apps", "measure")
    old, atlas = check_prism.control(pair, sid)
    row = atlas["decisions"][sid]
    runner = check_prism.authored_runner(pair)
    bindings = horizon_package.certificate(Context(pair), sid, row["before"]["target"])
    proof = package_safety.propose(pair, sid, row, **runner)

    def apply(receipt):
        return package_safety_check.project(
            pair, old, [], {}, {}, {sid: (row, bindings)}, {sid: receipt}, **runner
        )

    assert apply(proof)["checks"][sid]["action"] == "keep"
    assert apply(None)["order"] == [sid]
    proof["bindings"]["after"]["events"].pop()
    assert apply(proof)["order"] == [sid]
    bindings["after"]["events"].pop()
    assert apply(proof)["order"] == [sid]


def test_ambiguous_paths_and_limits():
    from scripts import check_prism, package_safety_check

    files = check_prism.fromlist()
    for changed in (
        {"shop/handler/__init__.py": "pass"},
        {"shop/handler.py": "class C:\n import shop.calculate\n" + " " * 150000},
        {"shop/handler.py": "class C:\n" + " import shop.calculate\n" * 520},
    ):
        with pytest.raises(ValueError):
            package_safety_check.reconstruct(files | changed, "test_sale.py", "head")


def test_demo_replays_both_directions():
    from scripts.evaluate_package_safety import examples

    report = examples(False, None)
    assert report == examples(True, None)
    assert report["eager"]["action"] == "withhold" and report["deferred"]["action"] == "keep"
    assert report["eager"]["candidate"] == []
    assert report["deferred"]["candidate"] == report["eager"]["meridian"]
