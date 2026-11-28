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


FORMATTING_PARSER = PARSER.replace(
    "def parse_xml(document, disable_entities=True, expat=builtin_parser):",
    """class Handler:
    def __init__(self, namespace_separator=":", force_cdata=False, xml_attribs=True,
                 dict_constructor=dict):
        self.force_cdata = force_cdata
        self.xml_attribs = xml_attribs
        self.dict_constructor = dict_constructor
        self.item = None
        self.data = ""

    def start(self, name, attrs):
        if self.xml_attribs:
            attrs = self.dict_constructor(attrs)
        else:
            attrs = None
        self.item = attrs

    def end(self, name):
        data = self.data
        item = self.item
        if data and self.wrap_text(name, data) and item is None:
            item = self.dict_constructor()
        self.item = item

    def text(self, data):
        self.data = data

    def wrap_text(self, key, value):
        if not self.force_cdata:
            return False
        if isinstance(self.force_cdata, bool):
            return self.force_cdata
        return self.force_cdata(key, value)

def parse_xml(document, disable_entities=True, expat=builtin_parser, namespace_separator=":",
              **kwargs):
    handler = Handler(namespace_separator=namespace_separator, **kwargs)""",
).replace(
    "    parser.StartElementHandler = lambda name, attrs: None\n"
    "    parser.EndElementHandler = lambda name: None\n"
    "    parser.CharacterDataHandler = lambda data: None",
    """    parser.StartElementHandler = handler.start
    parser.EndElementHandler = handler.end
    parser.CharacterDataHandler = handler.text""",
)
FORMATTING_HEAD = FORMATTING_PARSER.replace("lambda *args: None", "lambda *args: False")


@pytest.mark.parametrize(
    ("name", "call"),
    [
        ("test_force_cdata", 'parse_xml("<a>data</a>", force_cdata=True)'),
        ("test_skip_attrib", "parse_xml(\"<a href='xyz'/>\", xml_attribs=False)"),
    ],
)
def test_exact_formatting_options_bypass_declaration_handlers(name, call):
    report = run(
        f"def {name}(): {call}\n",
        base=FORMATTING_PARSER,
        head=FORMATTING_HEAD,
    )
    assert not report.recommendations
    edge = next(
        e
        for e in report.edges
        if e.source == f"test_use.py::{name}" and e.target == "core.py::parse_xml"
    )
    assert edge.kind == "call" and edge.before and edge.after


