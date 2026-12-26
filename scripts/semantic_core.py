"""Revision-local syntax, lexical facts and small proof obligations.

No mutable AST escapes the analysis context. A cold lookup creates a new
context even for identical text. Never use path-only caches across requests.
"""

import ast
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType

from codeimpact.analyzer import import_targets, module_name
from codeimpact.partial_bindings import audit
from scripts.argument_syntax import body, guard, one, site
from scripts.scope_companion import check

SIDES = (("before", "base"), ("after", "head"))
LIMITS = dict(files=32, chars=150000, nodes=30000, depth=72, aliases=8, steps=192, tests=64)
DYNAMIC = {
    "__getattr__",
    "__setattr__",
    "__getattribute__",
    "__dict__",
    "__delattr__",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "__import__",
    "exec",
    "eval",
    "modules",
    "patch",
    "patch_object",
}
DECORATORS = {"classmethod", "staticmethod", "property"}


@dataclass(frozen=True)
class Binding:
    file: str
    definition: ast.stmt
    attribute: str | None
    links: tuple[tuple[str, int, int], ...]


def literal(node):
    return isinstance(node, ast.Constant) and (
        node.value is None
        or type(node.value) is bool
        or type(node.value) is int
        and node.value.bit_length() <= 64
        or type(node.value) is str
        and len(node.value) <= 1024
    )


def private(name):
    return name.startswith("__") and not name.endswith("__")


class Revision:
    def __init__(self, snapshot):
        check(
            len(snapshot.files) <= LIMITS["files"]
            and sum(map(len, snapshot.files.values())) <= LIMITS["chars"],
            "Source limit",
        )
        self.files = MappingProxyType(snapshot.files.copy())
        self.modules = {module_name(p): p for p in sorted(self.files)}
        check(len(self.modules) == len(self.files), "Ambiguous package layout")
        self._trees = {}
        self._names = {}
        self._walk = {}
        self._definitions = {}
        self.remaining = LIMITS["nodes"]

    def tree(self, path):
        if path not in self._trees:
            tree = ast.parse(self.files[path])
            pending = [(tree, 0)]
            nodes = []
            while pending:
                node, depth = pending.pop()
                self.remaining -= 1
                check(self.remaining >= 0 and depth <= LIMITS["depth"], "Syntax budget")
                nodes.append(node)
                pending.extend((child, depth + 1) for child in ast.iter_child_nodes(node))
            self._trees[path] = tree
            self._walk[path] = tuple(nodes)
        return self._trees[path]

    def walk(self, path):
        self.tree(path)
        return self._walk[path]

    def names(self, path):
        if path not in self._names:
            self._names[path] = audit(self.tree(path).body)
        return self._names[path]

    def definition(self, sid):
        if sid not in self._definitions:
            path, qual = sid.split("::")
            node = self.tree(path)
            for key in qual.split("."):
                node = one(
                    n
                    for n in body(node)
                    if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name == key
                )
            self._definitions[sid] = node
        return self._definitions[sid]

    def binding(self, path, name, *, before=None, seen=()):
        """Follow sole unconditional imports, aliases and one attribute read."""
        guard(len(seen) < LIMITS["aliases"] and (path, name) not in seen)
        names = self.names(path)
        guard(not names.wildcard and names.counts[name] == 1 and name not in names.blocked)
        seen = (*seen, (path, name))
        for n in body(self.tree(path)):
            if before and n.lineno >= before:
                break
            link = tuple(site(path, n))
            if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name:
                return Binding(path, n, None, (link,))
            if isinstance(n, ast.ImportFrom):
                table = dict(import_targets(n, path, self.modules)[0])
                if name not in table:
                    continue
                mod, _, remote = table[name].rpartition(".")
                guard(mod and table[name] not in self.modules and mod in self.modules)
                sub = self.binding(self.modules[mod], remote, seen=seen)
                return Binding(sub.file, sub.definition, sub.attribute, (link, *sub.links))
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == name
            ):
                value = n.value
                attr = None
                if isinstance(value, ast.Attribute):
                    attr = value.attr
                    value = value.value
                guard(isinstance(value, ast.Name))
                sub = self.binding(path, value.id, before=n.lineno, seen=seen)
                guard(not (sub.attribute and attr))
                return Binding(sub.file, sub.definition, attr or sub.attribute, (link, *sub.links))
        raise KeyError(name)

    def check_writes(self, protected):
        for path in self.modules.values():
            for node in self.walk(path):
                if isinstance(node, ast.Attribute):
                    guard(node.attr not in DYNAMIC)
                    if not isinstance(node.ctx, ast.Load):
                        check(node.attr not in protected, "Possible attribute mutation")
                elif isinstance(node, (ast.Global, ast.Nonlocal)):
                    guard(protected.isdisjoint(node.names))
                elif isinstance(node, (ast.Name, ast.alias)):
                    guard((node.id if isinstance(node, ast.Name) else node.name) not in DYNAMIC)


class Context:
    def __init__(self, pair, *, cold):
        self.pair = pair
        self.cold = cold
        self._local = {}
        self.operations = Counter()

    def revision(self, key):
        self.operations[key] += 1
        check(self.operations[key] <= LIMITS["steps"], "Query budget")
        snapshot = getattr(self.pair, key)
        if self.cold:
            return Revision(snapshot)
        if key not in self._local or self._local[key].files != snapshot.files:
            self._local[key] = Revision(snapshot)
        return self._local[key]
