"""Same test-module fallback with and without an independent dependency."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest


@pytest.fixture
def module(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import scope_companion

    return scope_companion


FILE = "test_math.py"
PEER = FILE + "::test_peer"
BASE = """import pytest

def test_peer():
    assert 2 + 3 == 5

def test_other():
    assert 2
"""
HEAD = BASE.replace(
    "def test_other():\n    assert 2",
    '@pytest.mark.parametrize("n", [1, 2])\ndef test_other(n):\n    assert n',
)


def pair(base=BASE, head=HEAD, *, before=None, after=None):
    return AnalysisRequest(
        base={"files": {FILE: base, **(before or {})}},
        head={"files": {FILE: head, **(after or {})}},
    )


def decisions(module, data):
    report = analyze(data)
    saved = report.model_dump(mode="json")
    ledger = module.decide(data, report)
    assert report.model_dump(mode="json") == saved
    assert json.loads(json.dumps(ledger)) == ledger
    return ledger


def removed(module, data):
    return {k for k, v in decisions(module, data).items() if v["remove"]}


def test_literal_registration_preserves_unchanged_peer(module):
    data = pair()
    ledger = decisions(module, data)
    assert {k for k, v in ledger.items() if v["remove"]} == {PEER}
    row = ledger[PEER]
    for side in ("before", "after"):
        assert row[side]["test"] == [FILE, 3, 4]
    assert row["before"]["registration"] == [[FILE, 6, 7]]
    assert row["after"]["registration"] == [[FILE, 6, 8]]
    assert row["competing"] and row["reason"]


def test_added_literal_test_and_async_marker(module):
    def prefix(text):
        return text.replace("def test_peer", "@pytest.mark.asyncio\nasync def test_peer")

    data = pair(prefix(BASE.split("def test_other")[0]), prefix(HEAD))
    assert removed(module, data) == {PEER}


def test_unchanged_package_exports_only_exclude_the_independent_caller(module):
    def client(text):
        return (
            "import helper\n"
            + text.replace("2 + 3", "helper.stable()")
            + """
def test_other_reader():
    assert helper.edited()
