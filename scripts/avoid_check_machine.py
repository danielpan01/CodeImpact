"""The abstract machine: all parts together, with coroutines and members of outside bases."""

import ast
import collections
import contextlib
import enum
import operator
import typing

from scripts import avoid_check_asyncio as _asyncio
from scripts.avoid_check_builtin import Builtins, fill
from scripts.avoid_check_files import pure as _pure  # noqa: F401  registers its rules
from scripts.avoid_check_kinds import KINDS, Kind, Natives
from scripts.avoid_check_library import Library, index_rules
from scripts.avoid_check_mock import mock_constant
from scripts.avoid_check_object import SLOT, Objects, value_of
from scripts.avoid_check_patch import patch_rule as _patch  # noqa: F401  registers its rules
from scripts.avoid_check_protocol import Protocols
from scripts.avoid_check_pytest import CASES, Patching, case_rule
from scripts.avoid_check_record import Records
from scripts.avoid_check_run import Syntax
from scripts.avoid_check_startup import Startup
from scripts.avoid_check_state import State
from scripts.avoid_check_values import (
    END,
    MISSING,
    Bound,
    Broken,
    Class,
    Function,
    Generator,
    Group,
    Instance,
    Listing,
    Native,
    Outer,
    Raised,
    Scope,
    Stop,
    Table,
    Thing,
    Unknown,
    plain,
)

SAME = {"typing_extensions": "typing", "mock": "unittest.mock"}
IMMUTABLE = (str, int, float, bytes, tuple, frozenset, complex)
RELEASE = {
    operator.lt: "__lt__",
    operator.le: "__le__",
    operator.gt: "__gt__",
    operator.ge: "__ge__",
}


class ReleaseKind(Kind):
    """sys.version_info. Only the major version 3 is decided."""

    def attribute(self, m, v, name):
        if name == "major":
            return 3
        if name in ("minor", "micro", "releaselevel", "serial"):
            return m.release(("part", name), "str" if name == "releaselevel" else "int")
        raise Stop(f"{name} of the release")
        yield

    def item(self, m, v, index):
        if isinstance(index, Native) and index.kind == "slice":
            start, last, step = index.data["parts"] or ("", "", "")
            if start in (None, 0) and step in (None, 1) and last != 1:
                return v
            raise Stop("part of the release")
        if index == 0:
            return 3
        return m.release(("item", repr(index)), None)
        yield

    def contains(self, m, v, x):
        return Unknown("bool", "release")

    def equal(self, m, a, b):
        return Unknown("bool", "release")


class LaterKind(Kind):
    """Calls that are registered for the end of the process or of the test."""


KINDS["release"], KINDS["later"] = ReleaseKind(), LaterKind()


