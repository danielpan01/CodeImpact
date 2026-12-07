"""Source-data checks of the quote fixture and the boundary of its dependency evidence."""

import ast
from importlib import import_module
from pathlib import Path

import pytest

ENV = "tests/test_env.py"
FIXTURE = f"{ENV}::config"
SPACE = f"{ENV}::test_env_support_space"
BYPASS = "tests/test_autoconfig.py::test_autoconfig_search_path"


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_branch_ranking")


def quote_inputs(stream):
    # Independent calculation on data; never import the upstream parser.
    rows = {}
    for line in stream.splitlines():
        line = line.strip()
        if line.startswith("#") or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if len(value) >= 2 and value[0] in {"'", '"'} and value[0] == value[-1]:
            rows[key] = (value.strip("'\""), value[1:-1])
    return rows


@pytest.mark.parametrize("side", ["base", "head"])
def test_literal_stream_and_conditional_dispatch(gate, side):
    case = gate.budget.read(gate.DIRECTORY, "case.json")
    files = case["inputs"][side]["files"]
    review = case["review_data"][side]
    tree = ast.parse(files[ENV])
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    requesters = {name for name, node in functions.items() if ast.unparse(node.args) == "config"}
    assert len(requesters) == 13 and SPACE.split("::")[1] in requesters
    fixture = functions["config"]
    assert ast.unparse(fixture.decorator_list[0]) == "pytest.fixture(scope='module')"
    assert ast.unparse(fixture.body[0]) == (
        "with patch('decouple.open', return_value=StringIO(ENVFILE), create=True):\n"
        "    return Config(RepositoryEnv('.env'))"
    )
    assert "from mock import patch" in files[ENV].splitlines()
    assert "from io import open" in files["decouple.py"].splitlines()
    assert not any(p == "mock.py" or p.startswith("mock/") for p in files)
    assert "mock==2.0.0" in review["requirements.txt"].splitlines()
    assert "deps =\n    mock\n    pytest\ncommands=py.test" in review["tox.ini"]

    stream = next(
        node.value.value
        for node in tree.body
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "ENVFILE"
    )
    expected = dict.fromkeys(
        ("RespectSingleQuoteSpace", "RespectDoubleQuoteSpace"), (" text", " text")
    )
    if side == "head":
        expected.update(KeyHasTwoSingleQuote=("Y", "'Y'"), KeyHasTwoDoubleQuote=("Y", '"Y"'))
    assert quote_inputs(stream) == expected
    assert quote_inputs("") == {}
    captured = review["tests/autoconfig/env/custom-path/.env"]
    assert captured == "KEY=CUSTOMPATH\n" and quote_inputs(captured) == {}


def test_partial_graph_and_shared_setup(gate):
    req, trees, labels, settings = gate.inputs(gate.DIRECTORY)
    report = gate.analyze(req, **settings, vendor_trees=trees)
    gate.budget.validate_report(req, report)
    callers = {rec.symbol: rec for rec in report.recommendations}
    for sid, record in labels.items():
        if sid.startswith(f"{ENV}::") and not record["direct_edit"]:
            assert callers[sid].evidence_path == [sid, f"{ENV}::<module>"]
            assert callers[sid].path_revision == "both"
    assert BYPASS not in callers
    fixture_edges = {e.target: e for e in report.edges if e.source == FIXTURE and e.kind == "call"}
    for target in ("decouple.py::RepositoryEnv", "decouple.py::Config"):
        edge = fixture_edges[target]
        assert [item.location.line for item in edge.before] == [53]
        assert [item.location.line for item in edge.after] == [57]
    assert not any(e.source == SPACE and e.target == FIXTURE for e in report.edges)
    assert not any(
        e.source == "decouple.py::RepositoryEnv"
        and e.target == "decouple.py::RepositoryEnv.__init__"
        for e in report.edges
    )


@pytest.mark.parametrize(
    ("original", "replacement"),
    [
        ("StringIO(ENVFILE)", "StringIO('')"),
        ("StringIO(ENVFILE)", "StringIO('KEY=CUSTOMPATH\\n')"),
        ("from mock import patch", "from project_adapter import patch"),
        ("@pytest.fixture(scope='module')", "@choose_fixture(scope='module')"),
    ],
)
def test_authored_controls_cannot_supply_production_witness(gate, original, replacement):
    req, trees, _, settings = gate.inputs(gate.DIRECTORY)
    base_test = req.base.files[ENV]
    assert base_test.count(original) == 1
    for snapshot in (req.base, req.head):
        snapshot.files[ENV] = base_test.replace(original, replacement)
    measured = gate.evidence(req, gate.analyze, settings, trees)
    assert SPACE not in measured["witnesses"] and BYPASS not in measured["witnesses"]
