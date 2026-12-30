"""Objects of pytest and of unittest.TestCase that take part in a run."""

import re
import unittest
from contextlib import contextmanager

from scripts.avoid_check_builtin import RULES, one, rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_library import safe_pattern
from scripts.avoid_check_object import value_of
from scripts.avoid_check_values import (
    END,
    MISSING,
    Bound,
    Class,
    Function,
    Instance,
    Listing,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Unknown,
)


class Failed(BaseException):
    """Stands for the exception of pytest.fail, which no `except Exception` catches."""


class Skipped(BaseException):
    """Stands for the exception of pytest.skip."""


class MarkKind(Kind):
    """pytest.mark.name with its arguments."""

    def call(self, m, v, args, named):
        target = args[0] if len(args) == 1 and not named else None
        if isinstance(target, (Function, Class)) or (
            isinstance(target, Native) and target.kind in WRAPPERS
        ):
            m.marks.setdefault(target, []).append(v)
            return target
        d = v.data
        return Native(
            "mark", name=d["name"], args=(*d["args"], *args), named={**d["named"], **named}
        )
        yield

    def attribute(self, m, v, name):
        if name == "with_args":
            return Bound("with_args", lambda k, a, n: value_of(self.extend(v, a, n)), (v,))
        if name in ("name", "args", "kwargs"):
            return v.data["named" if name == "kwargs" else name]
        raise Stop(f"{name} of a mark")
        yield

    def extend(self, v, args, named):
        d = v.data
        return Native(
            "mark", name=d["name"], args=(*d["args"], *args), named={**d["named"], **named}
        )


class WrappedKind(Kind):
    """A collected test behind an outside decorator. The decorator runs the body."""

    def call(self, m, v, args, named):
        return (yield from m.call(v.data["function"], args, named))

    def attribute(self, m, v, name):
        if name.startswith("__") or name in ("pytestmark",):
            return (yield from m.attribute(v.data["function"], name))
        return m.outside(f"{v.data['name']}.{name}", [], {})


class FixtureKind(Kind):
    """pytest.fixture before and after it receives a function."""

    def call(self, m, v, args, named):
        if v.data["function"] is None and len(args) == 1 and not named:
            return Native("fixture", **{**v.data, "function": args[0]})
        raise m.error(TypeError, "fixtures are not called directly")
        yield

    def attribute(self, m, v, name):
        if v.data["function"] is None:
            raise Stop("attribute of a fixture")
        return (yield from m.attribute(v.data["function"], name))


class RaisesKind(Kind):
    """pytest.raises and TestCase.assertRaises as a context manager."""

    def enter(self, m, v, asynchronous):
        info = Native("raised info", value=None)

        def leave(failure):
            if failure is None:
                raise Raised(Instance(m.outer_of(Failed, "pytest.fail.Exception"), {"args": ()}))
            if not m.matches(failure, v.data["kinds"]):
                return False
            info.data["value"] = failure
            yield from check_message(m, v.data["match"], failure)
            return True

        return info, leave, True
        yield


def check_message(m, pattern, failure):
    """The text of an expected exception is compared with a pattern."""
    if pattern is None:
        return
    text = yield from m.text(failure)
    if isinstance(pattern, str) and isinstance(text, str):
        if re.search(safe_pattern(pattern, 0), text) is None:
            raise m.stated(AssertionError, "Regex pattern did not match")
    elif m.sensitive() and m.choose(2, "assertion"):
        raise m.stated(AssertionError, "undecided message")


class RaisedInfoKind(Kind):
    def attribute(self, m, v, name):
        failure = v.data["value"]
        if name in ("value", "exception"):
            if failure is None:
                raise m.error(AttributeError, name)
            return failure
        if name == "type":
            return failure.cls if isinstance(failure, Instance) else Unknown(why="exception class")
        if name == "match":

            def match(machine, args, named):
                yield from check_message(machine, args[0], failure)
                return True

            return Bound("match", match, (v,))
        return m.calm_value("str" if name == "typename" else None, f"raised {name}")
        yield


class ApproxKind(Kind):
    def equal(self, m, a, b):
        return Unknown("bool", "approximate comparison")


