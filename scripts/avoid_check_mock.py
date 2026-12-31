"""unittest.mock: mocks, recorded calls and assertions about them."""

import ast
import types
import unittest.mock

from scripts.avoid_check_builtin import one, rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_values import (
    END,
    MISSING,
    Bound,
    Class,
    Descriptor,
    Function,
    Generator,
    Instance,
    Iterator,
    Listing,
    Method,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Unknown,
)

MAGIC = set(
    """__enter__ __exit__ __len__ __iter__ __getitem__ __setitem__ __delitem__ __contains__
    __bool__ __str__ __int__ __float__ __hash__ __eq__ __ne__ __lt__ __gt__ __le__ __ge__ __next__
    __aenter__ __aexit__ __aiter__ __call__ __fspath__ __index__ __repr__""".split()
)
CLASSES = {
    "Mock": unittest.mock.Mock,
    "MagicMock": unittest.mock.MagicMock,
    "AsyncMock": unittest.mock.AsyncMock,
    "NonCallableMock": unittest.mock.NonCallableMock,
    "NonCallableMagicMock": unittest.mock.NonCallableMagicMock,
    "PropertyMock": unittest.mock.PropertyMock,
}
MISSPELLED = ("assert", "assret", "asert", "aseert", "assrt", "called_")


def new_mock(title="MagicMock", **options):
    data = dict(
        title=title,
        spec=None,
        strict=False,
        returns=MISSING,
        effect=None,
        wraps=None,
        children={},
        calls=[],
        signature=None,
        vague=False,
    )
    return Native("mock", **{**data, **options})


