"""Shared bounded, revision-local source facts. Never read expected labels here."""

import ast
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType

from codeimpact.real_evaluate import require
from scripts.argument_syntax import body, one
from scripts.lifecycle_ir import LIMITS
from scripts.scope_companion import Blocked, check

SIDES = (("base", "before"), ("head", "after"))
DECLINE = (
    Blocked,
    AttributeError,
    KeyError,
    IndexError,
    TypeError,
    ValueError,
    SyntaxError,
    OverflowError,
    RecursionError,
    StopIteration,
)
DEFS = (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)
PHASES = frozenset(
    """test import setup fixture activation factory binding registration 
    invocation guard yield iteration argument operation bypass teardown return constructor 
    receiver plugin request prerequisite definition allocation exception storage""".split()
)


class Outcome(StrEnum):
    REACH = "add"
    BYPASS = "exclude"
    UNKNOWN = "retain"
    CONFLICT = "conflict"


def span(n):
    return [n.lineno, n.col_offset, n.end_lineno, n.end_col_offset]


@dataclass(frozen=True)
class Site:
    phase: str
    symbol: str
    node: ast.AST
    detail: str

    def as_dict(self):
        return dict(phase=self.phase, symbol=self.symbol, site=span(self.node), detail=self.detail)


def event(phase, symbol, node, detail):
    check(phase in PHASES and 0 < len(detail) <= 400, "Unrecognized transition")
    return Site(phase, symbol, node, detail).as_dict()


def same(node, source):
    return ast.dump(node) == ast.dump(ast.parse(source).body[0])


def name(node):
    check(isinstance(node, ast.Name), "Expected simple binding")
    return node.id


def method(cls, key):
    return one(v for v in body(cls) if isinstance(v, ast.FunctionDef) and v.name == key)


def module(path):
    return path + "::<module>"


def only(seq):
    values = list(seq)
    check(len(values) == 1, "Missing or competing binding")
    return values[0]


@dataclass
class Revision:
    snapshot: object
    extra: dict
    receipt: dict | None
    trees: dict = field(default_factory=dict)
    sizes: dict = field(default_factory=dict)
    used: set = field(default_factory=set)
    startup: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        self.files = MappingProxyType(dict(self.snapshot.files))
        self.extra = MappingProxyType(dict(self.extra))

    def tree(self, path):
        """Charge unique syntax per obligation, even on a hit. Bound live ASTs separately."""
        if path not in self.used:
            check(
                len(self.files) <= LIMITS["files"]
                and sum(map(len, self.files.values())) <= LIMITS["chars"],
                "Source bound",
            )
            available = LIMITS["nodes"] - sum(self.sizes[p] for p in self.used)
            if path not in self.trees:
                tree = ast.parse(self.files[path])
                size = 0
                for _ in ast.walk(tree):
                    size += 1
                    check(size <= available, "Syntax budget")
                headers(tree)
                if sum(self.sizes.values()) + size > LIMITS["nodes"]:
                    for p in self.sizes.keys() - self.used:
                        self.startup.pop(self.trees[p], None)
                        del self.trees[p], self.sizes[p]
                self.trees[path] = tree
                self.sizes[path] = size
            check(self.sizes[path] <= available, "Syntax budget")
            self.used.add(path)
        return self.trees[path]

    def node(self, symbol):
        path, _, key = symbol.partition("::")
        node = self.tree(path)
        if key != "<module>":
            for n in key.split("."):
                node = only(v for v in node.body if isinstance(v, DEFS) and v.name == n)
        return node


class Context:
    def begin(self):
        self.base.used.clear()
        self.head.used.clear()

    def __init__(self, pair, extra=None, revisions=None):
        self.pair = pair
        self.extra = extra or {"base": {}, "head": {}}
        self.revisions = revisions
        for key, _ in SIDES:
            setattr(
                self,
                key,
                Revision(
                    getattr(pair, key),
                    self.extra[key],
                    None if revisions is None else revisions[key],
                ),
            )


def unknown(kind, reason):
    return dict(
        kind=kind, action="retain", reason=str(reason)[:360] or "Unestablished prerequisite"
    )


def bilateral(ctx, sid, target, kind, reason, walk, *, scenario=None, bypass=False):
    out = dict(
        action="exclude" if bypass else "add",
        kind=kind,
        reason=reason,
        assumptions=[scenario] if scenario else [],
    )
    for key, side in SIDES:
        steps = walk(getattr(ctx, key))
        check(2 <= len(steps) <= 32, "Transition budget")
        out[side] = dict(target=target, steps=steps, expression=steps[-1]["site"].copy())
    return out


def check_sites(ctx, sid, row):
    """Re-locate every step by lexical owner and coordinates on its own source side."""
    try:
        target = row["before"]["target"]
        require(
            target != sid and row["action"] in ("add", "upgrade", "exclude"), "Invalid conclusion"
        )
        values = []
        for key, side in SIDES:
            rev = getattr(ctx, key)
            record = row[side]
            steps = record["steps"]
            expression = record["expression"]
            require(
                record["target"] == target
                and len(steps) >= 2
                and len(steps) <= 32
                and steps[0]["symbol"] == sid
                and steps[-1]["symbol"] == target
                and steps[0]["phase"] == "test"
                and steps[-1]["phase"] == "operation"
                and steps[-1]["site"] == expression
                and all(type(k) is int for k in expression),
                "Broken proof endpoints",
            )
            require(
                (row["action"] == "exclude") == any(s["phase"] == "bypass" for s in steps),
                "Wrong outcome",
            )
            for i, s in enumerate(steps):
                require(
                    s["phase"] in PHASES
                    and (i in (0, len(steps) - 1) or s["phase"] not in ("test", "operation"))
                    and 0 < len(s["detail"]) <= 400,
                    "Invalid phase",
                )
                owner = rev.node(s["symbol"])
                coords = s["site"]
                require(
                    type(coords) is list
                    and len(coords) == 4
                    and all(type(v) is int for v in coords),
                    "Invalid coordinates",
                )
                matches = [v for v in ast.walk(owner) if hasattr(v, "lineno") and span(v) == coords]
                require(matches, "Unattached expression")
            values.append([ast.dump(v) for v in matches])
        require(values[0] != values[1], "Unchanged terminal operation")
    except DECLINE as exc:
        raise ValueError(f"Invalid proof: {exc}") from exc


def headers(tree):
    """Some syntactically parseable modules cannot bind their declarations."""
    for node in ast.walk(tree):
        if isinstance(node, ast.arguments):
            args = (*node.args, *node.kwonlyargs, *node.posonlyargs, node.vararg, node.kwarg)
            keys = [v.arg for v in args if v is not None]
            check(len(set(keys)) == len(keys) and "__debug__" not in keys, "Invalid parameter list")
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            check(
                node.id not in {"__debug__", "__test__", "__classcell__", "__slots__"},
                "Reserved binding or collection override",
            )
        if isinstance(node, DEFS):
            check(
                node.name not in {"__debug__", "__test__", "__classcell__", "__slots__"},
                "Reserved definition",
            )
        if isinstance(node, ast.Call):
            args = [k.arg for k in node.keywords if k.arg is not None]
            check(len(set(args)) == len(args), "Duplicate keyword")
