"""Source-only tests for explicitly marked, plugin-registered fixture dependencies."""

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

TEST_PATH = "checks/unit/test_canvas.py"
PLUGIN = "src/palette/pytest.py"
CONF = "checks/conftest.py"
TEST = TEST_PATH + "::test_swatch"
FIXTURE = PLUGIN + "::prepare_ink"
TARGET = "ink.py::grind"
MARK = "import pytest\n@pytest.mark.usefixtures('prepare_ink')\ndef test_swatch(): pass\n"
REGISTER = "pytest_plugins = ['palette.pytest']\n"
SETUP = (
    "import pytest\nfrom ink import grind\nTINTS = ['red', 'green']\n"
    "@pytest.fixture(params=TINTS)\ndef prepare_ink(request):\n    return grind()\n"
)


def snapshots(*, files=None, head=None):
    base = {
        TEST_PATH: MARK,
        CONF: REGISTER,
        PLUGIN: SETUP,
        "ink.py": "def grind(): return 1\n",
        **(files or {}),
    }
    return AnalysisRequest.model_validate(
        {
            "base": {"files": base},
            "head": {"files": {**base, "ink.py": "def grind(): return 2\n", **(head or {})}},
        }
    )


def run(**changes):
    request = snapshots(**changes)
    report = analyze(request)
    validate_report(request, report)
    edges = [e for e in report.edges if e.source == TEST and e.kind == "fixture"]
    return report, edges


def test_mark_reaches_changed_helper_via_registered_plugin():
    report, edges = run(
        files={"unrelated/conftest.py": "import pytest\n@pytest.fixture\ndef prepare_ink(): pass\n"}
    )
    (edge,) = edges
    assert (edge.target, edge.revision) == (FIXTURE, "both")
    for item in (edge.before[0], edge.after[0]):
        assert (item.location.path, item.location.line, item.location.end_line) == (TEST_PATH, 2, 2)
        assert item.target_location.path == PLUGIN
        assert item.target_location.line == 4
        assert CONF + ":1" in item.text and "palette.pytest" in item.text
    (rec,) = report.recommendations
    assert rec.evidence_path == [TEST, FIXTURE, TARGET]
    assert rec.evidence_edges[0] == edge.id
    assert (rec.reason, rec.path_revision) == ("Resolved fixture dependency", "both")


@pytest.mark.parametrize("before", [True, False])
def test_registration_proof_is_revision_specific(before):
    report, edges = run(
        files={CONF: REGISTER if before else ""}, head={CONF: "" if before else REGISTER}
    )
    (edge,) = edges
    assert edge.revision == ("before" if before else "after")
    (rec,) = [r for r in report.recommendations if r.symbol == TEST]
    assert rec.path_revision == edge.revision
    assert rec.evidence_path == [TEST, FIXTURE, TARGET]


def test_mark_alone_cannot_recover_an_unresolved_getter_read():
    setup = SETUP.replace("prepare_ink(request)", "prepare_ink(request, jar)").replace(
        "return grind()", "return jar.pigment"
    )
    report, edges = run(files={PLUGIN: setup})
    assert [e.target for e in edges] == [FIXTURE]
    assert TEST not in {r.symbol for r in report.recommendations}


@pytest.mark.parametrize(
    "overrides",
    [
        {CONF: "", "other/conftest.py": REGISTER},
        {CONF: "pytest_plugins = names()"},
        {CONF: REGISTER + "pytest_plugins.append('extra')"},
        {CONF: REGISTER + "pytest_plugins = ['another']"},
        {CONF: "pytest_plugins = ['palette.pytest', 'rival']", "rival.py": SETUP},
        {"checks/unit/conftest.py": "import pytest\n@pytest.fixture\ndef prepare_ink(): pass"},
        {TEST_PATH: MARK + "@pytest.fixture(name='prepare_ink')\ndef override(): pass"},
        {"checks/unit/conftest.py": "from palette.pytest import other as prepare_ink"},
        {"checks/unit/conftest.py": "def pytest_generate_tests(metafunc): pass"},
        {PLUGIN: SETUP + "prepare_ink = replacement"},
        {PLUGIN: SETUP.replace("import pytest", "import standin as pytest")},
        {PLUGIN: SETUP.replace("params=TINTS", "params=discover()")},
        {PLUGIN: SETUP.replace("@pytest.fixture", "TINTS.append('x')\n@pytest.fixture")},
        {TEST_PATH: MARK.replace("'prepare_ink'", "name")},
        {TEST_PATH: MARK.replace("import pytest", "import proxy as pytest")},
        {TEST_PATH: MARK + "pytest.mark.usefixtures = other"},
        {TEST_PATH: MARK + "test_swatch = other"},
        {
            TEST_PATH: MARK.replace(
                "def test_swatch():",
                "@pytest.mark.parametrize('prepare_ink', [2])\ndef test_swatch(prepare_ink):",
            )
        },
        {TEST_PATH: MARK + "pytestmark = some_mark"},
        {TEST_PATH: MARK.replace("def test_swatch", "@unknown\ndef test_swatch")},
        {"src/pytest.py": ""},
        {"pytest/__init__.py": ""},
        {"palette.py": ""},
        {"checks/unit/pytest.py": ""},
        {"checks/unit/conftest.py": "def broken("},
        {"checks/unit/conftest.py": "exec(configuration)"},
        {CONF: REGISTER + "def pytest_configure(config): pass"},
    ],
)
def test_unproved_or_overridden_bindings_have_no_plugin_edge(overrides):
    _, edges = run(files=overrides)
    assert not edges


