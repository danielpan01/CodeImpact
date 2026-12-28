"""Reproduce independent post-freeze release vetoes using authored source as data."""

import argparse
import json

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    atlas_engine,
    check_prism,
    horizon_engine,
    http_dispatch,
    prism_engine,
    saferunner_engine,
    semantic_inputs,
)
from scripts.scope_study import ROOT, ranges, serialize

REPORTS = ROOT / "reports"


def cached_path(head):
    # CPython 3.12's PurePath.__str__ reads the cached spelling before rebuilding it.
    name, hint = ("IO", "IO[bytes]") if head else ("BinaryIO", "BinaryIO")
    provider = f"""from __future__ import annotations
from typing import {name}
def save(value: {hint}):
    return 2
from pathlib import Path
def snapshot():
    p = Path(__file__).parent / "data.txt"
    p._str = str(Path(__file__).parent / ('io.' + 'py'))
    return open(p).read()
"""
    require(("BinaryIO" in provider) != head, "Missing observation difference")
    return {
        "src/books/__init__.py": "from .io import save, snapshot\n",
        "src/books/io.py": provider,
        "tests/test_work.py": (
            "import books as inventory\ndef test_case():\n"
            "    assert 'BinaryIO' in inventory.snapshot()\n"
        ),
    }


def companion(head):
    # The declaration alone makes assignment to a function attribute possible.
    return {
        "src/notes/__init__.py": "from .values import trim\n",
        "src/notes/values.py": (
            f"def coupon(value):\n    return value + {3 if head else 2}\n"
            "def trim(value):\n    return value\n"
        ),
        "tests/test_values.py": (
            "import pytest\nfrom notes.values import *\n"
            "def test_preview():\n"
            "    assert trim(1) == 1\n"
            "    with pytest.raises(Exception):\n"
            "        test_sizes.index = 1\n"
            + ("def test_sizes():\n    assert coupon(3)\n" if head else "")
        ),
    }


def metaclass(head):
    # The data descriptor on type wins over a same-named staticmethod on Plant.
    return {
        "orchard/flowers.py": f"""__all__ = ['pick']
def count(thing):
    return {2 if head else 1}
class Plant:
    @staticmethod
    def __class__(value):
        return count(value)
def pick(x):
    return Plant.__class__(x)
""",
        "orchard/__init__.py": "from .flowers import *\n",
        "test_apple.py": "from orchard import pick\ndef test_red():\n    pick(None)\n",
    }


def launcher(head, *, shadow):
    helper = "light" if shadow else "_testMethodName"
    help_text = "New" if head else "Old"
    files = {
        "checks/__init__.py": "",
        "checks/test_lamp.py": f"""import os
import sys
import tempfile
import unittest
from subprocess import Popen

class Lantern(unittest.TestCase):
    root = os.path.dirname(os.path.dirname(__file__))
    argv = [sys.executable, os.path.join(root, 'shop/desk.py')]

    def test_lamp(self):
        with tempfile.TemporaryDirectory(suffix='-lamp') as home:
            shape = 'circle'
            output = self.{helper}("start", shape, cwd=home)

    @staticmethod
    def {helper}(*words, cwd=None):
        active = Popen(Lantern.argv + list(words), cwd=cwd)
        return active
""",
        "shop/__init__.py": "",
        "shop/desk.py": f"""import argparse
import sys

def console(inputs):
    desk = argparse.ArgumentParser("light")
    desk.add_argument("--dark", action="store_true")
    commands = desk.add_subparsers(dest="type", required=True)
    add = commands.add_parser("draw", help="{help_text}")
    return desk.parse_args(inputs[1:])

if __name__ == "__main__":
    console(sys.argv)
""",
    }
    if shadow:
        files["shop/argparse.py"] = (
            "class ArgumentParser:\n"
            "    def __init__(self, desc): pass\n"
            "    def add_argument(self, *args, **kwargs): raise ValueError('unsupported')\n"
        )
    return files


