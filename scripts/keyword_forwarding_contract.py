"""Shared syntax bounds and receipt vocabulary for explicit keyword forwarding."""

import ast
from copy import copy

from codeimpact.real_evaluate import require
from scripts import call_effects_contract as effects
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_identity_syntax import identifier, literal

LIMIT = 8


def key(node):
    text = literal(node)
    require(0 < len(text) <= 64, "Unsupported mapping key")
    return text


def capture_id(node, env):
    if not isinstance(node, ast.Name) or env.get(node.id, {}).get("kind") != "mapping":
        raise state.Stop("unknown-mapping", node)
    return env[node.id]["capture"]


def checked(value, node):
    if value["kind"] == "mapping":
        raise state.Stop("mapping-escape", node)
    return value


def capture(row, lookup, param, items):
    caller = row["events"][lookup]["callee"]
    pos = state.emit(row, "capture", caller, param, lookup=lookup, parameter=param.arg, items=items)
    return dict(kind="mapping", capture=pos, origin=span(param))


def duplicate(row, caller, site, lookup, label, first, second):
    state.emit(row, "duplicate", caller, site, lookup=lookup, key=label, first=first, second=second)
    raise state.Stop("duplicate-keyword", site)


def bounds(node):
    require(
        len(node.args) + len(node.keywords) <= LIMIT
        and not any(isinstance(a, ast.Starred) for a in node.args),
        "Open positional expansion",
    )


def project(call, method, receiver, keys):
    """Prepare location tokens for the original binders after splitting off excess keywords."""
    target = copy(method)
    target.args = copy(method.args)
    target.args.kwarg = None
    normalized = copy(call)
    normalized.keywords = [
        ast.copy_location(ast.keyword(arg=k, value=site.value), site) for k, site in keys
    ]
    return target, effects.inert(normalized, receiver is not None)


def _parameters(fn):
    args = fn.args
    require(
        args.kwarg
        and not (fn.decorator_list or args.kwonlyargs or args.posonlyargs or args.vararg)
        and len(args.defaults) <= len(args.args) - 1,
        "Open signature",
    )
    names = [identifier(p.arg) for p in [*args.args, args.kwarg]]
    require(len(names) == len(set(names)), "Ambiguous signature")
    return names


def _route(cls, route, plans):
    """Describe a conditional source pattern. Never manufacture a value for the nested call."""
    start, forward, outer = route
    by_site = {tuple(span(n)): n for n in ast.walk(cls) if isinstance(n, ast.Call)}
    entry, call, use = (by_site[tuple(s["site"])] for s in route)
    first, second = (
        one(f for f in body(cls) if isinstance(f, ast.FunctionDef) and span(f) == s["definition"])
        for s in (start, forward)
    )
    receiver, arg, option, rest = _parameters(first)
    other, dest, extras = _parameters(second)
    initial = one(entry.keywords)
    write, end = body(first)
    require(
        initial.arg == option
        and isinstance(initial.value, ast.Constant)
        and isinstance(one(entry.args), ast.Constant)
        and isinstance(write, ast.Assign)
        and isinstance(write.value, ast.List)
        and isinstance(end, ast.Return)
        and end.value is call
        and name(call.func.value) == receiver
        and name(one(call.args)) == arg,
        "Unknown forwarding prefix",
    )
    sub = one(write.targets)
    require(isinstance(sub, ast.Subscript) and name(sub.value) == rest, "Untracked field")
    label = key(sub.slice)
    values = [literal(x) for x in write.value.elts]
    named, expand = call.keywords
    require(
        len(values) <= LIMIT
        and all(len(v) <= 256 for v in values)
        and named.arg
        and named.arg not in (label, other, dest)
        and label not in (other, dest)
        and isinstance(named.value, ast.Call)
        and not named.value.keywords
        and name(one(named.value.args)) == option
        and expand.arg is None
        and name(expand.value) == rest,
        "Open keyword source",
    )
    nested = one(use.args)
    require(
        isinstance(body(second)[0], ast.Expr)
        and body(second)[0].value is use
        and not use.keywords
        and isinstance(nested, ast.Call)
        and name(one(nested.args)) == dest,
        "Unexpected destination",
    )
    last = one(nested.keywords)
    require(last.arg is None and name(last.value) == extras, "Untracked destination")
    sites = [
        step["site"] for p in plans for step in p["steps"] if step["kind"] == "expand-keywords"
    ]
    require(sites == [span(expand), span(last)], "Detached source plan")
    assignment = dict(key=label, site=span(write), source="literal-list", literal=values)
    return [
        dict(
            input=span(entry),
            parameter=span(first.args.kwarg),
            initial=[],
            write=assignment,
            expansion=span(expand),
            keys=[label],
        ),
        dict(
            input=span(call),
            parameter=span(second.args.kwarg),
            initial=[
                dict(key=named.arg, source="unresolved-call", site=span(named.value)),
                assignment,
            ],
            expansion=span(last),
            keys=[named.arg, label],
        ),
    ]


def diagnostic(rev, old, receiver):
    result = dict(old, forwarding=[])
    try:
        path, owner = old["owner"].split("::")
        cls = one(c for c in rev.tree(path).body if isinstance(c, ast.ClassDef) and c.name == owner)
        result["forwarding"] = _route(cls, one(receiver["lookups"]), old["plans"])
    except DECLINE:
        pass
    return result
