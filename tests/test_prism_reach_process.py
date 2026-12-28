"""Source-only process handoffs. No upstream call is performed even in tests."""

import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import prism_process, prism_process_check, prism_reach, prism_reach_check

    return prism_process, prism_process_check, prism_reach, prism_reach_check


def project(which):
    number, target = {
        "script": ("034", "rustimport/__main__.py::_run_from_commandline"),
        "console": ("297", "pytest_bisect_tests/pytest_runner.py::PytestRunner.collect_tests"),
    }[which]
    data = json.loads((ROOT / f"datasets/horizon-v1/screen/horizon_{number}.json").read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    meta = dict(extra=data["review_data"], revisions=data["revisions"])
    old = SimpleNamespace(
        veto=(), changes=[dict(symbol=target, path=target.split("::")[0], status="modified")]
    )
    return pair, meta, old, data["discovery"]["head"]["discovered_ids"]


@pytest.mark.parametrize("kind,total", [("script", 4), ("console", 2)])
def test_first_registered_cli_operation_requires_a_verified_launch(modules, kind, total):
    _, _, api, audit = modules
    pair, meta, prior, tests = project(kind)
    rows = api.infer(pair, prior, tests, set(), **meta)
    assert len(rows) == total
    for sid, row in rows.items():
        assert row["kind"] == kind and row["assumptions"]
        audit.verify(pair, prior, sid, row, **meta)
        wrong = copy.deepcopy(row)
        wrong["after"]["steps"][2]["detail"] = "unverified executable"
        with pytest.raises(ValueError):
            audit.verify(pair, prior, sid, wrong, **meta)
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert rows == api.infer(pair, prior, tests, set(), cold=True, **meta)
    meta["revisions"]["base"] = None
    assert not api.infer(pair, prior, tests, set(), **meta)
    with pytest.raises(ValueError):
        audit.verify(pair, prior, sid, row, **meta)


@pytest.mark.parametrize(
    "kind,path,token,bad",
    [
        ("script", "tests/test_cli.py", "sys.executable", "'python'"),
        ("script", "tests/test_cli.py", "rustimport/__main__.py", "../rustimport/__main__.py"),
        ("script", "tests/test_cli.py", "@staticmethod", "@classmethod"),
        ("script", "tests/test_cli.py", "CLITestCase.POPEN_BASE", "other"),
        ("script", "tests/test_cli.py", "cwd=cwd", "shell=True"),
        ("script", "tests/test_cli.py", "self.__run(", "self.other("),
        ("script", "tests/test_cli.py", "import os", "import os\nPopen=unknown"),
        ("script", "tests/test_cli.py", "import os", "import os\nstaticmethod = decorate"),
        (
            "script",
            "tests/test_cli.py",
            "def __run",
            "def _CLITestCase__run(): pass\n    def __run",
        ),
        (
            "script",
            "tests/test_cli.py",
            "def test_crate(self):",
            "def test_crate(self):\n        raise KeyError",
        ),
        ("script", "tests/test_cli.py", "crate_name = 'crate_a'", "crate_name = callback()"),
        ("script", "rustimport/__main__.py", "_run_from_commandline(sys.argv)", "exit()"),
        (
            "script",
            "rustimport/__main__.py",
            "parser = argparse.",
            "raise ValueError\n    parser = argparse.",
        ),
        ("script", "rustimport/__main__.py", '"--quiet"', '"--verbose"'),
        ("console", "tests/integration_test.py", "return request.param", "return _inpytest_caller"),
        (
            "console",
            "tests/integration_test.py",
            "params=[_standalone_caller, _inpytest_caller]",
            "params=[_inpytest_caller]",
        ),
        (
            "console",
            "tests/integration_test.py",
            "out, code = plugin_caller(",
            "out, code = helper(",
        ),
        (
            "console",
            "tests/integration_test.py",
            'args = ["pytest-bisect-tests"',
            'args = ["other"',
        ),
        (
            "console",
            "tests/integration_test.py",
            'args = ["pytest-bisect-tests"',
            'raise ValueError\n    args = ["pytest-bisect-tests"',
        ),
        ("console", "tests/integration_test.py", "--failing-test", "--unknown"),
        ("console", "tests/integration_test.py", "stdout=subprocess.PIPE", "shell=True"),
        (
            "console",
            "tests/integration_test.py",
            'HERE.parent / "integration_data"',
            'HERE.parent / "unknown"',
        ),
        (
            "console",
            "pytest_bisect_tests/cli.py",
            "test_names=pytest_runner.collect_tests()",
            "test_names=[]",
        ),
        (
            "console",
            "pytest_bisect_tests/cli.py",
            "pytest_runner = PytestRunner(",
            "pytest_runner = Other(",
        ),
        (
            "console",
            "pytest_bisect_tests/cli.py",
            "args = parser.parse_args()",
            "return\n    args = parser.parse_args()",
        ),
        ("console", "pytest_bisect_tests/pytest_runner.py", "os.pipe()", "unknown()"),
        (
            "console",
            "pytest_bisect_tests/pytest_runner.py",
            "os.set_inheritable(w, True)",
            "return []",
        ),
        (
            "console",
            "pytest_bisect_tests/pytest_runner.py",
            "self.__run_options =",
            "raise KeyError\n        self.__run_options =",
        ),
        (
            "console",
            "pyproject.toml",
            "pytest_bisect_tests.cli:main",
            "pytest_bisect_tests.cli:other",
        ),
    ],
)
def test_reject_mutations_even_with_runner_check_isolated(modules, kind, path, token, bad):
    api, check, _, _ = modules
    pair, meta, old, tests = project(kind)
    sid = next(s for s in tests if s.endswith(("test_crate", "test_should_detect_faulty_test")))
    target = old.changes[0]["symbol"]
    files = pair.head.files
    extra = meta["extra"]["head"]
    original = api.side(files, extra, sid, target, kind)
    check.side(files, extra, sid, target, kind, original)
    data = files if path.endswith(".py") else extra
    assert token in data[path]
    data[path] = data[path].replace(token, bad)
    assert not api.side(files, extra, sid, target, kind)
    with pytest.raises(ValueError):
        check.side(files, extra, sid, target, kind, original)


@pytest.mark.parametrize(
    "kind,marker,replace",
    [
        ("console", "request: SubRequest", "tmp_path: SubRequest"),
        ("script", "    @staticmethod", "    def run(self): pass\n    @staticmethod"),
        ("console", "return request.param", "return tmp_path.param"),
        (
            "console",
            "params=[_standalone_caller, _inpytest_caller]",
            "params=[_standalone_caller, missing]",
        ),
        ("console", "HERE =", "pytestmark = 42\nHERE ="),
        (
            "console",
            "HERE =",
            "@pytest.fixture(autouse=True)\ndef stop(): raise RuntimeError\nHERE =",
        ),
        (
            "console",
            "HERE =",
            "@pytest.fixture(name='plugin_caller')\ndef alternate(): pass\nHERE =",
        ),
        (
            "script",
            "    @staticmethod",
            "    def staticmethod(fn):return lambda *a,**kw:None\n    @staticmethod",
        ),
        (
            "script",
            "    @staticmethod",
            "    def setup_method(self):raise RuntimeError\n    @staticmethod",
        ),
        (
            "script",
            "    @staticmethod",
            "    def test_other(self,arg=POPEN_BASE.clear()):pass\n    @staticmethod",
        ),
    ],
)
def test_no_hidden_fixture_or_setup_replacements(modules, kind, marker, replace):
    api, check, _, _ = modules
    pair, meta, old, tests = project(kind)
    sid = next(s for s in tests if s.endswith(("test_crate", "test_should_detect_faulty_test")))
    target = old.changes[0]["symbol"]
    files = pair.head.files
    extra = meta["extra"]["head"]
    path = sid.split("::")[0]
    original = api.side(files, extra, sid, target, kind)
    files[path] = files[path].replace(marker, replace)
    if "tmp_path: SubRequest" in replace:
        files[path] = files[path].replace("return request.param", "return tmp_path.param")
    assert not api.side(files, extra, sid, target, kind)
    with pytest.raises(ValueError):
        check.side(files, extra, sid, target, kind, original)


def test_independently_authored_local_launch_and_renaming(modules):
    build, review, _, _ = modules
    for unit, name in (("Lantern", "light"), ("LanternTrial", "ignite")):
        files = {
            "checks/test_lamp.py": f"""
import os
import sys
import tempfile
import unittest
from subprocess import Popen

class {unit}(unittest.TestCase):
    root = os.path.dirname(os.path.dirname(__file__))
    argv = [sys.executable, os.path.join(root, 'shop/desk.py')]

    def test_lamp(self):
        with tempfile.TemporaryDirectory(suffix='-lamp') as home:
            shape = 'circle'
            output = self.{name}("start", shape, cwd=home)

    @staticmethod
    def {name}(*words, cwd=None):
        active = Popen ({unit}.argv + list(words), cwd=cwd)
        return active
""",
            "shop/desk.py": """
import argparse
import sys

def console(inputs):
    desk=argparse.ArgumentParser("light")
    desk.add_argument("--dark", action="store_true")
    commands=desk.add_subparsers(dest="type", required=True)
    add=commands.add_parser("draw",help="Draw a shape.")
    return desk.parse_args(inputs[1:])

if __name__ == "__main__":
    console(sys.argv)
""",
            "shop/__init__.py": "",
        }
        sid = f"checks/test_lamp.py::{unit}.test_lamp"
        target = "shop/desk.py::console"
        row = build.side(files, {}, sid, target, "script")
        assert row
        assert review.side(files, {}, sid, target, "script", row) == "Draw a shape."
        files["shop/desk.py"] = files["shop/desk.py"].replace(
            "commands=", "return None\n    commands="
        )
        assert build.side(files, {}, sid, target, "script") is None
        with pytest.raises(ValueError):
            review.side(files, {}, sid, target, "script", row)
