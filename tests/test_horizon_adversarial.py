"""Bilateral negative controls. Every fixture below is inert Python source data."""

import copy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

TEST = "tests/test_flow.py"
SID = TEST + "::Flow.test_invalid"
TARGET = "core.py::convert"
STORE = TEST + "::test_store"
WRITER = "src/books/io.py::save"
SIDES = ("base", "head", "both")


@pytest.fixture
def rules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_annotations, horizon_cut

    return horizon_cut, horizon_annotations


def dispatch():
    return AnalysisRequest.model_validate(
        {
            key: dict(
                files={
                    "core.py": f"""def convert(data):
    return {code}

def route(data, option='ok'):
    if option not in ('ok',):
        raise ValueError('unknown')
    return convert(data)
""",
                    TEST: """import unittest
from core import route as send

class Flow(unittest.TestCase):
    def setUp(self):
        self._payload = {}

    def test_invalid(self):
        send(self._payload, 'bad')
        send(self._payload, 'ok')
""",
                }
            )
            for key, code in (("base", 1), ("head", 2))
        }
    )


def postponed():
    return AnalysisRequest.model_validate(
        {
            key: dict(
                files={
                    "src/books/__init__.py": "from .io import save\n",
                    "src/books/io.py": f"""from __future__ import annotations
from typing import {kind}
def save(fp: {annotation}):
    return 0
""",
                    TEST: """import books as inventory
def test_store():
    inventory.save(None)
""",
                }
            )
            for key, kind, annotation in (
                ("base", "IO", "IO[bytes]"),
                ("head", "BinaryIO", "BinaryIO"),
            )
        }
    )


def reject(rule, pair, sid, target, side, path, old, new):
    claim = rule.prove(pair, sid, target)
    assert claim
    for key in ("base", "head") if side == "both" else [side]:
        files = getattr(pair, key).files
        original = files.get(path, "")
        files[path] = original.replace(old, new, 1) if old else original + new
        assert files[path] != original
    assert rule.prove(pair, sid, target) is None
    with pytest.raises(ValueError):
        rule.verify(pair, sid, target, claim)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize(
    "path,old,new",
    [
        ("core.py", "", "    yield 1\n"),
        ("core.py", "raise ValueError('unknown')", "raise ValueError(convert(data))"),
        ("core.py", "option not in", "option in"),
        ("core.py", "if option", "if convert(data) and option"),
        ("core.py", "return convert(data)", "convert = other\n    return convert(data)"),
        (TEST, "'bad'", "'ok'"),
        (TEST, "'bad'", "send({}, 'ok')"),
        (TEST, "'bad'", "'bad' if True else send({}, 'ok')"),
        (TEST, "self._payload = {}", "self._payload = send({}, 'ok')"),
        (TEST, "", "from core import convert as setup_module\n"),
        (TEST, "", "from core import convert as teardown_module\n"),
        (TEST, "", "from core import convert as pytest_plugins\n"),
        (TEST, "", "        def send(): pass\n"),
        ("setup.py", "", "from core import convert\nconvert({})\n"),
        ("setup.py", "", "from distutils.core import setup\nsetup(cmdclass=custom())\n"),
    ],
)
def test_dispatch_retained(rules, side, path, old, new):
    reject(rules[0], dispatch(), SID, TARGET, side, path, old, new)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize(
    "path,text",
    [
        (TEST, "from books.io import BinaryIO as read\n"),
        (TEST, "from books.io import IO as read\n"),
        (TEST, "from books.io import save as setup_module\n"),
        (TEST, "pytest_plugins = ['observer']\n"),
        (TEST, "def setup_function(): pass\n"),
        (TEST, "reader = inventory.io\n"),
        (TEST, "observed = '{0.BinaryIO}'.format(inventory.io)\n"),
        (TEST, "from typing import sys as runtime\n"),
        (TEST, "import books as other\nother.save = unknown\n"),
        (TEST, "from . import inventory as other\n"),
        (TEST, "from books.io import __dict__ as table\n"),
        ("src/books/__init__.py", "from .io import BinaryIO as other\n"),
        ("src/books/io.py", "def IO(): pass\n"),
        ("src/books/io.py", "from . import io as reader\n"),
        ("src/books/io.py", "save = lambda fp: fp\n"),
        ("tests/typing.py", "pass\n"),
    ],
)
def test_annotation_retained(rules, side, path, text):
    reject(rules[1], postponed(), STORE, WRITER, side, path, "", text)


@pytest.mark.parametrize("side", ["before", "after"])
def test_verifiers_do_not_trust_inference_or_detached_witnesses(rules, side, monkeypatch):
    cut, annotations = rules
    for rule, pair, sid, target, helpers in [
        (cut, dispatch(), SID, TARGET, ("premises", "first_call", "arguments")),
        (annotations, postponed(), STORE, WRITER, ("side", "delta", "clients")),
    ]:
        claim = rule.prove(pair, sid, target)
        assert claim
        for helper in ("prove", *helpers):
            monkeypatch.setattr(rule, helper, None)
        rule.verify(pair, sid, target, claim)
        forged = copy.deepcopy(claim)
        if rule is cut:
            # Move the argument and bypass to the later, non-rejecting call.
            for step in forged[side]["steps"]:
                if step["phase"] in {"argument", "bypass"}:
                    step["site"][0] += 1
                    step["site"][2] += 1
                    step["site"][3] -= 1
        else:
            provider = next(p for p in forged[side]["providers"] if p["path"] == TEST)
            provider["site"] = forged[side]["steps"][0]["site"]
        assert forged != claim
        with pytest.raises(ValueError):
            rule.verify(pair, sid, target, forged)
