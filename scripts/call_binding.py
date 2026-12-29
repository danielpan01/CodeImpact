"""Forward argument evidence for verified dispatch and registration prefixes."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_callable, horizon_cut, horizon_delivery, prism_effects, prism_events
from scripts.atlas_core import DECLINE, SIDES, Context, only, span


def _supplied(call, test, receiver):
    """Retain the argument site and the origin of each unpacked value separately."""
    require(len(call.args) + len(call.keywords) <= 32, "Call limit")
    out = []
    forms = (ast.Load, ast.Name, ast.Attribute, ast.Constant, ast.Tuple, ast.List, ast.Dict)

    def add(kind, label, site, source):
        require(
            len(out) < 32 and all(isinstance(n, forms) for n in ast.walk(source)),
            "Unsupported input",
        )
        out.append(dict(kind=kind, label=label, site=span(site), origin=span(source)))

    def source(expr):
        if not isinstance(expr, ast.Name):
            return expr
        return only(
            s.value
            for s in test.body
            if isinstance(s, ast.Assign)
            and span(s)[2:] <= span(call)[:2]
            and isinstance(only(s.targets), ast.Name)
            and s.targets[0].id == expr.id
        )

    if receiver:
        add("receiver", None, call.func, call.func.value)
    for arg in call.args:
        if isinstance(arg, ast.Starred):
            seq = source(arg.value)
            require(isinstance(seq, (ast.List, ast.Tuple)), "Unknown star")
            for x in seq.elts:
                require(not isinstance(x, ast.Starred), "Nested expansion")
                add("star", None, arg, x)
        else:
            add("positional", None, arg, arg)
    explicit = set()
    for kw in call.keywords:
        if kw.arg is not None:
            require(kw.arg not in explicit, "Repeated explicit keyword")
            explicit.add(kw.arg)
            add("keyword", kw.arg, kw, kw.value)
        else:
            mapping = source(kw.value)
            require(isinstance(mapping, ast.Dict), "Unknown keyword mapping")
            seen = set()
            for key, value in zip(mapping.keys, mapping.values, strict=True):
                require(
                    isinstance(key, ast.Constant)
                    and type(key.value) is str
                    and key.value not in seen,
                    "Unknown mapping key",
                )
                seen.add(key.value)
                add("mapping", key.value, kw, value)
    return out


def bind(fn, call, test, *, receiver=False):
    """Given an authenticated evaluation prefix, produce a bounded binding trace."""
    args = fn.args
    require(not (args.posonlyargs or args.vararg or args.kwarg), "Open signature")
    for default in args.defaults + args.kw_defaults:
        require(
            default is None
            or isinstance(default, ast.Constant)
            or isinstance(default, ast.Tuple)
            and not default.elts
            or receiver
            and isinstance(default, ast.Name)
            and default.id == "Scope",
            "Dynamic default",
        )
    params = args.args + args.kwonlyargs
    keys = [p.arg for p in params]
    require(
        (not receiver or all(not k.startswith("__") for k in keys))
        and len(keys) == len(set(keys)) <= 32,
        "Parameter inventory",
    )
    supplied = _supplied(call, test, receiver)
    result = dict(
        call=span(call),
        declaration=span(fn),
        parameters={p.arg: span(p) for p in params},
        inputs=supplied,
        bindings={},
        rejection=None,
    )

    def reject(reason, key, index=None):
        result["rejection"] = dict(
            reason=reason,
            name=key,
            index=index,
            site=span(call) if index is None else supplied[index]["site"],
        )
        return result

    seen = set()
    for i, arg in enumerate(supplied):
        k = arg["label"]
        if k is not None:
            if k in seen:
                return reject("duplicate expansion", k, i)
            seen.add(k)
    slots = {}
    excess = None
    for i, arg in enumerate(supplied):
        k = arg["label"]
        if k is None:
            if i >= len(args.args):
                if excess is None:
                    excess = i
                continue
            k = keys[i]
        elif k not in keys:
            return reject("unexpected keyword", k, i)
        elif k in slots:
            return reject("multiple values", k, i)
        slots[k] = i
    # CPython diagnoses bad keyword bindings before excess positional arguments.
    if excess is not None:
        return reject("excess positional", None, excess)
    defaults = [None] * (len(args.args) - len(args.defaults)) + args.defaults + args.kw_defaults
    for k, default in zip(keys, defaults, strict=True):
        if k not in slots and default is None:
            return reject("missing parameter", k)
    for k, default in zip(keys, defaults, strict=True):
        if k not in slots:
            slots[k] = len(supplied)
            supplied.append(dict(kind="default", label=k, site=span(default), origin=span(default)))
    result["bindings"] = slots
    return result


def collect(rev, sid, claim, cut):
    target = claim["target"]
    if cut:
        test, imports, fields, _ = horizon_cut.closed(rev, sid, target)
        _, fn, call, _, _ = horizon_cut.first_call(test, imports, fields)
        record = bind(fn, call, test)
        if not record["rejection"]:
            guard = horizon_cut.raise_guard(fn)
            record["guard"] = dict(parameter=guard.left.id, site=span(guard))
        return {claim["provider"]: record}

    route = horizon_delivery.prefix(rev, sid, target)
    require(route.registered, "No registration")
    [registration] = [s for s in route.events if s["phase"] == "registration"]
    [invocation] = [s for s in route.events if s["phase"] == "invocation"]
    calls = [(registration["symbol"], invocation["site"])]
    if any(s["phase"] == "yield" for s in claim["steps"]):
        events, _ = horizon_callable.demand(rev, sid, route)
        [provider] = [e["symbol"] for e in events if e["phase"] == "yield"]
        [site] = [e["site"] for e in events if e["phase"] == "prerequisite"]
        calls.append((provider, site))
    result = {}
    for symbol, site in calls:
        call = only(n for n in ast.walk(route.test) if isinstance(n, ast.Call) and span(n) == site)
        result[symbol] = bind(rev.node(symbol), call, route.test, receiver=True)
    return result


def propose(pair, sid, row, *, extra, revisions):
    try:
        prism_effects.runner(pair, extra, revisions)
        require(not prism_events.layout(pair), "Ambiguous layout")
        ctx = Context(pair)
        proof = dict(test=sid, claim=canonical_hash(row))
        for side, phase in SIDES:
            proof[side] = dict(
                commit=revisions[side]["receipt"]["commit"]["sha"],
                calls=collect(getattr(ctx, side), sid, row[phase], row["action"] == "remove"),
            )
        return proof
    except DECLINE:
        return None
