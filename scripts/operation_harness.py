"""Deliver one collected test definition to the evaluator, then enumerate its branch scripts.

A proof needs one parameter row whose every script arrives at a changed operation in both
revisions, with the same edit first on each script. A name, assertion or label never counts.
"""

import ast
import posixpath
import traceback
from dataclasses import dataclass, field
from fnmatch import fnmatch
from functools import partial

from scripts import operation_library as library
from scripts.operation_contract import LIMITS
from scripts.operation_engine import Frame, Run, World, contents, drive
from scripts.operation_targets import align
from scripts.operation_values import (
    END,
    FALSE,
    NONE,
    TRUE,
    Args,
    Const,
    Extern,
    Func,
    Gen,
    Inst,
    Klass,
    Map,
    Method,
    Mock,
    Mod,
    Native,
    Raised,
    Reached,
    Seq,
    Stop,
    Super,
    Unknown,
    Wrapper,
    foreign,
    python,
)

FIXTURES = {
    "tmp_path": "pathlib.PosixPath",
    "tmpdir": "py.path.local",
    "capsys": "pytest.CaptureFixture",
    "capfd": "pytest.CaptureFixture",
    "caplog": "pytest.LogCaptureFixture",
    "tmp_path_factory": "pytest.TempPathFactory",
    "tmpdir_factory": "pytest.TempdirFactory",
    "recwarn": "pytest.WarningsRecorder",
    "pytestconfig": "pytest.Config",
    "cache": "pytest.Cache",
}
SCOPES = ("session", "package", "module", "class", "function")
# Fixtures that the runner and widely used plugins document. Any other unknown name fails setup.
PLUGINS = frozenset(
    """capsysbinary capfdbinary capteesys doctest_namespace record_property record_xml_attribute
    record_testsuite_property testdir pytester subtests worker_id testrun_uid benchmark faker
    freezer event_loop event_loop_policy unused_tcp_port unused_udp_port unused_tcp_port_factory
    aiohttp_client aiohttp_server aiohttp_raw_server aiohttp_unused_port test_client anyio_backend
    class_mocker module_mocker package_mocker session_mocker requests_mock httpx_mock respx_mock
    httpserver client admin_client async_client admin_user rf settings db transactional_db
    django_user_model live_server mailoutbox datadir shared_datadir data_regression file_regression
    snapshot fs qtbot qapp fp fake_process cli_runner script_runner vcr postgresql""".split()
)
# Marks and fixtures of plugins that drive a coroutine test, and bases that never do.
RUNNERS = frozenset(
    """asyncio anyio trio gen_test asyncio_cooperative aiohttp_client aiohttp_server
    aiohttp_raw_server aiohttp_unused_port test_client""".split()
)
PLAIN = frozenset(("unittest.TestCase", "unittest.case.TestCase", "builtins.object"))
# Hooks of a project that can skip, drop or replace a collected test.
SELECTING = tuple(
    "pytest_" + name
    for name in """collection_modifyitems itemcollected ignore_collect pycollect_makeitem
    collect_file generate_tests runtest_setup runtest_call runtest_protocol pyfunc_call""".split()
)
LATER = 1_000  # place of a fixture that is not automatic
DECLARED = frozenset(("pytester", "pytest_asyncio", "pytest_mock"))
# Parts of a unittest class that the runner uses besides the test and its hooks.
DRIVEN = "__init__ __new__ __call__ run debug doCleanups id shortDescription".split()


def read(run, owner, name):
    """A module or class name that the runner itself looks up."""
    for table in (owner.taint, owner.absent):
        if name in table:
            run.hit(table[name])
    return owner.ns.get(name)


def marks_of(run, value):
    if type(value) is Func:
        value = value.fields.get("pytestmark")
    elif type(value) in (Klass, Mod):
        value = read(run, value, "pytestmark")
    elif type(value) is Wrapper:
        inner = marks_of(run, value.parts["fn"]) if "fn" in value.parts else []
        return [*value.parts.get("marks", []), *inner]
    if value is None:
        return []
    out = []
    for m in value.items if type(value) is Seq else [value]:
        if type(m) is Extern and m.name.startswith("pytest.mark."):
            m = Wrapper("mark", name=m.name[len("pytest.mark.") :], args=[], kw={})
        if type(m) is not Wrapper or m.kind != "mark":
            m = Wrapper("mark", name="skipif", args=[Unknown("bool")], kw={})  # it may be a skip
        out.append(m)
    return out


def row_marks(run, value):
    """The marks of one `pytest.param`. A plain value has none."""
    if type(value) is not Wrapper or value.kind != "param" or value.parts.get("marks") is None:
        return []
    marks = value.parts["marks"]
    return marks_of(run, Seq("list", [marks]) if type(marks) is Wrapper else marks)


def innermost(value):
    while type(value) is Wrapper and "fn" in value.parts:
        value = value.parts["fn"]
    return value


