"""These tests only parse source. The runner, generated files and plugin are inert."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "checks/test_lantern.py::test_spark"
TARGET = "lights.py::bulb"
PLUGIN = """import pytest as workshop

@workshop.fixture(name="signal")
def bulb():
    return 41
"""
NESTED = '''def test_spark(pytester):
    pytester.makepyfile("""
        def test_lamp(signal):
            assert signal
    """)
    pytester.runpytest("-p", "lights")
'''


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import horizon_driver

    return horizon_driver


def source(plugin=PLUGIN, test=NESTED, registration='pytest_plugins = ("pytester",)'):
    return AnalysisRequest.model_validate(
        {
            side: {
                "files": {
                    "lights.py": plugin.replace("41", number),
                    TEST.split("::")[0]: test,
                    "checks/conftest.py": registration,
                }
            }
            for side, number in (("base", "41"), ("head", "42"))
        }
    )


def test_explicit_launch(api):
    pair = source()
    assert api.applicable(pair, TARGET)
    row = api.prove(pair, TEST, TARGET)
    assert row["assumptions"] == ["pytest-nested-v1"]
    assert row["kind"] == "driver" and row["action"] == "add"
    api.verify(pair, TEST, TARGET, row)
    for side in ("before", "after"):
        steps = row[side]["steps"]
        assert steps[0]["symbol"] == TEST
        assert steps[-1]["site"] == row[side]["expression"] == [5, 11, 5, 13]
        phases = [s["phase"] for s in steps]
        assert phases.index("invocation") < phases.index("activation") < phases.index("fixture")
        assert any("test_spark.py" in s["detail"] for s in steps)
        assert all(s["symbol"] != "test_spark.py::test_lamp" for s in steps)


@pytest.mark.parametrize(
    "request_kind",
    ["explicit", "autouse", "marker", "depends", "generated-conftest", "ordinary"],
)
def test_selection_order(api, request_kind):
    plugin = PLUGIN
    test = NESTED
    conf = "pytest_plugins = 'pytester'"
    if request_kind == "ordinary":
        test = "def test_spark(signal): pass"
        conf = "pytest_plugins = 'lights'"
    if request_kind == "generated-conftest":
        test = test.replace('"-p", "lights"', "").replace(
            "    pytester.makepyfile",
            """    pytester.makeconftest("pytest_plugins = 'lights'")
    pytester.makepyfile""",
        )
    if request_kind == "autouse":
        plugin = plugin.replace("name=", "autouse=True, name=")
        test = test.replace("(signal)", "()")
    if request_kind == "marker":
        test = test.replace(
            "def test_lamp(signal)",
            """import pytest
        @pytest.mark.usefixtures('signal')
        def test_lamp()""",
        )
    if request_kind == "depends":
        plugin += "\n@workshop.fixture\ndef beam(signal): return signal\n"
        test = test.replace("(signal)", "(beam)")
    pair = source(plugin, test, conf)
    row = api.prove(pair, TEST, TARGET)
    assert row is not None
    api.verify(pair, TEST, TARGET, row)


@pytest.mark.parametrize(
    "old,new",
    [
        ('"-p", "lights"', ""),
        ('"-p", "lights"', '"-p", "no:lights"'),
        ('"-p", "lights"', '"-p", "lights", "--collect-only"'),
        ('"-p", "lights"', '"-p", "lights", "--help"'),
        ('"-p", "lights"', '"-p", "lights", "-k", "missing"'),
        ('"-p", "lights"', "*argv"),
        ("test_lamp(signal)", "test_lamp()"),
        ("test_lamp(signal)", "test_lamp(other, signal)"),
        ("test_lamp(signal)", "test_lamp(signal=None)"),
        ("test_lamp(signal)", "check_lamp(signal)"),
        ("def test_lamp", "async def test_lamp"),
        ("def test_lamp", "import pytest\n        @pytest.mark.skip\n        def test_lamp"),
        ("def test_lamp", "raise RuntimeError\n        def test_lamp"),
        ("pytester.makepyfile", "pytester = object()\n    pytester.makepyfile"),
        ("pytester.runpytest", "return\n    pytester.runpytest"),
        ("pytester.runpytest", "lambda: pytester.runpytest"),
        ("pytester.runpytest", "pytester.runpytest_subprocess"),
        ("pytester.runpytest", "pytester.makeconftest(read())\n    pytester.runpytest"),
        ("pytester.runpytest", "pytester.makeini('[pytest]')\n    pytester.runpytest"),
        ("pytester.runpytest", "pytester.makepyfile('x=1')\n    pytester.runpytest"),
        ("assert signal", "assert signal\n            " + "#" * 9000),
    ],
)
def test_missing_invocation_or_ambiguous_nested_delivery(api, old, new):
    pair = source()
    pair.head.files[TEST.split("::")[0]] = NESTED.replace(old, new)
    assert api.prove(pair, TEST, TARGET) is None


@pytest.mark.parametrize(
    "test",
    [
        NESTED.replace(
            "    pytester.makepyfile",
            """    pytester.makefile(".py", bomb_test="raise RuntimeError")
    pytester.makepyfile""",
        ),
        NESTED.replace("def test_lamp", "# coding: unknown_codec\n        def test_lamp"),
        NESTED.replace(
            "assert signal",
            """assert signal
        import pytest
        @pytest.mark.parametrize('x', '1')
        def test_bad(y): pass""",
        ),
        NESTED.replace("assert signal", "assert signal\n            from missing import *"),
        NESTED.replace("assert signal", "assert signal\n            [v := 1 for v in []]"),
        NESTED.replace(
            "def test_lamp", "def testearlier(): raise SystemExit\n        def test_lamp"
        ),
        "# coding: bogus\n" + NESTED,
        NESTED + "\ntype NewType = int",
        NESTED + "\ndef helper():\n    from unknown import *",
    ],
)
def test_collection_prerequisites(api, test):
    pair = source(test=test)
    assert api.prove(pair, TEST, TARGET) is None


@pytest.mark.parametrize(
    "plugin",
    [
        PLUGIN + "from typing import Union\ndef helper(v: Union[()]): pass",
        PLUGIN + "\ndef helper():\n    from unknown import *",
        PLUGIN + "\ndef helper():\n    [v := 1 for v in []]",
        PLUGIN + "\ndef helper():\n    type Later = int",
        PLUGIN + "\n# invalid on 3.11\ndef helper():\n    f'{'x'}'",
        PLUGIN
        + """
