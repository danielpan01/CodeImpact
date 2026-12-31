"""A declaration, the selected source and its lifecycle have separate obligations."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

RELAY = "tests/test_static_analysis.py::test_topic_relays"
RED = "test_palette.py::test_red"
BLUE = "test_palette.py::test_blue"
DRIVER = "paints/palette.py"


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


def test_the_real_declaration_does_not_supply_a_runtime_or_preserve_the_receiver():
    from scripts import evaluate_external_activation as earlier

    pair, runner = archive()
    old = earlier.review(pair, runner)
    assert old["tests"][RELAY]["status"] == "withheld"
    from scripts import evaluate_dependency_lifecycle as study

    result = study.review(pair, runner)
    assert result["status"] == "verified"
    assert result["runner_sha256"] == old["runner_sha256"]
    assert result["tests"].keys() == old["tests"].keys()
    row = result["tests"][RELAY]
    assert row["status"] == "withheld" and "operation" not in row
    for side in ("base", "head"):
        facts = row[side]
        assert facts["status"] == "unbound"
        assert facts["target"] == "launch.LaunchDescription"
        assert facts["declaration"]["line"] == 14
        assert facts["declaration"]["version"] is None
        assert facts["declaration"]["blob"] == "add69956912e32246b0d4c05d4b088dafd83580e"
        assert facts["binding"] is None
        [route] = facts["followups"]
        assert [step["site"][0] for step in route] == [57, 85, 80]
        assert [step["member"] for step in route] == [
            "declare_bool_arg",
            "declare_arg",
            "add_action",
        ]
        assert route[-1]["field"] == "_action_list"


def material(pair=None, *, package=False):
    from scripts import evaluate_dependency_lifecycle as study
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import pins

    if pair is None:
        pair = study.example()
    runner = authored_runner(pair)
    sources = {side: study.source(package=package) for side in ("base", "head")}
    return pair, dict(
        runner=runner,
        sources=sources,
        pins=pins(pair, runner),
        bindings=study.authored_bindings(pair, runner, sources),
    )


def propose(pair, options):
    from scripts import dependency_lifecycle as producer

    return producer.propose(pair, runner=options["runner"], sources=options["sources"])


def checked(pair, options):
    from scripts import dependency_lifecycle_check as checker

    return checker.verify(pair, propose(pair, options), **options)


def control(pair=None, *, provider=None, package=False):
    from scripts import evaluate_dependency_lifecycle as study

    pair, options = material(pair, package=package)
    if provider is not None:
        options["sources"]["head"]["files"]["pigment/surface.py" if package else "pigment.py"] = (
            provider
        )
        options["bindings"] = study.authored_bindings(pair, options["runner"], options["sources"])
    result = checked(pair, options)
    assert result["status"] == "verified"
    assert result["tests"][BLUE] == dict(status="out-of-scope")
    return result["tests"][RED]


def change(pair, old, new, *, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


@pytest.mark.parametrize("package", [True, False])
def test_bound_class_allocation_writes_lookup_and_changed_operand_are_separate(package):
    from scripts import evaluate_external_activation as earlier

    pair, opts = material(package=package)
    previous = earlier.review(pair, opts["runner"])
    row = checked(pair, opts)["tests"][RED]
    assert previous["tests"][RED]["status"] == "withheld"
    assert row["status"] == "conditional"
    assert [kind for kind, _ in row["needs"]] == ["collection", "loader", "resolution"]
    assert row["operation"]["key"] == "ink"
    assert row["operation"]["target"] == DRIVER + "::Palette.send.render"
    assert row["operation"]["base"]["value"] == "red"
    assert row["operation"]["head"]["value"] == "cyan"
    for side in ("base", "head"):
        item = row[side]
        assert item["binding"] == opts["bindings"][side]
        assert item["binding"]["identity"] == opts["pins"][side]
        assert item["binding"]["distribution"] == "pigment-demo"
        assert item["binding"]["version"] == "1.2.3"
        assert item["declaration"] is None
        assert item["parent"]["allocation"] == "object.__new__"
        assert item["parent"]["initializer"][0] == 2
        if package:
            assert item["parent"]["export"]["path"] == "pigment/__init__.py"
            assert item["parent"]["path"] == "pigment/surface.py"
        else:
            assert item["parent"]["export"] is None
            assert item["parent"]["path"] == "pigment.py"
        assert [(w["phase"], w["field"]) for w in item["writes"]] == [
            ("before", "link"),
            ("parent", "code"),
            ("after", "ready"),
        ]
        assert item["writes"][0]["receiver"] is True
        assert item["writes"][1]["literal"] == 3
        assert item["writes"][2]["literal"] is True
        assert item["lookup"]["site"] == item["call"]["call"]
        assert item["activation"]["key_order"] == ["enabled", "ink"]


def test_independent_reconstruction_survives_json_and_disabled_producers(monkeypatch):
    from scripts import dependency_lifecycle as producer
    from scripts import dependency_lifecycle_check as checker
    from scripts import external_activation, fixture_activation

    pair, opts = material(package=True)
    proof = json.loads(json.dumps(propose(pair, opts), sort_keys=True))

    def forbidden(*args, **kwargs):
        raise AssertionError("called a proposal function")

    for module, names in (
        (producer, ["propose", "_side", "_routes", "_test", "_run", "_writes", "_provider"]),
        (external_activation, ["propose", "_closure"]),
        (fixture_activation, ["_dispatch"]),
    ):
        for key in names:
            monkeypatch.setattr(module, key, forbidden)
    assert checker.verify(pair, proof, **opts)["tests"][RED]["status"] == "conditional"


def test_source_cannot_choose_its_own_authority():
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material()
    assert study.review(pair, opts["runner"], sources=opts["sources"]) == {"status": "unverified"}
    assert study.review(pair, opts["runner"], bindings=opts["bindings"]) == {"status": "unverified"}
    assert study.review(pair, opts["runner"])["tests"][RED]["status"] == "withheld"


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("part", ["side", "identity", "root", "version", "distribution", "files"])
def test_environment_binding_requires_every_field_in_the_right_revision(side, part):
    pair, opts = material()
    record = opts["bindings"][side]
    if part == "files":
        record[part]["pigment.py"] = "0" * 64
    else:
        record[part] = "different"
    assert checked(pair, opts) == {"status": "unverified"}


@pytest.mark.parametrize("side", ["base", "head"])
def test_cross_revision_substitution_and_one_missing_source(side):
    from copy import deepcopy

    pair, opts = material()
    other = "head" if side == "base" else "base"
    bad = deepcopy(opts)
    bad["bindings"][side] = bad["bindings"][other]
    assert checked(pair, bad) == {"status": "unverified"}
    opts["sources"][side] = None
    assert checked(pair, opts) == {"status": "unverified"}
    opts["bindings"][side] = None
    row = checked(pair, opts)["tests"][RED]
    assert row["status"] == "withheld" and "operation" not in row
    assert row[side]["status"] == "unbound" and row[other]["status"] == "supported"


def test_revision_pin_cannot_follow_a_reissued_project_receipt():
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material()
    changed = study.example()
    change(changed, "self.ready = True", "self.ready = False")
    _, fresh = material(changed)
    assert checked(changed, fresh)["tests"][RED]["status"] == "conditional"
    assert checked(changed, dict(fresh, bindings=opts["bindings"])) == {"status": "unverified"}
    assert checked(changed, dict(fresh, pins=opts["pins"])) == {"status": "unverified"}


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", "latest"),
        ("version", "1.0"),
        ("version", "1.2.3+dirty"),
        ("version", "1.2.3\n"),
        ("root", "sys"),
        ("root", "p.igment"),
        ("distribution", "../pigment"),
        ("distribution", ""),
        ("files", {}),
        ("files", {"pigment.py": "#" + ("a" * 8192)}),
        ("files", {"pigment.py": "λ" * 4200}),
        ("files", {"../pigment.py": "pass"}),
        ("files", {"/pigment.py": "pass"}),
        ("files", {"pigment\\base.py": "pass"}),
        ("files", {"pigment/../base.py": "pass"}),
        ("files", {"pigment.py": "pass", "pigment/a.py": "pass", "pigment/b.py": "pass"}),
    ],
)
def test_invalid_input_is_rejected_before_publication(field, value):
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material()
    opts["sources"]["head"][field] = value
    opts["bindings"] = study.authored_bindings(pair, opts["runner"], opts["sources"])
    assert checked(pair, opts) == {"status": "unverified"}


def test_changed_package_bytes_or_extra_inputs_fail_even_for_inert_comments():
    from copy import deepcopy

    pair, opts = material(package=True)
    for path in opts["sources"]["head"]["files"]:
        altered = deepcopy(opts)
        altered["sources"]["head"]["files"][path] += "# harmless\n"
        assert checked(pair, altered) == {"status": "unverified"}
    for key in ("sources", "bindings"):
        altered = deepcopy(opts)
        altered[key]["other"] = None
        assert checked(pair, altered) == {"status": "unverified"}
    opts["sources"]["head"]["resolved"] = True
    assert checked(pair, opts) == {"status": "unverified"}


def test_separately_bound_versions_may_differ():
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material()
    record = opts["sources"]["head"]
    record["version"] = "2.0.0"
    record["files"]["pigment.py"] = "class Surface:\n    pass\n"
    assert checked(pair, opts) == {"status": "unverified"}
    opts["bindings"] = study.authored_bindings(pair, opts["runner"], opts["sources"])
    row = checked(pair, opts)["tests"][RED]
    assert row["status"] == "conditional"
    assert row["head"]["parent"]["initializer"] is None
    assert row["base"]["binding"]["version"] == "1.2.3"
    assert row["head"]["binding"]["version"] == "2.0.0"


@pytest.mark.parametrize(
    "text",
    [
        "class Surface: pass\nclass Surface: pass",
        "class Other: pass",
        "class Surface(Other): pass",
        "class Surface(metaclass=Meta): pass",
        "@decorate\nclass Surface: pass",
        "class Surface:\n    def __new__(cls): return other",
        "class Surface:\n    def __init_subclass__(cls): pass",
        "class Surface:\n    def __getattribute__(self, key): return other",
        "class Surface:\n    def __setattr__(self, key, value): pass",
        "class Surface:\n    __slots__ = ()",
        "class Surface:\n    send = property(fetch)",
        "class Surface:\n    @decorate\n    def __init__(self): pass",
        "class Surface:\n    async def __init__(self): pass",
        "class Surface:\n    def __init__(self,x): pass",
        "class Surface:\n    def __init__(self: Missing): pass",
        "class Surface:\n    def __init__(self) -> Missing: pass",
        "class Surface:\n    def __init__(self):\n" + "        pass\n" * 17,
        "class Surface: pass\nregister(Surface)",
        "from other import Surface",
        "class Surface(",
        "# coding: unsupported\nclass Surface: pass",
        "class Surface:\n    x = [" + "0," * 520 + "]",
    ],
)
def test_provider_startup_and_class_hooks_block_positive_evidence(text):
    row = control(provider=text)
    assert row["status"] == "withheld" and "operation" not in row
    assert row["head"]["status"] == "open-provider"
    assert row["base"]["status"] == "supported"


@pytest.mark.parametrize(
    "text",
    [
        "from .other import Surface",
        "from .surface import Other as Surface",
        "from .surface import *",
        "from surface import Surface",
        "from .surface import Surface, Other",
        "from .surface import Surface\nSurface = Replacement",
        "from .surface import Surface\nregister()",
    ],
)
def test_only_an_exact_export_can_publish_the_dependency(text):
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material(package=True)
    opts["sources"]["head"]["files"]["pigment/__init__.py"] = text
    opts["bindings"] = study.authored_bindings(pair, opts["runner"], opts["sources"])
    row = checked(pair, opts)["tests"][RED]
    assert row["head"]["status"] == "open-provider"
    assert row["status"] == "withheld"


@pytest.mark.parametrize(
    "body,reason",
    [
        ("self.link = 0", "field-conflict"),
        ("self.send = 0", "method-shadow"),
        ("self.__class__ = 0", "open-constructor"),
        ("self.__dict__ = 0", "open-constructor"),
        ("other.code = 3", "open-constructor"),
        ("self.code = self", "open-constructor"),
        ("self.code = other()", "open-constructor"),
        ("self.code = []", "open-constructor"),
        ("self.code = 18446744073709551616", "open-constructor"),
        ("self.code = self.link", "open-constructor"),
        ("register(self)", "open-constructor"),
        ("if enabled: register(self)", "open-constructor"),
        ("raise RuntimeError()", "open-constructor"),
        ("return 1", "open-constructor"),
        ("self.x = self.y = 1", "open-constructor"),
        ("yield 1", "open-constructor"),
    ],
)
def test_known_source_does_not_guarantee_receiver_preservation(body, reason):
    row = control(provider="class Surface:\n    def __init__(self):\n        " + body + "\n")
    assert row["status"] == "withheld" and "operation" not in row
    assert row["head"]["status"] == reason
    assert row["head"]["parent"]["path"] == "pigment.py"


@pytest.mark.parametrize(
    "after,reason",
    [
        ("self.send = 2", "method-shadow"),
        ("super().__init__()", "open-constructor"),
        ("self.link.add_action()", "open-constructor"),
        ("register(self)", "open-constructor"),
        ("return self", "open-constructor"),
        ("self.ready = read()", "open-constructor"),
        ("self.ready = self.link", "open-constructor"),
        ("self.ready = True\n        if False: register(self)", "open-constructor"),
    ],
)
def test_every_statement_after_the_super_call_requires_review(after, reason):
    from scripts import evaluate_dependency_lifecycle as study

    pair = study.example()
    change(pair, "self.ready = True", after)
    row = control(pair)
    assert row["head"]["status"] == reason
    assert row["status"] == "withheld" and "operation" not in row


@pytest.mark.parametrize(
    "old,new,reason",
    [
        ("class Palette(Surface):", "@decorate\nclass Palette(Surface):", "open-constructor"),
        ("class Palette(Surface):", "class Palette(Surface,metaclass=Meta):", "open-constructor"),
        (
            "class Palette(Surface):",
            "class Palette(Surface):\n    def __new__(cls): pass",
            "open-constructor",
        ),
        ("def send", "@property\n    def send", "open-constructor"),
        ("def send", "def another(self): pass\n    def send", "open-constructor"),
        ("return render()", "return render", "open-method"),
        ("return render()", "return other()", "open-method"),
        ('"enabled": enabled', '"enabled": read()', "open-method"),
        ('"ink": "cyan"', '"enabled": "cyan"', "open-method"),
    ],
)
def test_even_a_passive_parent_requires_verified_subclass_and_dispatch(old, new, reason):
    from scripts import evaluate_dependency_lifecycle as study

    pair = study.example()
    change(pair, old, new)
    row = control(pair)
    assert row["status"] == "withheld" and row["head"]["status"] == reason


@pytest.mark.parametrize(
    "location,change_to",
    [
        (("head", "parent", "allocation"), "Surface.__new__"),
        (("head", "parent", "path"), "other.py"),
        (("base", "parent", "initializer", 0), 1),
        (("head", "base", "target"), "vendor.Other"),
        (("base", "writes", 0, "receiver"), 1),
        (("base", "writes", 1, "literal"), 4),
        (("head", "writes", 2, "phase"), "before"),
        (("head", "binding", "version"), "2.3.4"),
        (("head", "binding", "files", "pigment.py"), "f" * 64),
        (("head", "commit"), "f" * 40),
        (("base", "call", "bindings", "color"), 0),
        (("base", "activation", "operands", "ink", "value"), "blue"),
        (("base", "activation", "key_order"), ["ink", "enabled"]),
        (("head", "boundary", "site", 0), 0),
        (("head", "prefix", 0, "field"), "other"),
        (("head", "lookup", "method"), "other"),
        (("needs", 2, 1), "Everything works."),
        (("operation", "key"), "enabled"),
        (("status",), "local"),
    ],
)
def test_reissued_links_cannot_hide_a_lifecycle_edit(location, change_to):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import dependency_lifecycle_check as checker

    pair, opts = material()
    receipt = propose(pair, opts)
    row = receipt["tests"][RED]
    target = row
    for key in location[:-1]:
        target = target[key]
    target[location[-1]] = change_to
    receipt["links"][RED] = canonical_hash([receipt["parent"]["runner"]["links"][RED], row])
    assert checker.verify(pair, receipt, **opts) == {"status": "unverified"}


def test_every_test_and_its_verified_parent_must_be_preserved():
    from copy import deepcopy

    from scripts import dependency_lifecycle_check as checker

    pair, opts = material()
    proof = propose(pair, opts)
    for mutate in (
        lambda p: p["parent"]["tests"][RED]["head"].update(blocker=None),
        lambda p: p["parent"]["paths"]["fixtures"]["head"]["requests"].pop(RED),
        lambda p: p["parent"]["runner"]["links"].pop(BLUE),
        lambda p: p["tests"].pop(BLUE),
        lambda p: p["links"].pop(BLUE),
        lambda p: p["tests"].pop(RED),
        lambda p: p["tests"].update(extra={}),
        lambda p: p.update(order=[RED]),
    ):
        bad = deepcopy(proof)
        mutate(bad)
        assert checker.verify(pair, bad, **opts) == {"status": "unverified"}
    assert checker.verify(pair, None, **opts) == {"status": "unverified"}


def test_changed_source_cannot_be_attached_to_a_different_provider():
    from scripts import evaluate_dependency_lifecycle as study

    pair, opts = material()
    materialized = opts["sources"]["head"]
    materialized["root"] = "ink"
    materialized["files"] = {"ink.py": materialized["files"]["pigment.py"]}
    opts["bindings"] = study.authored_bindings(pair, opts["runner"], opts["sources"])
    assert checked(pair, opts) == {"status": "unverified"}


@pytest.mark.parametrize("case", ["missing", "changed", "link"])
def test_mandatory_manifest_is_read_as_exact_bytes_only(case, monkeypatch, tmp_path):
    from scripts import dependency_lifecycle_contract as contract
    from scripts import evaluate_dependency_lifecycle as study

    pair, runner = archive()
    file = tmp_path / "input.xml"
    if case == "changed":
        raw = contract.MANIFEST.read_bytes()
        file.write_bytes(raw.replace(b">launch<", b">otherx<"))
        assert len(file.read_bytes()) == len(raw)
    elif case == "link":
        file.symlink_to(contract.MANIFEST)
    monkeypatch.setattr(contract, "MANIFEST", file)
    assert study.review(pair, runner) == dict(status="unverified")


def test_a_fabricated_parent_cannot_clear_the_rest_of_the_real_constructor():
    from scripts import evaluate_dependency_lifecycle as study

    pair, runner = archive()
    sources = {
        k: dict(
            root="launch",
            distribution="control",
            version="1.2.3",
            files={"launch.py": "class LaunchDescription: pass\n"},
        )
        for k in ("base", "head")
    }
    assert study.review(pair, runner, sources=sources) == dict(status="unverified")
    # Even in a counterfactual environment the project still has other dependencies.
    pretend = study.authored_bindings(pair, runner, sources)
    result = study.review(pair, runner, sources=sources, bindings=pretend)
    row = result["tests"][RELAY]
    assert row["status"] == "withheld"
    assert all(row[s]["status"] == "open-constructor" for s in sources)


def test_call_inventory_is_syntactic_uses_last_field_value_and_breaks_cycles():
    from scripts import evaluate_dependency_lifecycle as study

    pair = study.example(["self.ref = self", "super().__init__()", "self.run()"])
    for side in ("base", "head"):
        change(
            pair,
            "    def send",
            "    def run(self):\n        self.run()\n"
            "        self.ref.publish()\n        self.ref.again()\n    def send",
            side=side,
        )
    change(pair, "self.ref = self", "self.ref = self\n        self.ref = 1")
    row = control(pair)
    assert row["status"] == "withheld"
    assert [[s["member"] for s in route] for route in row["base"]["followups"]] == [
        ["run", "publish"],
        ["run", "again"],
    ]
    assert row["head"]["followups"] == []


def test_renamed_parent_and_receiver_preserve_scope_and_dispatch():
    from scripts import evaluate_dependency_lifecycle as study

    pair = study.example()
    for side in ("base", "head"):
        change(pair, "import Surface", "import Surface as Ground", side=side)
        change(pair, "Palette(Surface)", "Palette(Ground)", side=side)
        change(pair, "def __init__(self)", "def __init__(unit)", side=side)
        change(pair, "self.link = self", "unit.link = unit", side=side)
        change(pair, "self.ready", "unit.ready", side=side)
    row = control(pair, provider="class Surface:\n    def __init__(obj): obj.shade = True\n")
    assert row["status"] == "conditional" and row["head"]["writes"][1]["field"] == "shade"


def test_both_revisions_can_be_supported_without_a_changed_operand():
    from scripts import evaluate_dependency_lifecycle as study

    pair = study.example()
    change(pair, '"ink": "cyan"', '"ink": color')
    row = control(pair)
    assert row["status"] == "unproved" and "operation" not in row
    assert row["head"]["status"] == row["base"]["status"] == "supported"


def test_example_outputs_are_reproducible_without_an_index(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_dependency_lifecycle as study

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected project index")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    data = study.examples()
    assert data == study.examples(reverse=True)
    assert data.pop("stale") == {"status": "unverified"}
    assert {key: rec["tests"][RED]["status"] for key, rec in data.items()} == {
        "module": "conditional",
        "export": "conditional",
        "one-sided": "withheld",
        "missing": "withheld",
        "field-conflict": "withheld",
        "method-shadow": "withheld",
        "callback": "withheld",
    }
    display = study.trace()
    assert display == study.trace(reverse=True)
    assert display.count("L14 declares launch without a version") == 2
    assert (
        display.count("L57 declare_bool_arg -> L85 declare_arg -> L80 _action_list.add_action") == 2
    )


def test_replay_preserves_parent_and_never_uses_labels_or_selects_a_test():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_dependency_lifecycle as study
    from scripts import evaluate_external_activation as previous

    pair, options = material()
    runner = options["runner"]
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
    assert result["lifecycle"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("lifecycle")
    assert result == expected
