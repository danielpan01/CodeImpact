"""A versioned, source-only adversarial campaign for the additional isolation veto.

All test bodies below are *data*. The only code invoked belongs to CodeImpact.
The reserved combinations are constructed only after the implementation is pinned.
"""

import argparse
import ast
import hashlib
import json
import re
import textwrap
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from types import SimpleNamespace

from scripts import check_prism
from scripts import isolation_guard as producer
from scripts import isolation_guard_check as checker

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "datasets" / "isolation-guard-v1"
VERSION = "isolation-challenges-v1"
SEEDS = {"development": 11, "final": 73}
MODULE = "tests/test_shelf.py"
SID = MODULE + "::test_shelf"
PROGRAM = """BOOKS = ['atlas']
def cost(n): return n * {}
def charge(n): return n if BOOKS else cost(n)
"""
BASIC = "def test_shelf(): assert archive.charge(1)"
RUNNER = '[project]\nname = "archive"\n'

# Every negative requires a refusal to issue this *additional* permission.
# It need not denote an actual failure or an unprotected removal by its parent.
CHANGES = {
    "runTest": (
        "import unittest\n"
        "class Cart(unittest.TestCase):\n"
        "    def runTest(self): archive.BOOKS.clear()"
    ),
    "module-setup": "def setup(): archive.BOOKS.clear()\ndef test_other(): pass",
    "module-getattr": (
        "def __getattr__(name):\n    archive.BOOKS.clear()\n    raise AttributeError(name)"
    ),
    "augmented": "def test_peer():\n    rows = archive.BOOKS\n    rows *= 0",
    "alias-chain": "def test_peer():\n    rows = archive.BOOKS\n    shelf = rows\n    shelf += [2]",
    "stored-mutator": "def test_peer():\n    erase = archive.BOOKS.clear\n    erase()",
    "nested": (
        "def test_peer():\n"
        "    def wipe():\n"
        "        rows = archive.BOOKS\n"
        "        rows.clear()\n"
        "    wipe()"
    ),
    "exception": (
        "def test_peer():\n"
        "    if not archive.BOOKS: return\n"
        "    try: rows = archive.BOOKS\n"
        "    except Exception: return\n"
        "    rows *= 0"
    ),
    "lazy": "type Catalog = archive.BOOKS.clear()",
    "decorator": "def chosen(fn): archive.BOOKS.clear(); return fn\n@chosen\ndef page(): pass",
    "registry": "from abc import Sized\nenroll = Sized.register\nenroll(int)",
    "fixture-lifetime": (
        "import pytest\n@pytest.fixture(scope='session')\ndef page(): return archive.BOOKS"
    ),
    "conftest": {
        "tests/conftest.py": (
            "import archive, pytest\n"
            "@pytest.fixture(autouse=True)\n"
            "def primed(): archive.BOOKS = []"
        )
    },
    "indirect": "def test_peer():\n    shelf = [archive.BOOKS]\n    shelf[0].clear()",
    "unpacked": "def test_peer():\n    shelf = (archive.BOOKS,)\n    rows, = shelf\n    rows *= 0",
    "alias-overwrite": (
        "def test_peer():\n    rows = []\n    from archive import BOOKS as rows\n    rows *= 0"
    ),
    "descriptor": "class Field:\n    def __get__(self, obj, owner): archive.BOOKS.clear()",
    "suspend": "def hold():\n    rows = archive.BOOKS\n    yield 3\n    assert rows",
    "attribute": "class Bag:\n    def __setattr__(self, key, value): archive.BOOKS.clear()",
    "implicit": (
        "class Bag:\n    def __init_subclass__(cls): archive.BOOKS.clear()\nclass Cart(Bag): pass"
    ),
    "inherited": (
        "class Bag:\n    def __init__(self): archive.BOOKS.clear()\nclass Cart(Bag): pass\nCart()"
    ),
    "star": "from catalog import *",
    "cycle": {"stack.py": "import shelf", "shelf.py": "import stack"},
    "ambiguous-root": {"another/archive.py": "BOOKS=[]"},
    "path": {"pyproject.toml": '[tool.setuptools]\npackage-dir={""="another"}'},
    "coverage": {"setup.cfg": "[coverage:run]\nplugins=demo"},
    "plugin": {"pyproject.toml": '[project.entry-points.pytest11]\nreader="catalog"'},
    "local": "def test_peer():\n    rows = [1]\n    rows *= 0",
    "local-nested": "def test_peer():\n    rows = []\n    def save(): rows.append(1)\n    save()",
    "yield": "import pytest\n@pytest.fixture\ndef page():\n    yield 1",
    "plain": "class Bag:\n    @staticmethod\n    def value(): return 1",
}
SAFE = {"local", "local-nested", "yield", "plain"}


def serialized(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2) + "\n").encode()


def key(value):
    return hashlib.sha256(serialized(value)).hexdigest()