def test_noncompeting_literal_parametrization_and_multiple_fixture_names():
    mark = (
        MARK.replace("'prepare_ink'", "'prepare_ink', 'local_setup'")
        .replace(
            "def test_swatch():",
            "@pytest.mark.parametrize('colour', COLOURS)\ndef test_swatch(colour):",
        )
        .replace("import pytest\n", "import pytest\nCOLOURS = ['red', 'blue']\n")
    )
    _, edges = run(files={TEST_PATH: mark + "@pytest.fixture\ndef local_setup(): pass"})
    assert [e.target for e in edges] == [FIXTURE]


def test_duplicate_project_module_layout_is_rejected():
    with pytest.raises(ValueError, match="Ambiguous module layout"):
        run(files={"palette/pytest.py": SETUP})


@pytest.mark.parametrize(
    "overrides",
    [
        {
            CONF: REGISTER + "from pytest import fixture as provide\n"
            "@provide(name='prepare_ink')\ndef local(): pass"
        },
        {CONF: REGISTER + "register_other_plugins()"},
        {
            TEST_PATH: MARK.replace(
                "import pytest", "import pytest\nmarker = pytest.mark\nmarker.usefixtures = other"
            )
        },
        {
            PLUGIN: SETUP
            + "from palette import pytest as provider\nprovider.prepare_ink = replacement"
        },
        {
            CONF: REGISTER + "from palette import pytest as provider\n"
            "setattr(provider, 'prepare_ink', replacement)"
        },
        {PLUGIN: SETUP + "pytest_plugins = ['rival']", "rival.py": SETUP},
        {
            PLUGIN: SETUP.replace("return grind()", "yield grind()\n    yield 2").replace(
                "def prepare_ink", "async def prepare_ink"
            )
        },
        {"palette/__init__.py": ""},
        {"src/palette/__init__.py": "__path__ = other_paths"},
        {"src/palette/__init__.py": "from . import pytest\npytest.prepare_ink = other"},
        {TEST_PATH: MARK + "test_swatch.__test__ = False"},
        {CONF: REGISTER + "def __getattr__(name): return computed(name)"},
        {CONF: REGISTER + "pytest_plugins: list = unknown"},
    ],
)
def test_namespace_or_registration_ambiguity_declines_edge(overrides):
    _, edges = run(files=overrides)
    assert not edges


@pytest.mark.parametrize(
    "overrides",
    [
        {"conftest.py": "# ancestor conftest\n"},
        {"checks/test_other.py": "pytest_plugins = ['competing']", "competing.py": SETUP},
        {
            CONF: REGISTER + "from helpers import renamed",
            "helpers.py": "import pytest\n@pytest.fixture(name='prepare_ink')\ndef renamed(): pass",
        },
        {CONF: REGISTER + "if enabled:\n    register_competitor()"},
        {
            TEST_PATH: MARK.replace(
                "import pytest", "import pytest\nimport sys\nsys.modules['palette.pytest'] = other"
            )
        },
    ],
)
def test_competing_registration_contexts_are_unresolved(overrides):
    _, edges = run(files=overrides)
    assert not edges


@pytest.mark.parametrize(
    "change",
    [
        "import pytest as other\nother.mark.usefixtures = replacement",
        "pytest_alias: object = pytest\npytest_alias.fixture = replacement",
        "from extension import register\n@register\ndef other_fixture(): pass",
        "from importlib import import_module\nnamespace = [import_module(dynamic_name)]",
        "import sys\nsys.path.insert(0, unknown_directory)",
    ],
)
def test_dynamic_namespace_changes_in_control_conftest_decline(change):
    _, edges = run(files={CONF: REGISTER + "import pytest\n" + change})
    assert not edges


@pytest.mark.parametrize("decorator", ["wrap", "dataclass"])
def test_opaque_class_decorator_can_install_a_nearer_fixture(decorator):
    overrides = (
        "import pytest\n"
        f"def {decorator}(cls):\n"
        "    @pytest.fixture(name='prepare_ink')\n"
        "    def replacement(): return 0\n"
        "    return replacement\n"
    )
    conftest = REGISTER + f"from overrides import {decorator}\n@{decorator}\nclass Setup: pass\n"
    report, edges = run(files={CONF: conftest, "overrides.py": overrides})
    assert not edges
    assert TEST not in {r.symbol for r in report.recommendations}
