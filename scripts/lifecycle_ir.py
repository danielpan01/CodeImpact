"""Bounded lexical index and immutable value identities for one revision.

Only the inert AST and scope facts live here. Mutable instance state, request
order and proof traces live in a separate per-test transaction.
"""

import ast
import keyword
from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets
from codeimpact.partial_bindings import audit
from scripts.argument_syntax import body, one, site
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import Revision as Syntax

LIMITS = dict(
    calls=28,
    depth=10,
    fixtures=8,
    objects=16,
    aliases=8,
    fields=48,
    captures=8,
    steps=14,
    statements=128,
    paths=64,
    files=32,
    chars=150000,
    nodes=30000,
    alternatives=1,
    merges=0,
)
FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)
SPECIAL = {
    "__getattr__",
    "__getattribute__",
    "__setattr__",
    "__delattr__",
    "__new__",
    "__init_subclass__",
    "__slots__",
    "__get__",
    "__set__",
    "__delete__",
}
DYNAMIC = {
    "setattr",
    "delattr",
    "vars",
    "globals",
    "locals",
    "__dict__",
    "monkeypatch",
    "__import__",
    "patch",
    "patch_object",
    "eval",
    "exec",
}
STANDARD = {"functools", "unittest", "pytest", "enum", "typing", "builtins", "pytest_asyncio"}


@dataclass(frozen=True)
class Value:
    kind: str
    key: str = ""
    data: object = None


NULL = Value("literal", data=None)


class Status(StrEnum):
    ESTABLISHED = "established"
    CONFLICT = "ambiguous"
    INVALIDATED = "invalidated"
    UNSUPPORTED = "unsupported"
    MISSING = "unavailable"
    CONDITIONAL = "conditional"


@dataclass(frozen=True)
class Link:
    value: Value
    locations: tuple = ()
    status: Status = Status.ESTABLISHED


def valid_name(value):
    return isinstance(value, str) and value.isidentifier() and not keyword.iskeyword(value)


def event(kind, symbol, node, detail):
    return dict(kind=kind, symbol=symbol, site=site(symbol.partition("::")[0], node), detail=detail)


def scalar(node):
    if isinstance(node, ast.Constant):
        x = node.value
        if (
            (x is None or type(x) in (int, bool, str, bytes))
            and (type(x) is not int or x.bit_length() <= 64)
            and (not isinstance(x, (str, bytes)) or len(x) <= 512)
        ):
            return Value("literal", data=x)
    raise Blocked("Not a bounded literal")


