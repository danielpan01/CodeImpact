"""Keep the two established calls separate from unproved receiver dispatch."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import build_index
from codeimpact.models import Snapshot

DATA = Path(__file__).resolve().parents[1] / "datasets/literal-parser-ranking-v1"
TEST = "tests/splitter_tests/test_splitter_basic.py"
HELPER = TEST + "::_split"
ENTRY = TEST + "::test_entry"
CLASS = "bibtexparser/splitter.py::Splitter"


@pytest.mark.parametrize("side", ["base", "head"])
def test_fresh_receiver_source_and_graph(side):
    case = json.loads((DATA / "bibtexparser.json").read_bytes())
    snapshot = Snapshot.model_validate(case["inputs"][side])
    tree = ast.parse(snapshot.files[TEST])
    helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_split")
    assert ast.unparse(helper.body[0]) == "return Splitter(example_bibstr).split()"
    edges = build_index(snapshot).edges
    for caller, callee, line, target_line in [(ENTRY, HELPER, 136, 77), (HELPER, CLASS, 78, 23)]:
        (evidence,) = edges[caller, callee, "call"].evidence
        assert (evidence.location.line, evidence.target_location.line) == (line, target_line)
    assert (HELPER, CLASS + ".split", "call") not in edges
    assert (CLASS + ".split", CLASS + "._handle_entry", "call") not in edges

    # These imports run while the parent package is being initialized. The
    # encoder/decoder implementations are absent even though their names are used.
    middleware = snapshot.files["bibtexparser/middlewares/latex_encoding.py"]
    eager = [ast.unparse(n) for n in ast.parse(middleware).body if isinstance(n, ast.ImportFrom)]
    assert any(s.startswith("from pylatexenc.latexencode import ") for s in eager)
    assert '"pylatexenc>=2.10"' in snapshot.files["setup.py"]
    assert not any("pylatexenc" in p.split("/") for p in snapshot.files)


@pytest.mark.parametrize(
    ("class_body", "setup"),
    [
        ("", "if choose():\n    Reader = Other\n"),
        ("    def __new__(cls):\n        return Other()\n", ""),
        ("    def __init__(self):\n        self.scan = Other().scan\n", ""),
    ],
    ids=["conditional-class-rebinding", "replacement-instance", "instance-method-shadow"],
)
def test_spelling_of_immediate_call_does_not_establish_target(class_body, setup):
    source = (
        "class Other:\n    def scan(self):\n        return 0\n"
        "class Reader:\n    def scan(self):\n        return 1\n"
        + class_body
        + setup
        + "def helper():\n    return Reader().scan()\n"
        "def test_read():\n    assert helper()\n"
    )
    index = build_index(Snapshot(files={"test_reader.py": source}))
    assert ("test_reader.py::test_read", "test_reader.py::helper", "call") in index.edges
    assert ("test_reader.py::helper", "test_reader.py::Reader.scan", "call") not in index.edges


def test_target_and_bypasses_keep_their_budget_positions():
    # The existing live replay verifies this receipt against both source indexes.
    cases = json.loads((DATA / "first-result.json").read_bytes())["cases"]
    bib = cases["bibtexparser"]
    model = "tests/test_model.py::test_entry_equality"
    for scope, target, score, rank in (
        ("full", TEST + "::<module>", 49, 2),
        ("block_start", "bibtexparser/splitter.py::<module>", 40, 7),
        ("raw_entry", "bibtexparser/splitter.py::<module>", 40, 7),
        ("companion", TEST + "::<module>", 49, 2),
    ):
        result = bib[scope]
        witness = result["witnesses"][ENTRY]
        assert witness["evidence_path"][-1] == target
        assert (witness["score"], witness["kind"], witness["path_revision"]) == (
            score,
            "conservative",
            "both",
        )
        assert result["budgets"]["10"]["combined"]["picks"][rank - 1] == ENTRY
        assert model not in result["witnesses"]
    raw = bib["raw_entry"]
    assert {sid for sid in raw["witnesses"] if raw["unchanged_labels"][sid] == "unaffected"} == {
        TEST + "::test_handles_duplicate_strings",
        "tests/splitter_tests/test_splitter_string.py::test_parse_empty_string",
        "tests/splitter_tests/test_splitter_string.py::test_parse_string_key_val",
    }
    for row in cases["iniconfig"]["companion"]["budgets"].values():
        assert row["combined"]["missed_affected"] == ["test_iniconfig.py::test_tokenize"]