class WarnsKind(Kind):
    """pytest.warns: at least one warning of a class is expected."""

    def enter(self, m, v, asynchronous):
        return m.calm_value(None, "warnings"), lambda failure: value_of(False), False
        yield


class PatcherKind(Kind):
    """The monkeypatch fixture."""

    NAMES = {
        "setattr",
        "delattr",
        "setitem",
        "delitem",
        "setenv",
        "delenv",
        "undo",
        "context",
        "syspath_prepend",
        "chdir",
    }

    def attribute(self, m, v, name):
        if name not in self.NAMES:
            raise m.error(AttributeError, name)

        def run(machine, args, named):
            machine.note_native(v)
            with machine.undone_by(v):
                found = yield from getattr(self, f"do_{name}")(machine, v, args, named)
            if not v.data["undo"]:
                machine.active.pop(id(v), None)
            return found

        return Bound(f"monkeypatch.{name}", run, (v,))
        yield

    def do_setattr(self, m, v, args, named):
        raising = one(args, named, "raising", True, 3)
        value = one(args, named, "value", MISSING, 2)
        target, name = args[0], one(args, named, "name", MISSING, 1)
        if value is MISSING:
            if not isinstance(target, str):
                raise Stop("computed target of a patch")
            value = name
            target, name = yield from m.locate(target)
        if not isinstance(name, str):
            raise Stop("computed name of a patch")
        old = yield from m.original(target, name)
        if old is MISSING and raising is not False:
            raise m.error(AttributeError, f"no attribute '{name}'")
        v.data["undo"].append(("attribute", target, name, old))
        yield from m.replace(target, name, value)

    def do_delattr(self, m, v, args, named):
        target, name = args[0], one(args, named, "name", MISSING, 1)
        if name is MISSING:
            target, name = yield from m.locate(target)
        old = yield from m.original(target, name)
        if old is MISSING:
            if one(args, named, "raising", True, 2) is not False:
                raise m.error(AttributeError, f"no attribute '{name}'")
            return
        v.data["undo"].append(("attribute", target, name, old))
        yield from m.delete_attribute(target, name)

    def do_setitem(self, m, v, args, named):
        table, key, value = args
        old = yield from m.current_item(table, key)
        v.data["undo"].append(("item", table, key, old))
        yield from m.set_item(table, key, value)

    def do_delitem(self, m, v, args, named):
        table, key = args[:2]
        old = yield from m.current_item(table, key)
        v.data["undo"].append(("item", table, key, old))
        if old is not MISSING:
            yield from m.delete_item(table, key)
        elif one(args, named, "raising", True, 2) is not False:
            raise m.error(KeyError, key)

    def do_setenv(self, m, v, args, named):
        environ = m.process_value("os.environ")
        name, value = args[0], one(args, named, "value", MISSING, 1)
        known = environ.data["known"]
        v.data["undo"].append(("environment", environ, name, known.get(name, END)))
        yield from m.set_item(environ, name, value)

    def do_delenv(self, m, v, args, named):
        environ = m.process_value("os.environ")
        known = environ.data["known"]
        if one(args, named, "raising", True, 1) is not False and args[0] not in known:
            m.hazard("environment")
        v.data["undo"].append(("environment", environ, args[0], known.get(args[0], END)))
        known[args[0]] = MISSING
        return
        yield

    def do_syspath_prepend(self, m, v, args, named):
        m.moved_path = True
        return
        yield

    def do_chdir(self, m, v, args, named):
        return
        yield

    def do_context(self, m, v, args, named):
        return Native("null patcher", undo=[])
        yield

    def do_undo(self, m, v, args, named):
        while v.data["undo"]:
            what, target, name, old = v.data["undo"].pop()
            if what == "attribute":
                yield from m.restore(target, name, old)
            elif what == "environment":
                if old is END:
                    target.data["known"].pop(name, None)
                else:
                    target.data["known"][name] = old
            elif old is not MISSING:
                yield from m.set_item(target, name, old)
            elif (yield from m.current_item(target, name)) is not MISSING:
                yield from m.delete_item(target, name)