class Delivery:
    def __init__(self, run, path, qual, row):
        self.run, self.path, self.qual, self.row = run, path, qual, row
        run.later = self.later
        self.values = {}
        self.finalizers = []
        self.params, self.routed, self.owner = {}, {}, None
        self.testcase = self.ready = False  # `ready` once setUp is over
        self.lasting = None  # how many finalizers wait for a wider scope than this test
        self.axes = []
        self.sources = []
        self.instance = self.holder = None
        self.words = set()
        self.node = None

    def collect(self):
        run, trees = self.run, self.run.side.trees
        if self.path not in trees:
            raise Stop("test file is absent from this revision")
        folder = self.path.split("/")[:-1]
        mods = []
        confs = ["/".join([*folder[:i], "conftest.py"]) for i in range(len(folder) + 1)]
        confs = [conf for conf in confs if conf in trees]
        world = run.world
        run.bases = frozenset(world.base(p.rpartition("/")[0]) for p in (*confs, self.path))
        for conf in confs:
            mods.append(run.module(conf, world.title(conf)))
        module = run.module(self.path, world.title(self.path))
        for mod in [*mods, module]:
            extra = read(run, mod, "pytest_plugins")
            if extra is not None:
                names = [extra] if type(extra) is Const else getattr(extra, "items", [None])
                for n in names:
                    if type(n) is not Const and run.wary:
                        raise Stop("dynamic plugin list")
                    found = run.find_module(n.value, self.path) if type(n) is Const else None
                    if found is not None:
                        self.sources.append(run.module(found, n.value))
                    elif run.wary and n.value not in DECLARED:
                        run.assume("plugin", str(n.value))
        self.sources += mods
        self.sources.append(module)
        return module

    def definition(self, module):
        """Return (collected owner classes, raw definition)."""
        parts = self.qual.split(".")
        if not parts[-1].startswith("test") or self.refused(read(self.run, module, "__test__")):
            raise Stop("test is not collected")
        owner = module
        for name in parts[:-1]:
            owner = read(self.run, owner, name)
            if type(owner) is not Klass:
                raise Stop("unresolved test class")
        raw = read(self.run, owner, parts[-1])
        if raw is None:
            raise Stop("unresolved test definition")
        if type(owner) is Mod:
            return [None], raw
        found = []
        for chain in self.classes(module):
            c = chain[-1][2]
            if owner in c.mro and c not in found:
                visible = next((k for k in c.mro if type(k) is Klass and parts[-1] in k.ns), None)
                if visible is owner and all(self.collected(n, x) for _, n, x in chain):
                    for space, name, _ in chain:
                        read(self.run, space, name)
                    found.append(c)
        if not found:
            raise Stop("test class is not collected")
        return sorted(found, key=lambda c: c is not owner), raw

    def classes(self, holder, above=()):
        """Every class below a module or class, as the chain of (holder, name, class) to it."""
        seen = set()
        for space in (
            [holder] if type(holder) is Mod else [c for c in holder.mro if type(c) is Klass]
        ):
            for name, c in list(space.ns.items()):
                if name in seen or type(c) is not Klass or c.node is None:
                    seen.add(name)
                    continue
                seen.add(name)
                if all(c is not x for _, _, x in above):
                    chain = (*above, (space, name, c))
                    yield chain
                    if c.style != "testcase":
                        yield from self.classes(c, chain)

    @staticmethod
    def refused(flag):
        if flag is not None and type(flag) is not Const:
            raise Stop("dynamic collection flag")
        return flag is not None and not flag.value

    def collected(self, name, cls):
        found = self.run.find(cls, "__test__")
        if self.refused(found and found[0]) or library.unfinished(cls):
            return False
        if cls.style == "testcase":
            return True
        return name.startswith("Test") and not any(
            type(c) is Klass and ("__init__" in c.ns or "__new__" in c.ns)
            for c in cls.mro
            if getattr(c, "node", None)
        )

    def gates(self, words):
        """Runner hooks and ignore lists of the project that can keep this test from running."""
        run, rows = self.run, "pytest_generate_tests"
        *plugins, module = self.sources
        own = run.find(self.owner, rows) if self.owner is not None else None
        hooks = [mod.ns[name] for mod in plugins for name in SELECTING if name in mod.ns]
        for hook in [*hooks, module.ns.get(rows), own and own[0]]:
            if hook is None:
                continue
            while type(hook) is Unknown and "decorated" in hook.known:
                hook = hook.known["decorated"][0]
            hook = innermost(hook)
            texts = {
                x.value
                for x in (ast.walk(hook.node) if type(hook) is Func else ())
                if isinstance(x, ast.Constant) and isinstance(x.value, str)
            }
            if texts & words:
                raise Stop("runner hook selects by a mark or fixture of this test")
            run.assume("collection", "runner hook of the project keeps this test")
        for mod in plugins:
            folder = mod.path.rpartition("/")[0]
            for name in ("collect_ignore", "collect_ignore_glob"):
                value = read(run, mod, name)
                if value is None:
                    continue
                items = yield from run.collect(value, None)
                if items.open or not all(type(x) is Const for x in items.items):
                    raise Stop("dynamic ignore list")
                for item in items.items:
                    whole = posixpath.normpath(posixpath.join(folder, str(item.value)))
                    if self.path == whole or self.path.startswith(whole + "/"):
                        raise Stop("ignored test file")
                    if name.endswith("glob") and fnmatch(self.path, whole):
                        raise Stop("ignored test file")

    # Rows

    def rows(self, raw, module):
        """The marks, parameter tables and extra fixtures of the current owner class."""
        run, axes, requested = self.run, [], []
        listed = []
        for c in self.owner.mro if self.owner is not None else ():
            listed += marks_of(run, c) if type(c) is Klass and c.node is not None else []
        listed = [*marks_of(run, raw), *listed, *marks_of(run, module)]
        for m in listed:
            name, args, kw = m.parts["name"], m.parts["args"], m.parts["kw"]
            if name == "usefixtures":
                if not all(type(a) is Const and isinstance(a.value, str) for a in args):
                    raise Stop("dynamic fixture name")
                requested += [a.value for a in args]
            if name == "parametrize":
                axes.append(("rows", (yield from self.table(args, kw))))
        return listed, axes, requested

    def kept_out(self, marks):
        """Does a skip mark, or an expected failure that never runs, act before the body?"""
        run = self.run
        for m in marks:
            name, args, kw = m.parts["name"], m.parts["args"], m.parts["kw"]
            if name == "skip":
                return True
            if name not in ("skipif", "xfail"):
                continue
            runs = name == "xfail" and (yield from run.truth(kw.get("run", TRUE), None))
            hidden = not args and "condition" not in kw
            for value in [kw["condition"]] if "condition" in kw else args:
                truth = None
                if type(value) is Const and isinstance(value.value, str):
                    if run.wary or not runs:
                        raise Stop("skip condition in text")
                else:
                    truth = yield from run.truth(value, None)
                hidden = hidden or truth
                if truth is None and not hidden and not runs:
                    run.assume("collection", "undecided skip condition is false")
                run.lenient |= name == "xfail" and truth is None
            if hidden and not runs:
                return True
            run.lenient |= name == "xfail" and bool(hidden)
        return False

    def table(self, args, kw):
        names = args[0] if args else kw.get("argnames")
        values = args[1] if len(args) > 1 else kw.get("argvalues")
        indirect = args[2] if len(args) > 2 else kw.get("indirect", FALSE)
        if type(names) is Const and isinstance(names.value, str):
            names = [n.strip() for n in names.value.split(",") if n.strip()]
            single = len(names) == 1
        else:
            try:
                names, single = list(python(names)), False
            except (ValueError, TypeError):
                raise Stop("dynamic parameter names") from None
        items = yield from self.run.collect(values, None)
        if items.open:
            raise Stop("dynamic parameter rows")
        try:
            chosen = python(indirect)
        except ValueError:
            raise Stop("dynamic parameter routing") from None
        chosen = names if chosen is True else [] if chosen is False else list(chosen)
        out = []
        for v in items.items:
            marks = row_marks(self.run, v)
            if any(m.parts["name"] == "usefixtures" for m in marks):
                raise Stop("fixtures of a parameter row")
            if type(v) is Wrapper and v.kind == "param":
                cells = v.parts["args"]
            elif single:
                cells = [v]
            else:
                cells = yield from self.run.collect(v, None)
                if cells.open:
                    raise Stop("dynamic parameter row")
                cells = cells.items
            if len(cells) != len(names):
                raise Stop("parameter row width")
            out.append((dict(zip(names, cells, strict=True)), set(chosen), marks))
        if not out:
            raise Stop("empty parameter table")
        return out

    # Fixtures

    def holders(self):
        """Where fixtures are registered, outermost first. The class counts as one place."""
        return [*self.sources, *([self.owner] if self.owner is not None else [])]

    @staticmethod
    def offers(holder):
        """The registered fixtures of one place as (attribute, name, fixture), in sorted order."""
        spaces = [holder] if type(holder) is Mod else [c for c in holder.mro if type(c) is Klass]
        seen = {}
        for space in spaces:
            for attribute, value in space.ns.items():
                seen.setdefault(attribute, value)
        for attribute in sorted(seen):
            value = seen[attribute]
            if type(value) is Wrapper and value.kind == "fixture":
                given = value.parts["options"].get("name", NONE)
                if type(given) is not Const:
                    raise Stop("dynamic fixture name")
                yield attribute, attribute if given.value is None else given.value, value

    def observe(self, holder, attribute):
        """The runner reads this attribute, so a change of its definition counts."""
        if type(holder) is Mod:
            read(self.run, holder, attribute)
        else:
            self.run.find(holder, attribute)

    def fixture(self, name, level=None):
        """Nearest definition below `level`. Returns (level, wrapper, owner) or None."""
        holders = self.holders()
        for i in reversed(range(len(holders) if level is None else level)):
            holder = holders[i]
            found = [(a, w) for a, shown, w in self.offers(holder) if shown == name]
            if self.run.wary or type(holder) is not Mod or name in holder.absent:
                self.observe(holder, name)
            if len(found) > 1:
                raise Stop("two fixtures of one name in one place")
            if found:
                self.observe(holder, found[0][0])
                return i, found[0][1], None if type(holder) is Mod else holder
        return None

    @staticmethod
    def arguments(fn, bound):
        fn = innermost(fn)
        if type(fn) is not Func:
            raise Stop("untracked fixture function")
        a = fn.node.args
        names = [p.arg for p in (*a.posonlyargs, *a.args)]
        names = names[1:] if bound else names
        return [n for n in [*names, *(p.arg for p in a.kwonlyargs)] if n not in fn.defaults]

    def closure(self, names, given):
        """Every requested fixture with its nearest definition. `given` names have a value."""
        ordered, pending = {}, [(n, None) for n in names]
        while pending:
            name, level = pending.pop(0)
            if name in given:
                ordered[name, None] = None
                continue
            if (name, level) in ordered:
                continue
            found = self.fixture(name, level)
            ordered[name, level] = found
            if found is not None:
                i, w, cls = found
                for n in self.arguments(w.parts["fn"], cls is not None):
                    if n != "request":
                        pending.append((n, i if n == name else None))
        return ordered

    def automatic(self):
        """Names of the automatic fixtures, outermost place first."""
        names = []
        for holder in self.holders():
            for attribute, name, value in self.offers(holder):
                flag = value.parts["options"].get("autouse", FALSE)
                truth = yield from self.run.truth(flag, None)
                if truth is None:
                    raise Stop("undecided automatic fixture")
                if truth:
                    self.observe(holder, attribute)
                    names.append(name)
        return list(dict.fromkeys(names))

    def scope_rank(self, found):
        if found is None:
            return len(SCOPES)
        option = found[1].parts["options"].get("scope", Const("function"))
        if type(option) is not Const or option.value not in SCOPES:
            raise Stop("dynamic fixture scope")
        return SCOPES.index(option.value)

    def provide(self, name, level=None):
        run = self.run
        if name in self.params and level is None:
            return self.params[name]
        slot = (name, level)
        if slot in self.values:
            return self.values[slot]
        found = self.fixture(name, level)
        if found is None:
            value = self.builtin(name)
        else:
            i, w, cls = found
            fn = w.parts["fn"]
            if isinstance(innermost(fn).node, ast.AsyncFunctionDef):
                self.driven(fn)
            args = {}
            for n in self.arguments(fn, cls is not None):
                if n == "request":
                    args[n] = self.request(name, self.scope_rank(found))
                else:
                    args[n] = yield from self.provide(n, i if n == name else None)
            # A wider fixture is bound to the instance that the runner made to read the class.
            wide = self.scope_rank(found) < len(SCOPES) - 1
            target = fn if cls is None else Method(fn, self.holder if wide else self.instance)
            value = yield from run.call(target, Args(), args, self.node, None)
            if type(value) is Gen and value.kind == "coroutine":
                value = yield from run.await_(value, self.node)
            elif type(value) is Gen and self.generated(fn):
                gen = value
                state, value = run.resume(gen, self.node)
                if state == "return":
                    raise Stop("fixture did not yield")
                self.finalizers.append(gen)
        self.values[slot] = value
        return value

    def driven(self, fn):
        """A plugin has to await a coroutine fixture. Without its own decorator none does."""
        declared = " ".join(ast.unparse(d) for d in innermost(fn).node.decorator_list)
        if "asyncio" not in declared and "anyio" not in self.words:
            raise Stop("coroutine fixture without a runner")

    def generated(self, fn):
        while type(fn) is Wrapper:
            fn = fn.parts["fn"]
        return self.run.world.scope(fn.node).generator

    def request(self, name, rank=4):
        """The request object of one fixture. A wider scope knows less about the test."""

        def provide(wanted):
            if type(wanted) is not Const:
                raise Stop("dynamic fixture name")
            return (yield from self.provide(wanted.value))

        parts = dict(provide=provide, finalizers=self.finalizers)
        about = dict(module=self.run.modules[self.path], cls=self.owner, instance=self.instance)
        for scope, (attribute, value) in zip(SCOPES[2:], about.items(), strict=True):
            if rank >= SCOPES.index(scope):
                parts[attribute] = NONE if value is None else value
        if name in self.routed:
            parts["param"] = self.routed[name]
        return Wrapper("request", **parts)

    def patching(self, kind):
        """A fixture that restores its patches when its turn to finish comes."""
        w = Wrapper(kind, undo=[])

        def undo():
            library.restore(w)
            return
            yield

        self.finalizers.append(undo)
        return w

    def builtin(self, name):
        if name == "monkeypatch":
            return self.patching("monkeypatch")
        if name == "mocker":
            self.run.assume("plugin", "pytest-mock")
            return self.patching("mocker")
        if name == "request":
            return self.request(None)
        if name in FIXTURES:
            return Unknown(FIXTURES[name])
        if name not in PLUGINS:
            raise Stop("fixture without a definition")
        self.run.assume("plugin", name)
        return foreign()

    # Execution of one row

    def plan(self, owner, raw, module, outside):
        """What the runner prepares for one owner class before it calls the test."""
        run, self.owner = self.run, owner
        listed, axes, requested = yield from self.rows(raw, module)
        given = {n for _, table in axes for n in table[0][0]}
        direct = {n for _, table in axes for n in table[0][0] if n not in table[0][1]}
        static = type(raw) is Wrapper and raw.kind == "staticmethod"
        wanted, supplied = self.arguments(raw, owner is not None and not static), []
        if type(raw) is Wrapper and raw.kind == "patched":
            count = sum(1 for p in raw.parts["patchers"] if self.creates(p))
            wanted = wanted[count:]  # the runner leaves the first names to the patches
        if owner is not None and owner.style == "testcase":
            if axes:
                raise Stop("parameter rows on a unittest class")
            # Only a decorator can supply these. They stay untracked values.
            supplied, wanted = wanted if outside else [], []
        elif outside:
            known = given | PLUGINS | FIXTURES.keys() | {"request", "monkeypatch", "mocker"}
            supplied = [n for n in wanted if n not in known and self.fixture(n) is None]
            wanted = [n for n in wanted if n not in supplied]
        auto = yield from self.automatic()
        table = self.closure([*auto, *requested, *wanted], direct)
        if not given <= {*wanted, *supplied, *(name for name, _ in table)}:
            raise Stop("parameter without an argument")
        varied = set(given)
        for (name, _), found in list(table.items()):
            params = found[1].parts["options"].get("params") if found is not None else None
            if name in varied or params is None or type(params) is Const and params.value is None:
                continue
            varied.add(name)
            items = yield from run.collect(params, None)
            if items.open:
                raise Stop("dynamic fixture rows")
            rows = []
            for v in items.items:
                param = type(v) is Wrapper and v.kind == "param"
                rows.append((name, v.parts["args"][0] if param else v, row_marks(run, v)))
            axes.append(("fixture", rows))
        total = 1
        for _, items in axes:
            total *= len(items)
        return dict(
            owner=owner,
            listed=listed,
            axes=axes,
            total=total,
            auto=auto,
            table=table,
            wanted=wanted,
            supplied=supplied,
        )

    def execute(self):
        run = self.run
        module = self.collect()
        owners, raw = self.definition(module)
        outside = False
        while type(raw) is Unknown and "decorated" in raw.known:
            raw, name = raw.known["decorated"]
            run.assume("decorator", name)
            outside = True
        fn = innermost(raw)
        if type(fn) is not Func or type(raw) is Wrapper and raw.kind == "fixture":
            raise Stop("decorated test is untracked")
        if self.refused(fn.fields.get("__test__")):
            raise Stop("test is not collected")
        self.node = fn.node
        if run.wary:
            yield from self.discover(module)
        plans = []
        for owner in owners:
            try:
                plans.append((yield from self.plan(owner, raw, module, outside)))
            except Reached:
                if len(owners) > 1:
                    raise Stop("changed fixture of one of several test classes") from None
                raise
        run.rows = total = sum(plan["total"] for plan in plans)
        if self.row >= total or total > LIMITS["rows"] and self.row >= LIMITS["rows"]:
            raise Stop("parameter row limit")
        index = self.row
        for plan in plans:  # noqa: B007
            if index < plan["total"]:
                break
            index -= plan["total"]
        self.owner, auto, table = plan["owner"], plan["auto"], plan["table"]
        wanted, supplied, held = plan["wanted"], plan["supplied"], list(plan["listed"])
        self.params, self.routed = {}, {}
        for kind, items in reversed(plan["axes"]):
            index, i = divmod(index, len(items))
            held += items[i][2]
            if kind == "fixture":
                self.routed[items[i][0]] = items[i][1]
            else:
                for name, v in items[i][0].items():
                    (self.routed if name in items[i][1] else self.params)[name] = v
        self.words = {m.parts["name"] for m in held} | {name for name, _ in table}
        # A failing test is an accepted result here, so no failing path can be set aside.
        run.lenient = any("expectedFailure" in ast.unparse(d) for d in fn.node.decorator_list)
        if (yield from self.kept_out(held)):
            raise Stop("skipped test")
        yield from self.gates(self.words | set(self.qual.split(".")))
        testcase = self.owner is not None and self.owner.style == "testcase"
        if isinstance(fn.node, ast.AsyncFunctionDef) and not (testcase or outside):
            if self.words.isdisjoint(RUNNERS):  # Its fixtures do not count either.
                raise Stop("coroutine test without a runner")
        static = type(raw) is Wrapper and raw.kind == "staticmethod"
        if type(raw) is Wrapper and raw.kind == "classmethod":
            raw, static = Method(raw.parts["fn"], self.owner), True
        if self.owner is not None:
            self.instance, self.holder = Inst(self.owner), Inst(self.owner)
            if testcase:
                self.instance.open = self.holder.open = False
        self.testcase, failed = testcase, None
        if run.wary:
            for source in self.sources:
                for name, value in source.ns.items():
                    if name.startswith("pytest_"):
                        run.expose(value, "runner hook")
        run.admitted = True
        try:
            yield from self.arrange(module, testcase, auto, table)
            if testcase:
                yield from self.hook(self.owner, ("setUp",))
                yield from self.hook(self.owner, ("asyncSetUp",))
            self.ready = True
            args = Args() if self.owner is None or static else Args([self.instance])
            kw = {}
            for name in wanted:
                kw[name] = yield from self.provide(name)
            kw |= {name: foreign() for name in supplied}
            yield from self.body(raw, args, kw, outside, testcase)
        except Raised as exc:
            # Only a complete path has to know what a failing test still runs.
            if not run.wary:
                raise
            failed = exc
        try:
            yield from self.finish()
        except Raised as exc:
            failed = failed or exc
        if failed is not None:
            raise failed

    def body(self, raw, args, kw, outside, testcase):
        run = self.run
        out = yield from run.call(raw, args, kw, self.node, None)
        if type(out) is Gen and not isinstance(self.node, ast.AsyncFunctionDef) and not outside:
            return
        if type(out) is Gen and out.kind == "coroutine":
            outer = [c.name for c in self.owner.mro if type(c) is Extern] if testcase else []
            if testcase and PLAIN.issuperset(outer):
                return  # nothing awaits it
            if not testcase and not outside and self.words.isdisjoint(RUNNERS):
                raise Stop("coroutine test without a runner")
            if not any("Async" in name for name in outer):
                run.assume("plugin", "asyncio test runner")
            yield from run.await_(out, self.node)
        elif type(out) is Gen:
            # A generator based runner drives the body one step at a time.
            while (yield from run.pull(out, self.node)) is not END:
                pass

    def arrange(self, module, testcase, auto, table):
        """Set up fixtures and xunit hooks in the order of the runner, the widest scope first.

        A hook pair is an automatic fixture that comes before the others of its file or class.
        """
        run, narrow = self.run, SCOPES.index("function")
        for name in DRIVEN if run.wary and testcase else ():
            found = run.find(self.owner, name)
            if found is not None and type(found[0]) in (Func, Wrapper):
                raise Stop(f"test case with its own {name}")
        steps = self.pairs(module, testcase)
        for (name, level), found in table.items():
            if level is None and name not in self.params:
                rank = min(self.scope_rank(found), narrow)
                place = 2 * found[0] + 1 if name in auto and found is not None else LATER
                steps.append((rank, place, partial(self.provide, name)))
        memory = Memory(run) if run.wary else None
        for rank, _, step in [*sorted(steps, key=lambda s: s[:2]), (narrow, LATER, None)]:
            if self.lasting is None and rank >= narrow:
                self.lasting = len(self.finalizers)
                if run.wary:
                    wide = {n: v for (n, level), v in self.values.items() if level is None}
                    if run.blind:
                        own = self.owner.mro if self.owner is not None else ()
                        run.wide = {(k, n): label for k, n, label in memory.changes(run, own)}
                    memory.begin(run, wide)
                    memory.forget(run, self.stale)
                    run.memory = memory
            if step is not None:
                yield from step()

    def discover(self, module):
        """What collection does with the whole file, which this test shares with others.

        The runner asks collected members for attributes, names rows by their text and drops the
        file when the rows of one test do not fit.
        """
        run = self.run
        spaces = [module, *(chain[-1][2] for chain in self.classes(module))]
        for space in [*self.sources[:-1], *spaces]:
            for name, value in list(space.ns.items()):
                if type(value) is Inst and space in spaces:
                    wanted = ("__get__",) if type(space) is Klass else ()
                    self.asked(value, ("__getattr__", "__getattribute__", *wanted))
                tables = []
                if type(value) is Klass and value.node is not None:
                    marks = value.ns.get("pytestmark")
                    marks = contents([marks.items if type(marks) is Seq else marks])
                elif type(value) in (Func, Wrapper):
                    marks = marks_of(run, value)
                else:
                    continue
                for m in marks:
                    if type(m) is Wrapper and m.parts.get("name") == "parametrize":
                        args, kw = m.parts["args"], m.parts["kw"]
                        ids = args[3] if len(args) > 3 else kw.get("ids", NONE)
                        rows = args[1] if len(args) > 1 else kw.get("argvalues")
                        tables.append((rows, ids))
                        if name in space.taint and name.startswith("test"):
                            yield from self.fits(value, args, kw, ids, space)
                if type(value) is Wrapper and value.kind == "fixture":
                    options = value.parts["options"]
                    tables.append((options.get("params"), options.get("ids", NONE)))
                for rows, ids in tables:
                    if type(ids) not in (Const, Seq):
                        run.expose(ids, "row names")
                    self.named(rows)

    def named(self, rows):
        """A row object is shown by its text or asked for a name."""
        pending = [rows]
        while pending:
            v = pending.pop()
            if type(v) is Seq:
                pending += v.items
            elif type(v) is Wrapper and v.kind == "param":
                pending += v.parts["args"]
            elif type(v) is Inst:
                text = v.data is not None or v.cls.style == "enum"
                self.asked(v, ("__getattr__", "__getattribute__"))
                self.asked(v, ("__str__", "__repr__") if text else ())

    def asked(self, v, names):
        for name in names:
            found = self.run.find(v.cls, name)
            if found is not None and type(found[0]) in (Func, Wrapper):
                self.run.expose(Method(found[0], v), "test discovery")

    def fits(self, value, args, kw, ids, space):
        """The rows of a changed test of the same file still have to fit its arguments."""
        try:
            rows = yield from self.table(args, kw)
        except Stop as stop:
            if str(stop) == "empty parameter table":
                return
            raise Stop(f"another test of the file: {stop}") from None
        static = type(value) is Wrapper and value.kind == "staticmethod"
        known = self.arguments(value, type(space) is Klass and not static)
        if not rows[0][0].keys() <= {*known} or type(ids) is Seq and len(ids.items) != len(rows):
            raise Stop("another test of the file: rows do not fit")

    def pairs(self, module, testcase):
        """(scope, place, setup) for the xunit hooks. Each setup registers its teardown."""
        file, cls = 2 * len(self.sources) - 2, 2 * len(self.sources)
        start, end = ("setUpModule", "setup_module"), ("tearDownModule", "teardown_module")
        found = [("package", -1, start, end, package) for package in self.packages()]
        found.append(("module", file, start, end, module))
        if self.owner is None:
            names = ("setup_function",), ("teardown_function",)
            found.append(("function", file, *names, module))
        else:
            if testcase:
                found.append(("class", cls, ("setUpClass",), ("tearDownClass",), self.owner))
            found.append(("class", cls, ("setup_class",), ("teardown_class",), self.owner))
            for name in () if testcase else ("setup", "teardown"):
                old = self.run.find(self.owner, name)
                if old is not None and type(old[0]) is Func:
                    if self.run.find(self.owner, f"{name}_method") is None:
                        raise Stop("nose style hook")
            names = ("setup_method",), ("teardown_method",)
            found.append(("function", cls, *names, self.owner))

        def pair(before, after, owner):
            yield from self.hook(owner, before)
            self.finalizers.append(partial(self.hook, owner, after))

        return [(SCOPES.index(s), place, partial(pair, *rest)) for s, place, *rest in found]

    def packages(self):
        """The runner imports and sets up every package that holds the test file."""
        run, folder = self.run, self.path.split("/")[:-1]
        for i in range(1, len(folder) + 1):
            path = "/".join([*folder[:i], "__init__.py"])
            if path in run.side.trees:
                yield run.module(path, run.world.title(path))

    def finish(self):
        """Teardown of all that was set up. It can reach an edit that the body avoids.

        An exception in one step does not keep the others from running. The first one counts.
        """
        failed = None
        for step in self.endings():
            try:
                yield from step
            except Raised as exc:
                failed = failed or exc
        if failed is not None:
            raise failed

    def later(self):
        """Would a failure at this point still run teardown code of the project?"""
        run = self.run
        if run.blind and run.memory is not None and run.memory.altered(run):
            return True  # another test would find what this one has not put back
        names = ("asyncTearDown", "tearDown") if self.testcase and self.ready else ()
        steps = [(self.owner, (name,)) for name in names]
        steps += [step.args for step in self.finalizers if type(step) is partial]
        for owner, options in steps:
            for name in options:
                raw = owner.ns.get(name) if type(owner) is Mod else self.run.find(self.owner, name)
                if type(raw[0] if type(raw) is tuple else raw) in (Func, Wrapper):
                    return True
        return any(type(step) is tuple for step in self.finalizers)

    def endings(self):
        run = self.run
        if self.testcase:
            for name in ("asyncTearDown", "tearDown") if self.ready else ():
                yield self.hook(self.owner, (name,))
            while run.cleanups:
                yield self.clean(*run.cleanups.pop())
        while self.lasting is not None and len(self.finalizers) > self.lasting:
            yield self.undo(self.finalizers.pop())
        waiting = [step for step in self.finalizers if type(step) is Gen]
        for gen in [g for g in run.suspended if not any(g is w for w in waiting)][::-1]:
            yield self.shut(gen)
        if run.memory is not None:
            run.marks = {(k, n): label for k, n, label in run.memory.changes(run)}
        while self.finalizers:
            yield self.undo(self.finalizers.pop())

    def shut(self, gen):
        self.run.close(gen, self.node)
        return
        yield

    def undo(self, step):
        if type(step) is Gen:
            state, _ = self.run.resume(step, self.node)
            if state != "return":
                raise Stop("fixture yielded twice")
        elif type(step) is tuple:
            yield from self.clean(*step)
        else:
            yield from step()

    def clean(self, fn, args, kw):
        out = yield from self.run.call(fn, args, kw, self.node, None)
        if type(out) is Gen and out.kind == "coroutine":
            yield from self.run.await_(out, self.node)

    @staticmethod
    def creates(p):
        return p.kind == "patcher" and not p.parts["rest"] and "new" not in p.parts["kw"]

    def hook(self, owner, names):
        """Call the first of these xunit-style hooks with the arguments that it accepts."""
        for name in names:
            if type(owner) is Mod:
                value = read(self.run, owner, name)
            else:
                found = self.run.find(self.owner, name)
                value = found[0] if found is not None else None
            if type(value) is Func or type(value) is Wrapper and value.kind != "fixture":
                break
            if self.run.wary and type(value) in (Unknown, Method, Inst, Klass):
                raise Stop("untracked runner hook")
        else:
            return
        fn = value
        while type(fn) is Wrapper and "fn" in fn.parts:
            fn = fn.parts["fn"]
        if type(value) is Wrapper and value.kind == "classmethod":
            target, bound = Method(fn, self.owner), 1
        elif type(owner) is Mod:
            target, bound = value, 0
        elif type(value) is Wrapper and value.kind == "staticmethod":
            target, bound = fn, 0
        else:
            target, bound = Method(value, self.instance), 1
        a = fn.node.args
        room = len(a.posonlyargs) + len(a.args) - bound - len(a.defaults)
        given = owner if name.endswith(("_module", "_class")) else NONE
        yield from self.clean(target, Args([given][: max(room, 0)]), {})


