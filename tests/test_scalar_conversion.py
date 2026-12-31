"""Builtin identity, conversion and argument values in source-only fixture reviews."""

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


def test_archive_projects_explicit_value_without_crossing_external_boundary():
    from scripts import evaluate_keyword_forwarding as previous

    pair, runner = archive()
    earlier = previous.review(pair, runner)
    prior = earlier["tests"][RELAY]
    assert prior["head"]["forwarding"][1]["initial"][0]["source"] == "unresolved-call"

    from scripts import evaluate_scalar_conversion as study

    result = study.review(pair, runner)
    assert result["status"] == "verified"
    assert result["runner_sha256"] == earlier["runner_sha256"]
    row = result["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        view = row[side].copy()
        projection = view.pop("projection")
        assert view == prior[side] and view["events"] == []
        assert view["status"] == "unbound-parent" and view["boundary"]["site"][0] == 56
        assert projection["status"] == "conditional" and projection["needs"]
        assert projection["parameter"][0] == 83
        conversion = projection["conversion"]
        assert conversion["callee"] == "builtins.str" and conversion["site"][0] == 85
        assert conversion["input"]["origin"][0] == 57
        assert conversion["input"]["value"] is False and conversion["input_type"] == "bool"
        assert conversion["output"]["value"] == "False" and conversion["output_type"] == "str"
        assert projection["target"] == "act.DeclareLaunchArgument"
        assert projection["site"][0] == 80
        assert projection["positional"][0]["value"] == "use_sim_time"
        default, choices = projection["keywords"]
        assert default == dict(key="default_value", value=conversion["output"])
        assert choices["key"] == "choices" and choices["value"]["origin"][0] == 84
        assert choices["value"]["value"] == ["true", "false", "True", "False"]


def inputs(**kwargs):
    from scripts.evaluate_scalar_conversion import example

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
    from scripts import scalar_conversion

    return scalar_conversion.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import scalar_conversion_check

    opts = options(pair, sources)
    record = scalar_conversion_check.verify(pair, propose(pair, opts), **opts)
    assert record["status"] == "verified"
    return record["tests"][RED]


def edit(pair, old, new, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


def change(pair, new):
    from scripts.evaluate_scalar_conversion import EXPR

    edit(pair, EXPR, new)


def conversions(view):
    return [e for e in view["events"] if e["kind"] == "conversion"]


@pytest.mark.parametrize("variant", [{}, {"local": True}, {"package": True}])
def test_resolve_before_nested_argument_and_propagate_exact_value(variant):
    pair, sources = inputs(**variant)
    result = red(pair, sources)
    assert result["status"] == ("local" if variant.get("local") else "conditional")
    assert [a[0] for a in result["needs"]].count("builtins") == 1
    for side in ("base", "head"):
        view = result[side]
        events = view["events"]
        (convert,) = conversions(view)
        lookup = events[convert["lookup"]]
        assert lookup["kind"] == "builtin" and lookup["callee"] == "builtins.str"
        assert lookup["site"] == convert["callable_site"]
        atom = convert["input"]
        assert atom["value"] is False and convert["input_type"] == "bool"
        i = events.index(convert)
        assert convert["lookup"] < atom["via"] < atom["write"] < i
        assert events[atom["via"]]["callee"].endswith(".pick")
        assert events[atom["write"]]["field"] == "sample"
        assert events[i - 1]["value"] == atom and events[i - 1]["lookup"] == convert["lookup"]
        write = events[i + 1]
        assert write["kind"] == "set-key" and write["value"] == dict(convert["output"], via=i)
        expanded = next(e for e in events[i:] if e["kind"] == "expand")
        assert expanded["items"][0]["value"] == write["value"]
        assert expanded["items"][0]["source"] == i + 1
    op = result["operation"]
    assert op["base"]["value"]["value"] == "False" and op["head"]["value"]["value"] == "cyan"


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("str(False)", "False"),
        ("str(True)", "True"),
        ("str(None)", "None"),
        ("str(0)", "0"),
        ('str("0")', "0"),
        ('bool("False")', True),
        ('bool("")', False),
        ("bool(None)", False),
        ("bool(0)", False),
        ("bool(1)", True),
        ("bool(False)", False),
        ("int(True)", 1),
        ("int(False)", 0),
        ("int(3)", 3),
        ('int("-003")', -3),
        ('int("+000")', 0),
        ('int("18446744073709551615")', 2**64 - 1),
        ('str(int("-1"))', "-1"),
        ('str(options["tone"])', "grey"),
        ("str(self.seed)", "3"),
    ],
)
def test_closed_conversions_preserve_exact_type(expr, expected):
    pair, sources = inputs()
    change(pair, expr)
    row = red(pair, sources)
    assert row["status"] == "conditional"
    step = conversions(row["head"])[-1]
    assert step["output_type"] == type(expected).__name__
    actual = step["output"]["value"]
    assert type(actual) is type(expected) and actual == expected
    if "options" in expr:
        assert step["input"]["key"] == "tone"
        assert step["input"]["mapping"] == step["input"]["entry"]
    if "seed" in expr:
        assert row["head"]["events"][step["input"]["write"]]["field"] == "seed"


