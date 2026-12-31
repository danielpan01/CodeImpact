"""The runner: collection, rows, fixtures, setup and the order in which it calls project code."""

import ast
import re
import unittest

from scripts.reach_check_calm import RULES, listed
from scripts.reach_check_source import FUNCTIONS
from scripts.reach_check_values import (
    END,
    MISSING,
    ClassMethod,
    Cls,
    Dct,
    Func,
    Gen,
    Inst,
    Lst,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Raised,
    Skipped,
    Static,
    Stop,
    Tup,
    class_of,
    native,
    own,
)

SCOPES = ("session", "package", "module", "class", "function")
COLLECTION = "undecided skip condition is false"
ASYNC_PLUGIN = "asyncio test runner"
# Fixtures that pytest documents, with the class of their value where it is fixed.
BUILT_IN = {
    "tmp_path": "pathlib.Path",
    "tmp_path_factory": None,
    "tmpdir": None,
    "tmpdir_factory": None,
    "capsys": None,
    "capsysbinary": None,
    "capfd": None,
    "capfdbinary": None,
    "caplog": None,
    "recwarn": None,
    "pytestconfig": None,
    "cache": None,
    "record_property": None,
    "record_xml_attribute": None,
    "record_testsuite_property": None,
    "doctest_namespace": dict,
    "testdir": None,
    "pytester": None,
    "subtests": None,
}
MOCKERS = ("mocker", "class_mocker", "module_mocker", "package_mocker", "session_mocker")
# Plugins that belong to the runner itself.
# Assumptions that stand for no operation of the program.
NO_OPERATION = ("an outside class is a different one",)
MOCK_MODULES = ("unittest.mock", "mock")
# Operations on undecided values that are noted without their operands.
BLIND = ("arithmetic", "comparison", "method", "operator", "subscript")
CATCHING = (ast.Try, ast.TryStar, ast.With, ast.AsyncWith)
# Warnings that the interpreter and the standard library send themselves.
INTERNAL = (
    BytesWarning,
    DeprecationWarning,
    FutureWarning,
    ImportWarning,
    PendingDeprecationWarning,
    ResourceWarning,
    RuntimeWarning,
    SyntaxWarning,
    UnicodeWarning,
)
OWN_PLUGINS = ("pytester",)
# Marks and plugin fixtures that run a coroutine test.
DRIVERS = ("asyncio", "anyio", "trio", "gen_test", "asyncio_cooperative")
DRIVING = (
    "aiohttp_client",
    "aiohttp_server",
    "aiohttp_raw_server",
    "aiohttp_unused_port",
    "test_client",
)
# Hooks of a project that decide which rows exist or how a test is called.
DECIDING = ("pytest_generate_tests", "pytest_pyfunc_call", "pytest_runtest_protocol")


class Holder:
    """A place that defines fixtures: a conftest file, the test module or the test class."""

    def __init__(self, value, fixtures):
        self.value, self.fixtures = value, fixtures


class Fixture:
    def __init__(self, name, make, scope, params, autouse, holder):
        self.name, self.make, self.scope, self.params = name, make, scope, params
        self.autouse, self.holder = autouse, holder


class Row:
    """One set of arguments."""

    def __init__(self, values=(), params=(), marks=()):
        self.values, self.params, self.marks = dict(values), dict(params), list(marks)


