"""Patches of unittest.mock and of the pytest-mock fixture."""

import builtins

from scripts.avoid_check_builtin import rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_mock import (
    CLASSES,
    automatic,
    build,
    is_async,
    is_default,
    mock_constant,
    new_mock,
    recorded,
)
from scripts.avoid_check_object import SLOT, value_of
from scripts.avoid_check_values import (
    MISSING,
    Bound,
    Class,
    Function,
    Generator,
    Instance,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Unknown,
)


class PatchKind(Kind):
    """patch, patch.object and patch.dict before, during and after their use."""

    def start(self, m, v):
        """Replace the target. Returns the new object."""
        d = v.data
        if d["active"]:
            raise Stop("patch that is started twice")
        m.note_native(v)
        if d["what"] == "dict":
            return (yield from self.start_table(m, v))
        target, name = d["target"], d["name"]
        if d["path"] is not None:
            target, name = yield from m.locate(d["path"])
        d["holder"], d["key"] = target, name
        value = yield from self.present(m, target, name)
        if value is MISSING and not d["options"].get("create"):
            if not (isinstance(target, Module) and hasattr(builtins, name)):
                raise m.error(AttributeError, f"does not have the attribute '{name}'")
        d["old"] = yield from m.original(target, name)
        new = d["new"]
        if new is MISSING:
            new = yield from self.fresh(m, v, value, target)
        d["active"] = True
        with m.undone_by(v):
            yield from m.replace(target, name, new)
        return new

    def present(self, m, target, name):
        """The value that the target shows now."""
        if isinstance(target, (Unknown, Outer, Native)):
            return (yield from m.attribute(target, name))
        if isinstance(target, Class):
            found = m.find(target, name)
            return MISSING if found is None else None if found[0] is SLOT else found[0]
        if isinstance(target, Instance) and name not in target.attrs:
            found = m.find(target.cls, name) if isinstance(target.cls, Class) else None
            return MISSING if found is None else found[0]
        try:
            return (yield from m.attribute(target, name))
        except Raised:
            return MISSING

    def fresh(self, m, v, value, target):
        """The mock that replaces a target when no object was given."""
        options = {k: x for k, x in v.data["options"].items() if k != "create"}
        maker = options.pop("new_callable", None)
        if maker is not None:
            return (yield from m.call(maker, [], options))
        auto = options.pop("autospec", None)
        if auto not in (None, False):
            spec = value if auto is True else auto
            if isinstance(target, Class) and isinstance(spec, Function):
                raise Stop("specification of a method")
            return (yield from automatic(m, spec, False, options))
        given = [k for k in ("spec", "spec_set") if options.get(k) not in (None, False)]
        for key in given:
            if options[key] is True:
                options[key] = value
        title = "AsyncMock" if not given and is_async(value) else "MagicMock"
        found = yield from build(m, title, [], options)
        spec = found.data["spec"]
        if isinstance(spec, Class) and found.data["returns"] is MISSING:
            found.data["returns"] = new_mock("NonCallableMagicMock", spec=spec)
        return found

    def start_table(self, m, v):
        d = v.data
        table = d["target"]
        if isinstance(table, str):
            holder, name = yield from m.locate(table)
            table = yield from m.attribute(holder, name)
        d["holder"], d["old"] = table, snapshot(table)
        d["active"] = True
        with m.undone_by(v):
            if d["options"].get("clear"):
                if not isinstance(table, Table):
                    raise Stop("environment is cleared")
                m.mutate(table)
                table.items = {}
            for k, x in d["new"]:
                yield from m.set_item(table, k, x)
        return table

    def stop(self, m, v):
        d = v.data
        if not d["active"]:
            return
        d["active"] = False
        with m.undone_by(v):
            if d["what"] == "dict":
                restore(m, d["holder"], d["old"])
            else:
                yield from m.restore(d["holder"], d["key"], d["old"])
        m.active.pop(id(v), None)

    def attribute(self, m, v, name):
        def start(machine, args, named):
            found = yield from self.start(machine, v)
            machine.patches.append(v)
            return found

        def stop(machine, args, named):
            if v in machine.patches:
                machine.patches.remove(v)
            yield from self.stop(machine, v)

        if name in ("start", "__enter__"):
            return Bound(f"patch.{name}", start, (v,))
        if name in ("stop", "__exit__"):
            return Bound(f"patch.{name}", stop, (v,))
        raise Stop(f"{name} of a patch")
        yield

    def enter(self, m, v, asynchronous):
        value = yield from self.start(m, v)

        def leave(failure):
            yield from self.stop(m, v)
            return False

        return value, leave, True

    def call(self, m, v, args, named):
        """The patch decorates a function or every test method of a class."""
        target = args[0]
        if isinstance(target, Class):
            for name, value in list(target.names.items()):
                if name.startswith("test") and isinstance(value, (Function, Native)):
                    target.names[name] = self.wrap(m, copied(v), value)
            return target
        return self.wrap(m, v, target)
        yield

    def wrap(self, m, v, target):
        if isinstance(target, Native) and target.kind == "patched":
            target.data["patches"].append(v)
            target.data["added"] += supplies(v)
            return target
        if not isinstance(target, (Function, Native)):
            raise Stop("patch around another object")
        return Native("patched", function=target, patches=[v], added=supplies(v), keywords=())


