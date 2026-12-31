"""What a test can write, judged by the names in its reach alone. Section 6 of
datasets/cross-file-state-v1/CONTRACT.md."""

import ast
import logging
import posixpath
import re
import unittest

from scripts import avoid_check_share as share
from scripts.avoid_check_diff import FUNCTIONS
from scripts.avoid_check_digest import LOADS, PURE
from scripts.avoid_check_foreign import foreign, holders, labels
from scripts.avoid_check_names import CLASS_METHODS, CLASS_PARAMETERS, READS, Reader, uses_of
from scripts.avoid_check_object import FIXED, REGISTRY
from scripts.avoid_check_reach import Reach
from scripts.avoid_check_settings import below, home
from scripts.avoid_check_state import KEEPERS
from scripts.avoid_check_tests import CALM_FIXTURES, simple_condition
from scripts.avoid_check_values import (
    Bound,
    Class,
    Descriptor,
    Function,
    Group,
    Instance,
    Listing,
    Module,
    Native,
    Outer,
    Stop,
    Table,
    Thing,
    Unknown,
    contents,
    plain,
)
from scripts.avoid_check_world import holds_tests

# Sections 9 and 14: every spelling that reaches code or state in a way that is not followed here.
STOPS = set(
    """Thread Timer start_new_thread start_new ThreadPoolExecutor ProcessPoolExecutor ThreadPool
    ThreadingHTTPServer Process Popen fork forkserver spawn call_soon call_soon_threadsafe
    call_later call_at run_in_executor to_thread add_signal_handler create_task ensure_future
    run_forever settrace setprofile addaudithook setitimer reload meta_path path_hooks
    syspath_prepend mocker class_mocker module_mocker session_mocker package_mocker
    pytester testdir pluginmanager pytestconfig getfixturevalue
    __import__ import_module resolve_name getmodule run_module run_path exec_module load_module
    find_spec spec_from_file_location module_from_spec iter_modules walk_packages entry_points
    _getframe currentframe f_globals f_locals f_back f_builtins get_objects get_referrers
    __globals__ __builtins__ __code__ __closure__ __defaults__ __kwdefaults__ __subclasses__
    __getattribute__ __setattr__ __delattr__ __dict__ __class__ __bases__ __mro__ __wrapped__
    __setitem__ __delitem__ __self__ __func__ __setstate__ __reduce__ __reduce_ex__
    getmembers getmembers_static getattr_static attrgetter methodcaller setitem delitem
    globals vars locals setLoggerClass setLogRecordFactory captureWarnings addHandler addFilter
    removeHandler removeFilter register_at_fork stopall breakpoint dictConfig fileConfig
    get_type_hints get_annotations TestLoader defaultTestLoader finalize""".split()
)
SYSTEM = set(
    """timeit runpy doctest cProfile profile pdb bdb code codeop trace multiprocessing concurrent
    signal sched gc ctypes pickle cloudpickle dill jsonpickle shelve marshal copyreg threading
    _thread _pytest nose pkgutil importlib operator""".split()
)
QUIET = {"importlib.metadata", "threading.Lock", "threading.RLock"}
CODE = {"exec", "eval", "compile", "builtins", "input"}
TABLES = set(
    "path modules meta_path path_hooks path_importer_cache stdin stdout stderr excepthook "
    "displayhook unraisablehook".split()
)
STREAMS = {"stdout", "stderr"}
RUNS = {"pytest", "unittest", "nose", "doctest"}  # their `main` starts another run
HOOKED = ("test_", "setup_", "setUp", "teardown_", "tearDown", "pytest")
PATCHERS = {"setitem", "delitem"}  # also methods of the fixture `monkeypatch`
PLAIN_REQUEST = {"param", "addfinalizer"}
BUILT_IN = CALM_FIXTURES | {"request", "monkeypatch"}


class Flow(Reader):
    """How code uses a name. A local alias of it can change it in more ways than by a call."""

    def __init__(self, world, node):
        self.stored = {}
        for n in ast.walk(node) if not isinstance(node, list) else ():
            if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name):
                self.stored[n.target.id] = "change"
            elif isinstance(n, (ast.Attribute, ast.Subscript)) and not isinstance(n.ctx, ast.Load):
                if isinstance(n.value, ast.Name):
                    self.stored.setdefault(n.value.id, "leak")
        super().__init__(world, node)

    def flow(self, n):
        above = self.parents.get(n)
        if isinstance(above, ast.Match) and above.subject is n:
            return "leak"  # a pattern can bind the object
        call = self.parents.get(above) if isinstance(above, ast.keyword) else above
        if isinstance(call, ast.Call) and call.func is not n:
            word = getattr(call.func, "attr", getattr(call.func, "id", ""))
            first = n in call.args[:1] or getattr(above, "arg", None) == "target"
            if word in ("getattr", "setattr", "object", "patch") and not first:
                return "leak"  # a default or a new value comes out again
        return super().flow(n)

    def argument(self, call):
        """`dict(a=x)`, `max(x, y)` and `next(i, x)` give the argument itself back."""
        found = super().argument(call)
        name = getattr(call.func, "id", None)
        if found != "inner" or name in ("map", "filter", "zip", "enumerate"):
            return found
        return "leak" if call.keywords or len(call.args) > 1 else found

    def alias(self, target):
        found = super().alias(target)
        name = getattr(target, "id", None)
        return self.stored[name] if name in self.stored and found != "leak" else found


def prepare(world):
    """This world belongs to the cross-file checker alone. It reads aliases more strictly."""

    def uses(node):
        if node not in world.usage:
            world.usage[node] = Flow(world, node).found
        return world.usage[node]

    world.uses, world.homes, world.requested = uses, None, None
    world.preload, world.late, world.watched, world.plan = (), {}, frozenset(), 0
    return world


