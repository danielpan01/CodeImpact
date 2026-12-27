"""Independent release vetoes after the Horizon freeze. Never alter measured predictions."""

import argparse
import ast
import json

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    atlas_engine,
    evaluate_horizon,
    horizon_engine,
    horizon_inputs,
    http_dispatch,
    saferunner_engine,
    semantic_inputs,
)
from scripts.safeconfig_policy import blob_hash
from scripts.scope_study import ranges, serialize


def private(text):
    """Conservative scan of the syntax used for literal local and field lookup."""
    findings = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Name | ast.Attribute | ast.arg | ast.alias):
            if isinstance(node, ast.alias):
                names = (node.asname or node.name,)
            elif isinstance(node, ast.Name):
                names = (node.id,)
            else:
                names = (node.attr if isinstance(node, ast.Attribute) else node.arg,)
            for name in names:
                if name.startswith("__") and not name.endswith("__"):
                    findings.append([node.lineno, name])
    return sorted(findings)


def probe(sid, snapshots, *, missing=False):
    revisions = {}
    for k, snap in snapshots.items():
        files = snap["files"]
        entries = [
            dict(
                path=p, type="blob", mode="100644", size=len(t.encode()), sha=blob_hash(t.encode())
            )
            for p, t in files.items()
        ]
        revisions[k] = dict(
            receipt=dict(
                tree=dict(tree=entries, sha="authored", truncated=False),
                commit=dict(tree=dict(sha="authored")),
            )
        )

    if missing:
        revisions = dict(base=None, head=None)
    pair = AnalysisRequest.model_validate(snapshots)
    engine = saferunner_engine.Experiment()
    report = engine.analyze(pair, **semantic_inputs.settings()[0])
    engine.validate()
    evidence = http_dispatch.witnesses(report)
    parent = atlas_engine.Parent(
        tuple(engine.orders["combined"]),
        {s: evidence[s]["kind"] for s in engine.orders["combined"]},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        engine.ledger,
        (),
        evidence,
    )
    previous = atlas_engine.infer(pair, parent, (sid,))
    atlas_engine.verify(pair, parent, (sid,), previous)
    result = horizon_engine.infer(pair, parent, (sid,), previous, revisions=revisions)
    horizon_engine.verify(pair, parent, (sid,), previous, result, revisions=revisions, cold=True)
    row = result["decisions"][sid]
    require(
        (sid in previous["orders"]["combined"]) != (sid in result["orders"]["combined"]),
        "Expected direction change",
    )
    return dict(test=sid, prior=evidence.get(sid), decision=row, veto=True)


def reproduce():
    """Authored class-private naming collision, reconstructed as inert data."""
    sid = "test_book.py::T.test_travel"
    target = "book.py::edited"
    source = (
        "import unittest\nfrom book import dispatch\n"
        "class T(unittest.TestCase):\n"
        " def test_travel(self):\n"
        "  __role='bad'\n"
        "  _T__role='ok'\n"
        "  dispatch(__role)\n"
    )
    snapshots = {}
    for k, literal in (("base", "1"), ("head", "2")):
        provider = (
            f"def edited(): return {literal}\n"
            "def dispatch(mode):\n"
            " if mode not in ('ok',): raise ValueError()\n"
            " return edited()\n"
        )
        files = {"book.py": provider, "test_book.py": source}
        snapshots[k] = dict(files=files)
    proof = probe(sid, snapshots)
    row = proof["decision"]
    require(
        row["action"] == "remove"
        and all(
            row[side]["target"] == target and row[side]["cut"] == "guard"
            for side in ("before", "after")
        ),
        "Changed sealed private-name probe",
    )
    cls = ast.parse(source).body[-1]
    first, second, call = cls.body[0].body
    name = first.targets[0].id
    alias = "_" + cls.name.lstrip("_") + name
    require(
        private(source) == [[5, name], [7, name]]
        and alias == second.targets[0].id
        and call.value.args[0].id == name
        and second.value.value == "ok",
        "Missing overwrite of mangled binding",
    )
    return dict(**proof, alias=alias, target=target)