"""
        )

    before = {
        "helper/__init__.py": "from helper.math import edited, stable\n",
        "helper/math.py": "def edited(): return 1\ndef stable(): return 5\n",
    }
    after = before | {"helper/math.py": before["helper/math.py"].replace("return 1", "return 2")}
    data = pair(client(BASE), client(HEAD), before=before, after=after)
    assert removed(module, data) == {PEER}
    normal = decisions(module, data)
    for snap in (data.base, data.head):
        snap.files = dict(reversed(snap.files.items()))
    assert decisions(module, data) == normal


@pytest.mark.parametrize(
    "edit",
    [
        "def test_other(n=make_default()):",
        "@register\ndef test_other(n):",
        "def test_other(n: changed()):",
        "def test_other(n) -> dynamic():",
        "def test_other(n, injected):",
        "def test_other(n, request):",
        "def test_other(n, **kw):",
    ],
)
def test_eager_signature_effect_or_unknown_fixture(module, edit):
    assert not removed(module, pair(head=HEAD.replace("def test_other(n):", edit)))


@pytest.mark.parametrize(
    "mark",
    [
        'pytest.mark.parametrize("n", rows)',
        'pytest.mark.parametrize("n", [make()])',
        'pytest.mark.parametrize("n", [1], indirect=True)',
        'pytest.mark.parametrize("n", [1], ids=dynamic)',
        'pytest.mark.parametrize("n,n", [(1,2)])',
        'pytest.mark.parametrize("other", [1])',
        'pytest.mark.parametrize("n", [])',
        'pytest.mark.usefixtures("service")',
        'custom.mark.parametrize("n", [1])',
    ],
)
def test_unsupported_collection(module, mark):
    assert not removed(
        module, pair(head=HEAD.replace('pytest.mark.parametrize("n", [1, 2])', mark))
    )


@pytest.mark.parametrize(
    "extra",
    [
        "class TestActive:\n    value = changed()\n",
        "alias = test_other\n",
        "pytest = replacement\n",
        "def pytest_generate_tests(metafunc): pass\n",
        "def setup_function(f): pass\n",
        "pytestmark = pytest.mark.resource\n",
        "@pytest.fixture(autouse=True)\ndef activate(): pass\n",
        "def register(f): return f\n@register\ndef test_third(): pass\n",
        "from unseen import *\n",
        "from external import exported as alias\n",
        "def test_other(): pass\n",
        "del test_other\n",
    ],
)
def test_independent_effects_on_either_revision(module, extra):
    for a, b in [(BASE + extra, HEAD), (BASE, HEAD + extra), (BASE + extra, HEAD + extra)]:
        assert not removed(module, pair(a, b))


@pytest.mark.parametrize(
    "statement",
    [
        "test_other()",
        "chosen = test_other; chosen()",
        "assert globals()[name]",
        "assert vars()['test_other']",
        "opaque_callback()",
        "assert getattr(pkg, name)()",
        "assert test_other.__annotations__",
        "from helper import alias; alias()",
        "def inner(): return test_other\n    inner()()",
        "assert sorted(dir())",
    ],
)
def test_alternate_dependency_even_if_not_the_winning_path(module, statement):
    def client(text):
        return text.replace("assert 2 + 3 == 5", statement)

    data = pair(client(BASE), client(HEAD))
    assert not removed(module, data)


def test_hidden_helper_chain_and_direct_call_kept(module):
    def client(text):
        return "from lib import invoke\n" + text.replace("2 + 3", "invoke()")

    before = {"lib.py": "def target(): return 5\ndef invoke(): return target()\n"}
    after = {"lib.py": before["lib.py"].replace("return 5", "return 7")}
    data = pair(client(BASE), client(HEAD), before=before, after=after)
    rec = next(r for r in analyze(data).recommendations if r.symbol == PEER)
    assert rec.reason == "Resolved call path"
    assert not removed(module, data)
    before2 = {"lib.py": before["lib.py"].replace("return target()", "f = target; return f()")}
    after2 = {"lib.py": before2["lib.py"].replace("return 5", "return 7")}
    assert not removed(module, pair(client(BASE), client(HEAD), before=before2, after=after2))


@pytest.mark.parametrize(
    "path,source",
    [
        ("conftest.py", "import pytest\n@pytest.fixture(autouse=True)\ndef start(): pass\n"),
        ("conftest.py", "def pytest_collection_modifyitems(items): pass\n"),
        ("lib.py", "@active\ndef other(): pass\n"),
        ("lib.py", "def other(a=setup()): pass\n"),
        ("lib.py", "def other(a: evaluate()): pass\n"),
        ("lib.py", "class Active:\n    effect = run()\n"),
        ("lib.py", "def invalid(\n"),
        ("pytest.py", "def mark(): pass\n"),
    ],
)
def test_unproven_setup_even_if_unchanged(module, path, source):
    files = {path: source}
    assert not removed(module, pair(before=files, after=files))


def test_changed_import_reexport_deleted_and_competing_binding(module):
    sources = {"lib.py": "def active(): return 5\ndef other(): return 6\n"}
    assert not removed(module, pair(before=sources, after={"lib.py": "def other(): return 6\n"}))
    for old, new in [
        ("from lib import active", "from lib import other"),
        ("import lib", "import lib as renamed"),
        ("from lib import active", "from lib import active\nactive = other"),
    ]:
        assert not removed(
            module, pair(before=sources | {"exports.py": old}, after=sources | {"exports.py": new})
        )


def test_preserve_mixed_and_stale_evidence(module):
    data = pair()
    report = analyze(data)
    rec = next(r for r in report.recommendations if r.symbol == PEER)
    rec.path_revision = "mixed"
    assert not module.decide(data, report).get(PEER, {}).get("remove")
    report = analyze(data)
    edge = next(e for e in report.edges if e.source == PEER)
    edge.after[0].location.line = 999
    assert not module.decide(data, report).get(PEER, {}).get("remove")
    report = analyze(data)
    data.head.files[FILE] += "plugin()\n"
    assert not module.decide(data, report).get(PEER, {}).get("remove")


def test_bound_failure_retains_recommendation(module):
    extra = "    assert 1\n" * 10_000
    assert not removed(module, pair(BASE + extra, HEAD + extra))


def test_development_pair_disjoint_factories(module):
    path = Path(__file__).resolve().parents[1] / "datasets/returned-wrappers-v1/backoff_giveup.json"
    data = AnalysisRequest(**json.loads(path.read_bytes())["inputs"])
    drops = removed(module, data)
    assert "tests/test_backoff_async.py::test_on_predicate" in drops
    assert "tests/test_backoff.py::test_on_predicate" in drops
    assert all(s.partition("::")[2].startswith("test_on_predicate") for s in drops)


@pytest.mark.parametrize(
    "head",
    [
        HEAD.replace('"n", [1, 2]', '("n",), [1, 2]'),
        HEAD.replace("assert n", "yield n"),
        HEAD.replace("assert n", "yield from [n]"),
    ],
)
def test_bad_row_shape_and_generator_tests(module, head):
    assert not removed(module, pair(head=head))


@pytest.mark.parametrize(
    "path,source",
    [
        ("helpers/pytest.py", "def mark(): pass\n"),
        ("helpers/asyncio/__init__.py", "def sleep(): pass\n"),
        ("helpers.py", "def helper(x=operator.not_): return x\n"),
        ("helpers.py", "def helper() -> logging.Logger: pass\n"),
        ("helpers.py", "def logging(): pass\ndef f(x=logging.INFO): pass\n"),
    ],
)
def test_hidden_import_and_eager_namespace_hazards(module, path, source):
    files = {path: source}
    assert not removed(module, pair(before=files, after=files))


def test_module_edge_with_another_location_is_not_just_initialization(module):
    data = pair()
    report = analyze(data)
    edge = next(e for e in report.edges if e.source == PEER)
    edge.after.append(edge.after[0].model_copy(update={"text": "Changed data read"}))
    assert not module.decide(data, report).get(PEER, {}).get("remove")


def test_missing_edge_in_the_other_revision_blocks_an_exclusion(module):
    def client(text):
        return "def stable(): return 5\n" + text.replace("2 + 3", "stable()")

    data = pair(client(BASE), client(HEAD))
    report = analyze(data)
    edge = next(e for e in report.edges if e.source == PEER and e.kind == "call")
    edge.before.clear()
    edge.revision = "after"
    assert not module.decide(data, report).get(PEER, {}).get("remove")


def test_stale_capture_cannot_authorize_exclusion(module):
    data = pair()
    report = analyze(data)
    data.head.files[FILE] = HEAD.replace("assert n", "assert n+1")
    assert not module.decide(data, report).get(PEER, {}).get("remove")


@pytest.mark.parametrize(
    "import_line, invocation",
    [
        ("import helper", "helper.unknown()"),
        ("import sys", "sys.setprofile(None)"),
        ("import pytest", "pytest.importorskip('helper')"),
        ("import helper", "hasattr(helper, 'unknown')"),
    ],
)
def test_module_use_needs_a_capture_or_an_explicit_contract(module, import_line, invocation):
    def replace(text):
        return (import_line + "\n" if import_line != "import pytest" else "") + text.replace(
            "assert 2 + 3 == 5", invocation
        )

    files = {"helper.py": "def value(): return 1\n"}
    assert not removed(module, pair(replace(BASE), replace(HEAD), before=files, after=files))
