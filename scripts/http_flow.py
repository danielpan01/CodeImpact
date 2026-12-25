"""Small exact values for offline constructor and exit queries. All source is data."""

import ast
import math
import operator
from dataclasses import dataclass, replace

from codeimpact import arguments
from scripts.postponed_imports import Unsupported, require, span

ITEMS = 32
DEPTH = 8
ALTERNATIVES = 4
STEPS = 2048
CONTEXTS = 64
STATEMENTS = 256
SOURCES = 32
MAX_CHARS = 150000
Site = tuple[str, int, int]


@dataclass(frozen=True)
class Fact:
    kind: str
    value: object = None
    sites: tuple[Site, ...] = ()

    def at(self, *sites):
        history = tuple(sorted(set(self.sites).union(sites)))
        require(len(history) <= STATEMENTS)
        return replace(self, sites=history)


UNKNOWN = Fact("unknown")


def exact(value, *sites):
    require(type(value) in (str, bytes, int, float, bool, type(None)))
    if isinstance(value, (str, bytes)):
        require(len(value) <= arguments.MAX_TEXT)
    if type(value) is int:
        require(value.bit_length() <= 128)
    if isinstance(value, float):
        require(math.isfinite(value))
    return Fact("literal", arguments.literal(value).literal).at(*sites)


def join(*values):
    """A disagreement stops the query, even for equal-but-distinct scalar types."""
    require(0 < len(values) <= ALTERNATIVES)
    first = values[0]
    sites = {s for v in values for s in v.sites}
    if first.kind not in {"literal", "callable", "class"} or any(
        v.kind != first.kind or type(v.value) is not type(first.value) or v.value != first.value
        for v in values
    ):
        return Fact("ambiguous").at(*sites)
    return first.at(*sites)


@dataclass
class Work:
    remaining: int = STEPS
    statements: int = STATEMENTS
    contexts: int = CONTEXTS

    def use(self, depth=0):
        self.remaining -= 1
        require(self.remaining >= 0 and depth <= DEPTH)

    def step(self):
        self.statements -= 1
        require(self.statements >= 0)
        self.use()

    def enter(self):
        self.contexts -= 1
        require(self.contexts >= 0)
        self.use()


def loc(path, n):
    return (path, *span(n))


def truth(value):
    require(value.kind in {"literal", "list", "tuple", "set"})
    return bool(value.value)


def comparison(a, op, b):
    require(a.kind == "literal")
    x, y = a.value, b.value
    if isinstance(op, (ast.In, ast.NotIn)):
        require(b.kind in {"list", "tuple", "set"})
        return (x in y) == isinstance(op, ast.In)
    require(b.kind == "literal")
    if isinstance(op, (ast.Is, ast.IsNot)):
        require(y is None or type(y) is bool)
        return (x is y) == isinstance(op, ast.Is)
    require(type(x) is type(y) or type(x) in (int, float) and type(y) in (int, float))
    ops = {
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
    }
    require(type(op) in ops and (x is not None or isinstance(op, (ast.Eq, ast.NotEq))))
    return ops[type(op)](x, y)


def read(node, env, path, work, depth=0):
    work.use(depth)
    sites = {loc(path, node)}

    def take(n):
        v = read(n, env, path, work, depth + 1)
        sites.update(v.sites)
        return v

    if isinstance(node, ast.Constant):
        return exact(node.value, *sites)
    if isinstance(node, ast.Name):
        require(node.id in env and env[node.id].kind not in {"unknown", "ambiguous"})
        return env[node.id].at(*sites)
    if isinstance(node, ast.UnaryOp):
        v = take(node.operand)
        if isinstance(node.op, ast.Not):
            return exact(not truth(v), *sites)
        require(
            v.kind == "literal" and type(v.value) in (int, float) and isinstance(node.op, ast.USub)
        )
        return exact(-v.value, *sites)
    if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
        require(len(node.elts) <= ITEMS)
        vals = [take(n) for n in node.elts]
        require(all(v.kind == "literal" for v in vals))
        payload = tuple(v.value for v in vals)
        if isinstance(node, ast.Set):
            payload = tuple(dict.fromkeys(payload))
        return Fact(type(node).__name__.lower(), payload).at(*sites)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        seq, n = take(node.left), take(node.right)
        require(
            seq.kind in {"list", "tuple"}
            and n.kind == "literal"
            and type(n.value) is int
            and 0 <= n.value <= ITEMS
            and n.value * len(seq.value) <= ITEMS
        )
        return Fact(seq.kind, seq.value * n.value).at(*sites)
    if isinstance(node, ast.BoolOp):
        for expr in node.values:
            v = take(expr)
            if truth(v) == isinstance(node.op, ast.Or):
                break
        return v.at(*sites)
    if isinstance(node, ast.Compare):
        a = take(node.left)
        for op, right in zip(node.ops, node.comparators, strict=True):
            b = take(right)
            if not comparison(a, op, b):
                return exact(False, *sites)
            a = b
        return exact(True, *sites)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "len":
        require("len" not in env and len(node.args) == 1 and not node.keywords)
        v = take(node.args[0])
        require(v.kind in {"list", "tuple", "set"})
        return exact(len(v.value), *sites)
    raise Unsupported


def bind(fn, call, env, caller, provider, work, *, method=False, supplied=None):
    """Strict binding. Empty variadics may be forwarded only under an explicit contract."""
    work.enter()
    args = fn.args
    require(not args.posonlyargs and not fn.type_params)
    pos = args.args[int(method) :]
    names = [n.arg for n in [*pos, *args.kwonlyargs]]
    require(
        len(names) == len(set(names)) <= ITEMS
        and len(call.args) <= len(pos)
        and len(call.args) + len(call.keywords) <= ITEMS
    )
    values = {}

    def value(n):
        if supplied and n in supplied:
            return supplied[n]
        return read(n, env, caller, work)

    for parameter, n in zip(pos, call.args, strict=False):
        require(not isinstance(n, ast.Starred))
        values[parameter.arg] = value(n)
    for kw in call.keywords:
        require(kw.arg in names and kw.arg not in values)
        values[kw.arg] = value(kw.value)
    defaults = [None] * (len(pos) - len(args.defaults)) + args.defaults + args.kw_defaults
    for key, d in zip(names, defaults, strict=True):
        if key not in values:
            require(d is not None and isinstance(d, (ast.Constant, ast.UnaryOp)))
            values[key] = read(d, {}, provider, work)
            require(values[key].kind == "literal")
    return values