class PatcherContextKind(Kind):
    """monkeypatch.context()"""

    def enter(self, m, v, asynchronous):
        inner = Native("monkeypatch", undo=v.data["undo"])

        def leave(failure):
            with m.undone_by(inner):
                yield from KINDS["monkeypatch"].do_undo(m, inner, [], {})
            m.active.pop(id(inner), None)
            return False

        return inner, leave, True
        yield


class RequestKind(Kind):
    """The request object of a fixture."""

    def attribute(self, m, v, name):
        d = v.data
        if name == "param":
            if d["param"] is MISSING:
                raise m.error(AttributeError, "param")
            return d["param"]
        if name == "addfinalizer":

            def add(machine, args, named):
                d["finalizers"].append(args[0])
                return
                yield

            return Bound("request.addfinalizer", add, (v,))
        if name == "getfixturevalue":

            def get(machine, args, named):
                if not isinstance(args[0], str):
                    raise Stop("fixture with a computed name")
                return (yield from d["runner"].value(args[0]))

            return Bound("request.getfixturevalue", get, (v,))
        if name in ("instance", "cls", "function", "module"):
            return d["runner"].part(name)
        if name in ("node", "config", "session", "path", "fspath", "fixturename", "scope"):
            return m.calm_value(None, f"request.{name}")
        raise Stop(f"{name} of the request")
        yield


WRAPPERS = {"wrapped", "managed", "patched", "cached", "partial", "mark", "fixture"}
KINDS.update(
    {
        "mark": MarkKind(),
        "wrapped": WrappedKind(),
        "fixture": FixtureKind(),
        "raises": RaisesKind(),
        "raised info": RaisedInfoKind(),
        "approx": ApproxKind(),
        "warns": WarnsKind(),
        "monkeypatch": PatcherKind(),
        "null patcher": PatcherContextKind(),
        "request": RequestKind(),
        "parameter": Kind(),
    }
)


@rule("pytest.fixture", "pytest_asyncio.fixture", "pytest.yield_fixture")
def fixture_rule(m, args, named):
    data = dict(function=args[0] if args else None, scope=None, params=None, autouse=False)
    data.update(name=None, ids=None, loop_scope=None)
    if len(args) > 1 or any(k not in data for k in named):
        raise Stop("fixture option")
    data.update(named)
    if not isinstance(data["autouse"], bool) or not isinstance(data["name"], (str, type(None))):
        raise Stop("undecided fixture option")
    if isinstance(data["function"], (str, type(None))):
        data["function"] = None
    return Native("fixture", **data)
    yield


@rule("pytest.param")
def parameter_rule(m, args, named):
    marks = named.get("marks", ())
    listed = marks if isinstance(marks, tuple) else [marks]
    if isinstance(marks, Listing):
        listed = yield from m.unpack(marks)
    if listed is None:
        raise Stop("undecided marks of a row")
    return Native("parameter", values=tuple(args), marks=tuple(listed), id=named.get("id"))


@rule("pytest.raises")
def raises_rule(m, args, named):
    match = named.get("match")
    kinds = args[0] if args else named.get("expected_exception", m.outer_of(BaseException))
    manager = Native("raises", kinds=kinds, match=match)
    if len(args) < 2:
        return manager
    named = {k: v for k, v in named.items() if k != "match"}
    info, leave, _ = yield from KINDS["raises"].enter(m, manager, False)
    return (yield from inside(m, info, leave, args[1], args[2:], named))


def inside(m, info, leave, fn, args, named):
    """The call form of an expected exception."""
    m.guards.append(True)
    try:
        yield from m.call(fn, args, named)
        failure = None
    except Raised as error:
        failure = error
    m.guards.pop()
    if not (yield from leave(None if failure is None else failure.value)):
        raise failure
    return info


@rule("pytest.warns", "pytest.deprecated_call")
def warns_rule(m, args, named):
    if len(args) > 1:
        yield from m.call(args[1], args[2:], named)
        return m.calm_value(None, "warnings")
    return Native("warns")


@rule("pytest.approx")
def approx_rule(m, args, named):
    return Native("approx", value=args[0])
    yield


