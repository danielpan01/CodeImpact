"""Exercise the two captured setup paths as source and preserve independent witnesses."""

import ast
import json
from importlib import import_module
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TESTS = "tests/seed_isort_config_test.py"


@pytest.mark.parametrize("side,shift", [("base", 0), ("head", 10)])
def test_setup_and_lookup_boundary(side, shift):
    case = json.loads((ROOT / "datasets/fixed-budget-v1/isort_indentation.json").read_bytes())
    files = case["inputs"][side]["files"]
    tree = ast.parse(files[TESTS])
    functions = {stmt.name: stmt for stmt in tree.body if isinstance(stmt, ast.FunctionDef)}
    git = functions["_make_git"]
    assert [ast.unparse(stmt) for stmt in git.body] == [
        "subprocess.check_call(('git', 'init', '.'))",
        "subprocess.check_call(('git', 'add', '.'))",
    ]
    for name, line, inputs, argv in [
        ("test_exclude", 296, ["f.py", "g.py"], "('--exclude', '^g.py$')"),
        ("test_integration_isort_cfg", 98, [".isort.cfg", "f.py", "g.py"], "()"),
    ]:
        (block,) = functions[name].body
        assert ast.unparse(block.items[0].context_expr) == "tmpdir.as_cwd()"
        writes = block.body[: len(inputs)]
        assert [ast.unparse(stmt.value.func) for stmt in writes] == [
            f"tmpdir.join({path!r}).write" for path in inputs
        ]
        helper, assertion = block.body[len(writes) : len(writes) + 2]
        assert ast.unparse(helper) == "_make_git()"
        assert assertion.lineno == line + shift
        assert ast.unparse(assertion) == f"assert main({argv}) == 1"
    lines = files["seed_isort_config.py"].splitlines()
    assert lines[9] == "from aspy.refactor_imports.classify import classify_import"
    assert lines[34].strip() == "imp_type = classify_import(name, self.appdirs)"
    assert lines[111].strip() == "third_party = third_party_imports(filenames, appdirs)"
    assert lines[113:117] == [
        "    for filename in SUPPORTED_CONF_FILES:",
        "        filename = os.path.join(args.settings_path, filename)",
        "        if not os.path.exists(filename):",
        "            continue",
    ]


def test_isolated_witnesses_match_pinned_receipt(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    audit = import_module("scripts.evaluate_isort_audit")
    receipt = json.loads((audit.DIRECTORY / "receipt.json").read_bytes())
    result = audit.isolated_witnesses()
    assert result == receipt["isolated_witnesses"]
    for test in audit.CANDIDATES:
        for component, score, path in [
            ("rewrite", 90, ["seed_isort_config.py::main"]),
            (
                "regex_initializers",
                40,
                ["seed_isort_config.py::main", "seed_isort_config.py::<module>"],
            ),
            ("tests", 50, [f"{TESTS}::<module>"]),
        ]:
            row = result[component][test]
            assert (row["score"], row["path_revision"], row["evidence_path"]) == (
                score,
                "both",
                [test, *path],
            )
