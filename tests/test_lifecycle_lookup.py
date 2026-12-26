import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def pair(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    data = json.loads((ROOT / "datasets/semantic-flow-v1/screen/sem_keys.json").read_bytes())
    return AnalysisRequest.model_validate(data["inputs"])


SID = "tests/test_unittest.py::FuncTestCaseAPITests.test_assert_same"
TARGET = "hutils/unittest.py::TestCaseMixin.assert_same"


def test_inherited_conversion_branch(pair):
    from scripts.lifecycle_lookup import prove

    for s in (pair.base, pair.head):
        for p, t in s.files.items():
            s.files[p] = t.replace("assert_same", "compare_members").replace("HUtils", "Roster")
    assert (
        prove(
            pair,
            SID.replace("assert_same", "compare_members"),
            TARGET.replace("assert_same", "compare_members"),
        )["action"]
        == "add"
    )


@pytest.mark.parametrize(
    "old,new",
    [
        ("nested__object___key", "nested__object___0"),
        ('_0="key"', '_0="bad"'),
        ("class HUtils:", "class HUtils:\n    def __init__(self):raise RuntimeError()"),
        ("def test_assert_same", "def setUp(self):raise Exception()\n    def test_assert_same"),
        (
            "for key, expect in expects.items():",
            "return self\n        for key, expect in expects.items():",
        ),
        ("except ValueError:", "except KeyError:"),
        ("int(part[1:])", 'int("12")'),
    ],
)
def test_prefix_and_rebinding_are_required(pair, old, new):
    from scripts.lifecycle_lookup import prove

    for p, t in pair.head.files.items():
        pair.head.files[p] = t.replace(old, new)
    assert prove(pair, SID, TARGET)["action"] == "retain"
