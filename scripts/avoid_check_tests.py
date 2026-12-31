"""Collection and execution of one test definition as pytest does it."""

import ast
import itertools
import posixpath
import unittest
from contextlib import contextmanager

from scripts.avoid_check_asyncio import is_coroutine, run_next, run_test
from scripts.avoid_check_object import SLOT
from scripts.avoid_check_pytest import CASES
from scripts.avoid_check_reach import Reach
from scripts.avoid_check_values import (
    END,
    MISSING,
    Broken,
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
    Thing,
    Unknown,
)

SCOPES = ("session", "package", "module", "class", "function")
CALM_FIXTURES = set(
    """tmp_path tmpdir tmp_path_factory tmpdir_factory capsys capfd capsysbinary capfdbinary
    caplog recwarn record_property cache pytestconfig""".split()
)
MODULE_HOOKS = (("setUpModule", "setup_module"), ("tearDownModule", "teardown_module"))
CLASS_HOOKS = ("setup_class", "teardown_class", "setup_method", "teardown_method")
# Members of unittest.TestCase that a project class may define without changing the others.
CASE_MEMBERS = set(
    """setUp tearDown setUpClass tearDownClass asyncSetUp asyncTearDown __init__ maxDiff longMessage
    shortDescription id __str__ __repr__ __doc__ __module__ __qualname__ __dict__ __weakref__
    __annotations__ __test__ __init_subclass__ __firstlineno__ __static_attributes__
    __slots__""".split()
)
DRIVERS = {"asyncio", "anyio", "trio", "gen_test", "asyncio_cooperative"}
IMPLICIT = ("event_loop", "event_loop_policy", "anyio_backend", "loop", "loop_factory", "io_loop")
DRIVING = {
    "aiohttp_client",
    "aiohttp_server",
    "aiohttp_raw_server",
    "aiohttp_unused_port",
    "test_client",
}


def simple_condition(text):
    """The text of a skip condition only looks at the platform and the release."""
    try:
        tree = ast.parse(text.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError):
        return False
    allowed = (ast.Expression, ast.Name, ast.Attribute, ast.Constant, ast.Compare, ast.BoolOp)
    allowed += (ast.UnaryOp, ast.Tuple, ast.Load, ast.cmpop, ast.boolop, ast.unaryop)
    allowed += (ast.Subscript, ast.Slice)
    nodes = list(ast.walk(tree))
    names = {n.id for n in nodes if isinstance(n, ast.Name)}
    return all(isinstance(n, allowed) for n in nodes) and names <= {"os", "sys", "platform"}


