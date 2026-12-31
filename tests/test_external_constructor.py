"""Pinned external constructors and returned-object provenance in source-only fixture reviews."""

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


def test_archive_distinguishes_two_external_results_without_asserting_dispatch():
    from scripts import evaluate_scalar_conversion as previous

    pair, runner = archive()
    before = previous.review(pair, runner)
    earlier = before["tests"][RELAY]
    assert earlier["head"]["projection"]["target"] == "act.DeclareLaunchArgument"
    assert "external_calls" not in earlier["head"]

    from scripts import evaluate_external_constructor as study

    result = study.review(pair, runner)
    assert result["status"] == "verified" and result["runner_sha256"] == before["runner_sha256"]
    row = result["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        current = row[side].copy()
        argument, returned = current.pop("external_calls")
        assert current == earlier[side] and current["events"] == []
        assert current["boundary"]["site"][0] == 56
        assert argument["candidate"] == "launch.actions.DeclareLaunchArgument"
        assert returned["candidate"] == "launch.substitutions.LaunchConfiguration"
        assert [item["import_site"][0] for item in (argument, returned)] == [4, 6]
        assert [item["site"][0] for item in (argument, returned)] == [80, 81]
        for item in (argument, returned):
            assert item["status"] == "import-only" and item["binding"] is None
            assert item["object"] is None and item["declaration"]["version"] is None
            assert item["positional"][0]["value"] == "use_sim_time"
        assert argument["keywords"] == current["projection"]["keywords"]
        assert argument["consumer"]["callee"] == "self._action_list.add_action"
        assert argument["consumer"]["index"] == 0
        assert returned["keywords"] == []
        dest = returned["consumer"]
        assert [v[0] for v in dest["returns"]] == [81, 85]
        assert dest["field"] == "_use_sim_time" and dest["assignment"][0] == 57


def inputs(**kwargs):
    from scripts.evaluate_external_constructor import example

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
    from scripts import external_constructor

    return external_constructor.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import external_constructor_check

    opts = options(pair, sources)
    record = external_constructor_check.verify(pair, propose(pair, opts), **opts)
    assert record["status"] == "verified"
    return record["tests"][RED]


def edit(pair, old, new, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


def change(pair, expr):
    from scripts.evaluate_external_constructor import EXPR

    edit(pair, EXPR, expr)


def events(view, kind):
    return [e for e in view["events"] if e["kind"] == kind]


def alter(sources, old, new, path="pigment.py", side="head"):
    files = sources[side]["files"]
    assert old in files[path]
    files[path] = files[path].replace(old, new, 1)


@pytest.mark.parametrize("package", [False, True])
@pytest.mark.parametrize("direct", [False, True])
def test_pinned_class_binding_and_consumer_link(package, direct):
    from scripts import evaluate_scalar_conversion as prior

    pair, sources = inputs(package=package, direct=direct)
    opts = options(pair, sources)
    old = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert old["tests"][RED]["status"] == "withheld"
    row = red(pair, sources)
    assert row["status"] == "conditional"
    assert {n for n, _ in row["needs"]} >= {"builtins", "resolution", "allocation"}
    for side in ("base", "head"):
        view = row[side]
        info = view["external"]
        path = "pigment/surface.py" if package else "pigment.py"
        assert info["source_sha256"] == opts["bindings"][side]["files"][path]
        assert info["class_id"] == path + "::Swatch"
        assert info["alias"] == ("Chip" if direct else "ink")
        assert info["public"] == "pigment.Swatch" and info["direct"] is direct
        assert bool(info["export"]) is package
        (init,) = events(view, "initialize")
        history = view["events"]
        lookup = history[init["lookup"]]
        assert lookup["kind"] == "constructor-lookup" and lookup["callee"] == info["class_id"]
        args = init["arguments"]
        assert args["self"]["allocation"] == history.index(init)
        assert init["binding"]["bindings"]["self"] == 0
        assert init["binding"]["inputs"][0]["origin"] == lookup["site"]
        assert args["name"]["value"] == "sample" and args["paper"]["value"] == "linen"
        assert args["copies"]["value"] == 2 and args["tone"]["value"] == "False"
        assert history[args["tone"]["via"]]["kind"] == "conversion"
        copies, tone, paper = init["binding"]["keywords"]
        assert [v["key"] for v in (copies, tone, paper)] == ["copies", "tone", "paper"]
        assert (
            init["lookup"]
            < copies["source"]
            < tone["source"]
            == paper["source"]
            < history.index(init)
        )
        assert history[tone["source"]]["kind"] == "expand"
        (result,) = events(view, "object-return")
        assert result["result"] == args["self"] and result["site"] == init["site"]
        (ink,) = [e["value"] for e in events(view, "write") if e["field"] == "ink"]
        obj = ink["object"]
        assert obj["allocation"] == result["allocation"] and history[obj["returned"]] == result
        assert history[obj["write"]]["field"] == "current"
        assert history[ink["object_write"]]["allocation"] == obj["allocation"]
        assert history[ink["object_write"]]["value"] == args["tone"]
    assert row["operation"]["base"]["value"]["value"] == "False"
    assert row["operation"]["head"]["value"]["value"] == "cyan"


def test_resolve_public_alias_back_to_actual_class():
    pair, sources = inputs(package=True)
    alter(sources, "class Swatch:", "class Sample:", "pigment/surface.py")
    alter(sources, "Surface, Swatch", "Surface, Sample as Swatch", "pigment/__init__.py")
    row = red(pair, sources)
    assert row["status"] == "conditional"
    info = row["head"]["external"]
    assert info["class_id"] == "pigment/surface.py::Sample" and info["public"] == "pigment.Swatch"


def test_same_call_site_two_equal_inputs_still_have_distinct_results():
    from scripts.evaluate_external_constructor import control

    row = control("twice")["tests"][RED]
    head = row["head"]
    first, second = events(head, "object-return")
    assert first["site"] == second["site"] and first["allocation"] != second["allocation"]
    writes = [e["value"] for e in events(head, "write") if e["field"] == "ink"]
    assert [v["value"] for v in writes] == ["False", "False"]
    assert [v["object"]["allocation"] for v in writes] == [
        first["allocation"],
        second["allocation"],
    ]
    assert writes[0]["object_write"] < second["allocation"] < writes[1]["object_write"]


def test_first_object_survives_different_later_allocation_and_local_return():
    pair, sources = inputs()
    edit(
        pair,
        "self.current = item",
        """self.current = self.relay(item)
        self.other = ink.Swatch("other", tone="blue")""",
    )
    pair.head.files[DRIVER] += "\n    def relay(self, value):\n        return value\n"
    head = red(pair, sources)["head"]
    first, second = events(head, "object-return")
    (ink,) = [e["value"] for e in events(head, "write") if e["field"] == "ink"]
    assert ink["object"]["allocation"] == first["allocation"] and ink["value"] == "False"
    assert ink["object_write"] < second["allocation"]
    assert head["events"][ink["object"]["via"]]["callee"].endswith(".relay")


def test_last_value_for_the_same_object_field_and_default_origin():
    pair, sources = inputs()
    change(pair, 'ink.Swatch("sample", **options)')
    alter(sources, "self.copies = copies", "self.copies = copies\n        self.tone = copies")
    view = red(pair, sources)["head"]
    (init,) = events(view, "initialize")
    token = init["binding"]["inputs"][init["binding"]["bindings"]["copies"]]
    assert token["kind"] == "default"
    assert token["origin"] == init["arguments"]["copies"]["origin"]
    assert init["arguments"]["copies"]["value"] == 1
    (ink,) = [e["value"] for e in events(view, "write") if e["field"] == "ink"]
    tone = [e for e in events(view, "object-write") if e["field"] == "tone"]
    assert len(tone) == 2 and view["events"][ink["object_write"]] == tone[-1]
    assert ink["value"] == 1


def test_constructor_collects_its_own_rest_mapping():
    pair, sources = inputs()
    alter(sources, '*, tone, copies=1, paper="plain"', "*, copies=1, **extras")
    alter(sources, "self.tone = tone", 'self.tone = extras["tone"]')
    alter(sources, "self.paper = paper", 'self.paper = extras["paper"]')
    view = red(pair, sources)["head"]
    (init,) = events(view, "initialize")
    ref = init["arguments"]["extras"]["capture"]
    assert view["events"][ref]["parameter"] == "extras"
    (tone,) = [e for e in events(view, "object-write") if e["field"] == "tone"]
    assert tone["value"]["mapping"] == ref and tone["value"]["value"] == "False"


@pytest.mark.parametrize(
    ("expr", "status"),
    [
        ('ink.Swatch("x")', "rejected-arguments"),
        ('ink.Swatch("x", other=True, **options)', "rejected-arguments"),
        ('ink.Swatch("x", self="other", **options)', "rejected-arguments"),
        ('ink.Swatch("x", name="y", **options)', "rejected-arguments"),
        ('ink.Swatch("x", "extra", **options)', "rejected-arguments"),
        ('ink.Swatch("x", tone="green", **options)', "duplicate-keyword"),
        ('ink.Other(self.pick("never"))', "unknown-external"),
        ('ink.Swatch("x", **missing)', "unknown-mapping"),
        ('ink.Swatch("x", tone=self)', "open-object-value"),
        ('ink.Swatch("x", tone=int("bad"))', "unproved-conversion"),
    ],
)
def test_no_result_after_lookup_binding_or_initialization_failure(expr, status):
    pair, sources = inputs()
    change(pair, expr)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    view = row["head"]
    assert view["status"] == status and not events(view, "object-return")
    assert not any(e["callee"].endswith(".accept") for e in events(view, "call"))
    if status == "rejected-arguments":
        (reject,) = events(view, "reject")
        assert reject["binding"]["rejection"] and not events(view, "initialize")
    if status == "unknown-external":
        assert not events(view, "constructor-lookup")
        assert sum(e["callee"].endswith(".pick") for e in events(view, "call")) == 1


@pytest.mark.parametrize("direct", [False, True])
@pytest.mark.parametrize("late", [False, True])
def test_shadowed_constructor_import_has_no_resolution(direct, late):
    pair, sources = inputs(direct=direct)
    alias = "Chip" if direct else "ink"
    if late:
        edit(pair, 'options["tone"] = "blue"', f"{alias} = None")
    else:
        edit(pair, "copies=1, **options", f"copies=1, {alias}=None, **options")
    view = red(pair, sources)["head"]
    assert view["status"] == "shadowed-import" and not events(view, "constructor-lookup")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("class Swatch:", "class Swatch(Other):"),
        ("class Swatch:", "class Swatch(metaclass=Builder):"),
        ("class Swatch:", "@dataclass\nclass Swatch:"),
        ("class Swatch:", "class Surface:"),
        ("class Swatch:", "class Swatch:\n    def __new__(cls): return other"),
        ("class Swatch:", "class Swatch:\n    def __getattr__(self,key): return 1"),
        ("def __init__(self, name", "@staticmethod\n    def __init__(self, name"),
        ("self.name = name", "raise ValueError()"),
        ("self.tone = tone", "self.tone = wrap(tone)"),
        ("self.paper = paper", "return self"),
        ("self.name = name", "foreign.name = name"),
        ("self.tone = tone", "self.__class__ = tone"),
        ("copies=1", "copies=factory()"),
        ("self.name = name", "self.name = name\n        yield name"),
        ("class Swatch:", "publish()\nclass Swatch:"),
    ],
)
def test_unproved_publication_or_hooks_cannot_create_an_object(old, new):
    pair, sources = inputs()
    alter(sources, old, new)
    row = red(pair, sources)
    assert row["status"] == "withheld" and row["head"] == {"status": "unsupported"}
    assert "operation" not in row