class Names(Reach):
    """The closure by names. `re.compile` is not the built-in function."""

    def __init__(self, *args, **named):
        super().__init__(*args, **named)
        self.within = {}  # function -> module

    def add_class(self, cls):
        """Another test can get the class or an object of it, and call every member."""
        super().add_class(cls)
        for c in cls.order:
            if isinstance(c, Class) and c not in self.whole:
                self.entire(c)
                for d in c.node.decorator_list if c.node is not None else ():
                    self.decorator(d)
                for s in c.node.body if c.node is not None else ():
                    if isinstance(s, (ast.Assign, ast.AnnAssign)) and s.value is not None:
                        self.statement(s.value, c)

    def statement(self, value, c):
        """A class keeps what its statements name, such as the factory of a field."""
        self.note(value, c.module)
        for n in ast.walk(value):
            if isinstance(n, ast.Lambda):
                self.code(n, c.module, None)

    def module_name(self, module, name):
        super().module_name(module, name)
        if name not in module.names and "__getattr__" in module.names:
            self.add(module.names["__getattr__"])

    def read(self, node, module, outer):
        self.now = self.within[node] = node, module
        for d in getattr(node, "decorator_list", ()):
            self.decorator(d)
        super().read(node, module, outer)

    def decorator(self, d):
        """A decorator already ran. Its words tell whether it is a patch."""
        words = (getattr(n, "id", getattr(n, "attr", None)) for n in ast.walk(d))
        self.used |= dict.fromkeys(w for w in words if isinstance(w, str))

    def dynamic(self, label, digest):
        if "compile" in digest.dynamics and "compile" not in digest.names and self.patterns():
            digest = Copied(digest)
        super().dynamic(label, digest)

    def patterns(self):
        node, module = self.now
        trees = node if isinstance(node, list) else [node]
        found = [n for t in trees for n in ast.walk(t) if getattr(n, "attr", "") == "compile"]
        owners = [module.names.get(getattr(n.value, "id", "")) for n in found]
        return all(isinstance(v, Outer) and v.name in ("re", "regex") for v in owners)


class Copied:
    def __init__(self, digest):
        self.dynamics = {k: v for k, v in digest.dynamics.items() if k != "compile"}


class Summary:
    """Everything that the code in reach of one test could write, without its machine."""

    def __init__(self, m, left, found):
        self.left, self.needs = left, dict(m.distributions)
        self.problem = found.unknown
        self.stores = dict(found.stores)
        self.stops = self.stopping(m, found)
        patchers = [v for v in found.things if isinstance(v, Native) and v.kind == "patcher"]
        self.patched = share.patches(found) or bool(patchers)
        self.texts = patch_names(found) if self.patched else set()
        if self.texts is None:
            self.texts = share.replaced(m, found)
        for text in (x for v in patchers for x in v.data.values() if isinstance(x, str)):
            self.texts |= set(re.findall(r"\w+", text))
        self.late, self.paths = list(late_names(m)), dict(m.paths)
        self.mentions = {**m.reads, **m.mentions}
        for v in found.things:
            if isinstance(v, (Listing, Table, Group)):
                self.mentions["items", v.site, v.kind] = None
        self.started = {p for p, name in m.paths.items() if name in m.late_modules}
        known = list(labels(m, found.things))
        given = [(name, v) for name, v in known if name in found.uses.leaks and bears(v)]
        self.passed = [(name, *identity(m, v)) for name, v in given]
        self.wide = set()
        for n, _ in found.codes:
            made = Fresh(m, found.within[n][1])
            self.wide |= set(wide_stores(m.world, n, made))
        self.odd = import_texts(m, found, self.paths.keys() - self.started)
        logs = "getLogger" in found.used or any(
            isinstance(v, Native) and v.kind == "logger" for v in found.things
        )
        methods = {n for n in dir(logging.Logger) if callable(getattr(logging.Logger, n))}
        if logs and self.wide & methods:
            self.odd = f"replaces {min(self.wide & methods)} of a logger"
        self.shown = None  # what can run although no path of the test shows it
        self.held = shared_rows(found.things)
        leaves = {posixpath.basename(p)[:-3] for p in m.world.trees if is_collected(p)}
        used = found.used.keys() | self.texts
        paths = {str(what[1]).partition("::")[0] for _, *what in self.passed}
        nodes = {v.node: v.path for v in m.modules.values()}
        paths |= {nodes.get(what[1], "") for _, *what in self.passed}
        self.tests = bool(leaves & used) or any(map(is_collected, paths))
        self.items = []  # (name, sites) of every container that a patch changes
        for n in item_patches(found) if self.patched else ():
            name = getattr(n, "id", getattr(n, "attr", None))
            same = [v for word, v in known if word == name]
            hit = [(v.site, v.kind) for v in same if isinstance(v, (Listing, Table, Group))]
            self.items.append((name, hit if hit and len(hit) == len(same) else None))
        for v in [x for patch in patchers for x in patch.data.values()]:
            if isinstance(v, (Listing, Table, Group)):
                self.items.append(("a patched container", [(v.site, v.kind)]))
        uses = found.uses
        self.words = {str(p[2]) for p in left.places} | {name for _, name in found.scopes}
        for table in (uses.changed, uses.member, uses.leaks, uses.inner, found.stores):
            self.words |= table.keys()
        self.words |= self.texts

    def stopping(self, m, found):
        methods = [v for v in found.things if isinstance(v, Bound)]
        names = {str(v.name).rpartition(".")[2] for v in methods}
        odd = {f"a stored {n}" for n in names - READS - PURE}
        outer = [v.name for v in found.things if isinstance(v, (Outer, Bound))]
        plain_modules = {"importlib", "operator", "threading"}
        odd |= set(system_names(outer)) - plain_modules
        return sorted(odd | bad_words(m.world, [n for n, _ in found.codes]))