class Runner:
    def __init__(self, machine, test):
        self.m = machine
        self.path, _, self.name = test.partition("::")
        self.chain, self.module = [], None
        self.owner = self.item = self.case = None
        self.values, self.done, self.row, self.steps = {}, [], {}, {}
        self.packages, self.tasks, self.expected = [], [], []
        machine.teardown = self.pending

    # Collection -------------------------------------------------------------------------------

    def load(self):
        """Initialize conftest files from the root down, the packages and the test module."""
        m, world = self.m, self.m.world
        folder = posixpath.dirname(self.path)
        parts = folder.split("/") if folder else []
        for k in range(len(parts) + 1):
            where = "/".join(parts[:k])
            path = f"{where}/conftest.py" if where else "conftest.py"
            if path in world.trees:
                self.chain.append((yield from self.open(path)))
        self.module = yield from self.open(self.path)
        m.starting = False
        for k in range(len(parts) + 1):
            self.package("/".join(parts[:k]))
        for module in [*self.chain, self.module]:
            self.hooks(module)

    def open(self, path):
        """Import a file the way the runner does: from the folder above its packages."""
        m, world = self.m, self.m.world
        folder = posixpath.dirname(path)
        base = world.base(folder)
        m.folders.add(base)
        dotted = path[len(base) + 1 if base else 0 : -3].replace("/", ".")
        if path in m.paths:
            return m.modules[m.paths[path]]
        if "." in dotted:
            found = yield from m.load_module(dotted)
            if not isinstance(found, Module) or found.path != path:
                raise Broken(f"{path} is hidden by another module")
            return found
        if posixpath.basename(path) == "conftest.py":
            dotted = path if dotted in m.modules else dotted
        else:
            world.alone(dotted, path)
        return (yield from m.start(dotted, ("module", path)))

    def hooks(self, module):
        """Hooks of a conftest file run outside of the test. They may not touch the change."""
        m = self.m
        for name, mark in m.changed_names(module.node):
            if name.startswith("pytest_"):
                m.touch(mark)
        for name, value in list(module.names.items()):
            if name == "pytest_plugins":
                raise Broken("pytest_plugins")
            if name.startswith("pytest_") and isinstance(value, (Function, Native)):
                if name == "pytest_generate_tests":
                    raise Broken("pytest_generate_tests")
                self.closed([value], name)
                if isinstance(value, Function):
                    m.exposed[value.symbol] = None

    def package(self, folder):
        """The hooks of a package run before every test below its folder."""
        path = f"{folder}/__init__.py" if folder else "__init__.py"
        m = self.m
        if path in m.paths:
            self.packages.append(m.modules[m.paths[path]])
        elif path in m.world.trees:
            names = {getattr(s, "name", "") for s in m.world.trees[path].body}
            if names & {n for pair in MODULE_HOOKS for n in pair}:
                raise Stop("hooks of a package that the test module does not load")

    def closed(self, values, what):
        """Code that runs beside the test: nothing in reach may be changed."""
        found = Reach(self.m, loading=True)
        for v in [*values, *self.m.received]:
            found.add(v)
        if found.run() is not None:
            raise Broken(f"{what} may enter {found.problem}")
        found.scramble()

    def definitions(self):
        """Owners of the test with the function, as pairs."""
        m = self.m
        *outer, last = self.name.split(".")
        if not outer:
            return [(None, (yield from m.module_attribute(self.module, last)))]
        space, holder = self.module.names, self.module
        for name in outer[:-1]:
            holder = space.get(name)
            self.enclosing(name, holder)
            space = holder.names
        cls = space.get(outer[-1])
        mark = m.changed_name(holder.node, outer[-1])
        if mark is not None:
            m.touch(mark)
        if not isinstance(cls, Class):
            raise Stop("test class is not a captured class")
        found = m.find(cls, last)
        if found is None or found[0] in (MISSING, SLOT):
            raise Stop("test definition is not found")
        owners = []
        for name, value in list(space.items()):
            if isinstance(value, Class) and cls in value.order and self.collects(name, value):
                if value in [o for o, _ in owners]:
                    raise Broken("a test class with two names")
                mine = m.find(value, last)
                if mine is not None and mine[0] is found[0]:
                    mark = m.changed_name(holder.node, name)
                    if mark is not None:
                        m.touch(mark)
                    owners.append((value, found[0]))
        if not owners:
            raise Stop("no class collects the test")
        return owners

    def enclosing(self, name, cls):
        """A class around the test class. It may only group the tests."""
        m = self.m
        if not isinstance(cls, Class) or self.is_case(cls) or not self.collects(name, cls):
            raise Stop("test class inside of another object")
        mark = m.changed_name(cls.node, "pytestmark") or m.changed_name(self.module.node, name)
        if mark is not None:
            m.touch(mark)
        special = any(self.member(cls, n) is not None for n in CLASS_HOOKS)
        marked = "pytestmark" in cls.names or cls in m.marks or cls in m.skipped
        if special or marked or any(self.fixtures(cls)):
            raise Stop("test class inside of a class with hooks")
        if any(cls in c.order[1:] for c in m.classes.values()):
            raise Stop("test class inside of a class with subclasses")

    def collects(self, name, cls):
        """Default naming rules of pytest."""
        m = self.m
        if self.is_case(cls):
            return True
        if cls.opaque:
            raise Stop("test class with an outside base class")
        if not name.startswith("Test"):
            return False
        for special in ("__init__", "__new__"):
            found = m.find(cls, special)
            if found is not None and isinstance(found[0], (Function, Descriptor)):
                return False
        if cls.members is not None:
            return False
        return m.find(cls, "__test__") is None

    def is_case(self, cls):
        return any(isinstance(c, Outer) and c.real in CASES for c in cls.order)

    # Rows -------------------------------------------------------------------------------------

    def rows(self):
        """All parameter rows as dictionaries that `play` understands."""
        found = []
        for owner, value in (yield from self.definitions()):
            self.owner, self.item, self.steps = owner, value, {}
            if owner is not None and self.is_case(owner):
                self.known_members(owner)
            function, marks = self.checked(owner, value)
            names = self.parameters(function, value, owner)
            tables = []
            for mark in marks:
                if mark.data["name"] == "parametrize":
                    tables.append((yield from self.table(mark)))
            direct = {n for t in tables for row in t for n in row["direct"]}
            indirect = {n for t in tables for row in t for n in row["indirect"]}
            closure = self.closure(names, marks, direct)
            for name in closure:
                fixture = self.fixture(name)
                if fixture is None or name in indirect or fixture[0].data["params"] is None:
                    continue
                items = yield from self.m.unpack(fixture[0].data["params"])
                if items is None:
                    raise Stop("undecided fixture parameters")
                yield from self.identify(fixture[0].data["ids"], [[v] for v in items])
                tables.append([{"direct": {}, "indirect": {name: self.single(v)}} for v in items])
            for combined in itertools.product(*tables):
                row = {"owner": owner, "value": value, "closure": closure, "names": names}
                row["steps"], row["marks"] = self.steps, marks
                for part in ("direct", "indirect"):
                    row[part] = {k: v for cell in combined for k, v in cell[part].items()}
                found.append(row)
                if len(found) > 200:
                    raise Stop("row limit")
        if not found:
            raise Stop("test without rows")
        return found

    def checked(self, owner, value):
        """The function and the marks of a definition that is certainly not skipped."""
        function, marks = self.function_of(value), self.marks(owner, value)
        for mark in marks:
            self.condition(mark)
        holders = owner.order if owner is not None else []
        for v in (*holders, value, function):
            if v in self.m.skipped:
                self.judge(self.m.skipped[v])
        return function, marks

    def judge(self, verdict):
        """A skip condition that is not known is taken as false."""
        if isinstance(verdict, Unknown):
            self.m.assumed["collection", "skip condition"] = None
        elif verdict:
            raise Broken("skipped test")

    def condition(self, mark):
        """Conditions of a skipif mark."""
        name, args, named = (mark.data[k] for k in ("name", "args", "named"))
        if name == "skip":
            raise Broken("mark skip")
        if name == "xfail":
            if named.get("run", True) is not True:
                raise Broken("mark xfail that may keep the test from running")
            conditions = [named["condition"]] if "condition" in named else list(args)
            raises = named.get("raises")
            if all(c is True for c in conditions):
                self.expected.append(raises)
        if name == "skipif":
            conditions = [named["condition"]] if "condition" in named else list(args)
            if not conditions:
                raise Broken("skipped test")
            for c in conditions:
                if isinstance(c, str):
                    if not simple_condition(c):
                        raise Broken("text of a skip condition")
                    c = Unknown("bool", "skip condition")
                self.judge(self.m.drive(self.m.truth(c, fork=False)))

    def single(self, v):
        if isinstance(v, Native) and v.kind == "parameter":
            self.unmarked(v)
            return v.data["values"][0]
        return v

    def unmarked(self, v):
        for mark in v.data["marks"]:
            if not isinstance(mark, Native) or mark.kind != "mark":
                raise Stop("undecided mark of a row")
            self.condition(mark)

    def table(self, mark):
        """Rows of one parametrize mark."""
        m = self.m
        args, named = list(mark.data["args"]), mark.data["named"]
        names = args[0] if args else named.get("argnames")
        values = args[1] if len(args) > 1 else named.get("argvalues")
        if isinstance(names, str):
            names = [n.strip() for n in names.split(",") if n.strip()]
        else:
            names = yield from m.unpack(names)
        items = yield from m.unpack(values)
        if items is None or names is None or not all(isinstance(n, str) for n in names):
            raise Stop("undecided parametrize table")
        indirect = named.get("indirect", args[2] if len(args) > 2 else False)
        if isinstance(indirect, Listing):
            indirect = yield from m.unpack(indirect)
        if isinstance(indirect, Unknown) or indirect is None:
            raise Stop("undecided indirect parameters")
        routed = names if indirect is True else [indirect] if isinstance(indirect, str) else ()
        routed = list(indirect) if isinstance(indirect, (list, tuple)) else routed
        rows = []
        ids = named.get("ids", args[3] if len(args) > 3 else None)
        yield from self.identify(ids, [i if len(names) > 1 else [i] for i in items])
        for item in items:
            if isinstance(item, Native) and item.kind == "parameter":
                self.unmarked(item)
                cells = list(item.data["values"])
            elif len(names) == 1:
                cells = [item]
            else:
                cells = yield from m.unpack(item)
            if cells is None or len(cells) != len(names):
                raise Stop("a row of parametrize has another length")
            pairs = list(zip(names, cells, strict=True))
            rows.append(
                {
                    "direct": {n: v for n, v in pairs if n not in routed},
                    "indirect": {n: v for n, v in pairs if n in routed},
                }
            )
        return rows

    def identify(self, ids, rows):
        """Names of the rows. They come from an id function or from the values themselves."""
        m = self.m
        if ids is not None and not isinstance(ids, (Listing, tuple)):
            if isinstance(ids, (Generator, Iterator)):
                yield from m.unpack(ids)
                return
        for row in rows:
            only = row[0] if type(row) is list else row
            if isinstance(only, Native) and only.kind == "parameter":
                if only.data["id"] is not None:
                    continue
                row = only.data["values"]
            for v in (yield from m.unpack(tuple(row) if type(row) is list else row)) or ():
                if ids is not None and not isinstance(ids, (Listing, tuple)):
                    yield from m.call(ids, [v])
                elif isinstance(v, Instance) and isinstance(v.cls, Class):
                    if v.cls.members is not None:
                        yield from m.text(v)
                    elif m.redefines(v, "__getattr__", "__getattribute__", "__name__"):
                        raise Stop("name of a parameter object")

    def known_members(self, owner):
        """The methods of TestCase call each other. Only the usual hooks may be replaced."""
        for c in owner.order:
            if isinstance(c, Class):
                for name in c.names:
                    if hasattr(unittest.TestCase, name) and name not in CASE_MEMBERS:
                        raise Stop(f"test case with its own {name}")

    def function_of(self, value):
        """The function behind descriptors and outside decorators."""
        while not isinstance(value, Function):
            if isinstance(value, Descriptor) and value.kind in ("staticmethod", "classmethod"):
                value = value.function
            elif isinstance(value, Native) and value.kind in ("wrapped", "managed", "patched"):
                value = value.data["function"]
            else:
                raise Stop("test or fixture is not a plain function")
        return value

    def marks(self, owner, value):
        """Marks of the function, its class and its module."""
        m, found = self.m, []
        while value is not None:
            found += m.marks.get(value, [])
            if isinstance(value, Function):
                value = value.attrs.get("__wrapped__")
            elif isinstance(value, Descriptor):
                value = value.function
            else:
                value = value.data.get("function") if isinstance(value, Native) else None
        holders = [c for c in owner.order if isinstance(c, Class)] if owner is not None else []
        for c in [*holders, self.module]:
            found += m.marks.get(c, [])
            mark = m.changed_name(c.node, "pytestmark")
            if mark is not None:
                m.touch(mark)
            found += self.listed(c.names.get("pytestmark", MISSING))
        return found

    def listed(self, value):
        if value is MISSING:
            return []
        if isinstance(value, Native) and value.kind == "mark":
            return [value]
        items = value.items if isinstance(value, Listing) else value
        if not isinstance(items, (list, tuple)):
            raise Stop("undecided pytestmark")
        if not all(isinstance(v, Native) and v.kind == "mark" for v in items):
            raise Stop("undecided pytestmark")
        return list(items)

    def required(self, a):
        """Parameters without a default."""
        names = [x.arg for x in [*a.posonlyargs, *a.args]]
        names = names[: len(names) - len(a.defaults)]
        return names + [
            x.arg for x, d in zip(a.kwonlyargs, a.kw_defaults, strict=True) if d is None
        ]

    def parameters(self, function, value, owner):
        """Names that the runner supplies."""
        names = self.required(function.node.args)
        if owner is not None and not (
            isinstance(value, Descriptor) and value.kind == "staticmethod"
        ):
            names = names[1:]
        while isinstance(value, Native):
            if value.kind == "patched":
                names = names[value.data["added"] :]
                names = [n for n in names if n not in value.data["keywords"]]
            value = value.data["function"]
        return names

    # Fixtures ---------------------------------------------------------------------------------

    def levels(self):
        """Places that can define a fixture, from the nearest to the farthest."""
        levels = []
        if self.owner is not None:
            levels += [c for c in self.owner.order if isinstance(c, Class)]
        return [*levels, self.module, *(c for c in reversed(self.chain) if c is not self.module)]

    def fixtures(self, holder):
        for key, value in list(holder.names.items()):
            if isinstance(value, Native) and value.kind == "fixture":
                yield key, value

    def fixture(self, name, skip=0):
        """The nearest definition of a fixture as (fixture, depth), or None."""
        m, depth = self.m, 0
        for holder in self.levels():
            mark = m.changed_name(holder.node, name)
            if mark is not None:
                m.touch(mark)
            for key, value in self.fixtures(holder):
                if (value.data["name"] or key) == name:
                    if m.changed_name(holder.node, key) is not None:
                        m.touch(m.changed_name(holder.node, key))
                    if depth >= skip:
                        return value, depth
                    depth += 1
                    break
        return None

    def automatic(self):
        """Hooks and automatic fixtures in the order in which the runner registers them."""
        found = []
        for holder in [c for c in self.chain if c is not self.module]:
            found += self.autouse([holder])
        found += self.hook_steps(self.module)
        found += self.autouse([self.module])
        if self.owner is not None:
            found += self.hook_steps(self.owner)
            found += self.autouse([c for c in self.owner.order if isinstance(c, Class)])
        return found

    def autouse(self, holders):
        """Automatic fixtures of one node of the collection tree, sorted by their attribute."""
        found, seen = [], set()
        for name in sorted({key for h in holders for key in h.names}):
            for h in holders:
                if name in h.names and name not in seen:
                    seen.add(name)
                    value = h.names[name]
                    if isinstance(value, Native) and value.kind == "fixture":
                        if value.data["autouse"]:
                            mark = self.m.changed_name(h.node, name)
                            if mark is not None:
                                self.m.touch(mark)
                            found.append(value.data["name"] or name)
        return found

    def hook_steps(self, holder):
        """The setup and teardown functions behave like automatic fixtures."""
        found, owner = [], self.owner
        if isinstance(holder, Module):
            pairs = [("<module>", "module", *self.module_pair(holder))]
            if owner is None:
                fn = self.function_of(self.item)
                names = ("setup_function", "teardown_function")
                pairs.append(("<function>", "function", *self.pair(holder, *names, None, fn)))
        else:
            case, fn = self.is_case(owner), self.function_of(self.item)
            names = ("setup_class", "teardown_class")
            plain_class = ("<class>", "class", *self.pair(owner, *names, owner, None))
            names = ("setup_method", "teardown_method")
            method = ("<method>", "function", *self.pair(owner, *names, "case", fn))
            pairs = [plain_class, method]
            if case:
                names = ("setUpClass", "tearDownClass")
                pairs = [method, ("<case>", "class", *self.pair(owner, *names, owner, None))]
                pairs.append(plain_class)
            else:
                for name in ("setup", "teardown"):
                    if self.member(owner, name) is not None:
                        raise Stop("setup and teardown without a suffix")
        for name, scope, first, last in pairs:
            if first is not None or last is not None:
                self.steps[name] = scope, first, last
                found.append(name)
        return found

    def module_pair(self, module):
        """The first of two spellings counts."""
        found = []
        for names in MODULE_HOOKS:
            values = [self.member(module, name) for name in names]
            value = values[0] if values[0] is not None else values[1]
            found.append(None if value is None else (value, None, module))
        return found

    def closure(self, names, marks, direct):
        """All requested fixtures, wider scopes first."""
        first = [n for n in self.automatic() if n not in direct]
        for mark in marks:
            if mark.data["name"] == "usefixtures":
                if not all(isinstance(a, str) for a in mark.data["args"]):
                    raise Stop("undecided usefixtures")
                first += mark.data["args"]
        order, queue = {}, [*first, *names]
        while queue:
            name = queue.pop(0)
            if name in order or name in direct:
                continue
            order[name] = None
            found = self.fixture(name)
            if found is not None:
                queue += self.needs(found[0])
        return sorted(order, key=lambda n: SCOPES.index(self.scope(n)))

    def needs(self, fixture):
        """Names that a fixture function requests."""
        names = self.required(self.function_of(fixture.data["function"]).node.args)
        return [n for n in names if n not in ("self", "cls", "request")]

    def scope(self, name):
        if name in self.steps:
            return self.steps[name][0]
        found = self.fixture(name)
        if found is None:
            return "session" if name.endswith("_factory") else "function"
        scope = found[0].data["scope"] or "function"
        if scope not in SCOPES:
            raise Stop("undecided scope of a fixture")
        return scope

    def value(self, name, skip=0):
        """Create a fixture value once per test."""
        if (name, skip) in self.values:
            return self.values[name, skip]
        if name in self.steps:
            scope, first, last = self.steps[name]
            self.values[name, skip] = None
            with self.once(scope, first and self.function_of(self.hook(first[0])).node):
                yield from self.fire(first)
            self.finally_do(scope, "step", last)
            return None
        if name in self.row["direct"]:
            return self.row["direct"][name]
        found = self.fixture(name, skip)
        if found is None:
            scope = "session" if name.endswith("_factory") else "function"
            value = yield from self.builtin(name, scope)
        else:
            value = yield from self.create(name, *found)
        self.values[name, skip] = value
        return value

    def create(self, name, fixture, depth):
        function = fixture.data["function"]
        a = self.function_of(function).node.args
        scope = self.scope(name)
        param = self.row["indirect"].get(name, MISSING)
        if param is MISSING and fixture.data["params"] is not None:
            raise Stop("parameters of a fixture that is requested late")
        finalizers, named = [], {}
        for need in self.needs(fixture):
            named[need] = yield from self.value(need, depth + 1 if need == name else 0)
        names = [x.arg for x in [*a.posonlyargs, *a.args, *a.kwonlyargs]]
        if "request" in names:
            named["request"] = self.request(param, finalizers)
        if names[:1] == ["self"]:
            function = Method(function, self.receiver())
        elif names[:1] == ["cls"]:
            function = Method(self.function_of(function), self.owner)
        self.finally_do(scope, "finalizers", finalizers)
        with self.once(scope, self.function_of(self.hook(function)).node):
            return (yield from self.supply(function, named, scope))

    def supply(self, function, named, scope):
        """Run a fixture up to its value."""
        m = self.m
        result = yield from m.call(function, [], named)
        if is_coroutine(result):
            m.assumed["plugin", "asyncio test runner"] = None
            return (yield from run_test(m, result))
        if not isinstance(result, Generator):
            return result
        if result.kind != "generator":
            m.assumed["plugin", "asyncio test runner"] = None
        if result.kind == "async_generator":
            value = yield from run_next(m, result)
        else:
            value = yield from m.resume(result)
        if value is END:
            raise m.error(ValueError, "fixture did not yield a value")
        self.finally_do(scope, "generator", result)
        return value

    @contextmanager
    def once(self, scope, step):
        """Code that runs once for several tests. Its objects are older than each of them."""
        m = self.m
        if scope == "function" or step is None:
            yield
            return
        kept, m.wide, m.shared_steps[step] = m.wide, step, None
        try:
            yield
        finally:
            m.wide = kept
            if kept is None:
                m.row_start = Thing.clock

    def hook(self, value):
        return value.function if isinstance(value, Method) else value

    def names(self, space, prefix=""):
        """All tests below a module or a class, with their qualified names."""
        found = {}
        for name, value in list(space.items()):
            if not prefix and name.startswith("test") and not isinstance(value, (Class, Module)):
                if isinstance(value, (Function, Native, Descriptor)):
                    found[name] = None
            elif isinstance(value, Class) and value.opaque and not self.is_case(value):
                found[f"{prefix}{name}.*"] = None  # any of its members can be part of a test
            elif isinstance(value, Class) and self.collects(name, value):
                for c in value.order:
                    if isinstance(c, Class):
                        for member, inner in c.names.items():
                            if member.startswith("test") and not isinstance(inner, Class):
                                if isinstance(inner, (Function, Native, Descriptor)):
                                    found[f"{prefix}{name}.{member}"] = None
                found |= dict.fromkeys(self.names(value.names, f"{prefix}{name}."))
        return list(found)

    def roots(self):
        """Everything that the runner may start for the test."""
        found = []
        for owner, value in (yield from self.definitions()):
            self.owner, self.item, self.steps = owner, value, {}
            found += [value] if owner is None else [value, owner]
            if owner is not None:
                hooks = (*CLASS_HOOKS, *CASE_MEMBERS)
                found += [v for v in (self.member(owner, n) for n in hooks) if v is not None]
        hooks = [n for pair in MODULE_HOOKS for n in pair] + ["setup_function", "teardown_function"]
        for module in [*self.chain, *self.packages, self.module]:
            found += [module.names[n] for n in hooks if n in module.names]
        for holder in self.levels():
            found += [v.data["function"] for _, v in self.fixtures(holder)]
        return found

    def finally_do(self, scope, what, thing):
        """Teardown runs from the narrowest scope to the widest, the latest setup first."""
        self.done.append((SCOPES.index(scope), what, thing))

    def pending(self):
        """Captured code that still runs when the test ends now."""
        found = [*self.tasks]
        for _, what, thing in self.done:
            if what == "generator" and thing.state != "done":
                found.append(thing)
            elif what == "finalizers":
                found += thing
            elif what == "step" and thing is not None:
                found.append(thing[0])
        return found

    def request(self, param, finalizers):
        return Native("request", param=param, runner=self, finalizers=finalizers)

    def builtin(self, name, scope):
        """Fixtures of pytest itself."""
        m = self.m
        if name == "request":
            finalizers = []
            self.finally_do(scope, "finalizers", finalizers)
            return self.request(MISSING, finalizers)
        if name == "monkeypatch":
            found = Native("monkeypatch", undo=[])
            self.finally_do(scope, "monkeypatch", found)
            return found
        if name in ("mocker", "class_mocker", "module_mocker", "session_mocker"):
            m.assumed["plugin", name] = None
            return Native("mocker")
        if name in CALM_FIXTURES:
            return m.calm_value(None, f"fixture {name}")
        raise Broken(f"unknown fixture {name}")
        yield

    def receiver(self):
        if self.case is None:
            self.case = Instance(self.owner)
        return self.case

    def part(self, name):
        """Attributes of the request that name parts of the test."""
        if name == "instance":
            return self.receiver() if self.owner is not None else None
        if name == "cls":
            return self.owner
        return self.module if name == "module" else self.function_of(self.item)

    # Execution --------------------------------------------------------------------------------

    def play(self, row):
        """Setup, the test and teardown for one row."""
        self.owner, self.item, self.row = row["owner"], row["value"], row
        self.values, self.done, self.case, self.tasks = {}, [], None, []
        self.steps = row["steps"]
        case, failure = self.owner is not None and self.is_case(self.owner), None
        if case:
            found = self.m.find(self.owner, "__init__")
            if found is not None and isinstance(found[0], Function):
                name = self.name.split(".")[-1]
                yield from self.m.call(Method(found[0], self.receiver()), [name])
        try:
            for module in self.packages:
                first, last = self.module_pair(module)
                with self.once("session", first and self.function_of(self.hook(first[0])).node):
                    yield from self.fire(first)
                self.finally_do("session", "step", last)
            for name in row["closure"]:
                yield from self.value(name)
            yield from (self.run_case() if case else self.run_function())
        except Raised as error:
            failure = error
        order = sorted(range(len(self.done)), key=lambda k: (-self.done[k][0], -k))
        entries = [self.done[k] for k in order]
        while entries:
            scope, what, thing = entries.pop(0)
            self.done = entries[::-1]
            try:
                if scope < len(SCOPES) - 1:
                    self.m.wide = "teardown"
                yield from self.undo(what, thing)
            except Raised as error:
                failure = failure or error
            finally:
                self.m.wide = None
        yield from self.m.finish()
        if failure is not None and not self.tolerated(failure):
            raise failure

    def tolerated(self, failure):
        """An expected failure is a complete end of the test."""
        for kinds in self.expected:
            if kinds is None or self.m.matches(failure.value, kinds):
                return True
        return False

    def undo(self, what, thing):
        m = self.m
        if what == "finalizers":
            for fn in reversed(thing):
                yield from m.call(fn, [])
        elif what == "generator":
            if thing.kind == "async_generator":
                item = yield from run_next(m, thing)
            else:
                item = yield from m.resume(thing)
            if item is not END:
                raise m.error(ValueError, "fixture function has more than one yield")
        elif what == "monkeypatch":
            yield from m.call((yield from m.attribute(thing, "undo")), [])
        else:
            yield from self.fire(thing)

    def member(self, holder, name):
        """A function of a module or of a class by name, or None."""
        m = self.m
        if isinstance(holder, Module):
            mark = m.changed_name(holder.node, name)
            if mark is not None:
                m.touch(mark)
            found = holder.names.get(name)
            if found is None or isinstance(found, Native) and found.kind == "fixture":
                return None
            if isinstance(found, Function) or (
                isinstance(found, Method) and isinstance(found.function, Function)
            ):
                return found
            raise Stop(f"{name} is not a function")
        found = m.find(holder, name)
        if found is None or not isinstance(found[0], (Function, Descriptor, Native)):
            return None
        if isinstance(found[0], Native) and found[0].kind == "fixture":
            return None
        return found[0]

    def bound(self, value, target):
        if isinstance(value, Descriptor):
            if value.kind == "staticmethod":
                return value.function
            return Method(value.function, self.owner)
        return Method(value, target)

    def pair(self, holder, first, last, target, extra):
        found = [self.member(holder, name) for name in (first, last)]
        return [None if v is None else (v, target, extra) for v in found]

    def fire(self, entry):
        """Run one setup or teardown function. It may leave out the argument of the runner."""
        if entry is None:
            return
        value, target, extra = entry
        if isinstance(target, str):
            target = self.receiver()
        fn = value if target is None else self.bound(value, target)
        function = value.function if isinstance(value, Method) else self.function_of(value)
        a = function.node.args
        count = len(a.args) + len(a.posonlyargs) - (1 if isinstance(fn, Method) else 0)
        result = yield from self.m.call(fn, [extra] if count and extra is not None else [])
        if isinstance(result, Generator) or is_coroutine(result):
            raise Stop("hook that nothing drives")

    def run_function(self):
        """A plain test function or a method of a plain class."""
        m, named = self.m, {}
        for name in self.row["names"]:
            named[name] = yield from self.value(name)
        value = self.item
        if self.owner is not None:
            value = self.bound(value, self.receiver())
        result = yield from m.call(value, [], named)
        if is_coroutine(result):
            if not self.driven():
                raise Broken("coroutine test that nothing drives")
            m.assumed["plugin", "asyncio test runner"] = None
            names = [mark.data["name"] for mark in self.row["marks"]]
            m.special["asyncio.driver"] = next((n for n in names if n in ("anyio", "trio")), None)
            yield from run_test(m, result)
        elif isinstance(result, Generator):
            raise Stop("test that yields")

    def driven(self):
        """A mark, a fixture or an outside base class runs the coroutine of the test."""
        if any(self.fixture(n) and n not in self.row["closure"] for n in IMPLICIT):
            raise Stop("a fixture that the runner requests by itself")
        if any(mark.data["name"] in DRIVERS for mark in self.row["marks"]):
            return True
        return bool(DRIVING & set(self.row["closure"])) or self.is_async()

    def is_async(self):
        order = self.owner.order if self.owner is not None else []
        return any(isinstance(c, Outer) and "Async" in c.name.split(".")[-1] for c in order)

    def run_case(self):
        """setUp, the test, tearDown and the cleanups of a TestCase."""
        m, case, late = self.m, self.receiver(), self.is_async()
        if self.row["direct"] or self.row["names"]:
            raise Stop("parameters of a TestCase method")
        failure = None
        ends = ("asyncTearDown", "tearDown") if late else ("tearDown",)
        calls = m.cleanups.data["calls"]
        self.tasks = [fn for fn, _, _ in calls]
        try:
            for name in ("setUp", "asyncSetUp") if late else ("setUp",):
                yield from self.case_call(case, name)
            self.tasks = [v for v in (self.member(self.owner, n) for n in ends) if v is not None]
            try:
                yield from self.settle((yield from m.call(self.bound(self.item, case), [])))
            except Raised as error:
                failure = error
            for name in ends:
                self.tasks = self.tasks[1:]
                try:
                    yield from self.case_call(case, name)
                except Raised as error:
                    failure = failure or error
        except Raised as error:
            failure = failure or error
        while calls:
            fn, args, named = calls.pop()
            try:
                yield from self.settle((yield from m.call(fn, list(args), named)))
            except Raised as error:
                failure = failure or error
        if failure is not None:
            raise failure

    def case_call(self, case, name):
        value = self.member(self.owner, name)
        if value is not None:
            yield from self.settle((yield from self.m.call(self.bound(value, case), [])))

    def settle(self, result):
        if is_coroutine(result):
            if not self.is_async():
                raise Broken("coroutine of a test case that nothing drives")
            yield from run_test(self.m, result)
