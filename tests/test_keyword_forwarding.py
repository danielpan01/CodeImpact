"""Keyword binding, mapping identity and expansion order in source-only fixture reviews."""

import json
from pathlib import Path

import pytest

RED = "test_palette.py::test_red"
RELAY = "tests/test_static_analysis.py::test_topic_relays"
DRIVER = "paints/palette.py"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def archive():
    from codeimpact.models import AnalysisRequest
    from scripts import prism_screen
    from scripts.evaluate_fixture_activation import _runner

    file = "prism_157.json"
    assert file in prism_screen.sealed_files()
    data = json.loads((prism_screen.DATA / file).read_bytes())
    return AnalysisRequest.model_validate(data["inputs"]), _runner(data)


def test_archived_expansions_have_separate_mappings_but_no_claim_of_execution():
    from scripts import evaluate_call_effects as previous

    pair, runner = archive()
    earlier = previous.review(pair, runner)
    old = earlier["tests"][RELAY]
    assert old["status"] == "withheld" and "forwarding" not in old["head"]

    from scripts import evaluate_keyword_forwarding as study

    result = study.review(pair, runner)
    assert result["status"] == "verified"
    assert result["runner_sha256"] == earlier["runner_sha256"]
    row = result["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        view = row[side]
        assert view["status"] == "unbound-parent" and view["events"] == []
        assert view["boundary"] == old[side]["boundary"]
        first, second = view["forwarding"]
        assert first["parameter"][0] == 83 and second["parameter"][0] == 79
        assert first["input"][0] == 57 and first["initial"] == []
        assert first["write"]["key"] == "choices" and first["write"]["site"][0] == 84
        assert first["write"]["literal"] == ["true", "false", "True", "False"]
        assert first["expansion"][0] == 85 and first["keys"] == ["choices"]
        assert second["input"][0] == 85 and second["keys"] == ["default_value", "choices"]
        assert second["expansion"][0] == 80
        assert second["initial"][0]["source"] == "unresolved-call"
        assert second["initial"][1]["site"] == first["write"]["site"]


def inputs(**kwargs):
    from scripts.evaluate_keyword_forwarding import example

    return example(**kwargs)


def options(pair, sources, runner=None):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_dependency_lifecycle import authored_bindings
    from scripts.evaluate_fixture_activation import pins

    runner = runner or authored_runner(pair)
    return dict(
        runner=runner,
        sources=sources,
        bindings=authored_bindings(pair, runner, sources),
        pins=pins(pair, runner),
    )


def propose(pair, opts):
    from scripts import keyword_forwarding

    return keyword_forwarding.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import keyword_forwarding_check

    opts = options(pair, sources)
    record = keyword_forwarding_check.verify(pair, propose(pair, opts), **opts)
    assert record["status"] == "verified"
    return record["tests"][RED]


def edit(pair, old, new, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


def apply_call(pair, expr, side="head"):
    from scripts.evaluate_keyword_forwarding import FORWARD

    edit(pair, FORWARD, expr, side)


def captures(events):
    return [(i, e) for i, e in enumerate(events) if e["kind"] == "capture"]


def labels(items):
    return [v["key"] for v in items]


@pytest.mark.parametrize("local,package", [(False, False), (False, True), (True, False)])
def test_ordered_updates_fresh_captures_and_keyword_only_consumption(local, package):
    from scripts import evaluate_call_effects as previous

    pair, sources = inputs(local=local, package=package)
    opts = options(pair, sources)
    old = previous.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert old["tests"][RED]["status"] == "withheld"
    row = red(pair, sources)
    assert row["status"] == ("local" if local else "conditional")
    assert row["operation"]["base"]["value"]["value"] == "red"
    assert row["operation"]["head"]["value"]["value"] == "cyan"
    for side in ("base", "head"):
        events = row[side]["events"]
        (a, first), (b, second), *external = captures(events)
        assert first["parameter"] == second["parameter"] == "options" and a < b
        assert labels(first["items"]) == labels(second["items"]) == ["tone", "paper"]
        assert first["items"][0]["value"]["value"] == "grey"
        assert second["items"][0]["value"]["value"] == "red"
        writes = [(i, e) for i, e in enumerate(events) if e["kind"] == "set-key"]
        assert [(e["capture"], e["key"], e["previous"]) for _, e in writes] == [
            (a, "tone", a),
            (a, "copies", None),
            (b, "tone", b),
        ]
        i = second["items"][0]["source"]
        spread = events[i]
        assert spread["kind"] == "expand" and spread["capture"] == a
        assert labels(spread["items"]) == ["tone", "paper", "copies"]
        assert [v["source"] for v in spread["items"]] == [writes[0][0], a, writes[1][0]]
        call = events[b + 1]
        assert call["arguments"]["copies"]["value"] == 2
        assert call["arguments"]["options"]["capture"] == b
        assert all(v["source"] == i for v in call["binding"]["keywords"])
        (saved,) = [e for e in events if e.get("field") == "saved"]
        assert saved["value"]["value"] == "red"
        assert saved["value"]["entry"] == writes[0][0]
        if not local:
            ((c, third),) = external
            assert b < c and third["parameter"] == "attrs"
            (effect,) = [e for e in events if e["kind"] == "effect"]
            assert (
                effect["callee"] == ("pigment/surface.py" if package else "pigment.py") + "::note"
            )
            assert effect["result"]["entry"] == c
        else:
            assert not external


def test_dictionary_replacement_and_call_expansion_are_different_operations():
    pair, sources = inputs()
    apply_call(
        pair, 'self.apply(**{"tone":self.pick("first"), **options, "tone":self.pick("end")})'
    )
    row = red(pair, sources)
    events = row["head"]["events"]
    assert row["status"] == "conditional"
    spread = next(e for e in events if e["kind"] == "expand")
    assert labels(spread["items"]) == ["tone", "paper", "copies"]
    assert spread["items"][0]["value"]["value"] == "end"
    assert [e["value"]["value"] for e in events if e.get("field") == "sample"] == [
        "red",
        "first",
        "end",
    ]
    assert next(e for e in events if e.get("field") == "saved")["value"]["value"] == "red"


@pytest.mark.parametrize(
    "expr,seen",
    [
        ('self.apply(tone="x", **options, later=self.pick("skip"))', ["red"]),
        (
            'self.apply(**options, tone=self.pick("dup"), later=self.pick("group"))',
            ["red", "dup", "group"],
        ),
        (
            'self.apply(**options, **{"tone":self.pick("dup"), "z":self.pick("dict")}, '
            '**{"b": self.pick("skip")})',
            ["red", "dup", "dict"],
        ),
        ("self.apply(**options, **options)", ["red"]),
    ],
)
def test_duplicate_stops_at_the_merge_boundary_after_finishing_the_current_group(expr, seen):
    pair, sources = inputs()
    apply_call(pair, expr)
    row = red(pair, sources)
    assert row["status"] == "withheld" and row["head"]["status"] == "duplicate-keyword"
    events = row["head"]["events"]
    assert [e["value"]["value"] for e in events if e.get("field") == "sample"] == seen
    event = events[-1]
    assert event["kind"] == "duplicate" and event["key"] == "tone"
    assert event["first"] < event["second"]
    assert events[event["first"]]["kind"] in ("argument", "expand")
    assert events[event["second"]]["kind"] in ("argument", "expand")
    assert len(captures(events)) == 1 and not any(e["kind"] == "effect" for e in events)


def test_first_repeated_key_uses_the_expansion_order():
    pair, sources = inputs()
    apply_call(pair, 'self.apply(**options, **{"paper": 1, "tone": 0})')
    assert red(pair, sources)["head"]["events"][-1]["key"] == "paper"


def test_empty_expansion_applies_defaults_and_collects_the_parameter_spelling():
    pair, sources = inputs()
    apply_call(pair, 'self.apply(**{}, options="same spelling", tone="indigo", **{})')
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    i, second = captures(events)[1]
    assert labels(second["items"]) == ["options", "tone"]
    assert events[i + 1]["arguments"]["copies"]["value"] == 1
    assert events[i + 1]["binding"]["inputs"][-1]["kind"] == "default"


def test_fixed_target_can_receive_a_mapping_and_preserve_receiver_and_default():
    pair, sources = inputs(local=True)
    edit(
        pair, 'self.link.set_ink(options["tone"])', 'self.link.set_ink(**{"color":options["tone"]})'
    )
    row = red(pair, sources)
    events = row["head"]["events"]
    call = next(e for e in events if e["kind"] == "call" and e["callee"].endswith(".set_ink"))
    assert call["arguments"]["color"]["value"] == "red"
    assert call["arguments"]["self"]["kind"] == "instance"
    assert call["binding"]["keywords"][0]["key"] == "color"


def test_forwarded_instance_can_still_be_used_as_a_receiver():
    pair, sources = inputs()
    apply_call(pair, "self.apply(**options, owner=self)")
    edit(pair, "ink.note(self, **options)", 'ink.note(options["owner"], **options)')
    row = red(pair, sources)
    assert row["status"] == "conditional"
    events = row["head"]["events"]
    call = next(e for e in events if e["kind"] == "call" and e["callee"] == "pigment.py::note")
    assert call["arguments"]["obj"]["kind"] == "instance"
    assert call["arguments"]["obj"]["entry"] == captures(events)[1][0]


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "expr,reason",
    [
        ("self.apply(**unknown)", "unknown-mapping"),
        ("self.apply(**value)", "unknown-mapping"),
        ("self.apply(**self.data)", "unknown-mapping"),
        ("self.apply(**self.make())", "unknown-mapping"),
        ("self.apply(**None)", "unknown-mapping"),
        ("self.apply(**{**foreign})", "unknown-mapping"),
        ("self.apply(**{value: 1})", "unsupported"),
        ("self.apply(**{42: 1})", "unsupported"),
        ("self.apply(**{'': 1})", "unsupported"),
        ("self.apply(**{'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9})", "unsupported"),
        ("self.apply(**{**{**{**{}}}})", "unsupported"),
        ("self.apply(**{})", "missing-key"),
        ("self.apply(**options, **options)", "duplicate-keyword"),
        ("self.apply(1, **options)", "rejected-arguments"),
        ("self.apply(**options, self=1)", "rejected-arguments"),
        ("self.apply(*[],**options)", "unsupported"),
        ("self.apply(options)", "mapping-escape"),
        ("self.saved = options", "mapping-escape"),
        ("self.apply(guess=options)", "mapping-escape"),
        ("options['nested'] = options", "mapping-escape"),
        ("self.apply(**{'key':options})", "mapping-escape"),
        ("options.update(tone='wrong')", "mapping-escape"),
        ("options[value] = 'bad'", "unsupported"),
        ("self.apply(tone=options['missing'])", "missing-key"),
    ],
)
def test_one_uncertain_revision_blocks_the_operation(side, expr, reason):
    pair, sources = inputs()
    apply_call(pair, expr, side)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert row[side]["status"] == reason
    assert row["head" if side == "base" else "base"]["status"] == "supported"


def test_merge_boundary_matches_an_independently_written_python_call():
    # This local oracle contains no project or captured source text.
    seen = []

    def mark(value):
        seen.append(value)
        return value

    def consume(**items):
        pytest.fail("duplicate keyword entered the callee")

    supplied = {"tone": 0}
    with pytest.raises(TypeError):
        consume(**supplied, tone=mark(1), extra=mark(2), **{"late": mark(3)})
    pair, sources = inputs()
    apply_call(
        pair,
        'self.apply(**options, tone=self.pick(1), extra=self.pick(2), **{"late":self.pick(3)})',
    )
    events = red(pair, sources)["head"]["events"]
    assert [e["value"]["value"] for e in events if e.get("field") == "sample"][1:] == seen == [1, 2]


def test_prior_write_and_read_links_are_local_to_each_capture():
    pair, sources = inputs()
    apply_call(
        pair, 'options["tone"]="one"\n        options["tone"]="two"\n        self.apply(**options)'
    )
    view = red(pair, sources)["head"]
    writes = [
        (i, e)
        for i, e in enumerate(view["events"])
        if e.get("kind") == "set-key" and e["key"] == "tone"
    ]
    first, second, third, other = writes
    assert second[1]["previous"] == first[0]
    assert third[1]["previous"] == second[0]
    assert other[1]["previous"] != third[0]
    saved = next(e["value"] for e in view["events"] if e.get("field") == "saved")
    assert saved["value"] == "two" and saved["mapping"] == first[1]["capture"]
    assert saved["entry"] == third[0] and saved["key"] == "tone"


def test_named_parameter_from_position_and_expansion_is_rejected_after_argument_effects():
    pair, sources = inputs()
    from scripts.evaluate_keyword_forwarding import START

    edit(pair, START, 'self.route(color, **{"value": self.pick("again")}, later=self.pick("last"))')
    row = red(pair, sources)
    events = row["head"]["events"]
    assert events[-1]["kind"] == "reject" and not captures(events)
    assert events[-1]["binding"]["rejection"]["reason"] == "multiple values"
    assert [e["value"]["value"] for e in events if e.get("field") == "sample"] == ["again", "last"]


def test_map_parameter_named_like_an_import_cannot_publish_a_module():
    pair, sources = inputs()
    edit(pair, "copies=1, **options", "copies=1, **ink")
    edit(pair, "ink.note(self, **options)", "ink.note(self, **ink)")
    row = red(pair, sources)
    assert row["head"]["status"] == "mapping-escape" and "operation" not in row


@pytest.mark.parametrize(
    "new",
    [
        "def note(obj, **attrs):\n    attrs['tone'] = 3\n    return 2",
        "def note(obj, **attrs):\n    obj.leak = attrs\n    return 2",
        "def note(obj, **attrs):\n    return attrs",
        "def note(obj, **attrs):\n    return attrs.get('tone')",
        "def note(obj, **attrs):\n    return callback(**attrs)",
        "def note(obj, **attrs: dict):\n    return 2",
        "def note(obj, *args, **attrs):\n    return 2",
        "def note(obj, **obj):\n    return 2",
        "def note(obj, tone, paper):\n    return paper[0]",
        "def note(obj, **attrs):\n    return attrs['missing']",
    ],
)
def test_repinning_does_not_permit_mapping_escape_or_unbounded_provider_effects(new):
    from scripts.evaluate_keyword_forwarding import NOTE

    pair, sources = inputs(package=True)
    files = sources["head"]["files"]
    files["pigment/surface.py"] = files["pigment/surface.py"].replace(NOTE, "\n" + new + "\n")
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row


@pytest.mark.parametrize(
    "which",
    [
        "seed",
        "source",
        "capture",
        "mapping",
        "key",
        "entry",
        "order",
        "items",
        "previous",
        "expanded",
        "typed",
        "label",
        "side",
        "parent",
        "omit",
        "link",
        "pin",
        "runner",
        "malformed",
    ],
)
def test_changed_history_even_with_recomputed_link_is_unverified(which):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import keyword_forwarding_check

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))
    row = claim["tests"][RED]
    events = row["head"]["events"]
    (a, first), (b, second), (c, third) = captures(events)
    saved = next(e["value"] for e in events if e.get("field") == "saved")
    spread = next(e for e in events if e["kind"] == "expand")
    write = next(e for e in events if e["kind"] == "set-key")
    match which:
        case "seed":
            first["items"][0]["value"]["value"] = "red"
        case "source":
            second["items"][0]["source"] = a
        case "capture":
            events[b + 1]["arguments"]["options"]["capture"] = a
        case "mapping":
            saved["mapping"] = c
        case "key":
            saved["key"] = "paper"
        case "entry":
            saved["entry"] = b
        case "order":
            spread["items"].reverse()
        case "items":
            third["items"].clear()
        case "previous":
            write["previous"] = None
        case "expanded":
            spread["capture"] = b
        case "typed":
            spread["items"][-1]["value"]["value"] = 2.0
        case "label":
            events[b + 1]["binding"]["keywords"][0]["key"] = "paper"
        case "side":
            row["head"]["identity"] = row["base"]["identity"]
        case "parent":
            claim["parent"]["tests"][RED]["status"] = "unproved"
        case "omit":
            events.remove(write)
        case "pin":
            opts["bindings"]["head"] = opts["bindings"]["base"]
        case "runner":
            opts["pins"]["head"] = opts["pins"]["base"]
    claim["links"][RED] = canonical_hash([claim["parent"]["links"][RED], row])
    if which == "link":
        claim["links"].clear()
    if which == "malformed":
        claim = None
    assert keyword_forwarding_check.verify(pair, claim, **opts) == dict(status="unverified")


