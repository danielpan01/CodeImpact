from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import http_exits

    return http_exits


CLIENT = """import pytest
from lib import Plan

def test_value():
    with pytest.raises(ValueError):
        Plan(tries=-1)
"""
PROVIDER = """class Plan:
    def __init__(self, tries=2):
        if tries < 0:
            raise ValueError("bad")
        self.tries = tries
"""
TEST = "test_lib.py::test_value"


def pair():
    return AnalysisRequest(
        base={"files": {"lib.py": PROVIDER, "test_lib.py": CLIENT}},
        head={"files": {"lib.py": PROVIDER.replace("= tries", "= 2"), "test_lib.py": CLIENT}},
    )


def test_diagnose_before_exclusion(api):
    item = pair()
    report = analyze(item)
    notes = api.diagnose(item, report)
    assert notes[TEST]["before"]["exception"] == ["lib.py", 4, 4]
    assert notes[TEST]["after"]["arguments"] == {"tries": -1}
    assert len(report.recommendations) == 1
    ledger = api.decide(item, report, notes, {})
    assert ledger[TEST]["withheld"] and ledger[TEST]["removed"]["symbol"] == TEST
    corrupt = deepcopy(ledger)
    corrupt[TEST]["after"]["exception"][1] = 99
    with pytest.raises(ValueError):
        api.validate(item, report, corrupt, {})


def test_recheck_diagnostic_against_actual_sources(api):
    item = pair()
    notes = api.diagnose(item, analyze(item))
    for snapshot in (item.base, item.head):
        snapshot.files["test_lib.py"] = CLIENT.replace("tries=-1", "tries=1")
    report = analyze(item)
    assert not api.decide(item, report, notes, {})[TEST]["withheld"]


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("lib.py", "tries < 0", "tries < -10"),
        ("lib.py", "class Plan:", "touch()\nclass Plan:"),
        ("lib.py", "class Plan:", "class Plan:\n    def __new__(cls): return None"),
        ("lib.py", "class Plan:", "ValueError = custom\nclass Plan:"),
        ("lib.py", "tries=2", "tries=callback()"),
        ("lib.py", "tries=2", "tries=3"),
        ("lib.py", "if tries", "callback()\n        if tries"),
        ("lib.py", "self.tries = 2", "self.tries = 2\n\nPlan.run = hook"),
        ("test_lib.py", "Plan(tries=-1)", "Plan(tries=-1)\n    Plan()"),
        ("test_lib.py", "def test_value", "@spy\ndef test_value"),
        ("test_lib.py", "import pytest", "import pytest\npytestmark = setup()"),
        ("test_lib.py", "import Plan", "import Plan\nfrom custom import Plan"),
        ("test_lib.py", "import Plan", "import Plan\nfrom custom import *"),
        ("test_lib.py", "tries=-1", "tries=opaque()"),
        ("test_lib.py", "tries=-1", "tries=-1, wrong=1"),
        ("test_lib.py", "pytest.raises", "another.raises"),
    ],
)
def test_retain_if_unproved(api, file, old, new):
    item = pair()
    assert old in item.head.files[file]
    item.head.files[file] = item.head.files[file].replace(old, new)
    report = analyze(item)
    ledger = api.decide(item, report, api.diagnose(item, report), {})
    assert not any(r["withheld"] for r in ledger.values())


def test_other_setup_change(api):
    item = pair()
    item.head.files["conftest.py"] = "def pytest_configure(config): changed()\n"
    report = analyze(item)
    ledger = api.decide(item, report, api.diagnose(item, report), {})
    assert not any(r["withheld"] for r in ledger.values())


def test_new_package_initialization(api):
    from scripts.impact_audit import DATA

    item = pair()
    item.head.files["lib.py"] += "import httpx\n"
    meta = {"head": {"uv.lock": (DATA / "driver/uv.lock.txt").read_text()}}
    report = analyze(item)
    ledger = api.decide(item, report, api.diagnose(item, report), meta)
    assert not ledger[TEST]["withheld"]


def test_validation_calls(api):
    from scripts.impact_audit import DATA, PREVIOUS, budget
    from scripts.transfer_sources import inputs

    _, _, p, _, _ = next(inputs("b", {"policy": budget.CURRENT_POLICY}))
    meta = {
        side: {"uv.lock": (DATA / "driver/uv.lock.txt").read_text()} for side in ("base", "head")
    }
    report = analyze(p)
    notes = api.diagnose(p, report)
    ledger = api.decide(p, report, notes, meta)
    labels = budget.read(PREVIOUS, "group-b/labels.json")["fresh"]["httpx_retry_sleep"]
    expected = {s for s, r in labels.items() if r["label"] == "unaffected"}
    assert expected == {s for s, r in ledger.items() if r["withheld"]}
    assert not any(r["withheld"] for r in api.decide(p, report, notes, {}).values())
    p.head.files["httpx_retries/retry.py"] += "\nconfigure()\n"
    assert not any(r["withheld"] for r in api.decide(p, report, notes, meta).values())


@pytest.mark.parametrize(
    "client, provider",
    [
        (CLIENT.replace("ValueError):", 'ValueError, match="["):'), PROVIDER),
        (CLIENT.replace("ValueError):", 'ValueError, match="other"):'), PROVIDER),
        ("len = 0\n" + CLIENT.replace("tries=-1", "tries=-len([1])"), PROVIDER),
        (CLIENT.replace("tries", "__tries"), PROVIDER.replace("tries", "__tries")),
    ],
)
def test_invalid_validation_context(api, client, provider):
    item = pair()
    for snapshot in (item.base, item.head):
        snapshot.files["test_lib.py"] = client
        snapshot.files["lib.py"] = provider
    item.head.files["lib.py"] += "        self.finished = True\n"
    report = analyze(item)
    assert TEST in {r.symbol for r in report.recommendations}
    assert TEST not in api.diagnose(item, report)


@pytest.mark.parametrize(
    "file, before, after",
    [
        ("lib.py", "    def other(self, n=1): pass\n", "    def other(self, n=2): pass\n"),
        ("test_lib.py", "def test_other(n=1): pass\n", "def test_other(n=2): pass\n"),
        ("lib.py", "", "    def other(self, n=1): pass\n"),
        ("test_lib.py", "", "def test_other(n=1): pass\n"),
        ("lib.py", "", "    def other(self, cls: Optional['!']): pass\n"),
        ("lib.py", "", "    def other(self, cls: Optional[Final[int]]): pass\n"),
        ("lib.py", "", "    def other(self, self): pass\n"),
        ("lib.py", "    mode = 1\n", "    mode: Optional[int] = 1\n"),
        ("test_lib.py", "", "def test_other(): Plan.__init__ = replacement\n"),
        ("test_lib.py", "", "def test_other(): setattr(Plan, '__init__', replacement)\n"),
    ],
)
def test_independent_registration_edits(api, file, before, after):
    item = pair()
    for snapshot, suffix in ((item.base, before), (item.head, after)):
        snapshot.files[file] = (
            "from typing import Optional, Final\n" + snapshot.files[file] + suffix
        )
    report = analyze(item)
    notes = api.diagnose(item, report)
    assert not api.decide(item, report, notes, {})[TEST]["withheld"]