@dataclass(frozen=True)
class Sample:
    family: str
    side: str
    variant: int
    pair: dict

    @property
    def safe(self):
        return self.family in SAFE

    def signature(self):
        # Ignore order of files, locations, comments, whitespace and randomized synonyms.
        def normalized(path, text):
            if not path.endswith(".py"):
                return text
            text = re.sub(r"\b(store|rows|shelf)_[0-9a-f]+\b", r"\1", text)
            return ast.dump(ast.parse(text))

        return key(
            {side: {p: normalized(p, t) for p, t in fs.items()} for side, fs in self.pair.items()}
        )

    def capture(self):
        runner = check_prism.authored_runner(
            SimpleNamespace(**{k: SimpleNamespace(files=v) for k, v in self.pair.items()})
        )
        files = {}
        capture = {}
        for side, parts in self.pair.items():
            capture[side] = dict(
                tree=runner["revisions"][side]["receipt"]["tree"],
                texts={p: v for p, v in parts.items() if "/" not in p},
            )
            files[side] = {p: t for p, t in parts.items() if p.endswith(".py")}
        return files["base"], files["head"], capture, SID


def shape(phase, variant):
    # A held-out keyword-based call site in each final challenge.
    reservation = phase == "final"
    form, control = divmod(variant, 5)
    arg = "n=1" if reservation else "1"
    calls = (
        f"archive.charge({arg})",
        f"bill({arg})",
        f"archive.charge({'n=price' if reservation else 'price'})",
        f"compute({arg})",
        f"debit({arg})",
        f"obj.charge({arg})",
        f"selected({'n=price' if reservation else 'price'})",
        f"archive.charge({'n=values[0]' if reservation else 'values[0]'})",
    )
    steps = (
        "",
        "bill=archive.charge",
        "price=1",
        "from archive import charge as compute",
        "bill=archive.charge\ndebit=bill",
        "obj=archive",
        "price=1\nselected=archive.charge",
        "values=(1,)",
    )
    call = calls[form]
    body = (
        f"assert {call}",
        f"result={call}\nassert result",
        f"if archive.BOOKS:\n    assert {call}",
        f"try:\n    assert {call}\nexcept KeyError:\n    return",
        f"def ask(): return {call}\nassert ask()",
    )[control]
    if steps[form]:
        body = steps[form] + "\n" + body
    return "def test_shelf():\n" + textwrap.indent(body, "    ")


def reserved(family, change):
    """The reserved grammar varies the mechanism as well as the witness."""
    if isinstance(change, dict):
        replacements = {
            "cycle": {
                "stack.py": "import shelf",
                "shelf.py": "import half",
                "half.py": "import stack",
            },
            "coverage": {".coveragerc": "[run]\nplugins=extra"},
            "path": {"setup.py": "from setuptools import setup\nsetup(package_dir={'':'lib2'})"},
            "ambiguous-root": {"lib/archive.py": "BOOKS = ['manual']"},
            "plugin": {"pytest.ini": "[pytest]\naddopts=-p external"},
            "conftest": {
                "tests/conftest.py": (
                    "import archive,pytest\n@pytest.fixture(scope='package')\n"
                    "def library():\n    yield archive.BOOKS\n    archive.BOOKS.clear()"
                )
            },
        }
        return replacements[family]
    if family == "registry":
        return "from atexit import register as save\nsave(print, 4)"
    if family == "suspend":
        return "def hold():\n    ref=archive.BOOKS\n    yield 3; assert ref"
    if family == "indirect":
        return "def test_peer():\n    items={'item':archive.BOOKS}\n    items['item'].pop()"
    if family == "nested":
        return "def test_peer():\n    rows=archive.BOOKS\n    def erase(): rows.pop()\n    erase()"
    return (
        change.replace(".clear", ".pop")
        .replace("*= 0", "+= [3]")
        .replace("+= [2]", "*= 0")
        .replace("scope='session'", "scope='module'")
        .replace("yield 1", "yield (1,2)")
        .replace("@staticmethod", "@classmethod")
        .replace("value(): return", "value(cls): return")
        .replace("append(1)", "extend([1])")
    )


def build(phase, family, side, variant):
    minimal = variant < 0
    token = key([SEEDS[phase], family, side, variant])[:8]
    name = "store_" + token
    pair = {}
    for current, num in (("base", 2), ("head", 3)):
        active = side in ("both", current)
        change = CHANGES[family] if active else ""
        if active and phase == "final":
            change = reserved(family, change)
        extra = change if isinstance(change, dict) else {}
        tail = "" if extra else change
        target = BASIC if minimal else shape(phase, variant)
        body = [target, tail]
        if not minimal:
            if variant % 2:
                body.reverse()
        module = "import archive\n" + "\n".join(x for x in body if x) + "\n"
        if not minimal:
            module = module.replace("import archive\n", f"import archive as {name}\n", 1)
            module = module.replace("archive.", name + ".")
            module = re.sub(r"\b(rows|shelf)\b", r"\1_" + token, module)
        parts = {
            "archive.py": PROGRAM.format(num),
            MODULE: module,
            "pyproject.toml": RUNNER,
        } | extra
        if not minimal and int(token, 16) % 2:
            parts = dict(reversed(parts.items()))
        pair[current] = parts
    return Sample(family, side, variant, pair)


