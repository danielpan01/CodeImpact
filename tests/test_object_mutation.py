"""Returned-object dispatch, alias lifetimes and scalar mutations in source-only fixture reviews."""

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


def test_archive_does_not_transfer_the_later_alias_to_the_earlier_call():
    from scripts import evaluate_external_constructor as previous

    pair, runner = archive()
    before = previous.review(pair, runner)
    old = before["tests"][RELAY]
    assert old["head"]["external_calls"][0]["consumer"]["site"][0] == 80
    assert "alias_sites" not in old["head"]

    from scripts import evaluate_object_mutation as study

    result = study.review(pair, runner)
    assert result["status"] == "verified" and result["runner_sha256"] == before["runner_sha256"]
    row = result["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        view = row[side].copy()
        facts = view.pop("alias_sites")
        assert view == old[side] and view["events"] == []
        assert facts["status"] == "syntax-only"
        call = facts["dispatch"]
        assert call["field"] == "_action_list" and call["member"] == "add_action"
        assert call["write"][0] == 55 and call["barrier"][0] == 56 and call["site"][0] == 80
        assert call["receiver"] is None and call["callee"] is None
        region = facts["separate_scope"]
        assert region["local"] == "previous_action_list" and region["method"] == "namespace"
        assert [region[k][0] for k in ("save", "replace", "suspend", "use", "restore")] == [
            124,
            125,
            130,
            135,
            138,
        ]
        assert facts["returned_field"] == "_use_sim_time"
        assert [(r["kind"], r["site"][0]) for r in facts["reads"]] == [
            ("mapping", 64),
            ("return", 69),
        ]


def inputs(**kwargs):
    from scripts.evaluate_object_mutation import example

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
    from scripts import object_mutation

    return object_mutation.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import object_mutation_check

    opts = options(pair, sources)
    record = object_mutation_check.verify(pair, propose(pair, opts), **opts)
    assert record["status"] == "verified"
    return record["tests"][RED]


def edit(pair, old, new, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


def events(view, kind):
    return [e for e in view["events"] if e["kind"] == kind]


def alter(sources, old, new, path="pigment.py", side="head"):
    files = sources[side]["files"]
    assert old in files[path]
    files[path] = files[path].replace(old, new, 1)


def change(pair, expr):
    from scripts.evaluate_object_mutation import CHANGE

    edit(pair, CHANGE, expr)


def ink(view):
    (write,) = [e for e in events(view, "write") if e["field"] == "ink"]
    return write["value"]


@pytest.mark.parametrize("package", [False, True])
@pytest.mark.parametrize("direct", [False, True])
def test_dispatch_and_mutation_share_one_pinned_object(package, direct):
    from scripts import evaluate_external_constructor as prior

    pair, sources = inputs(package=package, direct=direct)
    opts = options(pair, sources)
    before = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert before["tests"][RED]["status"] == "withheld"
    row = red(pair, sources)
    assert row["status"] == "conditional"
    for side in ("base", "head"):
        view = row[side]
        info = view["external"]
        history = view["events"]
        (made,) = events(view, "object-return")
        (alias,) = events(view, "alias")
        (mutation,) = events(view, "object-mutation")
        paint, read = [
            e for e in events(view, "lookup") if e["receiver"]["kind"] == "external-object"
        ]
        allocation = made["allocation"]
        assert info["class_id"] == ("pigment/surface.py" if package else "pigment.py") + "::Swatch"
        assert info["methods"] == {"paint": paint["definition"], "read": read["definition"]}
        assert alias["previous"] is None and alias["value"]["allocation"] == allocation
        assert paint["receiver"]["alias"] == history.index(alias)
        assert "alias" not in read["receiver"] and read["receiver"]["allocation"] == allocation
        assert (
            paint["callee"] == info["class_id"] + ".paint"
            and read["callee"] == info["class_id"] + ".read"
        )
        assert mutation["receiver"] == paint["receiver"] and mutation["field"] == "tone"
        prior_write = history[mutation["previous"]]
        assert prior_write["kind"] == "object-write" and prior_write["value"]["value"] == "False"
        assert prior_write["allocation"] == mutation["allocation"] == allocation
        painted, read_back = events(view, "method-return")
        assert painted["mutations"] == [history.index(mutation)] and not read_back["mutations"]
        assert history[painted["call"]]["arguments"]["self"] == paint["receiver"]
        assert painted["result"]["allocation"] == allocation
        assert ink(view)["value"] == "teal"
        assert ink(view)["object_write"] == history.index(mutation)
        assert ink(view)["via"] == read_back["call"]
        assert ink(view)["object"] == read["receiver"]
    assert row["operation"]["base"]["value"]["value"] == "teal"
    assert row["operation"]["head"]["value"]["value"] == "cyan"


def test_two_exports_of_the_parent_cannot_supply_a_separate_returned_class():
    from scripts.evaluate_external_constructor import EXPR
    from scripts.evaluate_object_mutation import METHODS

    pair, sources = inputs(package=True)
    files = sources["head"]["files"]
    files["pigment/__init__.py"] = "from .surface import Surface, Surface as Swatch\n"
    files["pigment/surface.py"] = (
        "class Surface:\n    def __init__(self):\n        self.tone = 'False'\n"
        + METHODS
        + "\nclass Swatch:\n    pass\n"
    )
    edit(pair, EXPR, "ink.Swatch()")
    row = red(pair, sources)
    assert row["head"] == {"status": "unsupported"}
    assert row["status"] == "withheld" and "operation" not in row


def test_equal_values_do_not_merge_allocations_on_local_rebinding():
    from scripts.evaluate_object_mutation import control

    head = control("rebind")["tests"][RED]["head"]
    first, second = events(head, "object-return")
    a, b = events(head, "alias")
    assert a["value"]["allocation"] == b["previous"]["allocation"] == first["allocation"]
    assert b["value"]["allocation"] == second["allocation"] != first["allocation"]
    (mutation,) = events(head, "object-mutation")
    assert mutation["allocation"] == second["allocation"]
    assert (
        ink(head)["object"]["allocation"] == first["allocation"] and ink(head)["value"] == "False"
    )
    assert head["events"][ink(head)["object_write"]]["kind"] == "object-write"


def test_parameter_rebinding_and_field_replacement_leave_earlier_alias_live():
    pair, sources = inputs()
    change(
        pair,
        """item = ink.Swatch("second", tone="amber")
        self.current = item
        alias.paint()""",
    )
    view = red(pair, sources)["head"]
    first, second = events(view, "object-return")
    accept = next(e for e in events(view, "call") if e["callee"].endswith(".accept"))
    assert accept["arguments"]["item"]["allocation"] == first["allocation"]
    assert "alias" not in accept["arguments"]
    assert events(view, "object-mutation")[0]["allocation"] == first["allocation"]
    assert ink(view)["object"]["allocation"] == second["allocation"]
    assert ink(view)["value"] == "amber"


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ('alias.tone = "violet"', "violet"),
        ("self.current.tone = 0", 0),
        ("second = alias\n        second.tone = False", False),
        ('back = alias.paint()\n        back.tone = "violet"', "violet"),
        ('alias.paint(color="violet").paint()', "teal"),
        ('alias.paint(**{"color": "amber"})', "amber"),
        ("alias.paint(color=alias.read())", "False"),
        ("alias.paint(color=None)", None),
        ('ink.Swatch("second", tone="blue").paint()', "False"),
    ],
)
def test_alias_sources_and_exact_value_types(expr, expected):
    pair, sources = inputs()
    change(pair, expr)
    row = red(pair, sources)
    assert row["status"] == "conditional"
    actual = ink(row["head"])["value"]
    assert type(actual) is type(expected) and actual == expected