@rule("pytest.xfail", "pytest.exit")
def leave_rule(m, args, named):
    if m.starting:
        raise Stop("the module may be abandoned")
    raise Raised(Instance(m.outer_of(Skipped, "pytest.skip.Exception"), {"args": tuple(args)}))
    yield


@rule("pytest.skip")
def skip_rule(m, args, named):
    if m.starting:
        raise Stop("the module may be skipped")
    raise Raised(Instance(m.outer_of(Skipped, "pytest.skip.Exception"), {"args": tuple(args)}))
    yield


@rule("pytest.fail")
def fail_rule(m, args, named):
    raise Raised(Instance(m.outer_of(Failed, "pytest.fail.Exception"), {"args": tuple(args)}))
    yield


@rule("pytest.importorskip")
def import_or_skip_rule(m, args, named):
    if not isinstance(args[0], str):
        raise Stop("import of a computed name")
    return (yield from m.import_module(args[0]))


class Patching:
    """Replacement and restoration of attributes."""

    def locate(self, path):
        """The holder and the name behind a dotted path."""
        if not isinstance(path, str):
            raise Stop("computed target of a patch")
        parts = path.split(".")
        if len(parts) < 2:
            raise Stop("patch target without a module")
        holder = yield from self.import_module(parts[0])
        dotted = parts[0]
        for name in parts[1:-1]:
            dotted += f".{name}"
            if isinstance(holder, Module) and name not in holder.names:
                holder = yield from self.import_module(dotted)
            else:
                holder = yield from self.attribute(holder, name)
        return holder, parts[-1]

    def original(self, target, name):
        """The present value of an attribute, or MISSING. The value of a class is not bound."""
        if isinstance(target, Class):
            self.visit(target, name)
            if name in target.names:
                return target.names[name]
            return MISSING if self.find(target, name) is None else END
        if isinstance(target, Outer):
            if name in target.attrs:
                return target.attrs[name]
            return END
        if isinstance(target, Instance) and isinstance(target.cls, Class):
            if name in target.attrs:
                return target.attrs[name]
            return MISSING if self.find(target.cls, name) is None else END
        if isinstance(target, (Unknown, Native)):
            return END
        try:
            return (yield from self.attribute(target, name))
        except Raised:
            return MISSING

    @contextmanager
    def undone_by(self, owner):
        """The writes of a patch, which its owner takes back."""
        kept, self.patcher = self.patcher, id(owner)
        try:
            yield
        finally:
            self.patcher = kept

    def replace(self, target, name, value):
        if isinstance(target, Outer):
            self.replaced = True
        if isinstance(target, Class) and isinstance(value, Function):
            self.restless("replaces a method")
        yield from self.set_attribute(target, name, value)

    def restore(self, target, name, old):
        """END stands for a value that the object did not hold itself."""
        if old is MISSING or old is END:
            if isinstance(target, Outer):
                target.attrs.pop(name, None)
                return
            if isinstance(target, (Unknown, Native)):
                self.outside("restoration of a patch", [target], {})
                return
            yield from self.delete_attribute(target, name)
        elif isinstance(target, Outer) and own_member(target, name, old):
            target.attrs.pop(name, None)  # the module gives the same object again
        elif isinstance(target, Outer):
            target.attrs[name] = old
        elif isinstance(target, Module):
            self.write_global(target, name, old)
        else:
            self.write_attribute(target, name, old)

    def current_item(self, table, key):
        try:
            return (yield from self.item(table, key))
        except Raised as error:
            if self.matches(error.value, self.outer_of(LookupError)):
                return MISSING
            raise


# unittest.TestCase ----------------------------------------------------------------------------


def expect(m, verdict):
    """The outcome of an assertion method. An undecided one holds unless a handler is near."""
    verdict = yield from m.truth(verdict, fork=False)
    if isinstance(verdict, Unknown):
        if m.sensitive() and m.choose(2, "assertion"):
            raise m.stated(AssertionError, "undecided assertion")
        m.facts[verdict] = True
        m.assumed["assertion", "undecided"] = None
    elif not verdict:
        raise m.stated(AssertionError, "assertion failed")


def assert_equal(m, obj, args, named):
    first, second = one(args, named, "first"), one(args, named, "second", MISSING, 1)
    yield from expect(m, (yield from m.equal(first, second)))


