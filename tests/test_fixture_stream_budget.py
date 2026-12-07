"""A fixture recommendation needs a complete, same-revision constructor witness."""

from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).resolve().parents[1] / "datasets/fixture-stream-budget-v1"
TESTS = "test_records.py"
POSITIVE = f"{TESTS}::test_quoted"
FIXTURE = f"{TESTS}::quoted"
INIT = "records.py::Record.__init__"


def pair():
    return AnalysisRequest.model_validate_json((DATA / "snapshot.json").read_bytes())


def run(request):
    report = analyze(request)
    validate_report(request, report)
    return report


def test_literal_fixture_supplies_stream_at_the_branch():
    report = run(pair())
    (rec,) = report.recommendations
    assert rec.evidence_path == [POSITIVE, FIXTURE, INIT]
    assert rec.path_revision == "both" and rec.reason == "Resolved fixture dependency"
    edges = {edge.id: edge for edge in report.edges}
    assert [edges[e].kind for e in rec.evidence_edges] == ["fixture", "call"]
    assert [edges[e].before[0].location.line for e in rec.evidence_edges] == [34, 8]
    assert any(
        edge.source == FIXTURE and edge.target == "records.py::Record" for edge in report.edges
    )


@pytest.mark.parametrize("side,revision", [("base", "after"), ("head", "before")])
def test_unproved_side_cannot_lend_setup_evidence(side, revision):
    request = pair()
    files = getattr(request, side).files
    files[TESTS] = files[TESTS].replace('""tea""', "tea")
    (rec,) = run(request).recommendations
    assert rec.evidence_path == [POSITIVE, FIXTURE, INIT] and rec.path_revision == revision


@pytest.mark.parametrize(
    "path,original,replacement",
    [
        (TESTS, "from io import StringIO", "from adapter import StringIO"),
        (TESTS, "def quoted():", "def quoted(StringIO):"),
        (TESTS, "import pytest", "import pytest\npytest_plugins = ['other']"),
        (TESTS, "@pytest.fixture\ndef quoted", "@pytest.fixture(name='other')\ndef quoted"),
        ("records.py", "class Record:", "class Record(External):"),
        ("records.py", "self.value = value\n", "self.value = value\n        value = other()\n"),
        ("records.py", "class Record:", "len = altered\nclass Record:"),
    ],
)
def test_unknown_binding_or_state_cannot_prove_constructor(path, original, replacement):
    request = pair()
    for snapshot in (request.base, request.head):
        snapshot.files[path] = snapshot.files[path].replace(original, replacement)
    assert not any(
        rec.evidence_path == [POSITIVE, FIXTURE, INIT] for rec in run(request).recommendations
    )


def test_direct_edit_still_wins():
    request = pair()
    request.head.files[TESTS] = request.head.files[TESTS].replace(
        "assert quoted.value", "assert 'x' == quoted.value"
    )
    rec = next(r for r in run(request).recommendations if r.symbol == POSITIVE)
    assert rec.evidence_path == [POSITIVE] and rec.reason == "Test itself changed"


def test_renamed_bindings_and_shared_local_fixture():
    request = pair()
    for side in (request.base, request.head):
        for path, source in list(side.files.items()):
            side.files[path] = (
                source.replace("Record", "Token")
                .replace("self", "obj")
                .replace("value", "text")
                .replace("quoted", "delimited")
            )
        side.files[TESTS] += "\n\ndef test_second(delimited):\n    assert delimited.text\n"
    report = run(request)
    assert {r.symbol for r in report.recommendations} == {
        f"{TESTS}::test_delimited",
        f"{TESTS}::test_second",
    }
    assert all(
        r.evidence_path[1:] == [f"{TESTS}::delimited", "records.py::Token.__init__"]
        for r in report.recommendations
    )


def test_unquoted_test_keeps_independent_test_module_path():
    request = pair()
    request.base.files[TESTS] += "\nMARK = 'old'\n"
    request.head.files[TESTS] += "\nMARK = 'new'\n"
    report = run(request)
    sid = f"{TESTS}::test_plain"
    assert next(r for r in report.recommendations if r.symbol == sid).evidence_path == [
        sid,
        f"{TESTS}::<module>",
    ]


def test_untaken_else_only_edit_does_not_gain_a_quote_witness():
    request = pair()
    source = request.base.files["records.py"]
    request.head.files["records.py"] = source + "        else:\n            self.value = 'other'\n"
    assert not any(
        r.evidence_path == [POSITIVE, FIXTURE, INIT] for r in run(request).recommendations
    )
