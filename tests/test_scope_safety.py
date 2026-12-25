"""Independent source-only checks for routes omitted by the frozen closure proof."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_wrapper.py"
MIXIN = CLIENT + "::DecoratorTestMixin.test_decorator"
ZERO = CLIENT + "::CacheWrapperTest.test_zero_size_cache_decorator"
DISABLED = CLIENT + "::NoneWrapperTest.test_decorator"
EXCLUSIONS = {MIXIN, ZERO, DISABLED}


@pytest.fixture
def pair():
    data = ROOT / "datasets/formatter-exports-v1/cachetools_locked.json"
    return AnalysisRequest.model_validate(json.loads(data.read_bytes())["inputs"])


@pytest.fixture
def analyze(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import scope_safety, transfer_reference

    def run(request):
        engine = scope_safety.Experiment()
        report = engine.analyze(request, **transfer_reference.settings()[0])
        assert EXCLUSIONS <= set(engine.orders["http"])
        return {r.symbol for r in report.recommendations}

    return run


def test_original_closures_and_locked_siblings(pair, analyze):
    kept = analyze(pair)
    assert EXCLUSIONS.isdisjoint(kept)
    assert {MIXIN + "_lock", ZERO + "_lock"} <= kept


def test_cross_module_receivers_can_enter_the_locked_branch(pair, analyze):
    for snap in (pair.base, pair.head):
        snap.files["tests/test_extra.py"] = """
import threading
import unittest
import cachetools
from tests.test_wrapper import DecoratorTestMixin, NoneWrapperTest, CacheWrapperTest

def write():
    cachetools.cached({}, lock=threading.Lock())(lambda x: x)(1)

class OtherTest(unittest.TestCase, DecoratorTestMixin):
    def cache(self, minsize):
        write()
        return {}

class AlternateNoneTest(NoneWrapperTest):
    def setUp(self):
        write()

class AlternateCacheTest(CacheWrapperTest):
    def setUp(self):
        write()
"""
    # Each inherited definition has one stable ID across all its receivers.
    assert EXCLUSIONS <= analyze(pair)


@pytest.mark.parametrize("assertion, key", [("assertIn", 0), ("assertNotIn", 1)])
def test_disabled_cache_membership_still_evaluates_container(pair, analyze, assertion, key):
    for snap in (pair.base, pair.head):
        # With no cache local, a non-name expression cannot denote that local.
        snap.files[CLIENT] += f"""
        self.{assertion}(cachetools.keys.hashkey({key}), helper())

def helper():
    import threading
    cachetools.cached({{}}, lock=threading.Lock())(lambda x: x)(1)
    return {{(0,)}}
"""
    assert DISABLED in analyze(pair)


@pytest.mark.parametrize(
    "read",
    [
        "sys.exc_info()[2].tb_lineno",
        "sys.exc_info()[2].tb_frame.f_code.co_firstlineno",
        "sys.exc_info()[2]",
        "sys.exc_info",
        "sys.exc_info()[2].tb_frame.f_globals['test_sibling'](1)",
    ],
)
def test_source_location_or_frame_escape(monkeypatch, read):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import scope_safety, transfer_reference

    left = """import pytest
import sys

def test_sibling():
    assert 2

def test_peer():
    try:
        raise ValueError
    except ValueError:
        assert OBSERVE
""".replace("OBSERVE", read)
    right = left.replace(
        "def test_sibling():\n    assert 2",
        '@pytest.mark.parametrize("n", [1,2])\ndef test_sibling(n):\n    assert n',
    )
    data = AnalysisRequest(
        base={"files": {"test_math.py": left}}, head={"files": {"test_math.py": right}}
    )
    engine = scope_safety.Experiment()
    engine.analyze(data, **transfer_reference.settings()[0])
    engine.validate()
    assert "test_math.py::test_peer" in engine.orders["combined"]


@pytest.mark.parametrize("mutation", ["wildcard", "invalid", "alias", "computed"])
def test_incomplete_snapshot_proof_keeps_original(pair, analyze, mutation):
    for snap in (pair.base, pair.head):
        if mutation == "invalid":
            snap.files["cachetools/decorators.py"] += (
                "\ndef other():\n    " + ("break" if snap is pair.head else "return 1") + "\n"
            )
        elif mutation == "computed":
            snap.files["tests/extra.py"] = (
                "from importlib import import_module as fetch\n"
                "class Child(fetch('tests.test_wrapper').NoneWrapperTest): pass\n"
            )
        elif mutation == "alias":
            snap.files["tests/elsewhere.py"] = (
                "from . import test_wrapper as alt\nclass Child(alt.NoneWrapperTest): pass\n"
            )
        else:
            snap.files["tests/elsewhere.py"] = "from tests.test_wrapper import *\n"
    assert EXCLUSIONS <= analyze(pair)


@pytest.mark.parametrize("member", ["__repr__", "maxsize"])
def test_failed_assertion_can_format_the_receiver(pair, analyze, member):
    for snap in (pair.base, pair.head):
        snap.files[CLIENT] = snap.files[CLIENT].replace(
            "hashkey(0), cache)", "hashkey(2), cache)", 1
        )
        path = "cachetools/cache.py"
        if member == "maxsize":
            snap.files[path] = snap.files[path].replace(
                "            self.__maxsize,", "            self.maxsize,"
            )
        snap.files[path] = snap.files[path].replace(
            f"def {member}(self):",
            f"""def {member}(self):
        from .decorators import cached
        import threading
        cached({{}}, lock=threading.Lock())(lambda x: x)(1)""",
        )
    assert MIXIN in analyze(pair)


@pytest.mark.parametrize(
    "body",
    [
        "def helper(object, ns): pass\n    match helper:\n"
        "        case object(__globals__=ns): ns['test_sibling']()",
        "def helper(): unknown=1\n    unknown()",
    ],
)
def test_indirect_globals_or_wrong_lexical_scope(monkeypatch, body):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import scope_safety, transfer_reference

    left = "import pytest\n\ndef test_sibling(): pass\n\ndef test_peer():\n    " + body + "\n"
    right = left.replace(
        "def test_sibling():", '@pytest.mark.parametrize("n", [1,2])\ndef test_sibling(n):'
    )
    pair = AnalysisRequest(
        base={"files": {"test_example.py": left}}, head={"files": {"test_example.py": right}}
    )
    run = scope_safety.Experiment()
    run.analyze(pair, **transfer_reference.settings()[0])
    assert "test_example.py::test_peer" in run.orders["combined"]
