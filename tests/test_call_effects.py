"""Call targets are selected before evaluating the expressions that supply their arguments."""

import json
from pathlib import Path

import pytest

RED = "test_palette.py::test_red"
RELAY = "tests/test_static_analysis.py::test_topic_relays"
DRIVER = "paints/palette.py"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_lookup_stays_bound_through_an_external_argument_that_hides_the_method():
    from scripts import evaluate_receiver_state as previous
    from scripts.check_prism import authored_runner
    from scripts.evaluate_dependency_lifecycle import authored_bindings

    pair, sources = previous.example()
    for side, material in sources.items():
        files = getattr(pair, side).files
        files[DRIVER] = "import pigment as ink\n" + files[DRIVER].replace(
            "self.link.set_ink(color)", "self.link.set_ink(ink.note(self, color))"
        )
        material["files"]["pigment.py"] += (
            "\ndef note(obj, value):\n    obj.set_ink = None\n    return value\n"
        )
    runner = authored_runner(pair)
    bindings = authored_bindings(pair, runner, sources)
    opts = dict(sources=sources, bindings=bindings)
    old = previous.review(pair, runner, **opts)
    assert old["status"] == "verified" and old["tests"][RED]["status"] == "withheld"

    from scripts import evaluate_call_effects as study

    row = study.review(pair, runner, **opts)["tests"][RED]
    assert row["status"] == "conditional"
    assert row["operation"]["base"]["value"]["value"] == "red"
    events = row["head"]["events"]
    (effect,) = [e for e in events if e["kind"] == "effect"]
    assert effect["callee"] == "pigment.py::note"
    (write,) = effect["writes"]
    assert events[write]["field"] == "set_ink"
    (call,) = [e for e in events if e["kind"] == "call" and e["callee"].endswith(".set_ink")]
    assert call["lookup"] < effect["call"] < write < events.index(effect) < events.index(call)
    assert call["arguments"]["color"]["value"] == "red"


def inputs(**kwargs):
    from scripts.evaluate_call_effects import example

    return example(**kwargs)


def options(pair, sources):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_dependency_lifecycle import authored_bindings
    from scripts.evaluate_fixture_activation import pins

    runner = authored_runner(pair)
    return dict(
        runner=runner,
        sources=sources,
        bindings=authored_bindings(pair, runner, sources),
        pins=pins(pair, runner),
    )


def propose(pair, opts):
    from scripts import call_effects

    return call_effects.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import call_effects_check

    opts = options(pair, sources)
    record = call_effects_check.verify(pair, propose(pair, opts), **opts)
    assert record["status"] == "verified"
    return record["tests"][RED]


def replace(files, path, a, b):
    assert a in files[path]
    files[path] = files[path].replace(a, b, 1)


def edit(pair, expr, side="head"):
    from scripts.evaluate_call_effects import CALL

    replace(getattr(pair, side).files, DRIVER, CALL, expr)


def helper(sources, text, side="head"):
    from scripts.evaluate_call_effects import HELPER

    files = sources[side]["files"]
    path = "pigment.py" if "pigment.py" in files else "pigment/surface.py"
    replace(files, path, HELPER, "\n" + text + "\n")


@pytest.mark.parametrize("package", [True, False])
def test_three_nested_calls_link_declarations_return_sites_and_writes(package):
    pair, sources = inputs(package=package)
    opts = options(pair, sources)
    row = red(pair, sources)
    path = "pigment/surface.py" if package else "pigment.py"
    assert row["status"] == "conditional"
    for side in ("base", "head"):
        view = row[side]
        assert view["binding"] == opts["bindings"][side]
        assert view["module"]["path"] == path and bool(view["module"]["export"]) == package
        events = view["events"]
        enter = [i for i, e in enumerate(events) if e["kind"] == "call"]
        pick, note, outer = enter[-4:-1]
        assert events[outer]["callee"] == path + "::Surface.set_ink"
        assert events[note]["callee"] == path + "::note"
        assert events[pick]["callee"] == DRIVER + "::Palette.pick"
        assert events[outer]["lookup"] < events[note]["lookup"] < events[pick]["lookup"] < pick
        assert events[outer]["arguments"]["color"]["via"] == note
        assert events[note]["arguments"]["value"]["via"] == pick
        assert events[note]["arguments"]["obj"]["kind"] == "instance"
        assert events[note]["binding"]["bindings"] == {"obj": 0, "value": 1}
        (effect,) = [e for e in events if e["kind"] == "effect"]
        assert [events[i]["field"] for i in effect["writes"]] == ["set_ink", "last"]
        assert effect["result"]["write"] == effect["writes"][-1]
        assert effect["result"]["value"] == "red"
        assert events[outer + 1]["value"]["write"] == effect["writes"][-1]
        assert view["entries"][0]["value"]["value"] == 3
    assert row["operation"]["head"]["value"]["value"] == "cyan"