def recorded(cases):
    """Look for exposure to this specific veto, retaining the measured outcomes."""
    pending = {}
    for cid, c in cases.items():
        for sid, r in c["decisions"].items():
            if r["action"] == "remove" and r["before"].get("cut") in {"guard", "binding"}:
                pending.setdefault(cid, {})[sid] = r["before"]["provider"]
    out = {}
    for cid, pair in horizon_inputs.iter_pairs():
        if cid not in pending:
            continue
        out[cid] = {}
        for sid, provider in pending.pop(cid).items():
            findings = {}
            for key in ("base", "head"):
                files = getattr(pair, key).files
                findings[key] = {
                    s.partition("::")[0]: private(files[s.partition("::")[0]])
                    for s in (sid, provider)
                }
            out[cid][sid] = findings
        if not pending:
            break
    require(not pending, "Missing guarded sources")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-safe", action="store_true")
    args = parser.parse_args()
    vetoes = dict(
        private=reproduce(),
        annotation=observer(),
        callable=child(),
        package=fromlist(),
        missing_receipts=observer(missing=True),
        starred=starred(),
    )
    results = dict(vetoes=vetoes, recorded=recorded(evaluate_horizon.load()["cases"]))
    (evaluate_horizon.REPORTS / "horizon-veto.json").write_bytes(serialize(results))
    print(json.dumps(results, sort_keys=True))
    if args.require_safe and any(r["veto"] for r in vetoes.values()):
        raise SystemExit("Release rejected: authored contradictions in sealed decisions.")


def observer(*, missing=False):
    """The source reader can see the changed text without reading __annotations__."""
    snapshots = {}
    for side, name, arg in (("base", "BinaryIO", "BinaryIO"), ("head", "IO", "IO[bytes]")):
        provider = (
            f"from __future__ import annotations\nfrom typing import {name}\n"
            f"def save(value: {arg}):\n return 2\n"
            "def snapshot(): return open(__file__).read()\n"
        )
        snapshots[side] = dict(
            files={
                "src/books/__init__.py": "from .io import save, snapshot\n",
                "src/books/io.py": provider,
                "tests/test_work.py": (
                    "import books as inventory\ndef test_case():\n"
                    " assert 'BinaryIO' in inventory.snapshot()\n"
                ),
            }
        )
        require(("BinaryIO" in provider) == (side == "base"), "Unobservable edit")
    result = probe("tests/test_work.py::test_case", snapshots, missing=missing)
    require(result["decision"]["action"] == "remove", "Changed source observer probe")
    return result


def child():
    """An indirect child import replaces the class before fixture construction."""
    snapshots = {}
    for side, value in (("base", "1"), ("head", "2")):
        snapshots[side] = dict(
            files={
                "shop/__init__.py": "from .store import Shelf\nfrom .aux import Adapter\n",
                "shop/store.py": (
                    "class Shelf:\n def connect(self):\n  def save(fn):\n"
                    f"   def run(): return {value}\n   return run\n  return save\n"
                ),
                "shop/aux.py": (
                    "from .Shelf import Other\nclass Adapter:\n def __init__(self): pass\n"
                ),
                "shop/Shelf.py": "class Other:\n def __init__(self): pass\n",
                "test_storage.py": "def test_case(s):\n @s.connect()\n def fn(): pass\n fn()\n",
                "conftest.py": (
                    "import pytest\nfrom shop import Shelf\n"
                    "@pytest.fixture\ndef s(): return Shelf()\n"
                ),
            }
        )
    result = probe("test_storage.py::test_case", snapshots)
    require(result["decision"]["action"] == "add", "Changed indirect child probe")
    return result


def fromlist():
    """A loader discrepancy in isolation. No claim of an accepted withdrawal."""
    from scripts.horizon_package import resolve

    files = {
        "shop/__init__.py": "from .impl import calculate\n",
        "shop/impl.py": "def calculate(): pass\n",
        "shop/calculate.py": "other = 2\n",
        "shop/handler.py": "import shop.calculate\n",
        "test_sale.py": "from shop import calculate as cost, handler\n",
    }
    row = resolve(files, "test_sale.py")
    require(row.names["cost"] == "shop/impl.py::calculate", "Changed from-list probe")
    return dict(frozen=row.names["cost"], required="shop/calculate.py::<module>", veto=True)


def starred():
    """A literal sequence passes inference, then fails closed in the verifier."""
    snapshots = {}
    for side, limit in (("base", "options.MINIMUM"), ("head", "MINIMUM")):
        snapshots[side] = dict(
            files={
                "screen.py": (
                    "from options import *\ndef check(name):\n"
                    f" if len(name)<{limit}: return False\n return True\n"
                ),
                "options.py": "MINIMUM=5",
                "test_track.py": (
                    "from unittest import TestCase\nfrom screen import *\n"
                    "class Timing(TestCase):\n"
                    " def test_gate(self): self.assertTrue(check(*['track']))\n"
                ),
            }
        )
    try:
        probe("test_track.py::Timing.test_gate", snapshots)
    except ValueError as error:
        require(str(error) == "Horizon evidence: Lookup: Unknown input", "Different failure")
        return dict(rejected=True, error=str(error), veto=True)
    raise ValueError("Unexpected acceptance of the starred argument")


if __name__ == "__main__":
    main()
