"""An unreachable mapping write must be proved for every row in both snapshots."""

from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.corpus import CorpusCase
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CASES = ("schema_named_subschema_titles", "schema_null_type")
ARRAY = "test_schema.py::test_json_schema_array"
FACTORY = """
class Envelope:
    def __init__(self, payload, label=None):
        self.payload = payload
        self.label = label

    def render(self, tag):
        result = {}
        if self.payload is None:
            result["kind"] = "old"
        result["value"] = self.payload
        return result
"""
CALLER = """
from pytest import mark
from packet import Envelope

@mark.parametrize("value, expected", [([1], [1]), ([2, 3], [2, 3])])
def test_render(value, expected):
    actual = Envelope(value).render("id")
    assert actual == {"value": expected}
"""
SID = "test_packet.py::test_render"


def rows(request, **options):
    report = analyze(request, **options)
    validate_report(request, report, fixtures=True, equality=True, runtime_imports=True)
    return {r.symbol: r for r in report.recommendations}


def pinned(case):
    return CorpusCase.model_validate_json(Path(f"datasets/real-v7/cases/{case}.json").read_bytes())


def small(before=FACTORY, after=None, test=CALLER):
    if after is None:
        after = before.replace('= "old"', '= "new"')
    return AnalysisRequest.model_validate(
        {
            "base": {"files": {"packet.py": before, "test_packet.py": test}},
            "head": {"files": {"packet.py": after, "test_packet.py": test}},
        }
    )


@pytest.mark.parametrize("case", CASES)
def test_all_array_rows_bypass_guarded_writes(case):
    data = pinned(case)
    previous = rows(data.request, format_directives="hyphenated-alignment")
    assert previous[ARRAY].evidence_path == [
        ARRAY,
        "test_schema.py::<module>",
        "schema/__init__.py::<module>",
    ]
    assert previous[ARRAY].path_revision == "both"
    current = rows(data.request)
    assert ARRAY not in current
    for sid in data.expected_affected:
        assert current[sid] == previous[sid]


@pytest.mark.parametrize("insertion", [False, True])
def test_renamed_renderer_uses_same_guarded_write_rule(insertion):
    after = FACTORY.replace('= "old"', '= "new"')
    if insertion:
        after = FACTORY.replace(
            "        return result",
            '        if self.label:\n            result["title"] = self.label\n'
            "        return result",
        )
    request = small(after=after)
    assert SID in rows(request, format_directives="hyphenated-alignment")
    assert SID not in rows(request)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("([2, 3], [2, 3])", "(None, [])"),
        ("([2, 3], [2, 3])", "(unknown(), [])"),
        ("Envelope(value)", "get_renderer()(value)"),
        ("Envelope(value)", 'Envelope(value, label="visible")'),
        ("from packet import Envelope", "from packet import Envelope\nEnvelope = alternate"),
        ("from pytest import mark", "from pytest import mark\nmark = other"),
        ("    assert actual", "    other_call()\n    assert actual"),
    ],
)
def test_unknown_rows_bindings_and_other_paths_keep_fallback(old, new):
    assert SID in rows(small(test=CALLER.replace(old, new)))


def test_changed_initialization_in_one_revision_keeps_fallback():
    assert SID in rows(
        small(after=FACTORY.replace('= "old"', '= "new"') + "\nconfigure(Envelope)\n")
    )


@pytest.mark.parametrize("case", CASES)
def test_unknown_collection_or_mutation_keeps_array_fallback(case):
    request = pinned(case).request
    request.head.files["test_schema.py"] += (
        "\ndef pytest_collection_modifyitems(items):\n    configure(items)\n"
    )
    assert ARRAY in rows(request)


def test_independent_changed_function_keeps_its_evidence():
    request = small(test=CALLER.replace("    assert actual", "    observe()\n    assert actual"))
    for i, side in enumerate((request.base, request.head)):
        side.files["test_packet.py"] += f"\ndef observe():\n    return {i}\n"
    item = rows(request)[SID]
    assert item.evidence_path == [SID, "test_packet.py::observe"]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    ("case", "old", "new"),
    [
        ("schema_null_type", "([1],", "([None],"),
        (
            "schema_named_subschema_titles",
            "Schema(input_schema).json_schema",
            ('Schema(input_schema, name="public").json_schema'),
        ),
    ],
)
def test_row_reaching_changed_write_retains_recommendation(case, old, new):
    request = pinned(case).request
    for side in (request.base, request.head):
        text = side.files["test_schema.py"]
        start = text.rfind("@mark.parametrize", 0, text.index("def test_json_schema_array"))
        assert old in text[start:]
        side.files["test_schema.py"] = text[:start] + text[start:].replace(old, new, 1)
    assert ARRAY in rows(request)


def test_array_cannot_use_shadowed_eager_constructor():
    request = pinned(CASES[0]).request
    for side in (request.base, request.head):
        side.files["test_schema.py"] = side.files["test_schema.py"].replace(
            "def sorted_dict(", "def Optional(x):\n    return external(x)\n\ndef sorted_dict("
        )
    assert ARRAY in rows(request)


@pytest.mark.parametrize(
    "namespace", ["Schema.__init__.__globals__", 'getattr(Schema.__init__, "__globals__")']
)
def test_shared_schema_mutation_in_another_test_keeps_fallback(namespace):
    request = pinned(CASES[0]).request
    for side in (request.base, request.head):
        side.files["test_schema.py"] += (
            f"\n\ndef test_shared_override():\n    bindings = {namespace}\n"
            '    bindings["Schema"] = configured_schema\n'
        )

    recommendation = rows(request)[ARRAY]
    assert recommendation.path_revision == "both"
    assert recommendation.evidence_path[-1] == "schema/__init__.py::<module>"
