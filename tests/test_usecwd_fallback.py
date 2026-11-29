"""Selection-only checks for explicit usecwd and the surrounding source scope."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CASE = Path("datasets/real-v6/cases/dotenv_interactive_detection.json")
TEST_LINES = {
    "test_find_dotenv_no_file_raise": 215,
    "test_find_dotenv_no_file_no_raise": 222,
    "test_find_dotenv_found": 233,
}
TEST_PATH = "tests/test_main.py"
MAIN = "src/dotenv/main.py"
PACKAGE = "src/dotenv/__init__.py"
CONFTEST = "tests/conftest.py"


@pytest.fixture
def captured():
    return json.loads(CASE.read_bytes())["request"]


def definition(files, path, name):
    source = files[path]
    return next(
        ast.get_source_segment(source, node)
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )


@pytest.fixture(params=TEST_LINES)
def closed(request, captured):
    """Keep the captured call, assertion, fixture use, and setup bodies."""
    test = request.param
    return {
        side: {
            "files": {
                PACKAGE: "from .main import find_dotenv\n",
                MAIN: "import os\nimport sys\nfrom typing import Iterator\n\n"
                + "\n\n".join(
                    definition(snapshot["files"], MAIN, name)
                    for name in ("_walk_to_root", "find_dotenv")
                ),
                TEST_PATH: "import os\nimport pytest\nimport dotenv\n\n"
                + "\n\n".join(
                    definition(snapshot["files"], TEST_PATH, name)
                    for name in ("prepare_file_hierarchy", test)
                ),
                CONFTEST: "import pytest\n\n"
                + definition(snapshot["files"], CONFTEST, "dotenv_path"),
                "tests/__init__.py": "",
            }
        }
        for side, snapshot in captured.items()
        if side in {"base", "head"}
    }, test


def report_for(sources, **options):
    request = AnalysisRequest.model_validate(sources)
    report = analyze(request, **options)
    validate_report(request, report)
    return report


def test_closed_counterpart_of_each_pinned_usecwd_test_drops_only_fallback(closed):
    sources, name = closed
    new = report_for(sources)
    assert not new.recommendations
    old = report_for(sources, usecwd=False)
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in old.recommendations}
    assert old.edges == new.edges
    assert old.nodes == new.nodes


@pytest.mark.parametrize("name", TEST_LINES)
def test_pinned_usecwd_keeps_unproved_collection_evidence(captured, name):
    old = report_for(captured, usecwd=False)
    new = report_for(captured)
    sid = f"{TEST_PATH}::{name}"
    previous = next(rec for rec in old.recommendations if rec.symbol == sid)
    assert previous.evidence_path == [
        sid,
        f"{TEST_PATH}::<module>",
        f"{PACKAGE}::<module>",
        f"{MAIN}::<module>",
    ]
    assert previous.path_revision == "both"
    assert next(rec for rec in new.recommendations if rec.symbol == sid) == previous
    assert new.edges == old.edges


def replace_both(sources, path, old, new):
    for snapshot in sources.values():
        assert old in snapshot["files"][path]
        snapshot["files"][path] = snapshot["files"][path].replace(old, new)


@pytest.mark.parametrize(
    "replacement",
    ("", "usecwd=False", "usecwd=flag", "usecwd=1", "**{'usecwd': True}", "*args"),
)
def test_usecwd_keeps_omitted_false_unknown_and_expanded_arguments(closed, replacement):
    sources, name = closed
    raises = name == "test_find_dotenv_no_file_raise"
    replace_both(
        sources,
        TEST_PATH,
        ", usecwd=True" if raises else "usecwd=True",
        f", {replacement}" if replacement and raises else replacement,
    )
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in report_for(sources).recommendations}


@pytest.mark.parametrize(
    "extra",
    (
        "import sh\n",
        "import dotenv\ndotenv.find_dotenv = dotenv.main.find_dotenv\n",
        "def setup_function():\n    dotenv.find_dotenv()\n",
        "def pytest_collection_modifyitems():\n    pass\n",
        'pytest_plugins = ("plugin",)\n',
    ),
)
def test_usecwd_keeps_unproved_test_collection(closed, extra):
    sources, name = closed
    for snapshot in sources.values():
        snapshot["files"][TEST_PATH] += "\n\n" + extra
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in report_for(sources).recommendations}


@pytest.mark.parametrize(
    "extra",
    (
        "import opaque\n",
        "@pytest.fixture(autouse=True)\ndef eager():\n    pass\n",
        "@pytest.fixture\ndef tmp_path():\n    pass\n",
    ),
)
def test_usecwd_keeps_unproved_fixture_setup(closed, extra):
    sources, name = closed
    for snapshot in sources.values():
        snapshot["files"][CONFTEST] += "\n\n" + extra
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in report_for(sources).recommendations}


def test_rebound_module_name_preserves_existing_result(closed):
    sources, _ = closed
    for snapshot in sources.values():
        snapshot["files"][TEST_PATH] += "\n\nimport dotenv as other\ndotenv = other\n"
    assert report_for(sources).recommendations == report_for(sources, usecwd=False).recommendations


def test_usecwd_keeps_additional_calls(closed):
    sources, name = closed
    for snapshot in sources.values():
        snapshot["files"][TEST_PATH] += "\n    dotenv.find_dotenv()\n"
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in report_for(sources).recommendations}


@pytest.mark.parametrize("side", ("base", "head"))
def test_usecwd_needs_both_revisions_and_only_the_nested_body_change(closed, side):
    sources, name = closed
    main = sources[side]["files"][MAIN]
    sources[side]["files"][MAIN] = main.replace(
        "if usecwd or _is_interactive()", "if _is_interactive() or usecwd"
    )
    assert f"{TEST_PATH}::{name}" in {r.symbol for r in report_for(sources).recommendations}


def test_usecwd_keeps_changed_setup_and_direct_changed_test(closed):
    sources, name = closed
    test = f"{TEST_PATH}::{name}"
    sources["head"]["files"][TEST_PATH] = sources["head"]["files"][TEST_PATH].replace(
        'path / "child1"', 'path / "changed_child"'
    )
    assert test in {r.symbol for r in report_for(sources).recommendations}
    sources["head"]["files"][TEST_PATH] += "\n    assert True\n"
    assert next(r for r in report_for(sources).recommendations if r.symbol == test).reason == (
        "Test itself changed"
    )


def test_usecwd_keeps_an_independently_changed_module(closed):
    sources, name = closed
    for revision, snapshot in enumerate(sources.values()):
        snapshot["files"][TEST_PATH] = "import other\n" + snapshot["files"][TEST_PATH]
        snapshot["files"]["other.py"] = f"value = {revision}\n"
    report = report_for(sources)
    recommendation = next(r for r in report.recommendations if r.symbol == f"{TEST_PATH}::{name}")
    assert recommendation.evidence_path[-1] == "other.py::<module>"


def test_usecwd_successor_pins_the_unchanged_frozen_results():
    from codeimpact.usecwd_evaluate import evaluate_usecwd
    from codeimpact.v6_evaluate import DIRECTORY

    report = evaluate_usecwd(DIRECTORY)
    assert not report["evaluation"]["regressions"]
    assert report["summary"]["selected_count"] == 195
    assert report["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 164,
        "tn": 196,
        "unclassified_recommendations": 4,
    }
    assert all(
        not (delta["removed"] or delta["added"] or delta["changed"])
        for delta in report["delta"].values()
    )