class Runner:
    """What pytest does before, around and after one test row."""

    def run_test(self, test, index):
        """Follow one row to its end. Arrivals, failures and stops leave as exceptions."""
        path, _, qual = test.partition("::")
        name = qual.rpartition(".")[2]
        self.holders, self.values, self.finalizers = [], {}, []
        try:
            module = self.collect_modules(path)
            rows = self.quietly(lambda: self.all_rows(module, qual, name))
            self.rows_found, self.live = len(rows), True
            if index >= len(rows):
                raise Stop(f"only {len(rows)} rows were found")
            cls, row = rows[index]
            self.perform(module, cls, name, row)
        except Raised as error:
            if any(self.is_text_class(k, "SkipTest") for k in self.mro(class_of(error.value))):
                raise Skipped from None
            raise

    def all_rows(self, module, qual, name):
        owners = self.owners(module, qual)
        return [(cls, row) for cls in owners for row in self.rows_of(module, cls, name)]

    # Expected failures.

    def expect_failure(self, expected=None):
        """Enter a block that has to raise one of these exceptions, or leave it."""
        if expected is None:
            self.expecting.pop()
        else:
            self.expecting.append(expected)

    def may_fail(self, kind, path, fine):
        """In such a block the undecided operation can be the one that fails.

        `fine` says whether the documentation surely accepts the operands.
        """
        if path in NO_OPERATION or self.mock_itself(kind, path):
            return
        if listed(path) or path == "warnings.warn":
            if path not in RULES or not fine:
                raise Stop(f"{path} in an expected failure, with operands that are not certain")
            if listed(path):
                return
        if kind == "assertion":
            made = self.exception(AssertionError)
            expected = any(self.is_subclass(made.cls, e) is not False for e in self.expecting)
            if expected and self.choose(2, "a failing assertion") == 1:
                raise Raised(made)
            return
        # An outer block can expect what an inner one lets pass.
        expected = [self.raisable(path, e) for e in reversed(self.expecting)]
        expected = [e for e in expected if e.items]
        picked = self.choose(1 + len(expected), f"{path} fails") if expected else 0
        if picked:
            raise Raised(self.some_failure(expected[picked - 1]))

    def raisable(self, path, expected):
        """The expected classes that this operation can raise."""
        kinds = expected.items if type(expected) is Tup else (expected,)
        if path == "warnings.warn":
            return Tup(k for k in kinds if self.is_subclass(k, native(Warning)) is not False)
        return Tup(() if not self.handed and self.own_failure(expected) else kinds)

    def import_expected(self, module, name):
        """An outside import that can be the expected failure supports no claim."""
        if not self.live or (type(module) is Mod and not module.library):
            return
        failure = native(ModuleNotFoundError)
        if any(self.is_subclass(failure, e) is not False for e in self.expecting):
            raise Stop(f"the import of {name} inside an expected failure")

    def mock_itself(self, kind, detail):
        """Whether unittest.mock works on its own, not a function that it calls."""
        frame = self.frame
        named = frame is not None and frame.library and frame.module.name in MOCK_MODULES
        return named and kind != "external" and detail != "call"

    def own_failure(self, expected):
        """Whether only the project defines the expected classes.

        Outside code that received nothing of the project cannot raise them.
        """
        kinds = expected.items if type(expected) is Tup else (expected,)
        if any(type(b) not in (Cls, Native) for cls in self.classes for b in cls.bases):
            return False  # an outside base class sees every class below it
        return all(type(k) is Cls and not k.library for k in kinds)

    def shown(self, detail, given):
        """Whether an outside operation sees something of the project. It can raise that later."""
        if given is None and detail in (*BLIND, *NO_OPERATION):
            return True
        if given is None or self.reads_only(detail):
            return own(*self.handled)
        return own(*self.handled, *given[0], *given[1].values())

    def some_failure(self, expected):
        """An exception of an unknown class below the expected one."""
        while type(expected) is Tup:
            if not expected.items:
                raise Stop("no exception class is expected")
            expected = expected.items[self.choose(len(expected.items), "the expected class")]
        bases = Tup((expected, self.outcome("the class of a failure")))
        cls = self.new_class(native(type), [f"some {expected!r}", bases, Dct()], {})
        return Inst(cls, {"args": self.outcome("the arguments of a failure", tuple)})

    # Releases of Python 3.

    def needs_release(self, minor, what):
        """An operation that raises another exception, or one at all, in older releases."""
        if self.releases[0] >= minor:
            return
        if self.releases[1] < minor or self.expecting or self.may_be_caught():
            raise Stop(f"{what} differs between releases")
        self.releases[0] = minor  # otherwise the test cannot pass

    def may_be_caught(self):
        """Whether a running try or with statement could stop an exception that is raised here."""
        frame = self.frame
        while frame is not None:
            line = getattr(frame.site, "lineno", 0)
            for node in ast.walk(frame.code.node):
                if isinstance(node, CATCHING) and getattr(node, "handlers", True):
                    if node.body[0].lineno <= line <= node.body[-1].end_lineno:
                        return True
            frame = frame.back
        return False

    # Blocks that expect a warning or a log record.

    def listen(self):
        """Note every outside call from here on."""
        self.noted.append(("a block", None))
        self.listening.append(len(self.noted))

    def heard(self, expected, pattern):
        """Whether the innermost block surely warned as expected, or surely stayed quiet.

        Without a class the block expects a log record.
        """
        for path, given in self.noted[self.listening.pop() :]:
            if expected is None or path != "warnings.warn" or given is None:
                raise Stop("an outside call in a block that expects a warning or a log record")
            if self.is_expected(expected, pattern, *given):
                return True
        if expected is None:
            hidden = "asyncio" in self.modules.data
        else:
            hidden = any(self.is_subclass(native(k), expected) is not False for k in INTERNAL)
        if hidden:
            raise Stop("a library or the interpreter could send what a block expects")
        return False

    def is_expected(self, expected, pattern, args, kwargs):
        """Whether `warnings.warn` with these operands gives a warning that a block expects."""
        given = dict(zip(("message", "category"), args, strict=False)) | kwargs
        message = given.get("message")
        kind = given.get("category") or native(UserWarning)
        own = self.is_subclass(class_of(message), native(Warning))
        fits = self.is_subclass(class_of(message) if own else kind, expected)
        if own is None or fits is None:
            raise Stop("an undecided warning class")
        if not fits or pattern is None:
            return fits
        if type(message) is not str or type(pattern) is not str:
            raise Stop("a warning with an undecided text")
        return re.search(pattern, message) is not None

    # Collection.

    def collect_modules(self, path):
        """Initialize the conftest files from the root down, then the test module."""
        folder = path.rpartition("/")[0]
        parts = folder.split("/") if folder else []
        for depth in range(len(parts) + 1):
            place = "/".join([*parts[:depth], "conftest.py"])
            if place in self.snapshot.files:
                self.hold(self.runner_module(place))
        module = self.runner_module(path)
        self.hold(module)
        return module

    def runner_module(self, path):
        """Import a file under the name that the runner gives it."""
        name = self.snapshot.place(path)[1]
        old = self.modules.data.get(name)
        if old is not None and type(old[1]) is Mod and old[1].path not in (path, None):
            if not path.endswith("conftest.py"):
                raise Stop(f"{name} has two owners")
            del self.modules.data[name]
        if path.endswith("conftest.py") and "." not in name:
            module = self.load_file(name, path, None, None)
        else:
            module = self.module(name)
        if type(module) is not Mod or module.path != path:
            raise Stop(f"{name} does not lead to {path}")
        return module

    def hold(self, module):
        """Register the fixtures of a module and of the plugins that it names."""
        for hook in DECIDING:
            if hook in module.ns:
                raise Stop(f"the project defines {hook}")
        plugins = module.ns.get("pytest_plugins")
        if plugins is not None:
            names = [plugins] if type(plugins) is str else self.collect(plugins)[0]
            for name in names:
                if name in OWN_PLUGINS:
                    continue
                found = self.module(self.attribute_name(name))
                if type(found) is Mod and not found.library:
                    self.holders.insert(0, Holder(found, self.fixtures_in(found, found.ns)))
        self.holders.append(Holder(module, self.fixtures_in(module, module.ns)))

    def fixtures_in(self, holder, table):
        found = {}
        for name in sorted(table):
            value = table[name]
            if type(value) is Inst and self.is_text_class(value.cls, "FixtureDef"):
                data = value.attrs
                if data["func"] is None:
                    continue
                params = data["params"]
                rows = None if params is None else self.collect(params)[0]
                scope = data["scope"] if data["scope"] in SCOPES else "function"
                own = data["name"] if type(data["name"]) is str else name
                auto = self.truth(data["autouse"])
                found[own] = Fixture(own, data["func"], scope, rows, auto, holder)
        return found

    def is_text_class(self, cls, name):
        return type(cls) is Cls and cls.library and cls.name == name

    # Owners and rows.

    def owners(self, module, qual):
        """The classes that run the definition, or None for a plain function."""
        place, _, name = qual.rpartition(".")
        if not place:
            if name not in module.ns:
                raise Stop(f"the module does not define {name}")
            return [None]
        found = []
        for cls in self.collected_classes(module.ns, module):
            raw, owner, _ = self.lookup(cls, name)
            if raw is not MISSING and type(owner) is Cls and owner.qual == place:
                if owner.module is module:
                    found.append(cls)
        if not found:
            raise Stop(f"no collected class runs {qual}")
        return found

    def collected_classes(self, table, module):
        for name, value in list(table.items()):
            if type(value) is not Cls or value.library or value.module is not module:
                continue
            if self.find(value, "__test__") is False:
                continue
            if self.is_unittest(value):
                yield value
            elif name.startswith("Test"):
                makers = [self.lookup(value, n)[1] for n in ("__init__", "__new__")]
                if not any(type(owner) is Cls for owner in makers):
                    yield value
                    yield from self.collected_classes(value.ns, module)

    def is_unittest(self, cls):
        for k in cls.mro:
            if self.is_text_class(k, "TestCase"):
                return True
            if type(k) is Out and "Test" in k.label.rpartition(".")[2]:
                return True
        return any(type(k) is Native and issubclass(k.host, unittest.TestCase) for k in cls.mro)

    def rows_of(self, module, cls, name):
        """The rows of one owner: fixture parameters first, then the tables of the marks."""
        function = self.test_function(module, cls, name)
        if cls is not None and self.is_unittest(cls):
            return [Row()]
        marks = self.marks_of(module, cls, function)
        tables = [self.table_of(m) for m in marks if m.attrs["name"] == "parametrize"]
        direct = {n for names, _, _ in tables for n in names}
        rows = [Row()]
        scopes = self.scope_holders(cls)
        for wanted in self.closure(function, cls, marks, scopes, direct):
            fixture = self.definition(wanted, scopes)
            if fixture is not None and fixture.params is not None and wanted not in direct:
                table = [self.parameter_row(p, 1, True) for p in fixture.params]
                rows = [
                    Row(r.values, {**r.params, wanted: values[0]}, [*r.marks, *more])
                    for r in rows
                    for values, more in table
                ]
        for names, table, indirect in tables:
            made = []
            for row in rows:
                for values, more in table:
                    pairs = dict(zip(names, values, strict=True))
                    plain = {n: v for n, v in pairs.items() if n not in indirect}
                    passed = {n: v for n, v in pairs.items() if n in indirect}
                    marks_now = [*row.marks, *more]
                    made.append(Row({**row.values, **plain}, {**row.params, **passed}, marks_now))
            rows = made
        return rows

    def table_of(self, mark):
        """Names, value rows and indirect names of one parametrize mark."""
        args, kwargs = mark.attrs["args"].items, self.names_of_table(mark.attrs["kwargs"])
        names, whole = self.named_argument(args, kwargs, 0, "argnames"), False
        if type(names) is str:
            names = [n.strip() for n in names.split(",") if n.strip()]
            whole = len(names) == 1  # a list with one name takes each value apart
        else:
            names = [self.attribute_name(n) for n in self.collect(names)[0]]
        items, loose = self.collect(self.named_argument(args, kwargs, 1, "argvalues"))
        if loose:
            raise Stop("an undecided number of rows")
        indirect = self.named_argument(args, kwargs, 2, "indirect", False)
        if type(indirect) is bool:
            indirect = names if indirect else []
        else:
            indirect = self.collect(indirect)[0]
        table = [self.parameter_row(item, len(names), whole) for item in items]
        return names, table or [([None] * len(names), [None])], set(indirect)

    def names_of_table(self, value):
        return {k: v for k, (_, v) in value.data.items()}

    def parameter_row(self, item, count, whole):
        """The values of one row and its marks. A whole item is the value of the only name."""
        marks = []
        if type(item) is Inst and self.is_text_class(item.cls, "ParameterSet"):
            marks = self.flat_marks(item.attrs["marks"])
            values = list(item.attrs["values"].items)
        elif whole:
            values = [item]
        else:
            values, loose = self.collect(item)
            if loose:
                values = [self.outcome("a parameter") for _ in range(count)]
        if len(values) != count:
            raise Stop("a parameter row has another length")
        return values, marks

    def flat_marks(self, value):
        """Marks in one list. Something that is not a modeled mark stands for no mark."""
        items = self.collect(value)[0] if type(value) in (Lst, Tup) else [value]
        return [m for m in items if type(m) is Inst and self.is_text_class(m.cls, "Mark")]

    def marks_of(self, module, cls, function):
        """Marks from the function outwards."""
        found, value = [], function
        while True:
            inner = value.func if type(value) in (Method, Static, ClassMethod) else value
            table = inner.own if type(inner) is Out else getattr(inner, "attrs", {})
            found += self.flat_marks(table.get("pytestmark", Lst()))
            if type(inner) is not Out or " wraps" not in inner.own:
                break
            value = inner.own[" wraps"]
        for k in reversed(cls.mro) if cls is not None else ():
            if type(k) is Cls and "pytestmark" in k.ns:
                found += self.flat_marks(k.ns["pytestmark"])
        given = self.sought(module, "pytestmark")
        return found if given is MISSING else found + self.flat_marks(given)

    def sought(self, holder, name):
        """An optional name that the runner looks up in a module or class."""
        if type(holder) is Mod and "__getattr__" in holder.ns and name not in holder.ns:
            return MISSING
        return self.find(holder, name)

    def test_function(self, module, cls, name):
        if cls is None:
            self.arrive(module.tags.get(name))
            return module.ns[name]
        self.arrive(module.tags.get(cls.name))
        raw, _, op = self.lookup(cls, name)
        self.arrive(op)
        return raw

    # Which fixtures take part.

    def scope_holders(self, cls):
        if cls is None:
            return self.holders
        table = {}
        for k in reversed(cls.mro):
            if type(k) is Cls:
                table.update(k.ns)
        return [*self.holders, Holder(cls, self.fixtures_in(cls, table))]

    def definition(self, name, holders, before=None):
        """The innermost fixture of a name, or the next one outside `before`."""
        for holder in reversed(holders):
            if before is not None:
                if holder.fixtures.get(name) is before:
                    before = None
                continue
            if name in holder.fixtures:
                return holder.fixtures[name]
        return None

    def closure(self, function, cls, marks, holders, direct):
        """Every requested name: autouse, usefixtures, arguments, then what these request.

        The sort keeps this order within one scope, as the runner does.
        """
        names = [n for h in holders for n, f in h.fixtures.items() if f.autouse]
        for mark in marks:
            if mark.attrs["name"] == "usefixtures":
                names += [self.attribute_name(n) for n in mark.attrs["args"].items]
        if cls is None or not self.is_unittest(cls):
            names += self.argument_names(function, cls is not None)
        names = list(dict.fromkeys(names))
        for name in names:
            found = self.definition(name, holders)
            if found is None or name in direct:
                continue
            for more in self.argument_names(found.make, type(found.holder) is Cls):
                if more not in names:
                    names.append(more)

        def width(name):
            found = self.definition(name, holders)
            return SCOPES.index(found.scope if found is not None else "function")

        return sorted(names, key=width)

    def argument_names(self, function, bound):
        """The parameters without a default that the runner fills by name."""
        patched = self.quietly(lambda: self.find(function, "patchings"))
        value = self.unwrapped(function)
        if type(value) in (Static, ClassMethod):
            bound, value = type(value) is ClassMethod, value.func
        if type(value) is not Func:
            return []
        a = value.node.args
        plain = [p.arg for p in (*a.posonlyargs, *a.args)]
        plain = plain[: len(plain) - len(value.defaults)]
        names = plain[1 if bound else 0 :]
        names += [p.arg for p in a.kwonlyargs if p.arg not in value.keywords]
        if type(patched) is Lst:
            new = self.module("unittest.mock").ns["DEFAULT"]
            taken = [
                p
                for p in patched.items
                if type(p) is Inst
                and p.attrs.get("new") is new
                and p.attrs.get("attribute_name") is None
            ]
            names = names[len(taken) :]
        return names

    def generated(self, function):
        """The parameters that `hypothesis.given` fills: named ones, or the last ones."""
        names = []
        while type(function) is Out and " wraps" in function.own:
            inner = self.unwrapped(function)
            if function.label.startswith("hypothesis.given(") and type(inner) is Func:
                plain = [p.arg for p in inner.node.args.args]
                for call in inner.node.decorator_list:
                    if isinstance(call, ast.Call) and self.last_name(call.func) == "given":
                        names += [k.arg for k in call.keywords if k.arg is not None]
                        names += plain[len(plain) - len(call.args) :] if call.args else []
            function = function.own[" wraps"]
        return names

    def last_name(self, node):
        return node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", None)

    def unwrapped(self, value):
        """Follow __wrapped__ and outside decorators to the decorated function."""
        while True:
            if type(value) is Out and " wraps" in value.own:
                value = value.own[" wraps"]
            elif type(value) in (Func, Prim) and "__wrapped__" in value.attrs:
                value = value.attrs["__wrapped__"]
            else:
                return value

    # Skips.

    def check_skips(self, module, cls, function, marks, row):
        """A decided skip ends the claim. An undecided condition is assumed to be false."""
        if None in row.marks:
            raise Skipped
        for mark in [*marks, *row.marks]:
            name = mark.attrs["name"]
            if name == "skip":
                raise Skipped
            if name == "skipif":
                given = mark.attrs["args"].items or [self.keyword(mark, "condition")]
                for condition in given:
                    self.check_skip(condition, False)
            if name == "xfail" and self.applies(mark) is not False:
                self.expects_failure = True
                if self.keyword(mark, "run", True) is False:
                    raise Skipped
        if any(self.is_expected_failure(value) for value in (function, cls)):
            self.expects_failure = True
        rows = list(self.skip_table(function))
        for k in cls.mro if cls is not None else ():
            rows += k.extra.get(" skips", ()) if type(k) is Cls else ()
        for condition, negated in rows:
            self.check_skip(condition, negated)

    def is_expected_failure(self, value):
        """Whether `unittest.expectedFailure` marked a function or a class above or at `value`."""
        while type(value) is Out and " wraps" in value.own:
            value = value.own[" wraps"]
        tables = [k.ns for k in value.mro if type(k) is Cls] if type(value) is Cls else []
        tables.append(getattr(value, "attrs", {}))
        return any(t.get("__unittest_expecting_failure__") is True for t in tables)

    def applies(self, mark):
        """Whether the conditions of a mark hold: True, False or None when it is undecided."""
        given = mark.attrs["args"].items or [self.keyword(mark, "condition", True)]
        known = [c for c in given if type(c) is not str and not self.is_undecided(c)]
        if any(self.truth(c) for c in known):
            return True
        return False if len(known) == len(given) else None

    def is_undecided(self, value):
        return type(value) is Out and value.truth is None and not self.certain(value)

    def skip_table(self, function):
        table = function.own if type(function) is Out else getattr(function, "attrs", {})
        return table.get(" skips", ())

    def keyword(self, mark, name, default=None):
        return self.names_of_table(mark.attrs["kwargs"]).get(name, default)

    def check_skip(self, condition, negated):
        if type(condition) is str or self.is_undecided(condition):
            self.assume("collection", COLLECTION)
            if type(condition) is Out:
                condition.truth = negated
        elif self.truth(condition) != negated:
            raise Skipped

    # Fixtures.

    def requested(self, name, asker=None):
        """The value of a fixture for the running row."""
        if name in self.row.values:
            return self.row.values[name]
        if asker is not None and asker.name == name:
            found = self.definition(name, self.scope, asker)
        else:
            found = self.definition(name, self.scope)
        if found is None:
            return self.built_in(name, asker)
        if id(found) not in self.values:
            self.values[id(found)] = self.make_fixture(found)
        return self.values[id(found)]

    def built_in(self, name, asker):
        if name == "request":
            return self.request_for(asker)
        if name in self.values:
            return self.values[name]
        if name == "monkeypatch":
            value = self.helper("pytest", "MonkeyPatch", "undo")
        elif name in MOCKERS:
            self.assume("plugin", "pytest-mock")
            value = self.helper("unittest.mock", "_Mocker", "stopall")
        elif name in BUILT_IN:
            kind = BUILT_IN[name]
            if kind == "pathlib.Path":
                kind = self.standard("pathlib.Path").host
            value = self.outcome(name, kind)
        else:
            self.assume("plugin", name)
            value = self.outcome(name)
        self.values[name] = value
        return value

    def helper(self, module, name, last, *args):
        """An object of the framework text. The runner needs no assumption for itself."""
        known = dict(self.assumptions)
        kind = self.module(module).ns[name]
        self.assumptions = known
        value = self.call(kind, list(args), {})
        if last is not None:
            self.finalizers.append(lambda: self.call(self.get(value, last), [], {}))
        return value

    def request_for(self, asker):
        scope = asker.scope if asker is not None else "function"
        value = self.helper("pytest", "_Request", None, None, scope)
        value.attrs.update(module=self.test_module, cls=self.test_class, instance=self.instance)
        value.attrs["function"] = self.test_target
        name = asker.name if asker is not None else None
        if name in self.row.params:
            value.attrs["param"] = self.row.params[name]
        return value

    def add_finalizer(self, request, function):
        self.finalizers.append(lambda: self.call(function, [], {}))

    def make_fixture(self, fixture):
        """Call a fixture function. What follows its yield runs at teardown."""
        bound = type(fixture.holder) is Cls
        names = self.argument_names(fixture.make, bound)
        kwargs = {n: self.requested(n, fixture) for n in names}
        function = fixture.make
        if bound:
            function = self.bound(function, self.instance_for(fixture.scope), fixture.holder)
        value = self.call(function, [], kwargs)
        if type(value) is not Gen or value.kind == "generator" and value.name == "<genexpr>":
            return value
        if value.kind == "coroutine":
            self.assume("plugin", ASYNC_PLUGIN)
            return self.x_drive([value], {})
        if value.kind == "async":
            self.assume("plugin", ASYNC_PLUGIN)
        made = self.advance(value)
        if made is END:
            raise Stop("a fixture did not yield")
        self.finalizers.append(lambda: self.advance(value))
        return made

    def instance_for(self, scope):
        """Fixtures wider than one test are bound to another instance than the test."""
        if scope == "function":
            return self.instance
        if self.spare is None:
            unit = self.is_unittest(self.test_class)
            self.spare = self.call(self.test_class, ["runTest"] if unit else [], {})
        return self.spare

    # One row.

    def perform(self, module, cls, name, row):
        self.test_module, self.test_class, self.row = module, cls, row
        self.scope, self.instance, self.spare = self.scope_holders(cls), None, None
        function = self.quietly(lambda: self.test_function(module, cls, name))
        self.test_target = function
        marks = self.quietly(lambda: self.marks_of(module, cls, function))
        self.check_skips(module, cls, function, marks, row)
        for given in self.generated(function):
            row.values.setdefault(given, self.outcome(f"an example of {given}"))
        unit = cls is not None and self.is_unittest(cls)
        names = self.closure(function, cls, marks, self.scope, set(row.values))
        self.check_driver(cls, function, [*marks, *row.marks], names)
        # The row runs, so what the runner read to find it counts from here on.
        self.test_function(module, cls, name)
        self.marks_of(module, cls, function)
        if cls is not None:
            self.instance = self.call(cls, [name] if unit else [], {})
        self.prepare(module, cls, unit, function, names)
        body = self.runnable(function, cls)
        if unit:
            self.run_case(body)
        else:
            wanted = self.argument_names(function, cls is not None)
            self.finish_call(self.call(body, [], {n: self.requested(n) for n in wanted}))
        while self.finalizers:
            self.finalizers.pop()()

    def prepare(self, module, cls, unit, function, names):
        """Fixtures and setup functions, wider scopes first.

        A setup function counts as the first autouse fixture of its module or class. Autouse
        fixtures of the same scope that come from further outside run before it.
        """
        level = len(self.holders) - 1
        setups = {
            "module": (level, lambda: self.module_setup(module)),
            "class": (level + 1, lambda: self.class_setup(cls, unit)),
            "function": (level + (cls is not None), lambda: self.function_setup(module, function)),
        }
        for scope in SCOPES:
            own = [n for n in names if self.scope_of(n) == scope]
            depth, setup = setups.get(scope, (0, None))
            if setup is not None:
                for name in own:
                    if any(self.is_autouse(name, h) for h in self.scope[:depth]):
                        self.requested(name)
                setup()
            for name in own:
                self.requested(name)

    def is_autouse(self, name, holder):
        return name in holder.fixtures and holder.fixtures[name].autouse

    def scope_of(self, name):
        found = self.definition(name, self.scope)
        return found.scope if found is not None else "function"

    def runnable(self, function, cls):
        """The callable that the runner starts. An outside decorator runs the decorated body."""
        names = []
        while type(function) is Out and " wraps" in function.own:
            names.append(function.own[" decorator"])
            function = function.own[" wraps"]
        for name in names:
            self.assume("decorator", name)
        if type(function) is Out:
            raise Stop(f"{function.label} replaces the test")
        return function if cls is None else self.bound(function, self.instance, cls)

    def finish_call(self, value):
        """Run the coroutine of an asynchronous test."""
        if type(value) is not Gen or self.stepped(value):
            return
        if value.kind != "coroutine":
            raise Skipped
        if not self.is_coroutine_test(self.test_target):
            raise Stop("a plain test function returns a coroutine")
        self.assume("plugin", ASYNC_PLUGIN)
        self.x_drive([value], {})

    def stepped(self, body):
        """`gen_test` awaits each object that a generator yields and sends its result back."""
        test, wrapped = self.test_target, False
        while type(test) is Out and " wraps" in test.own:
            wrapped = wrapped or test.label.partition("(")[0].rpartition(".")[2] == "gen_test"
            test = test.own[" wraps"]
        if body.kind != "generator" or not wrapped:
            return False
        step, value = "send", None
        while True:
            try:
                made = self.call(self.get(body, step), [value], {})
            except Raised as error:
                if self.matches(error.value, StopIteration):
                    return True
                raise
            if type(made) in (Lst, Tup, Dct):
                raise Stop("a test yields several objects at once")
            if type(made) is Out:
                self.assume("opaque", "await")
            try:
                step, value = "send", self.x_drive([made], {})
            except Raised as error:
                step, value = "throw", error.value

    def is_coroutine_test(self, function):
        """Whether the runner finds an `async def`, below outside decorators as well."""
        while type(function) in (Method, Static, ClassMethod, Out):
            if type(function) is not Out:
                function = function.func
            elif " wraps" in function.own:
                function = function.own[" wraps"]
            else:
                return False
        return type(function) is Func and function.code.coroutine

    def check_driver(self, cls, function, marks, names):
        """A coroutine test needs a mark, a plugin fixture or an outside base class that runs it.

        The runner leaves the methods of a unittest class to unittest, whatever their marks are.
        """
        if not self.is_coroutine_test(function):
            return
        if cls is not None and self.is_unittest(cls):
            driven = self.awaits(cls)
        else:
            fixtures = [n for n in names if self.definition(n, self.scope) is None]
            driven = any(m.attrs["name"] in DRIVERS for m in marks)
            driven = driven or any(n in DRIVING for n in fixtures)
            driven = driven or (cls is not None and self.awaits(cls))
        if not driven:
            raise Stop("nothing drives the coroutine of the test")

    def module_setup(self, module):
        self.pair(module, ("setUpModule", "setup_module"), ("tearDownModule", "teardown_module"))

    def class_setup(self, cls, unit):
        if unit:
            self.pair(cls, ("setUpClass",), ("tearDownClass",))
        if cls is not None:
            self.pair(cls, ("setup_class",), ("teardown_class",))

    def pair(self, holder, first, last):
        """Call a setup function now and its counterpart at the end."""
        start, end = (
            next((n for n in names if self.provides(holder, n)), None) for names in (first, last)
        )
        if end is not None:
            self.finalizers.append(lambda: self.optional_call(holder, end, holder))
        if start is not None:
            self.optional_call(holder, start, holder)

    def provides(self, holder, name):
        """Whether a module or class of the project has a setup function of this name."""
        value = self.sought(holder, name)
        if type(holder) is Cls:
            owner = self.lookup(holder, name)[1]
            if type(owner) is not Cls or owner.library:
                return False
        return type(value) in (Func, Method, Prim)

    def optional_call(self, holder, name, argument):
        """Setup functions may take the object that they prepare."""
        self.frame = None
        target = self.instance if type(holder) is Inst else holder
        value = self.get(target, name)
        inner = value.func if type(value) is Method else value
        count = 0
        if type(inner) is Func and isinstance(inner.node, FUNCTIONS):
            a = inner.node.args
            count = len(a.posonlyargs) + len(a.args) - (type(value) is Method)
        if type(holder) is Cls and type(value) is Func and count:
            return self.call(value, [holder], {})
        return self.call(value, [argument] if count else [], {})

    def function_setup(self, module, function):
        if self.test_class is None:
            self.around(module, "setup_function", "teardown_function", function)
        elif type(self.instance) is Inst:
            self.around(self.instance, "setup_method", "teardown_method", function)

    def around(self, holder, first, last, function):
        cls = holder if type(holder) is Mod else holder.cls
        start, end = self.provides(cls, first), self.provides(cls, last)
        if end:
            self.finalizers.append(lambda: self.optional_call(holder, last, function))
        if start:
            self.optional_call(holder, first, function)

    def run_case(self, body):
        """unittest.TestCase.run"""
        case = self.instance
        self.frame = None
        self.case_step(case, "setUp")
        self.case_step(case, "asyncSetUp")
        value = self.call(body, [], {})
        waits = type(value) is Gen and not self.stepped(value) and value.kind == "coroutine"
        if waits and self.awaits(case.cls):
            self.x_drive([value], {})
        self.case_step(case, "asyncTearDown")
        self.case_step(case, "tearDown")
        if any(self.is_text_class(k, "TestCase") for k in case.cls.mro):
            self.call(self.get(case, "doCleanups"), [], {})

    def awaits(self, cls):
        """A plain TestCase never awaits what its test method returns."""
        for k in cls.mro:
            if self.is_text_class(k, "IsolatedAsyncioTestCase"):
                return True
            if type(k) is Out and "Async" in k.label.rpartition(".")[2]:
                return True
        return False

    def case_step(self, case, name):
        self.frame = None
        value = self.quietly(lambda: self.find(case, name))
        if value is MISSING:
            return
        raw, owner, op = self.lookup(case.cls, name)
        self.arrive(op)
        if type(owner) is not Cls or owner.library:
            return
        made = self.call(value, [], {})
        if type(made) is Gen and made.kind == "coroutine":
            self.x_drive([made], {})
