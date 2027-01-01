"""Receiver diagnostics must keep unknown, lexical and local dispatch separate."""

import copy

import pytest

from scripts import relay_receiver as producer
from scripts import relay_receiver_check as checker

SID = "test_x.py::test_go"
TARGET = "test_x.py::Base.x#get"
SOURCE = """class Base:
    @property
    def x(self):
        return 1
    @x.setter
    def x(self, value):
        self.saved = value
class Child(Base):
    pass
class Other:
    def __init__(self):
        self.x = 0
class Holder:
    def __init__(self, value):
        self.obj = value
    def get(self, flag):
        if flag:
            return self.obj
        return Other()
def wrap(a):
    return Holder(a)
def test_go():
    a = Child()
    b = Other()
    w = wrap(a)
    v = wrap(b)
"""


def pair(code, prefix=SOURCE):
    body = prefix + "    " + code.replace("\n", "\n    ") + "\n"
    return {"test_x.py": body}, {"test_x.py": body.replace("return 1", "return 2")}


def run(args):
    report = producer.study(*args, [SID])
    assert checker.verify(*args, [SID], report)
    return report


@pytest.mark.parametrize(
    "code,active",
    [
        ("v.obj.x", False),
        ("a.x = 3", False),
        ("z = w\nz.obj = b\nw.obj.x", False),
        ("r = v\nv = w\nr.obj.x", False),
        ("w.get(False).x", False),
        ("w.get(flag=True).x", True),
        ("r = v\nr.obj = a\nv.obj.x", True),
        ("b = w.obj\nb.x", True),
        ("w.obj.x = 1\nw.obj.x", True),
        ("w.obj = Child()\nw.obj.x", True),
    ],
)
def test_receiver_flow(code, active):
    r = run(pair(code))
    assert set(r["targets"]) == {TARGET}
    for row in r["tests"][SID].values():
        assert row["state"] == "closed"
        assert row["accesses"] == ([TARGET] if active else [])
        assert len([step for step in row["trace"] if step[0] == "new"]) >= 4


@pytest.mark.parametrize(
    "code",
    [
        "a.x = b\ngetattr(a, 'x')",
        "mystery(a)\nb.x",
        "setattr(w, 'obj', b)",
        "a.__class__ = Other",
        "w.__dict__['obj'] = a",
        "if unknown:\n    w.obj = b",
        "Holder.get = lambda *args: a",
        "b = replace(b)\nb.x",
        "w.obj = w.obj.__class__",
        "w.get(flag=1).x",
        "w.get(read_only=True).x",
        "w.get(False, flag=True)",
        "alias = w.get\nalias(True).x",
        "a = a.x\na.x",
        "w.obj = a\ndel w.obj",
    ],
)
def test_incomplete_receiver(code):
    for row in run(pair(code))["tests"][SID].values():
        assert row["state"] == "open"
        assert row["accesses"] == row["trace"] == []


@pytest.mark.parametrize(
    "extra",
    [
        "class Trap:\n    def __get__(self, obj, kind): return obj.x\n",
        "class Alias(Base):\n    def __setattr__(self, k, v): pass\n",
        "class Alias(Base, Other): pass\n",
        "Base.x = Other()\n",
        "def before():\n    global Base\n    Base = Child\n",
        "class Alias:\n    shared = Base()\n",
        "import builtins\n",
        "def property(fn): return fn\n",
        "class Alias:\n    def __init_subclass__(cls):pass\n",
    ],
)
def test_unknown_shared_or_descriptor_state(extra):
    args = pair("b.x", extra + SOURCE)
    assert run(args)["tests"][SID]["base"]["state"] == "open"


def test_different_revisions_and_setter():
    a, b = pair("w.obj.x = 4")
    b["test_x.py"] = b["test_x.py"].replace("self.saved = value", "self.saved = 7")
    b["test_x.py"] = b["test_x.py"].replace("w.obj.x = 4", "b.x = 4")
    r = run((a, b))
    assert r["tests"][SID]["base"]["accesses"] == ["test_x.py::Base.x#set"]
    assert r["tests"][SID]["head"]["accesses"] == []


def test_owner_references_are_only_a_slice():
    a, b = pair("v.obj.x")
    for rev in [a, b]:
        rev["test_x.py"] += "\ndef test_wrapper():\n    Other().x\n"
        rev["app.py"] = "from test_x import Base\n"
    ids = [SID, "test_x.py::test_wrapper"]
    r = producer.study(a, b, ids)
    assert r == producer.study(dict(reversed(a.items())), b, reversed(ids))
    assert checker.verify(a, b, ids, r)
    for sid in ids:
        row = r["tests"][sid]["head"]
        assert row["spelling"] == [TARGET]
        assert row["owners"] == ([TARGET] if sid == SID else [])
        assert row["state"] == "open"