def shape(v):
    """Named and unnamed content of one object, without looking deeper."""
    t = type(v)
    if t in (Mod, Klass):
        return v.ns, ()
    if t is Frame:
        return v.names, ()
    if t is Inst:
        return v.fields, (v.data,)
    if t is Func:
        return v.fields, v.defaults.values()
    if t is Mock:
        return v.fields, ()
    if t is Seq:
        return {}, v.items
    if t is Map:
        return {}, [v.factory, *(x for pair in v.items.values() for x in pair)]
    if t is Wrapper:
        # A longer memo only saves calls. Its results are remembered one by one.
        hidden = "memo", "kept", "stale"
        return {}, contents({name: part for name, part in v.parts.items() if name not in hidden})
    if t is Method:
        return {}, (v.func, v.self)
    if t in (Native, Super):
        return {}, (v.self,)
    return {}, ()


def same(v):
    return (type(v.value), repr(v.value)) if type(v) is Const else id(v)


class Memory:
    """What exists when a test begins, object by object.

    The model starts every row from fresh modules and the runner does not. So a row that leaves
    one of these objects changed says nothing about the next one. An object of the loaded files
    has the same number in every run of one test file. All later ones share the number None.
    """

    def __init__(self, run):
        self.known = {}  # id -> [object, label, state, number]
        self.names = {}  # name -> (owner, value) for everything stored under it
        self.moved = set()  # iterators that the test advanced
        self.started = False
        self.extend(run)
        self.started = True
        self.replaced = {name: same(v) for name, v in run.overrides.items()}

    def begin(self, run, fixtures):
        """Look again. The wider scopes are ready and the test itself comes next."""
        self.names, self.moved = {}, set()
        for entry in list(self.known.values()):
            for v, label in self.look(entry):
                self.add(v, label)
        for name, value in fixtures.items():
            self.names.setdefault(name, []).append((None, value))
            self.add(value, name)
        self.extend(run)
        self.replaced = {name: same(v) for name, v in run.overrides.items()}

    def extend(self, run):
        """Take in the modules that were loaded since the last call."""
        for mod in list(run.modules.values()):
            self.add(mod, mod.path)

    def add(self, v, label):
        pending = [(v, label)]
        while pending:
            v, label = pending.pop()
            if v is None or id(v) in self.known or type(v) is Klass and v.node is None:
                continue
            entry = [v, label, None, None if self.started else len(self.known)]
            self.known[id(v)] = entry
            pending += self.look(entry)

    def look(self, entry):
        """Remember the present state of an object. Returns what it holds, with labels."""
        v, label = entry[:2]
        named, others = shape(v)
        entry[2] = self.state(v)
        out = []
        for name, x in named.items():
            self.names.setdefault(name, []).append((v, x))
            out.append((x, f"{label} {name}" if type(v) is Mod else label))
        out += [(x, label) for x in others]
        if type(v) is Func:
            for name, x in v.defaults.items():
                self.names.setdefault(name, []).append((v, x))
        if type(v) in (Func, Frame):
            if v.outer is not None and v.outer.kind != "module":
                out.append((v.outer, label))
        elif type(v) is Klass:
            out += [(c, label) for c in v.mro[1:] if type(c) is Klass]
        elif type(v) is Inst:
            out.append((v.cls, label))
        elif type(v) is Wrapper:
            out += [(x, label) for x in v.parts.get("memo", {}).values()]
        return out

    @staticmethod
    def state(v):
        if type(v) is Const:
            return None
        named, others = shape(v)
        names = {name: same(x) for name, x in named.items()}
        order = ()
        if type(v) is Map:
            names, others = {("item", k): same(x) for k, (_, x) in v.items.items()}, (v.factory,)
            order = tuple(v.items)
        elif type(v) is Wrapper:
            names = dict.fromkeys(v.parts.get("kept", ()), True)
            if v.kind == "singledispatch":
                names["register()"] = len(v.parts["table"])
        elif type(v) is Klass and v.meta.get("registered"):
            names["register()"] = True
        # Outside code does not rebind the names of a tracked module, class or function.
        loose = 0 if type(v) in (Mod, Klass, Func, Frame) else getattr(v, "open", 0)
        return names, [same(x) for x in others], (loose, order)

    def altered(self, run):
        """Does anything differ now, apart from the ordinary results that caches keep?"""
        return any(type(n) is not tuple or n[0] != "fill" for _, n, _ in self.changes(run))

    def keep(self, run, w, slot, out):
        """A cache keeps this result. It is special when something was changed at that time.

        An ordinary result is the same in every test. It only matters for a test that would get
        a special one, or whose call has an effect that the kept result leaves out.
        """
        kept = w.parts.setdefault("kept", {})
        kept["fill", slot] = True
        run.seen[id(out)] = out
        if self.altered(run):
            kept["memo", slot] = True
            run.consult(w, ("fill", slot))
            run.consult(w, ("fill", None))

    def forget(self, run, stale):
        """Other tests may have changed these places, so nothing is known about them."""
        for v, _, _, number in list(self.known.values()) if stale else ():
            if (number, None) in stale:
                if type(v) not in (Seq, Map) and (type(v) is not Inst or v.cls.style == "enum"):
                    raise Stop("state shared between tests")
                run.widen(v, 1)
            named = shape(v)[0]
            for name in [name for k, name in stale if k == number and name is not None]:
                if type(v) is Wrapper:
                    v.parts.setdefault("memo", {})[name[1]] = Unknown()
                    v.parts["stale"] = True
                elif name == "register()":
                    v.meta["registered"] = True
                elif type(v) is not Map:
                    named[name] = Unknown()
                elif name[1] in v.items:
                    v.items[name[1]] = v.items[name[1]][0], Unknown()
        for number, name in stale:
            if number == "outside":
                run.overrides[name] = Unknown()

    def changes(self, run, own=()):
        """(number, name, label) of all that differs now. The objects in `own` may differ."""
        for v, label, state, number in list(self.known.values()):
            if id(v) in self.moved:
                yield number, None, label
            now = self.state(v)
            if now == state or any(v is c for c in own):
                continue
            for name in sorted(state[0].keys() | now[0].keys(), key=repr):
                if state[0].get(name) != now[0].get(name):
                    # Nothing stands for a name that is gone or an item that may be there.
                    lost = name not in now[0] or type(v) is Map and name not in state[0]
                    yield number, None if lost else name, label
            if state[1:] != now[1:]:
                yield number, None, label
        now = {name: same(v) for name, v in run.overrides.items()}
        for name in sorted(self.replaced.keys() | now.keys()):
            if self.replaced.get(name) != now.get(name):
                yield "outside", name, name