class MockKind(Kind):
    """Mock, MagicMock, AsyncMock and PropertyMock."""

    def child(self, m, v, name):
        """The mock that an attribute access creates."""
        title = v.data["title"].replace("NonCallable", "")
        if title in ("AsyncMock", "PropertyMock"):
            title = "MagicMock"
        spec = self.member(m, v, name) if v.data["spec"] is not None else None
        if name in ("__aenter__", "__aexit__") or is_async(spec):
            title = "AsyncMock"
        return new_mock(title)

    def member(self, m, v, name):
        """What the specification has under this name. MISSING when it has nothing."""
        spec = v.data["spec"]
        if isinstance(spec, Instance) and isinstance(spec.cls, Class):
            if name in spec.attrs:
                return spec.attrs[name]
            spec = spec.cls
        if isinstance(spec, Class):
            found = m.find(spec, name)
            return MISSING if found is None else found[0]
        if isinstance(spec, tuple):
            return None if name in spec else MISSING
        if isinstance(spec, Function):
            known = hasattr(types.FunctionType, name) or name in spec.attrs
            return None if known else MISSING
        if isinstance(spec, Module):
            if name in spec.names:
                return m.drive(m.module_attribute(spec, name))
            return MISSING
        if isinstance(spec, Outer) and spec.real is not MISSING:
            return None if hasattr(spec.real, name) else MISSING
        return None

    def attribute(self, m, v, name):
        d = v.data
        if name in d["children"]:
            return d["children"][name]
        if name == "return_value":
            if d["returns"] is MISSING:
                m.note_native(v)
                d["returns"] = new_mock("Mock" if d["title"] == "Mock" else "MagicMock")
            return d["returns"]
        if name == "side_effect":
            return d["effect"]
        if name in ("called", "call_count", "await_count"):
            if d["vague"] or name == "await_count":
                return Unknown("bool" if name == "called" else "int", name)
            return bool(d["calls"]) if name == "called" else len(d["calls"])
        if name in ("call_args", "call_args_list", "await_args", "await_args_list"):
            if d["vague"] or name.startswith("await"):
                raise Stop("undecided calls of a mock")
            made = [recorded(*c) for c in d["calls"]]
            if name == "call_args_list":
                return Listing(made)
            return made[-1] if made else None
        if name in ("mock_calls", "method_calls"):
            return Unknown(why=name, wild=2 if m.wildness([v]) else 0)
        if name in CHECKS:
            return Bound(f"mock.{name}", partial_check(CHECKS[name], v), (v,))
        if name == "__class__":
            spec = d["spec"]
            return spec if isinstance(spec, (Class, Outer)) else m.outer_of(CLASSES[d["title"]])
        if name.startswith("__") and name.endswith("__"):
            if name not in MAGIC or d["title"] == "Mock":
                raise m.error(AttributeError, name)
        elif name.startswith(MISSPELLED):
            raise m.error(AttributeError, name)
        elif d["spec"] is not None and self.member(m, v, name) is MISSING:
            raise m.error(AttributeError, f"Mock object has no attribute '{name}'")
        m.note_native(v)
        found = d["children"][name] = self.child(m, v, name)
        return found
        yield

    def assign(self, m, v, name, value):
        m.note_native(v)
        d = v.data
        if name == "return_value":
            d["returns"] = value
        elif name == "side_effect":
            d["effect"] = yield from effect_of(m, value)
        elif d["strict"] and self.member(m, v, name) is MISSING:
            raise m.error(AttributeError, f"Mock object has no attribute '{name}'")
        elif name in ("called", "call_count", "call_args", "__class__"):
            raise Stop(f"assignment to {name} of a mock")
        else:
            d["children"][name] = value
        if v in m.exposed_things:
            m.expose(value)

    def call(self, m, v, args, named):
        d = v.data
        if d["title"].startswith("NonCallable"):
            raise m.error(TypeError, "mock is not callable")
        if any(isinstance(a, Native) and a.kind == "rest" for a in [*args, *named.values()]):
            raise Stop("undecided number of arguments")
        if d["signature"] is not None:
            fn, bound = d["signature"]
            m.bind(fn, [None, *args] if bound else list(args), named)
        m.note_native(v)
        d["calls"].append((tuple(args), dict(named)))
        if d["title"] == "AsyncMock":
            return Native("mock coroutine", mock=v, args=tuple(args), named=dict(named))
        return (yield from self.outcome(m, v, args, named))

    def outcome(self, m, v, args, named):
        """The result of one call after it was recorded."""
        d = v.data
        effect = d["effect"]
        if effect is not None:
            if isinstance(effect, Iterator):
                item = yield from m.advance(effect)
                if item is END:
                    ended = StopAsyncIteration if d["title"] == "AsyncMock" else StopIteration
                    raise m.error(ended)
                if is_exception(m, item):
                    yield from throw(m, item)
                if not is_default(item):
                    return item
            elif is_exception(m, effect):
                yield from throw(m, effect)
            else:
                found = yield from m.call(effect, list(args), named)
                if d["title"] == "AsyncMock" and isinstance(found, Generator):
                    if found.kind == "coroutine":
                        found = yield from m.wait(found)
                if not is_default(found):
                    return found
        if d["returns"] is MISSING and d["wraps"] is not None:
            return (yield from m.call(d["wraps"], list(args), named))
        return (yield from self.attribute(m, v, "return_value"))

    # Magic methods ----------------------------------------------------------------------------

    def magic(self, m, v, name, args):
        """Call a configured magic method. MISSING when nobody configured it."""
        found = v.data["children"].get(name, MISSING)
        if found is not MISSING:
            return (yield from m.call(found, args))
        if v.data["title"] == "Mock":
            raise m.error(TypeError, f"'Mock' object does not support {name}")
        return MISSING

    def settled(self, m, v, name, args, default):
        found = m.drive(self.magic(m, v, name, args))
        return default if found is MISSING else found

    def truth(self, m, v):
        found = v.data["children"].get("__bool__", MISSING)
        if found is MISSING:
            return True
        return m.drive(m.truth(m.drive(m.call(found, []))))

    def size(self, m, v):
        return self.settled(m, v, "__len__", [], 0)

    def contains(self, m, v, x):
        found = self.settled(m, v, "__contains__", [x], False)
        return m.drive(m.truth(found, fork=False))

    def equal(self, m, a, b):
        first, other = (a, b) if isinstance(a, Native) and a.kind == "mock" else (b, a)
        if "__eq__" in first.data["children"]:
            return self.settled(m, first, "__eq__", [other], False)
        if isinstance(other, Native) and other.kind == "any":
            return True
        return a is b or (Unknown("bool", "mock") if isinstance(other, Unknown) else False)

    def item(self, m, v, index):
        found = yield from self.magic(m, v, "__getitem__", [index])
        if found is not MISSING:
            return found
        getter = yield from self.attribute(m, v, "__getitem__")
        return (yield from m.call(getter, [index]))

    def set_item(self, m, v, index, value):
        yield from self.magic(m, v, "__setitem__", [index, value])

    def iterate(self, m, v):
        found = yield from self.magic(m, v, "__iter__", [])
        return (yield from m.iterate(() if found is MISSING else found))

    def enter(self, m, v, asynchronous):
        first, last = ("__aenter__", "__aexit__") if asynchronous else ("__enter__", "__exit__")
        value = yield from m.call((yield from self.attribute(m, v, first)), [])
        if asynchronous:
            value = yield from m.wait(value)

        def leave(failure):
            handler = v.data["children"].get(last, MISSING)
            if handler is MISSING:
                return False
            if isinstance(handler, Native) and handler.kind == "mock":
                if handler.data["returns"] is MISSING and handler.data["effect"] is None:
                    handler.data["calls"].append((tuple(m.triple(failure)), {}))
                    return False
            found = yield from m.call(handler, m.triple(failure))
            if asynchronous:
                found = yield from m.wait(found)
            return failure is not None and (yield from m.truth(found))

        return value, leave, True

    def belongs(self, m, v, real):
        if issubclass(CLASSES[v.data["title"]], real):
            return True
        spec = v.data["spec"]
        if isinstance(spec, Outer) and isinstance(spec.real, type):
            return issubclass(spec.real, real)
        if isinstance(spec, Class):
            return any(isinstance(c, Outer) and c.real is real for c in spec.order)
        return None if isinstance(spec, Outer) else False


