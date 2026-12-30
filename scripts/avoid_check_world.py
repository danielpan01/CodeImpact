"""One revision for the abstract run: module lookup, scopes and changed startup statements."""

import ast
import posixpath
import re
import sys

from scripts.avoid_check_diff import (
    COMPREHENSIONS,
    DEFINITIONS,
    FUNCTIONS,
    IMPORTS,
    definitions,
    own_name,
    shape,
    span,
)
from scripts.avoid_check_digest import digest_of
from scripts.avoid_check_names import uses_of
from scripts.avoid_check_values import Broken

ROOTS = ("", "src", "lib", "python")
OUTSIDE = sys.stdlib_module_names | {
    "asynchat",
    "asyncore",
    "distutils",
    "imp",
    "smtpd",
    "lib2to3",
    "annotationlib",
    "compression",
}


class Info:
    """Names of one function, class or comprehension scope."""

    __slots__ = ("local", "shared", "outer", "generator", "bare")

    def __init__(self):
        self.local, self.shared, self.outer = set(), set(), set()
        self.generator = False
        self.bare = False  # uses locals(), eval or exec


def collect(info, nodes):
    """Add the bindings of these nodes without entering nested scopes."""
    stack = list(nodes)
    while stack:
        n = stack.pop()
        if n is None:
            continue
        if isinstance(n, DEFINITIONS):
            info.local.add(own_name(n))
            stack += n.decorator_list
            if isinstance(n, FUNCTIONS):
                stack += [*n.args.defaults, *n.args.kw_defaults]
            else:
                stack += [*n.bases, *n.keywords]
            continue
        if isinstance(n, ast.Lambda):
            stack += [*n.args.defaults, *n.args.kw_defaults]
            continue
        if isinstance(n, COMPREHENSIONS):
            # An assignment expression inside a comprehension binds in the enclosing scope.
            for inner in ast.walk(n):
                if isinstance(inner, ast.NamedExpr):
                    info.local.add(inner.target.id)
            stack.append(n.generators[0].iter)
            continue
        if isinstance(n, ast.Name):
            if isinstance(n.ctx, (ast.Store, ast.Del)):
                info.local.add(n.id)
            elif n.id in ("locals", "eval", "exec"):
                info.bare = True
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            info.local |= {a.asname or a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ExceptHandler) and n.name:
            info.local.add(n.name)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            info.local.add(n.name)
        elif isinstance(n, ast.MatchMapping) and n.rest:
            info.local.add(n.rest)
        elif isinstance(n, ast.Global):
            info.shared |= set(n.names)
        elif isinstance(n, ast.Nonlocal):
            info.outer |= set(n.names)
        elif isinstance(n, (ast.Yield, ast.YieldFrom)):
            info.generator = True
        elif isinstance(n, ast.TypeAlias):
            info.local.add(n.name.id)
        stack += ast.iter_child_nodes(n)


def scope_info(node):
    info = Info()
    if isinstance(node, (*FUNCTIONS, ast.Lambda)):
        a = node.args
        every = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
        info.local |= {x.arg for x in every if x is not None}
        collect(info, node.body if isinstance(node.body, list) else [node.body])
    elif isinstance(node, COMPREHENSIONS):
        for g in node.generators:
            info.local |= {n.id for n in ast.walk(g.target) if isinstance(n, ast.Name)}
    else:
        collect(info, node.body)
    info.local -= info.shared | info.outer
    return info


SEPARATORS = re.compile(r"[\s'\"=:,;()\[\]{}|&<>]+")


def postponed(tree):
    return any(
        isinstance(s, ast.ImportFrom)
        and s.module == "__future__"
        and any(a.name == "annotations" for a in s.names)
        for s in tree.body
    )


