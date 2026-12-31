"""A spec name is not a path. A file in the same directory need not be requested."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def captured():
    from scripts import prism_screen

    filename = "prism_157.json"
    assert filename in prism_screen.sealed_files()
    return json.loads((prism_screen.DATA / filename).read_bytes())


def test_one_spec_name_seven_file_requests_and_an_eighth_sibling(monkeypatch):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as earlier

    pair = AnalysisRequest.model_validate(captured()["inputs"])
    before = pair.model_dump()
    assert earlier.verify(pair, layout.propose(pair))["status"] == "incompatible"

    def forbidden(*args, **kwargs):
        raise AssertionError("path evidence reached an ordinary module index or loader")

    from scripts import fixture_identity as producer
    from scripts import fixture_identity_check as checker

    monkeypatch.setattr(analyzer, "build_index", forbidden)
    proof = producer.propose(pair)
    monkeypatch.setattr(producer, "propose", forbidden)
    verdict = checker.verify(pair, json.loads(json.dumps(proof)))
    assert pair.model_dump() == before
    assert verdict["status"] == "path-verified"
    assert "order" not in verdict and verdict["changes"] == []
    left, right = (verdict["revisions"][key] for key in ("base", "head"))
    assert left["identity"] != right["identity"]
    for row in (left, right):
        assert row["loader"]["name"] == "test_launch"
        assert row["loader"]["spec"][0] == 34
        assert row["loader"]["create"][0] == 38
        assert row["loader"]["execute"][0] == 39
        assert row["loader"]["invoke"][0] == 42
        assert len(row["files"]) == 8
        assert row["no_direct_request"] == ["tests/fixtures/include_target.launch.py"]
        assert len(row["requests"]) == len({v["path"] for v in row["requests"].values()}) == 7
        request = row["requests"]["tests/test_static_analysis.py::test_topic_relays"]
        target = "tests/fixtures/topic_relays.launch.py"
        assert request["path"] == target and request["call"][0] == 174
        assert row["files"][target]["entry"] == target + "::generate_launch_description"
        assert row["files"][target]["definition"][0] == 6


def example():
    from scripts.evaluate_fixture_identity import example

    return example()


def reviewed(pair):
    from scripts import fixture_identity, fixture_identity_check

    return fixture_identity_check.verify(pair, fixture_identity.propose(pair))


@pytest.mark.parametrize("root", ["", "tests/", "src/suite/"])
def test_renaming_and_reversing_the_entire_source_tree_keeps_the_two_owners(root):
    pair = example()
    for snap in (pair.base, pair.head):
        for old, new in (
            ("red", "carmine"),
            ("locate", "where"),
            ("leaf", "filename"),
            ("read_file", "consume"),
            ("samples", "palette"),
            ('"sample"', '"tag"'),
            ("module =", "item ="),
            ("(module)", "(item)"),
            ("module.", "item."),
            ("build", "produce"),
            ("data", "fixture"),
        ):
            snap.files = {p.replace(old, new): t.replace(old, new) for p, t in snap.files.items()}
        snap.files = {root + p: t for p, t in snap.files.items()}
    result = reviewed(pair)
    sid = root + "test_palette.py::test_carmine"
    owner = root + "palette/carmine.fixture.py"
    for row in result["revisions"].values():
        assert row["loader"]["name"] == "tag"
        assert row["requests"][sid]["path"] == owner
        assert row["files"][owner]["entry"] == owner + "::produce"
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    pair.label = "new display name"
    assert reviewed(pair) == result


def test_retargeting_is_per_request_even_when_the_files_contain_identical_text():
    from scripts.evaluate_fixture_identity import example

    pair = example("retargeted")
    for snap in (pair.base, pair.head):
        snap.files["samples/red.data.py"] = snap.files["samples/blue.data.py"]
    result = reviewed(pair)
    [change] = result["changes"]
    assert change["test"] == "test_palette.py::test_red"
    assert change["base"]["entry"] == "samples/red.data.py::build"
    assert change["head"]["entry"] == "samples/blue.data.py::build"
    assert change["base"]["sha256"] == change["head"]["sha256"]
    assert result["revisions"]["head"]["no_direct_request"] == [
        "samples/green.data.py",
        "samples/red.data.py",
    ]


def test_move_and_edit_keep_separate_per_revision_evidence():
    pair = example()
    head = pair.head.files
    head["test_palette.py"] = head["test_palette.py"].replace("red.data", "rose.data")
    head["samples/rose.data.py"] = head.pop("samples/red.data.py")
    head["samples/blue.data.py"] += "# text only\n"
    result = reviewed(pair)
    blue, red = result["changes"]
    assert blue["base"]["entry"] == blue["head"]["entry"]
    assert blue["base"]["sha256"] != blue["head"]["sha256"]
    assert red["base"]["entry"] == "samples/red.data.py::build"
    assert red["head"]["entry"] == "samples/rose.data.py::build"
    assert "order" not in result


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "old,new",
    [
        ("import importlib.util", "import importlib.util as tools"),
        ("from pathlib import Path", "from local import Path"),
        ("from pathlib import Path", "from pathlib import Path\nPath = Fake"),
        ("from pathlib import Path", "from pathlib import Path\nfrom x import *"),
        ("def locate", "__file__ = 'elsewhere'\ndef locate"),
        ("def locate", "@rewrite\ndef locate"),
        ("locate(leaf)", "locate(leaf='red.data.py')"),
        ("Path(__file__)", "Path(other)"),
        ("Path(__file__).parent", "Path(__file__).resolve().parent"),
        ("Path(__file__).parent", "Path(__file__).parent.parent"),
        ('"samples"', '"../samples"'),
        ("folder / leaf", "base / leaf"),
        ("folder / leaf", "folder / 'red.data.py'"),
        ("spec_from_file_location", "spec_from_loader"),
        ('"sample", path', '"sample", path, loader=custom'),
        ('"sample", path', '"sample", foreign'),
        ('"sample", path', "dynamic, path"),
        ('"sample", path', '"package.child", path'),
        ("module_from_spec(spec)", "module_from_spec(other)"),
        ("    module =", "    spec = other\n    module ="),
        ("    module =", "    if spec is not None: raise RuntimeError('x')\n    module ="),
        ("spec.loader.exec_module", "fake.loader.exec_module"),
        ("exec_module(module)", "exec_module(other)"),
        ("exec_module(module)", "exec_module(module, extra=True)"),
        ("    spec.loader", "    sys.modules['sample'] = module\n    spec.loader"),
        ("    spec.loader", "    module = foreign\n    spec.loader"),
        ("    spec.loader", "    if False: spec.loader"),
        ("    spec.loader.exec_module(module)\n", ""),
        ("return module.build()", "return other.build()"),
        ("return module.build()", "return module.build(1)"),
        ("return module.build()", "return module.build()\n    importlib = fake"),
        ("def test_red", "@skip\ndef test_red"),
        ("def test_red", "async def test_red"),
        ("test_red()", "test_red(read_file)"),
        ("def test_red():", "def test_red():\n    return"),
        ('"red.data.py"', "filename"),
        ('"red.data.py"', '"./red.data.py"'),
        ('"red.data.py"', '"/samples/red.data.py"'),
        ('"red.data.py"', '"../samples/red.data.py"'),
        ('"red.data.py"', '"samples/red.data.py"'),
        ('"red.data.py"', '"RED.data.py"'),
        ('"red.data.py"', '"red.data.py\\x00"'),
        ('"red.data.py"', '"red.data.py" + ""'),
        ('"red.data.py"', '"red.data.py", ignored'),
        ("def test_blue():", "    locate = replacement\n\ndef test_blue():"),
        ("def test_blue():", "    assert (read_file := other)\n\ndef test_blue():"),
        ("def test_blue():", "    yield result\n\ndef test_blue():"),
        ("def test_blue():", "    read_file(locate('green.data.py'))\n\ndef test_blue():"),
        ("def test_blue():", "    assert False\n\ndef test_red():"),
    ],
)
def test_incomplete_or_rebound_loader_cannot_borrow_the_other_side(side, old, new):
    pair = example()
    files = getattr(pair, side).files
    assert old in files["test_palette.py"]
    files["test_palette.py"] = files["test_palette.py"].replace(old, new)
    result = reviewed(pair)
    assert result["status"] == "incompatible"
    assert set(result) == {"status", "issues"}


@pytest.mark.parametrize("leaf", ["red", "green"])
@pytest.mark.parametrize(
    "source",
    [
        "def build(x): pass",
        "def build(): yield 1",
        "def different(): pass",
        "def build(): pass\ndef build(): pass",
        "def build(): pass\nbuild = other",
        "def build(): pass\ndel build",
        "@decorator\ndef build(): pass",
        "async def build(): pass",
        "def __getattr__(key): pass",
        "from .foo import item\ndef build(): pass",
        "import sys\ndef build(): pass",
        "def build(): globals().clear()",
        "def build():\n global build\n build = lambda: None",
        "def build(:",
        "# coding: rot13\ndef build(): pass",
    ],
)
def test_every_path_requires_the_same_entry_contract_including_unrequested_siblings(leaf, source):
    pair = example()
    pair.head.files[f"samples/{leaf}.data.py"] = source
    assert reviewed(pair)["status"] == "incompatible"


@pytest.mark.parametrize(
    "path,source",
    [
        ("importlib.py", ""),
        ("src/pathlib/__init__.py", ""),
        ("src/importlib/util.py", ""),
        ("sample.py", ""),
        ("conftest.py", ""),
        ("samples/red/data.py", ""),
        ("samples/red.data/__init__.py", ""),
        ("samples/__init__.py", ""),
        ("samples/other.py", ""),
        ("samples/stowaway.extra.py", "def build(): pass"),
        ("other/red.data.py", "def build(): pass"),
        ("samples/test_hidden.data.py", "def build(): pass"),
        ("bad.module.py", "def build(): pass"),
        ("plugin.py", "import samples.red.data"),
        ("plugin.py", "from samples.red import data"),
        ("plugin.py", "from sample import build"),
        ("plugin.py", "import importlib as i"),
        ("plugin.py", "def later(): return __import__('samples.red.data')"),
        ("plugin.py", "def broken(:"),
        ("test_more.py", "def test_more(): pass"),
    ],
)
def test_competing_routes_and_other_layout_issues_remain_incompatible(path, source):
    pair = example()
    pair.base.files[path] = source
    assert reviewed(pair)["status"] == "incompatible"


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "field",
    [
        "layout",
        "side",
        "identity",
        "swap",
        "name",
        "literal",
        "helper",
        "object",
        "sibling",
        "request",
        "target",
        "digest",
        "site",
        "type",
        "surplus",
        "order",
    ],
)
def test_incomplete_or_tampered_receipt_is_unverified(side, field):
    from scripts import fixture_identity, fixture_identity_check

    pair = example()
    receipt = deepcopy(fixture_identity.propose(pair))
    details = receipt["fixtures"]
    row = details[side]
    request = row["requests"]["test_palette.py::test_red"]
    file = row["files"]["samples/red.data.py"]
    match field:
        case "layout":
            receipt["layout"][side]["issues"].clear()
        case "side":
            del details[side]
        case "identity":
            row["identity"] = ""
        case "swap":
            details["head"], details["base"] = details["base"], details["head"]
        case "name":
            row["loader"]["name"] = "samples.red.data"
        case "literal":
            request["literal"][0] += 1
        case "helper":
            row["builder"]["join"] = row["builder"]["root"]
        case "object":
            row["loader"]["execute"] = row["loader"]["create"]
        case "sibling":
            row["no_direct_request"].clear()
        case "request":
            request["path"] = "samples/blue.data.py"
        case "target":
            file["entry"] = "samples/green.data.py::build"
        case "digest":
            file["sha256"] = "0" * 64
        case "site":
            file["definition"][2] += 1
        case "type":
            file["definition"][0] = True
        case "surplus":
            file["loaded"] = True
        case "order":
            receipt["order"] = []
    assert fixture_identity_check.verify(pair, receipt) == {"status": "unverified"}


def test_verification_is_independent_of_the_producer_and_binds_all_source_text(monkeypatch):
    from scripts import fixture_identity, fixture_identity_check

    pair = example()
    original = fixture_identity.propose(pair)
    monkeypatch.setattr(fixture_identity, "_trace", lambda *_: {})
    assert fixture_identity_check.verify(pair, original)["status"] == "path-verified"
    assert reviewed(pair) == {"status": "unverified"}
    pair.head.files["samples/green.data.py"] += "# untouched by the loader\n"
    assert fixture_identity_check.verify(pair, original) == {"status": "unverified"}


def test_graph_never_sees_a_fake_import_when_a_real_test_asks_for_one():
    pair = example()
    pair.head.files["test_palette.py"] += (
        "\nfrom samples.red.data import build\ndef test_x(): build()\n"
    )
    edge = ("test_palette.py::test_x", "samples/red.data.py::build", "call")
    assert edge in analyzer.build_index(pair.head).edges
    assert reviewed(pair)["status"] == "incompatible"


def test_duplicate_owners_are_not_a_path_exception():
    from scripts import layout_eligibility, layout_eligibility_check

    pair = example()
    for snap in (pair.base, pair.head):
        snap.files.update({"sockslib.py": "", "sockslib/__init__.py": ""})
    old = layout_eligibility_check.verify(pair, layout_eligibility.propose(pair))
    assert reviewed(pair) == old and old["status"] == "incompatible"


def test_dual_outcomes_preserve_ordinary_inputs_and_unsupported_layouts():
    from scripts import evaluate_fixture_identity as study

    results = study.examples()
    assert results == study.examples(reverse=True)
    assert results["ordinary"] == {"status": "eligible", "changes": []}
    assert results["shared-name"]["status"] == results["retargeted"]["status"] == "path-verified"
    for key in ("missing", "collision", "different-object", "shadowed"):
        assert results[key]["status"] == "incompatible"
        assert "order" not in results[key]


@pytest.mark.parametrize("limit", ["nodes", "files", "chars", "snapshot"])
def test_syntax_budgets_are_cumulative(limit):
    pair = example()
    files = pair.head.files
    if limit == "nodes":
        files["other.py"] = "x=0\n" * 7500
    elif limit == "chars":
        files["other.py"] = "#" * 150000
    else:
        files.update(
            dict.fromkeys((f"f{i}.py" for i in range(300 if limit == "snapshot" else 29)), "")
        )
    expected = "unverified" if limit == "snapshot" else "incompatible"
    assert reviewed(pair)["status"] == expected


def test_archive_demo_is_deterministic_and_cites_both_entry_definitions():
    from scripts import evaluate_fixture_identity as study

    text = study.trace()
    assert text == study.trace(reverse=True)
    assert text.count("test_topic_relays L174 -> tests/fixtures/topic_relays.launch.py::") == 2
    assert text.count("No direct request for tests/fixtures/include_target.launch.py") == 2
    assert text.count("::generate_launch_description L6") == 14
    assert "base 2225b43" in text and "head 6312442" in text


@pytest.mark.parametrize("drift", ["source", "sibling", "commit", "config", "parent"])
def test_archive_replay_rechecks_sources_and_revision_objects(drift):
    from scripts import evaluate_fixture_identity as study

    capture = captured()
    pair = AnalysisRequest.model_validate(capture["inputs"])
    match drift:
        case "source":
            pair.base.files["tests/test_static_analysis.py"] += "# modified\n"
        case "sibling":
            del pair.head.files["tests/fixtures/include_target.launch.py"]
        case "commit":
            capture["revisions"]["head"]["raw_commit_base64"] = ""
        case "config":
            capture["review_data"]["head"]["pyproject.toml"] += "# modified\n"
        case "parent":
            capture["revisions"]["base"] = capture["revisions"]["head"]
    with pytest.raises(ValueError):
        study.provenance(pair, capture)


def test_archive_join_never_projects_the_path_only_case_as_an_ordinary_graph(monkeypatch):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_fixture_identity as study

    capture = captured()
    pair = AnalysisRequest.model_validate(capture["inputs"])
    labels = {k: "unclassified" for k in capture["discovery"]["base"]["discovered_ids"]}
    case = dict(
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        orders=dict(combined=[]),
        labels=labels,
        direct=[],
    )
    parent = dict(cases={"case": case}, unavailable={})
    records = {k: dict(label=v, direct_edit=False) for k, v in labels.items()}
    sources = [(("case", "", pair, records, {}), {}, dict(capture=capture))]

    def forbidden(*args, **kwargs):
        raise AssertionError("path-only pair entered ordinary orders")

    monkeypatch.setattr(study.layouts, "_prior", forbidden)
    result = study.compare(parent, sources)
    assert result == study.compare(parent, sources, reverse=True)
    assert result["ordinary"] == 0 and not result["unavailable"]
    assert result["ordinary_orders_sha256"] == canonical_hash({})
    assert result["historical"]["orders_sha256"] == canonical_hash({"case": []})
    row = result["path_cases"]["case"]
    assert row["historical_order"] == [] and "order" not in row
    assert (
        row["provenance"]["head"]["commit"]
        == capture["revisions"]["head"]["receipt"]["commit"]["sha"]
    )
    sid = next(iter(labels))
    del labels[sid], records[sid]
    with pytest.raises(ValueError, match="Test inventory drift"):
        study.compare(parent, sources)


def test_verifier_rejects_an_inventory_without_a_proposal():
    from scripts import fixture_identity, fixture_identity_check

    pair = example()
    proof = fixture_identity.propose(pair)
    for bad in (None, {}, dict(proof, fixtures=None), dict(proof, layout=None)):
        assert fixture_identity_check.verify(pair, bad) == {"status": "unverified"}