def is_async(value):
    while isinstance(value, (Descriptor, Method)):
        value = value.function
    if isinstance(value, Function):
        return isinstance(value.node, ast.AsyncFunctionDef) and not value.info.generator
    return isinstance(value, Native) and value.kind == "mock" and value.data["title"] == "AsyncMock"


def is_default(value):
    return (
        isinstance(value, Native) and value.kind == "sentinel" and value.data["name"] == "DEFAULT"
    )


def is_exception(m, value):
    """The side effect is an exception class or object, which the mock raises."""
    if isinstance(value, Class):
        return any(isinstance(c, Outer) and is_error(c.real) for c in value.order)
    if isinstance(value, Outer):
        return is_error(value.real)
    if isinstance(value, Instance):
        return m.exceptional(value)
    if isinstance(value, Unknown):
        if value.kind is None:
            raise Stop("undecided side effect")
        return value.kind == "exception"
    return False


def is_error(real):
    return isinstance(real, type) and issubclass(real, BaseException)


def throw(m, value):
    if isinstance(value, (Class, Outer)):
        value = yield from m.call(value, [])
    raise Raised(value)


def effect_of(m, value):
    """A list of results becomes an iterator, everything else stays."""
    if isinstance(value, (Listing, tuple, Iterator)):
        return (yield from m.iterate(value))
    if isinstance(value, Generator):
        items = yield from m.unpack(value)
        return m.sequence_iterator(items, items)
    return value


# Recorded calls -------------------------------------------------------------------------------


def recorded(args, named):
    return Native("call", args=tuple(args), named=dict(named))


class CallKind(Kind):
    """One recorded or expected call."""

    def attribute(self, m, v, name):
        if name == "args":
            return v.data["args"]
        if name == "kwargs":
            return Table(v.data["named"])
        if name.startswith("_") or name in ("count", "index"):
            raise Stop(f"{name} of a recorded call")
        return Native("other call")
        yield

    def call(self, m, v, args, named):
        return Native("other call")
        yield

    def item(self, m, v, index):
        if index in (0, -2):
            return v.data["args"]
        if index in (1, -1):
            return Table(v.data["named"])
        raise Stop("part of a recorded call")
        yield

    def iterate(self, m, v):
        parts = [v.data["args"], Table(v.data["named"])]
        return m.sequence_iterator(parts, parts)
        yield

    def size(self, m, v):
        return 2

    def equal(self, m, a, b):
        if all(isinstance(x, Native) and x.kind == "call" for x in (a, b)):
            return m.drive(same_call(m, a.data, b.data))
        return Unknown("bool", "recorded call")


class OtherCallKind(Kind):
    """call.name(...): only compared with recorded children, which are undecided."""

    def attribute(self, m, v, name):
        return v
        yield

    def call(self, m, v, args, named):
        return v
        yield

    def equal(self, m, a, b):
        return Unknown("bool", "recorded call")