@pytest.mark.parametrize(
    "export",
    [
        "from .surface import Surface",
        "from .surface import Surface, Missing",
        "from .surface import Surface, Swatch as Surface",
        "from .surface import Surface, Surface as Swatch",
        "from .different import Surface, Swatch",
        "from .surface import *",
        "from .surface import Surface, Swatch\nSwatch = Surface",
    ],
)
def test_incomplete_or_ambiguous_publication(export):
    pair, sources = inputs(package=True)
    sources["head"]["files"]["pigment/__init__.py"] = export + "\n"
    assert red(pair, sources)["head"] == dict(status="unsupported")


def test_constructor_name_alone_and_unused_import_are_insufficient():
    pair, sources = inputs()
    edit(
        pair,
        'self.accept(ink.Swatch("sample", copies=copies, **options))',
        'self.link.set_ink(options["tone"])',
    )
    assert red(pair, sources)["head"] == dict(status="unsupported")


def test_reading_an_absent_field_cannot_borrow_the_project_field():
    pair, sources = inputs()
    edit(pair, "self.current.tone", "self.current.seed")
    row = red(pair, sources)
    assert row["head"]["status"] == "missing-object-field" and "operation" not in row


def test_expansion_uses_capture_and_nested_expression_follows_lookup():
    pair, sources = inputs()
    change(pair, "ink.Swatch(str(4), **options)")
    view = red(pair, sources)["head"]
    (init,) = events(view, "initialize")
    arg = init["arguments"]["name"]
    assert arg["value"] == "4"
    assert init["lookup"] < arg["via"] < init["arguments"]["self"]["allocation"]
    assert view["events"][arg["via"]]["kind"] == "conversion"


