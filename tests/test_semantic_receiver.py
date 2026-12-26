"""Small source-only receiver programs. No target code is run."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import semantic_receiver

    return semantic_receiver


SID = "test_usage.py::test_use"
TARGET = "pkg/lib.py::Reader.emit"
MODULE = """class Reader:
 @classmethod
 def make(cls, text):
  obj=cls()
  return obj
 def emit(self):
  return 1
"""
APP = """from pkg import load as get
def test_use():
 obj=get('x')
 other=obj
 other.emit()
"""


def program(
    module=MODULE, app=APP, exports="from .lib import Reader\nfirst=Reader.make\nload=first\n"
):
    return AnalysisRequest.model_validate(
        {
            key: {
                "files": {
                    "pkg/lib.py": module.replace("return 1", "return " + v),
                    "pkg/__init__.py": exports,
                    "test_usage.py": app,
                }
            }
            for key, v in (("base", "1"), ("head", "2"))
        }
    )


def stored():
    return program(
        "class Reader:\n @classmethod\n def read(cls,x):return cls.emit(x)\n"
        " @classmethod\n def emit(cls,x):return 1\n",
        "from pkg.lib import Reader\nget=Reader.read\ndef test_use():assert get('x')\n",
        "",
    )


def test_safe_stored(api):
    for name in ("read", "__reader__", "__bytes__"):
        pair = stored()
        for snap in [pair.base, pair.head]:
            for p, t in snap.files.items():
                snap.files[p] = t.replace("read", name)
        assert api.safe(pair, SID, TARGET)


@pytest.mark.parametrize(
    "mode",
    [
        "__hidden",
        "__emit",
        "module",
        "class",
        "competing",
        "descriptor",
        "base",
        "meta",
        "set",
        "indirect",
        "decorated",
        "factory",
        "late",
        "staticmethod",
        "property",
        "eager",
        "rebound",
        "overwrite",
        "import",
    ],
)
def test_decline_before_projecting(api, mode):
    pair = stored()
    f = pair.head.files
    p = "pkg/lib.py"
    v = "test_usage.py"
    if mode in ("__hidden", "__emit"):
        for k, t in f.items():
            f[k] = t.replace("read" if mode == "__hidden" else "emit", mode)
    elif mode in ("module", "staticmethod", "property"):
        f[p] = (mode if mode != "module" else "classmethod") + "=other\n" + f[p]
    elif mode in ("class", "late", "descriptor"):
        name = {"class": "classmethod", "late": "staticmethod", "descriptor": "__get__"}[mode]
        f[p] = f[p].replace(" @classmethod", " def " + name + "(self):pass\n @classmethod", 1)
    elif mode in ("base", "meta"):
        f[p] = f[p].replace(
            "Reader:", "Reader(Parent):" if mode == "base" else "Reader(metaclass=M):"
        )
    elif mode == "decorated":
        f[p] = f[p].replace("@classmethod", "@wrapper")
    elif mode == "factory":
        f[p] = f[p].replace("cls,x):", "cls,x=other()):")
    elif mode == "competing":
        f[p] += "class Reader: pass\n"
    else:
        f[v] += {
            "set": "setattr(Reader,x,y)",
            "indirect": "alias=Reader\nalias.emit=x",
            "eager": "def f(x=alter(Reader)):pass",
            "rebound": "get=f",
            "overwrite": "Reader.read=x",
            "import": "from other import Reader",
        }[mode] + "\n"
    assert not api.safe(pair, SID, TARGET)


@pytest.mark.parametrize("static", [False, True])
def test_factory(api, static):
    pair = program(
        MODULE.replace("@classmethod", "@staticmethod")
        .replace("cls, ", "")
        .replace("cls()", "Reader()")
        if static
        else MODULE
    )
    for cold in (True, False):
        facts = api.returned(pair, SID, TARGET, cold=cold)
        assert facts["before"]["path"] == [SID, TARGET]
        assert facts["after"]["factory"] == "pkg/lib.py::Reader.make"
        assert facts["after"]["operation"] == ["pkg/lib.py", 7, 7]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("return obj", "return obj if text else Other()"),
        ("return obj", "obj = Other()\n  return obj"),
        ("other=obj", "give(obj)\n other=obj"),
        ("other=obj", "obj.emit=f\n other=obj"),
        ("@classmethod", "@decorate"),
        ("Reader:", "Reader(Parent):"),
        ("def emit", "def __new__(cls):pass\n def emit"),
        ("def emit", "def __getattribute__(self,x):pass\n def emit"),
        ("other=obj", "with obj: pass\n other=obj"),
        ("return obj", "raise Error()\n  return obj"),
        ("other=obj", "other=obj\n other=other2"),
        ("other=obj", "other=obj\n other.emit=fn"),
        ("other.emit()", "other.emit(x)"),
        ("get('x')", "get(unknown)"),
        ("get('x')", "get()"),
        ("return 1", "yield 1"),
        ("return 1", "check()\n  return 1"),
        ("load=first", "if flag: load=first"),
        ("load=first", "load=first\nfirst=other"),
    ],
)
def test_factory_uncertainty(api, old, new):
    pair = program()
    for path, t in pair.base.files.items():
        pair.base.files[path] = t.replace(old, new)
    assert not api.returned(pair, SID, TARGET)


def test_rename_and_invalidate(api):
    pair = program()
    for snap in (pair.base, pair.head):
        snap.files = {
            k.replace("pkg", "tools"): "import math\n"
            + t.replace("Reader", "Maker")
            .replace("make", "create")
            .replace("pkg", "tools")
            .replace("test_use", "test_made")
            for k, t in reversed(snap.files.items())
        }
    args = pair, SID.replace("use", "made"), "tools/lib.py::Maker.emit"
    assert api.returned(*args)
    pair.head.files["tools/lib.py"] += "Maker.emit=other"
    assert not api.returned(*args)


@pytest.mark.parametrize("stored", [True, False])
def test_qualified_factory_or_returned_constructor(api, stored):
    module = MODULE
    exposure = "from .lib import Reader\nload=Reader.make\n"
    if not stored:
        module = (
            module.split(" @classmethod")[0]
            + " def emit(self):\n  return 1\n\ndef build(text):return Reader()\n"
        )
        exposure = "from .lib import build as load\n"
    pair = program(
        module,
        APP.replace("from pkg import load as get", "import pkg as tools").replace(
            "get(", "tools.load("
        ),
        exposure,
    )
    proof = api.returned(pair, SID, TARGET)
    assert proof["before"]["factory"].endswith("Reader.make" if stored else "::build")
    pair.head.files["test_usage.py"] += "tools.load=other"
    assert not api.returned(pair, SID, TARGET)


@pytest.mark.parametrize(
    "prefix", ["def query(value: Trick[Reader]): pass\n", "def query(value: (audit())): pass\n"]
)
def test_unknown_eager_annotation(api, prefix):
    pair = program()
    pair.head.files["test_usage.py"] += prefix
    assert not api.returned(pair, SID, TARGET)


def test_repeated_calls_and_request_scoping(api):
    from scripts.semantic_core import Context

    pair = program()
    ctx = Context(pair, cold=False)
    assert ctx.revision("head") is ctx.revision("head")
    assert ctx.revision("base") is not ctx.revision("head")
    assert api.returned(pair, SID, TARGET, context=ctx)
    pair.head.files["test_usage.py"] += "other = 1\nget = other"
    assert not api.returned(pair, SID, TARGET, context=ctx)
    assert api.returned(program(), SID, TARGET)