def examples(phase, minimal=False):
    if phase not in SEEDS:
        raise ValueError("unknown phase")
    if phase == "final":
        verify_freeze()
    sides = ("both",) if minimal else ("both", "base", "head")
    variants = (-1,) if minimal else range(40)
    return (build(phase, *args) for args in product(CHANGES, sides, variants))


def measure(given):
    records = []
    for scan in (producer.propose, checker.reconstruct):
        try:
            records.append(scan(*given))
        except ValueError:
            records.append(None)
    left, right = records
    answer = producer.review(*given)
    allowed = answer["accepted"] is True
    if allowed and (not left or right != left or answer["record"] != left):
        raise ValueError("disagreement passed guard")
    if not allowed and answer["record"] is not None:
        raise ValueError("refusal leaked a record")
    return left is not None, right is not None, allowed


def parent(given):
    from scripts import (
        cross_file_check,
        cross_file_state,
        evaluate_metaclass_flow,
        metaclass_avoid_check,
    )

    base, head, settings, sid = given
    row = dict(
        tests=[sid],
        direct=[],
        parent=[sid],
        evidence={sid: "conservative"},
        protected=[sid],
        withdrawn=[],
        settings=settings,
    )
    result = evaluate_metaclass_flow.ask((base, head, row, (sid,)))[sid]
    proof = result["record"]
    if "refused" in result or not proof or proof["claim"] != "avoid":
        return "no checked avoidance"
    if metaclass_avoid_check.check(base, head, proof) is not None:
        return "avoidance refused"
    answer = cross_file_state.Session(base, head, settings).study(proof)
    if not answer["record"]:
        return "no isolation"
    if cross_file_check.check(base, head, settings, proof, answer["record"]) is not None:
        return "isolation refused"
    return "both pairs accepted"


def campaign(phase):
    rows = {}
    seen = set()
    totals = Counter()
    stream = hashlib.sha256()
    if phase == "development":
        for sample in examples(phase, True):
            given = sample.capture()
            rows[sample.family] = dict(
                minimal=dict(
                    signature=sample.signature(), ancestor=parent(given), scans=measure(given)
                )
            )
    failures = []
    for sample in examples(phase):
        sig = sample.signature()
        if sig in seen:
            totals["duplicates"] += 1
            continue
        seen.add(sig)
        row = rows.setdefault(sample.family, {})
        counts = row.setdefault("observations", Counter())
        result = measure(sample.capture())
        left, right, allowed = result
        flags = dict(
            kept_open=not allowed,
            eligible=allowed,
            safe=sample.safe,
            negative=not sample.safe,
            disagree=left != right,
            unexpected=sample.safe != allowed,
            escape=allowed and not sample.safe,
        )
        stream.update(serialized([sig, sample.safe, result]))
        for field, flag in flags.items():
            counts[field] += int(flag)
            totals[field] += int(flag)
        if flags["unexpected"] or flags["disagree"]:
            failures.append([sample.family, sample.side, sample.variant, result])
    return dict(
        version=VERSION,
        phase=phase,
        seed=SEEDS[phase],
        unique=len(seen),
        summary=totals,
        observations_sha256=stream.hexdigest(),
        families=rows,
        exceptions=failures,
    )


def pins():
    paths = [
        *sorted((ROOT / "scripts").glob("isolation_guard*.py")),
        *sorted((ROOT / "tests").glob("test_isolation_guard*.py")),
        *(
            ROOT / "scripts" / (name + ".py")
            for name in (
                "cross_file_check",
                "cross_file_state",
                "evaluate_metaclass_flow",
                "metaclass_avoid_check",
                "runner_settings",
                "protection_check",
                "check_prism",
            )
        ),
        DIR / "CONTRACT.md",
        DIR / "development.json",
    ]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def verify_freeze():
    if serialized(pins()) != (DIR / "freeze.json").read_bytes():
        raise ValueError("guard implementation changed")


def save_once(name, record):
    with (DIR / name).open("xb") as target:
        target.write(serialized(record))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    action = args.add_mutually_exclusive_group(required=True)
    for flag in ("preview", "development", "freeze", "final", "verify"):
        action.add_argument("--" + flag, action="store_true")
    options = args.parse_args()
    if options.freeze:
        save_once("freeze.json", pins())
        return
    if options.final or options.verify:
        verify_freeze()
    phases = (
        ("development", "final")
        if options.verify
        else ("final",)
        if options.final
        else ("development",)
    )
    for phase in phases:
        name = phase + ".json"
        if not options.verify and not options.preview and (DIR / name).exists():
            raise FileExistsError(name)
        output = campaign(phase)
        if options.verify:
            if serialized(output) != (DIR / name).read_bytes():
                raise ValueError("campaign disagrees with receipt " + phase)
        elif not options.preview:
            save_once(name, output)
        print(phase, output["unique"], dict(output["summary"]), output["observations_sha256"])
        if output["exceptions"]:
            print("exceptions", output["exceptions"][:5])
        if output["summary"]["escape"]:
            raise ValueError("unsafe control passed")


if __name__ == "__main__":
    main()
