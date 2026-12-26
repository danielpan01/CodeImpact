"""Independent controls for bypass evidence and changes in reader state."""

from pathlib import Path

import pytest

OTHER = """from dataclasses import dataclass
from typing import Annotated

@dataclass
class Other:
    data: Annotated[bytes, 8]

"""


@pytest.fixture
def field_model(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from tests import test_lifecycle_fields

    return test_lifecycle_fields


@pytest.mark.parametrize(
    "update",
    [
        "self.switch()",
        'object.__setattr__(self, "kind", Other)',
    ],
)
def test_prerequisite_can_replace_the_descriptor_receiver(field_model, update):
    src = OTHER + field_model.READER.replace(
        "    def open(self):",
        "    def switch(self):\n        self.kind = Other\n\n    def open(self):",
    ).replace(
        "        self.labels", f"        if {update}: raise ValueError()\n        self.labels"
    )
    records = field_model.run(files={"src/store/reader.py": src})
    assert all(row["action"] != "remove" for row in records.values())


@pytest.mark.parametrize("argument", ["Undefined", "int[unresolved]"])
def test_eager_sibling_header_precedes_field_allocation(field_model, argument):
    caller = field_model.TEST + f"\ndef auxiliary(arg: {argument}): pass\n"
    records = field_model.run(files={"suite/test_sheet.py": caller})
    assert all(row["action"] != "remove" for row in records.values())


def test_proof_must_name_the_edited_statement_not_a_later_sibling(field_model):
    path = "src/store/layout.py"
    layout = field_model.ALLOCATION.replace("answer = 2", "answer = 2\n                same = 1")
    for row in field_model.run(files={path: layout}).values():
        if row["action"] == "remove":
            for side in ("before", "after"):
                assert row[side]["steps"][-1]["site"] == [path, 10, 10]