def test_nested_builtins_are_pending_in_reverse_order():
    pair, sources = inputs()
    change(pair, 'str(bool(int("0")))')
    events = red(pair, sources)["head"]["events"]
    assert [e["callee"] for e in events if e["kind"] == "builtin"] == [
        "builtins.str",
        "builtins.bool",
        "builtins.int",
    ]
    chain = [e for e in events if e["kind"] == "conversion"]
    assert [e["output_type"] for e in chain] == ["int", "bool", "str"]
    for step, following in zip(chain[:-1], chain[1:], strict=True):
        assert following["input"] == dict(step["output"], via=events.index(step))


@pytest.mark.parametrize(
    ("expr", "reason"),
    [
        ("str()", "open-conversion"),
        ("int(value,10)", "open-conversion"),
        ("str(object=value)", "open-conversion"),
        ("str(*value)", "open-conversion"),
        ("int(None)", "unproved-conversion"),
        ('int("2_1")', "unproved-conversion"),
        ('int("٢")', "unproved-conversion"),
        ('int("+-1")', "unproved-conversion"),
        ('int("18446744073709551616")', "conversion-limit"),
        ("str(self)", "unknown-scalar"),
        ("bool(options)", "mapping-escape"),
        ("str(self.missing)", "missing-field"),
        ("float(value)", "unknown-callable"),
        ("str(self.unknown())", "unknown-method"),
        ("str(0.5)", "unsupported"),
        ('str("' + "x" * 257 + '")', "unsupported"),
        ("str(" * 7 + "value" + ")" * 7, "call-limit"),
    ],
)
def test_open_or_unbounded_inputs_stop_before_forwarding(expr, reason):
    pair, sources = inputs()
    change(pair, expr)
    row = red(pair, sources)
    assert "operation" not in row and row["status"] == "withheld"
    assert row["head"]["status"] == reason
    assert not any(e["kind"] in ("conversion", "set-key") for e in row["head"].get("events", []))


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("value, **options", "value, str=None, **options"),
        ("value, **options", "value, *, str=None, **options"),
        ("self.apply(**options)", "self.apply(**options)\n        str = self.pick"),
        ("self.apply(**options)", "self.apply(**options)\n        def str():\n            pass"),
        ("import pigment as ink", "import pigment as str"),
    ],
)
def test_shadowing_even_after_load_stops_before_nested_argument(old, new):
    pair, sources = inputs()
    edit(pair, old, new)
    row = red(pair, sources)
    assert row["status"] == "withheld" and row["head"]["status"] == "shadowed-builtin"
    assert not any(e.get("callee", "").endswith(".pick") for e in row["head"]["events"])


def test_method_named_str_and_bare_str_have_different_resolution():
    pair, sources = inputs()
    edit(pair, "def pick(", "def str(")
    change(pair, "str(self.str(value))")
    view = red(pair, sources)["head"]
    (step,) = conversions(view)
    assert view["events"][step["input"]["via"]]["callee"].endswith("Palette.str")
    assert step["callee"] == "builtins.str"


def test_keyword_capture_named_str_blocks_the_builtin():
    pair, sources = inputs()
    text = pair.head.files[DRIVER]
    pair.head.files[DRIVER] = text.replace("options", "str")
    assert red(pair, sources)["head"]["status"] == "shadowed-builtin"


def test_diagnostic_depends_on_the_lexical_scope_and_explicit_input():
    from scripts import evaluate_keyword_forwarding as previous
    from scripts import scalar_conversion, scalar_conversion_check, scalar_conversion_contract
    from scripts.atlas_core import Revision

    pair, runner = archive()
    old = previous.review(pair, runner)["tests"][RELAY]["head"]
    path = old["owner"].split("::")[0]
    text = pair.head.files[path]
    for suffix in (
        "str = None",
        "from other import str",
        "import other as str",
        "from other import *",
        "__builtins__ = other",
        "def str(x): return x",
        "class str: pass",
        "def alter():\n    global str\n    str = None",
        "globals()['str'] = other",
    ):
        pair.head.files[path] = text + "\n" + suffix + "\n"
        for module in (scalar_conversion, scalar_conversion_check):
            result = scalar_conversion_contract.diagnostic(
                Revision(pair.head, {}, None), old, module._project
            )
            assert result == dict(old, projection={"status": "unresolved"})
    # Same source width and sites, changed explicit input. The default remains False.
    pair.head.files[path] = text.replace("default_value=False)", 'default_value="off")', 1)
    for module in (scalar_conversion, scalar_conversion_check):
        result = scalar_conversion_contract.diagnostic(
            Revision(pair.head, {}, None), old, module._project
        )
        step = result["projection"]["conversion"]
        assert step["input"]["value"] == step["output"]["value"] == "off"