@dataclass
class Trace:
    outcome: str
    reason: str = ""
    mark: object = None
    chain: list = field(default_factory=list)
    taken: list = field(default_factory=list)
    assumed: dict = field(default_factory=dict)
    guards: list = field(default_factory=list)
    initial: dict = field(default_factory=dict)
    rows: int = 1
    steps: int = 0
    active: dict = field(default_factory=dict)
    exposed: dict = field(default_factory=dict)
    lurking: dict = field(default_factory=dict)
    entered: list = field(default_factory=list)
    loaded: list = field(default_factory=list)
    state: object = None
    modeled: bool = False
    lenient: bool = False  # an uncaught exception is an accepted result of this test
    admitted: bool = False  # the runner had counted the rows and accepted this one
    ran: set = field(default_factory=set)
    passed: set = field(default_factory=set)
    memory: object = None
    left: object = None
    halted: bool = False  # it ends early and leaves something changed


def trace(world, path, qual, row=0, script=(), wary=False, blind=False, stale=()):
    """Follow one row under one branch script. All failures become a typed outcome."""
    run = Run(world, script, wary, blind)
    run.rows, run.lenient, run.admitted = 1, False, False
    delivery = Delivery(run, path, qual, row)
    delivery.stale = stale
    try:
        drive(delivery.execute())
        out = Trace("finished")
    except Reached as stop:
        out = Trace("reached", mark=stop.mark, chain=stop.chain)
    except Raised as exc:
        name = getattr(getattr(exc.value, "cls", None), "name", None) or "unknown"
        line = getattr(exc.node, "lineno", 0)
        out = Trace("raised", f"{name} at {exc.path}:{line}")
        out.modeled = exc.modeled
    except Stop as stop:
        out = Trace("stopped", str(stop))
    except RecursionError:
        out = Trace("stopped", "recursion limit")
    except (
        ArithmeticError,
        AssertionError,
        AttributeError,
        LookupError,
        TypeError,
        ValueError,
    ) as e:
        # A defect of the evaluator is never evidence. It is counted and shown separately.
        where = traceback.extract_tb(e.__traceback__)[-1]
        name = where.filename.rpartition("/")[2]
        out = Trace("stopped", f"internal {type(e).__name__} at {name}:{where.lineno}")
    try:
        for v, via in list(run.held.values()):
            run.reveal(v, via)
    except Reached as stop:
        out = Trace("reached", mark=stop.mark, chain=stop.chain)
    except Stop as stop:
        out = Trace("stopped", str(stop))
    out.taken, out.assumed, out.guards = run.taken, run.assumed, run.guards
    out.initial, out.rows, out.steps = run.initial, run.rows, run.steps
    out.lenient, out.admitted = run.lenient, run.admitted
    out.active, out.exposed, out.lurking = run.active, run.exposed, run.lurking
    out.entered, out.loaded = list(run.entered), list(run.modules)
    out.imported = run.imported
    out.state = run.holding
    out.ran, out.passed = run.ran, run.passed
    out.memory, out.bodies = run.memory, set(run.entered.values())
    out.wide, out.marks = run.wide, run.marks
    if out.outcome == "stopped" and run.blind and run.memory is not None:
        out.halted = run.memory.altered(run)
    out.left = next(iter(run.marks.values()), None)
    out.target, out.owner = delivery.node, delivery.owner
    out.path, out.spaces = path, run.modules
    out.reads, out.glances, out.seen = run.reads, run.glances, run.seen
    out.sources, out.qual = delivery.sources, qual
    out.classes = list(delivery.classes(run.modules[path])) if out.memory is not None else []
    out.given = [*delivery.params.values(), *delivery.routed.values()]
    return out