def same_call(m, a, b):
    if len(a["args"]) != len(b["args"]) or a["named"].keys() != b["named"].keys():
        return False
    left = [*a["args"], *(a["named"][k] for k in sorted(a["named"]))]
    right = [*b["args"], *(b["named"][k] for k in sorted(b["named"]))]
    return (yield from m.equal_items(left, right))


class AnyKind(Kind):
    def equal(self, m, a, b):
        return True


class SentinelKind(Kind):
    def equal(self, m, a, b):
        return a is b


class SentinelsKind(Kind):
    def attribute(self, m, v, name):
        known = v.data["known"]
        if name not in known:
            known[name] = Native("sentinel", name=name)
        return known[name]
        yield


class MockCoroutineKind(Kind):
    """The awaitable that an AsyncMock returns."""

    def wait(self, m, v):
        d = v.data
        return (yield from KINDS["mock"].outcome(m, d["mock"], list(d["args"]), d["named"]))

    def attribute(self, m, v, name):
        if name == "close":
            return Bound("close", lambda k, a, n: iter(()), (v,))
        raise Stop(f"{name} of a coroutine")
        yield


def mock_constant(m, name):
    """ANY, DEFAULT, call and the factory of sentinels exist once."""
    found = m.special.get(f"mock.{name}")
    if found is None:
        made = {
            "ANY": ("any", {}),
            "sentinel": ("sentinels", {"known": {}}),
            "call": ("call maker", {}),
        }
        kind, data = made.get(name, ("sentinel", {"name": name}))
        found = m.special[f"mock.{name}"] = Native(kind, **data)
    return found


# Assertions about calls -----------------------------------------------------------------------


def partial_check(check, v):
    def run(m, args, named):
        return (yield from check(m, v, args, named))

    return run


def expect(m, verdict):
    """An undecided comparison holds, unless a handler could see the failure."""
    if isinstance(verdict, Unknown):
        if m.sensitive() and m.choose(2, "assertion"):
            raise m.stated(AssertionError, "undecided assertion")
    elif not verdict:
        raise m.stated(AssertionError, "expected call not found")


def counted(test):
    def check(m, v, args, named):
        expect(m, Unknown("bool", "calls") if v.data["vague"] else test(len(v.data["calls"])))
        return None
        yield

    return check


def check_last(once):
    def check(m, v, args, named):
        calls = v.data["calls"]
        if v.data["vague"]:
            expect(m, Unknown("bool", "calls"))
        elif not calls or once and len(calls) != 1:
            expect(m, False)
        else:
            wanted = {"args": tuple(args), "named": named}
            found = yield from same_call(m, data_of(calls[-1]), wanted)
            expect(m, (yield from m.truth(found, fork=False)))

    return check


def data_of(call):
    return {"args": call[0], "named": call[1]}


def check_any(m, v, args, named):
    verdicts = []
    for c in v.data["calls"]:
        found = yield from same_call(m, data_of(c), {"args": tuple(args), "named": named})
        verdicts.append((yield from m.truth(found, fork=False)))
    vague = v.data["vague"] or any(isinstance(x, Unknown) for x in verdicts)
    expect(m, True if True in verdicts else Unknown("bool", "calls") if vague else False)


def check_loosely(m, v, args, named):
    """The order over children and the awaited calls are not recorded."""
    expect(m, Unknown("bool", "calls"))
    return None
    yield


def reset(m, v, args, named):
    if args or named:
        raise Stop("reset of a mock with options")
    m.note_native(v)
    v.data["calls"], v.data["vague"] = [], False
    for child in [*v.data["children"].values(), v.data["returns"]]:
        if isinstance(child, Native) and child.kind == "mock" and child.data["calls"]:
            yield from reset(m, child, [], {})


def configure(m, v, args, named):
    for path, value in named.items():
        *names, last = path.split(".")
        holder = v
        for name in names:
            holder = yield from m.attribute(holder, name)
        yield from m.set_attribute(holder, last, value)


CHECKS = {
    "assert_called": counted(lambda n: n > 0),
    "assert_called_once": counted(lambda n: n == 1),
    "assert_not_called": counted(lambda n: n == 0),
    "assert_called_with": check_last(False),
    "assert_called_once_with": check_last(True),
    "assert_any_call": check_any,
    "reset_mock": reset,
    "configure_mock": configure,
}
for name in (
    "assert_has_calls",
    "assert_awaited",
    "assert_awaited_once",
    "assert_awaited_with",
    "assert_awaited_once_with",
    "assert_any_await",
    "assert_has_awaits",
    "assert_not_awaited",
):
    CHECKS[name] = check_loosely