class Machine(
    State, Startup, Syntax, Objects, Protocols, Natives, Builtins, Records, Library, Patching
):
    def setup(self):
        self.hashed, self.marks, self.skipped = {}, {}, {}
        self.possible, self.vague, self.replaced = {}, 0, False
        self.special, self.releases, self.patches = {}, {}, []
        self.cleanups, self.later = Native("later", calls=[]), Native("later", calls=[])
        self.objects = {}
        self.payloads = {
            dict: Table,
            list: Listing,
            set: Group,
            collections.OrderedDict: lambda: Table(kind="OrderedDict"),
            collections.defaultdict: lambda: Table(kind="defaultdict"),
            collections.Counter: lambda: Table(kind="Counter"),
            collections.deque: lambda: Listing(kind="deque"),
        }
        self.actions = {}
        for name in dir(type(self)):
            if name.startswith(("s_", "e_")) and hasattr(ast, name[2:]):
                self.actions[getattr(ast, name[2:])] = getattr(self, name)
        self.actions[ast.AsyncFunctionDef] = self.s_FunctionDef
        self.actions[ast.Nonlocal] = self.s_Global

    def s_TryStar(self, s, fr):
        raise Stop("except*")
        yield

    def s_TypeAlias(self, s, fr):
        self.store(s.name.id, Native("typing", name="alias"), fr)
        return
        yield

    # Bookkeeping ------------------------------------------------------------------------------

    @contextlib.contextmanager
    def perhaps(self):
        """What runs here may also not run."""
        self.vague += 1
        try:
            yield
        finally:
            self.vague -= 1

    def enter(self, fn):
        table = self.possible if self.vague else self.entered
        table[fn.symbol] = None

    def module_scope(self, module):
        return Scope("module", module.node, module, module.names, None, None)

    # Names of the runtime ---------------------------------------------------------------------

    def renamed(self, full):
        """Other names of objects with a rule."""
        if full.startswith("pytest.mark."):
            return Native("mark", name=full[len("pytest.mark.") :], args=(), named={})
        top, _, rest = full.partition(".")
        if top in SAME and rest and "." not in rest:
            if top == "typing_extensions":
                if hasattr(typing, rest):
                    real = getattr(typing, rest)
                    return real if plain(real) else self.outer_of(real, f"typing.{rest}")
            else:
                return self.outer_attribute(self.outer_module("unittest.mock"), rest)
        return None

    def process_value(self, full):
        """Objects that describe the process."""
        if full == "sys.modules":
            if not self.loose:
                raise Broken("reads sys.modules")
            return Native("module table")
        top, _, name = full.rpartition(".")
        if top == "unittest.mock":
            return mock_constant(self, name)
        found = self.special.get(full)
        if found is None:
            if full == "os.environ":
                found = Native("environ", known={})
            elif full == "sys.path":
                found = Native("search path")
            elif full == "sys.version_info":
                found = Native("release")
            elif full == "sys.argv":
                found = Listing(None)
            else:
                found = self.calm_value(None, full)
            self.special[full] = found
        return found

    def release(self, key, kind):
        """One question about the release always has the same answer."""
        if key not in self.releases:
            self.releases[key] = Unknown(kind, "release")
        return self.releases[key]

    def order_native(self, fn, a, b):
        for x, y, flip in ((a, b, False), (b, a, True)):
            if isinstance(x, Native) and x.kind == "release":
                if not isinstance(y, tuple) or not y or not all(type(v) is int for v in y):
                    raise Stop("comparison of the release")
                if y[0] != 3 or len(y) == 1 or y[1] == 0:
                    pair = ((3, 9, 9), y)
                    return fn(*(pair[::-1] if flip else pair))
                return self.release((RELEASE.get(fn), flip, y), "bool")
        return super().order_native(fn, a, b)

    # Members of outside base classes ----------------------------------------------------------

    def slot_rule(self, real, name):
        if real in CASES or getattr(real, "__name__", "") == "TestCase":
            return case_rule(name)
        if isinstance(real, type) and issubclass(real, enum.Enum):
            if name in ("name", "value"):
                return "value", lambda m, obj: obj.attrs[f"_{name}_"]
            if name in ("__init__", "__new__"):
                return "call", ignored
        if isinstance(real, type) and issubclass(real, BaseException):
            found = self.exception_rule(real, name)
            if found is not None:
                return found
        if name == "__init__" and (real in self.payloads or real in IMMUTABLE):
            return "call", fill_payload
        if real is object:
            if name in OBJECT:
                return "call", OBJECT[name]
            if name == "__class__":
                return "value", lambda m, obj: obj.cls
            if name == "__doc__":
                return "value", lambda m, obj: Unknown(why="documentation")
        if name == "__init__" and real in (typing.Generic, typing.Protocol):
            return "call", ignored
        return None

    def exception_rule(self, real, name):
        if name == "__init__":
            return "call", exception_init
        if name == "with_traceback":
            return "call", lambda m, obj, args, named: value_of(obj)
        if name == "add_note":
            raise Stop("a note on an exception")
        if name in ("__cause__", "__context__"):
            return "value", lambda m, obj: obj.attrs.get(name)
        if name in ("__traceback__", "__notes__", "__suppress_context__"):
            return "value", lambda m, obj: Unknown(why=name)
        if name == "args":
            return "value", lambda m, obj: obj.attrs.get("args", ())
        if name in ("code", "value"):
            return "value", lambda m, obj: first_argument(obj)
        if name in OBJECT:
            return "call", OBJECT[name]
        if not name.startswith("__"):
            return "value", lambda m, obj: Unknown(why=f"{real.__name__}.{name}")
        return None

    def blank(self, cls, args=()):
        obj = super().blank(cls, args)
        if obj.payload is MISSING and cls.members is None:
            for c in cls.order:
                if isinstance(c, Outer) and c.real in IMMUTABLE:
                    obj.payload = self.drive(self.call(self.outer_of(c.real), list(args)))
                    break
        found = self.find(cls, "__del__")
        if found is not None and found[0] not in (SLOT, MISSING):
            self.objects[obj] = None
        return obj

    # Coroutines -------------------------------------------------------------------------------

    def pause(self):
        yield from _asyncio.pause(self)

    def lonely(self):
        _asyncio.lonely(self)

    def wait(self, value):
        """await value"""
        if isinstance(value, Generator) and value.kind == "coroutine":
            if value.state != "new":
                raise self.error(RuntimeError, "cannot reuse already awaited coroutine")
            if (yield from self.resume(value)) is not END:
                raise Stop("coroutine that yields")
            return None if value.result is MISSING else value.result
        if isinstance(value, Native):
            return (yield from self.kind_of(value).wait(self, value))
        if isinstance(value, (Unknown, Outer)):
            if isinstance(value, Unknown) and value.wild > 1:
                raise Stop("await of an undecided object")
            if not getattr(value, "calm", False):
                self.outside("await", [], {})
            yield from self.pause()
            self.hazard("await")
            return Unknown(why="awaited value", wild=getattr(value, "wild", 0))
        if isinstance(value, Instance):
            found = yield from self.call_special(value, "__await__", [])
            if found is not MISSING and isinstance(found, Generator):
                if (yield from self.resume(found)) is END:
                    return None if found.result is MISSING else found.result
            raise Stop("await of an object")
        raise self.error(TypeError, "object can't be used in 'await' expression")

    def advance_async(self, source, failure=None):
        """The next item of an asynchronous iterator or END."""
        if isinstance(source, Generator) and source.kind == "async_generator":
            return (yield from self.resume(source, failure=failure))
        if isinstance(source, Instance):
            try:
                found = yield from self.call_special(source, "__anext__", [])
                if found is MISSING:
                    raise self.error(TypeError, "not an asynchronous iterator")
                return (yield from self.wait(found))
            except Raised as error:
                if self.belongs(error.value, self.outer_of(StopAsyncIteration)) is True:
                    return END
                raise
        raise Stop("asynchronous iteration over a library object")

    def async_generator_attribute(self, obj, name):
        if name == "__aiter__":
            return Bound(name, lambda m, a, k: value_of(obj), (obj,))
        raise Stop(f"{name} of an asynchronous generator")

    # The end of a run -------------------------------------------------------------------------

    def finish(self):
        """Suspended generators, registered calls and released objects at the end."""
        while self.class_cleanups:
            fn, args, named = self.class_cleanups.pop()
            yield from self.call(fn, list(args), named)
        for p in [p for p in self.patches if p.data.get("mocker")]:
            yield from KINDS["patcher"].stop(self, p)
        for fn, args, named in reversed(self.later.data["calls"]):
            yield from self.call(fn, list(args), named)
        # The moment is not known. An effect on other state could be seen earlier.
        with self.perhaps():
            for g in [t for t in type(self.later).heap if isinstance(t, Generator)]:
                if g.state == "suspended" and g.kind == "generator":
                    scopes = {("var", g.scope.node)} if g.scope else set()
                    yield from self.let_go(self.close(g), scopes, g)
            for obj in list(self.objects):
                own = {("attr", self.holder_name(obj))}
                found = self.find(obj.cls, "__del__") if isinstance(obj.cls, Class) else None
                if found is not None and isinstance(found[0], Function):
                    self.lent[found[0].symbol] = None
                yield from self.let_go(self.call_special(obj, "__del__", []), own, obj)

    def let_go(self, body, own, thing):
        """Run a finalizer. Its exceptions are ignored."""
        self.late = Thing.clock, own, thing
        self.guards.append(True)
        try:
            yield from body
        except Raised:
            return
        finally:
            self.guards.pop()
            self.late = None