PATCH_CALLS = {"setattr", "delattr", "setitem", "delitem"}
PATCH_TOOLS = PATCH_CALLS | {"setenv", "delenv", "context", "chdir", "object", "dict", "multiple"}


def patch_names(found):
    """Names that patches can replace, or None when a patch has another form than usual."""
    names = set()
    trees = [t for node, _ in found.codes for t in (node if isinstance(node, list) else [node])]
    trees += [d for c in found.classes if c.node is not None for d in c.node.decorator_list]
    parents = {c: n for t in trees for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
    for n in (n for t in trees for n in ast.walk(t)):
        above = parents.get(n)
        called = isinstance(above, ast.Call) and above.func is n
        if isinstance(n, ast.Constant) and n.value in PATCH_CALLS | {"patch"}:
            return None
        if isinstance(n, ast.Attribute) and n.attr in PATCH_CALLS and not called:
            return None
        word = getattr(n, "attr", getattr(n, "id", None))
        if word == "patch" and not called:
            tool = isinstance(above, ast.Attribute) and above.attr in PATCH_TOOLS
            use = parents.get(above)
            if not tool or not isinstance(use, ast.Call) or use.func is not above:
                return None
        if not isinstance(n, ast.Call):
            continue
        word = getattr(n.func, "attr", getattr(n.func, "id", ""))
        owner = getattr(n.func, "value", None)
        by_patch = getattr(owner, "attr", getattr(owner, "id", "")) == "patch"
        if any(w.arg is None for w in n.keywords) or any(
            isinstance(a, ast.Starred) for a in n.args
        ):
            if word in PATCH_CALLS | {"patch"} or by_patch:
                return None
        if word in ("setenv", "delenv"):
            names |= {"environ", "getenv"}
        elif word == "patch" or word in ("setattr", "delattr") or by_patch:
            given = {w.arg: w.value for w in n.keywords}
            first = n.args[0] if n.args else given.get("target")
            second = n.args[1] if n.args[1:] else given.get("name", given.get("attribute"))
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                names |= set(re.findall(r"\w+", first.value))
            elif word != "dict" and word != "multiple":
                if not isinstance(second, ast.Constant) or not isinstance(second.value, str):
                    return None
                names |= set(re.findall(r"\w+", second.value))
            if word == "multiple":
                names |= given.keys()
            if word == "dict":
                names |= (
                    {getattr(x, "id", getattr(x, "attr", "")) for x in ast.walk(first)}
                    if first
                    else set()
                )
    return names


def import_texts(m, found, loaded):
    """A text of a patch or of `importorskip` that can import something new, and similar traps."""
    if "runtime_checkable" in found.used:
        return "uses runtime_checkable"
    trees = [t for node, _ in found.codes for t in (node if isinstance(node, list) else [node])]
    trees += [d for c in found.classes if c.node is not None for d in c.node.decorator_list]
    for n in (n for t in trees for n in ast.walk(t)):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            if any(a.name == "patch" and a.asname not in (None, "patch") for a in n.names):
                return "gives a patch another name"
        if not isinstance(n, ast.Call):
            continue
        word = getattr(n.func, "attr", getattr(n.func, "id", ""))
        specs = {"autospec", "spec", "spec_set"} & {w.arg for w in n.keywords}
        if specs or word == "create_autospec":
            return f"reads every property of an object: {min(specs, default=word)}"
        first = [*n.args, *(w.value for w in n.keywords if w.arg in ("target", "modname"))][:1]
        if word == "importorskip" or word == "patch" and first:
            sure = True  # only a text makes sense here
        elif word in ("setattr", "delattr") and isinstance(n.func, ast.Attribute):
            name = n.args[1].value if n.args[1:] and isinstance(n.args[1], ast.Constant) else None
            if getattr(n.args[0] if n.args else None, "id", "") == "sys" and name in TABLES:
                return f"patches sys.{name}"
            sure = len(n.args) < (3 if word == "setattr" else 2)
            if not sure and not isinstance(n.args[0], ast.Constant):
                continue  # the object itself
        elif word in ("dict", "multiple") and getattr(n.func, "value", None) is not None:
            owner = n.func.value
            if getattr(owner, "attr", getattr(owner, "id", "")) != "patch":
                continue
            sure = False
        else:
            continue
        text = first[0].value if first and isinstance(first[0], ast.Constant) else None
        if isinstance(text, str):
            if new := unloaded(m.world, text, loaded):
                return f"imports {new} by a text"
        elif sure or first and not an_object(m, first[0]):
            return f"gives {word} no literal text"
    for v in found.things:
        if isinstance(v, Outer) and str(v.name).startswith("unittest.mock.patch"):
            names = {k for x in m.modules.values() for k, y in x.names.items() if y is v}
            if names - {"patch"}:
                return "gives a patch another name"
    for v in found.things:
        for text in v.data.values() if isinstance(v, Native) and v.kind == "patcher" else ():
            if isinstance(text, str) and (new := unloaded(m.world, text, loaded)):
                return f"imports {new} by a text"
    return None


def an_object(m, n):
    """The expression is certainly no text: an object of a module that everybody knows."""
    root = n
    while isinstance(root, ast.Attribute):
        root = root.value
    if not isinstance(root, ast.Name):
        return False
    values = [x.names[root.id] for x in m.modules.values() if root.id in x.names]
    if not values or not isinstance(n, ast.Attribute):
        return bool(values) and all(isinstance(v, (Table, Module, Class)) for v in values)
    if all(isinstance(v, Outer) for v in values):
        return True
    if not isinstance(n.value, ast.Name) or not all(isinstance(v, Module) for v in values):
        return False
    return all(isinstance(v.names.get(n.attr), (Table, Module, Class)) for v in values)


def unloaded(world, text, loaded):
    """A captured module on the way of a dotted text that is not there yet, or a system table."""
    parts = text.replace(":", ".").split(".")
    if parts[0] == "builtins" or parts[0] == "sys" and TABLES & set(parts):
        return text
    for k in range(1, len(parts) + 1):
        inner = "/".join(parts[:k])
        for path in world.trees:
            if f"/{path}".endswith((f"/{inner}.py", f"/{inner}/__init__.py")):
                if path not in loaded:
                    return path
    return None


def is_collected(path):
    name = posixpath.basename(path)
    return path.endswith(".py") and (name == "conftest.py" or holds_tests(name))


def shared_rows(things):
    """Containers inside of the rows of marks and fixtures. Every row gets the same object."""
    marks = [v for v in things if isinstance(v, Native) and v.kind in ("mark", "fixture")]
    stack, seen = [x for v in marks for x in contents(v)], {}
    found = set()
    while stack:
        x = stack.pop()
        if plain(x) or id(x) in seen or isinstance(x, (Class, Function, Module)):
            continue
        seen[id(x)] = x
        if isinstance(x, (Listing, Table, Group)):
            found.add(("items", x.site, x.kind))
        stack += contents(x)
    return found


class Fresh:
    """Tells which local names only mean new objects of ordinary captured classes."""

    def __init__(self, m, module):
        self.m, self.module, self.known = m, module, {}

    def made(self, call, local, within=None):
        """`Box()`, `lib.Box()` or `cls()`."""
        if not isinstance(call, ast.Call):
            return False
        f, names = call.func, self.module.names
        if within is not None and self.of_class(within, f):
            home = methods(self.m.world)[within]
            classes = [
                c
                for c in self.m.classes.values()
                if home in [x.node for x in c.order if isinstance(x, Class)]
            ]
            return bool(classes) and all(map(self.ordinary, classes))
        owner = getattr(f, "value", None)
        if isinstance(f, ast.Attribute) and isinstance(owner, ast.Name) and owner.id not in local:
            holder = names.get(owner.id)
            cls = holder.names.get(f.attr) if isinstance(holder, Module) else None
        else:
            cls = names.get(f.id) if isinstance(f, ast.Name) and f.id not in local else None
        return isinstance(cls, Class) and self.ordinary(cls)

    def ordinary(self, cls):
        """A call of the class always makes a new object."""
        if cls.meta is not None:
            return False
        if any(isinstance(c, Outer) and c.name != "builtins.object" for c in cls.order):
            return False
        return not any(isinstance(c, Class) and "__new__" in c.names for c in cls.order)

    def of_class(self, node, f):
        """The first parameter of a class method that is never bound again."""
        first = [x.arg for x in [*node.args.posonlyargs, *node.args.args][:1]]
        words = {getattr(d, "id", None) for d in node.decorator_list}
        if methods(self.m.world).get(node) is None or words != {"classmethod"}:
            return False
        bound = {x.id for x in ast.walk(node) if isinstance(x, ast.Name) and stores(x)}
        return isinstance(f, ast.Name) and [f.id] == first and f.id not in bound

    def local(self, name, node):
        """Every value of the name in this function is new."""
        if (name, node) not in self.known:
            self.known[name, node] = False  # for a name that leads to itself
            self.known[name, node] = self.settle(name, node)
        return self.known[name, node]

    def settle(self, name, node):
        a, info = node.args, self.m.world.info(node)
        if name not in info.local or name in info.shared | info.outer:
            return False
        parents = {c: n for n in ast.walk(node) for c in ast.iter_child_nodes(n)}
        uses = [n for n in ast.walk(node) if isinstance(n, ast.Name) and n.id == name]
        for n in (n for n in uses if stores(n)):
            above = parents[n]
            if isinstance(above, ast.AnnAssign) and above.value is None:
                return False
            if not isinstance(above, (ast.Assign, ast.AnnAssign)):
                return False
            if (
                n is not above.target
                if isinstance(above, ast.AnnAssign)
                else n not in above.targets
            ):
                return False
            if not self.made(
                above.value, info.local, node if isinstance(node, FUNCTIONS) else None
            ):
                return False
        for n in ast.walk(node):
            # Another function, a pattern or an import can bind the name as well.
            other = [getattr(n, "name", None), getattr(n, "asname", None), getattr(n, "rest", None)]
            if n is not node and name in other:
                return False
            if isinstance(n, (*FUNCTIONS, ast.Lambda)) and n is not node:
                if name in {x.arg for x in ast.walk(n.args) if isinstance(x, ast.arg)}:
                    return False
                if isinstance(n, FUNCTIONS) and name in self.m.world.info(n).outer:
                    return False
        words = {x.arg for x in ast.walk(a) if isinstance(x, ast.arg)}
        if name not in words:
            return any(map(stores, uses))
        return self.fixture(name, node)

    def fixture(self, name, node):
        """The parameter is a fixture, and each fixture of this name returns a new object."""
        if a_default(name, node) or homes_of(self.m.world, node) or not isinstance(node, FUNCTIONS):
            return False
        value = self.module.names.get(node.name)
        if not node.name.startswith("test") and getattr(value, "kind", "") != "fixture":
            return False
        roots = set()
        for d in node.decorator_list:
            while isinstance(d, (ast.Call, ast.Attribute)):
                d = d.func if isinstance(d, ast.Call) else d.value
            roots.add(getattr(d, "id", None))
        if roots - {"patch", "mock", "pytest"} or "pytestmark" in self.module.names:
            return False
        texts = [n.value for d in node.decorator_list for n in ast.walk(d) if hasattr(n, "value")]
        if any(isinstance(t, str) and re.search(rf"\b{name}\b", t) for t in texts):
            return False  # a row gives the value
        found = [
            v
            for x in self.m.modules.values()
            for space in [x.names, *(c.names for c in x.names.values() if isinstance(c, Class))]
            for key, v in space.items()
            if isinstance(v, Native) and v.kind == "fixture" and (v.data["name"] or key) == name
        ]
        return bool(found) and all(self.gives(v.data["function"]) for v in found)

    def gives(self, function):
        if not isinstance(function, Function) or not isinstance(function.node, ast.FunctionDef):
            return False
        node, other = function.node, Fresh(self.m, function.module)
        values = [n.value for n in ast.walk(node) if isinstance(n, (ast.Return, ast.Yield))]
        if any(isinstance(n, ast.YieldFrom) for n in ast.walk(node)) or not values:
            return False
        local = self.m.world.info(node).local
        return all(
            other.made(v, local) or isinstance(v, ast.Name) and other.local(v.id, node)
            for v in values
        )


def a_default(name, node):
    a = node.args
    args = [*a.posonlyargs, *a.args]
    with_default = args[len(args) - len(a.defaults) :]
    with_default += [x for x, d in zip(a.kwonlyargs, a.kw_defaults, strict=True) if d is not None]
    return name in {x.arg for x in with_default}


def homes_of(world, node):
    """The class around a function when a mark on it could supply a parameter."""
    home = methods(world).get(node)
    if home is None:
        return False
    marked = any(getattr(t, "id", "") == "pytestmark" for t in ast.walk(home))
    return marked or bool(home.decorator_list)


def bears(v):
    """The value can lead to captured code."""
    stack, seen = [v], {}
    while stack:
        x = stack.pop()
        if isinstance(x, (Module, Class, Function, Instance)):
            return True
        if isinstance(x, Unknown) and x.wild > 1:
            return True
        if not plain(x) and id(x) not in seen:
            seen[id(x)] = x
            stack += contents(x)
    return False


def methods(world):
    """Functions that stand in the body of an ordinary class, with the class."""
    if world.homes is None:
        world.homes = {}
        for tree in world.trees.values():
            for c in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
                world.homes |= {s: c for s in c.body if isinstance(s, FUNCTIONS)}
    return world.homes


def wide_stores(world, node, made):
    """Attributes that code sets on something else than the own instance of a method."""
    homes, stack = methods(world), [(node, None, ())]
    while stack:
        n, own, around = stack.pop()
        if isinstance(n, list):
            stack += [(x, own, around) for x in n]
            continue
        if isinstance(n, FUNCTIONS):
            first = [a.arg for a in [*n.args.posonlyargs, *n.args.args][:1]]
            stored = {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and stores(x)}
            home, good = homes.get(n), False
            if home is not None and first and first[0] not in stored | CLASS_PARAMETERS:
                bases = {getattr(b, "id", getattr(b, "attr", "")) for b in home.bases}
                words = {getattr(d, "id", getattr(d, "attr", "")) for d in n.decorator_list}
                good = n.name not in CLASS_METHODS and not words & {"classmethod", "staticmethod"}
                good = good and not any("type" in b.lower() or "meta" in b.lower() for b in bases)
            own = first[0] if good else own if first != [own] else None
            around = (n, *around)
        if isinstance(n, ast.Attribute) and stores(n):
            name = getattr(n.value, "id", None)
            if name is None or name != own and not any(made.local(name, f) for f in around[:1]):
                yield n.attr
        if isinstance(n, ast.Call) and len(n.args) > 1 and isinstance(n.func, ast.Name):
            name = getattr(n.args[1], "value", None)
            if n.func.id in ("setattr", "delattr") and isinstance(name, str):
                yield name
        stack += [(c, own, around) for c in ast.iter_child_nodes(n)]


def stores(n):
    return not isinstance(n.ctx, ast.Load)


def identity(m, v):
    """What a passed object is, as K spells its places."""
    if isinstance(v, Module):
        return "var", v.node
    if isinstance(v, (Class, Function, Instance)):
        return "attr", m.holder_name(v)
    return "", None


def late_names(m):
    """The import of a module binds its name in the package above."""
    for name in m.late_modules:
        above, _, leaf = name.rpartition(".")
        if above in m.modules:
            yield "var", m.modules[above].node, leaf


def system_names(names):
    """Modules whose functions run code or keep it for later. Tools of `operator` are plain."""
    for name in names:
        top = str(name).partition(".")[0]
        if top in SYSTEM and not any(f"{name}.".startswith(f"{q}.") for q in QUIET):
            if top != "operator" or str(name).rpartition(".")[2] in STOPS:
                yield name


def bad_words(world, nodes):
    """Spellings of these functions and statements that the checker does not judge."""
    found = set()
    for node in nodes:
        digest = world.digest(node)
        words = digest.names.keys() | digest.attrs.keys()
        found |= CODE & digest.names.keys() | {f"sys.{a}" for a in system_tables(node)}
        hits = STOPS & words
        if hits:
            found |= hits - understood(node, hits)
        found |= set(runner_words(node)) | set(odd_forms(node))
        for n in digest.imports:
            whole = [f"{n.module}.{a.name}" if hasattr(n, "module") else a.name for a in n.names]
            found |= set(system_names(whole)) - {"importlib", "operator", "threading"}
    return found


def opening_words(world, tree):
    """The same for the statements of a module that run while it is imported."""
    body = [s for s in tree.body if not main_guard(s)]
    stack, found = list(body), set()
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stack += [*n.decorator_list, *n.args.defaults, *filter(None, n.args.kw_defaults)]
            continue
        if isinstance(n, ast.Lambda):
            continue
        word = getattr(n, "id", getattr(n, "attr", None))
        if word in CODE and isinstance(n, ast.Name) or word in STOPS - {"__dict__", "__class__"}:
            found.add(word)
        if isinstance(n, ast.Attribute) and getattr(n.value, "id", "") == "sys":
            found |= {f"sys.{n.attr}"} if n.attr in TABLES else set()
        if isinstance(n, ast.ImportFrom) and n.module == "sys":
            found |= {f"sys.{a.name}" for a in n.names if a.name in TABLES}
        if isinstance(n, ast.Attribute) and n.attr in ("main", "console_main"):
            found |= {"main"} if getattr(n.value, "id", "") in RUNS else set()
        stack += ast.iter_child_nodes(n)
    return found


def main_guard(s):
    """`if __name__ == "__main__"` never runs in a test run."""
    if not isinstance(s, ast.If) or s.orelse or not isinstance(s.test, ast.Compare):
        return False
    t = s.test
    sides = [t.left, *t.comparators]
    names = {getattr(x, "id", getattr(x, "value", None)) for x in sides}
    return len(sides) == 2 and isinstance(t.ops[0], ast.Eq) and names == {"__name__", "__main__"}


def odd_forms(node):
    """Targets of a comprehension that are no plain names, and a mock around captured code."""
    trees = node if isinstance(node, list) else [node]
    for n in (n for t in trees for n in ast.walk(t)):
        if isinstance(n, ast.comprehension):
            if any(isinstance(x, (ast.Attribute, ast.Subscript)) for x in ast.walk(n.target)):
                yield "a comprehension that stores"
        if isinstance(n, ast.keyword) and n.arg == "wraps":
            yield "wraps"
        if isinstance(n, ast.keyword) and n.arg == "eval_str":
            if not isinstance(n.value, ast.Constant) or n.value.value is not False:
                yield "eval_str"
        if isinstance(n, ast.Attribute) and n.attr == "resources":
            if getattr(n.value, "id", "") == "importlib":
                yield "importlib.resources"


def understood(node, words):
    """Words that only stand in a harmless place."""
    seen, trees = {w: True for w in words}, node if isinstance(node, list) else [node]
    parents = {c: n for t in trees for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
    for n in (n for t in trees for n in ast.walk(t)):
        word = n.attr if isinstance(n, ast.Attribute) else getattr(n, "id", None)
        if word not in seen:
            continue
        owner = getattr(getattr(n, "value", None), "id", "")
        above = parents.get(n)
        good = word in PATCHERS and owner in ("monkeypatch", "mp", "m")
        good = good or word == "__class__" and getattr(above, "attr", "") == "__name__"
        if word == "__setattr__" and owner == "object" and isinstance(above, ast.Call):
            # What a frozen class does with its own new object.
            first = above.args[0] if above.args else None
            good = getattr(first, "id", "") == "self" and len(above.args) == 3
            good = good and isinstance(above.args[1], ast.Constant)
        seen[word] = seen[word] and good
    return {w for w, good in seen.items() if good}


def runner_words(node):
    """Ways to the runner: another run, or the request beyond its parameter."""
    trees = node if isinstance(node, list) else [node]
    loads, plain_loads = 0, 0
    given = False
    for n in (n for t in trees for n in ast.walk(t)):
        if isinstance(n, ast.arg):
            given = given or n.arg == "request"
            if n.arg in STOPS | {"session", "config"} and n.arg not in PATCHERS:
                yield n.arg
        if isinstance(n, ast.Attribute):
            owner = getattr(n.value, "id", "")
            if n.attr in ("main", "console_main") and owner in RUNS:
                yield f"{owner}.main"
            plain_loads += owner == "request" and n.attr in PLAIN_REQUEST
        elif isinstance(n, ast.Name) and n.id == "request" and isinstance(n.ctx, ast.Load):
            loads += 1
        elif isinstance(n, ast.ImportFrom) and n.module in RUNS:
            yield from (f"{n.module}.main" for a in n.names if a.name in ("main", "console_main"))
    if given and loads > plain_loads:
        yield "request"


def system_tables(node):
    """Objects of `sys` that belong to the whole process. Output streams may be read."""
    trees = node if isinstance(node, list) else [node]
    for n in (n for t in trees for n in ast.walk(t)):
        if isinstance(n, ast.Attribute) and n.attr in TABLES:
            if stores(n) or getattr(n.value, "id", "") == "sys" and n.attr not in STREAMS:
                yield n.attr
        elif isinstance(n, ast.ImportFrom) and n.module == "sys":
            yield from sorted({a.name for a in n.names} & TABLES)


def summarize(m, test):
    """The rules of `avoid_check_share.enclose` on one path, with a stricter end."""
    m.loose = True
    runner = share.Runner(m, test)
    m.drive(runner.load())
    if test.endswith(".*"):
        roots = share.members(runner.module, test.partition("::")[2])
    else:
        roots = m.drive(runner.roots())
        roots += [mark for v in roots for mark in m.marks.get(v, ())]
        spaces = [runner.module, *(v for v in roots if isinstance(v, Class))]
        roots += [s.names["pytestmark"] for s in spaces if "pytestmark" in s.names]
        roots += [v for holder in runner.levels() for _, v in runner.fixtures(holder)]
    m.row_start = Thing.clock
    whole, found = conclude(m, runner, roots)
    hidden = list(hidden_code(found, roots))
    if hidden:
        whole.shown = conclude(m, runner, hidden)[0]
    return whole


HIDDEN = set(
    """__repr__ __str__ __format__ __bytes__ __eq__ __ne__ __lt__ __le__ __gt__ __ge__ __hash__
    __bool__ __len__ __del__ __getattr__ __getattribute__ __get__ __dir__ __instancecheck__
    __subclasscheck__ __iter__ __fspath__ __reduce__ __reduce_ex__ __sizeof__ __index__""".split()
)
PHASES = set("setUp tearDown setUpClass tearDownClass asyncSetUp asyncTearDown".split())


def hidden_code(found, roots):
    """Code that the runner or the interpreter starts by itself, for example for a message."""
    for module in found.machine.modules.values():
        if isinstance(module.names.get("__getattr__"), Function):
            yield module.names["__getattr__"]
    for c in found.classes:
        yield from (v for n, v in c.names.items() if n in HIDDEN and not plain(v))
    owners = [c for v in roots if isinstance(v, Class) for c in v.order if isinstance(c, Class)]
    for c in owners:
        for name, v in c.names.items():
            looked = isinstance(v, Descriptor) and v.kind not in ("classmethod", "staticmethod")
            replaced = hasattr(unittest.IsolatedAsyncioTestCase, name) and name not in PHASES
            if looked or replaced and isinstance(v, (Function, Descriptor)):
                yield v


PLAIN_KINDS = {"str", "bytes", "int", "float", "bool", "complex"}
LOGGER = set(
    """setLevel addHandler removeHandler addFilter removeFilter handlers filters propagate disabled
    level parent manager root disable makeRecord handle callHandlers __class__ __dict__""".split()
)


def conclude(m, runner, roots):
    """A summary of everything in reach of these objects."""
    world, left = m.world, share.Left()
    found = Names(m, loading=True, quiet=True, whole=True)
    for value in roots:
        found.add(value)
    found.run()
    if "MonkeyPatch" in found.used or "patch" in found.used and "start" in found.used:
        found.fail("a patch that is started by hand")
    if share.patches(found) and "modules" in found.finds:
        found.fail("a module that is loaded again under a patch")
    uses = found.uses
    if found.finds:
        for path, tree in world.trees.items():
            if path != runner.module.path and holds_tests(path.rpartition("/")[2]):
                continue
            for node in share.outermost(tree):
                digest = world.digest(node)
                found.dynamic(path, digest) if path != runner.module.path else None
                uses.add(world.uses(node))
                found.stores |= digest.stores
                left.names |= digest.shared
                found.used |= digest.names | digest.attrs
                found.met |= dict.fromkeys(f"code of {path}" for _ in digest.marks)
            if LOADS & found.finds.keys():
                uses.add(uses_of(world, list(tree.body)))
        left.names |= dict.fromkeys([*uses.owned, *uses.vague, *(a for _, a in uses.named)])
        left.contents, left.members = True, dict(found.stores)
    if any(name in found.stores for name in FIXED):
        found.fail("a replaced class or code")
    left.add(m)
    left.words = set(found.used)
    left.stores |= uses.named
    if share.KEEPING & found.used.keys() or any(owner in KEEPERS for owner, _ in uses.named):
        left.carried |= found.met | found.symbols()
        left.running = bool(share.STARTERS & found.used.keys())
    for scope, name in found.scopes:
        left.places["var", scope.node, name] = True
    if "register" in found.used:
        left.places[REGISTRY] = left.places["object", "Native", "dispatch"] = True
    share.Changes(m, found, left).collect()
    calm = not LOGGER & (found.used.keys() | found.stores.keys())
    for what in foreign(m, found):
        if calm and isinstance(what, Native) and what.kind == "logger":
            continue  # a message changes nothing in the logger
        if isinstance(what, Unknown) and what.kind in PLAIN_KINDS:
            continue  # a text or a number never changes
        if isinstance(what, str):
            left.altered[what] = None
        else:
            left.places |= dict.fromkeys(holders(m, what), True)
            if getattr(what, "shared", False):
                left.altered[what.why] = None
    return Summary(m, left, found), found


# What the runner does with a test ---------------------------------------------------------------


def fixed(value):
    """A list or tuple that the runner reads without running code."""
    if isinstance(value, Listing):
        return value.held is not None
    return value is None or isinstance(value, tuple)


def screen(m, test):
    """Stops at a mark or a fixture that is not understood.

    Returns the fixtures and hooks around the test that also serve other tests."""
    m.loose, wide = True, {}
    runner = share.Runner(m, test)
    m.drive(runner.load())
    for owner, value in m.drive(runner.definitions()):
        runner.owner, runner.item, runner.steps = owner, value, {}
        function, marks, direct = runner.function_of(value), runner.marks(owner, value), set()
        for mark in marks:
            direct |= marked(mark)
        names = [*runner.parameters(function, value, owner), *sorted(requested(m.world))]
        for name in runner.closure(names, marks, direct):
            if name in runner.steps:
                if runner.steps[name][0] != "function":
                    wide[name, runner.path, name != "<module>" and str(owner)] = None
                continue
            found = runner.fixture(name)
            if found is None:
                if name not in BUILT_IN:
                    raise Stop(f"unknown fixture {name}")
                continue
            if name in BUILT_IN:
                raise Stop(f"another fixture {name}")
            data = found[0].data
            if not fixed(data["params"]) or not fixed(data["ids"]):
                raise Stop(f"computed parameters of the fixture {name}")
            if runner.scope(name) != "function":
                wide[name, m.world.symbols.get(data["function"].node), ""] = None
    return wide


def requested(world):
    """Names in every `usefixtures` of the project. Base classes and star imports hand them on."""
    if world.requested is not None:
        return world.requested
    names = set()
    for tree in world.trees.values():
        parents = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
        for n in ast.walk(tree):
            if "usefixtures" not in (getattr(n, "attr", None), getattr(n, "id", None)):
                continue
            call = parents.get(n)
            args = call.args if isinstance(call, ast.Call) and call.func is n else [None]
            if not all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in args):
                raise Stop("usefixtures without literal names")
            names |= {a.value for a in args}
    world.requested = names
    return names


def marked(mark):
    """Names that a mark supplies as parameters."""
    kind, args, named = (mark.data[key] for key in ("name", "args", "named"))
    if kind in ("skipif", "xfail"):
        texts = [v for v in (*args, *named.values()) if isinstance(v, str)]
        texts = [v for v in texts if v != named.get("reason")]
        if not all(map(simple_condition, texts)):
            raise Stop("text of a condition")
    if kind != "parametrize":
        return set()
    names = args[0] if args else named.get("argnames")
    values = args[1] if len(args) > 1 else named.get("argvalues")
    ids = named.get("ids", args[3] if len(args) > 3 else None)
    if values is None or not fixed(values) or not fixed(ids):
        raise Stop("rows or names of rows that the runner computes")
    if isinstance(names, str):
        names = [n.strip() for n in names.split(",")]
    names = names.held if isinstance(names, Listing) else names
    if not isinstance(names, (list, tuple)) or not all(isinstance(n, str) for n in names):
        raise Stop("undecided parameters")
    if named.get("indirect", args[2] if len(args) > 2 else False) is not False:
        raise Stop("indirect parameters")
    return set(names)


# Comparison ------------------------------------------------------------------------------------


class Reads:
    """K of section 8: the places that the proof and the followed tests read."""

    def __init__(self, places, outside, loaded, known):
        self.places, self.outside = dict.fromkeys(places), outside
        self.loaded = set(loaded)  # modules that the collection initializes
        self.known = self.loaded | known  # and all others whose import is judged by itself

    def grow(self, places, outside):
        before = len(self.places)
        self.places |= dict.fromkeys(places)
        self.outside = self.outside or outside
        return len(self.places) > before

    @property
    def functions(self):
        return [p[1] for p in self.places if p[0] == "library"]


def by_names(world, s, k):
    """The first reason why names alone do not show that `s` leaves K alone, or None."""
    left = s.left
    if s.problem:
        return f"may change any state: {s.problem}"
    if s.started - k.known:
        return f"loads {min(s.started - k.known)} late"
    words = [*s.wide, *(s.texts if s.patched and s.tests else ())]
    hook = next((n for n in words if n.startswith(HOOKED)), None)
    if hook is not None:
        return f"may replace {hook} of a test module"
    if s.stops:
        return f"uses {s.stops[0]}"
    if s.odd:
        return s.odd
    if left.altered:
        return f"may change {min(left.altered)}, which is not captured"
    if left.carried and (left.running or k.outside):
        return f"gives outside code {min(left.carried)}"
    if s.passed and k.outside and s.needs.keys() - {"pytest"}:
        return f"may give a package {s.passed[0][0]}"
    given = {tuple(what) for _, *what in s.passed}
    for place in [*left.places, *s.late, *(p for _, p in left.during)]:
        if place in k.places:
            return f"may write {place[2] or place[1]}"
    for place in k.places:
        if left.may_change(world, place):
            return f"may write {place[2]}"
        if place in s.held:
            return f"has {place[2]} in its rows"
        if place[0] in ("var", "attr") and place[2] in s.stores.keys() | s.wide:
            # An own attribute of an instance leaves its class alone.
            older = place[0] == "attr" and str(place[1]).endswith(" object")
            if older or place[2] in s.wide or (place[0], place[1]) in given:
                return f"stores an attribute {place[2]}"
    for function in k.functions:
        if left.affects(function, {}):
            return f"may change what {function} uses"
    for key, name in ((p[1], p[2]) for p in k.places if p[0] == "items"):
        if name == "defaultdict" and ("items", key, name) in s.mentions:
            return "may add a key to a defaultdict"
    owners = {(p[0], p[1]) for p in k.places if p[0] in ("var", "attr")}
    for name, *what in s.passed:
        if tuple(what) in owners:
            return f"passes on {name}"
    return replaced(s, k)


def replaced(s, k):
    """A patch can name a place of K."""
    if not s.patched:
        return None
    for kind, key, name in k.places:
        if kind in ("var", "attr") and name in s.texts:
            return f"patches {name}"
        if kind == "library" and s.texts & below(home(key))[1]:
            return f"patches something below {key}"
    sites = {(p[1], p[2]) for p in k.places if p[0] == "items"}
    for name, known in s.items if sites else ():
        if name != "environ" and (known is None or sites & set(known)):
            return f"patches the items of {name or 'something'}"
    return None


def item_patches(found):
    """Containers that a patch changes."""
    trees = [t for node, _ in found.codes for t in (node if isinstance(node, list) else [node])]
    trees += [d for c in found.classes if c.node is not None for d in c.node.decorator_list]
    for n in (n for t in trees for n in ast.walk(t) if isinstance(n, ast.Call)):
        if getattr(n.func, "attr", "") in ("dict", "setitem", "delitem"):
            first = [*n.args, *(w.value for w in n.keywords)][:1]
            if first and not isinstance(first[0], ast.Constant):
                yield first[0]


def place_words(m, place):
    """The names by which code can mean this place."""
    kind, key, name = place
    if kind != "items":
        return {str(name)}
    things = [v for module in m.modules.values() for v in module.names.values()]
    things = [v for v in things if isinstance(v, (Class, Instance, Function))]
    return {
        word
        for word, v in labels(m, things)
        if isinstance(v, (Listing, Table, Group)) and (v.site, v.kind) == (key, name)
    }
