"""The offline runner gate proves path eligibility only, never fixture delivery."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

SID = "checks/radio/test_receiver.py::test_signal"
INCLUDE = {"pytest.ini": "[pytest]\nnorecursedirs = .git .tox tmp*\n"}


@pytest.fixture
def policy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.safeconfig_policy import check

    return check


def runner(policy, head, *, base=None, sid=SID, more=None, **scenario):
    files = {sid.split("::")[0]: "def test_signal(tuner): tuner()\n", **(more or {})}
    pair = AnalysisRequest.model_validate({"base": {"files": files}, "head": {"files": files}})
    example = {"base": INCLUDE if base is None else base, "head": head}
    return json.loads(json.dumps(policy(pair, example, sid, **scenario)))


def test_conditional_runner_gate_identifies_config_and_active_lines(policy):
    old = {"setup.cfg": "[metadata]\nname = radio\n"}
    new = {
        "setup.cfg": "[tool:pytest]\naddopts=\n    --tb native\n    -r sfxX\n",
        "pyproject.toml": "[tool.black]\nline-length = 88\n",
        "tox.ini": "[tox]\nenvlist=py37\n",
    }
    gate = runner(policy, new, base=old)
    assert gate["allowed"] and gate["assumptions"]
    assert gate["base"]["path"] is None
    assert gate["head"]["path"] == "setup.cfg"
    assert gate["head"]["options"]["addopts"] == {
        "kind": "reporting",
        "lines": [2, 4],
        "value": ["--tb", "native", "-r", "sfxX"],
    }
    assert gate["contract"]["pytest"] == "7.4.4"
    assert "fixture" in gate["reason"]  # This example deliberately has no matching fixture.


def test_logging_classified_separately_from_activation(policy):
    gate = runner(
        policy,
        {"setup.cfg": "[tool:pytest]\naddopts=--verbose\nlog_cli=True\nlog_cli_level=DEBUG\n"},
    )
    assert gate["allowed"]
    assert gate["head"]["options"]["log_cli_level"]["kind"] == "logging"
    assert gate["head"]["options"]["addopts"]["kind"] == "reporting"


def test_norecursedirs_each_directory_each_revision(policy):
    gate = runner(policy, {**INCLUDE, "tox.ini": "[testenv]\ncommands = pytest\n"})
    assert gate["allowed"]
    for side in ("base", "head"):
        assert gate[side]["directories"] == ["checks", "checks/radio"]
        assert gate[side]["options"]["norecursedirs"]["kind"] == "collection"
    excluded = {"pytest.ini": "[pytest]\nnorecursedirs = ra*\n"}
    for before, after in ((excluded, INCLUDE), (INCLUDE, excluded)):
        failed = runner(policy, after, base=before)
        assert not failed["allowed"]
        assert "checks/radio" in failed["reason"]
    assert not runner(policy, INCLUDE, sid="tmpv/a/test_t.py::test_signal")["allowed"]


@pytest.mark.parametrize(
    "config",
    [
        {"pytest.ini": "[pytest]\naddopts=--verbose --ignore=checks"},
        {"pytest.ini": "[pytest]\naddopts=-p fixtures"},
        {"pytest.ini": "[pytest]\naddopts=--import-mode=importlib"},
        {"pytest.ini": "[pytest]\naddopts=--verbose\n    -k music"},
        {"pytest.ini": "[pytest]\naddopts=--verbose\naddopts=-x"},
        {"pytest.ini": "[pytest]\naddopts:\n    --verbose \n    -p foo"},
        {"pytest.ini": "[pytest]\nnorecursedirs = */radio"},
        {"pytest.ini": "[pytest]\nnorecursedirs = ?adio"},
        {"pytest.ini": "[pytest]\nusefixtures = silent"},
        {"pytest.ini": "[pytest]\npython_files = foo.py"},
        {"pytest.ini": "[pytest]\nlog_cli = maybe"},
        {"pytest.ini": "[pytest]\nunknown = true"},
        {"setup.cfg": "[pytest]\naddopts=--verbose"},
        {"setup.cfg": "[tool:pytest]\naddopts=--verbose", **INCLUDE},
        {"pyproject.toml": "[tool.pytest.ini_options]\naddopts='--verbose'", **INCLUDE},
        {"pyproject.toml": "[project.entry-points.pytest11]\nradio='radio'", **INCLUDE},
        {"tox.ini": "[pytest]\n", **INCLUDE},
        {"checks/pytest.ini": "[pytest]\n", **INCLUDE},
        {"setup.cfg": "[tool:pytest]\n#" + "x" * 16384},
        {"setup.cfg": "[tool:pytest]\naddopts=--verbose\x00"},
        {"setup.cfg": "[tool:pytest]\naddopts=--verbose\r-k signal"},
    ],
)
def test_unknown_active_or_competing_config_is_not_skipped(policy, config):
    assert not runner(policy, config)["allowed"]
    assert not runner(policy, INCLUDE, base=config)["allowed"]


@pytest.mark.parametrize(
    "code",
    [
        "pytest_plugins = plugins()",
        "def pytest_collection_modifyitems(items): items.clear()",
        "collect_ignore = ['radio']",
        "import os\nos.environ['PYTEST_ADDOPTS'] = '--ignore=checks'",
        "from hooks import *",
    ],
)
def test_hooks_dynamic_plugins_or_unverified_conftest(policy, code):
    assert not runner(policy, INCLUDE, more={"checks/conftest.py": code})["allowed"]


@pytest.mark.parametrize(
    "scenario",
    [
        {"environ": {"PYTEST_ADDOPTS": "-k other"}},
        {"environ": {"PYTEST_PLUGINS": "radio"}},
        {"environ": {"PYTHONPATH": "extra"}},
        {"argv": ["-c", "x.ini"]},
        {"argv": ["--noconftest"]},
    ],
)
def test_explicit_invocation_must_match_scenario(policy, scenario):
    assert not runner(policy, INCLUDE, **scenario)["allowed"]


@pytest.mark.parametrize(
    ("project", "test"),
    [
        ("fields", "test_serializers.py::TestModelSerializer.test_happy_path"),
        ("feed", "test_download.py::TestDownload.test_download_from_query"),
        (
            "collector",
            "test_collectors.py::TestElasticSearchCollector.test_elasitcsearch_collector_is_an_http_client_instance",
        ),
    ],
)
def test_real_config_barriers_are_eligible_under_named_scenario(policy, project, test):
    root = Path(__file__).resolve().parents[1] / "datasets/lifecycle-flow-v1/screen"
    raw = json.loads((root / f"life_{project}.json").read_text())
    pair = AnalysisRequest.model_validate(raw["inputs"])
    sid = "tests/" + test

    def inspect():
        return policy(pair, raw["review_data"], sid, revisions=raw["revisions"])

    assert inspect()["allowed"]
    tree = raw["revisions"]["base"]["receipt"]["tree"]
    original = tree["sha"]
    tree["sha"] = "1" * 40
    assert not inspect()["allowed"]
    tree["sha"] = original
    tree["truncated"] = True
    assert not inspect()["allowed"]
    tree["truncated"] = False
    tree["tree"].append(dict(tree["tree"][0], path=".pytest.ini"))
    assert not inspect()["allowed"]
    tree["tree"].pop()
    raw["review_data"]["head"][inspect()["head"]["path"]] += "# drift"
    assert not inspect()["allowed"]


@pytest.mark.parametrize(
    "source",
    [
        "pytest_plugins = choose()",
        "def pytest_runtest_setup(item): raise AssertionError",
        "from plugin import modify as pytest_collection_modifyitems",
        "class P: pass\nP.pytest_plugins = f()",
    ],
)
def test_test_module_hooks_fail_closed(policy, source):
    assert not runner(policy, INCLUDE, more={SID.split("::")[0]: source})["allowed"]


def test_contract_must_be_authentic(policy, tmp_path, monkeypatch):
    from scripts import safeconfig_policy

    bad = tmp_path / "contract.json"
    monkeypatch.setattr(safeconfig_policy, "CONTRACT", bad)
    assert not runner(policy, INCLUDE)["allowed"]
    bad.write_text('{"name":"pytest-root-v1","assumptions":[]}')
    assert not runner(policy, INCLUDE)["allowed"]


def test_root_precedence_empty_ini_and_replaced_default_patterns(policy):
    # Even an empty pytest.ini wins over lower-priority files. Decline conflicts.
    assert not runner(policy, {"pytest.ini": "", "tox.ini": "[pytest]\n"})["allowed"]
    selected = runner(policy, {".pytest.ini": "", "tox.ini": "[pytest]\naddopts=--verbose"})
    assert selected["allowed"] and selected["head"]["path"] == "tox.ini"
    path = "build/test_relay.py::test_signal"
    assert runner(policy, INCLUDE, sid=path)["allowed"]
    assert not runner(policy, {"pytest.ini": ""}, sid=path)["allowed"]
    assert not runner(policy, INCLUDE, sid="__pycache__/test_relay.py::test_signal")["allowed"]
    assert not runner(policy, INCLUDE, sid="checks/check_relay.py::test_signal")["allowed"]


@pytest.mark.parametrize(
    "code",
    [
        "globals()['pytest' + '_plugins'] = choose()",
        "import sys\nsetattr(sys.modules[__name__], hook_name(), hook)",
        "from extras import *",
        "import pytest\npytest.main(extra())",
    ],
)
def test_dynamic_registration_and_nested_drivers_are_out_of_scope(policy, code):
    assert not runner(policy, INCLUDE, more={"checks/test_dispatch.py": code})["allowed"]


def test_configuration_gate_requires_both_paths_and_inventory_limits(policy):
    base = {SID.split("::")[0]: "def test_signal(): pass"}
    head = {"checks/test_shift.py": base[SID.split("::")[0]]}
    pair = AnalysisRequest.model_validate({"base": {"files": base}, "head": {"files": head}})
    gate = policy(pair, {"base": INCLUDE, "head": INCLUDE}, SID)
    assert not gate["allowed"] and gate["base"]["allowed"] and not gate["head"]["allowed"]
    # Each assignment contributes Assign, Name, Store and Constant.
    limit = runner(policy, INCLUDE, more={"a.py": "v = 0\n" * 7600})
    assert not limit["allowed"] and "node limit" in limit["reason"]


@pytest.mark.parametrize(
    "source",
    [
        "import mock\nmock.Mock = None",
        "from suite import Driver\nclass Override:\n Driver.start = disabled",
        "import registry\nregistry.handlers['start'] = disabled",
        "import mock\ndel mock.Mock",
        "raise ImportError",
        "import sys\nsys.exit(2)",
        "from pytest import skip\nskip('offline', allow_module_level=True)",
        "def setup_module():\n raise RuntimeError",
        "class TestEarlier:\n @classmethod\n def setUpClass(cls):\n  raise LookupError",
        "class TestEarlier:\n def setUp(self):\n  import mock\n  mock.Mock = None",
    ],
)
@pytest.mark.parametrize("path", ["checks/test_earlier.py", "checks/__init__.py"])
def test_collection_or_setup_may_prevent_ordinary_delivery(policy, path, source):
    gate = runner(policy, INCLUDE, more={path: source})
    assert not gate["allowed"]
    assert path in gate["reason"]


def test_ordinary_test_body_failure_does_not_block_collection(policy):
    other = "def test_elsewhere():\n raise RuntimeError"
    assert runner(policy, INCLUDE, more={"checks/test_other.py": other})["allowed"]