def ignored(m, obj, args, named):
    return None
    yield


def first_argument(obj):
    args = obj.attrs.get("args", ())
    return args[0] if isinstance(args, tuple) and args else None


def exception_init(m, obj, args, named):
    if named:
        raise m.error(TypeError, "exception takes no keyword arguments")
    m.write_attribute(obj, "args", tuple(args))
    return None
    yield


def fill_payload(m, obj, args, named):
    """The constructors of builtin containers on an object of a subclass."""
    kind = getattr(obj.payload, "kind", None)
    if kind in ("OrderedDict", "Counter") and (args or named):
        if m.redefines(obj, "__setitem__", "update", "get", "__missing__"):
            m.inspect(obj, f"constructor of {kind}")
    if isinstance(obj.payload, Table):
        if kind == "defaultdict" and args:
            obj.payload.factory, args = args[0], args[1:]
        if kind == "Counter":
            yield from m.call(m.value_attribute(obj.payload, "update"), args, named)
        else:
            yield from fill(m, obj.payload, args, named)
    elif isinstance(obj.payload, Listing) and args:
        yield from m.extend(obj.payload, args[0])
    elif isinstance(obj.payload, Group) and args and not obj.payload.frozen:
        for v in (yield from m.unpack(args[0])) or ():
            yield from m.add_member(obj.payload, v)