def test_earlier_read_survives_later_nested_write_and_later_read_sees_it():
    pair, sources = inputs()
    edit(pair, "self.link.set_ink(ink.note(self.seed, self.pick(color), self.seed))")
    replace(
        pair.head.files, DRIVER, "self.sample = value", "self.seed = 8\n        self.sample = value"
    )
    helper(sources, "def note(before, shade, after):\n    return before")
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    (call,) = [e for e in events if e["kind"] == "call" and e["callee"] == "pigment.py::note"]
    args = call["arguments"]
    assert (args["before"]["value"], args["shade"]["value"], args["after"]["value"]) == (
        3,
        "red",
        8,
    )
    assert args["before"]["write"] < args["shade"]["via"] < args["after"]["write"]
    assert row["head"]["entries"][0]["value"]["value"] == 8
    assert next(e for e in events if e["kind"] == "effect")["writes"] == []


def test_keyword_evaluation_uses_source_order_then_binds_defaults_in_declaration_order():
    pair, sources = inputs()
    edit(pair, 'self.link.set_ink(color=ink.note(b=self.pick("first"), a=self.pick("last")))')
    helper(sources, "def note(a, *, b, extra=5):\n    return a")
    events = red(pair, sources)["head"]["events"]
    (call,) = [e for e in events if e["kind"] == "call" and e["callee"] == "pigment.py::note"]
    evaluated = [
        (e["label"], e["value"]["value"])
        for e in events
        if e["kind"] == "argument" and e["lookup"] == call["lookup"]
    ]
    assert evaluated == [("b", "first"), ("a", "last")]
    assert call["arguments"]["extra"]["value"] == 5
    assert call["binding"]["bindings"] == dict(a=1, b=0, extra=2)
    assert [e["value"]["value"] for e in events if e.get("field") == "ink"] == ["last"]


def test_repeated_calls_in_pending_arguments_are_distinct_from_recursion():
    pair, sources = inputs()
    helper(sources, "def note(obj, value):\n    obj.last = value\n    return value")
    edit(pair, "self.link.set_ink(ink.note(self, ink.note(self, color)))")
    row = red(pair, sources)
    events = row["head"]["events"]
    inner, outer = [e for e in events if e["kind"] == "effect"]
    assert inner["call"] < outer["call"]
    assert events[inner["call"]]["lookup"] > events[outer["call"]]["lookup"]
    assert inner["writes"][0] < outer["call"] < outer["writes"][0]
    assert row["status"] == "conditional"


def test_nested_calls_before_construction_and_in_final_fixture_call():
    pair, sources = inputs(local=True)
    replace(pair.head.files, DRIVER, "initial=3", "initial=self.pick(3)")
    for snapshot in (pair.base, pair.head):
        replace(
            snapshot.files, "samples/red.data.py", "brush.send()", "brush.send(brush.pick('black'))"
        )
        replace(snapshot.files, DRIVER, "def send(self):", "def send(self, final):")
    replace(pair.head.files, DRIVER, '"ink": "cyan"', '"ink": final')
    row = red(pair, sources)
    assert row["status"] == "local"
    events = row["head"]["events"]
    before, _, after = [
        i for i, e in enumerate(events) if e["kind"] == "call" and e["callee"].endswith(".pick")
    ]
    assert before < next(i for i, e in enumerate(events) if e["kind"] == "constructed") < after
    assert row["operation"]["head"]["value"]["value"] == "black"


