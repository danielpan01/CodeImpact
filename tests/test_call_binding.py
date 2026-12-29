"""A complete call can bind while the next operation still has no callable."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_expanded_string_cannot_supply_the_scope_constructor():
    from scripts import evaluate_field_ownership as fields

    sid, pair = fields.example()
    for rev in (pair.base, pair.head):
        rev.files["test_storage.py"] = "from unittest.mock import Mock\n" + rev.files[
            "test_storage.py"
        ].replace(
            " s.provide(feature)",
            " factory = Mock()\n s.provide(feature, factory=factory, **{'scope':'default'})",
        )
    inputs, runner = fields.prepare(sid, pair)
    prior = fields.compare(*inputs, **runner)
    assert prior["order"] == [sid] and sid not in inputs[1].order
    from scripts import evaluate_call_binding as calls

    row = calls.compare(pair, inputs[1], prior, inputs[3], {}, **runner)
    assert not row["order"]
    assert row["checks"][sid]["reason"] == "unverified scope provider"


def syntax(params, args, setup="", func="f"):
    import ast

    fn, test = ast.parse(f"def f({params}): pass\ndef test():\n{setup} {func}({args})\n").body
    return fn, test.body[-1].value, test


@pytest.mark.parametrize(
    "params, args, reason, name, index",
    [
        ("mode", "'bad', 1, wrong=2", "unexpected keyword", "wrong", 2),
        ("mode", "'bad', 1, mode=2", "multiple values", "mode", 2),
        ("mode", "1, mode=2, wrong=3", "multiple values", "mode", 1),
        ("mode", "1, wrong=3, mode=2", "unexpected keyword", "wrong", 1),
        ("mode", "1, 2, 3", "excess positional", None, 1),
        ("mode", "*[1, 2]", "excess positional", None, 1),
        ("mode", "mode=2, *[1]", "multiple values", "mode", 1),
        ("one, two, *, three", "two=1", "missing parameter", "one", None),
        ("mode=1, *, key", "", "missing parameter", "key", None),
        ("*, key", "1", "excess positional", None, 0),
        ("mode", "**{'x':1, 'mode':2}, mode=3", "duplicate expansion", "mode", 2),
        ("mode", "x=1, **{'x':2}", "duplicate expansion", "x", 1),
        ("mode", "**{'x':1}, **{'x':2}", "duplicate expansion", "x", 1),
        ("mode", "**{'bad key':2}", "unexpected keyword", "bad key", 0),
    ],
)
def test_first_rejection(params, args, reason, name, index):
    from scripts import call_binding, call_binding_check

    source = syntax(params, args)
    actual = call_binding.bind(*source)
    other, values = call_binding_check.reconstruct(*source)
    assert actual == other and not values and not actual["bindings"]
    assert actual["rejection"] == dict(
        reason=reason,
        name=name,
        index=index,
        site=actual["call"] if index is None else actual["inputs"][index]["site"],
    )


def test_inert_slots_distinguish_receiver_expansions_and_defaults():
    import ast

    from scripts import call_binding, call_binding_check

    source = syntax(
        "owner, mode, flag=None, *, extra",
        "*items, **kw",
        " items = ['ok']\n kw = {'extra':False}\n",
        "instance.f",
    )
    record = call_binding.bind(*source, receiver=True)
    check, values = call_binding_check.reconstruct(*source, receiver=True)
    assert check == record and record["rejection"] is None
    assert record["bindings"] == {"owner": 0, "mode": 1, "extra": 2, "flag": 3}
    assert [i["kind"] for i in record["inputs"]] == ["receiver", "star", "mapping", "default"]
    assert [i["origin"][0] for i in record["inputs"]] == [5, 3, 4, 1]
    assert [i["site"][0] for i in record["inputs"]] == [5, 5, 5, 1]
    assert ast.unparse(values["owner"]) == "instance" and values["extra"].value is False


@pytest.mark.parametrize(
    "params, args, setup",
    [
        ("x", "unknown(), wrong=2", ""),
        ("x", "wrong=0, x=edited()", ""),
        ("x", "*items", ""),
        ("x", "**inputs", " inputs = {}\n inputs = {}\n"),
        ("x", "**{**opts}", ""),
        ("x", "**{'x': 1, 'x': 2}", ""),
        ("x", "**{1: 'one'}", ""),
        ("x", "*[1, *xs]", ""),
        ("x", "x=1, x=2", ""),
        ("x", "**{'x': f()}", ""),
        ("x=edited()", "wrong=1", ""),
        ("x", ",".join(["**{}"] * 33), ""),
        ("x", "*[" + ",".join(["1"] * 33) + "]", ""),
        ("x, /", "x=1", ""),
        ("*xs", "1", ""),
        ("**xs", "x=1", ""),
        ("x", ",".join(["1"] * 33), ""),
        (",".join(f"a{i}" for i in range(33)), "", ""),
    ],
)
def test_unverified_inputs_cannot_prove_rejection(params, args, setup):
    from scripts import call_binding, call_binding_check
    from scripts.atlas_core import DECLINE

    for fn in (call_binding.bind, call_binding_check.reconstruct):
        with pytest.raises(DECLINE):
            fn(*syntax(params, args, setup))


@pytest.mark.parametrize("scenario", ["base", "head", "both", "shadow", "clean", "mapping"])
def test_receiver_and_constructor_require_the_real_default(scenario):
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.registration(
        ", **options",
        " options = " + ("{'scope':'default'}" if scenario == "mapping" else "{}") + "\n",
    )
    for side in ("base", "head"):
        rev = getattr(pair, side)
        f = rev.files
        if scenario in (side, "both"):
            f["shop/store.py"] = f["shop/store.py"].replace("scope=Scope):", "scope='default'):")
        if scenario == "shadow":
            f["shop/store.py"] = f["shop/store.py"].replace(
                " def provide", " def Scope(): pass\n def provide"
            )
        rev.files = {
            p: s.replace("provide(", "register(")
            .replace("Shelf", "Rack")
            .replace("options", "opts")
            for p, s in f.items()
        }
    inputs, runner = calls.positive(sid, pair)
    result = calls.compare(*inputs, **runner)
    keep = scenario == "clean"
    assert result["order"] == ([sid] if keep else [])
    assert result["checks"][sid]["reason"] == ("verified" if keep else "unverified scope provider")
    for side in ("base", "head"):
        call = result["receipts"][sid][side]["calls"]["shop/store.py::Rack.register"]
        assert call["rejection"] is None
        scope = call["inputs"][call["bindings"]["scope"]]
        assert scope["kind"] == ("mapping" if scenario == "mapping" else "default")
        if scenario == "mapping":
            assert scope["site"][0] == 6 and scope["origin"][0] == 5
        rev = getattr(pair, side)
        rev.files = dict(reversed(rev.files.items()))
    assert result == calls.compare(*inputs, **runner)


def test_historical_binder_detects_a_failure_but_attributes_it_to_the_wrong_argument():
    from scripts import evaluate_call_binding as calls
    from scripts import horizon_values

    args = "'bad', 'extra', wrong=1"
    fn, call, _ = syntax("mode", args)
    assert horizon_values.arguments(fn, call, {}).reason == "Excess positional argument"
    sid, pair = calls.dispatch(args)
    inputs, runner = calls.withdrawal(sid, pair)
    result = calls.compare(*inputs, **runner)
    assert result["order"] == [] and result["checks"][sid]["reason"] == "verified"
    for side in ("base", "head"):
        [record] = result["receipts"][sid][side]["calls"].values()
        assert record["rejection"] == dict(
            name="wrong", reason="unexpected keyword", index=2, site=[5, 27, 5, 34]
        )
        assert "guard" not in record


def test_successful_binding_then_guard_is_a_separate_event():
    from scripts import call_binding_check
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.dispatch("role", "  role = 'bad'\n")
    for rev in (pair.base, pair.head):
        f = rev.files
        f["book.py"] = f["book.py"].replace("mode", "option")
    inputs, runner = calls.withdrawal(sid, pair)
    result = calls.compare(*inputs, **runner)
    assert result["checks"][sid]["reason"] == "verified"
    proof = result["receipts"]
    [record] = proof[sid]["head"]["calls"].values()
    assert record["rejection"] is None and record["bindings"] == {"option": 0}
    assert record["guard"]["parameter"] == "option" and record["guard"]["site"][0] == 3
    del record["guard"]
    assert call_binding_check.project(*inputs, proof, **runner)["order"] == [sid]


@pytest.mark.parametrize("args", ["'ok'", "wrong=0, mode=edited()", "*items"])
def test_no_new_exclusion_even_if_a_keyword_looks_wrong(args):
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.dispatch(args)
    if "edited" in args:
        for rev in (pair.base, pair.head):
            f = rev.files
            f["test_book.py"] = f["test_book.py"].replace(
                "import dispatch", "import dispatch, edited"
            )
    inputs, runner = calls.withdrawal(sid, pair)
    result = calls.compare(*inputs, **runner)
    assert result["order"] == [sid] and result["checks"] == result["receipts"] == {}


def test_missing_or_damaged_cut_restores_rank_and_original_category(monkeypatch):
    from copy import deepcopy
    from dataclasses import replace

    from scripts import call_binding, call_binding_check
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.dispatch("'bad','extra',mode=1")
    inputs, runner = calls.withdrawal(sid, pair)
    proof = calls.compare(*inputs, **runner)["receipts"]
    old = replace(inputs[1], order=("left", sid, "right"))
    prior = dict(
        order=["left", "right", "new"],
        categories=dict(left="resolved", right="direct", new="callable"),
    )

    def project(receipts):
        return call_binding_check.project(pair, old, prior, {}, inputs[-1], receipts, **runner)

    def forbidden(*args, **kwargs):
        raise AssertionError("checker used the inference pass")

    for name in ("propose", "bind", "collect", "_supplied"):
        monkeypatch.setattr(call_binding, name, forbidden)
    assert project(proof)["checks"][sid]["reason"] == "verified"
    for mutation in (
        "missing",
        "forged",
        "site",
        "reason",
        "index",
        "order",
        "side",
        "claim",
        "commit",
        "success",
    ):
        damaged = deepcopy(proof)
        row = damaged[sid]
        [call] = row["base"]["calls"].values()
        match mutation:
            case "missing":
                damaged.clear()
            case "forged":
                row["verified"] = True
            case "site":
                call["inputs"][0]["origin"][0] += 1
            case "reason":
                call["rejection"]["reason"] = "excess positional"
            case "index":
                call["rejection"]["index"] = 1
            case "order":
                call["inputs"].reverse()
            case "side":
                del row["head"]
            case "claim":
                row["claim"] = "0" * 64
            case "commit":
                row["head"] = row["base"]
            case "success":
                call["rejection"] = None
        out = project(damaged)
        assert out["checks"][sid]["action"] == "restore"
        assert out["order"] == ["left", sid, "right", "new"]
        assert out["categories"] == {**prior["categories"], sid: old.evidence[sid]}
    assert sid not in prior["order"] and sid not in prior["categories"]


def test_missing_default_tampered_source_or_incomplete_runner_withholds_only_new_path():
    from copy import deepcopy

    from scripts import call_binding_check
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.registration()
    inputs, runner = calls.positive(sid, pair)
    receipts = calls.compare(*inputs, **runner)["receipts"]
    for change in ("missing", "origin", "binding", "raw", "side", "source"):
        r = deepcopy(runner)
        proof = deepcopy(receipts)
        [call] = proof[sid]["head"]["calls"].values()
        match change:
            case "missing":
                call["inputs"].pop()
            case "origin":
                call["inputs"][-1]["kind"] = "mapping"
            case "binding":
                call["bindings"]["scope"] = 0
            case "raw":
                r["revisions"]["head"]["raw_commit_base64"] = "AA=="
            case "side":
                del r["revisions"]["base"]
            case "source":
                pair.head.files["shop/store.py"] += "\n"
        result = call_binding_check.project(*inputs, proof, **r)
        assert result["checks"][sid]["action"] == "withhold" and result["order"] == []
    assert inputs[2]["order"] == [sid]


def test_demo_is_reproducible_and_independent_of_file_order():
    from scripts import evaluate_call_binding as calls

    result = calls.examples(False, None)
    assert result == calls.examples(True, None)
    assert result["expanded"]["action"] == "withhold" and result["omitted"]["action"] == "keep"
    assert result["mixed"]["first_rejection"]["name"] == "wrong"
    assert result["guard"]["bindings"] == {"mode": 0}
    assert result["valid"]["action"] == "retain"


def test_direct_scope_string_already_fails_the_original_check():
    from scripts import evaluate_call_binding as calls
    from scripts import horizon_callable
    from scripts.atlas_core import Context
    from scripts.scope_companion import Blocked

    sid, pair = calls.registration(", scope='default'")
    for rev in (Context(pair).base, Context(pair).head):
        with pytest.raises(Blocked, match="Potential duplicate or dynamic provider"):
            horizon_callable.facts(rev, sid, "shop/store.py::Shelf.connect.save.run")
