"""Code in a collected file that no comparison of state covers.

The rules are in datasets/cross-file-state-v1/CONTRACT.md, section 9 and the additions. They look at
the syntax alone. A spelling that hides what is changed or who runs it is a reason to keep a test.
"""

import ast
import builtins
from collections.abc import Iterator
from logging import Formatter, Handler, Logger
from typing import Any

from scripts import operation_bypass
from scripts.operation_library import STDLIB

DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
SETTERS = frozenset("setattr delattr setitem delitem".split())
PATCHERS = frozenset("patch object dict multiple".split())
# Calls that leave something running, or change how later code runs.
STARTERS = frozenset(
    """Thread Timer ThreadPoolExecutor ProcessPoolExecutor Process fork start_new_thread
    create_task ensure_future call_soon call_soon_threadsafe call_later call_at run_in_executor
    add_done_callback add_signal_handler settrace setprofile settrace_all_threads
    setprofile_all_threads reload syspath_prepend addaudithook addpackage addsitedir
    finalize""".split()
)
BUILTIN = frozenset("exec eval compile __import__ breakpoint".split())
TABLES = frozenset("modules path meta_path path_hooks path_importer_cache".split())
TOOLS = frozenset(
    """gc ctypes builtins signal atexit multiprocessing faulthandler site copyreg code codeop
    runpy cProfile profile trace bdb pdb""".split()
)
READS = frozenset(
    """get keys values items copy index count join isdisjoint issubset issuperset union difference
    intersection symmetric_difference startswith endswith split format""".split()
)
# Ways to a module, a frame or an object without its name.
MIRRORS = frozenset(
    """resolve_name getmodule module_from_spec exec_module load_module get_referrers get_objects
    get_referents _getframe currentframe f_globals f_locals f_back f_builtins tb_frame gi_frame
    cr_frame getouterframes getinnerframes _current_frames getclosurevars walk_stack
    get_type_hints get_annotations walk_packages entry_points TestLoader defaultTestLoader
    Unpickler""".split()
)
# Calls that import the module that a text names.
IMPORTERS = frozenset("importorskip import_module find_spec".split())
STORED = frozenset("pickle _pickle marshal shelve dill cloudpickle joblib".split())
GIVEN = frozenset(
    """monkeypatch tmp_path tmp_path_factory tmpdir tmpdir_factory capsys capsysbinary capfd
    capfdbinary caplog recwarn cache record_property""".split()
)
# Calls that run a text as code, or other tests.
RUNNING = {"timeit": "timeit repeat Timer"}
RUNNING |= {"pytest": "main console_main", "unittest": "main", "doctest": "testmod testfile"}
# What a fixture may ask its request. Everything else leads to the runner and other tests.
ASKED = frozenset("param addfinalizer cls instance module function scope fixturename".split())
ENTERING = frozenset("__enter__ __exit__ __aenter__ __aexit__".split())
RUNNER = frozenset("pytestconfig pytester testdir session config mocker".split())
LOGGING = frozenset(
    """addHandler addFilter setLoggerClass setLogRecordFactory dictConfig fileConfig setFormatter
    captureWarnings""".split()
)
EMITTING = frozenset(
    "emit handle filter format formatTime formatException formatMessage makeRecord".split()
)
# Special names that only read, or that the comparison follows under their usual spelling.
OPEN = frozenset(
    """__name__ __init__ __file__ __doc__ __qualname__ __module__ __version__ __class__ __cause__
    __context__ __traceback__ __str__ __repr__ __eq__ __ne__ __lt__ __le__ __gt__ __ge__ __hash__
    __len__ __iter__ __next__ __enter__ __exit__ __aenter__ __aexit__ __call__ __getitem__
    __contains__ __new__ __bool__ __int__ __float__ __index__ __add__ __sub__ __mul__ __members__
    __mro__ __bases__ __annotations__ __author__ __all__ __format__ __bytes__ __post_init__
    __getstate__ __reduce__ __await__ __aiter__ __anext__ __del__ __dataclass_fields__
    __origin__ __args__ __copy__ __deepcopy__ __suppress_context__ __notes__ __main__""".split()
)
KEEPING = frozenset(
    """append add extend insert update setdefault remove discard map filter sort partial wraps
    raises warns patch object""".split()
)
# Outside calls that only look at a module, class or function that they receive.
HARMLESS = frozenset(name for name in dir(builtins) if name[:1].islower()) - {
    "setattr", "delattr", "vars", "exec", "eval", "compile", "globals", "locals",
}  # fmt: skip
HARMLESS |= frozenset(
    """raises warns deprecated_call patch object multiple Mock MagicMock AsyncMock NonCallableMock
    create_autospec PropertyMock mock_open defaultdict partial namedtuple deepcopy copy dumps cast
    signature isclass isfunction ismethod iscoroutinefunction getsource getdoc approx reduce param
    parametrize wraps fields is_dataclass asdict astuple replace Counter
    skipif xfail usefixtures fixture NamedTuple TypeVar fromkeys""".split()
)
HARMLESS |= READS
LOGGERS = frozenset(n for c in (Logger, Handler, Formatter) for n in dir(c) if n[:1] != "_")


