"""Reader allocations must remain specific to the supplied dataclass."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
ALLOCATION = """from dataclasses import fields
from typing import Annotated, get_args, get_origin

def columns(record):
    for col in fields(record):
        if get_origin(col.type) == Annotated:
            vector = get_args(col.type)
            item = vector[0]
            if item == bytes:
                answer = 2
"""
READER = """from typing import Generic, TypeVar
from store.layout import columns

D = TypeVar('D')
class Sheet(Generic[D]):
    def open(self):
        self.kind = self.__orig_class__.__args__[0]
        self.labels = columns(self.kind)
        return self
"""
TEST = """from dataclasses import dataclass
from typing import Annotated
from store import Sheet

@dataclass
class Record:
    amount: int

@dataclass
class Inner:
    data: Annotated[bytes, 8]

def test_open():
    page = Sheet[Record]().open()
"""
FILES = {
    "src/store/layout.py": ALLOCATION,
    "src/store/reader.py": READER,
    "src/store/__init__.py": "from .reader import Sheet\n",
    "suite/test_sheet.py": TEST,
}
SID = "suite/test_sheet.py::test_open"


@pytest.fixture(autouse=True)
def source_path(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


def run(*, files=None, head=None, supplemental=None):
    from scripts.lifecycle_fields import inspect

    data = dict(FILES, **(files or {}))
    pair = AnalysisRequest(
        base={"files": data},
        head={
            "files": {
                **data,
                **{
                    "src/store/layout.py": data["src/store/layout.py"].replace(
                        "answer = 2", "answer = 3"
                    )
                },
                **(head or {}),
            }
        },
    )
    return inspect(pair, analyze(pair), supplemental or {"base": {}, "head": {}})


def test_narrow_field_guard():
    record = run()[SID]
    assert record["action"] == "remove"
    for key in ("before", "after"):
        assert record[key]["target"] == "src/store/layout.py::columns"
        assert record[key]["steps"][-1]["site"] == ["src/store/layout.py", 10, 10]
    relocated = {
        k: v.replace("Sheet", "Catalog")
        .replace("Record", "Invoice")
        .replace("col ", "field ")
        .replace("col.", "field.")
        for k, v in FILES.items()
    }
    assert run(files=relocated)[SID]["action"] == "remove"


@pytest.mark.parametrize(
    "annotation",
    [
        "Annotated[bytes, 8]",
        "Annotated[bytes, variable]",
        "'for'",
        "'not-a-name'",
        "Maybe[int]",
        "'Missing'",
        "bytes | burn()",
        "Annotated['bytes', 8]",
    ],
)
def test_ineligible_annotations(annotation):
    test = TEST.replace("amount: int", "amount: " + annotation)
    assert all(r["action"] != "remove" for r in run(files={"suite/test_sheet.py": test}).values())


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("suite/test_sheet.py", "Sheet[Record]", "Sheet[Inner]"),
        ("suite/test_sheet.py", "def test_open()", "def test_open(dep)"),
        ("suite/test_sheet.py", "def test_open()", "@register\ndef test_open()"),
        ("suite/test_sheet.py", "amount: int", "amount: int\n    more: Annotated[bytes, 8]"),
        ("suite/test_sheet.py", "page = Sheet", "Sheet[Inner]().open()\n    page = Sheet"),
        (
            "suite/test_sheet.py",
            "page = Sheet",
            "alias = Sheet\n    alias[Inner]().open()\n    page = Sheet",
        ),
        (
            "suite/test_sheet.py",
            "page = Sheet",
            "page = Sheet[Record]().open()\n    page.kind = Inner\n    page = Sheet",
        ),
        ("suite/test_sheet.py", "page = Sheet", "page = Sheet[Record]().open()\n    page = Sheet"),
        ("suite/test_sheet.py", "from typing import Annotated", "from another import Annotated"),
        (
            "suite/test_sheet.py",
            "from typing import Annotated",
            "from typing import Annotated\nAnnotated = other",
        ),
        (
            "suite/test_sheet.py",
            "from typing import Annotated",
            "from typing import Annotated\nbytes = int",
        ),
        (
            "suite/test_sheet.py",
            "from store import Sheet",
            "from store import Sheet\nSheet[Inner]().open()",
        ),
        ("src/store/reader.py", "columns(self.kind)", "columns(Other)"),
        ("src/store/reader.py", "return self", "columns(other)\n        return self"),
        ("src/store/reader.py", "class Sheet", "from custom import Generic\nclass Sheet"),
        ("src/store/reader.py", "def open", "def __getattr__(self, name): pass\n    def open"),
        ("src/store/reader.py", "def open", "@decorator\n    def open"),
        ("src/store/layout.py", "get_args(col.type)", "get_args(something)"),
        ("src/store/layout.py", "item == bytes", "item != bytes"),
        ("src/store/layout.py", "if item == bytes", "item = bytes\n            if item == bytes"),
        (
            "src/store/layout.py",
            "if item == bytes",
            "if True:\n                columns(Other)\n            if item == bytes",
        ),
    ],
)
def test_independent_path_or_ambiguous_binding(path, old, new):
    records = run(files={path: FILES[path].replace(old, new)})
    assert all(r["action"] != "remove" for r in records.values())


def test_revision_setup_and_policy_veto():
    conftest = "import pytest\n@pytest.fixture(autouse=True)\ndef prep(): pass"
    for records in [
        run(head={"suite/conftest.py": conftest}),
        run(files={"suite/conftest.py": conftest}),
        run(supplemental={"base": {}, "head": {"pytest.ini": "addopts = -p plugin"}}),
    ]:
        assert all(r["action"] != "remove" for r in records.values())


def test_descriptor_development_controls():
    from scripts.lifecycle_evidence import validate_sites
    from scripts.lifecycle_fields import inspect

    src = json.loads((ROOT / "datasets/semantic-flow-v1/screen/sem_binary.json").read_text())
    pair = AnalysisRequest.model_validate(src["inputs"])
    result = inspect(pair, analyze(pair), src["review_data"])
    removed = {k for k, v in result.items() if v["action"] == "remove"}
    assert len(removed) == 17
    assert "tests/reader/test_reader_features.py::test_read_bytes_data" not in removed
    assert (
        "Annotated bytes"
        in result["tests/reader/test_reader_features.py::test_read_bytes_data"]["reason"]
    )
    for sid in removed:
        validate_sites(pair, sid, result[sid])


@pytest.mark.parametrize("name", ["notation", "encode"])
def test_enum_operations_are_identified_by_behavior(name):
    mode = f"""from enum import Enum
class Scheme(Enum):
    HOT = 1
    COLD = 2
    def {name}(self):
        if self == Scheme.HOT:
            return 'sun'
        if self == Scheme.COLD:
            return 'moon'
        raise Exception('unknown')
"""
    files = {
        "scheme.py": mode,
        "suite/test_sheet.py": "from scheme import Scheme\n"
        + TEST
        + f"    scheme = Scheme.HOT.{name}()\n",
    }
    assert run(files=files)[SID]["action"] == "remove"
    files["scheme.py"] = mode.replace("return 'sun'", "return invoke()")
    assert all(row["action"] != "remove" for row in run(files=files).values())
