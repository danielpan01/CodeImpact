"""Do not treat a receiver handed to an unknown base as unchanged."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def archive():
    from scripts import prism_screen

    filename = "prism_157.json"
    assert filename in prism_screen.sealed_files()
    data = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    return pair, dict(extra=data["review_data"], revisions=data["revisions"])


RELAY = "tests/test_static_analysis.py::test_topic_relays"
RED = "test_palette.py::test_red"
DRIVER = "paints/palette.py"


def test_conditional_activation_depends_on_an_outside_base_that_receives_self(monkeypatch):
    from scripts import evaluate_fixture_activation as previous
    from scripts import fixture_activation_contract as prior

    pair, runner = archive()
    old = previous.review(pair, runner)
    assert list(old["candidates"]) == [RELAY]

    from scripts import evaluate_external_activation as study

    def forbidden(*args, **kwargs):
        raise AssertionError("external review reused a provider fingerprint or prior verdict")

    monkeypatch.setattr(prior, "audited", forbidden)
    monkeypatch.setattr(previous, "review", forbidden)
    result = study.review(pair, runner)
    assert result["status"] == "verified"
    record = result["tests"][RELAY]
    assert record["status"] == "withheld" and "operation" not in record
    assert "order" not in result
    for side in ("base", "head"):
        row = record[side]
        assert row["provider"] == "clingwrap/launch_builder.py"
        assert row["base"]["target"] == "launch.LaunchDescription"
        assert row["base"]["site"][0] == 3
        assert row["base"]["use"][0] == 50
        assert row["blocker"]["target"] == "launch.LaunchDescription.__init__"
        assert row["blocker"]["site"][0] == 56
        assert row["blocker"]["reason"] == "receiver-exposed"
        assert row["writes"][0]["field"] == "_action_list"
        assert row["writes"][0]["site"][0] == 55
        assert row["writes"][0]["kind"] == "receiver"
    assert old["candidates"][RELAY]["base"]["value"] == "/input/camera"


BLUE = "test_palette.py::test_blue"


def example(*prefix, **kwargs):
    from scripts.evaluate_external_activation import example as build

    return build(prefix, **kwargs)


def review(pair):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_external_activation import review as inspect

    return inspect(pair, authored_runner(pair))


def red(pair):
    result = review(pair)
    assert result["status"] == "verified"
    assert result["tests"][BLUE]["status"] == "unproved"
    return result["tests"][RED]


def edit(pair, old, new, side="head"):
    files = getattr(pair, side).files
    assert old in files[DRIVER]
    files[DRIVER] = files[DRIVER].replace(old, new, 1)


def test_local_operation_reconstructs_values_and_survives_json_roundtrip(monkeypatch):
    from scripts import external_activation as proposal
    from scripts import external_activation_check as check
    from scripts import fixture_activation
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import pins

    pair = example("self.ref = self", "self.code = 3", external=False)
    runner = authored_runner(pair)
    proof = proposal.propose(pair, **runner)
    proof = json.loads(json.dumps(proof, sort_keys=True))

    def forbidden(*args, **kwargs):
        raise AssertionError("the checker called the evidence producer")

    for module, keys in (
        (proposal, ["_value", "_initialize", "_closure", "_forward", "record", "propose"]),
        (fixture_activation, ["_dispatch", "propose"]),
    ):
        for key in keys:
            monkeypatch.setattr(module, key, forbidden)
    result = check.verify(pair, proof, pins=pins(pair, runner), **runner)
    row = result["tests"][RED]
    assert row["status"] == "local"
    assert row["operation"]["target"] == DRIVER + "::Palette.send.render"
    assert row["operation"]["key"] == "ink"
    assert row["operation"]["base"]["value"] == "red"
    assert row["operation"]["head"]["value"] == "cyan"
    for side in ("base", "head"):
        path = row[side]
        assert [k for k, _ in path["needs"]] == ["collection", "loader"]
        assert path["lookup"]["method"] == "send"
        assert path["lookup"]["site"] == path["binding"]["call"]
        assert path["key_order"] == ["enabled", "ink"]
        assert path["operands"]["enabled"]["value"] is True
        assert path["blocker"] is None


def test_calls_and_dependency_assumptions_are_distinct():
    result = red(example("pass"))
    assert result["status"] == "conditional"
    row = result["base"]
    assert [k for k, _ in row["needs"]] == ["collection", "loader", "dependency"]
    assert row["needs"][-1] == ["dependency", "pigment"]
    assert row["calls"] == []
    result = red(example("note()", "self.code = 3", "note(False, self.code, None)"))
    row = result["base"]
    assert result["status"] == "conditional"
    assert row["imports"][0]["local"] == "note"
    assert row["imports"][0]["target"] == "pigment.api.announce"
    assert row["needs"][3][0] == "isolation"
    assert row["needs"][4:] == [["external", "pigment.api.announce"]] * 2
    assert [site["site"][0] for site in row["calls"]] == [4, 6]
    assert [arg["value"] for arg in row["calls"][1]["arguments"]] == [False, 3, None]
    assert row["calls"][1]["arguments"][1]["origin"] == row["writes"][0]["origin"]


@pytest.mark.parametrize("side", ["base", "head"])
def test_one_revision_controls_the_outcome(side):
    pair = example("note(1)")
    edit(pair, "note(1)", "note(self)", side)
    row = red(pair)
    assert row["status"] == "withheld"
    assert row[side]["blocker"]["reason"] == "receiver-exposed"
    assert "operation" not in row and "binding" not in row[side]
    assert sum("binding" in row[s] for s in ("base", "head")) == 1

    pair = example("pass")
    edit(pair, "from pigment.api import announce as note\n", "", side)
    assert red(pair)["status"] == "conditional"


@pytest.mark.parametrize(
    "prefix,kind",
    [
        (["note(self)"], "receiver"),
        (["self.x = self", "note(self.x)"], "receiver"),
        (["self.x = self", "self.y = self.x", "self.x = 1", "note(self.y)"], "receiver"),
        (["self.x = 1", "self.y = self.x", "self.x = self", "note(self.y)"], "scalar"),
        (["self.x = 1", "self.x = self", "note(self.x)"], "receiver"),
        (["self.x = self", "self.x = None", "note(self.x)"], "scalar"),
        (["self.x = self", "self.x = self.x", "note(self.x)"], "receiver"),
        (["self.x = self", "self.y = self.x", "self.z = self.y", "note(self.z)"], "receiver"),
        (["self.x = 0", "note(True, None, self.x)"], "scalar"),
        (["note(0)", "note(1, self)", "self.x = 3", "note(3)"], "receiver"),
        (["self.x = self", "note(self.x)", "self.x = 4"], "receiver"),
        (["note('text', self)"], "receiver"),
    ],
)
def test_value_at_call_time_and_first_exposure(prefix, kind):
    row = red(example(*prefix))
    call = row["head"]["calls"][-1]
    assert call["arguments"][-1]["kind"] == kind
    if kind == "receiver":
        assert row["status"] == "withheld" and "operation" not in row
        assert row["head"]["blocker"] == {
            "target": "pigment.api.announce",
            "reason": "receiver-exposed",
            "site": call["site"],
        }
        assert all(w["site"] < call["site"] for w in row["head"]["writes"])
    else:
        assert row["status"] == "conditional"
        assert row["operation"]["key"] == "ink"


def test_external_parent_invocation_is_diagnostic_even_without_an_explicit_super_call():
    pair = example("pass", base=True, external=False)
    edit(pair, "from pigment import Surface", "from pigment import Surface as Canvas")
    edit(pair, "Palette(Surface)", "Palette(Canvas)")
    edit(pair, "    def __init__(self):\n        pass\n", "", side="base")
    row = red(pair)
    assert row["status"] == "withheld"
    for side in ("base", "head"):
        assert row[side]["base"]["target"] == "pigment.Surface"
        assert row[side]["blocker"]["reason"] == "external-construction"
        assert row[side]["blocker"]["site"] == row[side]["construct"]


def test_renamed_parent_and_receiver_have_the_same_exposure():
    pair = example("self.ref = self", "super().__init__()", base=True, external=False)
    edit(pair, "from pigment import Surface", "from pigment import Surface as Canvas")
    edit(pair, "Palette(Surface)", "Palette(Canvas)")
    edit(pair, "self):\n        self.ref = self", "obj):\n        obj.ref = obj")
    row = red(pair)
    assert row["status"] == "withheld"
    for side in ("base", "head"):
        assert row[side]["blocker"]["target"] == "pigment.Surface.__init__"
        assert row[side]["blocker"]["site"][0] == 5
        assert row[side]["writes"][0]["kind"] == "receiver"


@pytest.mark.parametrize(
    "prefix",
    [
        ["self.send = 2"],
        ["self.__class__ = self"],
        ["self.x = self.y"],
        ["self.x = []", "note(self.x)"],
        ["self.ref = self", "note(self.ref.x)"],
        ["note(self.send)"],
        ["note([self])"],
        ["note(lambda: self)"],
        ["note(unknown)"],
        ["note(self=self)"],
        ["note(*[self])"],
        ["note('paints.palette')"],
        ["self.x = 'paints/palette.py'", "note(self.x)"],
        ["self.x = note()"],
        ["note = self", "note(self)"],
        ["note(self) if False else None"],
        ["if False: note(1)"],
        ["return"],
        ["raise RuntimeError()"],
        ["note(1, 2, 3, 4, 5, 6, 7, 8, 9)"],
        ["pass"] * 17,
    ],
)
def test_unsupported_prefix_is_never_an_activation_or_an_exclusion(prefix):
    row = red(example(*prefix))
    assert row == dict(status="unproved", base={"unsupported": True}, head={"unsupported": True})


@pytest.mark.parametrize(
    "old,new",
    [
        ("class Palette:", "@wrap\nclass Palette:"),
        ("class Palette:", "class Palette(metaclass=Meta):"),
        ("class Palette:", "class Palette:\n    def __new__(cls): return other"),
        ("class Palette:", "class Palette:\n    def __getattribute__(self, key): return other"),
        ("class Palette:", "class Palette:\n    def __setattr__(self, key, v): return None"),
        ("class Palette:", "class Palette:\n    send = property(other)"),
        ("def __init__(self)", "def __init__(self, other=1)"),
        ("def __init__(self)", "def __init__(note)"),
        ("def __init__(self)", "@classmethod\n    def __init__(self)"),
        ("def send", "@staticmethod\n    def send"),
        ("def render():", "def render(x=1):"),
        ("def render():", "@wrap\n        def render():"),
        ("return render()", "return render"),
        ("return render()", "return render(1)"),
        ("return render()", "return other()"),
        ('"enabled": enabled', '"enabled": opaque()'),
        ('"enabled": enabled', '"ink": enabled'),
        ('"enabled": enabled, "ink": "cyan"', '"ink": "cyan", "enabled": enabled'),
        ("from pigment.api", "from os"),
        ("from pigment.api", "from pytest"),
        ("from pigment.api", "from paints.api"),
        ("from pigment.api", "from other import extra as note\nfrom pigment.api"),
        ("as note", "as Palette"),
        ("as note", "as alias"),
        ("from pigment.api", "from .api"),
    ],
)
def test_known_shape_is_required_even_when_the_other_side_is_valid(old, new):
    pair = example("note(3)")
    edit(pair, old, new)
    row = red(pair)
    assert row["status"] == "unproved"
    assert "operation" not in row
    assert row["base"]["operands"]["ink"]["value"] == "red"


@pytest.mark.parametrize("name", ["pigment.py", "src/pigment/__init__.py", "pigment/core.py"])
def test_captured_name_is_not_an_external_dependency(name):
    pair = example("super().__init__()", base=True, external=False)
    for snap in (pair.base, pair.head):
        snap.files[name] = "class Surface: pass\n"
    assert red(pair)["status"] == "unproved"


@pytest.mark.parametrize(
    "old,new",
    [
        ("super().__init__()", "super().__init__(self)"),
        ("super().__init__()", "super = helper\n        super().__init__()"),
        ("class Palette", "super = helper\nclass Palette"),
        ("class Palette", "Surface = another\nclass Palette"),
        ("Palette(Surface)", "Palette(Surface, Extra)"),
    ],
)
def test_no_spurious_parent_target_for_an_ambiguous_super_call(old, new):
    pair = example("super().__init__()", base=True, external=False)
    for side in ("base", "head"):
        edit(pair, old, new, side)
    assert red(pair)["status"] == "unproved"


@pytest.mark.parametrize(
    "change,status",
    [
        ("activated", "local"),
        ("unchanged", "unproved"),
        ("declared-only", "unproved"),
        ("different-receiver", "unproved"),
        ("rejected", "unproved"),
        ("retargeted", "unverified"),
    ],
)
def test_previous_controls_have_their_own_review(change, status):
    from scripts.evaluate_fixture_activation import example as prior

    result = review(prior(change))
    if status == "unverified":
        assert result == {"status": status}
    else:
        assert result["tests"][RED]["status"] == status


def test_name_independence_and_first_edit_in_dictionary_source_order():
    pair = example("self.amount = 7", "note(self.amount)")
    edit(pair, '"enabled": enabled', '"enabled": False')
    for old, new in (
        ("note", "measure"),
        ("pigment.api", "vendor.events"),
        ("paints", "drawing"),
        ("Palette", "Canvas"),
        ("render", "draw"),
        ("enabled", "zipped"),
        ("brush", "pen"),
    ):
        for snap in (pair.base, pair.head):
            snap.files = {k.replace(old, new): v.replace(old, new) for k, v in snap.files.items()}
    row = red(pair)
    assert row["operation"]["target"] == "drawing/palette.py::Canvas.send.draw"
    assert row["operation"]["key"] == "zipped"
    assert row["operation"]["base"]["value"] is True
    assert row["operation"]["head"]["value"] is False
    assert row["head"]["needs"][-1] == ["external", "vendor.events.announce"]


def test_prior_source_digest_is_not_required_to_recover_a_boundary():
    from scripts import evaluate_fixture_activation as prior
    from scripts.check_prism import authored_runner

    pair, _ = archive()
    pair.head.files["clingwrap/launch_builder.py"] = (
        "# line offset\n" + pair.head.files["clingwrap/launch_builder.py"]
    )
    runner = authored_runner(pair)
    assert prior.review(pair, runner)["status"] == "no-proof"
    result = review(pair)
    row = result["tests"][RELAY]
    assert row["status"] == "withheld"
    assert row["base"]["blocker"]["site"][0] == 56
    assert row["head"]["blocker"]["site"][0] == 57


@pytest.mark.parametrize(
    "keys,replacement",
    [
        (["status"], "local"),
        (["operation", "key"], "enabled"),
        (["operation", "head", "value"], "red"),
        (["head", "needs"], []),
        (["base", "needs", 2, 1], "other"),
        (["head", "calls", 0, "target"], "pigment.noop"),
        (["head", "calls", 0, "arguments", 0, "kind"], "receiver"),
        (["head", "calls", 0, "arguments", 0, "origin", 0], 0),
        (["head", "imports", 0, "site", 0], True),
        (["head", "writes", 0, "field"], "y"),
        (["base", "writes", 0, "value"], True),
        (["base", "binding", "bindings", "color"], 0),
        (["head", "key_order"], ["ink", "enabled"]),
        (["head", "lookup", "method"], "different"),
        (["head", "activate"], [0, 0, 0, 0]),
        (["head", "identity"], "f" * 64),
        (["head", "request", "path"], "samples/blue.data.py"),
    ],
)
def test_reissued_links_cannot_validate_an_altered_positive_record(keys, replacement):
    from scripts import external_activation, external_activation_check, runner_evidence
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import pins

    pair = example("self.x = 1", "note(self.x)")
    runner = authored_runner(pair)
    proof = external_activation.propose(pair, **runner)
    branch = proof["tests"][RED]
    for key in keys[:-1]:
        branch = branch[key]
    assert type(branch[keys[-1]]) is not type(replacement) or branch[keys[-1]] != replacement
    branch[keys[-1]] = replacement
    proof["runner"] = runner_evidence.propose(pair, proof["tests"], **runner)
    assert proof["runner"] is not None
    assert external_activation_check.verify(pair, proof, pins=pins(pair, runner), **runner) == {
        "status": "unverified"
    }


def test_negative_receipts_and_runner_links_are_also_required():
    from scripts import external_activation, external_activation_check, runner_evidence
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import pins

    pair = example("super().__init__()", base=True, external=False)
    runner = authored_runner(pair)
    fixed = pins(pair, runner)
    proof = external_activation.propose(pair, **runner)

    def reject(evidence):
        assert external_activation_check.verify(pair, evidence, pins=fixed, **runner) == {
            "status": "unverified"
        }

    for mutate in (
        lambda tests: tests.pop(RED),
        lambda tests: tests.pop(BLUE),
        lambda tests: tests.update(extra=tests[RED]),
        lambda tests: tests[RED].update(status="unproved"),
        lambda tests: tests[RED]["head"].update(blocker=None),
        lambda tests: tests[RED]["base"]["base"].update(target="other.Surface"),
        lambda tests: tests[BLUE].update(operation=tests[RED]),
    ):
        proposal = deepcopy(proof)
        mutate(proposal["tests"])
        proposal["runner"] = runner_evidence.propose(pair, proposal["tests"], **runner)
        assert proposal["runner"] is not None
        reject(proposal)
    detached = deepcopy(proof)
    detached["runner"]["links"].pop(BLUE)
    reject(detached)
    reject(None)
    reject(dict(proof, order=[]))
    edit(pair, "super().__init__()", "pass")
    reject(proof)
    runner = authored_runner(pair)
    reject(external_activation.propose(pair, **runner))


def test_examples_and_trace_are_deterministic_and_need_no_project_index(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_external_activation as study

    def forbidden(*args, **kwargs):
        raise AssertionError("attempted to build a project index")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    results = study.examples()
    assert results == study.examples(reverse=True)
    assert {name: rec["tests"][RED]["status"] for name, rec in results.items()} == {
        "local": "local",
        "scalar": "conditional",
        "import-only": "conditional",
        "overwritten": "conditional",
        "direct": "withheld",
        "indirect": "withheld",
        "external-base": "withheld",
        "method-replaced": "unproved",
    }
    demo = study.trace()
    assert demo == study.trace(reverse=True)
    assert demo.count("L56 would pass the receiver") == 2
    assert demo.count("Fixture L10 needs topic_relay") == 2
    assert "6 other tests remain unproved" in demo


@pytest.mark.parametrize(
    "filename,lines",
    [
        ("http-dispatch-v1/screen/group-b/dagflow_jitter.json", [42]),
        ("semantic-flow-v1/screen/sem_typescript.json", [36]),
        ("horizon-v1/screen/horizon_034.json", [109, 13]),
    ],
)
def test_other_archived_loader_spellings_do_not_supply_fixture_paths(filename, lines):
    from scripts import evaluate_external_activation as study
    from scripts import fixture_identity, fixture_identity_check

    path = Path(__file__).resolve().parents[1] / "datasets" / filename
    pair = AnalysisRequest.model_validate(json.loads(path.read_bytes())["inputs"])
    assert [s[0] for hit in study._survey(pair) for s in hit["sites"]] == lines * 2
    paths = fixture_identity.propose(pair)
    assert fixture_identity_check.verify(pair, paths)["status"] == "eligible"


def test_syntax_survey_keeps_parse_errors_separate_and_excludes_comments():
    from scripts.evaluate_external_activation import _survey

    pair = AnalysisRequest(
        base=dict(files={"a.py": "# spec_from_file_location(x)"}),
        head=dict(files={"a.py": "spec_from_file_location("}),
    )
    assert _survey(pair) == [dict(side="head", path="a.py", unparsed=True)]


def test_archived_comparison_is_additive_and_label_blind():
    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_external_activation as study
    from scripts import evaluate_fixture_activation as prior
    from scripts.check_prism import authored_runner

    pair = example("note(self)")
    records = {k: dict(label="unknown", direct_edit=False) for k in (RED, BLUE)}
    case = dict(
        orders=dict(combined=[]),
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        direct=[],
        labels=dict.fromkeys(records, "unknown"),
    )
    parent = dict(cases={"alternate": case}, unavailable={})
    runner = authored_runner(pair)
    capture = dict(review_data=runner["extra"], revisions=runner["revisions"])
    sources = [(("alternate", "", pair, records, {}), {}, dict(capture=capture))]
    before = deepcopy(parent)
    old = prior.compare(parent, sources)
    result = study.compare(parent, sources)
    assert parent == before
    assert result["external"]["results"]["alternate"]["tests"][RED]["status"] == "withheld"
    assert result["path_cases"]["alternate"]["historical_order"] == []
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result
    result.pop("external")
    assert result == old


@pytest.mark.parametrize(
    "filename,old,new",
    [
        (DRIVER, "class Palette:", "# coding: missing_encoding\nclass Palette:"),
        ("paints/__init__.py", "from .palette", "# coding: latin-1\nfrom .palette"),
        ("samples/red.data.py", "return brush", "return brush\n    break"),
        ("samples/red.data.py", "return brush", "continue"),
        ("test_palette.py", "locate(leaf):", "locate(leaf: Another):"),
        ("test_palette.py", "read_file(path):", "read_file(path) -> Missing:"),
    ],
)
def test_parsable_input_alone_does_not_establish_startup(filename, old, new):
    pair = example("pass", external=False)
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[filename]
        snapshot.files[filename] = snapshot.files[filename].replace(old, new)
    assert red(pair)["status"] == "unproved"