def test_pending_constructor_consumes_one_level_of_the_existing_call_limit():
    pair, sources = inputs()
    change(pair, "ink.Swatch(str(self.pick(4)), **options)")
    view = red(pair, sources)["head"]
    assert view["status"] == "call-limit" and not events(view, "object-return")
    assert view["events"][-1]["callee"] == "builtins.str"


def test_previous_scalar_proof_and_assumptions_are_preserved_without_construction():
    from scripts import evaluate_scalar_conversion as prior

    pair, sources = prior.example()
    opts = options(pair, sources)
    before = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert red(pair, sources) == before["tests"][RED]


def test_constructor_limits_and_untracked_mutation_fail_closed():
    pair, sources = inputs()
    edit(pair, "self.apply(**options)", "\n        ".join(["self.apply(**options)"] * 5))
    assert red(pair, sources)["head"] == dict(status="unsupported")
    pair, sources = inputs()
    edit(pair, "self.current = item", "self.current = item\n        item.tone = 4")
    assert red(pair, sources)["head"] == dict(status="unsupported")


@pytest.mark.parametrize(
    "field", ["version", "side", "identity", "distribution", "files", "swapped", "missing"]
)
def test_new_outer_proof_cannot_authorize_provider_pin(field):
    from scripts import external_constructor_check

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    claim = propose(pair, opts)
    bindings = opts["bindings"]
    if field == "files":
        bindings["head"]["files"]["pigment/__init__.py"] = "0" * 64
    elif field == "swapped":
        bindings["base"], bindings["head"] = bindings["head"], bindings["base"]
    elif field == "missing":
        bindings["head"] = None
    else:
        bindings["head"][field] = "other"
    assert external_constructor_check.verify(pair, claim, **opts) == {"status": "unverified"}