@pytest.mark.parametrize(
    "text,expected",
    [
        ("def note():\n    return 4", 4),
        ("def note(color='green'):\n    return color", "green"),
        ("def note(*,color=True):\n    return color", True),
        ("def note():\n    pass", None),
    ],
)
def test_external_leaf_without_receiver(text, expected):
    pair, sources = inputs()
    helper(sources, text)
    edit(pair, "self.link.set_ink(ink.note())")
    row = red(pair, sources)
    assert row["status"] == "conditional"
    (effect,) = [e for e in row["head"]["events"] if e["kind"] == "effect"]
    assert effect["writes"] == []
    assert effect["result"]["value"] == expected
    assert type(effect["result"]["value"]) is type(expected)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "expr,reason",
    [
        ("self.link.no_method(ink.note(self,color))", "unknown-method"),
        ("self.missing.set_ink(ink.note(self,color))", "missing-field"),
        ("self.link = 0\n        self.link.set_ink(ink.note(self,color))", "different-receiver"),
        ("self.set_ink = None\n        self.link.set_ink(ink.note(self,color))", "shadowed-method"),
        ("self.link.set_ink(ink.no_method(self.pick(color)))", "unknown-external"),
        ("self.link.set_ink(other=ink.note(self,color))", "rejected-arguments"),
        ("self.link.set_ink(ink.note(self.pick(color)))", "rejected-arguments"),
        ("self.link.set_ink(ink.note(self, value=self.missing))", "missing-field"),
        ("self.link.set_ink(ink.note(self,color))\n        self.set_ink(color)", "shadowed-method"),
        ("self.link.set_ink(self.pick(self.configure(color)))", "call-limit"),
        (
            "self.link.set_ink(self.pick(self.pick(self.pick(self.pick(self.pick(color))))))",
            "call-limit",
        ),
        ("self.link.set_ink(callback(self))", "unknown-callable"),
        ("self.link.set_ink(ink.note(self, *[color]))", "unsupported"),
        ("self.link.set_ink(ink.note(self, **{'value':color}))", "unsupported"),
        ("self.link.set_ink(ink.note(self, self.pick(color) + 'x'))", "unsupported"),
    ],
)
def test_failure_on_either_side_never_claims_the_operation(side, expr, reason):
    pair, sources = inputs()
    edit(pair, expr, side)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert row[side]["status"] == reason
    assert row["head" if side == "base" else "base"]["status"] == "supported"


@pytest.mark.parametrize("target", ["missing", "unknown", "rejected", "later", "callback"])
def test_evaluation_stops_at_the_first_unresolved_step(target):
    from scripts import evaluate_call_effects as study

    view = study.control(target)["tests"][RED]["head"]
    events = view["events"]
    kinds = [e["kind"] for e in events]
    if target in ("missing", "unknown"):
        assert "effect" not in kinds and all(e.get("field") != "last" for e in events)
    if target == "rejected":
        assert kinds[-1] == "reject" and "effect" in kinds
        assert events[-1]["binding"]["rejection"]["name"] == "other"
        assert not any(e["kind"] == "call" and e["callee"].endswith(".set_ink") for e in events)
    if target == "later":
        assert kinds.count("effect") == 1 and events[-1]["field"] == "ink"
    if target == "callback":
        assert view["status"] == "open-effect" and "effect" not in kinds
        assert events[-1]["field"] == "set_ink"


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("malformed", ["signature", "fixture"])
def test_invalid_keyword_or_unstable_fixture_invalidates_the_parent(side, malformed):
    from scripts import call_effects_check

    pair, sources = inputs()
    if malformed == "signature":
        edit(pair, "self.link.set_ink(ink.note(self, value=color, value=color))", side)
    else:
        replace(
            getattr(pair, side).files,
            "samples/red.data.py",
            "brush.send()",
            "brush.send(brush.pick('test'))",
        )
    opts = options(pair, sources)
    assert call_effects_check.verify(pair, propose(pair, opts), **opts) == dict(status="unverified")


@pytest.mark.parametrize(
    "text",
    [
        "def note(obj,value):\n    obj.__dict__ = value\n    return value",
        "def note(obj,value):\n    obj.link.send = value\n    return value",
        "def note(obj,value):\n    outside.field = 1\n    return value",
        "def note(obj,value):\n    if value: obj.send = 0\n    return value",
        "def note(obj,value):\n    return value\n    publish(obj)",
        "def note(obj,value):\n    yield value",
        "def note(obj,value):\n    return [value]",
        "def note(obj,value):\n    return obj",
        "def note(obj,value):\n    return obj.unknown",
        "def note(obj,value):\n    return missing",
        "def note(obj,value):\n    return obj.pick(value)",
        "def note(obj,value):\n    return note(obj,value)",
        "def note(obj,value):\n    publish(obj)\n    return value",
        "def note(obj,value):\n    obj.last = read(value)\n    return obj.last",
        "def note(obj,value):\n    raise RuntimeError()",
        "def note(obj,value=build()): return value",
        "def note(obj, *args): return 3",
        "def note(obj, value: object): return value",
        "def note(obj,value): return value\ndef note(obj,value): return 1",
        "def Surface(obj,value): return value",
        "@wrapped\ndef note(obj,value): return value",
        "async def note(obj,value): return value",
        "start()\ndef note(obj,value): return value",
        "from other import note",
        "def __getattr__(member): return 5",
    ],
)
def test_fresh_dependency_hashes_alone_do_not_authorize_unknown_effects(text):
    pair, sources = inputs()
    helper(sources, text, "base")
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert row["head"]["status"] == "supported"