class Revision(Syntax):
    def __init__(self, snapshot):
        super().__init__(snapshot)
        self.links = {}
        self.parents = {}
        self.heights = {}
        self.local = {}
        self.checked = set()
        self.writes = None

    def clean(self):
        if self.writes is not None:
            return
        writes = set()
        for p in self.modules.values():
            for n in self.walk(p):
                if isinstance(n, (ast.Nonlocal, ast.Global)):
                    raise Blocked("External scope mutation")
                if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
                    check(n.attr != "__class__", "Class replacement")
                    writes.add(n.attr)
                if isinstance(n, (ast.Name, ast.Attribute, ast.alias)):
                    key = getattr(n, "attr", getattr(n, "id", getattr(n, "name", "")))
                    check(key not in DYNAMIC, "Dynamic binding or patch")
        self.writes = writes

    def resolve(self, p, name, trail=(), before=None):
        key = (p, name)
        check(len(trail) < LIMITS["aliases"] and key not in trail, "Alias cycle or limit")
        if key not in self.links:
            self.links[key] = self._resolve(p, name, (*trail, key))
        found = self.links[key]
        check(not before or not found.locations or found.locations[0][2] < before, "Late alias")
        check(len(trail) + len(found.locations) <= LIMITS["aliases"] + 1, "Alias limit")
        return found

    def _resolve(self, p, name, trail):
        names = self.names(p)
        check(not names.wildcard and not names.counts["__getattr__"], "Dynamic export")
        if not names.counts[name] and name not in names.blocked:
            if name in ("property", "super", "isinstance", "object", "classmethod", "staticmethod"):
                return Link(Value("external", "builtins." + name))
            raise Blocked("Unresolved name " + name)
        check(
            names.counts[name] == 1 and name not in names.blocked,
            "Conditional or competing binding",
        )
        for n in body(self.tree(p)):
            path = (tuple(site(p, n)),)
            if isinstance(n, (*FUNCTION, ast.ClassDef)) and n.name == name:
                return Link(
                    Value("class" if isinstance(n, ast.ClassDef) else "function", p + "::" + name),
                    path,
                )
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                links, mods = import_targets(n, p, self.modules)
                full = dict(links).get(name)
                if not full:
                    continue
                root = full.split(".")[0]
                if root in STANDARD:
                    check(
                        not any(k.split(".")[0] == root for k in self.modules), "Shadowed framework"
                    )
                    return Link(Value("external", full), path)
                if full in self.modules:
                    if isinstance(n, ast.ImportFrom) and mods[0] in self.modules:
                        check(
                            not self.names(self.modules[mods[0]]).counts[full.split(".")[-1]],
                            "Ambiguous submodule",
                        )
                    return Link(Value("module", self.modules[full]), path)
                mod, _, remote = full.rpartition(".")
                check(isinstance(n, ast.ImportFrom) and mod in self.modules, "Unavailable import")
                sub = self.resolve(self.modules[mod], remote, trail)
                return Link(sub.value, path + sub.locations)
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == name
            ):
                if isinstance(n.value, ast.Name):
                    link = self.resolve(p, n.value.id, trail, n.lineno)
                    return Link(link.value, path + link.locations)
                return Link(scalar(n.value), path)
        raise Blocked("Unavailable unconditional binding")

    def ref(self, p, n):
        if isinstance(n, ast.Name):
            return self.resolve(p, n.id).value
        check(isinstance(n, ast.Attribute), "Computed reference")
        v = self.ref(p, n.value)
        if v.kind == "module":
            return self.resolve(v.key, n.attr).value
        check(v.kind == "external", "Unknown attribute provider")
        return Value("external", v.key + "." + n.attr)

    def lineage(self, key, trail=()):
        if key in self.parents:
            check(len(trail) + self.heights[key] <= 6, "Inheritance limit")
            return self.parents[key]
        check(len(trail) < 6 and key not in trail, "Inheritance cycle or limit")
        if "::" not in key:
            check(
                key
                in {
                    "unittest.TestCase",
                    "unittest.IsolatedAsyncioTestCase",
                    "builtins.object",
                    "enum.Enum",
                },
                "External base",
            )
            return (key,)
        cls = self.definition(key)
        p = key.partition("::")[0]
        check(
            isinstance(cls, ast.ClassDef)
            and not cls.decorator_list
            and not cls.keywords
            and not cls.type_params,
            "Dynamic class declaration",
        )
        scope = audit(cls.body)
        check(
            not (scope.blocked & scope.counts.keys())
            and not (scope.counts.keys() & SPECIAL)
            and all(v == 1 for v in scope.counts.values()),
            "Descriptor, mutation or ambiguous class",
        )
        check(
            all(isinstance(n, (*FUNCTION, ast.Pass, ast.Assign, ast.AnnAssign)) for n in body(cls)),
            "Active class body",
        )
        ancestors = [key]
        height = 1
        for node in cls.bases:
            base = self.ref(p, node)
            check(base.kind in ("external", "class"), "Computed base class")
            if base.kind == "class" and base.key.startswith(p + "::"):
                check(self.definition(base.key).end_lineno < cls.lineno, "Late class binding")
            for item in self.lineage(base.key, (*trail, key)):
                check(item not in ancestors, "Overlapping bases")
                ancestors.append(item)
            height = max(height, self.heights.get(base.key, 1) + 1)
        self.heights[key] = height
        self.parents[key] = tuple(ancestors)
        return self.parents[key]

    def method(self, key, name, start=None):
        owners = self.lineage(key)
        if start:
            owners = owners[owners.index(start) + 1 :]
        hits = []
        for owner in owners:
            if "::" not in owner:
                continue
            cls = self.definition(owner)
            if audit(cls.body).counts[name]:
                one(n for n in cls.body if isinstance(n, FUNCTION) and n.name == name)
                hits.append(owner + "." + name)
        if not hits:
            return None
        check(
            all(o.rpartition(".")[0] in self.lineage(hits[0].rpartition(".")[0]) for o in hits),
            "Competing inherited methods",
        )
        return hits[0]

    def locals(self, fn):
        if fn not in self.local:
            self.local[fn] = audit(fn.body)
        return self.local[fn]


def package_chain(rev, p):
    for directory in reversed(PurePosixPath(p).parents):
        init = str(directory / "__init__.py")
        if init in rev.files and init != p:
            yield init