def explore(world, path, qual, row, budget=None):
    """All branch scripts of one row, or the first script that rules out a proof.

    A script that ends in an uncaught exception would fail the test. It is set aside under
    the recorded baseline assumption, and only when another script arrives.
    """
    pending, done, failed = [()], {}, None
    budget = budget if budget is not None else [LIMITS["total"]]
    while pending:
        if len(done) + len(pending) > LIMITS["paths"]:
            return done, "branch limit"
        script = pending.pop()
        if budget[0] <= 0:
            return done, "definition step limit"
        out = trace(world, path, qual, row, script)
        budget[0] -= out.steps
        done[script] = out
        if out.outcome in ("finished", "stopped") or out.outcome == "raised" and out.lenient:
            return done, out.reason or out.outcome
        if out.outcome == "raised":
            failed = failed or out.reason
        picks = [p for p, _ in out.taken]
        for i in range(len(script), len(picks)):
            pending.append((*picks[:i], 1))
    if not any(t.outcome == "reached" for t in done.values()):
        return done, failed
    return done, None


def admitted(world, path, qual, row, scripts):
    """Why the runner refuses a test whose arrival came before its rows and marks were known."""
    for script, early in scripts.items():
        if early.outcome == "reached" and not early.admitted:
            out = trace(world, path, qual, row, script, blind=True)
            if not out.admitted:
                return out.reason or "collection does not finish"
            early.rows = out.rows
    return None