def forged(pair, opts, proof, sid):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import external_constructor_check

    proof["links"][sid] = canonical_hash([proof["parent"]["links"][sid], proof["tests"][sid]])
    assert external_constructor_check.verify(pair, proof, **opts) == dict(status="unverified")


@pytest.mark.parametrize(
    "field",
    [
        "public",
        "hash",
        "lookup",
        "receiver",
        "slot",
        "argument",
        "result",
        "field",
        "return-site",
        "allocation",
        "order",
        "write",
        "cross-object",
        "operation",
        "assumption",
        "parent",
        "extra",
    ],
)
def test_recomputed_links_do_not_hide_provenance_changes(field):
    pair, sources = inputs(package=True)
    edit(pair, "self.apply(**options)", "self.apply(**options)\n        self.apply(**options)")
    opts = options(pair, sources)
    proof = json.loads(json.dumps(propose(pair, opts)))
    row = proof["tests"][RED]
    head = row["head"]
    first, second = events(head, "initialize")
    a, b = events(head, "object-return")
    first_read, last_read = [e["value"] for e in events(head, "write") if e["field"] == "ink"]
    if field == "public":
        head["external"]["public"] = "other.Swatch"
    elif field == "hash":
        head["external"]["source_sha256"] = "0" * 64
    elif field == "lookup":
        second["lookup"] = first["lookup"]
    elif field == "receiver":
        first["implicit_receiver"] = "name"
    elif field == "slot":
        first["binding"]["bindings"]["name"] = 0
    elif field == "argument":
        second["arguments"]["tone"]["value"] = False
    elif field == "result":
        b["result"] = a["result"]
    elif field == "field":
        last_read["field"] = "paper"
    elif field == "return-site":
        last_read["object"]["returned"] = first_read["object"]["returned"]
    elif field == "allocation":
        last_read["object"]["allocation"] = a["allocation"]
    elif field == "order":
        head["events"].reverse()
    elif field == "write":
        last_read["object_write"] = first_read["object_write"]
    elif field == "cross-object":
        last_read.update(first_read)
    elif field == "operation":
        row["operation"]["base"]["value"]["object"]["returned"] = 0
    elif field == "assumption":
        row["needs"].pop()
    elif field == "parent":
        proof["parent"]["tests"][RED]["status"] = "local"
    elif field == "extra":
        proof["unused"] = True
    forged(pair, opts, proof, RED)


