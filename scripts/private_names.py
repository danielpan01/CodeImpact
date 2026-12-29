"""Propose revision-local name events on existing Horizon paths. Offline only."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_cut, horizon_delivery, prism_effects, prism_events
from scripts.atlas_core import DECLINE, SIDES, Context, body, method, only, span


def runtime_key(cls, spelling):
    prefix = cls.lstrip("_")
    if prefix and spelling.startswith("__") and not spelling.endswith("__"):
        return "_" + prefix + spelling
    return spelling


def factories(rev, sid, target):
    route = horizon_delivery.prefix(rev, sid, target)
    call = route.factory
    owner = route.instance.symbol
    destination = target.partition("::")[2].split(".")[1]
    out = []
    for _ in range(4):
        key = call.func.attr if isinstance(call.func, ast.Attribute) else "__call__"
        fn = method(route.owner, key)
        args = fn.args
        slots = [*args.posonlyargs, *args.args, *args.kwonlyargs]
        slots.extend(a for a in (args.vararg, args.kwarg) if a)
        out.append(
            dict(
                step=len(out),
                owner=owner + "." + key,
                declaration=span(fn),
                call=span(call),
                parameters=[[a.arg, runtime_key(route.owner.name, a.arg), span(a)] for a in slots],
                keywords=[[kw.arg, span(kw)] for kw in call.keywords],
                positional=[span(x) for x in call.args],
            )
        )
        if key == destination:
            return out
        ret = only(body(fn))
        require(isinstance(ret, ast.Return) and isinstance(ret.value, ast.Call), "Not forwarding")
        call = ret.value
    raise ValueError("Forwarding depth")


def locals_before_dispatch(rev, sid, target):
    test, imports, fields, _ = horizon_cut.closed(rev, sid, target)
    _, _, call, _, _ = horizon_cut.first_call(test, imports, fields)
    cls = sid.partition("::")[2].split(".")[0]
    last = {}
    out = []

    def event(node, kind):
        key = runtime_key(cls, node.id)
        out.append(
            dict(
                step=len(out),
                owner=sid,
                action=kind,
                site=span(node),
                spelling=node.id,
                key=key,
                previous=last.get(key),
            )
        )
        if kind == "write":
            last[key] = span(node)

    for stmt in body(test):
        if call in ast.walk(stmt):
            break
        event(only(stmt.targets), "write")
    event(call.func, "callee")
    for arg in [*call.args, *(k.value for k in call.keywords)]:
        if isinstance(arg, ast.Name):
            event(arg, "read")
    return dict(call=span(call), events=out)


def propose(pair, sid, row, *, revisions, extra):
    try:
        prism_effects.runner(pair, extra, revisions)
        require(not prism_events.layout(pair), "Ambiguous layout")
        ctx = Context(pair)
        collect = factories if row["kind"] == "callable" else locals_before_dispatch
        record = dict(test=sid, claim=canonical_hash(row))
        for key, phase in SIDES:
            record[key] = dict(
                commit=revisions[key]["receipt"]["commit"]["sha"],
                facts=collect(getattr(ctx, key), sid, row[phase]["target"]),
            )
        return record
    except DECLINE:
        return None
