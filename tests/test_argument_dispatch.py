"""Development regressions for input-specific reach and independent bypasses."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
EX = "tests/test_examples.py::test_"
TIMED = "tests/test_performance.py::test_complete_json_faster"
CORE = "src/partial_json_parser/core/"
TARGET = CORE + "complete.py::skip_blank"
EXPECTED = {
    EX + name for name in "str arr obj num singletons error consistency consistencies fix".split()
} | {TIMED}


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import argument_engine

    return argument_engine


def sample(name):
    c = json.loads((ROOT / f"datasets/exported-helper-v1/screen/helper_{name}.json").read_bytes())
    return AnalysisRequest.model_validate(c["inputs"]), {
        k: c[k] for k in ("revisions", "review_data", "license")
    }


def test_literal_first(api):
    pair, _ = sample("partial")
    for key in ("base", "head"):
        rows = api.parser.trace(getattr(pair, key), TARGET)
        direct = rows[EX + "fix"]
        assert direct["mask"] == 511
        assert direct["input"] == "[" and direct["index"] == 0 and direct["end_index"] == 1
        assert direct["guard"][1] == 32 and direct["path"][-1] == TARGET
        assert direct["path"][1].endswith("::fix")
        assert not rows[EX + "fix_fast"]["reach"]
        assert rows[EX + "fix_fast"]["returns"] == [128] * 3
        assert {k for k, v in rows.items() if v["reach"]} == EXPECTED
        assert rows[EX + "arr"]["delegate"][1] == 139
        assert rows[EX + "obj"]["delegate"][1] == 155
        assert rows[TIMED]["number"] == 500


@pytest.mark.parametrize(
    ("p", "old", "new", "case"),
    [
        (
            "__init__.py",
            "from .core.complete import fix",
            "from .core.complete import fix\nfix = loads",
            "fix",
        ),
        (
            "__init__.py",
            "from .core.options import *",
            "from .core.options import *\nfrom .other import *",
            "arr",
        ),
        (
            "__init__.py",
            "from .core.complete import fix",
            "if enabled: from .core.complete import fix",
            "fix",
        ),
        ("core/options.py", "ALL = Allow.ALL", "ALL = Allow.ARR", "fix"),
        (
            "core/complete.py",
            "return _fix(json_string",
            "return 0\n    return _fix(json_string",
            "fix",
        ),
        ("core/complete.py", "def _fix(", "_fix = object()\ndef _fix(", "fix"),
        ("core/complete.py", "skip_blank(json_string, 0)", "skip_blank(json_string, 1)", "fix"),
        ("core/myelin.py", "if not tokens or", "if tokens and", "num"),
        ("core/myelin.py", "if STR not in allow and in_string:", "if False:", "arr"),
        ("test_examples.py", 'fix("[")', 'fix("[", mystery)', "fix"),
        ("test_examples.py", 'assert fix("[")', 'fix = other\n    assert fix("[")', "fix"),
        ("test_examples.py", "ARR | STR", "ARR", "arr"),
        ("test_examples.py", "== []", "== [1]", "arr"),
        (
            "test_examples.py",
            "try:\n        res = fix",
            "try:\n        return True\n        res = fix",
            "consistency",
        ),
        ("test_examples.py", "range(ALL + 1)", "range(0)", "consistency"),
        ("test_performance.py", "timeit(lambda: fix(", "schedule(lambda: fix(", "timed"),
        ("test_performance.py", "number=500", "number=0", "timed"),
        ("test_performance.py", "timeit(lambda: fix(", "timeit(lambda: False and fix(", "timed"),
        ("test_performance.py", "from timeit import timeit", "from stub import timeit", "timed"),
        ("test_performance.py", "deep_json(2).map(dumps)", "unknown()", "timed"),
    ],
)
def test_decline(api, p, old, new, case):
    snap = sample("partial")[0].head
    path = ("tests/" if p.startswith("test_") else "src/partial_json_parser/") + p
    assert old in snap.files[path]
    snap.files[path] = snap.files[path].replace(old, new, 1)
    sid = TIMED if case == "timed" else EX + case
    assert not api.parser.trace(snap, TARGET).get(sid, {}).get("reach")


def test_bilateral(api):
    pair, capture = sample("partial")
    engine = api.Experiment(capture=capture)
    result = engine.analyze(pair)
    assert set(engine.added) == EXPECTED
    assert all(
        r.path_revision == "both" and r.evidence_path[-1] == TARGET for r in result.recommendations
    )
    assert engine.orders["combined"] == sorted(EXPECTED)
    engine.validate()
    engine.ledger[EX + "arr"]["after"]["mask"] = 0
    with pytest.raises(ValueError):
        engine.validate()


def test_one_sided(api):
    pair, _ = sample("partial")
    pair.head.files["tests/test_examples.py"] = pair.head.files["tests/test_examples.py"].replace(
        'fix("[")', 'fix("[", unknown)'
    )
    engine = api.Experiment()
    engine.analyze(pair)
    assert EX + "fix" not in engine.added
    engine.validate()


@pytest.mark.parametrize(("name", "n", "keep"), [("readsql", 2, 2), ("poyo", 4, 2)])
def test_bypass(api, name, n, keep):
    pair, capture = sample(name)
    old = api.Experiment()
    old.analyze(pair)
    assert not old.removed
    engine = api.Experiment(capture=capture)
    engine.analyze(pair)
    engine.validate()
    assert len(engine.removed) == n
    assert len(engine.orders["combined"]) == keep
    for sid in engine.removed:
        assert all(engine.ledger[sid][s]["bypass"] for s in ("before", "after"))
        assert sid not in engine.orders[name]
        assert sid in engine.orders["parser"]
    if name == "poyo":
        assert all(
            "multiline" in s or s.endswith("::test_parse_string") for s in engine.orders["combined"]
        )
    else:
        assert all("test_read_file_wrap" in s for s in engine.orders["combined"])
    engine.ledger.clear()
    with pytest.raises(ValueError):
        engine.validate()


@pytest.mark.parametrize(
    ("case", "suffix", "old", "new"),
    [
        ("readsql", "test_files.py", "nothing=True", "nothing=False"),
        (
            "readsql",
            "test_files.py",
            "example = test_read_python_multifile()",
            "rsql.read_file('x')\n    example = test_read_python_multifile()",
        ),
        ("readsql", "test_files.py", "multifile1_example.py", "multifile1_example.sql"),
        (
            "readsql",
            "timing.py",
            "ts = time()",
            "f.__globals__['read_file']('x')\n        ts = time()",
        ),
        (
            "readsql",
            "parse_args.py",
            "paths = args.path",
            "args.nothing=False\n    paths = args.path",
        ),
        (
            "readsql",
            "__main__.py",
            "lines = read_python_file(path",
            "read_file(path)\n            lines = read_python_file(path",
        ),
        (
            "readsql",
            "__main__.py",
            "def read_regexes():",
            "def read_regexes():\n    read_file('x')",
        ),
        ("poyo", "test_parser.py", "@pytest.fixture", "@pytest.fixture(autouse=True)"),
        ("poyo", "test_parser.py", "return fh.read()", "return fh.read() + '>'"),
        ("poyo", "poyo/parser.py", "self.source = source", "self.source = source + '>'"),
        ("poyo", "poyo/parser.py", "(LIST, self.parse_list)", "(LIST, self.parse_multiline_str)"),
        ("poyo", "poyo/patterns.py", "[>|]", "[a-z]"),
        ("poyo", "poyo/__init__.py", "import logging", "import logging\nsetup()"),
        ("poyo", "test_parser.py", "import codecs", "import codecs\ndef pytest_configure(): pass"),
    ],
)
def test_no_independent_path(api, case, suffix, old, new):
    pair, capture = sample(case)
    snap = pair.head
    path = next(p for p in snap.files if p.endswith(suffix))
    assert old in snap.files[path]
    snap.files[path] = snap.files[path].replace(old, new, 1)
    assert not api.bypass.inspect(
        snap, case, capture["revisions"]["head"]["receipt"], capture["review_data"]["head"]
    )


def test_missing_text(api):
    pair, capture = sample("poyo")
    capture["review_data"]["head"]["tests/lists.yml"] = "missing"
    with pytest.raises(ValueError):
        api.Experiment(capture=capture).analyze(pair)


def test_removed_never_restored(api):
    assert api.proposals({"x": 1, "y": 2, "z": 3}, {"x"}, {"y"}) == {"z": 3}


@pytest.mark.parametrize(
    ("literal", "suffix", "kwargs", "expected"),
    [
        ("'!ok'", "", "", True),
        ("'?ok'", "", "", False),
        ("'!ok'", "", " , enabled=False", False),
        ("'!ok'", "send = unknown\n", "", False),
        ("'!ok'", "", " , enabled=external", False),
        ("'!ok'", "from somewhere import *\n", "", False),
        ("unknown", "", "", False),
    ],
)
def test_any_package(api, literal, suffix, kwargs, expected):
    def snapshot(n):
        return dict(
            files={
                "example/__init__.py": "from .route import send\n",
                "example/route.py": f"def send(s, enabled=True):\n"
                " if not enabled or not s.startswith('!'): return None\n"
                f" return convert(s)\ndef convert(s):\n return s + '{n}'\n",
                "test_plain.py": f"from example import *\n{suffix}def test_send():\n"
                f" assert send({literal}{kwargs})\n",
            }
        )

    request = AnalysisRequest(base=snapshot(1), head=snapshot(2))

    def trace(snap):
        return api.literal.trace(snap, "example/route.py::convert")

    assert bool(trace(request.head).get("test_plain.py::test_send", {}).get("reach")) == expected
    engine = api.Experiment()
    engine.analyze(request)
    engine.validate()
    if expected:
        assert engine.ledger["test_plain.py::test_send"]["before"]["reach"]


def test_independent_dependency_veto(api):
    pair, capture = sample("readsql")
    engine = api.Experiment(capture=capture)
    engine.analyze(pair)
    s = next(iter(engine.removed))
    report = engine.parent.report
    edge = next(
        e for e in report.edges if e.source.endswith("::read_python_file") and e.kind == "call"
    )
    extra = edge.model_copy(update={"target": "readsql/__main__.py::read_file"})
    report = report.model_copy(update={"edges": [*report.edges, extra]})
    assert not api.independent(report, s, "readsql", engine.ledger[s])


@pytest.mark.parametrize(
    ("p", "old", "new"),
    [
        ("core/options.py", "ARR = auto()", "ARR = STR"),
        (
            "core/myelin.py",
            "def is_escaped(index: int):",
            "def is_escaped(index: int = terminate()):",
        ),
        ("core/complete.py", "    i = skip_blank(json_string, 0)", "    return None"),
    ],
)
def test_unsupported_eager_setup(api, p, old, new):
    snap = sample("partial")[0].head
    key = "src/partial_json_parser/" + p
    assert old in snap.files[key]
    snap.files[key] = snap.files[key].replace(old, new)
    assert not api.parser.trace(snap, TARGET).get(EX + "arr", {}).get("reach")


@pytest.mark.parametrize(
    ("kind", "file", "addition"),
    [
        ("readsql", "tests/__init__.py", "from plugin import hook"),
        ("readsql", "tests/test_strings.py", "pytest_plugins = ['plugin']"),
        ("readsql", "tests/timing.py", "def extra(): return rsql.read_file('x')"),
        ("poyo", "tests/test_patterns.py", "import plugin"),
        ("poyo", "src/poyo/_nodes.py", "from .parser import parse_string\nparse_string('x: >')"),
        ("poyo", "src/poyo/parser.py", "_Parser.find_match = other"),
        ("poyo", "tests/test_parser.py", "pytest_plugins = ['shim']"),
    ],
)
def test_import_and_collection_closure(api, kind, file, addition):
    pair, capture = sample(kind)
    rev = pair.head
    rev.files[file] += "\n" + addition + "\n"
    assert not api.bypass.inspect(
        rev, kind, capture["revisions"]["head"]["receipt"], capture["review_data"]["head"]
    )


def test_local_witness_preparation(api, monkeypatch):
    pair, capture = sample("partial")
    calls = []
    original = api.package_engine.functions

    def count(snapshot, paths):
        calls.append((id(snapshot), tuple(paths)))
        return original(snapshot, paths)

    monkeypatch.setattr(api.package_engine, "functions", count)
    engine = api.Experiment(capture=capture)
    engine.analyze(pair)
    assert len(calls) == len(set(calls))
    n = len(calls)
    engine.validate()
    assert len(calls) > n
    cold = api.Experiment(capture=capture, cold=True)
    assert api.budget.stable_digest(cold.analyze(pair)) == api.budget.stable_digest(engine.report)
    assert engine.ledger == cold.ledger
    pair.head.files[CORE + "complete.py"] = pair.head.files[CORE + "complete.py"].replace(
        "i = skip_blank(json_string, 0)", "i = 1"
    )
    assert not api.parser.trace(pair.head, TARGET)


def test_unverified_site_into_same_dispatcher(api):
    pair, capture = sample("readsql")
    engine = api.Experiment(capture=capture)
    engine.analyze(pair)
    report = engine.parent.report
    inner = next(k for k in engine.removed if "." in k.partition("::")[2])
    alt = next(e for e in report.edges if e.source == inner and e.kind == "call")
    altered = alt.model_copy(update={"source": "readsql/__main__.py::read_python_file"})
    report = report.model_copy(update={"edges": [*report.edges, altered]})
    assert not api.independent(report, inner, "readsql", engine.ledger[inner])
