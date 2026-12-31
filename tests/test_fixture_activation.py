"""Only an activated closure on the requested receiver can witness a changed operand."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact import analyzer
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


def test_file_identity_alone_cannot_prove_the_first_edited_operand(monkeypatch):
    from scripts import evaluate_fixture_activation as study
    from scripts import fixture_identity, fixture_identity_check

    pair, runner = archive()
    before = pair.model_dump()
    paths = fixture_identity_check.verify(pair, fixture_identity.propose(pair))
    assert paths["status"] == "path-verified" and paths["changes"] == []

    def forbidden(*args, **kwargs):
        raise AssertionError("activation reached graph construction")

    # Older replay modules retain build_index aliases at import time.
    # Guard the actual allocation, including calls through existing aliases.
    with monkeypatch.context() as patch:
        patch.setattr(analyzer.Index, "__init__", forbidden)
        result = study.review(pair, runner)
    assert result["status"] == "verified"
    assert "order" not in result and len(result["unproved"]) == 6
    [sid] = result["candidates"]
    assert sid == "tests/test_static_analysis.py::test_topic_relays"
    claim = result["candidates"][sid]
    assert claim["key"] == "input_topic"
    assert claim["target"] == "clingwrap/launch_builder.py::LaunchBuilder.topic_relay.create_node"
    for side, call_line, value, site in (
        ("base", 300, "/input/camera", [293, 43, 293, 48]),
        ("head", 308, "in", [294, 35, 294, 39]),
    ):
        row = claim[side]
        assert row["entry"] == "tests/fixtures/topic_relays.launch.py::generate_launch_description"
        assert row["construct"][0] == 7 and row["binding"]["call"][0] == 10
        assert row["context"]["yield"][0] == 204
        assert row["activate"][0] == call_line
        assert row["operation"] == site and row["value"] == value
    assert pair.model_dump() == before


RED = "samples/red.data.py"
DRIVER = "paints/palette.py"
TEST = "test_palette.py::test_red"


def control(key="activated"):
    from scripts.evaluate_fixture_activation import example

    return example(key)


def review(pair):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import review as compare

    return compare(pair, authored_runner(pair))


def change(pair, side, path, old, new):
    files = getattr(pair, side).files
    assert old in files[path]
    files[path] = files[path].replace(old, new, 1)


def test_example_reaches_only_the_requested_file_and_only_the_first_edit():
    result = review(control())
    assert result["status"] == "verified"
    assert result["unproved"] == ["test_palette.py::test_blue"]
    assert list(result["candidates"]) == [TEST]
    claim = result["candidates"][TEST]
    assert claim["kind"] == "conditional" and len(claim["assumptions"]) == 2
    assert claim["key"] == "ink" and claim["target"] == "paints/palette.py::Palette.send.render"
    assert claim["base"]["value"] == "red" and claim["head"]["value"] == "cyan"
    assert claim["base"]["origin"][0] == 5 and claim["head"]["origin"][0] == 4
    assert claim["base"]["binding"]["bindings"] == dict(self=0, color=1, enabled=2)


def test_bound_default_and_byte_columns_do_not_require_an_argument_at_the_call():
    pair = control()
    for side in ("base", "head"):
        change(pair, side, DRIVER, "color, enabled=True", 'color="ruby", *, enabled=True')
        change(pair, side, DRIVER, '"ink"', '"墨"')
        change(pair, side, RED, 'color="red"', "")
    claim = review(pair)["candidates"][TEST]
    assert claim["base"]["value"] == "ruby"
    assert claim["base"]["origin"][0] == 2
    for side in ("base", "head"):
        a, b, c, d = claim[side]["operation"]
        assert a == c
        text = getattr(pair, side).files[DRIVER].splitlines()[a - 1]
        assert text.encode()[b:d].decode() == ("color" if side == "base" else '"cyan"')


def test_no_fixture_can_lend_another_test_its_receiver():
    pair = control()
    for side in ("base", "head"):
        files = getattr(pair, side).files
        files["samples/green.data.py"] = files[RED]
        files["samples/blue.data.py"] = files[RED].replace('"red"', '"blue"')
    result = review(pair)
    assert result["unproved"] == []
    assert {k: v["base"]["value"] for k, v in result["candidates"].items()} == {
        TEST: "red",
        "test_palette.py::test_blue": "blue",
    }
    assert all(
        v["base"]["entry"] != "samples/green.data.py::build" for v in result["candidates"].values()
    )


def test_name_changes_and_reverse_input_preserve_structural_discovery():
    pair = control()
    for old, new in (
        ("paints", "drawing"),
        ("palette", "colors"),
        ("Palette", "ColorSet"),
        ("brush", "pen"),
        ("send", "submit"),
        ("render", "draw"),
        (" p.", " draw_api."),
        ("as p\n", "as draw_api\n"),
        ("color", "tone"),
    ):
        for snap in (pair.base, pair.head):
            snap.files = {p.replace(old, new): t.replace(old, new) for p, t in snap.files.items()}
    first = review(pair)
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert review(pair) == first
    [claim] = first["candidates"].values()
    assert claim["target"] == "drawing/tones.py::ColorSet.submit.draw"


@pytest.mark.parametrize(
    "path,old,new",
    [
        (RED, "p.Palette()", "p.Palette(1)"),
        (RED, "p.Palette()", "other.Palette()"),
        (RED, "p.Palette()", "p.Other()"),
        (RED, "brush.send", "other.send"),
        (RED, "brush.send", "return brush\n    brush.send"),
        (RED, "brush.send", "brush = other\n    brush.send"),
        (RED, "brush.send", "brush.send = other\n    brush.send"),
        (RED, "brush.send", "if False: brush.send"),
        (RED, "return brush", "p = None\n    return brush"),
        (RED, "return brush", "assert (p := other)\n    return brush"),
        (RED, 'color="red"', ""),
        (RED, 'color="red"', 'self="red"'),
        (RED, 'color="red"', '"red",color="red"'),
        (RED, 'color="red"', '"a","b","c"'),
        (RED, 'color="red"', '**{"color":"red"}'),
        (RED, 'color="red"', "color=effect()"),
        (RED, 'color="red"', 'color="red",extra=False'),
        (RED, 'color="red"', "color=" + "1" * 25),
        ("paints/__init__.py", "import Palette", "import Palette as Other"),
        ("paints/__init__.py", "import Palette", "import Palette\nPalette=Other"),
        ("paints/__init__.py", "import Palette", "import Palette\nfrom .other import *"),
        (DRIVER, "class Palette:", "class Palette(Parent):"),
        (DRIVER, "class Palette:", "@wrap\nclass Palette:"),
        (DRIVER, "def send", "def __init__(self): self.send = other\n    def send"),
        (DRIVER, "def send", "@property\n    def send"),
        (DRIVER, "def send", "@staticmethod\n    def send"),
        (DRIVER, "def send", "async def send"),
        (DRIVER, "def render():", "def render(x):"),
        (DRIVER, "def render():", "@wrap\n        def render():"),
        (DRIVER, "def render():", "if False: return\n        def render():"),
        (DRIVER, "def render():", "async def render():"),
        (DRIVER, "def render():", "def render():\n            raise RuntimeError()"),
        (DRIVER, "return render()", "return render"),
        (DRIVER, "return render()", "yield render()"),
        (DRIVER, "return render()", "return other()"),
        (DRIVER, "return render()", "return render(1)"),
        (DRIVER, "return render()", "render=other\n        return render()"),
        (DRIVER, "return render()", "return (False and render())"),
        (DRIVER, "return render()", "return None\n        render()"),
        (DRIVER, '"enabled": enabled', '"ink": enabled'),
        (DRIVER, '"enabled": enabled', '"enabled": unknown()'),
        (DRIVER, '"enabled": enabled', "**dynamic"),
        (DRIVER, '"enabled": enabled', '"enabled": self'),
        (DRIVER, '"enabled": enabled', "computed(): enabled"),
    ],
)
def test_an_open_prefix_or_unentered_method_cannot_certify_the_edit(path, old, new):
    pair = control()
    for side in ("base", "head"):
        change(pair, side, path, old, new)
    result = review(pair)
    assert result["status"] in {"no-proof", "unverified"}
    assert "order" not in result and not result.get("candidates")


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "old,new",
    [
        ("return render()", "return render"),
        ("def send(self, color", "def send(self, other"),
        ('"ink":', '"other":'),
        ('"enabled": enabled,', ""),
        ("return {", "return missing or {"),
        ("class Palette:", "class Palette(Shadow):"),
    ],
)
def test_a_one_sided_witness_never_proves_bilateral_operation_reach(side, old, new):
    pair = control()
    change(pair, side, DRIVER, old, new)
    result = review(pair)
    assert result["status"] == "no-proof"
    assert result["candidates"] == {} and TEST in result["unproved"]


def test_inert_edits_and_different_literals_with_the_same_ast_are_not_operation_changes():
    pair = control("unchanged")
    change(
        pair,
        "head",
        DRIVER,
        'return {"enabled": enabled',
        '\n            return { "enabled": (enabled)',
    )
    assert review(pair)["status"] == "no-proof"


def test_control_comparison_and_trace_are_deterministic():
    from scripts import evaluate_fixture_activation as study

    controls = study.examples()
    assert study.examples(reverse=True) == controls
    assert controls["activated"]["status"] == "verified"
    assert controls["retargeted"] == dict(status="unverified")
    for label in ("declared-only", "rejected", "different-receiver", "unchanged"):
        assert controls[label]["status"] == "no-proof"
    text = study.trace()
    assert text == study.trace(reverse=True)
    assert "input_topic L293 reads '/input/camera'" in text
    assert "input_topic L294 reads 'in'" in text
    assert "6 other tests remain unproved" in text and "Assumptions" in text


@pytest.mark.parametrize(
    "fault",
    [
        "missing",
        "subject",
        "target",
        "key",
        "assumptions",
        "kind",
        "entry",
        "construct",
        "receiver",
        "argument",
        "origin",
        "location",
        "value",
        "boolean",
        "site",
        "call",
        "extra",
        "sibling",
        "swap",
        "activation",
        "path",
        "inventory",
        "runner",
        "link",
        "no-link",
        "claim-injection",
        "scope",
    ],
)
def test_altered_evidence_is_rejected_even_if_links_are_reissued(fault):
    from scripts import evaluate_fixture_activation as study
    from scripts import fixture_activation as producer
    from scripts import fixture_activation_check as checker
    from scripts import runner_evidence
    from scripts.check_prism import authored_runner

    pair = control()
    runner = authored_runner(pair)
    pins = study.pins(pair, runner)
    proof = producer.propose(pair, **runner)
    assert (
        checker.verify(pair, json.loads(json.dumps(proof)), pins=pins, **runner)["status"]
        == "verified"
    )
    claim = proof["claims"][TEST]
    left = claim["base"]
    match fault:
        case "missing":
            proof["claims"].clear()
        case "subject":
            claim["test"] = "test_palette.py::test_blue"
        case "target":
            claim["target"] = DRIVER + "::Palette.send"
        case "key":
            claim["key"] = "enabled"
        case "assumptions":
            claim["assumptions"].clear()
        case "kind":
            claim["kind"] = "resolved"
        case "entry":
            left["entry"] = "samples/green.data.py::build"
        case "construct":
            left["construct"][0] += 1
        case "receiver":
            left["binding"]["bindings"]["self"] = 1
        case "argument":
            left["binding"]["inputs"][1]["origin"][1] += 1
        case "origin":
            left["origin"] = left["operation"]
        case "location":
            left["operation"] = claim["head"]["operation"]
        case "value":
            left["value"] = "blue"
        case "boolean":
            left["binding"]["bindings"]["color"] = True
        case "site":
            left["request"]["literal"][1] += 1
        case "call":
            left["loader"]["execute"] = left["loader"]["create"]
        case "extra":
            claim["order"] = [TEST]
        case "sibling":
            left["request"]["path"] = "samples/green.data.py"
        case "swap":
            claim["head"], claim["base"] = claim["base"], claim["head"]
        case "activation":
            left["activate"] = left["closure"]
        case "path":
            proof["paths"]["fixtures"]["head"]["files"][RED]["sha256"] = ""
        case "inventory":
            proof["inventory"] = ""
        case "runner":
            proof["runner"]["sides"]["base"]["tree"] = "0" * 40
        case "link":
            proof["runner"]["links"][TEST] = ""
        case "no-link":
            proof["runner"]["links"].clear()
        case "claim-injection":
            proof["claims"]["test_palette.py::test_blue"] = deepcopy(claim)
        case "scope":
            proof["order"] = []
    if fault not in {"runner", "link", "no-link"}:
        proof["runner"] = runner_evidence.propose(pair, proof["claims"], **runner)
    assert checker.verify(pair, proof, pins=pins, **runner) == dict(status="unverified")


@pytest.mark.parametrize("fault", ["base", "head", "configuration", "stale", "missing", "swapped"])
def test_runner_rechecks_external_pins_even_if_the_source_path_is_the_same(fault):
    from scripts import evaluate_fixture_activation as study
    from scripts import fixture_activation, fixture_activation_check
    from scripts.check_prism import authored_runner
    from scripts.evaluate_runner_evidence import amend

    pair = control()
    runner = authored_runner(pair)
    pins = study.pins(pair, runner)
    receipt = fixture_activation.propose(pair, **runner)
    if fault in {"base", "head"}:
        pins[fault] = "0" * 64
    elif fault == "configuration":
        runner["extra"]["head"]["pytest.ini"] = "[pytest]\n"
    elif fault == "swapped":
        runner["revisions"]["base"], runner["revisions"]["head"] = (
            runner["revisions"]["head"],
            runner["revisions"]["base"],
        )
    elif fault == "missing":
        runner["revisions"]["head"] = None
    else:
        runner = amend(runner)
        receipt = fixture_activation.propose(pair, **runner)
        assert receipt is not None
    assert fixture_activation_check.verify(pair, receipt, pins=pins, **runner) == dict(
        status="unverified"
    )


def test_checker_uses_its_own_call_reconstruction_and_fresh_sources(monkeypatch):
    from scripts import call_binding, fixture_activation, fixture_activation_check
    from scripts.check_prism import authored_runner
    from scripts.evaluate_fixture_activation import pins

    pair = control()
    runner = authored_runner(pair)
    proof = fixture_activation.propose(pair, **runner)
    expected = pins(pair, runner)

    def forbidden(*args, **kwargs):
        raise AssertionError("checker called the forward walk")

    monkeypatch.setattr(fixture_activation, "_candidate", forbidden)
    monkeypatch.setattr(call_binding, "bind", forbidden)
    result = fixture_activation_check.verify(pair, proof, pins=expected, **runner)
    assert result["status"] == "verified"
    pair.head.files[DRIVER] += "# changed source bytes\n"
    assert fixture_activation_check.verify(pair, proof, pins=expected, **runner) == dict(
        status="unverified"
    )


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("__init__", "import LaunchBuilder", "import LaunchBuilder\nLaunchBuilder = other"),
        ("launch_helpers", "class ContainerType", "LaunchBuilder = other\nclass ContainerType"),
        ("launch_builder", "self._action_list = self", "self.topic_relay = other"),
        ("launch_builder", "super().__init__()", "raise RuntimeError()"),
        (
            "launch_builder",
            "if self.in_composable_node_context:\n            create_node()",
            "if False:\n            create_node()",
        ),
        ("launch_builder", "from_.replace", "unknown.replace"),
        (
            "launch_builder",
            "self._static_analyzer.track_topic_relay(",
            "return\n        self._static_analyzer.track_topic_relay(",
        ),
        (
            "launch_builder",
            "        yield\n\n        executable",
            "        return\n\n        executable",
        ),
        ("launch_builder", "                create_node()", "                pass"),
        (
            "launch_builder",
            "@contextmanager\n    def composable_node_container",
            "@other\n    def composable_node_container",
        ),
        (
            "static_analyzer",
            "self._tracked_topic_relays.append(",
            "raise RuntimeError()\n        self._tracked_topic_relays.append(",
        ),
        ("static_analyzer", "self._container_context_nodes = []", "raise RuntimeError()"),
    ],
)
def test_unaudited_provider_or_context_manager_drift_is_not_accepted(file, old, new):
    pair, _ = archive()
    change(pair, "head", "clingwrap/" + file + ".py", old, new)
    # Reissue synthetic receipts, so a stale Git digest cannot explain rejection.
    result = review(pair)
    assert result["status"] == "no-proof" and len(result["unproved"]) == 7


def test_reviewed_context_does_not_choose_a_preordained_field_or_value():
    pair, _ = archive()
    source = "clingwrap/launch_builder.py"
    change(pair, "head", source, '"input_topic": "in"', '"input_topic": from_')
    change(pair, "head", source, '"output_topic": "out"', '"output_topic": "alternate"')
    [claim] = review(pair)["candidates"].values()
    assert claim["key"] == "output_topic"
    assert claim["base"]["value"] == "/output/camera"
    assert claim["head"]["value"] == "alternate"
    change(pair, "head", source, '"output_topic": "alternate"', '"output_topic": to')
    assert review(pair)["status"] == "no-proof"


def test_opaque_expression_before_the_edit_is_not_hidden_by_context_mask():
    pair, _ = archive()
    change(
        pair, "head", "clingwrap/launch_builder.py", '"input_topic": "in"', '"input_topic": stop()'
    )
    assert review(pair)["status"] == "no-proof"


def test_container_claim_fails_if_yield_or_closure_is_detached():
    from scripts import fixture_activation, fixture_activation_check, runner_evidence
    from scripts.evaluate_fixture_activation import pins

    pair, runner = archive()
    receipt = fixture_activation.propose(pair, **runner)
    for key in (
        "yield",
        "enter",
        "property",
        "constructor",
        "condition",
        "prefix",
        "branch",
        "digest",
    ):
        altered = deepcopy(receipt)
        [claim] = altered["claims"].values()
        claim["head"]["context"][key] = None
        altered["runner"] = runner_evidence.propose(pair, altered["claims"], **runner)
        assert fixture_activation_check.verify(
            pair, altered, pins=pins(pair, runner), **runner
        ) == dict(status="unverified")


def test_proposal_does_not_read_labels_or_rewrite_the_historical_queue():
    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_fixture_activation as study
    from scripts.check_prism import authored_runner

    pair = control()
    records = {
        k: dict(label="unknown", direct_edit=False) for k in (TEST, "test_palette.py::test_blue")
    }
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
    result = study.compare(parent, sources)
    assert parent == before
    assert result["path_cases"]["alternate"]["historical_order"] == []
    assert set(result["activation"]["alternate"]["candidates"]) == {TEST}
    records[TEST]["label"] = case["labels"][TEST] = "unaffected"
    assert study.compare(parent, sources, reverse=True) == result


def test_test_limit_is_checked_before_emitting_any_candidates():
    pair = control()
    for snap in (pair.base, pair.head):
        for i in range(31):
            snap.files["test_palette.py"] += (
                f'\ndef test_other_{i}(): read_file(locate("red.data.py"))\n'
            )
    assert review(pair) == dict(status="unverified")