@pytest.mark.parametrize(
    "export",
    [
        "from .surface import Surface",
        "from .surface import Surface, other",
        "from .other import Surface, note",
        "from .surface import Surface, note as something",
        "from .surface import Surface, note, note",
        "from .surface import Surface, note\ninstall()",
    ],
)
def test_exact_package_exports_are_required(export):
    pair, sources = inputs(package=True)
    sources["head"]["files"]["pigment/__init__.py"] = export + "\n"
    row = red(pair, sources)
    assert row["status"] == "withheld" and row["head"]["status"] == "unsupported"


def test_parameter_named_like_the_dependency_does_not_reach_the_global():
    pair, sources = inputs()
    replace(
        pair.head.files, DRIVER, "def configure(self, color):", "def configure(self, color, ink=0):"
    )
    row = red(pair, sources)
    assert row["head"]["status"] == "different-receiver"
    assert not any(e["kind"] == "effect" for e in row["head"]["events"])


def test_a_dependency_result_can_be_an_alias_and_later_reads_check_its_writes():
    pair, sources = inputs()
    helper(sources, "def note(obj, value):\n    obj.last=value\n    return obj")
    edit(pair, "self.ref = ink.note(self, color)\n        self.ref.set_ink(self.last)")
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    (effect,) = [e for e in events if e["kind"] == "effect"]
    assert effect["result"]["kind"] == "instance"
    (call,) = [e for e in events if e["kind"] == "call" and e["callee"].endswith(".set_ink")]
    assert events[call["arguments"]["self"]["write"]]["field"] == "ref"
    assert call["arguments"]["color"]["write"] == effect["writes"][0]


@pytest.mark.parametrize(
    "change",
    [
        "lookup",
        "via",
        "write",
        "omit",
        "result",
        "position",
        "effect",
        "site",
        "label",
        "extra",
        "parent",
        "pin",
        "swap",
        "source",
        "malformed",
    ],
)
def test_relinked_or_stale_evidence_cannot_authorize_an_operation(change):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import call_effects_check

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    receipt = json.loads(json.dumps(propose(pair, opts)))
    row = receipt["tests"][RED]
    events = row["head"]["events"]
    (effect,) = [e for e in events if e["kind"] == "effect"]
    call = events[effect["call"]]
    match change:
        case "lookup":
            call["lookup"] += 1
        case "via":
            call["arguments"]["value"]["via"] += 1
        case "write":
            effect["writes"].reverse()
        case "omit":
            effect["writes"].clear()
        case "result":
            effect["result"]["value"] = "cyan"
        case "position":
            events[0], events[1] = events[1], events[0]
        case "effect":
            events.remove(effect)
        case "site":
            events[call["lookup"]]["definition"][0] += 1
        case "label":
            next(e for e in events if e["kind"] == "argument")["label"] = "not_a_slot"
        case "extra":
            row["unverified"] = False
        case "parent":
            receipt["parent"]["tests"][RED]["status"] = "local"
        case "pin":
            opts["bindings"]["head"] = None
        case "swap":
            opts["bindings"]["head"] = opts["bindings"]["base"]
        case "source":
            sources["head"]["files"]["pigment/surface.py"] += "# different\n"
            receipt = propose(pair, opts)
            row = receipt["tests"][RED]
        case "malformed":
            receipt = None
    if receipt is not None:
        receipt["links"][RED] = canonical_hash([receipt["parent"]["links"][RED], row])
    assert call_effects_check.verify(pair, receipt, **opts) == dict(status="unverified")


