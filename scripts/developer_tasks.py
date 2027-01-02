"""Original, inert Python examples for a local testing-decision experiment."""

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest, Snapshot
from codeimpact.real_evaluate import require

# Keys and rationales belong to the facilitator. Only public_task output goes to participants.
CASES = {
    "parcel": {
        "title": "Parcel fees",
        "path": "delivery.py",
        "before": "        return 5",
        "after": "        return 8",
        "files": {
            "delivery.py": """def fee(weight, pickup=False):
    if pickup:
        return 0
    if weight >= 10:
        return 5
    return 2


def quote(weight, items):
    return items + fee(weight)
""",
            "test_delivery.py": """from delivery import fee, quote

def test_collection():
    assert fee(12, pickup=True) == 0

def test_small_box():
    assert fee(9) == 2

def test_receipt():
    assert quote(10, 20) == 25

def test_sample():
    assert quote(1, 5) == 7
""",
        },
        "key": "test_receipt",
        "why": "Weight 10 takes the heavy branch. The receipt changes from 25 to 28.",
    },
    "passes": {
        "title": "Visitor passes",
        "path": "passes.py",
        "before": "    return 3",
        "after": "    return 4",
        "files": {
            "passes.py": """def allowance():
    return 3


def remaining(used):
    return max(0, allowance() - used)


def price(quantity):
    return quantity * 4
""",
            "test_passes.py": """import pytest
from passes import price, remaining

@pytest.fixture
def balance():
    return remaining(5)

def test_invoice():
    assert price(3) == 12

def test_display():
    assert remaining(1) == 2

def test_exhausted(balance):
    assert balance == 0

def test_group():
    assert price(4) == 16
""",
        },
        "key": "test_display",
        "why": "The display rises from 2 to 3. The exhausted fixture stays clamped at zero.",
    },
    "labels": {
        "title": "Label formats",
        "path": "formats.py",
        "before": "    return text.lower()",
        "after": "    return text.upper()",
        "files": {
            "formats.py": """def badge(text):
    return text.lower()


def ticket(text):
    return text.strip()
""",
            "test_formats.py": """from importlib import import_module

def format_as(style, text):
    module = import_module("formats")
    return getattr(module, style)(text)

def test_number():
    assert format_as("badge", "42") == "42"

def test_visitor():
    assert format_as("ticket", " Ada ") == "Ada"

def test_empty():
    assert format_as("badge", "") == ""

def test_team():
    assert format_as("badge", "Ops") == "ops"
""",
        },
        "key": "test_team",
        "why": "Dynamic lookup selects badge. Ops becomes OPS. Digits and empty text stay equal.",
    },
    "rooms": {
        "title": "Room capacity",
        "path": "rooms.py",
        "before": "    return min(requested, 12)",
        "after": "    return min(requested, 15)",
        "files": {
            "rooms.py": """def reserve(requested):
    return min(requested, 12)


def overflow(requested):
    return requested - reserve(requested)
""",
            "test_rooms.py": """from rooms import reserve, overflow

def test_seats():
    assert reserve(12) == 12

def test_waiting():
    assert overflow(8) == 0

def test_limit():
    assert reserve(16) >= 10

def test_spare():
    assert overflow(18) > 0
""",
        },
        "key": "none",
        "why": "Both lower inputs are accepted. The two inequalities hold at both capacities.",
    },
}


def public_task(name, assisted):
    item = CASES[name]
    files, path = item["files"], item["path"]
    old, new = item["before"], item["after"]
    require(files[path].splitlines().count(old) == 1, "Ambiguous edit")
    changed = files[path].replace(old + "\n", new + "\n", 1)
    pair = AnalysisRequest(
        base=Snapshot(files=files), head=Snapshot(files={**files, path: changed}), label=name
    )
    report = analyze(pair)
    validate_report(pair, report)
    tests = [node.name for node in report.nodes if node.kind == "test"]
    require(len(set(tests)) == len(tests) == 4, "Unexpected discovery")
    task = dict(
        id=name,
        title=item["title"],
        files=files,
        path=path,
        before=old,
        after=new,
        choices=tests,
    )
    if assisted:
        edges = {edge.id: edge for edge in report.edges}
        task["advice"] = [
            dict(
                symbol=r.symbol,
                path=r.evidence_path,
                kinds=[edges[e].kind for e in r.evidence_edges],
                revision=r.path_revision,
            )
            for r in report.recommendations
        ]
    return task