def object_init(m, obj, args, named):
    if (args or named) and getattr(obj.cls, "real", None) is object:
        raise m.error(TypeError, "object.__init__() takes exactly one argument")
    if (args or named) and isinstance(obj.cls, Class):
        found, own = m.find(obj.cls, "__new__"), m.find(obj.cls, "__init__")
        fixed = type(obj.payload) in IMMUTABLE and (own is None or own[0] is SLOT)
        if (found is None or found[0] is SLOT) and not fixed:
            raise m.error(TypeError, f"{obj.cls.name}() takes no arguments")
    return None
    yield


def object_set(m, obj, args, named):
    if not isinstance(args[0], str):
        raise Stop("computed attribute name")
    m.write_attribute(obj, args[0], args[1])
    return None
    yield


def object_get(m, obj, args, named):
    if not isinstance(args[0], str):
        raise Stop("computed attribute name")
    return (yield from m.instance_attribute(obj, args[0], plainly=True))


def object_delete(m, obj, args, named):
    if not isinstance(args[0], str) or args[0] not in obj.attrs:
        raise m.error(AttributeError, "attribute")
    m.write_attribute(obj, args[0], None)
    del obj.attrs[args[0]]
    return None
    yield


def object_equal(m, obj, args, named):
    return True if args[0] is obj else NotImplemented
    yield


def object_unequal(m, obj, args, named):
    found = yield from m.call_special(obj, "__eq__", args)
    if found is NotImplemented:
        return found
    if found is MISSING:
        return False if args[0] is obj else NotImplemented
    verdict = yield from m.truth(found, fork=False)
    return m.negation(verdict) if isinstance(verdict, Unknown) else not verdict


def object_hash(m, obj, args, named):
    return Unknown("int", "hash")
    yield


def object_repr(m, obj, args, named):
    return Unknown("str", "text of an object")
    yield


def object_text(m, obj, args, named):
    found = yield from m.call_special(obj, "__repr__", [])
    return Unknown("str", "text of an object") if found is MISSING else found


def object_format(m, obj, args, named):
    return (yield from m.text(obj))


OBJECT = {
    "__init__": object_init,
    "__setattr__": object_set,
    "__getattribute__": object_get,
    "__delattr__": object_delete,
    "__eq__": object_equal,
    "__ne__": object_unequal,
    "__hash__": object_hash,
    "__repr__": object_repr,
    "__str__": object_text,
    "__format__": object_format,
    "__init_subclass__": ignored,
}
Library.rules, Library.foreign = index_rules()
