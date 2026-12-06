"""Static controls for the fixed-budget child-process audit. All inputs are text."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CAPTURE = Path(__file__).parents[1] / "datasets/fixed-budget-v1/hook_search_path.json"


def function(tree, name):
    (node,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    return node


@pytest.mark.parametrize("revision", ["base", "head"])
def test_captured_default_runner_and_child_dispatch(revision):
    capture = json.loads(CAPTURE.read_bytes())
    files = capture["inputs"][revision]["files"]
    tests = ast.parse(files["tests/test_hook_fallbacks.py"])
    target = function(tests, "test_get_requires_for_build_wheel")
    assert ast.unparse(target.body[0]) == "hooks = get_hooks('pkg2')"
    context = target.body[1]
    assert isinstance(context, ast.With) and len(context.items) == 1
    assert ast.unparse(context.items[0].context_expr) == (
        "modified_env({'PYTHONPATH': BUILDSYS_PKGS})"
    )
    assert [ast.unparse(s) for s in context.body] == [
        "res = hooks.get_requires_for_build_wheel({})"
    ]
    assert ast.unparse(function(tests, "get_hooks").body[-1]) == (
        "return BuildBackendHookCaller(source_dir, data['build-system']['build-backend'])"
    )
    parent = ast.parse(files["src/pyproject_hooks/_impl.py"])
    (caller,) = [
        n for n in parent.body if isinstance(n, ast.ClassDef) and n.name == "BuildBackendHookCaller"
    ]
    init = function(caller, "__init__")
    assert ast.unparse(init.body[1]) == "if runner is None:\n    runner = default_subprocess_runner"
    assert "self._subprocess_runner = runner" in [ast.unparse(n) for n in init.body]
    assert ast.unparse(function(parent, "default_subprocess_runner").body[-1]) == (
        "check_call(cmd, cwd=cwd, env=env)"
    )
    name = "get_requires_for_build_wheel"
    assert ast.unparse(function(caller, name).body[-1]) == (
        "return self._call_hook('get_requires_for_build_wheel', "
        "{'config_settings': config_settings})"
    )
    launch = function(caller, "_call_hook")
    (run,) = [
        n
        for n in ast.walk(launch)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self._subprocess_runner"
    ]
    assert ast.unparse(run) == (
        "self._subprocess_runner([python, abspath(str(script)), hook_name, td], "
        "cwd=self.source_dir, extra_environ=extra_environ)"
    )
    child = ast.parse(files["src/pyproject_hooks/_in_process/_in_process.py"])
    assert ast.unparse(child.body[-1]) == "if __name__ == '__main__':\n    main()"
    main = function(child, "main")
    statements = [ast.unparse(n) for n in main.body]
    dispatch = statements.index("hook = globals()[hook_name]")
    assert ("if here in sys.path:\n    sys.path.remove(here)" in statements[:dispatch]) == (
        revision == "head"
    )
    assert ast.unparse(function(child, name).body[1]) == "backend = _build_backend()"
    # The backend configuration is present for source review only.
    config = "tests/samples/pkg2/pyproject.toml"
    assert config not in files
    assert 'build-backend = "buildsys_minimal"' in capture["review_data"][revision][config]
    assert not any(Path(p).name == "testpath.py" or "testpath" in Path(p).parts for p in files)


@pytest.mark.parametrize(
    "runner,script,hook",
    [
        ("None", "os.environ['CHILD_SCRIPT']", "'wheel'"),
        ("Mock()", "script", "'wheel'"),
        ("record_only", "script", "'wheel'"),
        ("None", "script", "os.environ['CHILD_HOOK']"),
    ],
    ids=["default-with-unknown-script", "mock", "override", "ambiguous-hook"],
)
def test_runner_arguments_do_not_supply_an_in_process_call(runner, script, hook):
    files = {
        "child.py": (
            "import sys\ndef wheel(): return 1\ndef main(): globals()[sys.argv[1]]()\n"
            "if __name__ == '__main__': main()\n"
        ),
        "driver.py": (
            "import subprocess, sys\n"
            "def launch(script, hook, runner=None):\n"
            "    if runner is None: runner = subprocess.check_call\n"
            "    runner([sys.executable, script, hook])\n"
        ),
        "test_launch.py": (
            "import os\nfrom pathlib import Path\nfrom unittest.mock import Mock\n"
            "from driver import launch\n"
            "def record_only(cmd): return tuple(cmd)\n"
            "def test_launch():\n"
            "    script = Path(__file__).with_name('child.py')\n"
            f"    launch({script}, {hook}, {runner})\n"
        ),
        "test_direct.py": "from child import wheel\ndef test_direct(): wheel()\n",
    }
    request = AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {
                "files": files | {"child.py": files["child.py"].replace("return 1", "return 2")}
            },
        }
    )
    report = analyze(request)
    validate_report(request, report)
    recs = {r.symbol: r for r in report.recommendations}
    direct = recs["test_direct.py::test_direct"]
    assert direct.evidence_path == [direct.symbol, "child.py::wheel"]
    assert direct.path_revision == "both"
    assert "test_launch.py::test_launch" not in recs
    assert not any(
        e.kind == "call"
        and e.source.startswith("driver.py::")
        and e.target.startswith("child.py::")
        for e in report.edges
    )
