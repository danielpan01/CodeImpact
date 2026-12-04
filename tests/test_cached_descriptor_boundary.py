"""A lazy getter and its eager registration are distinct dependencies."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest, Snapshot

V8 = Path(__file__).parents[1] / "datasets/real-v8"


def recommendations(request):
    report = analyze(request)
    validate_report(request, report)
    return {r.symbol: r for r in report.recommendations}


def test_pinned_repr_and_descriptor_consumers_keep_their_original_evidence():
    case = json.loads((V8 / "cases/classify_cached_key.json").read_bytes())
    rows = recommendations(AnalysisRequest.model_validate(case["request"]))
    archived = json.loads((V8 / "first-result.json").read_bytes())
    expected = archived["evidence"]["classify_cached_key"]["merged"]["recommendations"]
    assert {sid: row.model_dump(mode="json") for sid, row in rows.items()} == {
        row["symbol"]: row for row in expected
    }
    sid = "tests/classify_imports_test.py::test_import_import_repr"
    assert rows[sid].evidence_path == [
        sid,
        "tests/classify_imports_test.py::<module>",
        "classify_imports.py::<module>",
    ]
    assert (rows[sid].path_revision, rows[sid].score) == ("both", 40)


RECORD = """import functools

class Ticket:
    @functools.cached_property
    def serial(self):
        return '42'

    def __str__(self):
        return 'ticket'

    def __repr__(self):
        return str(self)
"""

TESTS = """import pytest
from tickets import Ticket

@pytest.fixture
def sample():
    yield Ticket()

def test_caption(sample):
    assert repr(sample) == 'ticket'

def test_lookup(sample):
    assert sample.serial == '42'
"""


def test_eager_registration_survives_a_getter_free_repr():
    # The test has no target Python pin. Looking up this decorator is new,
    # even though neither construction nor the rendering methods read serial.
    head = Snapshot(files={"tickets.py": RECORD, "test_tickets.py": TESTS})
    base = Snapshot(
        files=head.files | {"tickets.py": RECORD.replace("@functools.cached_property", "@property")}
    )
    assert not recommendations(AnalysisRequest(base=base, head=base))
    rows = recommendations(AnalysisRequest(base=base, head=head))
    for name in ("test_caption", "test_lookup"):
        sid = f"test_tickets.py::{name}"
        assert rows[sid].evidence_path == [sid, "test_tickets.py::<module>", "tickets.py::<module>"]
        assert rows[sid].path_revision == "both"


@pytest.mark.parametrize(
    ("source", "test_source"),
    [
        (RECORD.replace("return 'ticket'", "return self.serial"), TESTS),
        (
            RECORD,
            TESTS.replace(
                "yield Ticket()", "obj = Ticket()\n    assert obj.serial == '42'\n    yield obj"
            ),
        ),
        (
            RECORD,
            TESTS.replace("yield Ticket()", "yield choose(Ticket)()").replace(
                "import pytest", "import pytest\nfrom plugin import choose"
            ),
        ),
        (
            RECORD.replace("@functools.cached_property", "@register").replace(
                "import functools", "from plugin import register"
            ),
            TESTS,
        ),
        (
            RECORD,
            TESTS
            + "\n@pytest.fixture(autouse=True)\ndef warm(sample):\n"
            + "    assert sample.serial == '42'\n",
        ),
        (RECORD.replace("return 'ticket'", "return getattr(self, 'serial')"), TESTS),
        (
            RECORD.replace(
                "class Ticket:", "functools.cached_property = install()\n\nclass Ticket:"
            ),
            TESTS,
        ),
        (
            RECORD.replace(
                "class Ticket:",
                "from plugin import configure\nconfigure(functools)\n\nclass Ticket:",
            ),
            TESTS,
        ),
    ],
    ids=[
        "indirect-read",
        "fixture-reads-key",
        "opaque-receiver",
        "opaque-registration",
        "autouse-reads-key",
        "reflective-read",
        "rebound-registration",
        "escaped-registration",
    ],
)
def test_getter_change_with_unproved_consumer_remains_selected(source, test_source):
    # Hold registration constant and change only the getter body. The separate
    # eager decorator migration cannot mask a missing recommendation here.
    base = Snapshot(files={"tickets.py": source, "test_tickets.py": test_source})
    head = Snapshot(files=base.files | {"tickets.py": source.replace("return '42'", "return '43'")})
    rows = recommendations(AnalysisRequest(base=base, head=head))
    assert {"test_tickets.py::test_caption", "test_tickets.py::test_lookup"} <= rows.keys()
    caption = rows["test_tickets.py::test_caption"]
    assert caption.evidence_path == [
        caption.symbol,
        "test_tickets.py::<module>",
        "tickets.py::<module>",
    ]
    assert (caption.reason, caption.path_revision) == (
        "Conservative module/import dependency",
        "both",
    )


def test_simple_fixture_and_literal_rendering_stay_independent_of_getter_body():
    base = Snapshot(files={"tickets.py": RECORD, "test_tickets.py": TESTS})
    head = Snapshot(files=base.files | {"tickets.py": RECORD.replace("'42'", "'43'")})
    rows = recommendations(AnalysisRequest(base=base, head=head))
    assert set(rows) == {"test_tickets.py::test_lookup"}


def test_independent_explicit_call_keeps_its_stronger_evidence():
    source = TESTS.replace("import pytest", "import pytest\nfrom policy import check").replace(
        "assert repr(sample)", "check()\n    assert repr(sample)"
    )
    files = {"tickets.py": RECORD, "test_tickets.py": source, "policy.py": "def check(): return 1"}
    base = Snapshot(files=files)
    head = Snapshot(
        files=files
        | {
            "tickets.py": RECORD.replace("@functools.cached_property", "@property"),
            "policy.py": "def check(): return 2",
        }
    )
    sid = "test_tickets.py::test_caption"
    row = recommendations(AnalysisRequest(base=base, head=head))[sid]
    assert (row.reason, row.path_revision) == ("Resolved call path", "both")
    assert row.evidence_path == [sid, "policy.py::check"]
