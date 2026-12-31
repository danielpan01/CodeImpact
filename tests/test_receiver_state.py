"""A field name alone cannot identify the object used by a later method call."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

RELAY = "tests/test_static_analysis.py::test_topic_relays"
RED = "test_palette.py::test_red"
BLUE = "test_palette.py::test_blue"
DRIVER = "paints/palette.py"
FIXTURE = "samples/red.data.py"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def archive():
    from scripts import prism_screen
    from scripts.evaluate_fixture_activation import _runner

    filename = "prism_157.json"
    assert filename in prism_screen.sealed_files()
    data = json.loads((prism_screen.DATA / filename).read_bytes())
    return AnalysisRequest.model_validate(data["inputs"]), _runner(data)


def test_no_alias_or_same_named_method_survives_an_unknown_parent_by_assumption():
    from scripts import evaluate_dependency_lifecycle as lifecycle

    pair, runner = archive()
    previous = lifecycle.review(pair, runner)
    assert previous["tests"][RELAY]["status"] == "withheld"

    from scripts import evaluate_receiver_state as study

    report = study.review(pair, runner)
    assert report["status"] == "verified" and report["runner_sha256"] == previous["runner_sha256"]
    assert report["tests"].keys() == previous["tests"].keys()
    row = report["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        view = row[side]
        assert view["status"] == "unbound-parent" and not view["events"]
        assert view["boundary"]["site"][0] == 56
        assert view["request"]["site"][0] == 10 and view["request"]["definition"][0] == 276
        [route] = view["lookups"]
        assert [step["definition"][0] for step in route[:2]] == [83, 79]
        final = route[-1]
        assert final["site"][0] == 80 and final["definition"] is None
        assert final["field"] == "_action_list" and final["write"][0] == 55
        [argument] = final["argument_calls"]
        assert argument["site"][0] == 80
        assert argument["member"] == "DeclareLaunchArgument"
        assert sorted(final["other_owners"]) == [
            "clingwrap/action_list.py::ActionList.add_action",
            "clingwrap/action_list.py::ActionListImpl.add_action",
        ]


def example(**kwargs):
    from scripts.evaluate_receiver_state import example

    return example(**kwargs)


def edit(pair, old, new, side="head", file=DRIVER):
    files = getattr(pair, side).files
    assert old in files[file]
    files[file] = files[file].replace(old, new, 1)


def source_edit(sources, old, new, side="head"):
    files = sources[side]["files"]
    filename = "pigment.py" if "pigment.py" in files else "pigment/surface.py"
    assert old in files[filename]
    files[filename] = files[filename].replace(old, new, 1)


def options(pair, sources):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_dependency_lifecycle import authored_bindings
    from scripts.evaluate_fixture_activation import pins

    runner = authored_runner(pair)
    return dict(
        runner=runner,
        pins=pins(pair, runner),
        sources=sources,
        bindings=authored_bindings(pair, runner, sources),
    )


def propose(pair, opts):
    from scripts import receiver_state

    return receiver_state.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import receiver_state_check

    opts = options(pair, sources)
    result = receiver_state_check.verify(pair, propose(pair, opts), **opts)
    assert result["status"] == "verified"
    assert "order" not in result and "operation" not in result["tests"][BLUE]
    return result["tests"][RED]


@pytest.mark.parametrize("local,package", [(True, False), (False, False), (False, True)])
def test_effects_cross_both_constructor_return_and_the_first_fixture_call(local, package):
    from scripts import evaluate_dependency_lifecycle as earlier

    pair, sources = example(local=local, package=package)
    opts = options(pair, sources)
    previous = earlier.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert "operation" not in previous["tests"][RED]
    row = red(pair, sources)
    assert row["status"] == ("local" if local else "conditional")
    assert [kind for kind, _ in row["needs"]] == ["collection", "loader"] + (
        [] if local else ["resolution"]
    )
    assert row["operation"]["target"] == DRIVER + "::Palette.send.render"
    assert row["operation"]["base"]["key"] == "ink"
    assert row["operation"]["base"]["value"]["value"] == "red"
    assert row["operation"]["head"]["value"]["value"] == "cyan"
    for side in ("base", "head"):
        item = row[side]
        events = item["events"]
        calls = [e for e in events if e["kind"] == "call"]
        assert [e["callee"].split(".")[-1] for e in calls] == [
            "prepare",
            "remember",
            "configure",
            "set_ink",
            "send",
        ]
        ctor = next(i for i, e in enumerate(events) if e["kind"] == "constructed")
        assert events.index(calls[1]) < ctor < events.index(calls[2])
        assert calls[0]["caller"] == DRIVER + "::Palette.__init__"
        assert calls[2]["caller"] == FIXTURE + "::build"
        assert calls[2]["arguments"]["color"]["value"] == "red"
        assert calls[1]["arguments"]["number"]["value"] == 3
        assert calls[1]["arguments"]["self"]["write"] == calls[3]["arguments"]["self"]["write"] == 0
        assert events[0]["field"] == "link" and events[0]["value"]["kind"] == "instance"
        assert (
            events[-1]["kind"] == "activate" and events[-1]["callee"] == row["operation"]["target"]
        )
        if not local:
            owner = ("pigment/surface.py" if package else "pigment.py") + "::Surface"
            assert calls[1]["callee"] == owner + ".remember"
            assert calls[3]["callee"] == owner + ".set_ink"
            assert events[1]["kind"] == "super"
            assert events[2]["value"]["value"] == 0
            assert events[6]["value"]["write"] == 5
            assert item["entries"][0]["value"]["write"] == 7
        for entry in item["entries"]:
            value = entry["value"]
            if "write" in value:
                write = events[value["write"]]
                assert write["field"] == entry["key"] and write["value"]["value"] == value["value"]


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "where,insert,reason",
    [
        ("self.prepare(initial=3)", "self.missing()", "unknown-method"),
        (
            "self.link.remember(initial)",
            "self.link = 3\n        self.link.remember(initial)",
            "different-receiver",
        ),
        (
            "self.link.remember(initial)",
            "self.remember = 1\n        self.link.remember(initial)",
            "shadowed-method",
        ),
        (
            "self.link.set_ink(color)",
            "self.link = None\n        self.link.set_ink(color)",
            "different-receiver",
        ),
        ("self.link.set_ink(color)", "self.missing.set_ink(color)", "missing-field"),
        (
            "self.link.set_ink(color)",
            "self.link.set_ink(color)\n        self.send = None",
            "shadowed-method",
        ),
        ("self.link.set_ink(color)", "self.link.set_ink(other=color)", "rejected-arguments"),
        ("self.link.set_ink(color)", "self.link.set_ink()", "rejected-arguments"),
        ("self.link.set_ink(color)", "self.link.set_ink(color, color=color)", "rejected-arguments"),
        ("self.link.set_ink(color)", "self.link.set_ink(color, color)", "rejected-arguments"),
        (
            "self.link.set_ink(color)",
            "self.link.set_ink(self.unknown, color=color)",
            "missing-field",
        ),
        ("self.link.set_ink(color)", "self.configure(color)", "call-limit"),
        ("self.link.set_ink(color)", "self.link.set_ink(self)", "unsupported"),
        ("self.link.set_ink(color)", "self.link.set_ink(get_color())", "unsupported"),
        ("self.link.set_ink(color)", "self.link.set_ink(*[color])", "unsupported"),
        ("self.link.set_ink(color)", "self.link.set_ink(**{'color':color})", "unsupported"),
        ("self.link.set_ink(color)", "callback(self)", "unsupported"),
        (
            "self.link.set_ink(color)",
            "self.link.set_ink(color)\n        raise RuntimeError()",
            "unsupported",
        ),
        ("self.link.set_ink(color)", "if flag: self.link.set_ink(color)", "unsupported"),
        ("return render()", "return render", "unsupported"),
        ("return render()", "return other()", "unsupported"),
        ("self.seed,", "self.missing,", "missing-field"),
    ],
)
def test_one_unsupported_call_blocks_the_operation_in_both_revisions(side, where, insert, reason):
    pair, sources = example()
    edit(pair, where, insert, side)
    # A literal on the head does not depend on the receiver's ink value.
    if side == "head" and insert == "self.link.set_ink(self)":
        edit(pair, '"ink": "cyan"', '"ink": self.ink')
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert row[side]["status"] == reason
    assert row["head" if side == "base" else "base"]["status"] == "supported"


def test_copy_is_bound_at_the_read_and_reassignment_does_not_change_its_identity():
    pair, sources = example()
    edit(
        pair,
        "self.link.set_ink(color)",
        "self.saved = self.link\n        self.link = 1\n        self.saved.set_ink(color)",
    )
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    assert events[10]["value"]["write"] == 0 and events[11]["value"]["value"] == 1
    assert events[12]["arguments"]["self"]["write"] == 10
    edit(pair, "self.saved = self.link", "self.saved = 2")
    assert red(pair, sources)["head"]["status"] == "different-receiver"


def test_a_repaired_alias_can_be_used_but_a_late_repair_cannot_rewind_a_failed_lookup():
    pair, sources = example()
    edit(
        pair,
        "self.link.set_ink(color)",
        "self.link = 1\n        self.link = self\n        self.link.set_ink(color)",
    )
    assert red(pair, sources)["status"] == "conditional"
    edit(
        pair,
        "self.link = self\n        self.link.set_ink(color)",
        "self.link.set_ink(color)\n        self.link = self",
    )
    row = red(pair, sources)
    assert row["head"]["status"] == "different-receiver"
    assert row["head"]["events"][-1]["value"]["value"] == 1


def test_receiver_round_trips_through_bound_parameter_and_return():
    pair, sources = example()
    edit(
        pair,
        "self.link.set_ink(color)",
        "self.alias = self.copy(self.link)\n        self.alias.set_ink(color)\n\n"
        "    def copy(self, obj):\n        return obj",
    )
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    assert events[11]["value"]["kind"] == "instance"
    assert events[13]["arguments"]["self"]["write"] == 12


def test_virtual_call_inside_inherited_method_uses_most_specific_owner():
    pair, sources = example()
    edit(pair, "    def send", "    def save(self, text):\n        self.ink = text\n\n    def send")
    source_edit(
        sources,
        "self.ink = color",
        "self.save(color)\n\n    def save(self,text):\n        self.send = None",
    )
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    call = next(e for e in events if e.get("callee", "").endswith(".save"))
    assert call["caller"] == "pigment.py::Surface.set_ink"
    assert call["callee"] == DRIVER + "::Palette.save"


def test_keyword_defaults_bind_before_a_helper_returns_a_field():
    pair, sources = example()
    edit(pair, "self.prepare(initial=3)", "self.prepare()")
    edit(pair, "self, initial=1", "self, *, initial=1")
    row = red(pair, sources)
    assert row["head"]["entries"][0]["value"]["value"] == 1
    assert row["head"]["events"][3]["binding"]["inputs"][-1]["kind"] == "default"
    assert row["operation"]["head"]["key"] == "ink"


@pytest.mark.parametrize(
    "old,new",
    [
        ("class Surface:", "class Surface(Other):"),
        ("class Surface:", "@wrap\nclass Surface:"),
        ("class Surface:", "class Surface(metaclass=Hook):"),
        ("class Surface:", "class Surface:\n    def __new__(cls): pass"),
        ("class Surface:", "class Surface:\n    def __init_subclass__(cls): pass"),
        ("class Surface:", "class Surface:\n    def __getattribute__(self,name): pass"),
        ("class Surface:", "class Surface:\n    def __setattr__(self,key,value): pass"),
        ("class Surface:", "class Surface:\n    __slots__ = ()"),
        ("class Surface:", "start()\nclass Surface:"),
        ("def set_ink", "@property\n    def set_ink"),
        ("def set_ink", "async def set_ink"),
        ("def set_ink", "def set_ink(self,color): pass\n    def set_ink"),
        ("self.ink = color", "register(self)"),
        ("self.ink = color", "self.ink = []"),
        ("self.ink = color", "yield color"),
        ("self.ink = color", "self.__dict__ = color"),
        ("self.code = 0", "self.code = outside()"),
        ("self.code = 0", "self.code = self"),
        ("self.code = 0", "self.code = 0\n        self.install()"),
    ],
)
def test_reissuing_provider_pins_does_not_authorize_unbounded_effects(old, new):
    pair, sources = example(package=True)
    source_edit(sources, old, new)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert row["head"]["status"] == "unsupported"


@pytest.mark.parametrize(
    "field,reason",
    [
        ("link", "parent-write"),
        ("send", "shadowed-method"),
        ("prepare", "shadowed-method"),
        ("configure", "shadowed-method"),
        ("set_ink", "shadowed-method"),
        ("remember", "shadowed-method"),
    ],
)
def test_parent_writes_are_checked_before_child_or_fixture_lookup(field, reason):
    pair, sources = example()
    source_edit(sources, "self.code = 0", "self." + field + " = 0")
    row = red(pair, sources)
    assert row["head"]["status"] == reason and "operation" not in row


@pytest.mark.parametrize(
    "tail",
    [
        "other.send()",
        "brush = p.Palette()\n    brush.send()",
        "brush.send()\n    publish(brush)",
        "brush.send()\n    return other",
        "brush.configure('blue')\n    " * 7 + "brush.send()",
    ],
)
def test_fixture_tail_must_stay_with_one_instance_and_within_budget(tail):
    pair, sources = example()
    for side in ("base", "head"):
        edit(pair, "brush.send()", tail, side, FIXTURE)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row


@pytest.mark.parametrize(
    "old,new",
    [
        ('"seed": self.seed, "ink": "cyan"', '"ink": "cyan", "seed": self.seed'),
        ('"ink": "cyan"', '"tone": "cyan"'),
        ('"ink": "cyan"', '"ink": self.ink'),
    ],
)
def test_same_target_and_keys_and_an_expression_edit_are_all_required(old, new):
    pair, sources = example()
    edit(pair, old, new)
    source_edit(sources, "self.ink = color", 'self.ink = "orange"')
    row = red(pair, sources)
    assert row["status"] == "unproved" and "operation" not in row


def test_cross_file_owner_changes_do_not_align_by_spelling():
    pair, sources = example()
    edit(pair, "    def send(self):", "    def deliver(self):")
    edit(
        pair,
        "    def configure(self, color):",
        "    def send(self): pass\n\n    def configure(self, color):",
    )
    # The inherited spelling is hidden by the new child method.
    source_edit(
        sources,
        "self.ink = color",
        "self.ink = color\n\n    def send(self):\n        def render():\n"
        '            return {"seed": self.seed, "ink": "cyan"}\n        return render()',
    )
    assert red(pair, sources)["head"]["status"] == "unsupported"
    edit(pair, "    def send(self): pass\n\n", "")
    row = red(pair, sources)
    assert row["status"] == "unproved"
    assert row["head"]["target"] == "pigment.py::Surface.send.render"
    assert "operation" not in row


@pytest.mark.parametrize(
    "mutation",
    [
        "removed",
        "reordered",
        "owner",
        "binding",
        "receiver",
        "value",
        "argument",
        "write",
        "stop",
        "status",
        "typed",
        "pin",
        "extra",
    ],
)
def test_even_a_relinked_claim_must_match_fresh_source_reads(mutation):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import receiver_state_check

    pair, sources = example(package=True)
    opts = options(pair, sources)
    receipt = json.loads(json.dumps(propose(pair, opts)))
    row = receipt["tests"][RED]
    view = row["head"]
    events = view["events"]
    assert view["binding"] == opts["bindings"]["head"]
    match mutation:
        case "removed":
            del events[8]
        case "reordered":
            events[8], events[9] = events[9], events[8]
        case "owner":
            events[4]["callee"] = DRIVER + "::Palette.remember"
        case "binding":
            events[3]["binding"]["bindings"]["initial"] = 0
        case "receiver":
            events[4]["arguments"]["self"]["origin"][0] += 1
        case "value":
            row["operation"]["base"]["value"]["value"] = "orange"
        case "argument":
            events[9]["arguments"]["color"]["value"] = "cyan"
        case "write":
            events[6]["value"]["write"] = 2
        case "stop":
            view["stop"] = [1, 0, 2, 0]
        case "status":
            row["status"] = "local"
        case "typed":
            events[4]["arguments"]["self"]["write"] = False
        case "pin":
            view["binding"]["side"] = "base"
        case "extra":
            receipt["tests"]["extra"] = row
    receipt["links"][RED] = canonical_hash([receipt["parent"]["links"][RED], row])
    assert receiver_state_check.verify(pair, receipt, **opts) == dict(status="unverified")


@pytest.mark.parametrize(
    "change", ["source", "omit", "swap", "parent", "revision", "link", "malformed"]
)
def test_independent_revision_and_parent_authority_survive_a_round_trip(change):
    from scripts import receiver_state_check

    pair, sources = example()
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))
    match change:
        case "source":
            source_edit(sources, "self.code = 0", "self.code = 1")
            claim = propose(pair, opts)
        case "omit":
            opts["bindings"]["base"] = None
        case "swap":
            opts["bindings"]["head"] = opts["bindings"]["base"]
        case "parent":
            claim["parent"]["tests"][RED]["base"]["boundary"]["site"][0] += 1
        case "revision":
            opts["pins"]["base"] = opts["pins"]["head"]
        case "link":
            claim["links"][RED] = claim["links"][BLUE]
        case "malformed":
            claim = None
    assert receiver_state_check.verify(pair, claim, **opts) == dict(status="unverified")


def test_reconstructs_with_proposers_and_forward_binder_disabled(monkeypatch):
    from scripts import (
        call_binding,
        dependency_lifecycle,
        fixture_activation,
        receiver_state,
        receiver_state_check,
    )

    pair, sources = example()
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected forward traversal")

    for module, attr in (
        (call_binding, "bind"),
        (receiver_state, "propose"),
        (receiver_state, "_side"),
        (receiver_state.Forward, "trace"),
        (fixture_activation, "_dispatch"),
        (dependency_lifecycle, "propose"),
    ):
        monkeypatch.setattr(module, attr, forbidden)
    result = receiver_state_check.verify(pair, claim, **opts)
    assert result["status"] == "verified"
    assert result["tests"] == claim["tests"]


def test_demo_and_archive_are_deterministic_and_separate_from_the_analyzer(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_receiver_state as study

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected analyzer construction")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    cases = study.examples()
    assert cases == study.examples(reverse=True)
    assert cases.pop("stale") == dict(status="unverified")
    assert {key: rec["tests"][RED]["status"] for key, rec in cases.items()} == {
        "local": "local",
        "inherited": "conditional",
        "package": "conditional",
        "rebound": "withheld",
        "shadowed": "withheld",
        "rejected": "withheld",
        "callback": "withheld",
        "unchanged": "unproved",
        "unbound": "withheld",
    }
    assert cases["unbound"]["tests"][RED]["head"]["status"] == "unbound-parent"
    text = study.demo()
    assert text == study.demo(reverse=True)
    assert "via write [0]" in text and "'red' -> 'cyan'" in text
    assert "different-receiver" in text and "shadowed-method" in text
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("Nested argument call to DeclareLaunchArgument") == 2
    assert "No verified dispatch" in trace


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_dependency_lifecycle as previous
    from scripts import evaluate_receiver_state as study

    pair, sources = example()
    runner = options(pair, sources)["runner"]
    records = {k: dict(label="unknown", direct_edit=False) for k in (RED, BLUE)}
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
    assert result["receiver_state"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("receiver_state")
    assert result == expected