def supplies(v):
    """The patch adds an argument to the function that it decorates."""
    return int(v.data["what"] != "dict" and v.data["new"] is MISSING)


def copied(v):
    return Native("patcher", **{**v.data, "active": False})


def snapshot(table):
    if isinstance(table, Table):
        return (None if table.items is None else dict(table.items), table.wild)
    if isinstance(table, Native) and table.kind == "environ":
        return dict(table.data["known"])
    raise Stop("patch of another mapping")


def restore(m, table, old):
    if isinstance(table, Table):
        m.mutate(table)
        table.items, table.wild = old
    else:
        m.note_native(table)
        table.data["known"].clear()
        table.data["known"].update(old)


class PatchedKind(Kind):
    """A function that runs inside of its patches."""

    def call(self, m, v, args, named):
        made, active, failure, found = [], [], None, None
        m.guards.append(True)
        try:
            for p in v.data["patches"]:
                p = copied(p)
                value = yield from KINDS["patcher"].start(m, p)
                active.append(p)
                if supplies(p):
                    made.append(value)
            found = yield from m.call(v.data["function"], [*args, *made], named)
            if isinstance(found, Generator):
                if found.kind != "coroutine":
                    raise Stop("patch around a generator")
                found, active = Native("patched coroutine", body=found, patches=active), []
        except Raised as error:
            failure = error
        m.guards.pop()
        for p in reversed(active):
            yield from KINDS["patcher"].stop(m, p)
        if failure is not None:
            raise failure
        return found

    def attribute(self, m, v, name):
        return (yield from m.attribute(v.data["function"], name))


class PatchedCoroutineKind(Kind):
    """The coroutine of a patched function. Its patches end with it."""

    def wait(self, m, v):
        failure = found = None
        m.guards.append(True)
        try:
            found = yield from m.wait(v.data["body"])
        except Raised as error:
            failure = error
        m.guards.pop()
        for p in reversed(v.data["patches"]):
            yield from KINDS["patcher"].stop(m, p)
        if failure is not None:
            raise failure
        return found


def patcher(what, target=None, name=None, path=None, new=MISSING, options=None):
    data = dict(what=what, target=target, name=name, path=path, new=new, options=options or {})
    return Native("patcher", **data, holder=None, key=None, old=MISSING, active=False)


@rule("unittest.mock.patch")
def patch_rule(m, args, named):
    named = dict(named)
    path = args[0] if args else named.pop("target", None)
    if not isinstance(path, str):
        raise Stop("computed target of a patch")
    new = args[1] if len(args) > 1 else named.pop("new", MISSING)
    if len(args) > 2 or "**" in named:
        raise Stop("options of a patch")
    return patcher("attribute", path=path, new=dropped(new), options=named)
    yield


