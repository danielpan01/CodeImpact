"""Source-only controls for the PDM registration audit."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

SNAPSHOT = Path(__file__).parents[1] / "datasets/fixture-getter-validation/snapshot.json"


@pytest.mark.parametrize("revision", ["base", "head"])
def test_captured_command_dispatch_and_collection_boundary(revision):
    snapshot = json.loads(SNAPSHOT.read_bytes())
    files = snapshot["request"][revision]["files"]
    prefix = "src/pdm/cli/commands/"
    add = ast.parse(files[prefix + "add.py"])
    (command,) = [node for node in add.body if isinstance(node, ast.ClassDef)]
    assert command.name == "Command" and [ast.unparse(base) for base in command.bases] == [
        "BaseCommand"
    ]
    assert any(
        isinstance(node, ast.ImportFrom)
        and node.module == "pdm.cli.commands.base"
        and [(alias.name, alias.asname) for alias in node.names] == [("BaseCommand", None)]
        for node in add.body
    )
    assert {node.name for node in command.body if isinstance(node, ast.FunctionDef)} == {
        "add_arguments",
        "handle",
    }
    base = ast.parse(files[prefix + "base.py"])
    (method,) = [
        n for n in ast.walk(base) if isinstance(n, ast.FunctionDef) and n.name == "register_to"
    ]
    assert [ast.unparse(d) for d in method.decorator_list] == ["classmethod"]
    assert (
        ast.unparse(method.body[-1])
        == {
            "base": "parser.set_defaults(handler=command.handle)",
            "head": "parser.set_defaults(__command__=command)",
        }[revision]
    )

    # self_cmd has a different first target. The venv package has only tree evidence.
    override = ast.parse(files[prefix + "self_cmd.py"])
    (method,) = [
        n for n in ast.walk(override) if isinstance(n, ast.FunctionDef) and n.name == "register_to"
    ]
    assert ast.unparse(method.body[-1]) == (
        "return super().register_to(subparsers, name, aliases=['plugin'], **kwargs)"
    )
    tree_paths = {entry["path"] for entry in snapshot["revisions"][revision]["tree"]["tree"]}
    for relative in ("venv/__init__.py", "venv/backends.py", "venv/utils.py"):
        assert prefix + relative in tree_paths and prefix + relative not in files
    for path in ("tests/cli/test_venv.py", "tests/test_project.py"):
        assert any(
            isinstance(node, ast.ImportFrom)
            and (node.module or "").startswith("pdm.cli.commands.venv")
            for node in ast.parse(files[path]).body
        )


@pytest.mark.parametrize(
    "binding",
    [
        "command = Base if choose_base else Replacement",
        "command = Replacement",
        'command = importlib.import_module("commands." + name).Command',
    ],
    ids=["ambiguous", "override", "uncaptured"],
)
def test_command_registration_does_not_borrow_a_direct_witness(binding):
    target = "registry.py::Base.register_to"
    direct = "tests/test_registry.py::test_known"
    dynamic = "tests/test_registry.py::test_other"
    files = {
        "registry.py": (
            "class Base:\n    @classmethod\n    def register_to(cls):\n        return 1\n"
        ),
        "driver.py": (
            "import importlib\n"
            "from registry import Base\n"
            "class Replacement(Base):\n"
            "    @classmethod\n"
            "    def register_to(cls): return 0\n"
            "def indirect(name, choose_base):\n"
            f"    {binding}\n"
            "    command.register_to()\n"
        ),
        "tests/test_registry.py": (
            "from registry import Base\n"
            "from driver import indirect\n"
            "def test_known(): Base.register_to()\n"
            "def test_other(config): indirect(config.name, config.enabled)\n"
        ),
    }
    request = AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {"files": files | {"registry.py": files["registry.py"].replace("1", "2")}},
        }
    )
    report = analyze(request)
    validate_report(request, report)
    recs = {rec.symbol: rec for rec in report.recommendations}
    assert recs[direct].evidence_path == [direct, target]
    assert recs[direct].path_revision == "both"
    assert not any(
        edge.kind == "call" and edge.source == "driver.py::indirect" and edge.target == target
        for edge in report.edges
    )
    if dynamic in recs:
        assert recs[dynamic].evidence_path[-1] != target