def test_repeated_writes_retain_predecessors_and_snapshot_earlier_read():
    pair, sources = inputs()
    change(
        pair,
        '''self.before = alias.read()
        alias.paint(color="blue")
        self.mid = item.read()
        self.current.tone = "amber"''',
    )
    view = red(pair, sources)["head"]
    history = view["events"]
    first, last = events(view, "object-mutation")
    assert (
        history[last["previous"]] == first and history[first["previous"]]["kind"] == "object-write"
    )
    values = {e["field"]: e["value"] for e in events(view, "write")}
    assert [values[k]["value"] for k in ("before", "mid", "ink")] == ["False", "blue", "amber"]
    assert values["mid"]["object_write"] == last["previous"]
    assert ink(view)["object_write"] == history.index(last)


def test_sibling_method_call_and_returned_self_use_the_same_receiver():
    pair, sources = inputs()
    alter(sources, "self.tone = color", "self.assign(color)")
    sources["head"]["files"]["pigment.py"] += """
    def assign(self, value):
        second = self
        second.tone = value
"""
    head = red(pair, sources)["head"]
    child, parent, read = events(head, "method-return")
    assert child["caller"].endswith(".assign") and child["result"]["value"] is None
    assert child["mutations"] == parent["mutations"] and len(parent["mutations"]) == 1
    assert (
        read["allocation"] == child["allocation"] == parent["allocation"]
        and ink(head)["value"] == "teal"
    )