def assert_unequal(m, obj, args, named):
    yield from expect(m, (yield from m.unequal(args[0], args[1])))


def assert_true(m, obj, args, named):
    yield from expect(m, args[0])


def assert_false(m, obj, args, named):
    verdict = yield from m.truth(args[0], fork=False)
    yield from expect(m, m.negation(verdict) if isinstance(verdict, Unknown) else not verdict)


def assert_same(flip):
    def run(m, obj, args, named):
        verdict = m.same(args[0], args[1])
        if flip:
            verdict = m.negation(verdict) if isinstance(verdict, Unknown) else not verdict
        yield from expect(m, verdict)

    return run


def assert_none(flip):
    def run(m, obj, args, named):
        yield from assert_same(flip)(m, obj, [args[0], None], {})

    return run


def assert_in(flip):
    def run(m, obj, args, named):
        verdict = yield from m.contains(args[1], args[0])
        if flip:
            verdict = m.negation(verdict) if isinstance(verdict, Unknown) else not verdict
        yield from expect(m, verdict)

    return run


def assert_instance(flip):
    def run(m, obj, args, named):
        verdict = yield from m.is_kind(args[0], args[1])
        verdict = Unknown("bool", "isinstance") if verdict is None else verdict
        if flip:
            verdict = m.negation(verdict) if isinstance(verdict, Unknown) else not verdict
        yield from expect(m, verdict)

    return run


def assert_order(rule_name):
    def run(m, obj, args, named):
        yield from expect(m, (yield from RULES[f"operator.{rule_name}"](m, args[:2], {})))

    return run


def assert_vague(m, obj, args, named):
    """Compare in a way that only needs equality and text of the operands."""
    if any(m.wildness([a]) for a in args[:2]):
        yield from m.equal(args[0], args[1] if len(args) > 1 else None)
    yield from expect(m, Unknown("bool", "assertion"))


def assert_count(m, obj, args, named):
    left = yield from m.unpack(args[0], hint=True)
    right = yield from m.unpack(args[1], hint=True)
    for v in [*(left or ()), *(right or ())]:
        yield from m.quiet(m.call_special(v, "__hash__", []))
    if left is None or right is None:
        yield from expect(m, Unknown("bool", "assertion"))
        return
    if len(left) != len(right):
        raise m.error(AssertionError, "element counts were not equal")
    for x in left:
        for k, y in enumerate(right):
            if (yield from m.truth((yield from m.equal(x, y)))):
                del right[k]
                break
        else:
            raise m.error(AssertionError, "element counts were not equal")


def assert_raises(m, obj, args, named):
    return (yield from expect_error(m, args, named, None, 1))


def assert_raises_regex(m, obj, args, named):
    pattern = one(args, named, "expected_regex", MISSING, 1)
    return (yield from expect_error(m, args, named, pattern, 2))


def expect_error(m, args, named, pattern, at):
    manager = Native("raises", kinds=args[0], match=pattern)
    if len(args) <= at:
        return manager
    info, leave, _ = yield from KINDS["raises"].enter(m, manager, False)
    return (yield from inside(m, info, leave, args[at], args[at + 1 :], named))


def assert_warns(m, obj, args, named):
    if len(args) > 1 and not isinstance(args[1], str):
        yield from m.call(args[1], args[2:], named)
        return None
    return Native("warns")


def add_class_cleanup(m, obj, args, named):
    """Runs after tearDownClass, which is later than any other code of the class."""
    m.class_cleanups.append((args[0], tuple(args[1:]), dict(named)))
    return None
    yield


def add_cleanup(m, obj, args, named):
    m.note_native(m.cleanups)
    m.cleanups.data["calls"].append((args[0], tuple(args[1:]), dict(named)))
    return None
    yield


def do_cleanups(m, obj, args, named):
    while m.cleanups.data["calls"]:
        fn, more, options = m.cleanups.data["calls"].pop()
        yield from m.call(fn, list(more), options)


def sub_test(m, obj, args, named):
    return Native("null", name="subTest", value=None)
    yield


def skip_test(m, obj, args, named):
    raise Stop("the test may be skipped")
    yield