def test_archive_rejects_invented_value_on_the_unresolved_call():
    from codeimpact.real_evaluate import canonical_hash
    from scripts import keyword_forwarding_check

    pair, runner = archive()
    opts = options(pair, dict(base=None, head=None), runner)
    claim = propose(pair, opts)
    row = claim["tests"][RELAY]
    row["head"]["forwarding"][1]["initial"][0]["literal"] = "False"
    claim["links"][RELAY] = canonical_hash([claim["parent"]["links"][RELAY], row])
    assert keyword_forwarding_check.verify(pair, claim, **opts) == dict(status="unverified")


def test_verification_does_not_use_forward_collector_or_binder(monkeypatch):
    from scripts import call_binding, call_effects, keyword_forwarding, keyword_forwarding_check

    pair, sources = inputs()
    apply_call(pair, 'self.apply(**{**options, "tone":"purple"})')
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*args, **kw):
        pytest.fail("proposal used during verification")

    for owner, attr in (
        (keyword_forwarding, "propose"),
        (keyword_forwarding, "_side"),
        (keyword_forwarding.Forward, "arguments"),
        (keyword_forwarding.Forward, "read"),
        (call_binding, "bind"),
        (call_effects, "propose"),
    ):
        monkeypatch.setattr(owner, attr, forbidden)
    review = keyword_forwarding_check.verify(pair, claim, **opts)
    assert review["status"] == "verified" and review["tests"] == claim["tests"]


def test_controls_and_source_display_are_repeatable_and_never_select_tests(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_keyword_forwarding as study

    def forbidden(*args, **kw):
        pytest.fail("unexpected production analyzer construction")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    values = study.examples()
    assert values == study.examples(reverse=True)
    assert values.pop("stale") == dict(status="unverified")
    assert {k: v["tests"][RED]["status"] for k, v in values.items()} == {
        "local": "local",
        "forward": "conditional",
        "package": "conditional",
        "merge": "conditional",
        "duplicate": "withheld",
        "missing": "withheld",
        "escape": "withheld",
        "unknown": "withheld",
        "rejected": "withheld",
        "unchanged": "unproved",
        "unbound": "withheld",
    }
    demo = study.demo()
    assert demo == study.demo(reverse=True)
    assert "Duplicate 'tone'" in demo and "saved = 'red'" in demo
    assert "'violet' -> 'cyan'" in demo
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("['default_value', 'choices']") == 2
    assert trace.count("unresolved call to str") == 2


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_call_effects as previous
    from scripts import evaluate_keyword_forwarding as study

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
    assert result["keyword_forwarding"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("keyword_forwarding")
    assert result == expected