def pytest_addoption(parser):
    group = parser.getgroup("custom")
    group.addoption("--help", action="store", dest="custom", default="x")
def pytest_configure(config):
    config.addinivalue_line("markers", "custom")
""",
    ],
)
def test_plugin_startup_prerequisites(api, plugin):
    assert api.prove(source(plugin=plugin), TEST, TARGET) is None


def test_builtin_skip_prevents_fixture_setup(api):
    plugin = (
        PLUGIN
        + """
def pytest_configure(config):
    config.addinivalue_line("markers", "skip(reason)")
def pytest_collection_modifyitems(items):
    for item in items:
        if item.get_closest_marker("skip"):
            item.fixturenames.insert(0, "signal")
"""
    )
    test = NESTED.replace(
        "def test_lamp(signal)",
        "import pytest\n        @pytest.mark.skip('disabled')\n        def test_lamp()",
    )
    assert api.prove(source(plugin, test), TEST, TARGET) is None


def test_generated_file_cannot_reuse_outer_module(api):
    pair = source(test=NESTED.replace("test_spark", "test_lantern"))
    sid = TEST.replace("test_spark", "test_lantern")
    assert api.prove(pair, sid, TARGET) is None


def test_module_can_mask_plugin_namespace(api):
    pair = source(test=NESTED.replace('"lights"', '"lamps.lights"'))
    target = "lamps/" + TARGET
    for version in (pair.base, pair.head):
        version.files["lamps/lights.py"] = version.files.pop("lights.py")
    row = api.prove(pair, TEST, target)
    assert row
    api.verify(pair, TEST, target, row)
    pair.head.files["lamps.py"] = "colour = 'green'"
    assert api.prove(pair, TEST, target) is None
    with pytest.raises(ValueError):
        api.verify(pair, TEST, target, row)


def test_check_same_line_storage_before_invocation(api):
    test = (
        "def test_spark(pytester):\n"
        "    pytester.makepyfile('def test_lamp(signal): pass'); pytester.runpytest('-p', 'lights')"
    )
    pair = source(test=test)
    row = api.prove(pair, TEST, TARGET)
    assert row
    api.verify(pair, TEST, TARGET, row)


@pytest.mark.parametrize(
    "plugin",
    [
        PLUGIN + "@workshop.fixture(name='signal')\ndef other(): return 7",
        PLUGIN + "def pytest_runtest_setup(item): raise SystemExit",
        PLUGIN.replace("bulb()", "bulb(signal)"),
        PLUGIN.replace("bulb()", "bulb(other)"),
        PLUGIN.replace("return 41", "if False: return 41"),
        PLUGIN.replace("return 41", "yield 1\n    return 41"),
        PLUGIN.replace("return 41", "raise RuntimeError\n    return 41"),
        PLUGIN.replace("@workshop", "workshop = other\n@workshop"),
        PLUGIN.replace("@workshop", "@unknown\n@workshop"),
    ],
)
def test_one_sided_provider_conflicts(api, plugin):
    pair = source()
    pair.base.files["lights.py"] = plugin
    assert api.prove(pair, TEST, TARGET) is None


def test_relocation_determinism_and_metadata_corruption(api):
    pair = source()
    proof = api.prove(pair, TEST, TARGET)
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(reversed(snapshot.files.items()))
    assert proof == api.prove(pair, TEST, TARGET)
    for field, value in (("phase", "guard"), ("symbol", TARGET), ("detail", "Autoload enabled")):
        bad = deepcopy(proof)
        bad["after"]["steps"][1][field] = value
        with pytest.raises(ValueError):
            api.verify(pair, TEST, TARGET, bad)
    for key, value in (("assumptions", []), ("kind", "source"), ("action", "exclude")):
        with pytest.raises(ValueError):
            api.verify(pair, TEST, TARGET, proof | {key: value})
    bad = deepcopy(proof)
    bad["before"]["steps"].pop(2)
    with pytest.raises(ValueError):
        api.verify(pair, TEST, TARGET, bad)
    pair.head.files["checks/conftest.py"] = "pytest_plugins = load()"
    with pytest.raises(ValueError):
        api.verify(pair, TEST, TARGET, proof)


def capture(suffix):
    raw = json.loads((ROOT / f"datasets/atlas-v1/screen/atlas_{suffix}.json").read_bytes())
    return (
        AnalysisRequest.model_validate(raw["inputs"]),
        dict(extra=raw["review_data"], revisions=raw["revisions"]),
        raw["discovery"]["head"]["discovered_ids"],
    )


@pytest.mark.parametrize(
    "suffix,target,picks,lines",
    [
        (
            "freezer",
            "pytest_freezer.py::freezer",
            (
                "test_freezer_move_to_method",
                "test_mark_decorator",
                "test_frozen_by_default_with_fixture",
                "test_tick_method",
            ),
            (18, 15),
        ),
        (
            "template",
            "pytest_copie/plugin.py::Copie.copy",
            (
                "test_copie_custom_project",
                "test_template",
                "test_template_with_extra_answers",
                "test_copie_copy",
                "test_copie_copy_with_extra",
                "test_copie_with_template_kwarg",
                "test_copie_fixture_removes_directories",
                "test_copie_fixture_keeps_directories",
                "test_copie_result_context",
            ),
            (83, 83),
        ),
        ("loaders", "pytest_testconfig.py::load_yaml", ("test_tc_file_from_yaml",), (79, 79)),
        ("loaders", "pytest_testconfig.py::load_json", ("test_tc_file_from_json",), (117, 119)),
        ("loaders", "pytest_testconfig.py::load_python", ("test_tc_file_from_python",), (109, 110)),
    ],
)
def test_captured_driver_routes(api, suffix, target, picks, lines):
    pair, kwargs, tests = capture(suffix)
    assert api.applicable(pair, target)
    for sid in tests:
        row = api.prove(pair, sid, target, **kwargs)
        if sid.split("::")[-1] not in picks:
            assert row is None, sid
            continue
        assert row, sid
        assert row["assumptions"] == ["pytest-installed-v1"]
        assert tuple(row[side]["expression"][0] for side in ("before", "after")) == lines
        api.verify(pair, sid, target, row, **kwargs)


@pytest.mark.parametrize(
    "topic",
    [
        "missing",
        "rebinding",
        "alias",
        "override",
        "blocked",
        "header",
        "global",
        "extra",
        "skip",
        "competing",
        "dynamic",
        "generator",
        "start",
        "shadow",
        "deferred",
    ],
)
def test_generated_registration_matrix(api, topic):
    pair = source()
    current = pair.head.files
    nested = TEST.split("::")[0]
    if topic == "missing":
        current[nested] = NESTED.replace(
            "def test_lamp", "from lights import missing\n        def test_lamp"
        )
    elif topic == "rebinding":
        current[nested] = "import os\n" + NESTED.replace(
            "    pytester.make", "    pytester = os.getcwd()\n    pytester.make"
        )
    elif topic == "alias":
        current["lights.py"] = PLUGIN.replace(
            "import pytest as workshop", "import pytest.fixture as workshop"
        )
    elif topic == "override":
        current["checks/conftest.py"] += (
            "\nimport pytest\n@pytest.fixture\ndef pytester(): return 2"
        )
    elif topic == "blocked":
        current["lights.py"] = PLUGIN + "\n__builtins__ = None"
    elif topic == "header":
        current["lights.py"] = PLUGIN + "\ndef helper(unused: Nope): pass"
    elif topic == "global":
        current["lights.py"] = PLUGIN + "\ndef helper(x):\n    global x"
    elif topic == "extra":
        current[nested] = NESTED.replace(
            "    pytester.make",
            """    pytester.makefile(".ini", pytest="[pytest]")
    pytester.make""",
        )
    elif topic == "skip":
        current[nested] = NESTED.replace(
            "def test_lamp",
            "import pytest\n        @pytest.mark.skipif(True)\n        def test_lamp",
        )
    elif topic == "competing":
        current[nested] = NESTED.replace(
            "    pytester.make",
            """    pytester.makefile(".py", lights="raise RuntimeError")
    pytester.make""",
        )
    elif topic == "dynamic":
        current["lights.py"] = (
            PLUGIN + "\nimport os\nif 'PYTEST_VERSION' in os.environ:\n    bulb = None"
        )
    elif topic == "generator":
        current["lights.py"] = PLUGIN + "\ndef pytest_configure(config):\n    yield"
    elif topic == "start":
        current["lights.py"] = PLUGIN + "\ndef helper():\n    break"
    elif topic == "shadow":
        current["lights.py"] = PLUGIN + "\ndef pytest_custom(): pass"
    elif topic == "deferred":
        current["lights.py"] = PLUGIN.replace("return 41", "return (lambda: 41)")
    current["lights.py"] = current["lights.py"].replace("41", "42")
    assert api.prove(pair, TEST, TARGET) is None


@pytest.mark.parametrize(
    "field", ["extra", "commit", "mode", "truncated", "blob", "license", "source", "parent"]
)
def test_pinned_identity_required(api, field):
    pair, kwargs, tests = capture("template")
    sid = next(s for s in tests if s.endswith("::test_template"))
    target = "pytest_copie/plugin.py::Copie.copy"
    row = api.prove(pair, sid, target, **kwargs)
    assert row
    revision = kwargs["revisions"]["head"]
    entries = revision["receipt"]["tree"]["tree"]
    ordinary = next(e for e in entries if e["path"] == "demo_template/copier.yaml")
    if field == "extra":
        kwargs["extra"]["head"]["demo_template/copier.yaml"] = ""
    if field == "commit":
        revision["raw_commit_base64"] = ""
    if field == "mode":
        ordinary["mode"] = "120000"
    if field == "truncated":
        revision["receipt"]["tree"]["truncated"] = True
    if field == "blob":
        ordinary["sha"] = "0" * 40
    if field == "license":
        revision["receipt"]["license"]["spdx"] = "unreviewed"
    if field == "source":
        pair.head.files["pytest_copie/plugin.py"] += "\n"
    if field == "parent":
        revision["receipt"]["commit"]["parents"] = []
    assert api.prove(pair, sid, target, **kwargs) is None
    with pytest.raises(ValueError):
        api.verify(pair, sid, target, row, **kwargs)


def test_renaming_and_generated_controls(api):
    for i in range(8):
        label = f"beam_{i}"
        source_path = f"instruments/suite_{i}/test_check.py"
        test_id = source_path + "::test_spark"
        pair = source(plugin=PLUGIN.replace("signal", label), test=NESTED.replace("signal", label))
        for snapshot in (pair.base, pair.head):
            files = snapshot.files
            files["instruments/conftest.py"] = files.pop("checks/conftest.py")
            files[source_path] = "# unrelated\n" + files.pop(TEST.split("::")[0])
            files["other.py"] = "def unused(): return False"
        row = api.prove(pair, test_id, TARGET)
        assert row
        api.verify(pair, test_id, TARGET, row)
        pair.base.files[source_path] = pair.base.files[source_path].replace(label, "absent")
        assert api.prove(pair, test_id, TARGET) is None


@pytest.mark.parametrize(
    ("case", "test", "path", "target", "before", "after"),
    [
        (
            "template",
            "test_template",
            "pytest_copie/plugin.py",
            "pytest_copie/plugin.py::Copie.copy",
            "return Result(project_dir=",
            "yield 42\n            return Result(project_dir=",
        ),
        (
            "template",
            "test_copie_copy",
            "tests/conftest.py",
            "pytest_copie/plugin.py::Copie.copy",
            '"_subdirectory": "project"',
            '"disabled": "project"',
        ),
        (
            "template",
            "test_copie_custom_project",
            "demo_template/tests/test_custom_template_fixture.py",
            "pytest_copie/plugin.py::Copie.copy",
            'tmp_path / "copier-template"',
            'tmp_path / "copie"',
        ),
        (
            "template",
            "test_template",
            "pytest_copie/plugin.py",
            "pytest_copie/plugin.py::Copie.copy",
            'tmp_path_factory.mktemp("user_dir")',
            'tmp_path_factory.mktemp("../outside")',
        ),
        (
            "loaders",
            "test_tc_file_from_yaml",
            "pytest_testconfig.py",
            "pytest_testconfig.py::load_yaml",
            "    try:\n        import yaml\n    except (ImportError):\n"
            "        raise Exception('unable to import YAML package. Can not continue.')\n",
            "",
        ),
        (
            "loaders",
            "test_tc_file_from_yaml",
            "pytest_testconfig.py",
            "pytest_testconfig.py::load_yaml",
            "overrides = tolist",
            "raise RuntimeError\n    overrides = tolist",
        ),
        (
            "loaders",
            "test_tc_file_from_json",
            "tests/test_testconfig.py",
            "pytest_testconfig.py::load_json",
            "--tc-format=json",
            "--tc-format=ini",
        ),
        (
            "loaders",
            "test_tc_file_from_python",
            "pytest_testconfig.py",
            "pytest_testconfig.py::load_python",
            "def load_python(py_file, encoding):",
            "def load_python(py_file, encoding):\n    yield",
        ),
        (
            "freezer",
            "test_mark_decorator",
            "pytest_freezer.py",
            "pytest_freezer.py::freezer",
            'insert(0, "freezer")',
            'insert(0, "other")',
        ),
        (
            "freezer",
            "test_tick_method",
            "tests/test_plugin.py",
            "pytest_freezer.py::freezer",
            "test_tick_method(freezer)",
            "test_tick_method()",
        ),
    ],
)
def test_execution_prefixes_without_relying_on_git_tampering(
    api,
    case,
    test,
    path,
    target,
    before,
    after,
):
    # Only for unit testing the grammar after authentication. No altered input
    # here can become a certificate because the Git-level verifier would veto it.
    from scripts.atlas_core import Context
    from scripts.horizon_driver_delivery import fixture_site, receiver_site
    from scripts.horizon_driver_hooks import configure, requests
    from scripts.horizon_driver_runner import launch
    from scripts.scope_companion import Blocked

    pair, kwargs, tests = capture(case)
    sid = next(s for s in tests if s.endswith("::" + test))

    def inspect():
        run = launch(Context(pair, **kwargs).base, sid, target)
        opts, opened = configure(run)
        if opened:
            return opened
        roots, mark = requests(run, opts)
        if case == "template":
            return receiver_site(run, roots, opts)
        return fixture_site(run, roots[0], opts, mark)

    assert inspect()
    assert before in pair.base.files[path]
    pair.base.files[path] = pair.base.files[path].replace(before, after)
    with pytest.raises((Blocked, KeyError, IndexError)):
        inspect()