@pytest.mark.parametrize(
    "call",
    [
        'parse_xml("<a/>", force_cdata=flag)',
        'parse_xml("<a/>", xml_attribs=0)',
        'parse_xml("<a/>", force_cdata=1)',
        'parse_xml("<a/>", force_cdata=False)',
        'parse_xml("<a/>", xml_attribs=True)',
        'parse_xml("<a/>", force_cdata=not False)',
        'parse_xml("<a/>", **{"force_cdata": True})',
        'parse_xml("<a/>", xml_attribs=False, expat=custom)',
        'parse_xml("<a/>", xml_attribs=False, postprocessor=callback)',
        'parse_xml("<a/>", force_cdata=True, cdata_key="text")',
        "parse_xml(stream, force_cdata=True)",
        'parse_xml("<a><!-- note --></a>", force_cdata=True)',
        'parse_xml("<a/>", force_cdata=True); parse_xml(stream)',
    ],
)
def test_formatting_options_retain_unproved_calls(call):
    report = run(f"def test_keep(): {call}\n", base=FORMATTING_PARSER, head=FORMATTING_HEAD)
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize(
    "body_change",
    [
        ("self.force_cdata = force_cdata", "self.force_cdata = not force_cdata"),
        ("self.xml_attribs = xml_attribs", "self.xml_attribs = bool(xml_attribs)"),
        ("self.data = data", "self.data = data if self.force_cdata else ''"),
        ("self.data = data", "observe(self)"),
        ("return self.force_cdata", "return bool(self.force_cdata)"),
        ("attrs = None", "attrs = self.dict_constructor()"),
        ("dict_constructor=dict", "dict_constructor=custom"),
    ],
)
def test_formatting_options_retain_unproved_handler(body_change):
    source = FORMATTING_PARSER.replace(*body_change)
    report = run(
        'def test_keep(): parse_xml("<a>data</a>", xml_attribs=False, force_cdata=True)\n',
        base=source,
        head=source.replace("lambda *args: None", "lambda *args: False"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


def test_combined_formatting_and_default_calls_are_proved_independently():
    report = run(
        "def test_skip():\n"
        '    parse_xml("<a>text</a>")\n'
        '    parse_xml("<a>text</a>", force_cdata=True, xml_attribs=False)\n',
        base=FORMATTING_PARSER,
        head=FORMATTING_HEAD,
    )
    assert not report.recommendations


def test_formatting_proof_cannot_borrow_a_binding_from_other_revision():
    report = run(
        'def test_keep(): parse_xml("<a/>", force_cdata=True)\n',
        base=FORMATTING_PARSER,
        head=FORMATTING_HEAD.replace(
            "self.force_cdata = force_cdata", "self.force_cdata = not force_cdata"
        ),
    )
    assert report.recommendations[0].path_revision == "both"


def test_formatting_keeps_separate_changed_dependency():
    body = (
        "from other import changed\n"
        "def test_both():\n"
        '    parse_xml("<a/>", xml_attribs=False)\n'
        "    return changed()\n"
    )
    source = "from core import parse_xml\n" + body
    request = AnalysisRequest(
        base=Snapshot(
            files={
                "core.py": FORMATTING_PARSER,
                "test_use.py": source,
                "other.py": "def changed(): return 1",
            }
        ),
        head=Snapshot(
            files={
                "core.py": FORMATTING_HEAD,
                "test_use.py": source,
                "other.py": "def changed(): return 2",
            }
        ),
    )
    report = analyze(request)
    validate_report(request, report)
    assert report.recommendations[0].evidence_path == [
        "test_use.py::test_both",
        "other.py::changed",
    ]


def test_formatting_requires_normal_callbacks_on_the_proved_handler():
    source = FORMATTING_PARSER.replace(
        "parser.CharacterDataHandler = handler.text",
        "parser.CharacterDataHandler = lambda data: parser.DefaultHandler(data)",
    )
    report = run(
        'def test_keep(): parse_xml("<a>data</a>", force_cdata=True)\n',
        base=source,
        head=source.replace("lambda *args: None", "lambda *args: False"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


ATTR_PREFIX_PARSER = """\
from xml.parsers import expat as builtin_parser

class Handler:
    def __init__(self, namespace_separator=":", xml_attribs=True, item_depth=0,
                 attr_prefix="@", namespaces=None, postprocessor=None, dict_constructor=dict):
        self.xml_attribs = xml_attribs
        self.item_depth = item_depth
        self.attr_prefix = attr_prefix
        self.namespaces = namespaces
        self.postprocessor = postprocessor
        self.dict_constructor = dict_constructor
        self.namespace_declarations = dict_constructor()
        self.path = []
        self.stack = []
        self.item = None
        self.data = []

    def normalize_name(self, full_name):
        if self.namespaces is None:
            return full_name
        return self.namespaces[full_name]

    def normalize_attrs(self, attrs):
        if isinstance(attrs, dict):
            return attrs
        return self.dict_constructor(zip(attrs[0::2], attrs[1::2]))

    def start(self, full_name, attrs):
        name = self.normalize_name(full_name)
        attrs = self.normalize_attrs(attrs)
        if self.namespace_declarations:
            if not attrs:
                attrs = self.dict_constructor()
            attrs['xmlns'] = self.namespace_declarations
            self.namespace_declarations = self.dict_constructor()
        self.path.append((name, attrs or None))
        if len(self.path) >= self.item_depth:
            self.stack.append((self.item, self.data))
            if self.xml_attribs:
                attr_entries = []
                for key, value in attrs.items():
                    key = self.attr_prefix + self.normalize_name(key)
                    if self.postprocessor:
                        entry = self.postprocessor(self.path, key, value)
                    else:
                        entry = (key, value)
                    if entry:
                        attr_entries.append(entry)
                attrs = self.dict_constructor(attr_entries)
            else:
                attrs = None
            self.item = attrs or None
            self.data = []

    def end(self, name):
        self.path.pop()

    def text(self, data):
        self.data.append(data)

    def namespace(self, prefix, uri):
        self.namespace_declarations[prefix or ''] = uri

def parse_xml(document, disable_entities=True, expat=builtin_parser, namespace_separator=":",
              process_namespaces=False, **kwargs):
    handler = Handler(namespace_separator=namespace_separator, **kwargs)
    parser = expat.ParserCreate()
    parser.StartElementHandler = handler.start
    parser.EndElementHandler = handler.end
    parser.CharacterDataHandler = handler.text
    parser.StartNamespaceDeclHandler = handler.namespace
    if disable_entities:
        parser.DefaultHandler = lambda data: None
        parser.EntityDeclHandler = lambda *args: None
    return parser.Parse(document, True)
"""
ATTR_PREFIX_HEAD = ATTR_PREFIX_PARSER.replace("lambda *args: None", "lambda *args: False")
ATTR_PREFIX_CALL = 'parse_xml("<a href=\'xyz\'/>", attr_prefix="!")'


def test_attr_prefix_keeps_graph_edge_when_removing_recommendation():
    report = run(
        f"def test_skip(): {ATTR_PREFIX_CALL}\n", base=ATTR_PREFIX_PARSER, head=ATTR_PREFIX_HEAD
    )
    assert not report.recommendations
    edge = next(
        e for e in report.edges if e.source == "test_use.py::test_skip" and e.kind == "call"
    )
    assert edge.target == "core.py::parse_xml"
    assert edge.before and edge.after


@pytest.mark.parametrize(
    "call",
    [
        'parse_xml("<a/>", attr_prefix=flag)',
        'parse_xml("<a/>", attr_prefix=":")',
        'parse_xml("<a/>", attr_prefix=1)',
        'parse_xml("<a/>", **{"attr_prefix": "!"})',
        'parse_xml("<a/>", attr_prefix="!", expat=custom)',
        'parse_xml("<a/>", attr_prefix="!", postprocessor=callback)',
        'parse_xml("<a/>", attr_prefix="!", item_callback=callback)',
        'parse_xml("<a/>", attr_prefix="!", dict_constructor=factory)',
        'parse_xml("<a/>", attr_prefix="!", process_namespaces=True)',
        'parse_xml("<a/>", attr_prefix="!", namespaces=table)',
        'parse_xml("<a/>", attr_prefix="!", xml_attribs=False)',
        """parse_xml("<a xmlns='urn:local'/>", attr_prefix="!")""",
        """parse_xml("<ns:a xmlns:ns='urn:local'/>", attr_prefix="!")""",
        'parse_xml(input_stream, attr_prefix="!")',
        'parse_xml("<a><!-- note --></a>", attr_prefix="!")',
        f'{ATTR_PREFIX_CALL}; parse_xml("<a/>", attr_prefix=other)',
    ],
)
def test_attr_prefix_retains_unproved_calls(call):
    report = run(f"def test_keep(): {call}\n", base=ATTR_PREFIX_PARSER, head=ATTR_PREFIX_HEAD)
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("self.attr_prefix = attr_prefix", "self.attr_prefix = '@'"),
        ("self.path.pop()", "self.path.pop(); self.attr_prefix = '@'"),
        ("self.path.pop()", "self.path.append(self.attr_prefix)"),
        ("self.path.pop()", "self.path.append(self)"),
        (
            "self.path.pop()",
            "self.path.pop(); self.__class__.normalize_name = self.normalize_attrs",
        ),
        ("self.path.pop()", "self.namespace('prefix', 'uri')"),
        ("self.path.pop()", "self.namespaces = {}"),
        (
            "parser.CharacterDataHandler = handler.text",
            "parser.CharacterDataHandler = lambda data: parser.DefaultHandler(data)",
        ),
        ("if self.namespaces is None:", "if self.namespaces is not None:"),
        ("entry = (key, value)", "entry = (value, key)"),
        ("postprocessor=None", "postprocessor=bool"),
    ],
)
def test_attr_prefix_requires_confined_handler_state(old, new):
    base = ATTR_PREFIX_PARSER.replace(old, new)
    report = run(
        f"def test_keep(): {ATTR_PREFIX_CALL}\n",
        base=base,
        head=base.replace("lambda *args: None", "lambda *args: False"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]


def test_attr_prefix_proof_in_only_one_revision_preserves_evidence():
    report = run(
        f"def test_keep(): {ATTR_PREFIX_CALL}\n",
        base=ATTR_PREFIX_PARSER,
        head=ATTR_PREFIX_HEAD.replace("return full_name", "return full_name.upper()"),
    )
    assert [r.symbol for r in report.recommendations] == ["test_use.py::test_keep"]
    assert report.recommendations[0].path_revision == "both"


def test_attr_prefix_keeps_direct_changed_test():
    report = run(
        f"def test_keep(): {ATTR_PREFIX_CALL}\n",
        base=ATTR_PREFIX_PARSER,
        head=ATTR_PREFIX_HEAD,
        after_tests=(
            f"from core import parse_xml\ndef test_keep(): {ATTR_PREFIX_CALL}; assert True\n"
        ),
    )
    assert [r.reason for r in report.recommendations] == ["Test itself changed"]


def test_attr_prefix_keeps_independent_resolved_path():
    source = (
        "from core import parse_xml\nfrom other import changed\n"
        f"def test_both():\n    {ATTR_PREFIX_CALL}\n    return changed()\n"
    )
    request = AnalysisRequest(
        base=Snapshot(
            files={
                "core.py": ATTR_PREFIX_PARSER,
                "test_use.py": source,
                "other.py": "def changed(): return 1",
            }
        ),
        head=Snapshot(
            files={
                "core.py": ATTR_PREFIX_HEAD,
                "test_use.py": source,
                "other.py": "def changed(): return 2",
            }
        ),
    )
    report = analyze(request)
    validate_report(request, report)
    assert report.recommendations[0].evidence_path == [
        "test_use.py::test_both",
        "other.py::changed",
    ]