def top(name: str) -> str:
    return name.partition(".")[0]


def last(node: Any) -> str | None:
    return getattr(node, "attr", getattr(node, "id", None))


def text(node: Any) -> str | None:
    value = getattr(node, "value", None) if isinstance(node, ast.Constant) else None
    return value if isinstance(value, str) else None


MAIN = ast.dump(ast.parse('__name__ == "__main__"', mode="eval").body)


def outside(tree: Any) -> Iterator[Any]:
    """Everything of a module that runs when it is imported, without the bodies of functions."""
    pending: list[Any] = [tree]
    while pending:
        x = pending.pop()
        if isinstance(x, ast.If) and ast.dump(x.test) == MAIN:
            pending += x.orelse
            continue
        yield x
        body = x.body if isinstance(x, DEFS) else [x.body] if isinstance(x, ast.Lambda) else ()
        pending += [c for c in ast.iter_child_nodes(x) if not any(c is b for b in body)]


class Refusals:
    """The reasons of one revision. The answers for one function are kept."""

    def __init__(self, world: Any, run: Any):
        self.world, self.run = world, run
        self.packages: dict[str, set[str]] = {}
        self.sources: dict[str, dict[str, str]] = {}
        self.known: dict[tuple[int, bool], tuple[list[str], set[str]]] = {}

    def of(self, node: Any, path: str, startup: bool, allowed: set[str]) -> list[str]:
        """Every reason in this function, or in the part of a module that its import runs."""
        key = id(node), startup
        if key not in self.known:
            parts = list(outside(node) if startup else ast.walk(node))
            used = {n for x in parts if isinstance(x, IMPORTS) for n in self.imported(x, path)}
            self.known[key] = list(dict.fromkeys(self.reasons(parts, path, startup))), used
        reasons, used = self.known[key]
        return [*reasons, *(f"{n} is no package of the proof" for n in sorted(used - allowed))]

    def reasons(self, parts: list[Any], path: str, startup: bool) -> Iterator[str]:
        origin = self.origin(path)
        called = {id(x.func) for x in parts if isinstance(x, ast.Call)}
        third = self.outer(path) - {"pytest", "_pytest"}
        for x in parts:
            if isinstance(x, DEFS):
                names = {a.arg for a in (*x.args.posonlyargs, *x.args.args, *x.args.kwonlyargs)}
                for name in sorted(names & RUNNER):
                    if not self.functions(name):
                        yield f"it uses the runner through {name}"
            elif isinstance(x, ast.Call):
                yield from self.call(x, origin, bool(third), startup)
            elif isinstance(x, ast.Attribute):
                yield from self.attribute(x, parts, origin, startup)
            elif isinstance(x, ast.Name):
                if top(origin.get(x.id, "")) in TOOLS:
                    yield f"{x.id} of {origin[x.id]}"
                if origin.get(x.id, "").startswith(("importlib.resources", "importlib_resources")):
                    yield f"{x.id} imports the package that it reads"
                if x.id in ("setattr", "delattr") and id(x) not in called:
                    yield f"{x.id} is passed on"
                if x.id in MIRRORS:
                    yield f"{x.id} finds an object by itself"
                if x.id == "__builtins__":
                    yield "it uses __builtins__"

    def call(self, x: Any, origin: dict[str, str], third: bool, startup: bool) -> Iterator[str]:
        name, own = last(x.func) or "", isinstance(x.func, ast.Attribute)
        owner = last(getattr(x.func, "value", None))
        if name in STARTERS and not self.functions(name) or not own and name in BUILTIN:
            yield f"{name}()"
        if startup and not own and name == "input":
            yield "it reads standard input"
        source = top(origin.get(owner or "", "") if own else origin.get(name, ""))
        if name in RUNNING.get(source, "").split():
            yield f"{name}() runs other code"
        if source == "pkgutil" and name in ("get_data", "get_loader", "find_loader"):
            yield f"{name}() imports the package that it reads"
        for k in x.keywords:  # inspect.signature(f, eval_str=True) runs the texts of annotations
            constant = getattr(k.value, "value", True) is False
            if k.arg == "eval_str" and not constant or k.arg is None and name == "signature":
                yield f"{name}() runs annotations"
        conditions = [*x.args, *(k.value for k in x.keywords if k.arg == "condition")]
        if name in ("skipif", "xfail") and any(text(a) is not None for a in conditions):
            yield "a condition in a text"
        first = x.args[0] if x.args else None
        if name in IMPORTERS and text(first) is None:
            yield f"{name}() imports an unknown module"
        if name == "getfixturevalue" and (text(first) not in GIVEN or self.functions(text(first))):
            yield "it asks for a fixture while it runs"
        if source in STORED and name in ("load", "loads", "open", "DbfilenameShelf"):
            if last(getattr(first, "func", None)) != "dumps":
                yield f"{name}() of {source} can start any code"
        if name in ("dictConfig", "fileConfig"):
            yield f"{name}() can start any code"
        if name in ENTERING and not mine(x.func):
            yield f"it calls {name} by hand"
        if name in LOGGING or owner in ("handlers", "filters") and name not in READS:
            table = operation_bypass.names(self.world).defs
            if EMITTING & table.keys() or self.hands(x):
                yield f"{name}() keeps captured code"
        elif (
            own
            and self.hands(x)
            and top(origin.get(first_name(x.func), "")) not in ("", "unittest")
        ):
            if name in KEEPING - {"map", "filter", "sort", "partial", "wraps", "raises", "warns"}:
                yield f"{name}() gives captured code to outside code"
        elif third and own and name not in KEEPING and self.hands(x):
            if not name.startswith("assert") and not self.functions(name):
                yield f"{name}() may keep captured code"
        if name in SETTERS | PATCHERS and x.args:
            full = text(first) or ""
            if system(first) or full.startswith("builtins.") or top(full) in TOOLS:
                yield "it changes how code is found"
            if full.startswith("sys.") and full.split(".")[1] in TABLES:
                yield "it changes how code is found"
        if name in ("parametrize", "fixture"):
            for k in x.keywords:
                if k.arg == "ids" and not self.named(k.value):
                    yield "row names from an unknown function"

    def attribute(
        self, x: Any, parts: list[Any], origin: dict[str, str], startup: bool
    ) -> Iterator[str]:
        name, owner = x.attr, x.value
        known = name in ASKED or name == "getfixturevalue"
        if isinstance(owner, ast.Name) and owner.id == "request" and not known:
            yield f"it uses request.{name}"
        if startup and name == "stdin":
            yield "it reads standard input"
        if name in MIRRORS:
            yield f"{name} finds an object by itself"
        if name == "resources" and top(origin.get(first_name(x) or "", "")) == "importlib":
            yield f"{name} imports the package that it reads"
        if name in ("undo", "stop", "stopall") and not isinstance(x.ctx, ast.Load):
            yield f"it replaces {name}"
        if system(x) and changed(x, parts):
            yield f"it changes sys.{name}"
        if name in LOGGERS | {"handlers", "filters"} and not isinstance(x.ctx, ast.Load):
            if not mine(x) and any(
                isinstance(p, ast.Assign) and x in p.targets and self.code(p.value) for p in parts
            ):
                yield f"it replaces {name} of a logger"
        if name[:2] == "__" == name[-2:] and len(name) > 4:
            own = mine(x)
            if name == "__setattr__" and last(owner) == "object":
                own |= any(
                    isinstance(p, ast.Call)
                    and p.func is x
                    and p.args
                    and getattr(p.args[0], "id", None) == "self"
                    for p in parts
                )
            if not own and (name not in OPEN or not isinstance(x.ctx, ast.Load)):
                yield f"it uses {name}"

    def named(self, value: Any) -> bool:
        """Row names that are texts, or that a captured function gives."""
        if isinstance(value, (ast.List, ast.Tuple)):
            return all(isinstance(x, ast.Constant) for x in value.elts)
        if isinstance(value, ast.Name):
            return value.id in ("str", "repr") or bool(self.functions(value.id))
        return isinstance(value, (ast.Constant, ast.Lambda))

    def functions(self, name: str | None) -> list[Any]:
        found = operation_bypass.names(self.world).defs.get(name, ())
        return [n for n in found if isinstance(n, (*DEFS, ast.ClassDef))]

    def hands(self, call: ast.Call) -> bool:
        """Does this call receive a captured function or class?"""
        for a in (*call.args, *(k.value for k in call.keywords)):
            if isinstance(a, ast.Lambda) and not self.harmless(a):
                return True
            if isinstance(a, ast.Call) and last(call.func) in KEEPING and self.code(a):
                return True
            if isinstance(a, (ast.Name, ast.Attribute)) and self.functions(last(a)):
                return True
        return False

    def code(self, value: Any) -> bool:
        """Can this value start captured code?"""
        if isinstance(value, (ast.List, ast.Tuple)):
            return any(map(self.code, value.elts))
        if isinstance(value, ast.Call):
            return bool(self.functions(last(value.func)))
        if isinstance(value, ast.Lambda):
            return not self.harmless(value)
        return bool(self.functions(last(value)))

    @staticmethod
    def harmless(fn: ast.Lambda) -> bool:
        """A function whose whole body reads its own arguments with builtin operations."""
        own = {a.arg for a in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)}
        for x in ast.walk(fn.body):
            if isinstance(x, ast.Name) and x.id not in own | PLAIN:
                return False
            if isinstance(x, (ast.NamedExpr, ast.Yield, ast.YieldFrom, ast.Await, ast.Lambda)):
                return False
            if isinstance(x, ast.Attribute) and x.attr not in PLAIN:
                return False
        return True

    # Names of a file

    def origin(self, path: str) -> dict[str, str]:
        """Every name that an import binds, with the outside module behind it."""
        if path not in self.sources:
            found: dict[str, str] = {}
            for x in ast.walk(self.world.side.trees[path]):
                if isinstance(x, ast.Import):
                    found |= {a.asname or top(a.name): a.name for a in x.names}
                elif isinstance(x, ast.ImportFrom) and x.module and not x.level:
                    found |= {a.asname or a.name: f"{x.module}.{a.name}" for a in x.names}
            self.sources[path] = {k: v for k, v in found.items() if not self.captured(v, path)}
        return self.sources[path]

    def outer(self, path: str) -> set[str]:
        """Packages outside of the standard library that a file imports somewhere."""
        if path not in self.packages:
            self.packages[path] = {
                name
                for x in ast.walk(self.world.side.trees[path])
                if isinstance(x, IMPORTS)
                for name in self.imported(x, path)
            }
        return self.packages[path]

    def imported(self, x: Any, path: str) -> Iterator[str]:
        names = [a.name for a in x.names] if isinstance(x, ast.Import) else [x.module or ""]
        for name in names if not getattr(x, "level", 0) else ():
            if top(name) not in STDLIB and not self.captured(name, path):
                yield top(name)

    def captured(self, name: str, path: str) -> bool:
        """Is this one of the files of the run? The import of all files has already found it."""
        if top(name) in STDLIB or top(name) not in self.world.tops:
            return False
        found = self.world.find(top(name), path, self.run.bases, self.run.moved)
        return found is not None or bool(self.world.space(top(name), path, self.run.bases))