def arrivals(scripts):
    return {k: t.mark.hunk if t.outcome == "reached" else t.outcome for k, t in scripts.items()}


def prove(worlds, path, qual):
    """Return (proof, reason). A proof carries the row and every script on both sides."""
    base, head = worlds
    reason, row, total, budget = "no arrival", 0, 1, [LIMITS["total"]]
    while row < min(total, LIMITS["rows"]):
        left, failed = explore(base, path, qual, row, budget)
        total = max(total, *(t.rows for t in left.values()))
        if failed is None:
            right, failed = explore(head, path, qual, row, budget)
            if failed is None:
                if arrivals(left) == arrivals(right):
                    sides = (base, left), (head, right)
                    refusals = [admitted(w, path, qual, row, side) for w, side in sides]
                    if refusals == [None, None]:
                        return dict(row=row, base=left, head=right), None
                    failed = refusals[0] or refusals[1]
                else:
                    failed = "revisions reach different edits"
        reason = failed
        if budget[0] <= 0:
            return None, "definition step limit"
        row += 1
    return None, reason


def worlds(base, head):
    """Both prepared revisions. An unparsable snapshot stops every proof of its change."""
    try:
        left, right = align(base, head)
    except (SyntaxError, ValueError, RecursionError) as e:
        raise Stop(f"source does not parse: {type(e).__name__}") from None
    return World(left), World(right)


__all__ = ["Trace", "arrivals", "explore", "prove", "trace", "worlds", "ast", "library"]