def immediate(statement, notes):
    """Nodes that a namespace statement evaluates itself, without bodies that run later."""
    if isinstance(statement, DEFINITIONS):
        yield statement
        stack = list(statement.decorator_list)
        if isinstance(statement, ast.ClassDef):
            stack += [*statement.bases, *statement.keywords]
        else:
            a = statement.args
            stack += [*a.defaults, *a.kw_defaults]
            if notes:
                every = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
                stack += [x.annotation for x in every if x is not None]
                stack.append(statement.returns)
    elif hasattr(statement, "body") and isinstance(statement.body, list):
        yield statement
        skip = {"body", "orelse", "finalbody", "handlers"}
        stack = [
            n
            for name, value in ast.iter_fields(statement)
            if name not in skip
            for n in (value if isinstance(value, list) else [value])
        ]
    else:
        stack = [statement]
        if isinstance(statement, ast.AnnAssign) and not notes:
            yield statement
            stack = [statement.target, statement.value]
    while stack:
        n = stack.pop()
        if isinstance(n, ast.AST):
            yield n
            if isinstance(n, ast.Lambda):
                stack += [*n.args.defaults, *n.args.kw_defaults]
            else:
                stack += ast.iter_child_nodes(n)


class World:
    def __init__(self, files, trees, side):
        self.files, self.trees, self.side = files, trees, side
        self.folders = {""}
        for path in trees:
            parts = path.split("/")[:-1]
            self.folders |= {"/".join(parts[:n]) for n in range(len(parts) + 1)}
        self.packages = {
            posixpath.dirname(p) for p in trees if posixpath.basename(p) == "__init__.py"
        }
        self.tops = {self.base(p) for p in self.packages if p}
        self.holders = {
            self.base(posixpath.dirname(p)) for p in trees if holds_tests(posixpath.basename(p))
        }
        self.infos, self.postponed, self.changes, self.digests = {}, {}, {}, {}
        self.usage = {}
        self.shapes, self.readers, self.spares = {}, {}, {}
        self.left = {}  # test file -> what each of its tests can leave behind
        self.symbols, self.labels = {}, set()
        for path, tree in trees.items():
            self.postponed[path] = postponed(tree)
            for node, name in definitions(tree):
                self.symbols[node] = f"{path}::{name}"
            for root in {*ROOTS, self.base(posixpath.dirname(path)), *self.tops}:
                if path.startswith(root + "/" if root else ""):
                    dotted = path[len(root) + 1 if root else 0 : -3].replace("/", ".")
                    self.labels.add(dotted.removesuffix(".__init__"))
        self.touched = self.reached_files()

    def reached_files(self):
        """Paths whose text holds any mark."""
        side = self.side
        marks = [
            *side.before.values(),
            *side.after.values(),
            *side.ended.values(),
            *side.gaps.values(),
            *side.ends.values(),
            *side.names.values(),
            *side.calls.values(),
            *side.defaults.values(),
            *side.notes.values(),
        ]
        return {m.path for m in marks} | side.files

    def base(self, folder):
        """The first folder above that is not a package."""
        while folder and folder in self.packages:
            folder = posixpath.dirname(folder)
        return folder

    def info(self, node):
        found = self.infos.get(node)
        if found is None:
            found = self.infos[node] = scope_info(node)
        return found

    def digest(self, node):
        found = self.digests.get(node)
        if found is None:
            found = self.digests[node] = digest_of(self, node)
        return found

    def words(self, tree):
        """The last word of the dotted name of a module."""
        path = next((p for p, t in self.trees.items() if t is tree), "")
        parts = path.removesuffix(".py").removesuffix("/__init__").split("/")
        return parts[-1:]

    def uses(self, node):
        found = self.usage.get(node)
        if found is None:
            found = self.usage[node] = uses_of(self, node)
        return found

    def shape(self, node):
        return shape(node, self.shapes)

    def reads(self, statement, path):
        """The namespace statement evaluates more than constants."""
        found = self.readers.get(statement)
        if found is None:
            nodes = (
                ()
                if isinstance(statement, IMPORTS)
                else immediate(statement, not self.postponed[path])
            )
            found = any(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) for n in nodes)
            self.readers[statement] = found
        return found

    def spare(self, path):
        """Startup statements of a file that differ or moved, whether they run or not."""
        if path not in self.spares:
            found, stack = {}, list(self.trees[path].body)
            while stack:
                s = stack.pop()
                if s in self.side.moved or s in self.side.calls or self.altered(s, path):
                    found[path, span(s)] = None
                if isinstance(s, ast.ClassDef):
                    stack += s.body
                elif not isinstance(s, FUNCTIONS):
                    for name in ("body", "orelse", "finalbody"):
                        stack += [x for x in getattr(s, name, ()) if isinstance(x, ast.stmt)]
                    stack += [x for h in getattr(s, "handlers", ()) for x in h.body]
            self.spares[path] = found
        return self.spares[path]

    def named(self, text):
        """The text is the importable name of a captured module, a member of it, or its path."""
        if text.endswith(".py") and not SEPARATORS.search(text):
            tail = text.replace("\\", "/").lstrip("./")
            return any(
                p == tail or p.endswith("/" + tail) or tail.endswith("/" + p) for p in self.trees
            )
        parts = text.lstrip(".").split(".")
        if all(p.isidentifier() for p in parts):
            names = [".".join(parts[: n + 1]) for n in range(len(parts))]
            if text[0] == ".":
                return any(x == n or x.endswith("." + n) for x in self.labels for n in names)
            return not self.labels.isdisjoint(names)
        words = [w for w in SEPARATORS.split(text) if w]
        if words == [text]:
            folder = posixpath.normpath(text)
            return "/" in text and any(p.startswith(folder + "/") for p in self.trees)
        after = {b for a, b in zip(words, words[1:], strict=False) if a == "-m"}
        return any(w in after or "." in w or "/" in w for w in words if self.named(w))

    def altered(self, statement, path):
        """The namespace statement itself differs, apart from bodies that run later."""
        found = self.changes.get(statement)
        if found is None:
            notes = not self.postponed[path]
            before, after = self.side.before, self.side.after
            found = [n for n in immediate(statement, notes) if n in before or n in after]
            self.changes[statement] = found
        return found

    def inside(self, folder, name):
        """A direct member of a package folder as (kind, path), or None."""
        base = f"{folder}/{name}" if folder else name
        found = []
        if f"{base}/__init__.py" in self.trees:
            found.append(("package", f"{base}/__init__.py"))
        if f"{base}.py" in self.trees:
            found.append(("module", f"{base}.py"))
        if len(found) > 1:
            raise Broken(f"module {name} has two owners")
        if found:
            return found[0]
        return ("space", base) if base in self.folders else None

    def answers(self, dotted):
        """Folders below which a captured file answers a dotted name."""
        tail = dotted.replace(".", "/")
        found = {}
        for path in self.trees:
            for ending in (f"{tail}.py", f"{tail}/__init__.py"):
                if path == ending or path.endswith("/" + ending):
                    found[path] = path[: -len(ending)].rstrip("/")
        return found

    def alone(self, name, path):
        """The runner imports this file by its bare name. No second one may be collected."""
        for folder in self.holders:
            hit = self.inside(folder, name)
            if hit and hit[0] != "space" and hit[1] != path:
                raise Broken(f"module {name} has two owners")

    def top(self, name, folders, moved, whole):
        """Locate the top level module of an import. None means that it is outside.

        `whole` is the dotted name of the import and `folders` holds what the runner added."""
        hits, spaces = {}, {}
        for root in {*ROOTS, *folders}:
            hit = self.inside(root, name)
            if hit:
                (spaces if hit[0] == "space" else hits)[hit[1]] = hit
        if name in OUTSIDE:
            if hits:
                raise Broken(f"module {name} is captured and also in the standard library")
            return None
        for folder in self.folders if moved else self.holders:
            hit = self.inside(folder, name)
            if hit and hit[0] != "space" and (hits or moved or folder in folders):
                hits[hit[1]] = hit
        if len(hits) > 1:
            raise Broken(f"module {name} has two owners")
        if hits:
            return next(iter(hits.values()))
        answers = self.answers(whole)
        if len(answers) > 1:
            raise Broken(f"module {whole} has two owners")
        for folder in answers.values():
            hit = self.inside(folder, name)
            if hit is not None and hit[1] not in spaces:
                spaces[hit[1]] = hit
        if len(spaces) > 1:
            raise Broken(f"namespace package {name} has two owners")
        return next(iter(spaces.values()), None)


def holds_tests(name):
    return name == "conftest.py" or name.startswith("test_") or name.endswith("_test.py")