def test_lookup_precedes_inner_call_that_shadows_the_same_method():
    pair, sources = inputs()
    sources["head"]["files"]["pigment.py"] += """
    def replace(self):
        self.paint = None
        return "ochre"
"""
    change(pair, "alias.paint(color=item.replace())")
    head = red(pair, sources)["head"]
    lookup = next(e for e in events(head, "lookup") if e["callee"].endswith(".paint"))
    shadow, paint = events(head, "object-mutation")
    history = head["events"]
    assert history.index(lookup) < history.index(shadow) < history.index(paint)
    assert ink(head)["value"] == "ochre"
    edit(pair, "self.link.set_ink(self.current.read())", "item.paint()")
    stopped = red(pair, sources)["head"]
    assert stopped["status"] == "shadowed-object-method"
    assert len(events(stopped, "object-mutation")) == 2


def test_direct_writes_work_with_the_previous_constructor_only_layout():
    from scripts import evaluate_external_constructor as prior

    pair, sources = prior.example()
    edit(pair, "self.current = item", 'self.current = item\n        item.tone = "violet"')
    row = red(pair, sources)
    assert row["status"] == "conditional" and ink(row["head"])["value"] == "violet"
    assert not events(row["base"], "object-mutation")


@pytest.mark.parametrize(
    ("expression", "status"),
    [
        (
            "alias.paint = None\n        self.current.paint(color=item.read())",
            "shadowed-object-method",
        ),
        ("alias.missing(color=item.read())", "unknown-object-method"),
        ('alias.paint("blue")', "rejected-arguments"),
        ('alias.paint(unknown="blue")', "rejected-arguments"),
        ('alias.paint(color=False, **{"color":1})', "duplicate-keyword"),
        ("alias.tone = self.current", "open-object-value"),
        ("alias = None", "open-alias"),
        ("alias.read().paint()", "different-receiver"),
        ("alias.paint().paint().paint()", "call-limit"),
    ],
)
def test_ambiguous_or_rejected_method_has_no_operation(expression, status):
    pair, sources = inputs()
    change(pair, expression)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    head = row["head"]
    assert head["status"] == status
    if status in {"unknown-object-method", "shadowed-object-method"}:
        assert not events(head, "method-return")
        assert not any(e["callee"].endswith(".read") for e in events(head, "lookup"))
    if status == "rejected-arguments":
        assert events(head, "reject") and not events(head, "object-mutation")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("def paint", "@classmethod\n    def paint"),
        ("def read", "@property\n    def read"),
        ("def read", "def __getattribute__"),
        ("def paint", "def __setattr__"),
        ("def paint", "def __new__"),
        ("def paint", "def read"),
        ("return self.tone", "yield self.tone"),
        ("return self.tone", "return self.tone\n        self.tone = None"),
        ("return self.tone", "if self.tone: return 0"),
        ('color="teal"', "color=dynamic()"),
        ("def read", "async def read"),
    ],
)
def test_open_class_or_method_cannot_publish_effects(old, new):
    pair, sources = inputs()
    alter(sources, old, new)
    row = red(pair, sources)
    assert row["head"] == dict(status="unsupported") and row["status"] == "withheld"