IMPORTS = (ast.Import, ast.ImportFrom)
# Operations of builtin values that change nothing.
PLAIN = frozenset(
    """isinstance str int float bool len list tuple dict set frozenset sorted min max sum abs round
    any all repr type join strip lstrip rstrip lower upper split replace startswith endswith get
    format title capitalize None True False""".split()
)


def mine(x: Any) -> bool:
    """An attribute of `self` or of `super()`."""
    owner = getattr(x, "value", None)
    if isinstance(owner, ast.Call):
        return last(owner.func) == "super"
    return isinstance(owner, ast.Name) and owner.id == "self"


def first_name(node: Any) -> str:
    """The name at the start of `name.attribute[index].attribute`."""
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
    return node.id if isinstance(node, ast.Name) else ""


def system(x: Any) -> bool:
    """`sys.modules`, `sys.path` and their like."""
    return isinstance(x, ast.Attribute) and x.attr in TABLES and last(x.value) == "sys"


def changed(x: Any, parts: list[Any]) -> bool:
    """Is this table more than read?"""
    if not isinstance(x.ctx, ast.Load):
        return True
    for p in parts:
        if isinstance(p, ast.Subscript) and p.value is x:
            return not isinstance(p.ctx, ast.Load)
        if isinstance(p, ast.Attribute) and p.value is x:
            return p.attr not in READS
        if isinstance(p, ast.Compare) and any(c is x for c in p.comparators):
            return False
        if isinstance(p, (ast.For, ast.comprehension)) and p.iter is x:
            return False
    return True


__all__ = [
    "DEFS",
    "HARMLESS",
    "IMPORTS",
    "PATCHERS",
    "READS",
    "SETTERS",
    "Refusals",
    "last",
    "outside",
]
__all__ += ["text", "top"]