def fail_test(m, obj, args, named):
    raise m.error(AssertionError, *args)
    yield


def enter_context(m, obj, args, named):
    value, leave, _ = yield from m.open_manager(args[0])
    m.cleanups.data["calls"].append((Bound("leave", lambda k, a, n: leave(None)), (), {}))
    return value


def nothing(m, obj, args, named):
    return None
    yield


CASE = {
    "assertEqual": assert_equal,
    "assertEquals": assert_equal,
    "assertNotEqual": assert_unequal,
    "assertTrue": assert_true,
    "assertFalse": assert_false,
    "assertIs": assert_same(False),
    "assertIsNot": assert_same(True),
    "assertIsNone": assert_none(False),
    "assertIsNotNone": assert_none(True),
    "assertIn": assert_in(False),
    "assertNotIn": assert_in(True),
    "assertIsInstance": assert_instance(False),
    "assertNotIsInstance": assert_instance(True),
    "assertLess": assert_order("lt"),
    "assertLessEqual": assert_order("le"),
    "assertGreater": assert_order("gt"),
    "assertGreaterEqual": assert_order("ge"),
    "assertListEqual": assert_equal,
    "assertDictEqual": assert_equal,
    "assertTupleEqual": assert_equal,
    "assertSetEqual": assert_equal,
    "assertSequenceEqual": assert_vague,
    "assertMultiLineEqual": assert_equal,
    "assertAlmostEqual": assert_vague,
    "assertAlmostEquals": assert_vague,
    "assertNotAlmostEqual": assert_vague,
    "assertRegex": assert_vague,
    "assertNotRegex": assert_vague,
    "assertCountEqual": assert_count,
    "assertRaises": assert_raises,
    "assertRaisesRegex": assert_raises_regex,
    "assertWarns": assert_warns,
    "assertWarnsRegex": assert_warns,
    "assertLogs": lambda m, obj, args, named: value_of(Native("warns")),
    "assertNoLogs": lambda m, obj, args, named: value_of(Native("warns")),
    "addCleanup": add_cleanup,
    "addClassCleanup": add_class_cleanup,
    "doCleanups": do_cleanups,
    "subTest": sub_test,
    "skipTest": skip_test,
    "fail": fail_test,
    "enterContext": enter_context,
    "setUp": nothing,
    "tearDown": nothing,
    "setUpClass": nothing,
    "tearDownClass": nothing,
    "asyncSetUp": nothing,
    "asyncTearDown": nothing,
    "__init__": nothing,
    "id": lambda m, obj, args, named: value_of(Unknown("str", "test id")),
    "shortDescription": lambda m, obj, args, named: value_of(Unknown(why="description")),
}


def case_rule(name):
    """A member of unittest.TestCase as a slot rule, or None."""
    if name in CASE:
        return "call", CASE[name]
    if name in ("maxDiff", "longMessage"):
        return "value", lambda m, obj: Unknown(why=name)
    if name == "failureException":
        return "value", lambda m, obj: m.outer_of(AssertionError)
    return None


def conditional_skip(name):
    """The condition of a skipped definition is kept until the runner needs it."""

    def run(m, args, named):
        verdict = True
        if name != "skip":
            verdict = yield from m.truth(one(args, named, "condition"), fork=False)
            if name == "skipUnless" and not isinstance(verdict, Unknown):
                verdict = not verdict

        def attach(k, more, options):
            if verdict is not False:
                k.skipped[more[0]] = verdict
            return more[0]
            yield

        return Bound(f"unittest.{name}", attach)

    return run


for name in ("skip", "skipIf", "skipUnless"):
    RULES[f"unittest.{name}"] = conditional_skip(name)


@rule("unittest.expectedFailure")
def expected_failure_rule(m, args, named):
    m.marks.setdefault(args[0], []).append(Native("mark", name="xfail", args=(), named={}))
    return args[0]
    yield


CASES = (unittest.TestCase, unittest.IsolatedAsyncioTestCase)


def own_member(module, name, value):
    """Whether the value is what the module of the library itself has under the name."""
    return isinstance(value, Outer) and value.name == f"{module.name}.{name}"
