"""Small exact values for argument, capture and guard obligations.

A reference is an identity, never a placeholder with assumed Python truthiness.
No target callable, comparison method, iterator or descriptor is invoked.
"""

import ast
from dataclasses import dataclass, field

from scripts.atlas_core import DECLINE, span
from scripts.scope_companion import check


@dataclass(frozen=True)
class Ref:
    symbol: str
    allocation: tuple
    role: str


@dataclass(frozen=True)
class Binding:
    state: str
    values: dict = field(default_factory=dict)
    origins: dict = field(default_factory=dict)
    reason: str = ""


def value(n, env, depth=0):
    check(depth <= 4, "Value depth")

    def child(x):
        return value(x, env, depth + 1)

    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.Constant):
        x = n.value
        check(type(x) in (str, int, bool, type(None)) and len(repr(x)) < 1024, "Literal bound")
        return x
    if isinstance(n, (ast.Tuple, ast.List)):
        check(len(n.elts) <= 16, "Sequence length")
        return (tuple if isinstance(n, ast.Tuple) else list)(child(e) for e in n.elts)
    if isinstance(n, ast.Dict):
        check(len(n.keys) <= 16, "Dictionary bound")
        out = {}
        for k, v in zip(n.keys, n.values, strict=True):
            key = child(k)
            check(type(key) in (str, int) and key not in out, "Unknown or repeated key")
            out[key] = child(v)
        return out
    if isinstance(n, ast.Subscript):
        seq, index = child(n.value), child(n.slice)
        check(type(seq) in (str, tuple, list, dict) and type(index) in (int, str), "Unsafe lookup")
        return seq[index]
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        x = child(n.operand)
        check(type(x) is int, "Unknown negation")
        return -x
    if isinstance(n, ast.IfExp):
        return child(n.body if guard(n.test, env, depth + 1) else n.orelse)
    raise ValueError("Argument evaluation not established")


def guard(n, env, depth=0):
    check(depth <= 4, "Guard depth")
    if isinstance(n, ast.BoolOp):
        # Only used in truth contexts, preserving short-circuit evaluation.
        return (all if isinstance(n.op, ast.And) else any)(
            guard(x, env, depth + 1) for x in n.values
        )
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
        return not guard(n.operand, env, depth + 1)
    if isinstance(n, ast.Compare) and len(n.ops) == 1:
        x = value(n.left, env, depth + 1)
        y = value(n.comparators[0], env, depth + 1)
        check(type(x) in (bool, str, int, type(None)), "Custom comparison")
        op = n.ops[0]
        if isinstance(op, (ast.Is, ast.IsNot)) and y is None:
            return (x is None) == isinstance(op, ast.Is)
        if isinstance(op, (ast.In, ast.NotIn)):
            check(
                type(y) in (tuple, list, dict)
                and all(type(v) in (str, int, bool, type(None)) for v in y),
                "Unknown membership",
            )
            return (x in y) == isinstance(op, ast.In)
        check(
            type(y) in (str, int, bool, type(None)) and isinstance(op, (ast.Eq, ast.NotEq)),
            "Unsupported predicate",
        )
        return (x == y) == isinstance(op, ast.Eq)
    x = value(n, env, depth + 1)
    check(type(x) in (str, int, bool, type(None), list, dict, tuple), "Dynamic truth")
    return bool(x)


def supplied(call, env):
    pos = []
    kw = []
    check(len(call.args) + len(call.keywords) <= 16, "Call expansion")
    for arg in call.args:
        if isinstance(arg, ast.Starred):
            xs = value(arg.value, env)
            check(type(xs) in (tuple, list), "Unknown star")
            pos.extend((v, span(arg)) for v in xs)
        else:
            pos.append((value(arg, env), span(arg)))
    for arg in call.keywords:
        v = value(arg.value, env)
        if arg.arg is None:
            check(type(v) is dict and all(type(k) is str for k in v), "Unknown expansion")
            kw.extend((k, x, span(arg)) for k, x in v.items())
        else:
            kw.append((arg.arg, v, span(arg)))
    check(len(pos) + len(kw) <= 24, "Arguments limit")
    return pos, kw


def arguments(fn, call, env, *, receiver=None, defaults=None):
    try:
        args = fn.args
        ps = [a.arg for a in (*args.posonlyargs, *args.args)]
        keys = [a.arg for a in args.kwonlyargs]
        check(len(ps) + len(keys) <= 24, "Parameter limit")
        pos, kw = supplied(call, env)
        if receiver is not None:
            pos.insert(0, (receiver, span(call.func)))
        result = {}
        sites = {}
        for i, (v, site) in enumerate(pos):
            if i < len(ps):
                result[ps[i]] = v
                sites[ps[i]] = site
            elif not args.vararg:
                return Binding("rejected", reason="Excess positional argument")
        if args.vararg:
            result[args.vararg.arg] = tuple(v for v, _ in pos[len(ps) :])
            sites[args.vararg.arg] = span(call)
        rest = {}
        for k, v, site in kw:
            if k in ps[len(args.posonlyargs) :] + keys:
                if k in result:
                    return Binding("rejected", reason="Duplicate binding")
                result[k] = v
                sites[k] = site
            elif args.kwarg:
                if k in rest:
                    return Binding("rejected", reason="Duplicate keyword")
                rest[k] = v
            else:
                return Binding("rejected", reason="Unexpected keyword " + k)
        if args.kwarg:
            result[args.kwarg.arg] = rest
            sites[args.kwarg.arg] = span(call)
        initial = (
            [None] * (len(ps) - len(args.defaults)) + list(args.defaults) + list(args.kw_defaults)
        )
        for k, v in zip(ps + keys, initial, strict=True):
            if k not in result:
                if v is None:
                    return Binding("rejected", reason="Missing required parameter")
                result[k] = value(v, defaults or {})
                sites[k] = span(v)
        return Binding("bound", result, sites)
    except DECLINE as exc:
        return Binding("unknown", reason=str(exc))