def test_replay_does_not_use_the_forward_walker_or_binder(monkeypatch):
    from scripts import call_binding, call_effects, call_effects_check, receiver_state

    pair, sources = inputs()
    opts = options(pair, sources)
    receipt = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*args, **kwargs):
        pytest.fail("forward pass during verification")

    for owner, key in (
        (call_effects, "propose"),
        (call_effects.Forward, "lookup"),
        (call_effects, "_side"),
        (call_binding, "bind"),
        (receiver_state, "propose"),
    ):
        monkeypatch.setattr(owner, key, forbidden)
    checked = call_effects_check.verify(pair, receipt, **opts)
    assert checked["status"] == "verified" and checked["tests"] == receipt["tests"]


def test_archived_nested_order_is_only_a_source_plan(monkeypatch):
    from codeimpact.models import AnalysisRequest
    from codeimpact.real_evaluate import canonical_hash
    from scripts import call_effects, call_effects_check, prism_screen
    from scripts.evaluate_fixture_activation import _runner, pins

    path = "prism_157.json"
    assert path in prism_screen.sealed_files()
    data = json.loads((prism_screen.DATA / path).read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    runner = _runner(data)
    sources = dict(base=None, head=None)
    opts = dict(runner=runner, pins=pins(pair, runner), bindings=sources.copy(), sources=sources)
    receipt = propose(pair, opts)

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected forward inventory")

    monkeypatch.setattr(call_effects, "_walk", forbidden)
    result = call_effects_check.verify(pair, receipt, **opts)
    assert result["status"] == "verified"
    assert all("operation" not in row for row in result["tests"].values())
    for side in ("base", "head"):
        view = result["tests"][RELAY][side]
        assert view["status"] == "unbound-parent" and view["events"] == []
        assert view["boundary"]["site"][0] == 56
        first, second = view["plans"]
        assert [p["site"][0] for p in (first, second)] == [85, 80]
        assert [e["kind"] for e in first["steps"]] == [
            "lookup",
            "read",
            "lookup",
            "read",
            "invoke",
            "read",
            "expand-keywords",
            "invoke",
        ]
        steps = second["steps"]
        assert [e["kind"] for e in steps] == [
            "lookup",
            "lookup",
            "read",
            "read",
            "expand-keywords",
            "invoke",
            "invoke",
        ]
        assert steps[0]["name"] == "self._action_list.add_action"
        assert steps[1]["name"] == "act.DeclareLaunchArgument"
        assert steps[1]["imports"][0]["source"] == "launch.actions"
        assert steps[1]["imports"][0]["site"][0] == 4
    row = receipt["tests"][RELAY]
    row["head"]["plans"][1]["steps"].reverse()
    receipt["links"][RELAY] = canonical_hash([receipt["parent"]["links"][RELAY], row])
    assert call_effects_check.verify(pair, receipt, **opts) == dict(status="unverified")


def test_offline_examples_are_stable_under_reversal(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_call_effects as study

    def forbidden(*args, **kwargs):
        pytest.fail("analyzer constructed during offline inspection")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    results = study.examples()
    assert results == study.examples(reverse=True)
    assert results.pop("stale") == dict(status="unverified")
    assert {k: r["tests"][RED]["status"] for k, r in results.items()} == {
        "local": "local",
        "saved": "conditional",
        "package": "conditional",
        "later": "withheld",
        "missing": "withheld",
        "unknown": "withheld",
        "rejected": "withheld",
        "callback": "withheld",
        "unbound": "withheld",
        "unchanged": "unproved",
    }
    demo = study.demo()
    assert demo == study.demo(reverse=True)
    assert "open-effect" in demo and "shadowed-method" in demo and "'red' -> 'cyan'" in demo
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("launch.actions") == 2 and trace.count("expand-keywords") == 4


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_call_effects as study
    from scripts import evaluate_receiver_state as previous

    pair, sources = inputs()
    runner = options(pair, sources)["runner"]
    records = {
        k: dict(label="unknown", direct_edit=False) for k in (RED, "test_palette.py::test_blue")
    }
    case = dict(
        orders=dict(combined=[]),
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        direct=[],
        labels=dict.fromkeys(records, "unknown"),
    )
    parent = dict(cases={"example": case}, unavailable={})
    capture = dict(review_data=runner["extra"], revisions=runner["revisions"])
    sources = [(("example", "", pair, records, {}), {}, dict(capture=capture))]
    before = deepcopy(parent)
    expected = previous.compare(parent, sources)
    result = study.compare(parent, sources)
    assert parent == before
    assert result["path_cases"]["example"]["historical_order"] == []
    assert result["call_effects"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("call_effects")
    assert result == expected
