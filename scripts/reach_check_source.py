"""Parsed files, lexical scopes and module owners of one snapshot. The text stays inert."""

import ast
import functools
import hashlib
import json
import sys
import warnings

MAX_TEXT = 2_000_000
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
SCOPES = (*FUNCTIONS, ast.ClassDef)
COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
SUSPENDING = (ast.Yield, ast.YieldFrom, ast.Await, ast.AsyncFor, ast.AsyncWith)
# Removed after 3.11, or present under these names only in Python 2.
CHECKOUT = "<checkout>"  # the import name of a repository root that is a package
RETIRED = frozenset("asynchat asyncore distutils imp smtpd".split())
PYTHON2 = frozenset(
    "StringIO cStringIO cPickle ConfigParser Queue urllib2 urlparse httplib HTMLParser commands "
    "__builtin__ copy_reg SocketServer SimpleHTTPServer BaseHTTPServer Cookie cookielib "
    "htmlentitydefs itertools_compat thread dummy_thread exceptions sets UserDict".split()
)


class Unreadable(Exception):
    """A snapshot that supports no claim."""


def span(node):
    return (node.lineno, node.col_offset, node.end_lineno, node.end_col_offset)


def digest(snapshot):
    text = json.dumps(snapshot, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def mangled(name, owner):
    """Private names inside a class body carry the class name."""
    if owner is None or not name.startswith("__") or name.endswith("__") or "." in name:
        return name
    owner = owner.lstrip("_")
    return f"_{owner}{name}" if owner else name


def undocumented(body):
    """The statements of a body without its docstring."""
    first = body[0] if body else None
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
        if type(first.value.value) is str:
            return body[1:]
    return body


def targets(node):
    """Names that a target expression binds."""
    return [
        n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    ]


class Code:
    """Local names, declarations and suspension points of one scope."""

    __slots__ = (
        "coroutine",
        "generator",
        "kind",
        "mangle",
        "names",
        "node",
        "nonlocals",
        "outer",
        "path",
        "qual",
        "starred",
        "suspends",
        "symbol",
        "title",
    )

    def __init__(self, node, kind, path, qual, mangle):
        self.node, self.kind, self.path, self.qual, self.mangle = node, kind, path, qual, mangle
        self.symbol, self.title = f"{path}::{qual or '<module>'}", ""
        self.names, self.outer, self.nonlocals, self.suspends = set(), set(), set(), set()
        self.generator = self.starred = False
        self.coroutine = isinstance(node, ast.AsyncFunctionDef)


class Source:
    """One file with the scope of every function, lambda and class in it."""

    def __init__(self, path, text):
        self.path, self.text = path, text
        if len(text) > MAX_TEXT:
            raise Unreadable(f"{path} is too large")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self.tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
            raise Unreadable(f"{path} does not parse: {type(error).__name__}") from None
        self.codes = {}
        self.module = Code(self.tree, "module", path, "", None)
        self.codes[id(self.tree)] = self.module
        for stmt in self.tree.body:
            self._visit(stmt, self.module, False)

    def _enter(self, node, outer):
        name = "<lambda>" if isinstance(node, ast.Lambda) else node.name
        qual = f"{outer.qual}.{name}" if outer.qual else name
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        code = Code(node, kind, self.path, qual, name if kind == "class" else outer.mangle)
        link = ".<locals>." if outer.kind == "function" else "."
        code.title = f"{outer.title}{link}{name}" if outer.title else name
        self.codes[id(node)] = code
        if kind == "function":
            a = node.args
            for arg in (*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg):
                if arg is not None:
                    code.names.add(mangled(arg.arg, code.mangle))
        body = [node.body] if isinstance(node, ast.Lambda) else node.body
        for item in body:
            self._visit(item, code, False)
        code.names -= code.outer | code.nonlocals

    def _visit(self, node, code, inner):
        """Record what this scope binds. Return whether the node can suspend the scope."""
        kind = type(node)
        if kind in SCOPES:
            self._enter(node, code)
            if kind is not ast.Lambda:
                code.names.add(mangled(node.name, code.mangle))
            hit = any([self._visit(part, code, inner) for part in header(node)])
            if hit:
                code.suspends.add(id(node))
            return hit
        hit = kind in SUSPENDING
        if kind in (ast.Yield, ast.YieldFrom):
            code.generator = True
        elif kind is ast.Name:
            if not inner and not isinstance(node.ctx, ast.Load):
                code.names.add(mangled(node.id, code.mangle))
            return False
        elif kind is ast.Constant:
            return False
        elif kind is ast.NamedExpr:
            code.names.add(mangled(node.target.id, code.mangle))
        elif kind is ast.Global:
            code.outer.update(mangled(n, code.mangle) for n in node.names)
        elif kind is ast.Nonlocal:
            code.nonlocals.update(mangled(n, code.mangle) for n in node.names)
        elif kind in (ast.Import, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    code.starred = True
                else:
                    bound = alias.asname or alias.name.split(".")[0]
                    code.names.add(mangled(bound, code.mangle))
        elif kind is ast.ExceptHandler and node.name:
            code.names.add(mangled(node.name, code.mangle))
        elif kind in (ast.MatchAs, ast.MatchStar) and node.name:
            code.names.add(node.name)
        elif kind is ast.MatchMapping and node.rest:
            code.names.add(node.rest)
        elif kind is ast.comprehension:
            hit = bool(node.is_async)
            self._visit(node.target, code, True)
            parts = [self._visit(part, code, inner) for part in (node.iter, *node.ifs)]
            hit = any([hit, *parts])
            if hit:
                code.suspends.add(id(node))
            return hit
        for child in ast.iter_child_nodes(node):
            hit = self._visit(child, code, inner) or hit
        if hit:
            code.suspends.add(id(node))
        return hit


def header(node):
    """Expressions of a definition that its enclosing scope evaluates."""
    if isinstance(node, ast.ClassDef):
        return [*node.decorator_list, *node.bases, *(k.value for k in node.keywords)]
    defaults = [*node.args.defaults, *(d for d in node.args.kw_defaults if d is not None)]
    return defaults if isinstance(node, ast.Lambda) else [*node.decorator_list, *defaults]


@functools.lru_cache(maxsize=512)
def load(path, text):
    return Source(path, text)


class Snapshot:
    """The parsed files of one revision and the owners of module names."""

    def __init__(self, files):
        self.files = {p: t for p, t in files.items() if p.endswith(".py")}
        self.sources = {path: load(path, text) for path, text in sorted(self.files.items())}
        self.folders, self._tests = {""}, None
        for path in self.files:
            parts = path.split("/")[:-1]
            self.folders.update("/".join(parts[: i + 1]) for i in range(len(parts)))

    def package(self, folder):
        return _join(folder, "__init__.py") in self.files

    def place(self, path):
        """The folder that the runner puts on the path for a file, and its dotted name."""
        folder, _, name = path.rpartition("/")
        parts = [] if name == "__init__.py" else [name.removesuffix(".py")]
        while folder and self.package(folder):
            folder, _, name = folder.rpartition("/")
            parts.insert(0, name)
        if not folder and self.package(""):
            # The checkout is itself a package. The folder above it and its name are unknown.
            return None, ".".join([CHECKOUT, *parts])
        return folder, ".".join(parts)

    def _direct(self, folder, name):
        """Owners of one name below one folder: packages, plain modules, then bare folders."""
        full = _join(folder, name)
        found = [p for p in (f"{full}/__init__.py", f"{full}.py") if p in self.files]
        return found, full if full in self.folders and not found else None

    def runner_folders(self):
        """The folders that the runner puts on the path for the test files of the project."""
        if self._tests is None:
            names = {p: p.rpartition("/")[2].removesuffix(".py") for p in self.files}
            tests = [p for p, n in names.items() if n.startswith("test_") or n.endswith("_test")]
            self._tests = sorted({self.place(p)[0] for p in tests} - {None})
        return self._tests

    def owner(self, dotted, roots, anywhere=False):
        """Return (path or None, folder or None), None for an outside name, or a problem text.

        `anywhere` holds once the project has changed the import path.
        """
        first, _, rest = dotted.partition(".")
        if first == CHECKOUT:
            return self._below(dotted, "__init__.py", "", rest)
        owners, bare = self._owners(first, roots)
        if first in sys.stdlib_module_names or first in RETIRED:
            return f"{first} has a captured and a standard owner" if owners else None
        if not owners and not bare:
            places = [f for f in sorted(self.folders) if not self.package(f)]
            owners, bare = self._owners(first, places)
        else:
            more = sorted(self.folders) if anywhere else self.runner_folders()
            places = [f for f in more if not self.package(f)]
            owners += [p for p in self._owners(first, places)[0] if p not in owners]
        if len(owners) > 1:
            return f"{first} has two owners"
        if owners:
            path, folder = owners[0], owners[0].removesuffix("/__init__.py")
            folder = folder if path.endswith("/__init__.py") else None
        elif len(bare) == 1:
            path, folder = None, bare[0]
        else:
            return f"{first} has two folders" if bare else None
        return self._below(dotted, path, folder, rest)

    def _below(self, dotted, path, folder, rest):
        """The owner of the remaining names below a package or a bare folder."""
        for name in rest.split(".") if rest else ():
            if folder is None:
                return ()
            found, below = self._direct(folder, name)
            if len(found) > 1:
                return f"{dotted} has two owners"
            if not found and below is None:
                return ()
            path = found[0] if found else None
            folder = below or (path.removesuffix("/__init__.py") if "__init__" in path else None)
        return path, folder

    def _owners(self, first, roots):
        owners, bare = [], []
        for root in dict.fromkeys(roots):
            found, folder = self._direct(root, first)
            owners += [p for p in found if p not in owners]
            if folder is not None and folder not in bare and self._holds_code(folder):
                bare.append(folder)
        return owners, bare

    def _holds_code(self, folder):
        return any(p.startswith(f"{folder}/") for p in self.files)


def _join(folder, name):
    return f"{folder}/{name}" if folder else name
