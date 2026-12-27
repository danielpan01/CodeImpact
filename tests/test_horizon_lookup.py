"""Literal first argument and threshold lookup. Reaching a load need not return."""

import copy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

SID = "test_track.py::Timing.test_gate"
TARGET = "screen.py::check"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_lookup

    return horizon_lookup


def example():
    return AnalysisRequest.model_validate(
        {
            key: dict(
                files={
                    "test_track.py": "from unittest import TestCase\n"
                    "from screen import *\n"
                    "class Timing(TestCase):\n"
                    "    def test_gate(self):\n"
                    "        self.assertTrue(check('track'))",
                    "screen.py": "from options import *\n"
                    "def check(name: str) -> bool:\n"
                    "    if len(name) < " + op + ":\n        return False\n    return True",
                    "options.py": "MINIMUM=5",
                }
            )
            for key, op in (("base", "options.MINIMUM"), ("head", "MINIMUM"))
        }
    )


def test_lookup_is_not_comparison_success(api):
    pair = example()
    row = api.prove(pair, SID, TARGET)
    assert row and "unbound" in row["before"]["steps"][-1]["detail"]
    api.verify(pair, SID, TARGET, row)
    corrupt = copy.deepcopy(row)
    corrupt["after"]["steps"][-1]["detail"] = "comparison succeeds"
    with pytest.raises(ValueError):
        api.verify(pair, SID, TARGET, corrupt)


@pytest.mark.parametrize("key", ["base", "head"])
@pytest.mark.parametrize(
    "file,replace,with_",
    [
        ("options.py", "MINIMUM=5", "MINIMUM=compute()"),
        ("screen.py", "if len", "return True\n    if len"),
        ("screen.py", "if len", "if extra and len"),
        ("screen.py", "def check", "@store\ndef check"),
        ("test_track.py", "'track'", "tracks()"),
        ("test_track.py", "assertTrue", "unproved"),
        ("test_track.py", "check('track')", "check('track', 1)"),
        ("test_track.py", "self.assertTrue", "missing()\n        self.assertTrue"),
        ("options.py", "MINIMUM=5", "len=other\nMINIMUM=5"),
        ("screen.py", "def check", "if flag: other()\ndef check"),
    ],
)
def test_no_shortcuts(api, key, file, replace, with_):
    pair = example()
    snap = getattr(pair, key)
    snap.files[file] = snap.files[file].replace(replace, with_)
    assert not api.prove(pair, SID, TARGET)


@pytest.mark.parametrize(
    "variant",
    ["self", "capture", "await", "module", "builtin", "main", "deleted", "nested", "invalid"],
)
def test_scope_and_import_competition(api, variant):
    pair = example()
    target = TARGET
    for rev in (pair.base, pair.head):
        files = rev.files
        if variant == "self":
            target = "screen.py::self"
            for path in files:
                files[path] = files[path].replace("check", "self")
        elif variant == "capture":
            files["test_track.py"] += "\n        match 1:\n            case check: pass"
        elif variant == "await":
            files["test_track.py"] += "\n        await missing()"
        elif variant in {"module", "builtin"}:
            name = "sys" if variant == "module" else "len"
            files[name + ".py"] = files.pop("options.py")
            files["screen.py"] = files["screen.py"].replace("options", name)
        elif variant == "main":
            files["screen.py"] += "\nif __name__ == '__main__':\n    (len := str)"
        elif variant == "deleted":
            files["test_track.py"] += "\n        del check"
        elif variant == "nested":
            files["test_track.py"] += "\n        async def check(): pass"
        else:
            files["screen.py"] += "\n    continue"
    assert api.prove(pair, SID, target) is None


@pytest.mark.parametrize(
    "tail",
    [
        "def List(): pass\ndef other(value: List[int]): pass",
        "def other(): from os import *",
        "def other():\n    value = 1\n    global value",
        "def other(): return [(x:=1) for x in (1,)]",
        "src/options.py",
        "src/screen.py",
    ],
)
def test_wrong_origin_or_unloadable_module(api, tail):
    pair = example()
    if tail.endswith(".py"):
        pair.base.files[tail] = "MINIMUM=4"
    else:
        pair.base.files["screen.py"] += "\n" + tail
    assert not api.prove(pair, SID, TARGET)
