"""Bounded forward evaluation of inert syntax for the operation-reach producer.

One run follows one branch script through one revision. An undetermined condition consumes the
next choice, and the caller enumerates every script. The evaluator stops on anything outside
its vocabulary. It never imports, compiles or executes text from a snapshot.
"""

import ast
import builtins
import dataclasses
import itertools
import operator
import re
from types import GeneratorType

from scripts import operation_exports, operation_folding, operation_library
from scripts.operation_contract import LIMITS
from scripts.operation_releases import FIRST, RECENT, RUNNING, STEADY, WINDOWS
from scripts.operation_targets import IMPORTS, SCOPES, Scope, leaves, names, title
from scripts.operation_values import (
    ALIASES,
    ARITHMETIC,
    CLOCK,
    COMPARISON,
    EMPTY,
    END,
    EXTERNAL_BASES,
    FALSE,
    MISSING,
    NATIVE,
    NONE,
    OUTSIDE,
    PROTOCOLS,
    SAMPLES,
    SPECIAL,
    TIMEOUTS,
    TRUE,
    TYPES,
    VIEWS,
    Args,
    Const,
    Extern,
    Func,
    Gen,
    Host,
    Inst,
    Iter,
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
    Vague,
    Wrapper,
    arithmetic,
    content,
    current,
    derived,
    drawn,
    either,
    facts,
    foreign,
    key,
    lift,
    located,
    loose,
    mixed,
    plain,
    provided,
    python,
    tracked,
    typename,
    united,
    unordered,
)


def contents(parts):
    """Every tracked value held by a library object."""
    out, pending = [], [parts]
    while pending:
        v = pending.pop()
        if isinstance(v, dict):
            pending += [*v.keys(), *v.values()]
        elif isinstance(v, (list, tuple, set)):
            pending += v
        elif type(v) in VALUES:
            out.append(v)
    return out


# Outside classes that accept any object with the right methods.
STRUCTURAL = frozenset(
    """os.PathLike typing.Protocol typing_extensions.Protocol contextlib.AbstractContextManager
    contextlib.AbstractAsyncContextManager""".split()
)
# Undecided branches built only from these may be merged while a complete path is required.
STILL = (ast.Expr, ast.Constant, ast.Name, ast.Load, ast.Store, ast.Pass, ast.Assign, ast.Tuple)
# Untracked context managers that let every exception pass.
RELEASING = ("file", "threading.Lock")
# Syntax that a finalizer without lasting effects does not use
LASTING = (
    ast.Global,
    ast.Nonlocal,
    ast.Import,
    ast.ImportFrom,
    ast.Yield,
    ast.YieldFrom,
    ast.Await,
    ast.With,
    ast.For,
    ast.While,
    ast.Lambda,
    ast.ClassDef,
)
READERS = frozenset("open read_text read_bytes copy copy2 copyfile compile cmp input".split())
TREES = frozenset("copytree make_archive dircmp cmpfiles compile_dir".split())
LISTERS = frozenset("listdir scandir walk fwalk glob iglob rglob iterdir".split())
# Calls that change nothing else and start no code behind a text
QUIET = frozenset(dir(builtins)) - set(
    "__import__ breakpoint compile delattr eval exec globals locals next setattr vars".split()
)
SPOKEN = frozenset(
    {*dir(str), *dir(dict), *dir(list), *dir(set)}
    | set("critical debug error exception info log warn warning".split())
)
# These only make text or look something up. Their result carries the mark on.
TEXTUAL = ("operator", "subscript", "text formatting", "container key", "undecided key")
PLACES = frozenset(
    """os.getcwd pathlib.Path.cwd os.path.abspath os.path.realpath method.resolve
    method.absolute""".split()
)
# Undecided operations that hand control to outside code.
STIRRING = frozenset(("call", "context manager", "iteration", "await", "event loop"))
ROOTS = ("", "src", "lib", "python")  # folders that usually hold importable code
VALUES = frozenset(
    (Const, Extern, Func, Gen, Inst, Iter, Klass, Map, Method, Mock, Mod, Native, Seq, Super)
) | {Unknown, Wrapper}


SETS = (ast.BitOr, ast.BitAnd, ast.BitXor, ast.Sub)
SPOKEN = ("__str__", "__repr__", "__format__", "__fspath__")
PLATFORM = frozenset(
    f"pathlib.{name}" for name in ("PosixPath", "PurePosixPath", "PureWindowsPath", "WindowsPath")
)
FAILED = ("ImportError", "ModuleNotFoundError", "Exception", "BaseException")
UNRELATED = frozenset(
    name
    for name, kind in vars(builtins).items()
    if isinstance(kind, type) and issubclass(kind, BaseException) and name not in FAILED
)
TYPING = (
    *(ast.Name, ast.Attribute, ast.Subscript, ast.Constant, ast.Tuple, ast.List),
    *(ast.BinOp, ast.BitOr, ast.Load),
)
TYPED = ("__class_getitem__", "__getitem__", "__getattr__", "__getattribute__", "__or__", "__ror__")


def general(handler):
    """Whether this handler may accept a failed import. An unknown name can stand for that error."""
    kinds = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    return any(not isinstance(k, ast.Name) or k.id not in UNRELATED for k in kinds)


def accepted(handlers, ns):
    """The builtin exceptions that these handlers name. A tuple behind a name may hold any."""
    names = {n.id for h in handlers if h.type for n in ast.walk(h.type) if isinstance(n, ast.Name)}
    if any(h.type is None for h in handlers) or any(type(ns.get(x)) is Seq for x in names):
        return (BaseException,)
    kinds = [getattr(builtins, x, None) for x in names - ns.keys()]
    return tuple(k for k in kinds if isinstance(k, type))


def spares(kind):
    """The same for a class that `contextlib.suppress` received."""
    if type(kind) is Klass:
        return kind.native in FAILED
    return getattr(kind, "name", "") not in UNRELATED


def follows(via, place):
    """Can this operation start the source behind a project path, or read its text?"""
    top, last = via.partition(".")[0], via.rpartition(".")[2]
    if top in TEXTUAL:
        return False
    if top not in operation_library.STDLIB or via.startswith(operation_library.LOADERS):
        return True
    if last in TREES:
        return True
    return place != "near" and last in READERS


def handed(call):
    """Texts that a call hands on, unless it is a builtin or a method that only makes text."""
    if getattr(call.func, "id", None) in QUIET or getattr(call.func, "attr", None) in SPOKEN:
        return
    pending = [*call.args, *(k.value for k in call.keywords)]
    while pending:
        x = pending.pop()
        if isinstance(x, ast.Constant) and isinstance(x.value, str):
            yield x.value
        elif not isinstance(x, (ast.Call, ast.Compare, ast.Subscript, ast.Attribute)):
            pending += ast.iter_child_nodes(x)


class Frame:
    __slots__ = ("kind", "names", "outer", "module", "scope", "func", "cls", "handling", "born")

    def __init__(self, kind, outer, module, *, scope=None, func=None, cls=None):
        self.kind = kind
        self.names = {}
        self.outer = outer
        self.module = module
        self.scope = scope
        self.func = func
        self.cls = cls
        self.handling = outer.handling if kind == "comp" else None
        self.born = next(CLOCK)


def declined(v):
    return type(v) is Extern and v.name == "builtins.NotImplemented"


def symbol(fn):
    return f"{fn.module.path}::{fn.qual}"


def merged(flags):
    """Combine how the unseen members of one container can differ from the known ones."""
    out = 0
    for flag in flags:
        out |= flag
    return out


class World:
    """Immutable facts of one revision, shared by its runs."""

    def __init__(self, side):
        self.side = side
        self.scopes = {}
        self.quiet_nodes = {}
        self.owned = {}
        self.names = None
        self.anchors = None
        self.leads = frozenset()  # names that may enter a change, filled before wary runs
        self.leaks = set()
        self.functions, self.outer, self.effects = {}, set(), {}
        self.shared, self.taken, self.loadable, self.places = {}, {}, {}, {}
        self.residues, self.stale, self.firm = {}, {}, {}
        self.lazy = {}
        self.hides = {}
        self.source = Unknown("str")
        self.source.known["file"] = "source"
        self.bound = None
        self.bodies, self.loops, self.stems, self.leading = {}, {}, {}, {}
        self.index = {}
        for path in side.trees:
            parts = path[:-3].split("/")
            if parts[-1] == "__init__":
                parts.pop()
            for i in range(len(parts)):
                self.index.setdefault(".".join(parts[i:]), []).append((i, path))
        self.tops = {name.partition(".")[0] for name in self.index}
        ends = [p.rpartition("/") for p in side.trees]
        self.packages = {folder for folder, _, file in ends if file == "__init__.py"}
        self.tested = {
            self.base(folder)
            for folder, _, file in ends
            if file == "conftest.py" or file.startswith("test_") or file.endswith("_test.py")
        }
        self.spaces = {}  # folders without an `__init__.py`, by every dotted name they can have
        for folder in {folder for folder, _, _ in ends if folder}:
            parts = folder.split("/")
            for j in range(1, len(parts) + 1):
                if "/".join(parts[:j]) not in self.packages:
                    for i in range(j):
                        name = ".".join(parts[i:j])
                        self.spaces.setdefault(name, set()).add("/".join(parts[:i]))
        self.roots = {n for n, found in self.index.items() if any(i == 0 for i, _ in found)}
        self.roots |= {
            n
            for n, found in self.index.items()
            if any(p.split("/")[:i] in (["src"], ["lib"], ["python"]) for i, p in found)
        }

    def files(self, text):
        """Captured files that a path in the source can mean."""
        tail = "/" + text.lstrip("./")
        return [p for p in self.side.trees if p == text or p.endswith(tail)]

    def holds(self, text):
        """Does this relative folder, or a pattern below it, lead to captured files?"""
        folder = re.split(r"[*?[]", text)[0]
        folder = folder if folder == text else folder.rpartition("/")[0]
        folder = folder.lstrip("./").rstrip("/")
        return not folder or any(f"/{folder}/" in f"/{p}" for p in self.side.trees)

    def names_module(self, text):
        """Can an outside loader turn this text into a captured module?"""
        words = text.split()
        if len(words) > 1:  # a command
            return any(
                last == "-m"
                and self.names_module(word)
                or word.endswith(".py")
                and bool(self.files(word))
                for last, word in itertools.pairwise(("", *words))
            )
        text, entry, _ = text.partition(":")
        if text.endswith(".py"):
            return bool(self.files(text))
        if text in (".", "..") or "/" in text and text[:1] != "/":
            folder = text.lstrip("./").rstrip("/")
            return not folder or any(f"/{folder}/" in f"/{p}" for p in self.side.trees)
        if text.startswith("."):
            tail = text.lstrip(".")
            return any(n == tail or n.endswith("." + tail) for n in self.index)
        parts = text.split(".")
        # A dotted name can also start below a folder that settings put on the import path.
        return any(
            ".".join(parts[:i]) in (self.roots if i == 1 and not entry else self.index)
            for i in range(1, len(parts) + 1)
        )

    def hidden(self, node):
        """Project modules that a definition imports by itself, and class registries it reads."""
        if id(node) not in self.hides:
            found = []
            for x in ast.walk(node):
                if isinstance(x, ast.Import):
                    found += [a.name for a in x.names if self.names_module(a.name)]
                elif isinstance(x, ast.ImportFrom) and not x.level:
                    found += [x.module] if self.names_module(x.module) else []
                elif isinstance(x, ast.Attribute) and x.attr == "__subclasses__":
                    found.append(x.attr)
                elif isinstance(x, ast.Call):
                    found += [text for text in handed(x) if self.names_module(text)]
            self.hides[id(node)] = found
        return self.hides[id(node)]

    def gentle(self, node, seen=frozenset()):
        """Does this body change nothing but attributes of its first parameter?

        A finalizer runs at a time that the source does not show.
        """
        if self.bound is None:
            self.bound = {}, set()
            for tree in self.side.trees.values():
                for x in ast.walk(tree):
                    if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        self.bound[0].setdefault(x.name, []).append(x)
                    elif isinstance(x, ast.Attribute) and not isinstance(x.ctx, ast.Load):
                        self.bound[1].add(x.attr)
        if not isinstance(node, ast.FunctionDef):
            return False
        own = next((a.arg for a in (*node.args.posonlyargs, *node.args.args)), None)
        for x in ast.walk(node):
            if isinstance(x, LASTING):
                return False
            if isinstance(x, (ast.Attribute, ast.Subscript)) and not isinstance(x.ctx, ast.Load):
                if type(x) is ast.Subscript or getattr(x.value, "id", None) != own:
                    return False
            if isinstance(x, ast.Call):
                name = getattr(x.func, "id", getattr(x.func, "attr", None))
                if isinstance(x.func, ast.Name) and name in QUIET or name in seen:
                    continue
                known = self.bound[0].get(name, ())
                if name is None or name in operation_library.MUTATORS or name in self.bound[1]:
                    return False
                owner = getattr(x.func, "value", None)
                if not known and (owner is None or getattr(owner, "id", None) == own):
                    return False
                if not all(self.gentle(d, seen | {name}) for d in known):
                    return False
        return True

    def postponed(self, path):
        """Does this file keep its annotations unevaluated?"""
        if path not in self.lazy:
            self.lazy[path] = any(
                isinstance(s, ast.ImportFrom)
                and s.module == "__future__"
                and any(a.name == "annotations" for a in s.names)
                for s in self.side.trees[path].body
            )
        return self.lazy[path]

    def declared(self, path):
        """Names a module body can bind, used to recognize a circular import."""
        if path not in self.owned:
            self.owned[path] = {n for s in self.side.trees[path].body for n in names(s)}
        return self.owned[path]

    def scope(self, node):
        if id(node) not in self.scopes:
            self.scopes[id(node)] = Scope(node)
        return self.scopes[id(node)]

    def base(self, folder):
        """The folder that the runner puts on the import path, above the packages of a file."""
        while folder in self.packages and folder:
            folder = folder.rpartition("/")[0]
        return folder

    def title(self, path):
        """The import name that the runner gives a file. A package at the top has no known name."""
        folder = path.rpartition("/")[0]
        base = self.base(folder)
        name = path[len(base) :].strip("/").removesuffix(".py").replace("/", ".")
        name = name.removesuffix("__init__").rstrip(".")
        inside = base == "" and "" in self.packages
        return f"?.{name}".rstrip(".") if inside else name

    def visible(self, folder, near, bases):
        """Is this folder on the import path of a file that the runner or a script loads?"""
        own = near.rpartition("/")[0]
        return folder in ROOTS or folder in bases or folder == own and own not in self.packages

    def find(self, name, near, bases=(), moved=False):
        """Resolve a dotted module to its only captured owner, or None for an outside module.

        `bases` are the folders that the runner puts on the path, `moved` says that the project
        changed the path itself. Two possible owners support no claim.
        """
        found, other = [], []
        for i, path in self.index.get(name, ()):
            folder = "/".join(path.split("/")[:i])
            if self.visible(folder, near, bases):
                found.append(path)
            elif path != near:
                other.append((folder, path))
        if name.partition(".")[0] in operation_library.STDLIB:
            if found or moved and other:
                raise Stop("project module shares a standard library name")
            return None
        # Files of every folder with tests share one import path in one session.
        risky = [path for folder, path in other if moved or folder in self.tested]
        if len(found) > 1 or found and risky:
            raise Stop("competing modules for one import")
        if found:
            return found[0]
        if len(other) == 1 and ("." in name or moved):
            return other[0][1]
        if risky or any(folder not in self.packages for folder, _ in other):
            raise Stop("module outside the usual import folders")
        return None

    def space(self, name, near, bases=()):
        """The folder behind a namespace package, a folder without `__init__.py`."""
        if name.partition(".")[0] in operation_library.STDLIB:
            return None
        found = [x for x in self.spaces.get(name, ()) if self.visible(x, near, bases)]
        if len(found) > 1:
            raise Stop("competing modules for one import")
        return f"{found[0]}/{name.replace('.', '/')}".lstrip("/") if found else None

    def owner(self, base):
        """The file behind a folder and a name. A package beside a module is undecided."""
        found = [p for p in (f"{base}/__init__.py", f"{base}.py") if p in self.side.trees]
        if len(found) > 1:
            raise Stop("competing modules for one import")
        return found[0] if found else None

    def uses(self, stmt):
        """Names of a repeated statement in order, and whether it may change what each one holds."""
        if id(stmt) not in self.loops:
            handed, pending = set(), [(stmt, False)]
            while pending:
                n, inside = pending.pop()
                if inside:
                    handed.add(id(n))
                elif isinstance(n, ast.AugAssign):
                    handed.add(id(n.target))
                elif isinstance(n, (ast.Attribute, ast.Subscript)):
                    inside = not isinstance(n.ctx, ast.Load)
                inside = inside or isinstance(n, ast.Call)
                pending += [(child, inside) for child in ast.iter_child_nodes(n)]
            self.loops[id(stmt)] = (
                stmt,
                [
                    (n, id(n) in handed)
                    for n in ast.walk(stmt)
                    if isinstance(n, (ast.Name, ast.ExceptHandler))
                ],
            )
        return self.loops[id(stmt)][1]

    def body(self, node):
        """Names a body loads, attributes it mentions and stores, outer names it rebinds, imports.

        The name `*` stands for all names of a module or a class.
        """
        if id(node) not in self.bodies:
            loads, attrs, stores, rebound, modules = set(), set(), set(), set(), set()
            for x in ast.walk(node):
                if isinstance(x, ast.Name):
                    loads.add(x.id)
                elif isinstance(x, ast.Attribute):
                    attrs.add(x.attr)
                    if not isinstance(x.ctx, ast.Load):
                        own = isinstance(x.value, ast.Name) and x.value.id == "self"
                        stores.add((x.attr, own))
                elif isinstance(x, (ast.Global, ast.Nonlocal)):
                    rebound.update(x.names)
                elif isinstance(x, IMPORTS):
                    found = [getattr(x, "module", None) or "", *(a.name for a in x.names)]
                    attrs.update(found)
                    modules.update(name.rpartition(".")[2] for name in found)
                elif isinstance(x, ast.Call) and isinstance(x.func, ast.Name):
                    owner = x.args[0] if x.args else None
                    if isinstance(owner, ast.Name) and owner.id == "self":
                        continue
                    if x.func.id in ("setattr", "delattr") and len(x.args) > 1:
                        text = getattr(x.args[1], "value", None)
                        stores.add((text if type(text) is str else "*", False))
                    elif x.func.id in ("globals", "vars"):
                        attrs.add("*")
                        stores.add(("*", False))
            self.bodies[id(node)] = loads | rebound, attrs, stores, rebound, modules
        return self.bodies[id(node)]

    def edited(self, nodes):
        """Does this syntax hold a changed operation or bind a changed name?"""
        side, key = self.side, ("edited", id(nodes))
        if key not in self.lazy:
            tables = side.nodes, side.after, side.startup, side.signed
            lists = {place for place, _ in side.gaps}
            self.lazy[key] = any(
                any(id(x) in table for table in tables)
                or any(id(v) in lists for v in vars(x).values() if isinstance(v, list))
                for node in nodes
                for x in ast.walk(node)
            )
        return self.lazy[key]

    def quiet(self, node):
        """True when the syntax cannot call, exit, suspend or contain a changed operation."""
        if id(node) not in self.quiet_nodes:
            side = self.side
            self.quiet_nodes[id(node)] = not any(
                isinstance(
                    x,
                    (
                        ast.Call,
                        ast.Await,
                        ast.Yield,
                        ast.YieldFrom,
                        ast.Raise,
                        ast.Return,
                        ast.Break,
                        ast.Continue,
                        ast.Assert,
                        ast.Delete,
                        ast.Try,
                        ast.With,
                        ast.AsyncWith,
                        ast.Import,
                        ast.ImportFrom,
                        ast.NamedExpr,
                        *SCOPES,
                    ),
                )
                or any(id(x) in table for table in (side.nodes, side.after, side.startup))
                or (
                    isinstance(x, (ast.Attribute, ast.Subscript))
                    and not isinstance(x.ctx, ast.Load)
                )
                or any(
                    (id(v), i) in side.gaps
                    for v in vars(x).values()
                    if isinstance(v, list)
                    for i in range(len(v) + 1)
                )
                for x in ast.walk(node)
            )
        return self.quiet_nodes[id(node)]


def stored(owner, name):
    """What an object holds under a name right now, without any lookup rule."""
    if type(owner) is Func and name in owner.defaults:
        return owner.defaults[name]
    for part in ("ns", "names", "fields"):
        if hasattr(owner, part):
            return getattr(owner, part).get(name)
    return None


def unranked(cls):
    """A class without an order from a base outside the project, a decorator or a data class."""
    if cls.style == "dataclass":
        return cls.meta.get("order") is False
    decorated = cls.node is not None and cls.node.decorator_list
    return cls.style is None and not decorated and cls.native in (None, "object")


def orderless(v):
    """Can this object only be ordered by a method that its own classes spell out?"""
    if type(v) is not Inst or v.data is not None or v.cls.opaque:
        return False
    return all(map(unranked, v.cls.mro))


def doubtful(v, depth=2):
    """Does the snapshot leave this value, its length or one of its nearer members open?"""
    if type(v) in (Unknown, Extern, Vague, Mock, Wrapper) or getattr(v, "open", 0):
        return True
    members = v.items if type(v) is Seq else ()
    if type(v) is Map:
        members = [x for pair in v.items.values() for x in pair]
    return depth > 0 and any(doubtful(x, depth - 1) for x in members)