def test_provenance_corruption():
    args = pair("w.obj.x")
    r = run(args)
    for change in ("accesses", "trace", "state", "spelling", "owners"):
        tampered = copy.deepcopy(r)
        tampered["tests"][SID]["head"][change] = []
        assert not checker.verify(*args, [SID], tampered)
    tampered = copy.deepcopy(r)
    tampered["tests"][SID]["head"]["trace"][0][1] = True
    assert not checker.verify(*args, [SID], tampered)
    assert not checker.verify(*args, [SID], r | {"targets": {}})
    assert not checker.verify(*args, [SID], r | {"withdraw": True})
    assert not checker.verify(args[0], args[1] | {"added.py": ""}, [SID], r)
    assert not checker.verify(*args, [], r)
    assert not checker.verify(*args, [SID], None)


@pytest.mark.parametrize("bad", ["", "class Base: pass\n", "def broken(:\n", " " * 500001])
def test_incomplete_inputs(bad):
    a, b = pair("a.x")
    b["test_x.py"] = bad
    r = run((a, b))
    assert r["refusal"] and not r["tests"]


def test_exhausted_recursive_path_stays_open():
    loop = "def again(obj):\n    return again(obj)\n"
    row = run(pair("again(b).x", loop + SOURCE))["tests"][SID]["head"]
    assert row["state"] == "open"


def test_import_alias_does_not_hide_owner_spelling():
    a, b = pair("b.x")
    for side in (a, b):
        side["test_other.py"] = "from test_x import Child as C\ndef test_alias(): C().x\n"
    sid = "test_other.py::test_alias"
    r = producer.study(a, b, [sid])
    assert checker.verify(a, b, [sid], r)
    assert r["tests"][sid]["base"]["owners"] == [TARGET]
    assert r["tests"][sid]["base"]["state"] == "open"


def test_added_test_has_no_base_lookup():
    a, b = pair("a.x")
    a["test_x.py"] = a["test_x.py"].partition("def test_go")[0]
    r = run((a, b))["tests"][SID]
    assert r["base"]["state"] == "missing"
    assert r["head"]["accesses"] == [TARGET]


def test_qualified_member_owner_and_real_overrides():
    other = """class New(Child):
    @property
    def x(self):
        return 8
"""
    src = SOURCE.replace("def test_go():", other + "def test_go():")
    r = run(pair("New().x\nb.x = 3\na.x", src))["tests"][SID]["head"]
    assert r["accesses"] == [TARGET]
    assert [s[2] for s in r["trace"] if s[0] == "get"] == ["test_x.py::New.x#get", TARGET]


def test_duplicate_getter_never_proves_ownership():
    src = SOURCE.replace("class Child", "    @property\n    def x(self): return 3\nclass Child")
    assert run(pair("a.x", src))["refusal"]


def test_deep_syntax_is_a_resource_refusal():
    args = pair("a.x", "def irrelevant(): return " + "a." * 600 + "b\n" + SOURCE)
    r = run(args)
    assert r["refusal"] and not r["tests"]


def test_unchanged_ema_control_is_a_diagnostic_only():
    from scripts import compass_capture_screen

    data = compass_capture_screen.blind_pack("compass_027")["case"]
    base, head = [data["inputs"][r]["files"] for r in ("base", "head")]
    ids = set(data["discovery"]["base"]["discovered_ids"]) & set(
        data["discovery"]["head"]["discovered_ids"]
    )
    assert len(ids) == 13
    report = producer.study(base, head, ids)
    assert checker.verify(base, head, ids, report)
    for side in ("base", "head"):
        rows = {sid: by_revision[side] for sid, by_revision in report["tests"].items()}
        assert all(row["spelling"] for row in rows.values())
        assert {sid for sid, row in rows.items() if row["owners"]} == {
            "tests/test_ema_pytorch.py::test_readme_post_hoc_ema"
        }
        assert all(row["state"] == "open" and not row["trace"] for row in rows.values())


def test_argument_sensitive_factory_and_alias():
    code = """def create(yes):
    if yes:
        return Child()
    return Other()
"""
    a, b = pair("item = create(False)\nitem.x", code + SOURCE)
    b["test_x.py"] = b["test_x.py"].replace("create(False)", "create(True)")
    result = run((a, b))["tests"][SID]
    assert result["base"]["state"] == "closed"
    assert not result["base"]["accesses"]
    assert result["head"]["accesses"] == [TARGET]


@pytest.mark.parametrize(
    "control",
    [
        "if False:\n    Child = b\nChild().x",
        "try:\n    b.x\nfinally:\n    a.x",
        "if Other():\n    a.x",
        "if b.x:\n    a.x",
        "def delayed():\n    return a.x\ndelayed()",
        "def delayed():\n    yield a.x\ndelayed()",
    ],
)
def test_unsupported_control_flow(control):
    assert run(pair(control))["tests"][SID]["head"]["state"] == "open"