@pytest.mark.parametrize(
    ("expr", "status"),
    [
        ("self.paint()", "call-limit"),
        ("self.missing()", "unknown-object-method"),
        ("callback(self)", "open-effect"),
        ("self.tone = self", "open-object-value"),
        ("self.tone = self.unset", "missing-object-field"),
    ],
)
def test_open_or_recursive_effect_stops_before_return(expr, status):
    pair, sources = inputs()
    alter(sources, "self.tone = color", expr)
    head = red(pair, sources)["head"]
    assert head["status"] == status and not events(head, "method-return")


def forged(pair, opts, proof, sid):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import object_mutation_check

    proof["links"][sid] = canonical_hash([proof["parent"]["links"][sid], proof["tests"][sid]])
    assert object_mutation_check.verify(pair, proof, **opts) == dict(status="unverified")


@pytest.mark.parametrize(
    "key",
    [
        "local",
        "alias",
        "argument",
        "definition",
        "receiver",
        "callee",
        "mutation",
        "prior",
        "value",
        "return",
        "effects",
        "order",
        "operation",
        "parent",
        "extra",
        "read",
        "type",
        "source",
    ],
)
def test_reissuing_link_cannot_hide_changed_alias_dispatch_or_effect(key):
    pair, sources = inputs(package=True)
    change(pair, "alias.paint(color=False)")
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))
    row = claim["tests"][RED]
    head = row["head"]
    (alias,) = events(head, "alias")
    (mutation,) = events(head, "object-mutation")
    paint, read = events(head, "method-return")
    call = head["events"][paint["call"]]
    lookup = head["events"][call["lookup"]]
    if key == "local":
        alias["local"] = "new"
    elif key == "alias":
        alias["previous"] = alias["value"]
    elif key == "argument":
        call["arguments"]["self"]["allocation"] += 1
    elif key == "definition":
        lookup["definition"] = head["external"]["methods"]["read"]
    elif key == "receiver":
        lookup["receiver"].pop("alias")
    elif key == "callee":
        lookup["callee"] = read["caller"]
    elif key == "mutation":
        mutation["allocation"] += 1
    elif key == "prior":
        mutation["previous"] = None
    elif key == "value":
        mutation["value"]["value"] = "False"
    elif key == "return":
        paint["result"]["returned"] = 0
    elif key == "effects":
        read["mutations"] = paint["mutations"]
        paint["mutations"] = []
    elif key == "order":
        head["events"].reverse()
    elif key == "operation":
        row["operation"]["base"]["value"]["object_write"] = mutation["previous"]
    elif key == "parent":
        claim["parent"]["tests"][RED]["status"] = "local"
    elif key == "extra":
        claim["extra"] = True
    elif key == "read":
        ink(head)["object_write"] = mutation["previous"]
    elif key == "type":
        assert ink(head)["value"] is False
        ink(head)["value"] = 0
    elif key == "source":
        head["external"]["source_sha256"] = "0" * 64
    forged(pair, opts, claim, RED)