def dropped(new):
    return MISSING if is_default(new) else new


@rule("unittest.mock.patch.object")
def patch_object_rule(m, args, named):
    named = dict(named)
    target = args[0] if args else named.pop("target", None)
    name = args[1] if len(args) > 1 else named.pop("attribute", None)
    new = args[2] if len(args) > 2 else named.pop("new", MISSING)
    if not isinstance(name, str) or len(args) > 3 or isinstance(target, str) or "**" in named:
        raise Stop("computed target of a patch")
    return patcher("attribute", target=target, name=name, new=dropped(new), options=named)
    yield


@rule("unittest.mock.patch.dict")
def patch_dict_rule(m, args, named):
    named = dict(named)
    target = args[0] if args else named.pop("in_dict", None)
    clear = args[2] if len(args) > 2 else named.pop("clear", False)
    values = args[1] if len(args) > 1 else named.pop("values", None)
    pairs = [] if values is None else (yield from m.pairs(values))
    if pairs is None or "**" in named or isinstance(clear, Unknown):
        raise Stop("undecided values of a patch")
    new = (*map(tuple, pairs), *named.items())
    return patcher("dict", target=target, new=new, options={"clear": clear})


@rule("unittest.mock.patch.multiple")
def patch_multiple_rule(m, args, named):
    raise Stop("patch.multiple")
    yield


@rule("unittest.mock.patch.stopall")
def stop_all_rule(m, args, named):
    while m.patches:
        yield from KINDS["patcher"].stop(m, m.patches.pop())


# The fixture of pytest-mock -------------------------------------------------------------------


class MockerKind(Kind):
    """mocker.patch starts at once and ends with the test."""

    def attribute(self, m, v, name):
        if name == "patch":
            return Native("mocker patch", owner=v)
        if name in CLASSES or name in ("create_autospec", "mock_open"):
            return m.outer_attribute(m.outer_module("unittest.mock"), name)
        if name in ("ANY", "DEFAULT", "sentinel", "call"):
            return mock_constant(m, name)
        if name in ("stub", "async_stub"):
            title = "AsyncMock" if name == "async_stub" else "MagicMock"
            return Bound(name, lambda k, a, n: value_of(new_mock(title)))
        if name == "spy":
            return Bound("mocker.spy", self.spy, (v,))
        if name == "stopall":
            return Bound("mocker.stopall", stop_all_rule, (v,))
        raise Stop(f"mocker.{name}")
        yield

    def spy(self, m, args, named):
        target, name = args
        if not isinstance(name, str) or isinstance(target, Class):
            raise Stop("spy on a class")
        value = yield from m.attribute(target, name)
        new = new_mock("AsyncMock" if is_async(value) else "MagicMock", effect=value)
        return (yield from begin(m, patcher("attribute", target=target, name=name, new=new)))


def begin(m, p):
    found = yield from KINDS["patcher"].start(m, p)
    p.data["mocker"] = True
    m.patches.append(p)
    return found


class MockerPatchKind(Kind):
    def call(self, m, v, args, named):
        return (yield from begin(m, (yield from patch_rule(m, args, named))))

    def attribute(self, m, v, name):
        makers = {"object": patch_object_rule, "dict": patch_dict_rule}
        if name == "stopall":
            return Bound("mocker.stopall", stop_all_rule, (v,))
        if name not in makers:
            raise Stop(f"mocker.patch.{name}")

        def run(machine, args, named):
            return (yield from begin(machine, (yield from makers[name](machine, args, named))))

        return Bound(f"mocker.patch.{name}", run, (v,))
        yield


class CallMakerKind(Kind):
    """unittest.mock.call itself."""

    def call(self, m, v, args, named):
        return recorded(args, named)
        yield

    def attribute(self, m, v, name):
        return Native("other call")
        yield


KINDS.update(
    {
        "patcher": PatchKind(),
        "patched": PatchedKind(),
        "patched coroutine": PatchedCoroutineKind(),
        "mocker": MockerKind(),
        "mocker patch": MockerPatchKind(),
        "call maker": CallMakerKind(),
    }
)