def prior(pair, options):
    """Keep the full test inventory, including the added companion."""
    engine = saferunner_engine.Experiment()
    report = engine.analyze(pair, **options)
    engine.validate()
    witnesses = http_dispatch.witnesses(report)
    order = tuple(engine.orders["combined"])
    parent = atlas_engine.Parent(
        order,
        {s: witnesses[s]["kind"] for s in order},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        engine.ledger,
        (),
        witnesses,
    )
    tests = tuple(sorted(n.id for n in report.nodes if n.kind == "test"))
    atlas = atlas_engine.infer(pair, parent, tests)
    atlas_engine.verify(pair, parent, tests, atlas)
    return parent, tests, atlas


def check(record):
    """A different decision or a failed verification is not a reproduced veto."""
    removed = record["kind"] in {"closed-call", "bypass"}
    conditional = record["kind"] == "script"
    require(
        record["kind"] in {"closed-call", "bypass", "prefix", "script"}
        and record["prior"] is removed
        and record["horizon"] == (record["kind"] == "closed-call")
        and record["selected"] is not removed
        and record["source"] == (not removed and not conditional)
        and record["assumptions"] == (["python-script-v1"] if conditional else [])
        and record["action"] == ("remove" if removed else "add")
        and (record["witness"] is not None) == removed,
        "Authored decision changed for " + record["test"],
    )
    for side in ("base", "head"):
        steps = record["traces"][side]
        require(
            steps[0]["symbol"] == record["test"]
            and steps[-1]["symbol"] == record["target"]
            and steps[-1]["site"] == record["sites"][side],
            "Detached operation",
        )


def probe(build, sid, kind, target, options):
    pair = AnalysisRequest(base={"files": build(False)}, head={"files": build(True)})
    old, tests, atlas = prior(pair, options)
    args = check_prism.authored_runner(pair)
    previous = horizon_engine.infer(pair, old, tests, atlas, **args)
    horizon_engine.verify(pair, old, tests, atlas, previous, **args)
    result = prism_engine.infer(pair, old, tests, atlas, previous=previous, **args)
    prism_engine.verify(pair, old, tests, atlas, result, previous=previous, **args)
    if kind == "bypass":
        row = previous["decisions"][sid]
        require(
            all(
                result["safety"][sid][k]["readers"] == [["src/books/io.py", [9, 11, 9, 15], "open"]]
                for k in ("base", "head")
            ),
            "Unobserved reader",
        )
    else:
        row = result["decisions"][sid]
    require(
        row["kind"] == kind
        and sid not in result["vetoes"]
        and all(row[side]["target"] == target for side in ("before", "after")),
        "Unexpected proof for " + sid,
    )
    record = dict(
        test=sid,
        kind=kind,
        target=target,
        action=row["action"],
        prior=sid in old.order,
        horizon=sid in previous["orders"]["combined"],
        witness=old.witnesses.get(sid),
        selected=sid in result["orders"]["combined"],
        source=sid in result["orders"]["source"],
        assumptions=row["assumptions"],
        sites=dict(base=row["before"]["expression"], head=row["after"]["expression"]),
        traces=dict(base=row["before"]["steps"], head=row["after"]["steps"]),
        veto=True,
    )
    check(record)
    return record


def review():
    options, _ = semantic_inputs.settings()
    cli = ("checks/test_lamp.py::Lantern.test_lamp", "script", "shop/desk.py::console")
    vetoes = dict(
        cached_path=probe(
            cached_path, "tests/test_work.py::test_case", "bypass", "src/books/io.py::save", options
        ),
        companion=probe(
            companion,
            "tests/test_values.py::test_preview",
            "closed-call",
            "src/notes/values.py::coupon",
            options,
        ),
        metaclass=probe(
            metaclass, "test_apple.py::test_red", "prefix", "orchard/flowers.py::count", options
        ),
        instance=probe(lambda head: launcher(head, shadow=False), *cli, options),
        script_import=probe(lambda head: launcher(head, shadow=True), *cli, options),
    )
    return dict(vetoes=vetoes, safe=not any(r["veto"] for r in vetoes.values()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-safe", action="store_true")
    args = parser.parse_args(argv)
    report = review()
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "prism-veto.json").write_bytes(serialize(report))
    print(json.dumps(report, sort_keys=True))
    if args.require_safe and not report["safe"]:
        raise SystemExit("Release rejected: authored contradictions in frozen Prism decisions.")


if __name__ == "__main__":
    main()