def test_two_allocations_cannot_exchange_mutations_even_when_values_match():
    pair, sources = inputs()
    change(
        pair,
        """other = ink.Swatch("sample",tone="False")
        other.paint()
        alias.paint()""",
    )
    opts = options(pair, sources)
    proof = json.loads(json.dumps(propose(pair, opts)))
    head = proof["tests"][RED]["head"]
    first, second = events(head, "object-mutation")
    assert first["value"] == second["value"] and first["allocation"] != second["allocation"]
    ink(head)["object_write"] = head["events"].index(first)
    forged(pair, opts, proof, RED)


def test_archive_rejects_fabricated_alias_or_method_identity():
    pair, runner = archive()
    opts = options(pair, dict(base=None, head=None), runner)
    raw = json.dumps(propose(pair, opts))
    for key in ("receiver", "callee", "restore", "mapping"):
        claim = json.loads(raw)
        sites = claim["tests"][RELAY]["head"]["alias_sites"]
        if key == "restore":
            sites["separate_scope"]["restore"] = sites["dispatch"]["write"]
        elif key == "mapping":
            sites["reads"][0]["mapping"] = "different"
        else:
            sites["dispatch"][key] = "ActionListImpl.add_action"
        forged(pair, opts, claim, RELAY)


def test_checker_recomputes_without_forward_tables_or_method_lookup(monkeypatch):
    from scripts import call_binding, external_constructor, object_mutation, object_mutation_check

    pair, sources = inputs(direct=True)
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))

    def forbidden(*a, **kw):
        pytest.fail("forward pass used by verification")

    for module, attr in [
        (object_mutation, "_side"),
        (object_mutation, "propose"),
        (object_mutation.Forward, "lookup"),
        (object_mutation.Forward, "write"),
        (external_constructor, "_publish"),
        (external_constructor, "propose"),
        (call_binding, "bind"),
    ]:
        monkeypatch.setattr(module, attr, forbidden)
    verdict = object_mutation_check.verify(pair, claim, **opts)
    assert verdict["status"] == "verified" and verdict["tests"] == claim["tests"]
    assert object_mutation_check.verify(pair, None, **opts) == dict(status="unverified")


@pytest.mark.parametrize("tamper", ["source", "pin", "side", "missing"])
def test_stale_or_missing_expected_provider_cannot_authorize_dispatch(tamper):
    from scripts import object_mutation_check

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    if tamper == "source":
        alter(sources, 'color="teal"', 'color="other"', "pigment/surface.py")
    elif tamper == "pin":
        opts["bindings"]["head"]["files"]["pigment/surface.py"] = "0" * 64
    elif tamper == "side":
        opts["bindings"]["head"] = opts["bindings"]["base"]
    else:
        opts["bindings"]["head"] = None
    claim = propose(pair, opts)
    assert object_mutation_check.verify(pair, claim, **opts) == dict(status="unverified")


def test_unaffected_constructor_and_unavailable_source_keep_previous_decisions():
    from scripts import evaluate_external_constructor as prior

    pair, sources = prior.example()
    opts = options(pair, sources)
    old = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert red(pair, sources) == old["tests"][RED]
    sources["head"] = None
    assert red(pair, sources)["status"] == "withheld"


def test_demos_and_controls_are_order_independent_without_analyzer(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_object_mutation as study

    def forbidden(*a, **kw):
        pytest.fail("production analyzer used")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    controls = study.examples()
    assert controls == study.examples(reverse=True)
    assert controls["stale"] == dict(status="unverified")
    assert controls["unchanged"]["tests"][RED]["status"] == "unproved"
    assert controls["unbound"]["tests"][RED]["status"] == "withheld"
    assert controls["hook"]["tests"][RED]["status"] == "withheld"
    demo = study.demo()
    assert demo == study.demo(reverse=True)
    assert "ink = 'teal'" in demo and "ink = 'False'" in demo and "shadowed-object-method" in demo
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("receiver unknown") == 2 and trace.count("previous_action_list") == 2


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_external_constructor as previous
    from scripts import evaluate_object_mutation as study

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
    assert result["object_mutation"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("object_mutation")
    assert result == expected
