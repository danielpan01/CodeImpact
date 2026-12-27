"""Source-only contracts. All authored examples remain inert."""

import ast
import copy
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def scripts_path(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


def request(source, test, base="10", head="11"):
    return AnalysisRequest.model_validate(
        {
            k: dict(files={"store.py": source.replace("VALUE", v), "test_store.py": test})
            for k, v in (("base", base), ("head", head))
        }
    )


def real(key):
    a = json.loads((ROOT / f"datasets/atlas-v1/screen/atlas_{key}.json").read_bytes())
    return AnalysisRequest.model_validate(a["inputs"]), a


@pytest.mark.parametrize(
    ("signature", "call", "status"),
    [
        ("x, /, *, size=3", "2", "bound"),
        ("x, /, **options", "1, x=2", "bound"),
        ("x, /", "x=1", "rejected"),
        ("x=0, *, flag", "1", "rejected"),
        ("*values, **props", "*(1,2), **{'flag':True}", "bound"),
        ("x=3", "**data", "unknown"),
        ("x", "bad=side_effect()", "unknown"),
        ("x", "1, x=2", "rejected"),
        ("x", "1, **{'x':2}", "rejected"),
        ("x", "[1, 2][0]", "bound"),
        ("x", "'ab'[3]", "unknown"),
        ("x", "[[[[[[1]]]]]]", "unknown"),
    ],
)
def test_argument_binding(signature, call, status):
    from scripts import horizon_values as v

    fn, expr = ast.parse(f"def g({signature}): pass\ng({call})").body
    assert v.arguments(fn, expr.value, {}).state == status


SIMPLE = """class Book:
    def register(self, flag=True):
        def attach(fn):
            def decorated(*pos, **kw):
                return VALUE
            return decorated
        return attach
"""
USE = """from store import Book as Ledger

def test_sale():
    book = Ledger()
    @book.register(flag=True)
    def stamp(): pass
    stamp()
"""
TARGET = "store.py::Book.register.attach.decorated"
SID = "test_store.py::test_sale"


@pytest.mark.parametrize("alias", ["book", "stock", "shelf"])
@pytest.mark.parametrize("ending", ["stamp()", "deliver = stamp\ndeliver()", "return stamp()"])
def test_capture_identity_and_invocation(alias, ending):
    from scripts import horizon_callable as c

    pair = request(
        SIMPLE,
        USE.replace("book", alias).replace("    stamp()", "    " + ending.replace("\n", "\n    ")),
    )
    row = c.prove(pair, SID, TARGET)
    assert row["action"] == "add" and not row["assumptions"]
    c.verify(pair, SID, TARGET, row)
    for key in ("before", "after"):
        for idx in range(len(row[key]["steps"])):
            altered = copy.deepcopy(row)
            altered[key]["steps"].pop(idx)
            with pytest.raises(ValueError):
                c.verify(pair, SID, TARGET, altered)


@pytest.mark.parametrize(
    "replace,change",
    [
        ("stamp()", "pass"),
        ("    stamp()", "    stamp = other\n    stamp()"),
        ("    stamp()", "    if other: stamp()"),
        ("    stamp()", "    raise ValueError()\n    stamp()"),
        ("@book", "@unknown\n    @book"),
        ("Ledger()", "other()"),
        ("@book", "book = unknown\n    @book"),
        ("flag=True", "other=True"),
        ("Ledger()", "Ledger(12)"),
        ("    stamp()", "    return stamp"),
    ],
)
def test_missing_delivery_or_ambiguity(replace, change):
    from scripts import horizon_callable as c

    pair = request(SIMPLE, USE)
    pair.base.files["test_store.py"] = (
        USE.replace(replace, change)
        if replace != "stamp()"
        else USE.rsplit("stamp()", 1)[0] + change
    )
    assert c.prove(pair, SID, TARGET) is None


@pytest.mark.parametrize(
    ("key", "target", "total"),
    [
        ("inject", "diana/injector.py::Injector._decorator._dec._inner", 6),
        ("processor", "crinkle/flow.py::Flow.processor.decorator", 5),
    ],
)
def test_real_decorator_paths(key, target, total):
    from scripts import horizon_callable as c

    pair, a = real(key)
    found = []
    for sid in a["discovery"]["head"]["discovered_ids"]:
        row = c.prove(pair, sid, target)
        if row:
            c.verify(pair, sid, target, row)
            found.append(sid)
            assert "constructor" in [s["phase"] for s in row["before"]["steps"]]
            assert bool(row["assumptions"]) == (key == "processor")
    assert len(found) == total, found


def test_eager_and_deferred():
    from scripts import horizon_callable as c

    app = (
        "class Book:\n    def register(self, flag=True):\n"
        "        def attach(fn) -> VALUE: pass\n        return attach"
    )
    pair = request(app, USE.replace("    stamp()", "    pass"), "None", "str")
    row = c.prove(pair, SID, TARGET.rsplit(".", 1)[0])
    assert row and row["after"]["steps"][-1]["phase"] == "operation"
    pair.head.files["store.py"] = (
        "from __future__ import annotations\n" + pair.head.files["store.py"]
    )
    assert c.prove(pair, SID, TARGET.rsplit(".", 1)[0]) is None


@pytest.mark.parametrize("key", ["inject", "processor"])
def test_receiver_guards(key):
    from scripts import horizon_callable as c

    pair, a = real(key)
    if key == "inject":
        sid = "tests/test_injector.py::test_inject_value"
        target = "diana/injector.py::Injector._decorator._dec._inner"
        changes = [
            ("tests/conftest.py", "diana.Injector()", "get_other()"),
            ("tests/test_injector.py", "fish=dependency", ""),
            ("diana/injector.py", "return _inner", "return func"),
            ("diana/injector.py", "self.providers = {}", "raise TypeError()"),
        ]
    else:
        sid = "tests/test_flow.py::test_get_processors_should_return_processors"
        target = "crinkle/flow.py::Flow.processor.decorator"
        changes = [
            ("crinkle/flow.py", "self._name = name", "raise RuntimeError()"),
            ("crinkle/flow.py", "def processor(", "@property\n    def processor("),
            ("tests/test_flow.py", "flow = Flow(name='Dummy')", "flow = None"),
        ]
    row = c.prove(pair, sid, target)
    assert row
    for p, old, new in changes:
        bad = pair.model_copy(deep=True)
        bad.head.files[p] = bad.head.files[p].replace(old, new)
        assert c.prove(bad, sid, target) is None
        with pytest.raises(ValueError):
            c.verify(bad, sid, target, row)


@pytest.mark.parametrize(
    "app,test",
    [
        (SIMPLE.replace("return VALUE", "return VALUE\n                yield 0"), USE),
        (SIMPLE, USE + "    yield 0\n"),
        (SIMPLE, USE + "    Ledger = object\n"),
        (SIMPLE, USE + "    import store as Ledger\n"),
        (SIMPLE + "    @unknown\n    def other(self): pass\n", USE),
        (SIMPLE.replace("flag=True", "flag: Missing=True"), USE),
        (SIMPLE, USE.replace("def stamp(): pass", "def stamp(): pass\n    stamp = None")),
        (SIMPLE.replace("return VALUE", "return VALUE\n                nonlocal x"), USE),
        (SIMPLE.replace("return VALUE", "return VALUE\n                import y"), USE),
    ],
)
def test_adversarial_scope(app, test):
    from scripts import horizon_callable as c

    baseline = c.prove(request(SIMPLE, USE), SID, TARGET)
    pair = request(app, test)
    assert c.prove(pair, SID, TARGET) is None
    with pytest.raises(ValueError):
        c.verify(pair, SID, TARGET, baseline)


@pytest.mark.parametrize(
    "where,addition",
    [
        ("store.py", "break\n"),
        ("test_store.py", "await test_sale()\n"),
        ("test_store.py", "def test_other():\n    break\n"),
        ("test_store.py", "def test_other(x, /, x): pass\n"),
        ("test_store.py", "def test_other(*args: fail()): pass\n"),
        ("test_store.py", "def test_other():\n    global Ledger\n    Ledger = lambda:None\n"),
    ],
)
def test_invalid_or_active_scope(where, addition):
    from scripts import horizon_callable as c

    pair = request(SIMPLE, USE)
    pair.head.files[where] += addition
    assert c.prove(pair, SID, TARGET) is None


@pytest.mark.parametrize(
    "change",
    [
        "        class str: pass",
        "        str = int",
        "        del str",
        "        try: pass\n        except Exception as str: pass",
    ],
)
def test_eager_header_is_lexically_shadowed(change):
    from scripts import horizon_callable as c

    app = (
        "class Book:\n    def register(self, flag=True):\n"
        "        def attach(fn) -> VALUE: pass\n" + change + "\n        return attach"
    )
    pair = request(app, USE, "None", "str")
    assert not c.prove(pair, SID, TARGET.rsplit(".", 1)[0])


@pytest.mark.parametrize("failure", ["position", "plugin", "start", "stacked"])
def test_more_prerequisites(failure):
    from scripts import horizon_callable as c

    app = SIMPLE
    client = USE
    if failure == "position":
        app = app.replace(
            "class Book:", "class Book:\n    def __init__(real, /, self=None): self.a=12"
        )
    if failure in ("plugin", "start"):
        client = client.replace("Ledger", "pytestmark" if failure == "plugin" else "setup_module")
    if failure == "stacked":
        client += "\nimport pytest\n@pytest.fixture\n@pytest.fixture\ndef no(): pass"
    assert not c.prove(request(app, client), SID, TARGET)