# Construction ---------------------------------------------------------------------------------


def mock_rule(title):
    def run(m, args, named):
        return (yield from build(m, title, args, named))

    return run


def look_at(m, spec):
    """The mock lists the attributes of its specification and may read each of them."""
    yield from m.quiet(m.call_special(spec, "__dir__", []))
    if isinstance(spec, Instance) and isinstance(spec.cls, Class):
        for c in spec.cls.order:
            for name, v in list(c.names.items()) if isinstance(c, Class) else ():
                if isinstance(v, (Descriptor, Instance)):
                    yield from m.quiet(m.attribute(spec, name))


def build(m, title, args, named):
    named = dict(named)
    if "**" in named:
        raise Stop("undecided options of a mock")
    spec = args[0] if args else named.pop("spec", None)
    strict = named.pop("spec_set", None)
    v = new_mock(title, strict=strict is not None)
    spec = strict if strict is not None else spec
    if spec is not None and not isinstance(spec, bool):
        if isinstance(spec, Listing):
            items = yield from m.unpack(spec)
            if items is None or not all(isinstance(x, str) for x in items):
                raise Stop("undecided specification of a mock")
            spec = tuple(items)
        if isinstance(spec, (Unknown, Native)):
            raise Stop("undecided specification of a mock")
        yield from look_at(m, spec)
        v.data["spec"] = spec
    for name in ("name", "unsafe"):
        named.pop(name, None)
    v.data["wraps"] = named.pop("wraps", None)
    if "return_value" in named:
        v.data["returns"] = named.pop("return_value")
    if "side_effect" in named:
        v.data["effect"] = yield from effect_of(m, named.pop("side_effect"))
    yield from configure(m, v, [], named)
    return v


for title in CLASSES:
    rule(f"unittest.mock.{title}")(mock_rule(title))


@rule("unittest.mock.create_autospec")
def autospec_rule(m, args, named):
    named = dict(named)
    alone = named.pop("instance", False)
    return (yield from automatic(m, args[0], bool(alone), named))


def automatic(m, spec, alone, named):
    """A mock that checks the signature of what it replaces."""
    if isinstance(spec, (Function, Method, Descriptor)):
        fn, bound = spec, False
        while not isinstance(fn, Function):
            if not isinstance(fn, (Method, Descriptor)):
                raise Stop("specification of a wrapped function")
            bound, fn = bound or isinstance(fn, Method), fn.function
        v = yield from build(m, "AsyncMock" if is_async(fn) else "MagicMock", [], named)
        v.data["signature"] = (fn, bound)
        return v
    if isinstance(spec, Class):
        v = yield from build(m, "MagicMock", [spec], named)
        if not alone and v.data["returns"] is MISSING:
            v.data["returns"] = new_mock("NonCallableMagicMock", spec=spec)
        return v
    if isinstance(spec, Outer):
        return (yield from build(m, "MagicMock", [spec], named))
    raise Stop("specification of another object")


@rule("unittest.mock.seal")
def seal_rule(m, args, named):
    raise Stop("sealed mock")
    yield


@rule("unittest.mock.mock_open")
def open_rule(m, args, named):
    data = one(args, named, "read_data", "", 1)
    handle = new_mock()
    children = handle.data["children"]
    for name in ("write", "writelines", "close", "flush"):
        children[name] = new_mock()
    vague = Unknown(why="lines of a mocked file")
    for name, value in (("read", data), ("readline", vague), ("readlines", vague)):
        children[name] = new_mock(returns=value)
    children["__enter__"] = new_mock(returns=handle)
    lines = data.splitlines(keepends=True) if isinstance(data, str) else None
    children["__iter__"] = new_mock(returns=Listing(lines))
    return new_mock(returns=handle)
    yield


KINDS.update(
    {
        "mock": MockKind(),
        "call": CallKind(),
        "other call": OtherCallKind(),
        "any": AnyKind(),
        "sentinel": SentinelKind(),
        "sentinels": SentinelsKind(),
        "mock coroutine": MockCoroutineKind(),
    }
)