def test_keywords_preserve_explicit_argument_provenance_and_converted_default():
    pair, sources = inputs()
    edit(pair, "self.route(False,", "self.route(")
    edit(pair, "value, **options", "value=True, **options")
    change(pair, "str(value)")
    edit(pair, "self.apply(**options)", 'self.apply(**{**options, "copies": int(False)})')
    row = red(pair, sources)
    view = row["head"]
    default, copies = conversions(view)
    call = next(
        e for e in view["events"] if e.get("callee", "").endswith(".apply") and e["kind"] == "call"
    )
    assert default["input"]["value"] is True
    assert default["input"]["origin"][0] == 25 and default["output"]["value"] == "True"
    count = call["arguments"]["copies"]
    assert type(count["value"]) is int and count["value"] == 0
    assert view["events"][count["via"]] == copies


def test_a_pinned_external_function_cannot_gain_open_callbacks():
    pair, sources = inputs()
    files = sources["head"]["files"]
    files["pigment.py"] = files["pigment.py"].replace("return obj.last", "return str(obj.last)")
    row = red(pair, sources)
    assert row["status"] == "withheld"
    assert row["head"]["status"] == "open-effect"


@pytest.mark.parametrize(
    "change_kind",
    [
        "input_type",
        "callee",
        "site",
        "false_as_zero",
        "output",
        "via",
        "order",
        "assumption",
        "claim",
        "parent",
        "missing",
        "malformed",
    ],
)
def test_changed_evidence_fails_even_with_new_outer_link(change_kind):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import scalar_conversion_check

    pair, sources = inputs()
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))
    row = claim["tests"][RED]
    view = row["head"]
    (step,) = conversions(view)
    events = view["events"]
    if change_kind in {"input_type", "callee", "site"}:
        step[change_kind] = "forged"
    elif change_kind == "false_as_zero":
        step["input"]["value"] = 0
    elif change_kind == "output":
        step["output"]["value"] = False
    elif change_kind == "via":
        events[events.index(step) + 1]["value"]["via"] = step["lookup"]
    elif change_kind == "order":
        events.reverse()
    elif change_kind == "assumption":
        row["needs"].pop()
    elif change_kind == "claim":
        row["operation"]["base"]["value"]["value"] = "false"
    elif change_kind == "parent":
        claim["parent"]["tests"][RED]["status"] = "local"
    elif change_kind == "missing":
        events.remove(step)
    claim["links"][RED] = canonical_hash([claim["parent"]["links"][RED], row])
    if change_kind == "malformed":
        claim = None
    assert scalar_conversion_check.verify(pair, claim, **opts) == dict(status="unverified")


def test_archive_refuses_non_typed_argument_and_fabricated_reach():
    from codeimpact.real_evaluate import canonical_hash
    from scripts import scalar_conversion_check

    pair, runner = archive()
    opts = options(pair, dict(base=None, head=None), runner)
    proof = propose(pair, opts)
    for key in ("origin", "input", "keyword", "executed"):
        claim = json.loads(json.dumps(proof))
        row = claim["tests"][RELAY]
        p = row["base"]["projection"]
        if key == "origin":
            p["conversion"]["input"]["origin"] = p["parameter"]
        elif key == "input":
            p["conversion"]["input"]["value"] = 0
        elif key == "keyword":
            p["keywords"][0]["value"]["value"] = False
        else:
            row["base"]["events"].append(p["conversion"])
        claim["links"][RELAY] = canonical_hash([claim["parent"]["links"][RELAY], row])
        assert scalar_conversion_check.verify(pair, claim, **opts) == {"status": "unverified"}


def test_verifier_works_without_forward_lookup_conversion_or_binder(monkeypatch):
    from scripts import call_binding, keyword_forwarding, scalar_conversion, scalar_conversion_check

    pair, sources = inputs()
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*args, **kw):
        pytest.fail("proposal used during verification")

    for owner, attr in (
        (scalar_conversion, "propose"),
        (scalar_conversion, "_resolve"),
        (scalar_conversion, "_convert"),
        (scalar_conversion.Forward, "call"),
        (keyword_forwarding, "propose"),
        (call_binding, "bind"),
    ):
        monkeypatch.setattr(owner, attr, forbidden)
    review = scalar_conversion_check.verify(pair, claim, **opts)
    assert review["status"] == "verified" and review["tests"] == claim["tests"]


def test_controls_and_displays_are_repeatable_and_independent_of_production(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_scalar_conversion as study

    def forbidden(*args, **kw):
        pytest.fail("unexpected production analyzer construction")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    values = study.examples()
    assert values == study.examples(reverse=True)
    assert values.pop("stale") == dict(status="unverified")
    assert values["unchanged"]["tests"][RED]["status"] == "unproved"
    assert values["unbound"]["tests"][RED]["status"] == "withheld"
    demo = study.demo()
    assert demo == study.demo(reverse=True)
    assert "'False' (str) -> True (bool)" in demo and "shadowed-builtin" in demo
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("False (bool) -> 'False' (str)") == 2
    assert trace.count("default_value='False'") == 2
    assert "Withheld" in trace


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_keyword_forwarding as previous
    from scripts import evaluate_scalar_conversion as study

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
    assert result["scalar_conversion"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("scalar_conversion")
    assert result == expected