def lacks(v, name):
    """Is this an undecided value of a builtin type that never has this name?"""
    return type(v) is Unknown and v.kind in TYPES and provided(v.kind, name) is MISSING


def lingers(g):
    """Does a generator that waits at a `yield` run more code after a failure of its consumer?"""
    fn = g.source[0] if g.source else None
    if type(fn) is not Func or isinstance(fn.node, ast.Lambda):
        return False
    if any(isinstance(n, (ast.Try, ast.With, ast.AsyncWith)) for n in ast.walk(fn.node)):
        return True
    last = fn.node.body[-1]  # the runner resumes a fixture, and other generators are just closed
    ends = isinstance(last, ast.Expr) and isinstance(last.value, ast.Yield)
    return bool(fn.node.decorator_list) and not ends


class Run:
    """One row under one branch script.

    An ordinary run looks for arrival at a changed operation. A wary run looks for a complete
    path without one, so it also explores failing outside calls and remembers every project
    definition that leaves tracked source.
    """

    def __init__(self, world, script=(), wary=False, blind=False):
        self.world = world
        self.wary = wary
        self.blind = blind  # an edit counts as ordinary code
        self.catching = 0
        self.tries = []  # the builtin exceptions that each open `try` or lookup accepts
        self.ending = 0  # callers that take StopIteration as the end of an iterator
        self.effects = 0
        self.exposed = {}
        self.held = {}  # everything that outside code received so far
        self.awaited = {}  # received functions that import a module which is not loaded yet
        self.lurking = {}  # code that it can find without receiving it
        self.placed = {}  # values that were stored in a class or module at run time
        self.caught = []  # exceptions whose handlers are active
        self.handed = False
        self.settling = False
        self.views = {}
        self.imported = set()  # outside modules
        self.active = {}
        self.entered = {}
        self.cleanups = []
        self.later = None  # tells whether the runner still has teardown code to call
        self.memory = None  # state that exists when the test begins
        self.reads = set()  # (owner, name) that the test looked up
        self.glances = set()  # lookups that an instance value hides
        self.seen = {}  # containers and instances that these lookups gave
        self.glancing = False
        self.asked = {}  # (object, special method) to the time of the last lookup
        special = (n for n in world.leads if n[:2] == "__" == n[-2:])
        self.implicit = sorted(set(special) - operation_library.EXPLICIT) if wary else ()
        self.wide, self.marks = {}, {}  # what wider scopes and the test itself changed
        self.offers = 0
        self.loops = []
        self.running = []
        self.spent = set()
        self.closing = 0
        self.suspended = []
        self.ran = set()
        self.passed = set()
        self.side = world.side
        self.script = script
        self.taken = []
        self.steps = 0
        self.stack = []
        self.modules = {}
        self.spaces = {}  # namespace packages in use, by folder
        self.bases = frozenset()  # folders that the runner puts on the import path
        self.moved = self.settled = False
        self.importing = 0
        self.dirty = None
        self.fresh = {}
        self.expecting = []
        self.initial = {}
        self.assumed = {}
        self.overrides = {}
        self.path = ""
        self.guards = []
        self.guarded = 0
        self.releases = operation_library.RELEASES
        self.machine = {}
        self.lacking = 0
        self.absent = {}
        self.optional = 0  # open `try` statements whose handler decides about a failed import
        self.installed = {}  # what this path decided about guarded imports
        self.fetched = None  # the module that the current statement decided about

    # Accounting and observations

    def tick(self, n=1):
        self.steps += n
        if self.steps > LIMITS["steps"]:
            raise Stop("step limit")

    def assume(self, kind, detail, node=None):
        """Record a named assumption. Inside an expected failure the call may be what fails."""
        if kind in ("external", "opaque"):
            self.expected(detail, node)
        self.assumed.setdefault((kind, detail), None)
        if kind == "dependency":
            return
        self.effects += 1
        if kind in ("external", "opaque"):
            if (
                self.handed
                or detail in STIRRING
                or kind == "external"
                and not operation_library.silent(detail)
            ):
                self.stir()
            self.fallible(detail, node)

    def expected(self, detail, node):
        """Inside an expected failure an undecided operation may be the one that fails."""
        if self.expecting and not self.importing and not operation_library.total(detail):
            if detail == "warnings.warn" and not operation_library.warned(self.expecting[-1]):
                return
            self.offers += 1
            wanted = operation_library.expected(self.expecting[-1])
            if wanted is not None and self.choose("expected failure") == 1:
                raise Raised(wanted, node, self.path)

    def lacks(self, name):
        """Does this environment lack an outside attribute? One run has one answer."""
        if name in operation_library.RULES or name in operation_folding.FUNCTIONS:
            return False
        if name not in self.absent:
            self.absent[name] = self.choose("absent attribute") == 1
        return self.absent[name]

    def since(self, what, error, node):
        """What came after Python 3.8 may be missing. That counts where the project handles it.

        True means that the name is there because this path runs on Windows.
        """
        if what in WINDOWS and what in self.absent:
            return not self.absent[what]
        first = FIRST.get(what)
        handled = any(issubclass(getattr(builtins, error), kinds) for kinds in self.tries)
        if not (handled or self.wary and (self.catching or self.expecting)):
            return False
        if what in WINDOWS and self.wary:
            self.absent[what] = self.choose("platform") == 0
            return not self.absent[what]
        if first is None and what not in WINDOWS:
            return False
        answers = {first is not None and release >= first for release in self.releases}
        if not self.wary and (len(answers) == 2 or first is None):
            self.assume("dependency", what)
            return False
        there = self.choose("release") == 0 if len(answers) == 2 else answers.pop()
        self.releases = [x for x in self.releases if (x >= first) is there]
        if not there:
            self.throw(error, node)
        if first > RUNNING:
            raise Stop("name of a newer release")
        return False

    def dated(self, v, name, node):
        """Ask `since` about an attribute of a builtin class, an object of one or a module."""
        if type(v) is Inst and name in v.fields:
            return False
        cls = v if type(v) is Klass else self.type(v)
        kind = v.name if type(v) is Extern else typename(v) or ""
        if type(cls) is Klass:
            found = self.locate(cls, name)[0]
            if found is not None and type(found[0]) is not Native:
                return False
            kind = cls.native if found is None else found[1].native
            if name == "winerror" and type(v) is Inst and NATIVE["OSError"] in cls.mro:
                kind = "OSError"
            if found is None and type(v) is Klass and f"{kind}.{name}" not in FIRST:
                kind = "type"
        elif kind.startswith("pathlib."):
            kind = "pathlib.PurePath"
        return self.since(f"{kind}.{name}", "AttributeError", node)

    def rendered(self, name):
        """The text of a failed assertion shows its operands to whoever catches it."""
        if self.wary and not self.world.leads.isdisjoint(("__repr__", "__str__")):
            if self.catching or self.expects(name):
                raise Stop("operands of a caught assertion")

    def expects(self, name):
        return bool(self.expecting) and self.subclass(NATIVE[name], self.expecting[-1]) is not False

    def fallible(self, detail, node):
        """A complete path also has to survive the failure of an undecided operation."""
        if self.wary and self.followed() and not operation_library.total(detail):
            self.offers += 1
            if self.choose("outside failure") == 1:
                raise Raised(foreign(), node, self.path)

    def undecided(self, seen, out, values, detail, node):
        """Offer the same failure for a modeled operation that returned without a decision.

        Constants decide whether it fails. An arrival cannot assume that it does not.
        """
        if self.wary:
            if detail in PLACES and type(out) is Unknown:
                if not any(type(v) is Unknown for v in values):
                    out.known["file"] = "near"
            self.trail(out, *values)
            last = detail.rpartition(".")[2]
            if last in READERS and detail.startswith("method."):
                self.reveal(values[0], detail, False) if values else None
            if type(out) is Unknown:
                if last in LISTERS and self.lists(values):
                    out.known["file"] = "source"
                self.lurk("the active exception", *self.caught[-1:])
        elif detail.startswith(("builtins.", "method.")):
            self.doubt(detail, *values)
        if not self.wary and (self.expecting or self.catching) and type(out) is Unknown:
            if values and "sure" not in out.known and operation_library.determined(detail):
                if operation_folding.constant(values):
                    raise Stop("operation on constants that is not evaluated")
        if self.offers == seen and (self.expecting or self.wary and self.followed()):
            vague = any(
                type(v) in (Unknown, Vague, Mock) or getattr(v, "open", False)
                for v in (out, *values)
            )
            if vague and detail in operation_library.FAILING:
                self.expected(detail, node)
            if vague:
                self.fallible(detail, node)

    def lists(self, values):
        """Can this listing contain captured files?"""
        texts = [
            str(v.value)
            for v in values
            if type(v) is Const and isinstance(v.value, (str, operation_folding.Location))
        ]
        if any("file" in facts(v) for v in values):
            return True
        return any(map(self.world.holds, texts[:1])) if texts else not values

    def trail(self, out, *used):
        """A path that starts from the project's own files still leads to them."""
        if self.wary and type(out) is Unknown:
            named = any(
                type(v) is Const and str(v.value).endswith(".py") and self.world.files(str(v.value))
                for v in used
            )
            located(out, (self.world.source,) if named else used)
        return out

    def doubt(self, what, *values):
        """A reach proof names each operation that an undecided value has to support."""
        if not self.wary and any(map(doubtful, values)):
            self.assumed.setdefault(("opaque", what), None)

    def lost(self, out, values, via):
        """An undecided result hides how far callbacks and iterators were followed."""
        if self.wary and (type(out) in (Unknown, Vague) or getattr(out, "open", False)):
            for v in values:
                if operation_library.callback(v) or type(v) is Klass and v.node is not None:
                    self.expose(v, via)
            if self.handed:
                self.stir()

    def unsure(self, v, *behavior):
        """An untracked value may still be a project object. Then its behavior counts."""
        if self.wary and type(v) is Unknown and not plain(v):
            for name in behavior:
                if name == "" or name in self.world.leads:
                    self.leave(("untracked value", name or "call", self.path), "forgotten value")

    def hashed(self, *values):
        """Project hashing and equality run without a visible call."""
        self.doubt("container key", *values)
        if self.wary:
            for v in values:
                self.unsure(v, "__hash__", "__eq__")
                if type(v) is Seq:
                    self.hashed(*v.items)
                if type(v) is Inst and key(v) is None:
                    self.expose(v, "container key")

    def unasked(self, start, values, via):
        """Special methods that a builtin operation may run without a rule that asks for them."""
        pending, seen = list(values) if self.implicit else [], set()
        while pending:
            v = pending.pop()
            if id(v) in seen:
                continue
            seen.add(id(v))
            if type(v) is Seq:
                pending += v.items
            elif type(v) is Map:
                pending += [k for k, _ in v.items.values()]
            elif type(v) is Inst:
                for name in self.implicit:
                    if self.asked.get((id(v), name), -1) < start:
                        found = self.find(v.cls, name)
                        if found is not None:
                            self.reveal(found[0], via)

    def consult(self, owner, name):
        """Remember a lookup. Only owners that existed before the test will count."""
        if self.wary and not self.importing:
            table = self.glances if self.glancing else self.reads
            table.add((owner if type(owner) is str else id(owner), name))
            value = stored(owner, name)
            if type(value) in (Inst, Seq, Map, Gen, Iter) and not self.glancing:
                self.seen[id(value)] = value

    def wrote(self, v):
        """State that an open-ended repetition carries over has to be widened first."""
        if self.memory is not None and id(v) in self.memory.known and type(v) in (Gen, Iter):
            self.memory.moved.add(id(v))
        if type(v) is Unknown and "truth" not in v.known:
            return  # nothing is remembered about it that an earlier pass could have changed
        for clock, widened, _ in self.loops:
            if id(v) not in widened and getattr(v, "born", -1) < clock:
                raise Stop("state carried between repeated iterations")

    def quiet(self, node):
        """True when both outcomes of a branch can be merged, because this part cannot raise."""
        # Only complete paths know these names, whatever ran on this world before.
        leads = self.world.leads if self.wary else ()
        return self.world.quiet(node) and all(
            isinstance(x, STILL)
            and not (isinstance(x, ast.Name) and x.id in leads)
            and not (isinstance(x, ast.Tuple) and isinstance(x.ctx, ast.Store))
            for x in ast.walk(node)
        )

    def expose(self, v, via, imports=True):
        """An outside operation receives this value and may use it at any later time."""
        if self.wary:
            self.hold(v, via)
            self.handed = True
        self.reveal(v, via, imports)

    def lurk(self, via, *values):
        """Outside code can find these although no call hands them over. No record lists them."""
        values = [v for v in values if type(v) not in (Const, Unknown, Extern, Mod)]
        if self.wary and values:
            listed, self.exposed = self.exposed, self.lurking
            try:
                for v in values:
                    self.reveal(v, via)
            finally:
                self.exposed = listed

    def hold(self, v, via):
        if type(v) not in (Const, Extern):
            self.held[id(v)] = v, via

    def stir(self):
        """An outside operation may run and change all that outside code ever received."""
        self.handed = False
        if self.importing:
            self.settling = True
            return
        for v, via in list(self.held.values()):
            self.reveal(v, via)
        self.escape(*(v for v, _ in self.held.values()))

    def reveal(self, v, via, imports=True):
        """Remember the project code that can run when an outside operation uses this value."""
        if not self.wary:
            return
        pending, seen = [v], set()
        while pending:
            v = pending.pop()
            if id(v) in seen:
                continue
            seen.add(id(v))
            self.tick()
            t = type(v)
            if t is Const:
                kept = isinstance(v.value, (str, operation_folding.Location))
                text = str(v.value) if kept else ""
                tree = via.rpartition(".")[2] in TREES and kept and self.world.holds(text)
                read = text.endswith(".py") and follows(via, "source") and self.world.files(text)
                if tree or read or imports and kept and self.world.names_module(text):
                    self.leave(("module name", text, ""), via)
            elif t is Func:
                self.leave(("function", v.module.path, v.qual), via, v.node)
                for name in self.world.hidden(v.node):
                    if name not in {m.name for m in self.modules.values()}:
                        self.leave(("module name", name, ""), via)
                self.observe(self.side.described.get(id(v.node)))
                pending += [*v.defaults.values(), *v.fields.values()]
                if v.outer.kind != "module":
                    pending += self.captured(v.node, v.outer)
            elif t is Method:
                pending += [v.func, v.self]
            elif t is Klass:
                if v.node is not None:
                    self.leave(("class", v.module.path, v.qual), via, v.node)
                    self.observe(self.side.described.get(id(v.node)))
                    self.inspect(v)
                    self.lurk("a class attribute", *self.placed.pop(id(v), ()))
                    pending += v.mro[1:]
                    pending += [
                        x for name, x in v.ns.items() if type(x) is Const and name[:2] != "__"
                    ]
            elif t is Inst:
                pending += [v.cls, *v.fields.values()]
                if v.data is not None:
                    pending.append(v.data)
            elif t is Seq:
                pending += v.items
            elif t is Map:
                pending += [x for pair in v.items.values() for x in pair]
                if v.factory is not None:
                    pending.append(v.factory)
            elif t is Wrapper:
                pending += contents(v.parts)
            elif t is Mock:
                pending += contents(v.fields)
            elif t in (Gen, Iter):
                if v.source is None:
                    self.leave(("iterator", "", ""), via)
                else:
                    pending += v.source
            elif t in (Native, Super):
                pending.append(v.self)
            elif t is Mod:
                if v.path in self.side.trees:
                    self.leave(("module", v.path, ""), via, self.side.trees[v.path])
                    self.lurk("a module attribute", *self.placed.pop(id(v), ()))
                else:
                    pending += v.ns.values()
            elif t is Unknown:
                v.renew()  # an outside operation may change its content
                if "file" in v.known and follows(via, v.known["file"]):
                    self.leave(("loader", "project path", ""), via)
                if "decorated" in v.known:
                    pending.append(v.known["decorated"][0])
                self.unsure(v, "")
            if getattr(v, "open", 0) & 1 and t is not Mod or t is Vague and not v.outside:
                self.leave(("untracked value", "member", self.path), via)

    def leave(self, entry, via, node=None):
        self.effects += 1
        self.exposed.setdefault(entry, (via, node))

    def holding(self, name):
        """Project code reachable from every startup value stored under this name."""
        saved, self.exposed, self.importing = self.exposed, {}, self.importing + 1
        try:
            for mod in list(self.modules.values()):
                if name in mod.ns and type(mod.ns[name]) is not Mod:
                    self.reveal(mod.ns[name], f"stored as {name}")
            return list(self.exposed.items())
        finally:
            self.exposed = saved
            self.importing -= 1

    def told(self, owner, node):
        """A changed text of documentation counts when the project reads it. It is no operation."""
        mark = self.side.described.get(id(node)) if self.wary else None
        if mark is not None and mark.kind == "documentation":
            owner.taint["__doc__"] = mark

    def inspect(self, cls):
        """A generated class or its namespace hands out every value together."""
        for mark in (self.side.shaped.get(id(cls.node)), *cls.taint.values()):
            self.observe(mark)

    def observe(self, mark):
        if self.wary and mark is not None:
            self.hit(mark)

    def choose(self, why):
        i = len(self.taken)
        pick = self.script[i] if i < len(self.script) else 0
        self.taken.append((pick, why))
        return pick

    def hit(self, mark):
        if self.importing:
            self.initial.setdefault(mark.hunk, mark)
            self.dirty = self.dirty or dataclasses.replace(mark, kind="binding")
            return
        if not self.blind:
            raise Reached(mark, self.chain())

    def chain(self):
        return [entry for entry in self.stack]

    def throw(self, name, node, *args):
        exc = Inst(NATIVE[name])
        exc.fields["args"] = Seq("tuple", args)
        raise Raised(exc, node, self.path, name not in ("AssertionError", "SystemExit"))

    # Modules

    def package(self, folder, name):
        path = f"{folder}/__init__.py".lstrip("/")
        return self.module(path, name) if path in self.side.trees else self.namespace(folder, name)

    def module(self, path, name):
        """Initialize one file under its import name. The packages around it come first."""
        found = self.modules.get(path)
        if found is None:
            outer, _, stem = name.rpartition(".")
            owner = None
            if outer:
                folder = path.removesuffix("/__init__.py").rpartition("/")[0]
                owner = self.package(folder, outer)
                found = self.modules.get(path)
        if found is not None:
            if found.name != name:
                raise Stop("module loaded under two names")
            return found
        if len(self.modules) >= LIMITS["modules"]:
            raise Stop("module limit")
        mod = self.modules[path] = Mod(path, name)
        package = name if path.endswith("__init__.py") else outer
        for key_, text in (("__name__", name), ("__package__", package)):
            mod.ns[key_] = Unknown("str") if text.startswith("?") else Const(text)
        mod.ns["__file__"] = Unknown("str")
        mod.ns["__spec__"], mod.ns["__loader__"] = foreign(), foreign()
        for key_ in ("__file__", "__spec__", "__loader__"):
            mod.ns[key_].known["file"] = "own"
        doc = ast.get_docstring(self.side.trees[path], clean=False)
        mod.ns["__doc__"] = Const(doc)
        self.told(mod, self.side.trees[path])
        mod.absent = self.side.absent.get((path, ""), {})
        frame = Frame("module", None, mod)
        saved = self.dirty, self.path, self.fresh
        self.importing += 1
        self.path = path
        try:
            sig = drive(self.toplevel(self.side.trees[path].body, frame))
            if sig is not None:
                raise Stop("module control flow")
        finally:
            self.importing -= 1
            late = self.dirty if self.wary else None
            self.dirty, self.path, self.fresh = saved
            self.dirty = self.dirty or late
        mod.ready = True
        if owner is not None:
            owner.ns[stem] = mod
            owner.taint.pop(stem, None)
        self.escape(*self.awaited.pop(name.rpartition(".")[2], {}).values())
        if self.memory is not None and not self.importing:
            self.memory.extend(self)
        if self.settling and not self.importing:
            self.settling = False
            self.stir()
        return mod

    def namespace(self, folder, name):
        """A folder without `__init__.py`. Another part of it may be installed."""
        if folder not in self.spaces:
            mod = self.spaces[folder] = Mod(f"{folder}/__init__.py", name)
            mod.ns["__name__"] = mod.ns["__package__"] = Const(name)
            mod.open = OUTSIDE
            mod.ready = True
            for path, child in list(self.modules.items()):
                base = path.removesuffix("/__init__.py").removesuffix(".py")
                if base.rpartition("/")[0] == folder:
                    mod.ns[base.rpartition("/")[2]] = child
        return self.spaces[folder]

    def find_module(self, name, near=None):
        return self.world.find(name, self.path if near is None else near, self.bases, self.moved)

    def toplevel(self, body, frame, outer=None, above=None):
        """Execute a namespace body and carry changed definitions into dependent names.

        A name is as changed as the statement that bound it last. A nested block starts under the
        mark `outer` of its condition and reports its names to the statement `above` it. A cleared
        test also has to be free of changes that can end the block early in one revision.
        """
        binders, gaps, where = self.side.binders, self.side.gaps, id(body)
        target, startup = frame.cls or frame.module, self.side.startup
        other = self.side.others.get(where, {}) if self.wary else {}
        late = other.get("break") or (other.get("raise") if self.catching else None)
        if above is not None:
            outer, late = outer or late, None
        for name, mark in other.items():
            if name in (frame.names if frame.cls else target.ns):
                target.taint[name] = mark
                if above is not None:
                    above[name] = mark
        for i, stmt in enumerate(body):
            if (where, i) in gaps:
                self.hit(gaps[where, i])
            self.dirty, self.fresh = outer if self.wary else None, {}
            before = dict(frame.names if frame.cls else target.ns)
            effects = self.effects
            try:
                sig = yield from self.statement(stmt, frame)
            except Raised:
                self.dirty = self.dirty or (startup.get(id(stmt)) if self.wary else None)
                raise
            changed = (startup.get(id(stmt)) or self.dirty) if self.wary else None
            if changed is not None and self.effects != effects:
                self.active.setdefault(changed.hunk, changed)
            if sig is not None:
                return sig
            now = frame.names if frame.cls else target.ns
            for name, value in now.items():
                if before.get(name, MISSING) is not value or self.wary and self.fresh.get(name):
                    mark = binders.get((id(stmt), name)) or binders.get((id(stmt), "*"))
                    if id(stmt) in self.side.partial and not self.wary:
                        mark = None  # the edited handler or case may not be the one that ran
                    mark = mark or self.fresh.get(name, self.dirty) or outer or other.get(name)
                    if above is not None:
                        above[name] = mark
                    if mark is not None:
                        target.taint[name] = mark
                    else:
                        target.taint.pop(name, None)
            for name in before.keys() - now.keys():  # a changed statement can also delete one
                mark = startup.get(id(stmt)) or self.dirty or outer
                if mark is not None:
                    target.absent = target.absent | {name: mark}
            if changed is not None and (self.catching or above is not None and leaves(stmt)):
                if above is None:
                    late = late or changed
                else:
                    outer = outer or changed
        if (where, len(body)) in gaps:
            self.hit(gaps[where, len(body)])
        self.dirty = outer or late
        return None

    def arm(self, stmts, f):
        """A block inside a namespace body. Whatever ends it early also decides what follows."""
        outer, fresh = self.dirty, self.fresh
        try:
            return (yield from self.toplevel(stmts, f, outer, fresh))
        finally:
            self.dirty, self.fresh = self.dirty or outer, fresh

    def load_module(self, name, near, node):
        """Import a dotted name. Parents initialize first. Returns Mod, Extern or raises."""
        self.consult("outside", name)
        if name in self.overrides:
            return self.overrides[name]
        path, parts = self.find_module(name, near), name.split(".")
        folder = None if path else self.world.space(name, near, self.bases)
        if path is None and folder is None:
            top = parts[0]
            self.imported.add(name)
            if name in operation_library.MISSING_MODULES:
                self.throw("ModuleNotFoundError", node)
            self.fetched = None
            if self.guarded and top in operation_library.STDLIB:
                if name not in STEADY:
                    self.available(name, "absent module", node, "ModuleNotFoundError")
            if self.find_module(top, near) or self.world.space(top, near, self.bases):
                self.assume("dependency", name)
                return foreign("module")
            if top not in operation_library.STDLIB:
                if self.optional:
                    self.available(name, "optional dependency", node, "ModuleNotFoundError")
                self.assume("dependency", top)
            return Extern(name)
        for i in range(1, len(parts)):
            outer = ".".join(parts[:i])
            parent = self.find_module(outer, near)
            if parent is not None and not parent.endswith("__init__.py"):
                raise Stop("module shadows a package folder")
            space = None if parent else self.world.space(outer, near, self.bases)
            if parent is not None:
                self.module(parent, outer)
            elif space is not None:
                self.namespace(space, outer)
        return self.package(folder, name) if path is None else self.module(path, name)

    def available(self, name, why, node, error="ImportError"):
        """Decide once per path whether a guarded import finds this module or name."""
        if name not in self.installed:
            self.installed[name] = self.choose(why) == 0
            self.fetched = name
        if not self.installed[name]:
            self.throw(error, node)
        if not self.wary:
            self.assume("dependency", name.partition(".")[0])

    def relative(self, s, f):
        """Load the target of `from .x import y`. The package comes from the import name."""
        own = f.module
        package = own.name.split(".")
        if not own.path.endswith("__init__.py"):
            package.pop()
        if len(package) < s.level:
            self.throw("ImportError", s)
        name = ".".join(package[: len(package) - s.level + 1])
        folder = "/".join(own.path.split("/")[: -s.level])
        mod = self.package(folder, name)
        for part in s.module.split(".") if s.module else ():
            if type(mod) is not Mod or not mod.path.endswith("__init__.py"):
                raise Stop("relative import through a module")
            name, folder = f"{name}.{part}", f"{folder}/{part}".lstrip("/")
            path = self.world.owner(folder)
            if path is not None:
                mod = self.module(path, name)
            elif any(p.startswith(f"{folder}/") for p in self.side.trees):
                mod = self.namespace(folder, name)
            else:
                self.assume("dependency", name.lstrip("?."))
                known = operation_library.stamped(name)
                return foreign("module") if known else Unknown("module")
        return mod

    def member(self, mod, name, near, node):
        """`from mod import name`, including a submodule."""
        self.consult(mod, name)
        if isinstance(mod, Mod):
            if name in mod.ns:
                if name in mod.taint:
                    self.hit(mod.taint[name])
                return mod.ns[name]
            if name in mod.absent:
                self.hit(mod.absent[name])
            if mod.path.endswith("__init__.py"):
                base = mod.path.removesuffix("__init__.py") + name
                path = self.world.owner(base)
                if path is not None:
                    return self.module(path, f"{mod.name}.{name}")
                if any(p.startswith(f"{base}/") for p in self.side.trees):
                    mod.ns[name] = self.namespace(base, f"{mod.name}.{name}")
                    return mod.ns[name]
            if "__getattr__" in mod.ns:
                raise Stop("module attribute hook")
            if mod.open:
                return drawn((), mod.open)
            if not mod.ready and name in self.world.declared(mod.path):
                self.throw("ImportError", node)
            # Neither a name nor a captured submodule. A compiled one is outside the snapshot.
            if not mod.path.endswith("__init__.py") or self.guarded and not self.wary:
                self.throw("ImportError", node)
            if self.guarded:
                self.available(f"{mod.name}.{name}", "absent name", node)
            self.assume("dependency", f"{mod.name}.{name}")
            return foreign()
        if isinstance(mod, Extern):
            full = f"{mod.name}.{name}"
            self.imported.add(full)
            known = mod.name.partition(".")[0] in operation_library.STDLIB
            if full not in STEADY if known else self.fetched != mod.name:
                if self.optional or self.guarded and known:
                    self.available(full, "absent name", node)
            return self.external(full)
        return foreign()

    def external(self, name):
        self.consult("outside", name)
        if name in self.overrides:
            return self.overrides[name]
        name = operation_library.CANONICAL.get(name, name)
        if name in ALIASES:
            return NATIVE[ALIASES[name]]
        if name in ("sys.modules", "builtins.__import__"):
            raise Stop("module table read")
        if name in ("sys.path", "site.addsitedir"):
            self.settled, self.moved = self.moved, True
        if name in operation_library.ENVIRONMENT:
            fact = foreign(operation_library.ENVIRONMENT[name])
            return self.machine.setdefault(name, fact)
        if name == "sys.version_info":
            return Wrapper("version", cut=slice(None))
        found = operation_library.constant(name)
        return Extern(name) if found is None else found

    # Names

    def load(self, name, f, node):
        g = f
        if g.kind == "class":
            if name in g.names:
                if name in g.cls.taint:
                    self.hit(g.cls.taint[name])
                return g.names[name]
            # A name that the class body binds is never one of an enclosing function.
            g = None if name in g.scope.local | g.scope.globals else g.outer
        while g is not None and g.kind != "module":
            if g.kind == "class":
                g = g.outer
                continue
            if name in g.names:
                if g is not f:
                    self.consult(g, name)
                return g.names[name]
            if g.kind == "function" and name in g.scope.local:
                self.throw("UnboundLocalError" if g is f else "NameError", node)
            if g.kind == "function" and name in g.scope.globals:
                break
            g = g.outer
        mod = f.module
        self.consult(mod, name)
        if name in mod.ns:
            if name in mod.taint:
                self.hit(mod.taint[name])
            return mod.ns[name]
        if name in mod.absent:
            self.hit(mod.absent[name])
        if mod.open:
            return drawn((), mod.open)
        if self.since(f"builtins.{name}", "NameError", node):
            return NATIVE["OSError"]
        found = operation_library.builtin(name)
        if found is None:
            self.throw("NameError", node)
        self.consult("outside", f"builtins.{name}")
        return self.overrides.get(f"builtins.{name}", found)

    def home(self, name, f):
        """The module or frame whose binding a statement in this frame changes."""
        g = f
        while g.kind == "comp":
            g = g.outer
        if g.kind == "class" and name in g.scope.globals | g.scope.nonlocal_:
            raise Stop("outer name bound by a class body")
        if g.kind == "function" and name in g.scope.globals:
            g = f.module
        elif g.kind == "function" and name in g.scope.nonlocal_:
            g = g.outer
            while g is not None and not (g.kind == "function" and name in g.scope.local):
                g = g.outer
            if g is None:
                raise Stop("unresolved nonlocal")
        elif g.kind == "module":
            g = g.module
        if g is not f and f.kind != "module":
            self.wrote(g)
        return g

    def store(self, name, value, f):
        g = self.home(name, f)
        if type(g) is not Mod:
            g.names[name] = value
            return
        g.ns[name] = value
        if f.kind != "module":
            g.taint.pop(name, None)

    def unbind(self, name, f, node=None):
        """Delete a name. Without a node it may already be gone."""
        g = self.home(name, f)
        table = g.ns if type(g) is Mod else g.names
        if node is not None:
            self.consult(g, name)
        if name in table:
            del table[name]
        elif node is not None and not getattr(g, "open", 0):
            own = type(g) is Frame and g.kind == "function"
            self.throw("UnboundLocalError" if own else "NameError", node)
        if type(g) is Mod:
            g.taint.pop(name, None)

    # Statements. Each returns None or a control signal.

    def block(self, stmts, f):
        if f.kind in ("module", "class"):
            return (yield from self.arm(stmts, f))
        gaps = self.side.gaps
        where = id(stmts)
        for i, stmt in enumerate(stmts):
            if (where, i) in gaps:
                self.hit(gaps[where, i])
            sig = yield from self.statement(stmt, f)
            if sig is not None:
                return sig
        if (where, len(stmts)) in gaps:
            self.hit(gaps[where, len(stmts)])
        return None

    def statement(self, s, f):
        self.tick()
        mark = self.side.nodes.get(id(s))
        if mark is not None and (self.wary or id(s) not in self.side.partial):
            self.hit(mark)
        out = getattr(self, "s_" + s.__class__.__name__, self.unsupported)(s, f)
        if type(out) is GeneratorType:
            out = yield from out
        if self.wary:
            self.ran.add(id(s))
            if out is None:
                self.passed.add(id(s))
        return out

    def passing(self, items, i):
        """Control is between two operands of an expression, or behind the last one."""
        place = id(items), i
        if place in self.side.gaps and (self.wary or place not in self.side.partial):
            self.hit(self.side.gaps[place])

    def arrive(self, table, node):
        """A changed place that receives a value, or the operator of an update, is reached now."""
        if id(node) in table:
            self.hit(table[id(node)])

    def unsupported(self, node, f):
        raise Stop(f"unsupported {type(node).__name__}")

    def s_Pass(self, s, f):
        return None

    s_Global = s_Nonlocal = s_Pass

    def s_Expr(self, s, f):
        yield from self.ev(s.value, f)

    def s_Return(self, s, f):
        value = NONE if s.value is None else (yield from self.ev(s.value, f))
        return ("return", value)

    def s_Break(self, s, f):
        return ("break", None)

    def s_Continue(self, s, f):
        return ("continue", None)

    def s_Assign(self, s, f):
        value = yield from self.ev(s.value, f)
        if id(s) in self.side.after:  # another target for the same value
            self.hit(self.side.after[id(s)])
        for target in s.targets:
            yield from self.assign(target, value, f)

    def s_AnnAssign(self, s, f):
        if f.kind == "class":
            f.cls.meta.setdefault("annotations", []).append(
                (s.target.id if isinstance(s.target, ast.Name) else None, s)
            )
        if s.value is not None:
            yield from self.assign(s.target, (yield from self.ev(s.value, f)), f)
        elif not isinstance(s.target, ast.Name):  # its owner and index run, the store does not
            yield from self.ev(s.target.value, f)
            if isinstance(s.target, ast.Subscript):
                yield from self.ev(s.target.slice, f)
        if self.wary and f.kind != "function" and not self.world.postponed(f.module.path):
            yield from self.annotation(s.annotation, id(s) in self.side.startup, f)

    def annotation(self, node, changed, f):
        """Annotations of a definition run with it unless the file postpones them.

        A plain type expression runs no project code, unless a class changes what its operators do.
        """
        plainly = all(isinstance(x, TYPING) for x in ast.walk(node)) and self.world.quiet(node)
        if changed or not plainly or not self.world.leads.isdisjoint(TYPED):
            yield from self.ev(node, f)
            return
        saved = self.dirty
        for x in ast.walk(node):
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load):
                self.load(x.id, f, x)
        self.dirty = saved

    def s_AugAssign(self, s, f):
        t = s.target
        if isinstance(t, ast.Name):
            left = self.load(t.id, f, t)
            right = yield from self.ev(s.value, f)
            self.arrive(self.side.after, s)
            value = yield from self.augment(left, s.op, right, s)
            self.store(t.id, value, f)
        elif isinstance(t, ast.Attribute):
            owner = yield from self.ev(t.value, f)
            left = yield from self.getattr(owner, t.attr, t)
            right = yield from self.ev(s.value, f)
            self.arrive(self.side.after, s)
            value = yield from self.augment(left, s.op, right, s)
            yield from self.setattr(owner, t.attr, value, t)
        else:
            owner = yield from self.ev(t.value, f)
            index = yield from self.ev(t.slice, f)
            left = yield from self.getitem(owner, index, t)
            right = yield from self.ev(s.value, f)
            self.arrive(self.side.after, s)
            value = yield from self.augment(left, s.op, right, s)
            yield from self.setitem(owner, index, value, t)

    @staticmethod
    def changed(v):
        """Earlier answers about an untracked object and what holds it no longer count."""
        while type(v) is Unknown:
            v.renew()
            v = v.known.get("owner")

    def augment(self, left, op, right, node):
        self.unsure(left, f"__i{SPECIAL[type(op)]}__")
        self.changed(left)
        if type(left) is Seq and left.kind == "list" and isinstance(op, ast.Add):
            if type(right) is Inst:
                out = yield from self.ask(right, "__radd__", [left], node)
                if out is not MISSING and not declined(out):
                    return out
            yield from self.native(left, "extend", Args([right]), {}, node, None)
            return left
        if type(left) is Map and left.kind == "dict" and isinstance(op, ast.BitOr):
            self.since("dict.__ior__", "TypeError", node)
            yield from self.native(left, "update", Args([right]), {}, node, None)
            return left
        if type(left) is Map or type(left) is Seq and left.kind in ("list", "set"):
            self.wrote(left)
            self.effects += 1
            out = yield from self.binary(left, op, right, node)
            if type(out) is not type(left):
                raise Stop("untracked update of a container")
            left.items, left.open = out.items, out.open
            self.refresh(left)
            return left
        if type(left) is Inst:
            out = yield from self.ask(left, f"__i{SPECIAL[type(op)]}__", [right], node)
            if out is not MISSING and not declined(out):
                return out
        return (yield from self.binary(left, op, right, node))

    def s_Delete(self, s, f):
        self.effects += 1
        for i, t in enumerate(s.targets):
            self.passing(s.targets, i)
            self.arrive(self.side.nodes, t)
            if isinstance(t, ast.Name):
                self.unbind(t.id, f, t)
            elif isinstance(t, ast.Subscript):
                owner = yield from self.ev(t.value, f)
                index = yield from self.ev(t.slice, f)
                if type(owner) is Inst:
                    yield from self.special(owner, "__delitem__", [index], t)
                else:
                    yield from self.native(owner, "__delitem__", Args([index]), {}, t, f)
            elif isinstance(t, ast.Attribute):
                owner = yield from self.ev(t.value, f)
                self.arrive(self.side.after, t)
                yield from self.delattr(owner, t.attr, t)
            else:
                raise Stop("unsupported delete target")
        self.passing(s.targets, len(s.targets))

    def s_If(self, s, f):
        value = yield from self.ev(s.test, f)
        truth = yield from self.truth(value, s.test)
        if truth is None:
            branches = [*s.body, *s.orelse]
            if all(self.quiet(x) for x in branches) and not self.marked(s):
                self.havoc(branches, f)
                return None
            truth = self.decide(value, s.test)
        return (yield from self.block(s.body if truth else s.orelse, f))

    def marked(self, s):
        gaps = self.side.gaps
        return any((id(b), i) in gaps for b in (s.body, s.orelse) for i in range(len(b) + 1))

    def decide(self, value, node):
        """Consume one branch choice and remember it on the tested value."""
        pick = self.choose("condition") == 0
        while type(value) is Unknown:
            value.known["truth"] = pick
            if "release" in value.known:
                answer = value.known["release"]
                self.releases = [x for x in self.releases if answer(x) is pick]
            if value.link is None:
                break
            target, known, fact, positive = value.link
            pick = known[fact] = pick == positive
            if fact != "truth" or target.known is not known:
                break
            value = target
        return self.taken[-1][0] == 0

    def havoc(self, stmts, f):
        """Forget every name and container that these statements could update."""
        widened, stored = set(), {}
        for s in stmts:
            for n, handed in self.world.uses(s):
                if isinstance(n, ast.ExceptHandler):
                    if n.name:
                        stored[n.name] = None
                    continue
                if isinstance(n.ctx, ast.Del) and self.wary:
                    raise Stop("name deleted in a repeated body")
                if not isinstance(n.ctx, ast.Load):
                    stored[n.id] = None
                if handed:
                    try:
                        self.loosen(self.load(n.id, f, n), widened)
                    except Raised:
                        pass
        for name in stored:
            self.store(name, Unknown(), f)
        return widened

    def skippable(self, s, f):
        """Skipping this loop leaves no name unbound that running it would bind."""
        names = {
            n.id
            for part in (s.test if isinstance(s, ast.While) else s.target, *s.body)
            for n in ast.walk(part)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
        }
        table = f.module.ns if f.kind == "module" else f.names
        return not self.wary or names <= table.keys()

    def repeat(self, stmts, f, widened):
        """One arbitrary iteration. Anything it changes was widened or is its own."""
        entry = self.repeated(widened)
        try:
            return (yield from self.block(stmts, f))
        finally:
            self.ended(entry)

    def repeated(self, widened=()):
        """Open a repetition. A suspended generator keeps its own open for its consumer."""
        entry = next(CLOCK), {*widened, *map(id, self.running)}, len(self.taken)
        self.loops.append(entry)
        return entry

    def ended(self, entry):
        if entry[0] in self.spent:
            self.spent.discard(entry[0])
            if not self.closing:
                raise Stop("open-ended iterator resumed")
        elif entry in self.loops:
            self.loops.remove(entry)

    def widen(self, v, origin):
        """Forget what an object holds and return what it held."""
        t, held = type(v), []
        if t is Seq:
            held += v.items
            if v.kind not in ("tuple", "frozenset"):
                v.items, v.open = [], v.open | origin
        elif t is Map:
            held += [*contents(v.items), v.factory]
            v.items, v.open = {}, v.open | origin
        elif t is Inst and v.cls.style != "enum":
            held += [*v.fields.values(), v.data]
            v.fields = {k: drawn((), origin) for k in v.fields}
            v.open |= origin
        elif t is Unknown:
            v.renew()
        if id(v) in self.views:
            held += self.views[id(v)]
        return held

    def loosen(self, v, seen):
        """A repeated body may store any project value in what this object can reach."""
        pending = [v]
        while pending:
            v = pending.pop()
            if v is not None and id(v) not in seen:
                seen.add(id(v))
                pending += self.widen(v, 1)

    def escape(self, *values):
        """Outside code may have changed all that it can reach from these, and run their code.

        It can only store what it made or received, and that was recorded. Project code that it
        runs may store anything, so whatever such code rebinds becomes fully undecided.
        """
        pending, seen, holders, stores = list(values), set(), [], set()
        while pending:
            v = pending.pop()
            if v is None or id(v) in seen:
                continue
            seen.add(id(v))
            self.tick()
            t = type(v)
            if t in (Seq, Map, Inst):
                held = self.widen(v, OUTSIDE)
                pending += held
                self.lurk("state behind a callback", *held)
                if t is Inst:
                    pending.append(v.cls)
            elif t is Klass and v.node is not None:
                holders.append(v)
                pending += [*v.mro[1:], *v.ns.values()]
            elif t is Mod:
                if v.path in self.side.trees:
                    holders.append(v)
                pending += v.ns.values()
            elif t is Func:
                pending += [*v.defaults.values(), *v.fields.values()]
                stores |= self.world.body(v.node)[2]
                found = self.mentioned(v, holders)
                self.lurk("state behind a callback", *found)
                pending += found
            elif t is Method:
                pending += [v.func, v.self]
            elif t in (Native, Super):
                pending.append(v.self)
            elif t is Wrapper:
                pending += contents(v.parts)
            elif t is Mock:
                pending += contents(v.fields)
            elif t in (Gen, Iter):
                pending += v.source or ()
        for holder in holders:
            named = stores
            if ("*", False) in stores:
                named = [(name, False) for name in holder.ns if name[:2] != "__"]
            for name, own in named:
                old = holder.ns.get(name)
                if type(old) not in (Func, Wrapper, Klass, Mod) and (old is not None or not own):
                    holder.ns[name] = Unknown()

    def voiced(self, values, depth=2):
        """A library call that only reads still runs the text and path methods of an object."""
        for v in values:
            if type(v) is Inst:
                look = self.find if self.wary else lambda *of: self.locate(*of)[0]
                found = [look(v.cls, name) for name in SPOKEN]
                for fn in {id(x[0]): x[0] for x in found if x and type(x[0]) is Func}.values():
                    _, attrs, stores, *_ = self.world.body(fn.node)
                    self.escape(fn, *(x for a, x in v.fields.items() if a in attrs))
                    for name, _ in stores:
                        if name in v.fields:
                            v.fields[name] = Unknown()
            elif depth and type(v) is Seq:
                self.voiced(v.items, depth - 1)
            elif depth and type(v) is Map:
                self.voiced([x for pair in v.items.values() for x in pair], depth - 1)

    def mentioned(self, fn, holders):
        """Outer values that a function can use. Names that it rebinds are forgotten."""
        loads, attrs, _, rebound, modules = self.world.body(fn.node)
        if not (loads | attrs).isdisjoint(("exec", "eval", "__import__", "import_module")) or (
            "modules" in attrs and "sys" in loads
        ):
            raise Stop("dynamic code in a received function")
        around = [m for m in self.modules.values() if m.name.rpartition(".")[2] in modules]
        for name in sorted(modules.difference(m.name.rpartition(".")[2] for m in around)):
            self.awaited.setdefault(name, {})[id(fn)] = fn
        if "globals" in loads:
            around.append(fn.module)
        holders += around
        out = [x for m in around for a, x in m.ns.items() if a in attrs or "*" in attrs]
        for name in sorted(loads):
            g = fn.outer
            while g is not None and name not in g.names:
                g = g.outer
            table = fn.module.ns if g is None else g.names
            value = table.get(name)
            if name in rebound:
                table[name] = Unknown()
            if type(value) is Mod:
                holders.append(value)
                out += [x for a, x in value.ns.items() if a in attrs or "*" in attrs]
            else:
                out.append(value)
        return out

    def s_While(self, s, f):
        count, vague = 0, False
        while True:
            self.tick()
            value = yield from self.ev(s.test, f)
            truth = yield from self.truth(value, s.test)
            if truth is None:
                if vague:
                    break
                if all(map(self.quiet, s.body)) and not self.marked(s) and self.skippable(s, f):
                    self.havoc(s.body, f)
                    break
                if self.choose("loop") == 0:
                    vague = True
                    widened = self.havoc([*s.body, ast.Expr(s.test)], f)
                else:
                    break
            elif not truth:
                break
            count += 1
            if count > LIMITS["loop"]:
                raise Stop("loop limit")
            if vague:
                sig = yield from self.repeat(s.body, f, widened)
            else:
                sig = yield from self.block(s.body, f)
            if sig is not None and sig[0] == "break":
                return None
            if sig is not None and sig[0] == "return":
                return sig
        return (yield from self.block(s.orelse, f))

    def s_For(self, s, f):
        before = next(CLOCK)
        it = yield from self.iter((yield from self.ev(s.iter, f)), s.iter, s)
        if type(it) is Vague:
            still = all(map(self.quiet, [s.target, *s.body])) and not self.marked(s)
            if still and self.skippable(s, f):
                names = [n.id for n in ast.walk(s.target) if isinstance(n, ast.Name)]
                old = {n: self.load(n, f, s.target) for n in names} if self.wary else {}
                yield from self.assign(s.target, it.element(), f)
                for n, value in old.items():
                    self.store(n, either(value, self.load(n, f, s.target)), f)
                self.havoc(s.body, f)
            elif self.choose("loop") == 0:
                widened = self.havoc(s.body, f)
                yield from self.assign(s.target, it.element(), f)
                sig = yield from self.repeat(s.body, f, widened)
                if sig is not None and sig[0] == "break":
                    return None
                if sig is not None and sig[0] == "return":
                    return sig
            return (yield from self.block(s.orelse, f))
        count, mark = 0, next(CLOCK)
        while True:
            value = yield from self.pull(it, s)
            if value is END:
                break
            count += 1
            if count > LIMITS["loop"]:
                raise Stop("loop limit")
            if self.open_since(mark):
                widened = self.havoc(s.body, f)
                yield from self.assign(s.target, value, f)
                sig = yield from self.repeat(s.body, f, widened)
            else:
                yield from self.assign(s.target, value, f)
                sig = yield from self.block(s.body, f)
            if sig is not None and sig[0] != "continue":
                if isinstance(s.iter, ast.Call) and it.born > before:
                    self.close(it, s)
                return None if sig[0] == "break" else sig
        return (yield from self.block(s.orelse, f))

    s_AsyncFor = s_For

    def s_Raise(self, s, f):
        if s.exc is None:
            g = f
            while g is not None and g.handling is None:
                g = g.outer if g.kind == "comp" else None
            if g is None:
                raise Stop("unresolved active exception")
            raise g.handling
        value = yield from self.ev(s.exc, f)
        self.arrive(self.side.after, s)
        cause = None if s.cause is None else (yield from self.ev(s.cause, f))
        if type(value) in (Klass, Extern):
            value = yield from self.call(value, Args(), {}, s, f)
        if type(cause) is Klass:
            cause = yield from self.call(cause, Args(), {}, s, f)
        if type(cause) in (Seq, Map) or type(cause) is Const and cause.value is not None:
            self.throw("TypeError", s)
        if cause is not None and type(value) is Inst:
            value.fields["__cause__"] = cause
        if type(value) not in (Inst, Unknown):
            self.throw("TypeError", s)
        raise Raised(value, s, self.path)

    def matches(self, value, kind):
        """Does an exception value match one handler expression? None when undecided."""
        if type(kind) is Seq:
            if kind.open:
                return None
            results = [self.matches(value, k) for k in kind.items]
            return True if True in results else None if None in results else False
        if type(value) is Unknown:
            if type(kind) is Klass and kind.native == "BaseException":
                return True
            if type(kind) is Klass and kind.native == "Exception" and value.kind:
                return not value.kind.startswith(("_pytest.outcomes.", "asyncio.CancelledError"))
            if type(kind) is Extern and kind.name == value.kind:
                return True
            return self.subclass(Extern(value.kind), kind) if value.kind in EXTERNAL_BASES else None
        return self.subclass(value.cls, kind)

    def accepts(self, exc, name):
        """Does a handler inside Python, which waits for one exception, take this one?"""
        match = self.matches(exc.value, NATIVE[name])
        if match is None:
            # Without another handler the test just ends when the failure is of another kind.
            alone = self.wary and not self.followed() and not self.expecting
            match = alone or self.choose("exception") == 0
        return match

    def followed(self):
        """Can project code still run after a failure at this point?"""
        if self.catching or self.cleanups or self.later is not None and self.later():
            return True
        return any(not g.done and g not in self.running and lingers(g) for g in self.suspended)

    def subclass(self, cls, kind):
        if type(kind) is Seq:
            results = [self.subclass(cls, k) for k in kind.items]
            return True if True in results else None if None in results or kind.open else False
        if type(kind) is Unknown or type(cls) is Unknown:
            return None
        if type(cls) is Extern:
            if type(kind) is Extern and kind.name in PLATFORM and cls.name.startswith("pathlib."):
                return None
            if type(kind) is Extern and kind.name == cls.name:
                return True
            bases = EXTERNAL_BASES.get(cls.name)
            if type(kind) is Klass:
                if kind.native == "object":
                    return True
                return None if bases is None or not kind.native else kind.native in bases
            if type(kind) is Extern:
                if bases is not None and kind.name in bases:
                    return True
                return self.protocol(None, kind, cls.name) if bases is not None else None
            return None
        if type(cls) is not Klass:
            return None
        if type(kind) is Klass:
            if united(cls, kind):
                return None
            if kind in cls.mro:
                return True
            for c in kind.mro:
                if type(c) is Klass and "__subclasshook__" in c.ns:
                    self.expose(c.ns["__subclasshook__"], "class test")
                    return None
            if operation_library.registers(kind):
                self.consult(kind, "register()")
            if kind.meta.get("registered") or any(
                type(c) is Extern and c.name in STRUCTURAL for c in kind.mro
            ):
                self.sought(cls, kind)
                return None
            opaque = [c for c in cls.mro if type(c) is not Klass]
            if not opaque:
                return False if not cls.opaque else None
            names = [
                b for c in opaque if type(c) is Extern for b in EXTERNAL_BASES.get(c.name, "?")
            ]
            return True if kind.native in names else None if "?" in names else False
        if type(kind) is Extern:
            self.sought(cls, kind)
            if any(type(c) is Extern and c.name == kind.name for c in cls.mro):
                return True
            for c in cls.mro:
                if type(c) is Extern:
                    known = EXTERNAL_BASES.get(c.name)
                    if known is None:
                        return None
                    if kind.name in known:
                        return True
            return self.protocol(cls, kind, None)
        return None

    def examined(self, cls, kind):
        """Until Python 3.11 a protocol reads its members from the object, which can run code."""
        hosts = [c for c in kind.mro if type(c) is Klass] if type(kind) is Klass else []
        if not hosts or not any(type(c) is Extern and c.name in STRUCTURAL for c in kind.mro):
            return
        names = {n for c in hosts for n in (*c.ns, *(x for x, _ in c.meta.get("annotations", ())))}
        own = [c.ns.get(n) for c in cls.mro if type(c) is Klass for n in names if n != "__init__"]
        if self.locate(cls, "__getattr__")[0] or any(type(x) in (Wrapper, Inst) for x in own):
            raise Stop("protocol that reads members")

    def sought(self, cls, kind):
        """A type test against an abstract class or a protocol looks for methods in the class."""
        if not self.wary:
            return
        if type(kind) is Klass:
            places = [c for c in (*cls.mro, *kind.mro) if type(c) is Klass]
            names = {n for c in kind.mro if type(c) is Klass for n in (*c.ns, *c.absent)}
        else:
            places = [c for c in cls.mro if type(c) is Klass]
            names = operation_library.sought(kind.name)
        for c in places:
            for name in (*c.taint, *c.absent):
                if names is None or name in names:
                    self.find(c, name)

    def protocol(self, cls, kind, external):
        top, _, name = kind.name.rpartition(".")
        natives = {c.native for c in cls.mro if type(c) is Klass and c.native} if cls else set()
        if top in ("collections.abc", "typing", "numbers", "collections") and name in PROTOCOLS:
            if cls is None:
                return None
            own = natives - {"object"} or natives
            if own & PROTOCOLS[name] and (cls.native or name != "Hashable"):
                return True
            return False if cls.native else None
        if kind.name in STRUCTURAL or top in ("typing", "collections.abc", "numbers"):
            return None
        if (self.wary or natives - {"object"}) and not operation_library.fixed(kind.name):
            return None  # it may be another name of a known class
        if external is None and cls.opaque:
            return None
        if not operation_library.fixed(kind.name):
            self.assume("external", "class test")
        return False

    def instance(self, v, kind):
        if type(kind) is Inst:
            raise Stop("class test against an object")
        if type(kind) is Seq:
            results = [self.instance(v, k) for k in kind.items]
            return True if True in results else None if None in results or kind.open else False
        if type(kind) is Extern and kind.name == "types.NoneType":
            return type(v) is not Inst and (typename(v) == "NoneType" if typename(v) else None)
        if type(v) is Inst:
            self.examined(v.cls, kind)
            out = self.subclass(v.cls, kind)
            hooks = (self.find(v.cls, name) for name in ("__class__", "__getattribute__"))
            if out is not True and any(h and type(h[0]) in (Func, Wrapper) for h in hooks):
                raise Stop("object that gives another class")
            return out
        if type(v) is Host:
            if type(kind) is Extern and kind.name.startswith("ast."):
                host = getattr(ast, kind.name[4:], None)
                return isinstance(v.node, host) if isinstance(host, type) else None
            return False
        if type(v) is Mock:
            return None
        name = typename(v)
        if name is None:
            if type(kind) is Klass and kind.native == "object":
                return True
            return getattr(v, "known", {}).get(("is", content(kind)))
        if name in NATIVE and "." not in name:
            return self.subclass(NATIVE[name], kind)
        return self.subclass(Extern(name), kind)

    def s_Try(self, s, f):
        sig = None
        pending = None
        # The last clause also runs after a failure, and a complete path has to follow it there.
        catching = bool(s.handlers) or self.wary and bool(s.finalbody)
        self.catching += catching
        self.tries.append(accepted(s.handlers, f.module.ns))
        guard = any(map(general, s.handlers))
        self.guarded += guard
        lacking = any("AttributeError" in ast.dump(h.type) for h in s.handlers if h.type)
        self.lacking += lacking
        # A complete path has to hold without the distribution too. An arrival may lean on it.
        if self.wary:
            edited = guard
        else:
            edited = guard and self.world.edited(s.handlers)
        self.optional += edited
        try:
            sig = yield from self.block(s.body, f)
        except Raised as exc:
            pending = exc
        finally:
            self.guarded -= guard
            self.lacking -= lacking
            self.optional -= edited
            self.catching -= catching
            self.tries.pop()
        if pending is not None:
            exc, pending = pending, None
            try:
                chosen = yield from self.handler(s, exc, f)
                if chosen is None:
                    pending = exc
                else:
                    self.arrive(self.side.after, chosen)
                    if chosen.name:
                        self.store(chosen.name, exc.value, f)
                    saved, f.handling = f.handling, exc
                    self.caught.append(exc.value)
                    try:
                        sig = yield from self.block(chosen.body, f)
                    finally:
                        self.caught.remove(exc.value)
                        f.handling = saved
                        if chosen.name:
                            self.unbind(chosen.name, f)
            except Raised as inner:
                pending = inner
        elif sig is None and s.orelse:
            try:
                sig = yield from self.block(s.orelse, f)
            except Raised as inner:
                pending = inner
        if s.finalbody or (id(s.finalbody), 0) in self.side.gaps:
            final = yield from self.block(s.finalbody, f)
            if final is not None:
                return final
        if pending is not None:
            raise pending
        return sig

    def handler(self, s, exc, f):
        gaps = self.side.gaps
        for i, h in enumerate(s.handlers):
            if (id(s.handlers), i) in gaps:
                self.hit(gaps[id(s.handlers), i])
            mark = self.side.nodes.get(id(h))
            if mark is not None:
                self.hit(mark)
            if h.type is None:
                return h
            kind = yield from self.ev(h.type, f)
            for k in kind.items if type(kind) is Seq and kind.kind == "tuple" else [kind]:
                if type(k) not in (Klass, Extern, Unknown):
                    self.throw("TypeError", h)
            match = self.matches(exc.value, kind)
            if match is None:
                match = self.choose("exception") == 0
            if match:
                self.guards.append((self.path, exc, h))
                return h
        if (id(s.handlers), len(s.handlers)) in gaps:
            self.hit(gaps[id(s.handlers), len(s.handlers)])
        return None

    def s_With(self, s, f):
        return (yield from self.context(s, 0, f))

    s_AsyncWith = s_With

    def context(self, s, i, f):
        self.passing(s.items, i)
        if i == len(s.items):
            return (yield from self.block(s.body, f))
        item = s.items[i]
        manager = yield from self.ev(item.context_expr, f)
        form = "__a" if isinstance(s, ast.AsyncWith) else "__"
        value = yield from self.enter(manager, form, item.context_expr, f)
        sig = pending = None
        catches = (
            type(manager) is Inst
            or type(manager) is Wrapper
            and manager.kind in ("cm", "suppress")
            or type(manager) is Unknown
            and manager.kind not in RELEASING
        )
        self.catching += catches
        # A manager that can swallow a failed import decides about it like a handler.
        guard = catches
        if guard and type(manager) is Wrapper and manager.kind == "suppress":
            guard = any(map(spares, manager.parts["kinds"]))
        self.guarded += guard
        self.optional += guard and self.wary
        try:
            self.arrive(self.side.after, item)
            if item.optional_vars is not None:
                yield from self.assign(item.optional_vars, value, f)
            sig = yield from self.context(s, i + 1, f)
        except Raised as exc:
            pending = exc
        finally:
            self.catching -= catches
            self.guarded -= guard
            self.optional -= guard and self.wary
        swallowed = yield from self.exit(manager, form, pending, item.context_expr, f)
        if pending is not None and not swallowed:
            raise pending
        return sig

    def enter(self, m, form, node, f):
        if type(m) is Wrapper:
            return (yield from operation_library.enter(self, m, node, f))
        if type(m) is Inst:
            if not m.cls.opaque and self.find(m.cls, f"{form}exit__") is None:
                self.throw("TypeError", node)
            out = yield from self.ask(m, f"{form}enter__", [], node)
            if out is not MISSING:
                return (yield from self.await_(out, node)) if form == "__a" else out
            if not m.cls.opaque:
                self.throw("TypeError", node)
        if type(m) is Mock:
            return operation_library.special(self, m, f"{form}enter__", node)
        if type(m) in (Unknown, Inst):
            if lacks(m, f"{form}enter__"):
                self.throw("TypeError", node)
            self.unsure(m, "__enter__", "__exit__", "__aenter__", "__aexit__")
            self.assume("opaque", "context manager")
            if type(m) is Inst or not plain(m):
                return Unknown()
            return foreign(m.kind)
        raise Stop("unsupported context manager")

    def exit(self, m, form, exc, node, f):
        if type(m) is Wrapper:
            return (yield from operation_library.leave(self, m, exc, node, f))
        if type(m) is Inst:
            args = [NONE] * 3
            if exc is not None:
                args = [self.type(exc.value), exc.value, Unknown("traceback")]
            out = yield from self.ask(m, f"{form}exit__", args, node)
            if out is not MISSING:
                if form == "__a":
                    out = yield from self.await_(out, node)
                truth = yield from self.truth(out, node)
                if truth is None and exc is not None:
                    raise Stop("undecided exception suppression")
                return bool(truth)
        if type(m) is Mock and m.kind != "undecided":
            out = operation_library.special(self, m, f"{form}exit__", node, FALSE)
            truth = yield from self.truth(out, node)
            if truth is not None:
                return truth
        if exc is None or type(m) is Unknown and m.kind in RELEASING:
            return False
        return self.choose("suppressed exception") == 1

    def s_Assert(self, s, f):
        value = yield from self.ev(s.test, f)
        truth = yield from self.truth(value, s.test)
        told = self.wary and s.msg is not None and not isinstance(s.msg, ast.Constant)
        fails = told or self.catching or self.expects("AssertionError")
        if truth is None and (fails or self.wary and self.followed()):
            truth = self.decide(value, s.test)
        if truth is None and self.lenient:  # the test may fail and still be fine
            truth = self.decide(value, s.test)
        if truth is None:
            self.assume("assertion", "undecided")
        elif not truth:
            self.rendered("AssertionError")
            if s.msg is not None:
                yield from self.ev(s.msg, f)
            self.throw("AssertionError", s)

    def s_Import(self, s, f):
        if "builtins.__import__" in self.overrides:
            raise Stop("import function replaced")
        for a in s.names:
            mod = self.load_module(a.name, f.module.path, s)
            top, *rest = a.name.split(".")
            if rest and (a.asname is None or type(mod) is Mod):
                mod = self.load_module(top, f.module.path, s)
                # With `as` Python reads each part from its package, where a value can hide it.
                for part in rest if a.asname else ():
                    mod = self.member(mod, part, f.module.path, s)
            self.store(a.asname or top, mod, f)

    def s_ImportFrom(self, s, f):
        if s.module == "__future__":
            return
        if "builtins.__import__" in self.overrides:
            raise Stop("import function replaced")
        if s.level:
            mod = self.relative(s, f)
        else:
            mod = self.load_module(s.module, f.module.path, s)
        for a in s.names:
            if a.name == "*":
                self.star(mod, f, s)
                # No static list names what this binds, so a changed one can never be cleared.
                self.effects += id(s) in self.side.startup
                continue
            saved, self.dirty = self.dirty, None
            value = self.member(mod, a.name, f.module.path, s)
            self.fresh[a.asname or a.name], self.dirty = self.dirty, saved
            self.store(a.asname or a.name, value, f)

    def star(self, mod, f, node):
        if type(mod) is Extern:
            self.imported.add(f"{mod.name}.*")
            names = operation_exports.public(mod.name)
            if names is not None:
                for name in names:
                    self.store(name, self.external(f"{mod.name}.{name}"), f)
                return
        if type(mod) is not Mod or mod.open:
            # Any name that is bound so far can be replaced by an unseen one. The runner is
            # assumed to collect this test, so an outside name does not replace a test.
            self.assume("collection", "outside star import")
            for name, value in list(f.module.ns.items()):
                if not name.startswith(("_", "test", "Test")):
                    f.module.ns[name] = drawn([value], OUTSIDE)
            f.module.open |= OUTSIDE
        if type(mod) is not Mod:
            return
        names = [n for n in mod.ns if not n.startswith("_")]
        if "__all__" in mod.ns:
            try:
                names = list(python(mod.ns["__all__"]))
            except ValueError:
                raise Stop("untracked export list") from None
        listed = mod.taint.get("__all__")
        for name in names:
            self.store(name, self.member(mod, name, f.module.path, node), f)
            self.fresh[name] = mod.taint.get(name) or listed
        f.module.open |= mod.open

    def s_FunctionDef(self, s, f):
        symbol = f.cls.qual + "." if f.kind == "class" else ""
        if f.kind == "function":
            symbol = f.func.qual + "."
        fn = Func(s, f if f.kind != "class" else f.outer, f.module, symbol + title(s))
        fn.name = title(s)
        fn.owner = f.cls if f.kind == "class" else None
        decorators = []
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, f)))
        yield from self.defaults(fn, s, f)
        if self.wary and not self.world.postponed(f.module.path):
            a, changed = s.args, id(s) in self.side.described
            for p in (*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg):
                if p is not None and p.annotation is not None:
                    yield from self.annotation(p.annotation, changed, f)
            if s.returns is not None:
                yield from self.annotation(s.returns, changed, f)
        value = fn
        for d, node in zip(reversed(decorators), reversed(s.decorator_list), strict=True):
            value = yield from self.decorate(d, value, node, f)
        if f.kind == "class":
            f.names[s.name] = value
        else:
            self.store(s.name, value, f)

    s_AsyncFunctionDef = s_FunctionDef

    def decorate(self, d, value, node, f):
        if type(d) is Unknown and type(value) is Klass:
            self.expose(value, "class decorator")
            self.assume("external", "class decorator")
            value.opaque = True
            return value
        out = yield from self.call(d, Args([value]), {}, node, f)
        if type(out) is Unknown:
            if type(value) is Klass:
                self.assume("external", "class decorator")
                value.opaque = True
                return value
            out.known["decorated"] = value, ast.unparse(node)[:80]
        return out

    def defaults(self, fn, s, f):
        a = s.args
        params = [*a.posonlyargs, *a.args]
        pairs = [*zip(params[len(params) - len(a.defaults) :], a.defaults, strict=True)]
        pairs += [(p, d) for p, d in zip(a.kwonlyargs, a.kw_defaults, strict=True) if d]
        for p, d in pairs:
            saved, self.dirty, effects = self.dirty, None, self.effects
            fn.defaults[p.arg] = yield from self.ev(d, f)
            if self.dirty is not None:
                fn.tainted[p.arg] = self.dirty
                if self.wary and self.effects != effects:
                    self.active.setdefault(self.dirty.hunk, self.dirty)
            self.dirty = saved

    def s_ClassDef(self, s, f):
        decorators = []
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, f)))
        bases = Args()
        for b in s.bases:
            if isinstance(b, ast.Starred):
                raise Stop("dynamic class bases")
            bases.append((yield from self.ev(b, f)))
            if type(bases[-1]) not in (Klass, Extern, Unknown):
                raise Stop("class base that is no class")
        kept = [b for i, b in enumerate(bases) if not self.implied(i, bases, s.bases)]
        bases = Args(kept)
        prefix = f.cls.qual + "." if f.kind == "class" else ""
        if f.kind == "function":
            prefix = f.func.qual + "."
        cls = Klass(title(s), bases, module=f.module, qual=prefix + title(s), node=s)
        options = {}
        for k in s.keywords:
            value = yield from self.ev(k.value, f)
            if k.arg == "metaclass":
                if type(value) is Klass and value.native == "type":
                    continue
                if type(value) is Extern and value.name in ("abc.ABCMeta", "enum.EnumMeta"):
                    cls.meta["abc"] = value.name == "abc.ABCMeta"
                    continue
                if type(value) not in (Extern, Unknown):
                    raise Stop("project metaclass")
                cls.opaque = True
            elif k.arg is None:
                raise Stop("dynamic class keywords")
            else:
                options[k.arg] = value
        self.linearize(cls)
        cls.absent = self.side.absent.get((f.module.path, cls.qual), {})
        outer = f if f.kind != "class" else f.outer
        frame = Frame("class", outer, f.module, scope=self.world.scope(s), cls=cls)
        frame.names["__module__"] = Const(f.module.name)
        # The qualified name of a local definition also mentions `<locals>`.
        local = outer.kind != "module"
        frame.names["__qualname__"] = Unknown("str") if local else Const(cls.qual)
        if ast.get_docstring(s, clean=False) is not None:
            frame.names["__doc__"] = Const(ast.get_docstring(s, clean=False))
        self.told(cls, s)
        saved = self.dirty
        sig = yield from self.toplevel(s.body, frame)
        self.dirty = saved or self.dirty
        if sig is not None:
            raise Stop("class control flow")
        cls.ns = frame.names
        yield from operation_library.finish_class(self, cls, s)
        for name, value in list(cls.ns.items()):
            if type(value) is Inst:
                yield from self.ask(value, "__set_name__", [cls, Const(name)], s)
        if "__del__" in cls.ns:
            entry = ("function", f.module.path, f"{cls.qual}.__del__")
            self.leave(entry, "object release", getattr(cls.ns["__del__"], "node", s))
        for c in cls.mro[1:]:
            if type(c) is not Klass and not (
                type(c) is Extern and c.name.partition(".")[0] in operation_library.STDLIB
            ):
                self.expose(cls, "outside base class")
                break
        for c in cls.mro[1:]:
            if type(c) is Klass and "__init_subclass__" in c.ns:
                hook = c.ns["__init_subclass__"]
                if type(hook) is Wrapper:
                    hook = hook.parts["fn"]
                yield from self.call(hook, Args([cls]), options, s, f)
                break
        value = cls
        for d, node in zip(reversed(decorators), reversed(s.decorator_list), strict=True):
            value = yield from self.decorate(d, value, node, f)
        if f.kind == "class":
            f.names[s.name] = value
        else:
            self.store(s.name, value, f)

    @staticmethod
    def implied(i, bases, nodes):
        """`Generic[T]` leaves the bases when a later subscripted base already brings it."""
        return (
            type(bases[i]) is Extern
            and bases[i].name == "typing.Generic"
            and isinstance(nodes[i], ast.Subscript)
            and any(isinstance(n, ast.Subscript) for n in nodes[i + 1 :])
        )

    def linearize(self, cls):
        """C3 over tracked bases. Untracked bases stay as single opaque entries."""
        sequences = []
        for b in cls.bases:
            if type(b) is Klass:
                sequences.append(list(b.mro))
                cls.opaque |= b.opaque
            elif type(b) is Extern:
                sequences.append([b])
                if b.name not in operation_library.CLEAR_BASES:
                    cls.opaque = True
            else:
                cls.opaque = True
        sequences.append([b for b in cls.bases if type(b) in (Klass, Extern)])

        def same(a, b):
            return a is b or (type(a) is type(b) is Extern and a.name == b.name)

        out = [cls]
        while any(sequences):
            sequences = [q for q in sequences if q]
            for q in sequences:
                if not any(same(q[0], x) for other in sequences for x in other[1:]):
                    head = q[0]
                    break
            else:
                raise Stop("inconsistent class order")
            out.append(head)
            sequences = [[x for x in q if not same(x, head)] for q in sequences]
        if not any(type(c) is Klass and c.native == "object" for c in out):
            out.append(NATIVE["object"])
        cls.mro = out

    def assign(self, t, value, f):
        self.arrive(self.side.nodes, t)
        if isinstance(t, ast.Name):
            self.store(t.id, value, f)
        elif isinstance(t, ast.Attribute):
            owner = yield from self.ev(t.value, f)
            self.arrive(self.side.after, t)
            yield from self.setattr(owner, t.attr, value, t)
        elif isinstance(t, ast.Subscript):
            owner = yield from self.ev(t.value, f)
            yield from self.setitem(owner, (yield from self.ev(t.slice, f)), value, t)
        elif isinstance(t, (ast.Tuple, ast.List)):
            star = [i for i, x in enumerate(t.elts) if isinstance(x, ast.Starred)]
            if star:
                value = yield from self.listed(value, t)
            items = yield from self.collect(value, t, None if star else len(t.elts))
            if type(items) is Seq and items.open:
                self.fallible("unpacking", t)
                for x in t.elts:
                    x = x.value if isinstance(x, ast.Starred) else x
                    piece = located(drawn(items.items, items.open), (value,))
                    yield from self.assign(x, piece, f)
                return
            items = self.arranged(items)
            if star:
                before, after = star[0], len(t.elts) - star[0] - 1
                if len(items) < before + after:
                    self.throw("ValueError", t)
                middle = Seq("list", items[before : len(items) - after])
                items = [*items[:before], middle, *items[len(items) - after :]]
            if len(items) != len(t.elts):
                self.throw("ValueError", t)
            for x, v in zip(t.elts, items, strict=True):
                yield from self.assign(x.value if isinstance(x, ast.Starred) else x, v, f)
        else:
            raise Stop("unsupported assignment target")

    def s_Match(self, s, f):
        gaps, where = self.side.gaps, id(s.cases)
        subject = yield from self.ev(s.subject, f)
        for i, case in enumerate(s.cases):
            for mark in (gaps.get((where, i)), self.side.nodes.get(id(case))):
                if mark is not None and (self.wary or id(case) not in self.side.partial):
                    self.hit(mark)
            names = []
            matched = yield from self.pattern(case.pattern, subject, f, names)
            for name, value in names if matched else ():
                self.store(name, value, f)
            if matched and case.guard is not None:
                value = yield from self.ev(case.guard, f)
                matched = yield from self.truth(value, case.guard)
                if matched is None:
                    matched = self.decide(value, case.guard)
            if matched:
                return (yield from self.block(case.body, f))
        if (where, len(s.cases)) in gaps:
            self.hit(gaps[where, len(s.cases)])
        return None

    def pattern(self, p, value, f, names):
        """Does the value match? The names of a pattern are bound once all of it matched."""
        if isinstance(p, ast.MatchAs):
            if p.pattern is not None:
                if not (yield from self.pattern(p.pattern, value, f, names)):
                    return False
            if p.name:
                names.append((p.name, value))
            return True
        if isinstance(p, ast.MatchOr):
            size = len(names)
            for x in p.patterns:
                if (yield from self.pattern(x, value, f, names)):
                    return True
                del names[size:]
            return False
        if isinstance(p, ast.MatchMapping):
            if type(value) is Unknown or type(value) is Inst or getattr(value, "open", False):
                raise Stop("mapping pattern on an untracked subject")
            if type(value) is not Map:
                return False
            rest, found = dict(value.items), []
            for k in p.keys:
                k = key((yield from self.ev(k, f)))
                if k is None:
                    raise Stop("mapping pattern on an untracked key")
                if k not in rest:
                    return False
                found.append(rest.pop(k)[1])
            for x, inner in zip(p.patterns, found, strict=True):
                if not (yield from self.pattern(x, inner, f, names)):
                    return False
            if p.rest:
                names.append((p.rest, Map(rest)))
            return True
        if isinstance(p, ast.MatchValue):
            other = yield from self.ev(p.value, f)
            truth = yield from self.truth(
                (yield from self.compare(ast.Eq(), value, other, p)), p.value
            )
        elif isinstance(p, ast.MatchSingleton):
            truth = self.identical(value, Const(p.value))
        elif isinstance(p, ast.MatchClass) and not p.patterns and not p.kwd_patterns:
            truth = self.instance(value, (yield from self.ev(p.cls, f)))
        else:
            raise Stop("unsupported match pattern")
        return self.choose("pattern") == 0 if truth is None else truth

    # Expressions

    def ev(self, n, f):
        self.tick()
        mark = self.side.nodes.get(id(n))
        if mark is not None:
            self.hit(mark)
        after = self.side.after.get(id(n))
        try:
            out = getattr(self, "e_" + n.__class__.__name__, self.unsupported)(n, f)
            if type(out) is GeneratorType:
                out = yield from out
        except Raised as exc:
            if after is not None and (self.wary or exc.node is n):
                self.hit(after)
            raise
        if after is not None:
            self.hit(after)
        return out

    def e_Constant(self, n, f):
        return Const(n.value)

    def e_Name(self, n, f):
        return current(self.load(n.id, f, n))

    def e_Attribute(self, n, f):
        owner = yield from self.ev(n.value, f)
        return current((yield from self.getattr(owner, n.attr, n)))

    def e_NamedExpr(self, n, f):
        value = yield from self.ev(n.value, f)
        self.store(n.target.id, value, f)
        return value

    def e_Lambda(self, n, f):
        g = f
        while g.kind == "comp":
            g = g.outer
        prefix = f"{(g.cls or g.func).qual}." if g.kind in ("class", "function") else ""
        fn = Func(n, f if f.kind != "class" else f.outer, f.module, prefix + "<lambda>")
        yield from self.defaults(fn, n, f)
        return fn

    def elements(self, nodes, f, spread=None):
        spread = spread or self.spread
        out, vague = [], False
        for i, x in enumerate(nodes):
            self.passing(nodes, i)
            if isinstance(x, ast.Starred):
                items = yield from spread((yield from self.ev(x.value, f)), x)
                vague |= items.open
                out += items.items
            else:
                out.append((yield from self.ev(x, f)))
        self.passing(nodes, len(nodes))
        if len(out) > LIMITS["items"]:
            raise Stop("container limit")
        return out, vague

    def e_List(self, n, f):
        items, vague = yield from self.elements(n.elts, f)
        return Seq("list", items, vague)

    def e_Tuple(self, n, f):
        items, vague = yield from self.elements(n.elts, f)
        return Seq("tuple", items, vague)

    def e_Set(self, n, f):
        items, vague = yield from self.elements(n.elts, f, self.collect)
        for x in items:
            yield from operation_library.hashing(self, x, n)
        self.hashed(*items)
        return operation_library.make_set("set", items, vague)

    def e_Dict(self, n, f):
        out = Map()
        for i, (k, v) in enumerate(zip(n.keys, n.values, strict=True)):
            self.passing(n.values, i)
            if k is None:
                other = self.data((yield from self.ev(v, f)))
                if type(other) is Map:
                    out.items |= other.items
                    out.open |= other.open
                elif type(other) in (Const, Seq, Func, Gen, Iter):
                    self.throw("TypeError", v)
                elif type(other) is Inst:
                    names = yield from self.ask(other, "keys", [], n)
                    if names is MISSING:
                        raise Stop("unsupported mapping expansion")
                    names = yield from self.spread(names, n)
                    for name in [*names.items, *([Unknown()] if names.open else ())]:
                        yield from self.setitem(
                            out, name, (yield from self.getitem(other, name, n)), n
                        )
                else:
                    self.unsure(other, "keys", "__getitem__")
                    self.doubt("unpacking", other)
                    out.open = True
                continue
            k = yield from self.ev(k, f)
            v = yield from self.ev(v, f)
            yield from self.setitem(out, k, v, n)
        self.passing(n.values, len(n.values))
        return out

    def e_JoinedStr(self, n, f):
        parts, values = [], []
        for i, x in enumerate(n.values):
            self.passing(n.values, i)
            value = yield from self.ev(x, f)
            values.append(value)
            parts.append(value.value if type(value) is Const else None)
        self.passing(n.values, len(n.values))
        if None in parts or sum(map(len, parts)) > LIMITS["text"]:
            return self.trail(Unknown("str"), *values)
        return Const("".join(parts))

    def e_FormattedValue(self, n, f):
        value = yield from self.ev(n.value, f)
        spec = EMPTY if n.format_spec is None else (yield from self.ev(n.format_spec, f))
        if n.conversion != -1:
            hook = {115: "__str__", 97: "__ascii__"}.get(n.conversion, "__repr__")
            value = yield from self.text(value, hook, n)
        out = yield from operation_library.field_text(self, value, spec, n)
        return located(out, (value,))

    def e_IfExp(self, n, f):
        value = yield from self.ev(n.test, f)
        truth = yield from self.truth(value, n.test)
        if truth is None:
            if self.quiet(n.body) and self.quiet(n.orelse):
                left = yield from self.ev(n.body, f)
                right = yield from self.ev(n.orelse, f)
                return self.trail(either(left, right), left, right)
            truth = self.decide(value, n.test)
        return (yield from self.ev(n.body if truth else n.orelse, f))

    def e_BoolOp(self, n, f):
        stop = isinstance(n.op, ast.Or)
        value = None
        places = {i for i in range(len(n.values) + 1) if (id(n.values), i) in self.side.gaps}
        self.passing(n.values, 0)
        for i, x in enumerate(n.values):
            value = yield from self.ev(x, f)
            self.passing(n.values, i + 1)
            if i == len(n.values) - 1:
                break
            truth = yield from self.truth(value, x)
            if truth is None:
                rest = n.values[i + 1 :]
                if all(self.quiet(y) for y in rest) and not places:
                    same = "bool" if all(isinstance(y, ast.Compare) for y in rest) else None
                    return Unknown(same if typename(value) == "bool" else None)
                truth = self.decide(value, x)
            if truth is stop:
                return value
        return value

    def e_UnaryOp(self, n, f):
        value = yield from self.ev(n.operand, f)
        if isinstance(n.op, ast.Not):
            truth = yield from self.truth(value, n.operand)
            if truth is None:
                return Unknown("bool", (value, "truth", False) if type(value) is Unknown else None)
            return Const(not truth)
        if type(value) is Const:
            try:
                if isinstance(n.op, ast.USub):
                    return Const(-value.value)
                return Const(+value.value if isinstance(n.op, ast.UAdd) else ~value.value)
            except TypeError:
                self.throw("TypeError", n)
        if type(value) is Inst:
            name = {ast.USub: "__neg__", ast.UAdd: "__pos__"}.get(type(n.op), "__invert__")
            return (yield from self.special(value, name, [], n))
        self.doubt("arithmetic", value)
        if typename(value) not in ("int", "float", "bool"):
            self.unsure(value, "__neg__", "__pos__", "__invert__")
            self.assume("opaque", "operator", n)
        return derived(typename(value) if type(value) is Unknown else None, value)

    def e_BinOp(self, n, f):
        left = yield from self.ev(n.left, f)
        right = yield from self.ev(n.right, f)
        return (yield from self.binary(left, n.op, right, n))

    def binary(self, a, op, b, node):
        return self.trail((yield from self.operate(a, op, b, node)), a, b)

    def operate(self, a, op, b, node):
        kind = type(op)
        if (
            type(a) is Const
            and type(b) is Const
            and not (kind is ast.Mod and isinstance(a.value, (str, bytes)))
        ):
            try:
                out = arithmetic(kind, a.value, b.value)
            except (TypeError, ArithmeticError, ValueError) as exc:
                operation_folding.failed(self, exc, node)
            if out is not None:
                return Const(out)
            types = {type(a.value).__name__, type(b.value).__name__} - {"int", "bool"}
            return Unknown(types.pop() if len(types) == 1 else "int")
        left, right = f"__{SPECIAL[kind]}__", f"__r{SPECIAL[kind]}__"
        sides = [(a, b, left), (b, a, right)]
        mine = self.type(a)
        if type(b) is Inst and mine is b.cls:
            sides.pop()
        elif type(b) is Inst and mine in b.cls.mro:
            own, old = self.find(b.cls, right), self.find(mine, right)
            if own is not None and (old is None or own[0] is not old[0]):
                sides.reverse()
        out = MISSING
        for v, w, name in sides:
            if type(v) is Inst:
                if out is MISSING and v is b is not sides[0][0] and self.leads(a, b, name, kind):
                    break
                out = yield from self.ask(v, name, [w], node)
                if out is not MISSING and not declined(out):
                    return out
        a, b = self.data(a), self.data(b)
        self.doubt("arithmetic", a, b)
        if kind is ast.Mod and typename(a) in ("str", "bytes"):
            return (yield from operation_library.percent(self, a, b, node))
        x, y = typename(a), typename(b)
        if x in SAMPLES and y in SAMPLES:
            try:
                getattr(operator, left)(SAMPLES[x], SAMPLES[y])
            except TypeError:
                self.throw("TypeError", node)
        if type(a) is Seq and type(b) is Seq and kind is ast.Add and a.kind == b.kind != "set":
            if len(a.items) + len(b.items) > LIMITS["items"]:
                raise Stop("container limit")
            return Seq(a.kind, [*a.items, *b.items], a.open or b.open)
        if type(a) is Seq and type(b) is Const and kind is ast.Mult and isinstance(b.value, int):
            if len(a.items) * max(b.value, 0) > LIMITS["items"]:
                raise Stop("container limit")
            return Seq(a.kind, a.items * b.value, a.open)
        if type(a) is Seq and type(b) is Seq and a.kind in ("set", "frozenset"):
            name = {
                ast.BitOr: "union",
                ast.BitAnd: "intersection",
                ast.Sub: "difference",
                ast.BitXor: "symmetric_difference",
            }.get(kind)
            if name:
                if b.kind not in ("set", "frozenset", "dict_keys", "dict_items"):
                    self.throw("TypeError", node)
                if b.kind not in ("set", "frozenset"):
                    a = Seq("set", a.items, a.open)  # the view answers with a plain set
                return (yield from self.native(a, name, Args([b]), {}, node, None))
        if type(a) is Map and type(b) is Map and kind is ast.BitOr and x == y == "dict":
            self.since("dict.__or__", "TypeError", node)
            return Map(a.items | b.items, a.open or b.open)
        if type(a) in (Klass, Extern) and kind is ast.BitOr:
            if type(a) is Klass:
                self.since("type.__or__", "TypeError", node)
            empty = type(b) is Const and b.value is None
            if a is b:
                return a
            return Seq("tuple", [a, Extern("types.NoneType") if empty else b])
        plain = {"int", "float", "bool", "str", "bytes", "list", "tuple", "dict", "NoneType"}
        if kind is ast.Div and "pathlib.PosixPath" in (x, y):
            if Inst in (type(a), type(b)):
                raise Stop("object joined to a path")
            return Unknown("pathlib.PosixPath")
        if x in plain and y in plain:
            numbers = {"int", "float", "bool"}
            if x in numbers and y in numbers:
                if kind in (ast.Div, ast.FloorDiv, ast.Mod, ast.Pow):
                    if not (type(b) is Const and b.value and kind is not ast.Pow):
                        self.assume("opaque", "arithmetic", node)
                return Unknown("float" if "float" in (x, y) or kind is ast.Div else "int")
            if x == y and kind is ast.Add and x != "dict" and x != "NoneType":
                return mixed(x, a, b)
            if (
                kind is ast.Mult
                and {x, y} & {"int", "bool"}
                and {x, y} - {"int", "bool"}
                <= {
                    "str",
                    "bytes",
                    "list",
                    "tuple",
                }
            ):
                box = b if x in ("int", "bool") else a
                return mixed(typename(box), box)
            self.throw("TypeError", node)
        if (
            type(a) is Inst
            and type(b) in (Const, Inst, Seq, Map)
            and not (a.cls.opaque or type(b) is Inst and b.cls.opaque)
        ):
            self.throw("TypeError", node)
        self.unsure(a, f"__{SPECIAL[kind]}__")
        self.unsure(b, f"__r{SPECIAL[kind]}__")
        self.expose(a, "operator")
        self.expose(b, "operator")
        self.assume("opaque", "operator", node)
        return derived("str" if kind is ast.Add and "str" in (x, y) else None, a, b)

    def leads(self, a, b, name, kind):
        """Does the left operand answer before the method `name` of the right one is asked?"""
        if not any(self.find(b.cls, n) for n in {name, name.replace("__ne__", "__eq__")}):
            return False
        host = typename(self.data(a)) or ""
        if kind is ast.Mod and host in ("str", "bytes", "bytearray"):
            return True
        if kind in SETS and host in ("dict_keys", "dict_items"):
            return True
        if kind is ast.Div and host in PLATFORM:
            return self.find(b.cls, "__fspath__") is not None
        known = type(a) not in (Unknown, Extern) and not (type(a) is Inst and a.cls.opaque)
        if known or host in TYPES or host.partition(".")[0] in operation_library.STDLIB:
            return False
        return self.choose("left operand") == 1

    def e_Compare(self, n, f):
        left = yield from self.ev(n.left, f)
        out = TRUE
        self.passing(n.ops, 0)
        for i, (op, right) in enumerate(zip(n.ops, n.comparators, strict=True)):
            right = yield from self.ev(right, f)
            self.passing(n.comparators, i + 1)
            out = yield from self.compare(op, left, right, n)
            self.passing(n.ops, i + 1)
            if i < len(n.ops) - 1:
                truth = yield from self.truth(out, n)
                if truth is None:
                    truth = self.decide(out, n)
                if not truth:
                    return out if type(out) is Const else FALSE
            left = right
        return out

    def same(self, a, b, node):
        """Equality as containers decide it, where an object equals itself."""
        one = self.identical(a, b)
        if one or one is None and Inst in (type(a), type(b)) and self.choose("identity") == 1:
            return True
        out = yield from self.compare(ast.Eq(), a, b, node)
        truth = yield from self.truth(out, node)
        return None if one is None and truth is False else truth

    def identical(self, a, b):
        if a is b:
            return True
        if type(a) is Const and type(b) is Const:
            if any(x.value is None or isinstance(x.value, (bool, type(...))) for x in (a, b)):
                return a.value is b.value
            if type(a.value) is type(b.value) is int and a.value == b.value:
                return True if -5 <= a.value <= 256 else None
            nan = a.value != a.value and b.value != b.value
            return None if nan or a.value == b.value else False
        for x, y in ((a, b), (b, a)):
            if type(x) is Const and type(y) is Unknown:
                if x.value is None:
                    if y.kind not in (None, "NoneType"):
                        return False
                    return y.known.get("none")
                return None
        if any(type(v) is Unknown or getattr(v, "kind", "") == "opaque_attribute" for v in (a, b)):
            return None
        if a in TIMEOUTS and b in TIMEOUTS or type(a) is type(b) is Extern and a.name == b.name:
            return None if type(a) is Klass else True
        if any(type(v) is Extern and not operation_library.fixed(v.name) for v in (a, b)):
            return None
        if typename(a) == typename(b) in ("tuple", "frozenset"):
            return None  # equal constants may be one object
        return None if type(a) is type(b) and type(a) in (Native, Wrapper) else False

    def compare(self, op, a, b, node):
        kind = type(op)
        if kind in (ast.Is, ast.IsNot):
            same = self.identical(a, b)
            if same is None:
                link = None
                for x, y in ((a, b), (b, a)):
                    if type(x) is Const and x.value is None and type(y) is Unknown:
                        link = (y, "none", kind is ast.Is)
                return Unknown("bool", link)
            return Const(same is (kind is ast.Is))
        if kind in (ast.In, ast.NotIn):
            found = yield from self.contains(b, a, node)
            return Unknown("bool") if found is None else Const(found is (kind is ast.In))
        if a in TIMEOUTS and b in TIMEOUTS and a is not b:
            return Unknown("bool")
        host, name, reflected = COMPARISON[kind]
        if any(type(v) is Wrapper and v.kind == "version" for v in (a, b)):
            try:
                return operation_library.released(self, host, a, b, node)
            except ValueError:
                return Unknown("bool")
        sides = [(a, b, name), (b, a, reflected)]
        if type(b) is Inst and self.type(a) in b.cls.mro[1:]:
            sides.reverse()
        out = MISSING
        for v, w, method in sides:
            if type(v) is Inst:
                if out is MISSING and v is b is not sides[0][0] and self.leads(a, b, method, kind):
                    self.expose(b, "comparison")
                    break
                out = yield from self.ask(v, method, [w], node)
                if out is MISSING and method == "__ne__" and v.data is None:
                    out = yield from self.ask(v, "__eq__", [w], node)
                    if out is not MISSING and not declined(out):
                        truth = yield from self.truth(out, node)
                        return Unknown("bool") if truth is None else Const(not truth)
                if out is not MISSING and not declined(out):
                    return out
        if type(a) is Const and type(b) is Const:
            try:
                return Const(host(a.value, b.value))
            except TypeError:
                self.throw("TypeError", node)
        if kind not in (ast.Eq, ast.NotEq) and (orderless(a) or orderless(b)):
            # Both sides were asked. The built-in types only order their own kind.
            if all(type(v) in (Const, Seq, Map) or orderless(v) for v in (a, b)):
                self.throw("TypeError", node)
        self.doubt("comparison", a, b)
        if not self.wary and Unknown in (type(a), type(b)):
            self.assume("opaque", "comparison", node)
        if kind in (ast.Eq, ast.NotEq):
            same = yield from self.equal(a, b, node)
            if same is None:
                return Unknown("bool")
            return Const(same is (kind is ast.Eq))
        try:
            return Const(host(python(self.data(a)), python(self.data(b))))
        except ValueError:
            pass
        except TypeError:
            self.throw("TypeError", node)
        x, y = typename(a), typename(b)
        numbers = {"int", "float", "bool"}
        if x in ("NoneType", "str", *numbers) and y in ("NoneType", "str", *numbers):
            if not ({x, y} <= numbers or x == y == "str"):
                self.throw("TypeError", node)
        else:
            if not self.wary and not any(type(v) is Inst or doubtful(v) for v in (a, b)):
                raise Stop("order of decided values")
            for v in (a, b):
                self.unsure(v, "__lt__", "__le__", "__gt__", "__ge__")
                self.expose(v, "comparison")
            self.assume("opaque", "comparison", node)
        return Unknown("bool")

    def equal(self, a, b, node):
        a, b = self.data(a), self.data(b)
        self.unsure(a, "__eq__", "__ne__")
        self.unsure(b, "__eq__", "__ne__")
        if a is b:
            opaque = type(a) in (Unknown, Mock) or type(a) is Inst and a.cls.opaque
            return None if opaque else True
        if type(a) is type(b) is Const:
            return a.value == b.value
        if type(a) is Seq and type(b) is Seq:
            sets = ("set", "frozenset", "dict_keys", "dict_items")
            if a.kind != b.kind and not (a.kind in sets and b.kind in sets):
                return False
            if a.kind == "dict_values":
                return False
            if a.open or b.open:
                return (yield from self.unordered([*a.items, *b.items], node))
            if a.kind in sets:
                x, y = {key(v) for v in a.items}, {key(v) for v in b.items}
                return None if None in x | y else x == y
            if a.kind != "tuple" and len(a.items) != len(b.items):
                return False
            vague = False
            for x, y in zip(a.items, b.items, strict=False):
                truth = yield from self.same(x, y, node)
                if truth is False:
                    return False
                vague |= truth is None
            return False if len(a.items) != len(b.items) else None if vague else True
        if type(a) is Map and type(b) is Map:
            counts = [n for _, n in (*a.items.values(), *b.items.values())]
            if a.kind == b.kind == "collections.Counter" and not all(
                type(n) is Const and n.value for n in counts
            ):
                return None  # a count of zero equals a missing one
            if a.open or b.open:
                pairs = [*a.items.values(), *b.items.values()]
                return (yield from self.unordered([x for _, x in pairs], node))
            if len(a.items) != len(b.items):
                return False
            vague = False
            for k, (_, x) in a.items.items():
                truth = (
                    False if k not in b.items else (yield from self.same(b.items[k][1], x, node))
                )
                if truth is False:
                    return False
                vague |= truth is None
            ordered = a.kind == b.kind == "collections.OrderedDict"
            if ordered and list(a.items) != list(b.items):
                return False
            return None if vague else True
        if Unknown in (type(a), type(b)) or Mock in (type(a), type(b)):
            x, y = typename(a), typename(b)
            plain = {"str", "bytes", "NoneType", "list", "tuple", "dict"}
            return False if x in plain and y in plain and x != y else None
        if type(a) is Inst and type(b) is Inst:
            made = (c for c in a.cls.mro if type(c) is Klass and c.style == "dataclass")
            owner = next((c for c in made if c.meta["eq"]), None)
            if owner is not None and a.cls is b.cls:
                names = [f[0] for f in owner.meta["fields"] if f[7]]
                left = Seq("tuple", [a.fields.get(k, Unknown()) for k in names])
                right = Seq("tuple", [b.fields.get(k, Unknown()) for k in names])
                return (yield from self.equal(left, right, node))
            return None if a.cls.opaque or b.cls.opaque else False
        if Inst in (type(a), type(b)):
            x = a if type(a) is Inst else b
            return None if x.cls.opaque else False
        if type(a) is type(b) is Extern:
            return True if a.name == b.name else None
        if type(a) is type(b) is Method:
            return a.func is b.func and a.self is b.self
        if {type(a), type(b)} <= {Const, Seq, Map, Func, Klass, Mod}:
            return False
        return None

    def unordered(self, items, node):
        """An undecided comparison of members. A project rule that it may enter is not followed."""
        for x in items if self.wary else ():
            if type(x) is Inst and type((yield from self.hook(x, "__eq__", node))) is Method:
                raise Stop("comparison of an open container")
        return None

    def contains(self, box, item, node):
        if type(box) is Inst:
            out = yield from self.ask(box, "__contains__", [item], node)
            if out is not MISSING:
                return (yield from self.truth(out, node))
            if box.data is None:
                if box.cls.opaque:
                    self.expose(box, "outside containment")
                    return None
                if self.find(box.cls, "__iter__") is None:
                    if self.find(box.cls, "__getitem__") is not None:
                        raise Stop("legacy sequence iteration")
                    self.throw("TypeError", node)
        box = self.data(box)
        if type(box) is Map or type(box) is Seq and box.kind in ("set", "frozenset", "dict_keys"):
            self.hashed(item)
            if typename(item) != "set" or typename(box) not in ("set", "frozenset"):
                yield from operation_library.hashing(self, item, node)
        if type(box) is Const and isinstance(box.value, (str, bytes)):
            if type(item) is Const:
                try:
                    return item.value in box.value
                except (TypeError, ValueError) as exc:
                    self.throw(type(exc).__name__, node)
            if typename(item) in SAMPLES.keys() - {"int", "bool", "str", "bytes"}:
                self.throw("TypeError", node)
            return None
        if type(box) is Map:
            k = key(item)
            if k is not None and k in box.items:
                return True
            if not box.items and not box.open:
                return False
            return None if box.open or k is None else False
        if type(box) is Seq and box.kind in ("set", "frozenset"):
            k = key(item)
            keys = [key(x) for x in box.items]
            if k is not None and k in keys:
                return True
            return None if box.open or k is None or None in keys else False
        if type(box) is Mock:
            out = operation_library.special(self, box, "__contains__", node, FALSE)
            return (yield from self.truth(out, node))
        if type(box) in (Unknown, Klass, Extern):
            self.unsure(box, "__contains__", "__iter__", "__getitem__")
            self.doubt("membership", box, item)
            return None
        if type(box) is Const:
            self.throw("TypeError", node)
        it = yield from self.iter(box, node)
        vague, mark = type(it) is Vague or (type(box) is Seq and bool(box.open)), next(CLOCK)
        while type(it) is not Vague:
            value = yield from self.pull(it, node)
            if value is END:
                break
            vague |= self.open_since(mark)
            truth = yield from self.same(value, item, node)
            if truth:
                return True
            vague |= truth is None
        return None if vague else False

    def e_Subscript(self, n, f):
        owner = yield from self.ev(n.value, f)
        index = yield from self.ev(n.slice, f)
        return (yield from self.getitem(owner, index, n))

    def e_Slice(self, n, f):
        out = []
        for x in (n.lower, n.upper, n.step):
            out.append(NONE if x is None else (yield from self.ev(x, f)))
        return Wrapper("slice", items=out)

    def e_Starred(self, n, f):
        raise Stop("unsupported starred expression")

    def e_ListComp(self, n, f):
        items, vague = [], []
        inner = Frame("comp", f, f.module)
        yield from self.generate(n, 0, inner, vague, lambda: self.gather(n.elt, inner, items))
        return Seq("list", items, merged(vague))

    def e_SetComp(self, n, f):
        items, vague = [], []
        inner = Frame("comp", f, f.module)
        yield from self.generate(n, 0, inner, vague, lambda: self.gather(n.elt, inner, items))
        for x in items:
            yield from operation_library.hashing(self, x, n)
        self.hashed(*items)
        return operation_library.make_set("set", items, merged(vague))

    def e_DictComp(self, n, f):
        pairs, vague = [], []
        inner = Frame("comp", f, f.module)

        def put():
            k = yield from self.ev(n.key, inner)
            pairs.append((k, (yield from self.ev(n.value, inner))))
            if len(pairs) > LIMITS["items"]:
                raise Stop("container limit")

        yield from self.generate(n, 0, inner, vague, put)
        out = Map()
        for k, v in pairs:
            yield from self.setitem(out, k, v, n)
        out.open |= merged(vague)
        return out

    def gather(self, node, f, items):
        items.append((yield from self.ev(node, f)))
        if len(items) > LIMITS["items"]:
            raise Stop("container limit")

    def generate(self, n, i, f, vague, action):
        if i == len(n.generators):
            yield from action()
            return
        g = n.generators[i]
        if i == 0:
            source = yield from self.ev(g.iter, f.outer)
        else:
            source = yield from self.ev(g.iter, f)
        unordered = isinstance(n, (ast.SetComp, ast.DictComp))
        it = yield from self.iter(source, g.iter, g, unordered)
        if type(it) is Vague:
            if self.choose("loop") == 1:
                return
            yield from self.arbitrary(n, i, f, vague, action, it.element())
            return
        count, mark = 0, next(CLOCK)
        while True:
            value = yield from self.pull(it, n)
            if value is END:
                return
            count += 1
            if count > LIMITS["loop"]:
                raise Stop("loop limit")
            if self.open_since(mark):
                vague.append(self.open_since(mark))
                yield from self.arbitrary(n, i, f, vague, action, value)
            else:
                yield from self.member_of(n, i, f, vague, action, value)

    def arbitrary(self, n, i, f, vague, action, value):
        """The clause body for one member that stands for all of them."""
        entry = self.repeated()
        try:
            yield from self.member_of(n, i, f, vague, action, value)
            vague.append(OUTSIDE if len(self.taken) == entry[2] else 1)
        finally:
            self.ended(entry)

    def member_of(self, n, i, f, vague, action, value):
        """One element of one comprehension clause."""
        g = n.generators[i]
        yield from self.assign_local(g.target, value, f)
        for k, test in enumerate(g.ifs):
            self.passing(g.ifs, k)
            out = yield from self.ev(test, f)
            truth = yield from self.truth(out, test)
            if truth is None:
                truth = self.decide(out, test)
            if not truth:
                return
        self.passing(g.ifs, len(g.ifs))
        yield from self.generate(n, i + 1, f, vague, action)

    def assign_local(self, t, value, f):
        self.arrive(self.side.nodes, t)
        if isinstance(t, ast.Name):
            f.names[t.id] = value
        elif isinstance(t, (ast.Tuple, ast.List)):
            items = yield from self.collect(value, t)
            values = self.arranged(items)
            if items.open:
                self.fallible("unpacking", t)
                values = [located(drawn(items.items, items.open), (value,)) for _ in t.elts]
            if len(values) != len(t.elts) or any(isinstance(x, ast.Starred) for x in t.elts):
                raise Stop("unsupported comprehension target")
            for x, v in zip(t.elts, values, strict=True):
                yield from self.assign_local(x, v, f)
        else:
            raise Stop("unsupported comprehension target")

    def e_GeneratorExp(self, n, f):
        inner = Frame("comp", f, f.module)
        first = n.generators[0]
        source = yield from self.iter((yield from self.ev(first.iter, f)), first.iter, first)

        def put():
            yield (yield from self.ev(n.elt, inner))

        body = self.framed(self.stream(n, 0, inner, put, source), self.path)
        out = Gen(body, source=self.captured(n, f))
        if self.stack and self.stack[-1][0].module.path == self.path:
            out.home = self.stack[-1]
        return out

    def captured(self, node, f):
        """Tracked values that a lazily evaluated expression can still read."""
        out = []
        for x in ast.walk(node):
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load):
                g = f
                while g is not None and x.id not in g.names:
                    g = g.outer
                value = g.names[x.id] if g is not None else f.module.ns.get(x.id)
                if value is not None:
                    out.append(value)
        return out

    def stream(self, n, i, f, action, it=None):
        """Generator-expression loops. Yielded values travel to the consumer lazily."""
        if i == len(n.generators):
            yield from action()
            return
        g = n.generators[i]
        if it is None:
            it = yield from self.iter((yield from self.ev(g.iter, f)), g.iter, g)
        entry = None
        if type(it) is Vague:
            if self.choose("loop") == 1:
                return
            entry = self.repeated()
        while True:
            value = it.element() if type(it) is Vague else (yield from self.pull(it, n))
            if value is END:
                return
            self.tick()
            yield from self.assign_local(g.target, value, f)
            for k, test in enumerate(g.ifs):
                self.passing(g.ifs, k)
                out = yield from self.ev(test, f)
                truth = yield from self.truth(out, test)
                if truth is None:
                    truth = self.decide(out, test)
                if not truth:
                    break
            else:
                self.passing(g.ifs, len(g.ifs))
                yield from self.stream(n, i + 1, f, action)
            if entry is not None:
                self.ended(entry)
                return

    def framed(self, body, path):
        """Restore the defining module path whenever a suspended body resumes."""
        saved, self.path = self.path, path
        sent, error = None, None
        while True:
            try:
                item = body.send(sent) if error is None else body.throw(error)
            except StopIteration as done:
                self.path = saved
                return done.value
            except BaseException:
                self.path = saved
                raise
            self.path = saved
            sent, error = None, None
            try:
                sent = yield item
            except (Raised, GeneratorExit) as exc:
                if isinstance(exc, GeneratorExit):
                    raise
                error = exc
            saved, self.path = self.path, path

    def e_Yield(self, n, f):
        value = NONE if n.value is None else (yield from self.ev(n.value, f))
        sent = yield value
        return NONE if sent is None else sent

    def e_YieldFrom(self, n, f):
        source = yield from self.ev(n.value, f)
        it = yield from self.iter(source, n)
        if type(it) is Vague:
            if self.choose("loop") == 0:
                entry = self.repeated()
                yield it.element()
                self.ended(entry)
            return it.element()
        if type(it) is Gen:
            sent, error = None, None
            while True:
                state, value = self.resume(it, n, sent, error)
                if state == "return":
                    return value
                sent, error = None, None
                try:
                    sent = yield value
                except Raised as exc:
                    if self.matches(exc.value, NATIVE["GeneratorExit"]):
                        self.close(it, n)
                        raise
                    error = exc
        while True:
            value = yield from self.pull(it, n)
            if value is END:
                return NONE
            if (yield value) not in (None, NONE):
                raise Stop("value sent to a plain iterator")

    def e_Await(self, n, f):
        return (yield from self.await_((yield from self.ev(n.value, f)), n))

    def await_(self, v, node):
        if type(v) is Gen and v.kind == "coroutine":
            if v.started:
                raise Stop("reused coroutine")
            v.started = True
            state, value = self.resume(v, node)
            if state != "return":
                raise Stop("suspended coroutine")
            return value
        if type(v) is Wrapper and v.kind == "ready":
            if "start" in v.parts:
                start, v.parts["start"] = v.parts["start"], None
                if start is None:
                    raise Stop("reused coroutine")
                return (yield from start())
            return v.parts["value"]
        if type(v) is Unknown:
            self.unsure(v, "__await__")
            self.assume("opaque", "await", node)
            return foreign() if "outside" in v.known else Unknown()
        if type(v) is Mock and v.kind == "undecided":
            return operation_library.child(v, "await")
        if type(v) is Mock:
            self.throw("TypeError", node)
        raise Stop("unsupported awaitable")
        yield

    # Calls

    def e_Call(self, n, f):
        if isinstance(n.func, ast.Name) and n.func.id == "super" and not n.args:
            if self.load("super", f, n) is operation_library.builtin("super"):
                self.passing(n.args, 0)
                self.passing(n.keywords, 0)
                return self.zero_super(f)
        fn = yield from self.ev(n.func, f)
        args, kw = Args(), {}
        for i, a in enumerate(n.args):
            self.passing(n.args, i)
            if isinstance(a, ast.Starred):
                items = yield from self.spread((yield from self.ev(a.value, f)), a)
                args += items.items
                args.loose |= items.open
            else:
                args.append((yield from self.ev(a, f)))
        self.passing(n.args, len(n.args))
        for i, k in enumerate(n.keywords):
            self.passing(n.keywords, i)
            value = yield from self.ev(k.value, f)
            if k.arg is not None:
                kw[k.arg] = value
                continue
            value = self.data(value)
            if type(value) is Map and not value.open:
                for name, v in value.items.values():
                    if type(name) is not Const or not isinstance(name.value, str):
                        self.throw("TypeError", n)
                    if name.value in kw:
                        self.throw("TypeError", n)
                    kw[name.value] = v
            elif type(value) in (Map, Unknown):
                self.doubt("unpacking", value)
                args.loose = True
            else:
                raise Stop("unsupported keyword expansion")
        self.passing(n.keywords, len(n.keywords))
        return (yield from self.call(fn, args, kw, n, f))

    def zero_super(self, f):
        g = f
        while g is not None and (g.kind != "function" or g.func.owner is None):
            g = g.outer
        if g is None:
            raise Stop("unresolved super receiver")
        params = [*g.func.node.args.posonlyargs, *g.func.node.args.args]
        receiver = g.names.get(params[0].arg) if params else None
        if type(receiver) not in (Inst, Klass):
            raise Stop("unresolved super receiver")
        return Super(g.func.owner, receiver)

    def call(self, fn, args, kw, node, f):
        self.tick()
        t = type(fn)
        if t is Func:
            return (yield from self.invoke(fn, args, kw, node))
        if t is Method:
            inner = Args([fn.self, *args])
            inner.loose = args.loose if isinstance(args, Args) else False
            return (yield from self.call(fn.func, inner, kw, node, f))
        if t is Klass:
            return (yield from self.construct(fn, args, kw, node, f))
        if t is Extern:
            return (yield from operation_library.call(self, fn.name, args, kw, node, f))
        if t in (Native, Wrapper) and getattr(args, "loose", False):
            raise Stop("dynamic call arguments")
        if t is Native:
            return (yield from self.native(fn.self, fn.name, args, kw, node, f))
        if t is Wrapper:
            return (yield from operation_library.apply(self, fn, args, kw, node, f))
        if t is Mock:
            return (yield from operation_library.mocked(self, fn, args, kw, node, f))
        if t is Inst:
            found = self.find(fn.cls, "__call__")
            if found is not None and isinstance(found[0], (Func, Wrapper)):
                raw = yield from self.attach(found[0], fn, fn.cls, node)
                return (yield from self.call(raw, args, kw, node, f))
            if found is None and not fn.cls.opaque:
                self.throw("TypeError", node)
        elif t is not Unknown or lacks(fn, "__call__"):
            self.throw("TypeError", node)
        self.unsure(fn, "")
        for v in (fn, *args, *kw.values()):
            self.expose(v, "untracked call")
        self.assume("opaque", "call", node)
        self.escape(*args, *kw.values())
        self.changed(getattr(fn, "known", {}).get("owner"))
        return foreign() if t is Unknown and "outside" in fn.known else Unknown()

    def bind(self, fn, args, kw, node):
        self.observe(self.side.signed.get(id(fn.node)))
        a = fn.node.args
        scope = self.world.scope(fn.node)
        frame = Frame("function", fn.outer, fn.module, scope=scope, func=fn)
        names = [p.arg for p in (*a.posonlyargs, *a.args)]
        if getattr(args, "loose", False):
            raise Stop("dynamic call arguments")
        if len(args) > len(names) and a.vararg is None:
            self.throw("TypeError", node)
        frame.names.update(zip(names, args, strict=False))
        if a.vararg is not None:
            frame.names[a.vararg.arg] = Seq("tuple", args[len(names) :])
        extra = {}
        positional = {p.arg for p in a.posonlyargs}
        keywords = (set(names) - positional) | {p.arg for p in a.kwonlyargs}
        for name, value in kw.items():
            if name in keywords:
                if name in frame.names:
                    self.throw("TypeError", node)
                frame.names[name] = value
            elif a.kwarg is None:
                self.throw("TypeError", node)
            else:
                extra[key(Const(name))] = (Const(name), value)
        for name in (*names, *(p.arg for p in a.kwonlyargs)):
            if name not in frame.names:
                if name not in fn.defaults:
                    self.throw("TypeError", node)
                mark = self.side.defaults.get((id(fn.node), name)) or fn.tainted.get(name)
                if mark is not None:
                    self.hit(mark)
                self.consult(fn, name)
                frame.names[name] = fn.defaults[name]
        if a.kwarg is not None:
            frame.names[a.kwarg.arg] = Map(extra)
        return frame

    def invoke(self, fn, args, kw, node):
        if len(self.stack) >= LIMITS["depth"]:
            raise Stop("call depth limit")
        frame = self.bind(fn, args, kw, node)
        body = self.body(fn, frame, (fn, node, self.origin()))
        self.effects += 1
        self.entered.setdefault((fn.module.path, fn.qual), fn.node)
        source = [fn, *args, *kw.values()]
        if isinstance(fn.node, ast.AsyncFunctionDef):
            kind = "async_generator" if frame.scope.generator else "coroutine"
            return Gen(body, kind, source)
        if frame.scope.generator:
            return Gen(body, source=source)
        return (yield from body)

    def origin(self):
        """Symbol of the code that makes the current call. The runner has none."""
        if self.stack and self.stack[-1][0].module.path == self.path:
            return symbol(self.stack[-1][0])
        return f"{self.path}::<module>" if self.path else ""

    def body(self, fn, frame, entry):
        self.stack.append(entry)
        saved, self.path = self.path, fn.module.path
        try:
            if isinstance(fn.node, ast.Lambda):
                return (yield from self.ev(fn.node.body, frame))
            sig = yield from self.block(fn.node.body, frame)
            return sig[1] if sig is not None else NONE
        finally:
            if self.stack and self.stack[-1] is entry:
                self.stack.pop()
            self.path = saved

    # Generators run on their own saved call frames.

    def resume(self, g, node, sent=None, error=None):
        if g.done:
            return "return", NONE
        self.wrote(g)
        if not g.started and g.kind != "coroutine":
            self.suspended.append(g)
        g.started = True
        depth, path = len(self.stack), self.path
        if depth + len(g.frames) > LIMITS["depth"] + 4:
            raise Stop("call depth limit")
        if g.home is not None and (not self.stack or self.stack[-1] is not g.home):
            self.stack.append(g.home)
        start = len(self.stack)
        self.stack += [e for e, _ in g.frames]
        if g.frames:
            self.path = g.frames[-1][1]
        self.running.append(g)
        try:
            value = g.it.send(sent) if error is None else g.it.throw(error)
        except StopIteration as done:
            g.done = True
            return "return", NONE if done.value is None else done.value
        except BaseException as exc:
            g.done = True
            if type(exc) is Raised and self.matches(exc.value, NATIVE["StopIteration"]):
                self.throw("RuntimeError", node)
            raise
        else:
            g.frames = [(e, self.path) for e in self.stack[start:]]
            return "yield", value
        finally:
            self.running.pop()
            del self.stack[depth:]
            self.path = path

    def close(self, it, node):
        if type(it) is Gen and it.started and not it.done:
            exc = Raised(Inst(NATIVE["GeneratorExit"]), node, self.path)
            self.closing += 1
            try:
                state, _ = self.resume(it, node, error=exc)
            except Raised as out:
                if out is not exc:
                    raise
                state = "return"
            finally:
                self.closing -= 1
            if state != "return":
                raise Stop("generator ignored close")
        elif type(it) is Gen:
            it.done = True

    # Construction and attributes

    def construct(self, cls, args, kw, node, f):
        if cls.native is not None:
            loose = getattr(args, "loose", False)
            if loose and cls.native != "dict":
                raise Stop("dynamic call arguments")
            seen, start = self.offers, next(CLOCK)
            used = (*args, *kw.values()) if cls.native in operation_library.CONVERTED else ()
            try:
                out = yield from operation_library.convert(self, cls, args, kw, node, f)
            except Raised:
                self.unasked(start, used, f"builtins.{cls.native}")
                raise
            self.unasked(start, used, f"builtins.{cls.native}")
            if loose and type(out) is Map:
                out.open |= 1
            if cls.native not in ("bool", "type", "object", "property", "super"):
                self.lost(out, args, f"builtins.{cls.native}")
                self.undecided(seen, out, args, f"builtins.{cls.native}", node)
            return out
        special = yield from operation_library.construct(self, cls, args, kw, node, f)
        if special is not None:
            return special
        new = self.find(cls, "__new__")
        inst = None
        if new is not None and isinstance(new[0], (Func, Wrapper)):
            fn = new[0].parts["fn"] if type(new[0]) is Wrapper else new[0]
            inst = yield from self.call(fn, Args([cls, *args]), kw, node, f)
            if type(inst) is not Inst or cls not in inst.cls.mro:
                return inst
            cls = inst.cls
        if inst is None:
            if operation_library.unfinished(cls):
                self.throw("TypeError", node)
            inst = Inst(cls)
            release = self.find(cls, "__del__")
            if release is not None and isinstance(release[0], (Func, Wrapper)):
                if type(release[0]) is Wrapper or not self.world.gentle(release[0].node):
                    raise Stop("object with a finalizer")
            yield from operation_library.prepare(self, inst, args, kw, node)
        init = yield from self.hook(inst, "__init__", node)
        if init is None:
            operation_library.built(self, inst, args or kw)
        if init is not None:
            out = yield from self.call(init, args, kw, node, f)
            if type(out) in VALUES and not (type(out) is Const and out.value is None):
                if type(out) not in (Unknown, Extern, Wrapper):
                    self.throw("TypeError", node)
        elif cls.opaque:
            self.assume("external", "base constructor")
            inst.open |= OUTSIDE
            for v in (inst, *args, *kw.values()):
                self.expose(v, "base constructor")
            self.escape(*args, *kw.values())
        elif inst.data is not None:
            yield from self.native(inst, "__init__", args, kw, node, f)
        elif (args or kw) and operation_library.bare(cls) and type(new[0]) is Native:
            self.throw("TypeError", node)
        return inst

    def find(self, cls, name, start=None):
        """Walk the method order. Passing a changed definition site is itself an observation."""
        found, marks = self.locate(cls, name, start)
        for mark in marks:
            self.hit(mark)
        return found

    def overriding(self, v, name):
        """The property or data descriptor that answers before the instance does.

        An instance value hides every other class attribute, so that one is not observed.
        """
        self.glancing = True
        found, marks = self.locate(v.cls, name)
        self.glancing = False
        raw = found and found[0]
        if type(raw) is Inst and self.locate(raw.cls, "__set__")[0] is None:
            return None
        if type(raw) is not Inst and not (type(raw) is Wrapper and raw.kind == "property"):
            return None
        for mark in marks:
            self.hit(mark)
        return raw

    def locate(self, cls, name, start=None):
        """The definition of a name with its owner, and the changed sites on the way to it."""
        order, marks = cls.mro, []
        if start is not None:
            for i, c in enumerate(order):
                if c is start:
                    order = order[i + 1 :]
                    break
            else:
                raise Stop("invalid super receiver")
        for c in order:
            if type(c) is Extern:
                if operation_library.external_member(c.name, name):
                    return (Extern(f"{c.name}.{name}"), c), marks
                if c.name in operation_library.CLEAR_BASES:
                    continue
                return None, marks
            self.consult(c, name)
            if name in c.ns:
                if name in c.taint:
                    marks.append(c.taint[name])
                return (c.ns[name], c), marks
            if name in c.absent:
                marks.append(c.absent[name])
            if c.native is not None and name in vars(TYPES[c.native]):
                if c.native == "object" and cls.opaque:
                    return None, marks
                return (Native(None, name), c), marks
        return None, marks

    def hook(self, v, name, node):
        """The bound project definition of a special method. None keeps the builtin answer."""
        self.asked[id(v), name] = next(CLOCK)
        found = self.find(v.cls, name)
        if found is None or type(found[0]) is Native:
            return None
        if type(found[0]) is Extern:
            return Wrapper("external_method", name=found[0].name, receiver=v)
        if type(found[0]) is Unknown:
            self.expose(v, f"outside {name}")
        return (yield from self.attach(found[0], v, v.cls, node))

    def inherited(self, v, name):
        """An outside base may answer here and call the methods that the project overrides."""
        if self.wary and v.cls.opaque and id(v) not in self.held:
            tops = {c.name.partition(".")[0] for c in v.cls.mro if type(c) is Extern}
            if name[-6:] != "attr__" or not tops <= operation_library.STDLIB:
                self.expose(v, f"inherited {name}")

    def ask(self, v, name, args, node):
        """Call a special method of the project. MISSING when it defines none."""
        hook = yield from self.hook(v, name, node)
        if hook is None:
            self.inherited(v, name)
            return MISSING
        return (yield from self.call(hook, Args(args), {}, node, None))

    def attach(self, raw, inst, cls, node):
        if type(raw) is Func:
            return Method(raw, inst)
        if type(raw) is Wrapper:
            return (yield from operation_library.descriptor(self, raw, inst, cls, node))
        if type(raw) is Inst:
            args = [inst if inst is not None else NONE, cls]
            out = yield from self.ask(raw, "__get__", args, node)
            if out is not MISSING:
                return out
        return raw

    def type(self, v):
        if type(v) is Inst:
            return v.cls
        name = typename(v)
        if name in NATIVE and "." not in name:
            return NATIVE[name]
        return Extern(name) if name else foreign("type") if plain(v) else Unknown()

    def getattr(self, v, name, node):
        t = type(v)
        self.consult(v, name)
        if name in RECENT and (self.catching or self.expecting) and self.dated(v, name, node):
            return Unknown()
        if t is Inst:
            if name == "__class__":
                return v.cls
            if name == "__dict__":
                return self.view(v)
            hook = self.find(v.cls, "__getattribute__")
            if hook is not None and type(hook[0]) is not Native:
                raise Stop("custom attribute protocol")
            if name in v.fields and self.overriding(v, name) is None:
                return v.fields[name]
            found = self.find(v.cls, name)
            if found is not None:
                raw = found[0]
                if type(raw) is Native:
                    own = vars(TYPES[found[1].native])[name]
                    return Native(v, name) if callable(own) else Unknown()
                if type(raw) is Extern and type(found[1]) is Extern:
                    return Wrapper("external_method", name=raw.name, receiver=v)
                if v.open and type(raw) not in (Func, Wrapper):
                    return drawn([raw], v.open)
                if type(raw) is Extern:
                    return raw
                # Python asks for it only after this lookup failed.
                fallback = any(self.locate(v.cls, "__getattr__"))
                self.catching += fallback
                try:
                    return (yield from self.attach(raw, v, v.cls, node))
                except Raised as exc:
                    failure = exc
                finally:
                    self.catching -= fallback
                if (yield from self.hook(v, "__getattr__", node)) is None:
                    raise failure
                if not self.accepts(failure, "AttributeError"):
                    raise failure
            if typename(v.data) in TYPES and provided(typename(v.data), name) is not MISSING:
                return Native(v, name)
            out = yield from self.ask(v, "__getattr__", [Const(name)], node)
            if out is not MISSING:
                return out
            if v.open or v.cls.opaque:
                self.inherited(v, name)
                self.assume("opaque", "attribute")
                return drawn((), v.open)
            self.unfound(v, name, node)
        if t is Klass:
            return (yield from self.class_attribute(v, name, node))
        if t is Mod:
            if name == "__file__" and v.path in self.side.trees:
                self.leave(("loader", "__file__", ""), "the path of a source file")
            if name in v.ns:
                if name in v.taint:
                    self.hit(v.taint[name])
                return v.ns[name]
            if name in v.absent:
                self.hit(v.absent[name])
            if self.wary and "__getattr__" in v.ns:
                raise Stop("module attribute hook")
            if name in ("__dict__", "__getattribute__"):
                raise Stop("module namespace read")
            if name == "__annotations__":
                self.observe(self.side.shaped.get(id(self.side.trees.get(v.path))))
            if v.open or name.startswith("__") or "__getattr__" in v.ns:
                return drawn((), v.open)
            base = v.path[: -len("/__init__.py")] if v.path.endswith("/__init__.py") else None
            for path in () if base is None else (f"{base}/{name}.py", f"{base}/{name}/__init__.py"):
                if path in self.modules:
                    return self.modules[path]
            self.throw("AttributeError", node)
        if t is Extern:
            if name in ("__name__", "__qualname__"):
                return Const(v.name.rpartition(".")[2])
            full = f"{v.name}.{name}"
            if self.lacking and self.lacks(full):
                self.throw("AttributeError", node)
            return self.external(full)
        if t is Func:
            if name in v.fields:
                return v.fields[name]
            if name == "__name__":
                return Const(v.name)
            if name == "__qualname__":
                return Const(v.qual) if v.outer.kind == "module" else Unknown("str")
            if name == "__doc__":
                if isinstance(v.node, ast.Lambda):
                    return NONE
                self.observe(self.side.described.get(id(v.node)))
                return Const(ast.get_docstring(v.node, clean=False))
            if name == "__module__":
                return v.module.ns["__name__"]
            if name in ("__call__",):
                return v
            if name == "__globals__":
                raise Stop("module namespace read")
            if provided("function", name) is not MISSING:
                self.expose(v, f"function {name}")
                out = foreign()
                out.known["file"] = "own"
                return out
            self.throw("AttributeError", node)
        if t is Method:
            if name == "__func__":
                return v.func
            if name == "__self__":
                return v.self
            return (yield from self.getattr(v.func, name, node))
        if t is Super:
            return (yield from self.super_attribute(v, name, node))
        if t is Wrapper:
            return (yield from operation_library.wrapper_attribute(self, v, name, node))
        if t is Mock:
            return (yield from operation_library.mock_attribute(self, v, name, node))
        if t is Host:
            return operation_library.host_attribute(self, v, name, node)
        if t is Unknown:
            self.doubt("attribute", v)
            if v.kind in TYPES and v.kind not in ("module", "type"):
                own = provided(v.kind, name)
                if own is MISSING:
                    self.throw("AttributeError", node)
                return Native(v, name) if callable(own) else foreign()
            if v.kind == "module":
                return foreign() if "outside" in v.known else Unknown()
            self.unsure(v, name, "__getattr__", "__getattribute__")
            known = operation_library.DATA.get(v.kind, {})
            if name in known:
                return located(Unknown(known[name]), (v,))
            if self.wary:
                self.assume("opaque", "attribute", node)
            else:
                self.assumed.setdefault(("opaque", "attribute"), None)
            if v.kind:
                return Wrapper("opaque_attribute", owner=v, name=name)
            out = foreign() if "outside" in v.known else Unknown()
            out.known["owner"] = v
            return located(out, (v,))
        kind = typename(v)
        if name == "__class__":
            return self.type(v)
        if t is Const and isinstance(v.value, tuple(tracked)):
            out = operation_folding.attribute(self, v, name, node)
            return Native(v, name) if out is None else out
        own = provided(kind, name) if kind in TYPES or kind in VIEWS else MISSING
        if own is MISSING and kind in SAMPLES and not hasattr(SAMPLES[kind], name):
            self.throw("AttributeError", node)
        if t is Iter and name[:2] != "__" and name != "from_iterable":
            self.throw("AttributeError", node)
        if own is not MISSING or "." in (kind or "."):
            return Native(v, name) if own is MISSING or callable(own) else foreign()
        if t is Native:
            return Const(v.name) if name == "__name__" else foreign()
        if t is Iter or t is Gen:
            return Native(v, name)
        self.throw("AttributeError", node)

    def unfound(self, v, name, node):
        """The runtime and class generators also provide names without a line of source."""
        if operation_library.provides(v, name):
            raise Stop("generated attribute")
        self.throw("AttributeError", node)

    def class_attribute(self, v, name, node):
        for c in v.mro:
            if type(c) is Klass and name in operation_library.places(c):
                raise Stop("field descriptor")
        if name == "__name__":
            return Const(v.name)
        if name == "__qualname__":
            return v.ns.get(name, Const(v.name))
        if name == "__module__" and v.module is not None:
            return Const(v.module.name)
        if name == "__mro__":
            return Seq("tuple", v.mro)
        if name == "__bases__":
            return Seq("tuple", v.bases)
        if name == "__class__":
            return NATIVE["type"]
        if name == "__dict__":
            self.inspect(v)
            return Map({key(Const(k)): (Const(k), x) for k, x in v.ns.items()}, v.opaque)
        if name in ("__members__",) and v.style == "enum":
            return Map(
                {
                    key(Const(m.fields["name"].value)): (m.fields["name"], m)
                    for m in v.meta["members"]
                }
            )
        found = self.find(v, name)
        if found is None:
            if v.opaque:
                self.assume("opaque", "attribute")
                return foreign()
            if name == "register" and operation_library.registers(v):
                return Wrapper("register", cls=v)
            if name == "__annotations__":
                self.expose(v, "class annotations")
                return Unknown("dict")
            if name == "__call__":
                return v
            if hasattr(type, name):
                raise Stop("dynamic class inventory")
            self.unfound(v, name, node)
        raw = found[0]
        if type(raw) is Native:
            return Wrapper("unbound", cls=found[1], name=name)
        if type(raw) is Wrapper:
            return (yield from operation_library.descriptor(self, raw, None, v, node))
        if type(raw) is Inst and self.find(raw.cls, "__get__") is not None:
            return (yield from self.attach(raw, None, v, node))
        return raw

    def super_attribute(self, v, name, node):
        cls = v.self if type(v.self) is Klass else v.self.cls
        found = self.find(cls, name, v.start)
        if found is None:
            self.assume("external", "base method")
            return Wrapper("external_method", name=f"?.{name}", receiver=v.self)
        raw = found[0]
        if type(raw) is Native:
            return Wrapper("unbound", cls=found[1], name=name, receiver=v.self)
        if type(raw) is Extern and type(found[1]) is Extern:
            return Wrapper("external_method", name=raw.name, receiver=v.self)
        if name == "__new__":
            return raw.parts["fn"] if type(raw) is Wrapper else raw
        inst = v.self if type(v.self) is Inst else None
        return (yield from self.attach(raw, inst, cls, node))

    def view(self, v):
        """The live namespace of an instance. Each write on one side refreshes the other."""
        self.consult(v, None)
        box = self.views[id(v)][1] if id(v) in self.views else Map()
        self.views[id(v)] = self.views[id(box)] = v, box
        box.items = {key(Const(k)): (Const(k), x) for k, x in v.fields.items()}
        box.open |= v.open
        return box

    def refresh(self, box):
        """A write through the namespace dictionary reaches its instance."""
        if id(box) in self.views:
            v = self.views[id(box)][0]
            if any(type(k) is not Const for k, _ in box.items.values()):
                raise Stop("untracked attribute name")
            v.fields = {k.value: x for k, x in box.items.values()}
            v.open |= box.open

    def setattr(self, v, name, value, node, custom=True):
        t = type(v)
        self.effects += 1
        if name in ("__dict__", "__class__") or t is Klass and name == "__bases__":
            raise Stop("instance namespace replaced")
        if t is not Inst and name in ("__code__", "__defaults__", "__kwdefaults__"):
            raise Stop("function body replaced")
        if t is Klass and v.native:
            self.throw("TypeError", node)  # a builtin class is immutable
        self.wrote(v)
        self.changed(v)
        if self.wary and t in (Klass, Mod):
            self.placed.setdefault(id(v), []).append(value)
        if t in (Extern, Unknown):
            self.unsure(v, name, "__setattr__")
            self.expose(value, f"stored as {name}")
        if t is Inst:
            if custom:
                out = yield from self.ask(v, "__setattr__", [Const(name), value], node)
                if out is not MISSING:
                    return
            raw = self.overriding(v, name)
            if type(raw) is Wrapper:
                if raw.parts.get("fset") is None:
                    self.throw("AttributeError", node)
                yield from self.call(raw.parts["fset"], Args([v, value]), {}, node, None)
                return
            if raw is not None:
                yield from self.ask(raw, "__set__", [v, value], node)
                return
            if custom and v.cls.meta.get("frozen") or not self.storable(v.cls, name):
                self.throw("AttributeError", node)
            v.fields[name] = value
            if id(v) in self.views:
                self.view(v)
        elif t is Klass:
            if name in [m.fields["name"].value for m in v.meta.get("members", ())]:
                self.throw("AttributeError", node)
            v.ns[name] = value
            v.taint.pop(name, None)
        elif t is Mod:
            v.ns[name] = value
            v.taint.pop(name, None)
        elif t in (Func, Mock):
            v.fields[name] = value
        elif t is Method:
            self.throw("AttributeError", node)
        elif t is Extern:
            self.overrides[f"{v.name}.{name}"] = value
        elif t is Wrapper:
            v.parts.setdefault("fields", {})[name] = value
        elif t is not Unknown:
            self.throw("AttributeError", node)

    @staticmethod
    def storable(cls, name):
        """False when every class in the order has slots and none of them has this name."""
        for c in cls.mro:
            if type(c) is Klass and c.native == "object":
                continue
            if type(c) is not Klass or "__slots__" not in c.ns:
                return True
            if {name, "__dict__"} & operation_library.places(c):
                return True
        return False

    def delattr(self, v, name, node, custom=True):
        self.effects += 1
        self.wrote(v)
        self.consult(v, name)
        if type(v) is Klass and v.native:
            self.throw("TypeError", node)  # a builtin class is immutable
        table = v.fields if type(v) is Inst else getattr(v, "ns", None)
        if table is None or type(v) is not Inst and self.wary:
            raise Stop("deleted attribute")
        if type(v) is Inst:
            if custom:
                out = yield from self.ask(v, "__delattr__", [Const(name)], node)
                if out is not MISSING:
                    return
            raw = (self.find(v.cls, name) or [None])[0]
            if type(raw) is Wrapper and raw.kind == "property":
                if raw.parts.get("fdel") is None:
                    self.throw("AttributeError", node)
                yield from self.call(raw.parts["fdel"], Args([v]), {}, node, None)
                return
            if type(raw) is Inst:
                if (yield from self.ask(raw, "__delete__", [v], node)) is not MISSING:
                    return
        if getattr(v, "open", 0):
            operation_library.doubtful(self, "AttributeError", node)
        elif name not in table:
            self.throw("AttributeError", node)
        table.pop(name, None)
        if type(v) is not Inst:
            v.taint.pop(name, None)
        elif id(v) in self.views:
            self.view(v)

    def special(self, v, name, args, node):
        """Call a project special method or stop."""
        out = yield from self.ask(v, name, args, node)
        if out is not MISSING:
            return out
        if typename(v.data) in TYPES and provided(typename(v.data), name) is not MISSING:
            return (yield from self.native(v.data, name, Args(args), {}, node, None))
        if v.cls.opaque or v.open:
            for x in (v, *args):
                self.expose(x, f"outside {name}")
            self.assume("opaque", name)
            return drawn((), v.open)
        self.throw("TypeError", node)

    def data(self, v):
        return v.data if type(v) is Inst and v.data is not None else v

    # Containers

    def getitem(self, v, index, node):
        if type(v) is Inst:
            if v.data is None:
                return (yield from self.special(v, "__getitem__", [index], node))
            out = yield from self.ask(v, "__getitem__", [index], node)
            if out is not MISSING:
                return out
            missing = self.find(v.cls, "__missing__")
            if missing is not None and type(v.data) is Map:
                k = key(index)
                if k is not None and k not in v.data.items and not v.data.open:
                    return (yield from self.special(v, "__missing__", [index], node))
        if type(v) is Klass:
            if v.style == "enum":
                if type(index) is not Const:
                    self.assume("opaque", "subscript", node)
                    return Unknown()
                for m in v.meta["members"]:
                    if m.fields["name"].value == index.value:
                        return m
                self.throw("KeyError", node)
            found = self.find(v, "__class_getitem__")
            if found is not None and isinstance(found[0], (Func, Wrapper)):
                fn = found[0].parts["fn"] if type(found[0]) is Wrapper else found[0]
                return (yield from self.call(fn, Args([v, index]), {}, node, None))
            if found is not None or v.native:
                self.since("list.__class_getitem__", "TypeError", node)
            return v
        out = yield from operation_library.getitem(self, self.data(v), index, node)
        return located(out, (v,)) if type(v) in (Unknown, Wrapper) else out

    def setitem(self, v, index, value, node):
        self.effects += 1
        self.wrote(self.data(v))
        self.changed(v)
        self.hashed(index)
        if type(v) is Map:
            yield from operation_library.hashing(self, index, node)
        if type(index) is Wrapper and type(self.data(v)) is Seq:
            value = yield from self.collect((yield from self.listed(value, node)), node)
        if type(v) not in (Inst, Seq, Map):
            self.unsure(v, "__setitem__")
            self.doubt("subscript", v)
            self.expose(index, "stored key")
            self.expose(value, "stored item")
        if type(v) is Inst:
            if v.data is None:
                yield from self.special(v, "__setitem__", [index, value], node)
                return
            if (yield from self.ask(v, "__setitem__", [index, value], node)) is not MISSING:
                return
        operation_library.setitem(self, self.data(v), index, value, node)
        self.refresh(self.data(v))

    def iter(self, v, node, form=None, unordered=False):
        """The iterator of a value. `form` is the loop or clause, which may be asynchronous."""
        t = type(v)
        if t is Gen or t is Iter or t is Vague:
            return v
        if t is Inst:
            later = isinstance(form, ast.AsyncFor) or getattr(form, "is_async", 0)
            out = yield from self.ask(v, "__aiter__" if later else "__iter__", [], node)
            if type(out) is Inst:
                name = "__anext__" if later else "__next__"
                return Iter(lambda: self.step(out, name, node), [out])
            if out is not MISSING:
                return (yield from self.iter(out, node))
            if v.data is not None:
                return (yield from self.iter(v.data, node))
            if self.find(v.cls, "__getitem__") is not None:
                raise Stop("legacy sequence iteration")
            if v.cls.opaque or v.open:
                self.expose(v, "outside iteration")
                self.assume("opaque", "iteration", node)
                return Vague(None, not v.open & 1)
            self.throw("TypeError", node)
        if t is Klass and v.style == "enum":
            return operation_library.sequence(v.meta["members"])
        if t is Seq:
            if v.open and v.items:
                # The known members are present. An untracked one may come first.
                extra = [drawn(v.items, v.open)] if self.choose("open sequence") == 1 else []
                return operation_library.sequence([*extra, *v.items])
            if v.open:
                return loose(v)
            return self.members(v, node, v.items[:] if unordered else self.arranged(v))
        if t is Map:
            return loose(v) if v.open else self.members(v, node)
        if t is Const and isinstance(v.value, tuple):
            return operation_library.sequence(lift(tuple(v.value)).items)
        if t is Const and isinstance(v.value, (str, bytes)):
            return operation_library.sequence([Const(x) for x in v.value])
        if t is Wrapper and v.kind == "range":
            return operation_library.counted(v.parts["range"])
        if t is Unknown:
            self.doubt("iteration", v)
            if v.kind in ("int", "float", "bool", "NoneType"):
                self.throw("TypeError", node)
            if v.kind not in TYPES:
                self.unsure(v, "__iter__", "__next__", "__getitem__", "__aiter__", "__anext__")
                self.assume("opaque", "iteration", node)
            return Vague("str" if v.kind == "str" else None, plain(v), facts(v).get("file"))
        if t is Mock:
            items = operation_library.special(self, v, "__iter__", node, Seq("list"))
            return (yield from self.iter(items, node))
        if t is Host:
            return operation_library.host_iter(self, v, node)
        if t in (Const, Func, Method, Klass, Mod):
            self.throw("TypeError", node)
        return Vague(place=facts(v).get("file"))

    def arranged(self, box):
        """The members in one possible order. The source does not decide the order of a set."""
        left, out = [*box.items], []
        if box.kind not in ("set", "frozenset") or len(left) > 3:
            return operation_library.shuffled(box)
        while len(left) > 1:
            i = 0
            while i < len(left) - 1 and self.choose("set order") == 1:
                i += 1
            out.append(left.pop(i))
        return out + left

    def members(self, box, node, order=None):
        """Iterate over a tracked container, which the loop may change on the way."""
        root, part = (type(box) is Seq and box.source) or (box, operation_library.PARTS["keys"])
        state, first = [0], [*root.items]

        def pull():
            i, items = state[0], root.items
            if root.open and i is not None:
                raise Stop("container opened during iteration")
            if root.kind != "list" and [*items] != first:
                if len(items) != len(first):
                    self.throw("RuntimeError", node)
                raise Stop("container changed during iteration")
            if i is None or i >= len(items):
                state[0] = None
                return END
            state[0] += 1
            if box.kind in ("set", "frozenset"):
                return order[i]
            return items[i] if type(root) is Seq else part(*items[first[i]])
            yield

        return Iter(pull, [box])

    def next(self, it, node):
        """One member. Rules that count or pair members cannot follow an open-ended producer."""
        mark = next(CLOCK)
        value = yield from self.pull(it, node)
        if value is not END and self.open_since(mark):
            raise Stop("open-ended iterator")
        return value

    def open_since(self, mark):
        """Nonzero when a running producer repeats. Its member is an arbitrary one of many.

        Without a branch since the repetition began, the other members are built the same way.
        """
        flag = 0
        for clock, _, taken in self.loops:
            if clock > mark:
                flag |= OUTSIDE if len(self.taken) == taken else 1
        return flag

    def once(self, it, node):
        """Take a single member. The producer may not continue as if it had repeated once."""
        mark = next(CLOCK)
        value = yield from self.pull(it, node)
        self.spent |= {e[0] for e in self.loops if e[0] > mark}
        self.loops = [e for e in self.loops if e[0] <= mark]
        return value

    def pull(self, it, node):
        self.tick()
        if type(it) is Gen:
            state, value = self.resume(it, node)
            return END if state == "return" else value
        if type(it) is Iter:
            self.wrote(it)
            return (yield from it.pull())
        if type(it) is Inst:
            return (yield from self.step(it, "__next__", node))
        raise Stop("unsupported iterator")

    def step(self, it, name, node):
        """The next member of a project iterator."""
        later = name == "__anext__"
        self.catching += 1
        self.ending += 1
        try:
            out = yield from self.ask(it, name, [], node)
            if out is MISSING:
                raise Stop("unsupported iterator")
            return (yield from self.await_(out, node)) if later else out
        except Raised as exc:
            failure = exc
        finally:
            self.catching -= 1
            self.ending -= 1
        if self.accepts(failure, "StopAsyncIteration" if later else "StopIteration"):
            return END
        raise failure

    def hint(self, v, name, node):
        """Ask for a length that only prepares a list. A TypeError counts as no answer."""
        self.catching += 1
        try:
            return (yield from self.ask(v, name, [], node))
        except Raised as exc:
            failure = exc
        finally:
            self.catching -= 1
        if self.accepts(failure, "TypeError"):
            return MISSING
        raise failure

    def listed(self, v, node):
        """The iterator that Python turns into a list. It would be asked for its length first."""
        if type(v) is Inst and v.data is None:
            v = yield from self.iter(v, node)
            made = v.source if type(v) is Iter and type(v.source) is list else []
            for x in made:
                for name in ("__len__", "__length_hint__") if type(x) is Inst else ():
                    if any(self.locate(x.cls, name)):
                        raise Stop("length of an iterator")
        return v

    def spread(self, v, node):
        """The members of a starred operand. An object also gives its length, as a hint."""
        if type(v) is Inst:
            it, answer = (yield from self.iter(v, node)), MISSING
            for name in ("__len__", "__length_hint__"):
                if answer is MISSING:
                    answer = yield from self.hint(v, name, node)
            v = it
        items = yield from self.collect(v, node)
        return Seq("list", self.arranged(items), items.open)

    def collect(self, v, node, most=None):
        """Materialize an iterable. The result is open when any member is untracked."""
        if type(v) is Inst and (yield from self.hook(v, "__iter__", node)) is None:
            v = self.data(v)
        if type(v) is Seq:
            return v
        it = yield from self.iter(v, node)
        if type(it) is Vague:
            return Seq("list", [], OUTSIDE if it.outside else 1)
        out, vague, mark = [], 0, next(CLOCK)
        while True:
            value = yield from self.pull(it, node)
            if value is END:
                return Seq("list", out, vague)
            vague |= self.open_since(mark)
            out.append(value)
            if most is not None and len(out) > most:
                return Seq("list", out, vague)
            if len(out) > LIMITS["items"]:
                raise Stop("container limit")

    def native(self, v, name, args, kw, node, f):
        seen = self.offers
        if type(v) is not Const:
            self.effects += 1
        if name in operation_library.MUTATORS:
            self.wrote(self.data(v))
        start, used = next(CLOCK), args[:1] if name in operation_library.KEYED else args
        used = () if name in operation_library.EXACT else (*used, *kw.values())
        try:
            out = yield from operation_library.native(self, v, name, args, kw, node, f)
        except Raised:
            self.unasked(start, used, f"method {name}")
            raise
        self.unasked(start, used, f"method {name}")
        if name in operation_library.MUTATORS:
            self.refresh(self.data(v))
        if self.wary:
            self.lost(out, (*args, *kw.values()), f"untracked {name}")
        self.undecided(seen, out, (v, *args, *kw.values()), f"method.{name}", node)
        return out

    def truth(self, v, node):
        """True, False or None. Never guesses."""
        t = type(v)
        if t is Const:
            return bool(v.value)
        if t in (Seq, Map):
            return True if v.items else None if v.open else False
        if t is Unknown:
            self.unsure(v, "__bool__", "__len__")
            if v.link is not None and v.link[2] in v.link[1]:
                return v.link[1][v.link[2]] is v.link[3]
            if v.known.get("none"):
                return False
            if "release" in v.known:
                answers = {v.known["release"](x) for x in self.releases}
                return answers.pop() if len(answers) == 1 else None
            return v.known.get("truth")
        if t is Inst:
            for name in ("__bool__", "__len__"):
                out = yield from self.ask(v, name, [], node)
                if out is not MISSING:
                    return (yield from self.truth(out, node))
            if v.data is not None:
                return (yield from self.truth(v.data, node))
            return None if v.cls.opaque and v.cls.style is None else True
        if t is Wrapper:
            if v.kind == "range":
                return bool(v.parts["range"])
            return None if v.kind in ("opaque_attribute", "approx") else True
        if t is Mock and "__bool__" in v.fields:
            return (
                yield from self.truth(operation_library.special(self, v, "__bool__", node), node)
            )
        return None if t is Extern else True

    def text(self, v, name, node):
        """str() or repr(), entering a project formatter when one exists."""
        if name == "__ascii__":
            out = yield from self.text(v, "__repr__", node)
            if type(out) is not Const or not isinstance(out.value, str):
                return out
            return Const(out.value.encode("ascii", "backslashreplace").decode())
        if type(v) is Const:
            if operation_folding.local(v.value) and (name == "__repr__" or "/" in str(v.value)):
                return foreign("str")
            if isinstance(v.value, (str, int, bool, type(None))) or name == "__repr__":
                out = str(v.value) if name == "__str__" else repr(v.value)
                return Const(out) if len(out) <= LIMITS["text"] else Unknown("str")
            return Const(str(v.value))
        if type(v) is Inst:
            for key_ in (name, "__repr__") if name == "__str__" else (name,):
                out = yield from self.ask(v, key_, [], node)
                if out is not MISSING:
                    return out
            if "args" in v.fields and self.subclass(v.cls, NATIVE["BaseException"]):
                items = getattr(v.fields["args"], "items", None)
                if type(items) is not list or getattr(v.fields["args"], "open", 1):
                    self.assume("opaque", "text", node)
                    return foreign("str")
                if len(items) == 1 and name == "__str__":
                    quoted = self.subclass(v.cls, NATIVE["KeyError"])
                    name = "__repr__" if quoted else "__str__"
                    return (yield from self.text(items[0], name, node))
                # A system error shows its number and its text as they are.
                shown = 2 * bool(name == "__str__" and self.subclass(v.cls, NATIVE["OSError"]))
                group = name == "__str__" and self.subclass(v.cls, NATIVE["BaseExceptionGroup"])
                for i, x in enumerate(() if group else items):
                    yield from self.text(x, "__str__" if i < shown else "__repr__", node)
            elif v.data is not None and v.cls.style is None:
                return (yield from self.text(v.data, name, node))
            elif self.wary and v.cls.style in ("dataclass", "namedtuple"):
                for x in v.fields.values() if v.data is None else v.data.items:
                    yield from self.text(x, "__repr__", node)
        self.unsure(v, name, "__repr__")
        if type(v) in (Seq, Map):
            items = v.items if type(v) is Seq else [x for p in v.items.values() for x in p]
            for x in items:
                yield from self.text(x, "__repr__", node)
            try:
                out = repr(python(v))
                if len(out) <= LIMITS["text"] and not unordered(v):
                    return Const(out)
            except ValueError:
                pass
        return Unknown("str")


def drive(gen):
    """Run a producer coroutine that must not suspend."""
    try:
        gen.send(None)
    except StopIteration as done:
        return done.value
    raise Stop("yield outside a generator")


__all__ = ["ARITHMETIC", "Frame", "Reached", "Run", "World", "drive", "lift"]