def test_import_only_record_refuses_invented_class_binding_or_returned_object():
    pair, runner = archive()
    opts = options(pair, dict(base=None, head=None), runner)
    raw = json.dumps(propose(pair, opts))
    for key in ("candidate", "binding", "object", "consumer", "keywords"):
        proof = json.loads(raw)
        argument, result = proof["tests"][RELAY]["head"]["external_calls"]
        result[key] = argument[key] if key not in ("binding", "object") else {"proved": True}
        forged(pair, opts, proof, RELAY)


def test_archive_alias_rebinding_cannot_create_candidate_identity():
    from scripts import evaluate_scalar_conversion as prior
    from scripts import (
        external_constructor,
        external_constructor_check,
        external_constructor_contract,
    )
    from scripts.atlas_core import Revision

    pair, runner = archive()
    old = prior.review(pair, runner)["tests"][RELAY]["head"]
    path = old["owner"].split("::")[0]
    text = pair.head.files[path]
    for suffix in (
        "act = None",
        "from other import sub",
        "import other as act",
        "from other import *",
        "def sub(): pass",
        "def swap():\n    act.item = None",
    ):
        pair.head.files[path] = text + "\n" + suffix + "\n"
        for module in (external_constructor, external_constructor_check):
            result = external_constructor_contract.diagnostic(
                Revision(pair.head, {}, None),
                old,
                dict(declaration=dict(name="launch")),
                module._import,
            )
            assert result == old


def test_checker_rebuilds_without_forward_resolver_or_binder(monkeypatch):
    from scripts import (
        call_binding,
        external_constructor,
        external_constructor_check,
        scalar_conversion,
    )

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    proof = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected forward pass")

    for target, attr in (
        (external_constructor, "propose"),
        (external_constructor, "_publish"),
        (external_constructor, "_side"),
        (external_constructor.Forward, "call"),
        (scalar_conversion, "propose"),
        (call_binding, "bind"),
    ):
        monkeypatch.setattr(target, attr, forbidden)
    verified = external_constructor_check.verify(pair, proof, **opts)
    assert verified["status"] == "verified" and verified["tests"] == proof["tests"]
    assert external_constructor_check.verify(pair, None, **opts) == dict(status="unverified")


def test_controls_are_deterministic_and_offline(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_external_constructor as study

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected production analyzer")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    controls = study.examples()
    assert controls == study.examples(reverse=True)
    assert controls["stale"] == dict(status="unverified")
    assert controls["unbound"]["tests"][RED]["status"] == "withheld"
    assert controls["unchanged"]["tests"][RED]["status"] == "unproved"
    assert controls["hook"]["tests"][RED]["status"] == "withheld"
    demo = study.demo()
    assert demo == study.demo(reverse=True) and "No returned object" in demo
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("launch.actions.DeclareLaunchArgument") == 2
    assert trace.count("return L81 -> L85 -> L57") == 2 and "Withheld" in trace


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_external_constructor as study
    from scripts import evaluate_scalar_conversion as previous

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
    assert result["external_constructor"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("external_constructor")
    assert result == expected
