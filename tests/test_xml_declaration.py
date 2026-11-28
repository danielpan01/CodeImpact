"""The declaration proof uses captured source and inert XML only."""

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest, Snapshot

PARSER = """\
from xml.parsers import expat as builtin_parser

def parse_xml(document, disable_entities=True, expat=builtin_parser):
    parser = expat.ParserCreate()
    parser.StartElementHandler = lambda name, attrs: None
    parser.EndElementHandler = lambda name: None
    parser.CharacterDataHandler = lambda data: None
    if disable_entities:
        parser.DefaultHandler = lambda data: None
        parser.EntityDeclHandler = lambda *args: None
    return parser.Parse(document, True)
"""
HEAD = PARSER.replace("lambda *args: None", "lambda *args: False")


def run(body, *, base=PARSER, head=HEAD, after_tests=None, files=None):
    tests = "from core import parse_xml\n" + body
    request = AnalysisRequest(
        base=Snapshot(files={"core.py": base, "test_use.py": tests, **(files or {})}),
        head=Snapshot(
            files={
                "core.py": head,
                "test_use.py": tests if after_tests is None else after_tests,
                **(files or {}),
            }
        ),
    )
    report = analyze(request)
    validate_report(request, report)
    return report


def test_false_argument_bypasses_changed_block_and_preserves_call_edge():
    report = run(
        'def test_keyword(): parse_xml("<item/>", disable_entities=False)\n'
        'def test_positional(): parse_xml("<item/>", False)\n'
        'def test_unknown(): parse_xml("<item/>", flag())\n'
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_unknown"]
    for name in ("test_keyword", "test_positional"):
        edge = next(
            edge
            for edge in report.edges
            if edge.source == f"test_use.py::{name}" and edge.target == "core.py::parse_xml"
        )
        assert edge.kind == "call" and edge.before and edge.after


def test_literal_events_cannot_reach_changed_handlers():
    report = run(
        "def test_text(): parse_xml(\"<root><item a='value'>plain</item></root>\")\n"
        "def test_local():\n"
        '    data = "<root/>"\n'
        "    parse_xml(data)\n"
        'def test_comment(): parse_xml("<root><!-- note --></root>")\n'
        "def test_unknown(): parse_xml(data())\n"
        'def test_outer_text(): parse_xml(" <root/>")\n'
        'def test_malformed(): parse_xml("<root><item></root>")\n'
        "def test_mixed():\n"
        '    parse_xml("<root/>")\n'
        "    parse_xml(data())\n"
    )
    assert {r.symbol.rsplit("::", 1)[1] for r in report.recommendations} == {
        "test_comment",
        "test_unknown",
        "test_outer_text",
        "test_malformed",
        "test_mixed",
    }


@pytest.mark.parametrize(
    "test_body",
    [
        'parse_xml("<item/>", **options)',
        "parse_xml(*items)",
        'parse_xml("<item/>", gate())',
        'parse_xml("<item/>", disable_entities=False, expat=custom)',
        'parse_xml("<item/>", disable_entities=False, callback=unknown)',
        'parse_xml("<item/>", expat=custom)',
        'parse_xml("<item/>", **{"disable_entities": False})',
        'parse_xml("<item/>", True); parse_xml(flags())',
        'xml = "<item/>"; xml = unknown; parse_xml(xml)',
        'parse_xml("<item/>", False); use(parse_xml)',
    ],
)
def test_unsupported_call_sites_keep_recommendation(test_body):
    report = run("def test_keep(): " + test_body + "\n")
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


@pytest.mark.parametrize(
    "modified",
    [
        PARSER.replace(
            "    if disable_entities:", "    disable_entities = True\n    if disable_entities:"
        ),
        PARSER.replace("    if disable_entities:", "    if check(disable_entities):"),
        PARSER.replace(
            "    return parser.Parse(document, True)", "    return parse_xml(document, True)"
        ),
        PARSER.replace(
            "    parser.CharacterDataHandler = lambda data: None",
            "    parser.CharacterDataHandler = lambda data: parse_xml(data)",
        ),
        PARSER.replace(
            "from xml.parsers import expat as builtin_parser",
            "from xml.parsers import expat as builtin_parser\nbuiltin_parser = custom",
        ),
        PARSER.replace(
            "    parser = expat.ParserCreate()",
            "    expat = custom\n    parser = expat.ParserCreate()",
        ),
        PARSER.replace(
            "from xml.parsers import expat as builtin_parser",
            "from custom import expat as builtin_parser",
        ),
    ],
)
def test_unproved_guard_or_parser_binding_keeps_false_call(modified):
    report = run(
        'def test_keep(): parse_xml("<item/>", False)\n',
        base=modified,
        head=modified.replace("lambda *args: None", "lambda *args: False"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


@pytest.mark.parametrize(
    "modified",
    [
        PARSER.replace("    parser.CharacterDataHandler = lambda data: None\n", ""),
        PARSER.replace(
            "    if disable_entities:", "    maybe_escape(parser)\n    if disable_entities:"
        ),
        PARSER.replace("    if disable_entities:", "    alias = parser\n    if disable_entities:"),
        PARSER.replace(
            "    return parser.Parse(document, True)",
            "    observe(parser.DefaultHandler)\n    return parser.Parse(document, True)",
        ),
        PARSER.replace(
            "lambda data: None\n        parser.EntityDeclHandler",
            "lambda data=initialize(): None\n        parser.EntityDeclHandler",
        ),
    ],
)
def test_literal_xml_requires_proved_registration_and_dispatch(modified):
    report = run(
        'def test_keep(): parse_xml("<item>plain</item>")\n',
        base=modified,
        head=modified.replace("lambda *args: None", "lambda *args: False"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


def test_guard_only_one_side_or_additional_edits_retains_call():
    report = run(
        'def test_keep(): parse_xml("<item/>", disable_entities=False)\n',
        head=HEAD.replace("    return parser.Parse(document, True)", "    return None"),
    )
    assert report.recommendations[0].evidence_path == [
        "test_use.py::test_keep",
        "core.py::parse_xml",
    ]
    assert report.recommendations[0].path_revision == "both"


def test_custom_parser_dependency_and_changed_test_remain():
    report = run(
        'def test_custom(): parse_xml("<item/>", False, expat=custom)\n',
        after_tests="from core import parse_xml\n"
        'def test_custom(): parse_xml("<root/>", False, expat=custom)\n',
    )
    assert report.recommendations[0].reason == "Test itself changed"


def test_independent_resolved_path_survives_declaration_bypass():
    source = (
        "from core import parse_xml\nfrom other import changed\n"
        'def test_both():\n    parse_xml("<item/>", False)\n    return changed()\n'
    )
    request = AnalysisRequest(
        base=Snapshot(
            files={"core.py": PARSER, "test_use.py": source, "other.py": "def changed(): return 1"}
        ),
        head=Snapshot(
            files={"core.py": HEAD, "test_use.py": source, "other.py": "def changed(): return 2"}
        ),
    )
    report = analyze(request)
    validate_report(request, report)
    assert report.recommendations[0].evidence_path == [
        "test_use.py::test_both",
        "other.py::changed",
    ]


def test_deleted_call_retains_before_only_evidence():
    report = run(
        'def test_keep(): parse_xml("<item/>", False)\n',
        after_tests="def test_keep(): pass\n",
    )
    assert report.recommendations[0].reason == "Test itself changed"
    edge = next(
        e
        for e in report.edges
        if e.source == "test_use.py::test_keep" and e.target == "core.py::parse_xml"
    )
    assert edge.before and not edge.after


def test_pytest_collection_hook_leaves_fallback():
    report = run(
        'def test_keep(): parse_xml("<item/>", False)\n',
        files={"conftest.py": "def pytest_collection_modifyitems(items): pass"},
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]
