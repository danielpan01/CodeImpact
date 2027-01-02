"""Forward request-service analysis, offline. Append only checked evidence."""

import ast
from itertools import islice

from scripts import request_service_check
from scripts.relay_delivery_syntax import FAILURES, body
from scripts.request_service_config import directive, function_site, read_setup
from scripts.request_service_route import (
    access,
    arguments,
    callback,
    descend,
    property_read,
    service_values,
    view_key,
)
from scripts.request_service_syntax import (
    Timeline,
    declaration,
    exact,
    prepare,
    screen,
    simple_name,
    string,
    wire,
)
from scripts.wsgi_sources import Open, dotted, lexical, path_id, plain_assignment, require, site


def prefix(index, line):
    values = {}
    lifecycle = {}
    routes = {}
    root = None
    proof = []
    setup = None
    for step in line.steps:
        k = step.kind
        proof.append(step.record(index))
        if k == "configure":
            require(k not in lifecycle, "two configuration allocations")
            values[step.dest] = "configure"
            lifecycle[k] = step
        elif k == "alias":
            require(step.use in values, "alias escaped")
            values[step.dest] = values[step.use]
        elif k in ("setup", "test", "local flag", "app helper", "fixture"):
            continue
        elif k == "local declaration":
            if type(step.node) is ast.ClassDef:
                cls = step.node
                require(
                    not cls.keywords
                    and len(cls.bases) == 1
                    and type(index.bindings[step.path][simple_name(cls.bases[0])]) is ast.ClassDef
                    and type(step.node.body[0]) is ast.Pass
                    and len(cls.body) == 1,
                    "unknown local class",
                )
        elif k in ("build", "client", "GET"):
            require(
                k not in lifecycle
                and values.get(step.use)
                == {"build": "configure", "client": "build", "GET": "client"}[k],
                "disconnected client",
            )
            require(setup is not None, "missing configuration")
            lifecycle[k] = step
            if step.dest:
                values[step.dest] = k
        else:
            require(
                values.get(step.use) == "configure" and "build" not in lifecycle,
                "wrong or sealed configuration",
            )
            if k == "include":
                require(setup is None and not routes and not root, "ambiguous include order")
                (arg,) = exact(step.node, dotted(step.node.func), 1)
                setup = read_setup(index, string(arg))
                proof.extend(setup.proof)
            elif k == "directive":
                require(setup is not None, "unregistered directive")
                api = step.node.func.attr
                proof.extend(directive(index, setup, api))
                service_values(index, line, step, setup.directives[api])
            elif k == "root":
                require(not root, "competing root")
                root = (step, callback(index, line, step))
            elif k == "view":
                key = view_key(step)
                require(key not in routes, "competing view")
                routes[key] = (step, callback(index, line, step))
            else:
                raise Open("configuration effect")
    return lifecycle, setup, proof, root, routes


def deliver(index, line, url, root, routes, proof):
    if root:
        step, cb = root
        proof.append(site(index, "root invocation", cb.owner, cb.fn))
        first = body(cb.fn)[0]
        if not (
            type(first) is ast.Return
            and type(first.value) is ast.Call
            and type(first.value.func) is ast.Name
        ):
            return step, cb
    trace, context, name = descend(index, root[1] if root else None, url)
    proof.extend(trace)
    matches = [
        r for (kind, label), r in routes.items() if label == name and kind in (None, context)
    ]
    require(len(matches) == 1, "no unique matching view")
    step, cb = matches[0]
    proof.append(site(index, "view invocation", cb.owner, cb.fn))
    return step, cb


def reach(index, setup, getter, proof, side):
    p, fn = getter.path, getter.fn
    require(p == setup.path, "utility interface provenance")
    (request,) = declaration(fn, 1)
    lexical(fn, index.bindings[p])
    first, second, third = body(fn)[:3]
    registry = plain_assignment(first)
    container = plain_assignment(second)
    require(len({registry, container, request}) == 3, "getter rebinding")
    (interface,) = exact(first.value, request + ".registry.getUtility", 1)
    require(simple_name(interface) == setup.utility, "other service registry")
    exact(second.value, registry + ".create_container", 0)
    require(type(third) is ast.Expr, "unreachable container registration")
    method = "set" if side == "base" else "register_singleton"
    item, token = exact(third.value, container + "." + method, 2)
    require(
        simple_name(item) == request and index.external(p, token) == "pyramid.interfaces.IRequest",
        "wrong registered request or interface",
    )
    for stage, node in (
        ("utility read", first.value),
        ("fresh container", second.value),
        ("edited operation", third.value),
    ):
        proof.append(function_site(index, p, fn, stage, node))
    return third.value


def trace(index, sid, side):
    line = Timeline(index, sid)
    state, setup, proof, root, routes = prefix(index, line)
    url = string(state["GET"].node.args[0])
    step, cb = deliver(index, line, url, root, routes, proof)
    prior, expr, attr = access(index, line, step, cb)
    proof.extend(prior)
    methods = {m.name: m for m in setup.methods}
    require(attr.attr in methods, "unregistered request member")
    reg = methods[attr.attr]
    if not reg.cached:
        require(type(expr) is ast.Call and expr.func is attr, "registration without invocation")
        arguments(index, line, step, cb, expr, reg.fn)
        proof.extend(
            [
                site(index, "request call", cb.owner, expr),
                function_site(index, setup.path, setup.entry, "method registration", reg.node),
                function_site(index, reg.path, reg.fn, "bound lookup", reg.fn),
            ]
        )
        attr = property_read(index, reg)
        owner = path_id(reg.path, reg.fn.name)
    else:
        require(
            expr is attr
            or isinstance(expr, ast.Call)
            and expr.func.value is attr
            and expr.func.attr == "get",
            "unsupported property consumption",
        )
        owner = cb.owner
    getter = methods.get(attr.attr)
    require(getter and getter.cached, "no registered reified property")
    proof.extend(
        [
            site(index, "first read", owner, attr),
            function_site(index, setup.path, setup.entry, "property registration", getter.node),
            function_site(index, getter.path, getter.fn, "getter invocation", getter.fn),
        ]
    )
    operation = reach(index, setup, getter, proof, side)
    return line.result(side, state, setup, step, cb, getter, proof), operation


def pair(indexes, sid, pins):
    (left, a), (right, b) = [
        trace(index, sid, side) for index, side in zip(indexes, ("base", "head"), strict=True)
    ]
    require(
        left["getter"] == right["getter"]
        and left["property"] == right["property"]
        and left["url"] == right["url"]
        and left["callback"] == right["callback"]
        and left["path"][0]["syntax"] == right["path"][0]["syntax"],
        "different caller or callback",
    )
    require(
        ast.dump(a.func.value) == ast.dump(b.func.value)
        and [ast.dump(x) for x in a.args] == [ast.dump(x) for x in b.args],
        "different operation",
    )
    return wire(sid, pins, [left, right])


def study(base, head, tests, settings, failures=None):
    ids = sorted(set(islice(tests, 257)))
    refused = failures if failures is not None else {}
    if not ids:
        return {}
    error = "caller budget" if len(ids) > 256 else screen(base, head)
    if error:
        refused.update(dict.fromkeys(ids, error))
        return {}
    try:
        trees, pins = prepare(base, head, settings)
    except FAILURES as e:
        refused.update(
            dict.fromkeys(ids, str(e) if isinstance(e, Open) else "source or runner inventory")
        )
        return {}
    proposals = {}
    for sid in ids:
        try:
            proposals[sid] = pair(trees, sid, pins)
        except FAILURES as e:
            refused[sid] = (
                str(e) if isinstance(e, Open) else "unsupported binding or callback shape"
            )
    approved = {}
    if proposals:
        answers = request_service_check.audit(base, head, settings, proposals)
        for sid, row in proposals.items():
            if answers.get(sid) is True:
                approved[sid] = row
            else:
                refused[sid] = "independent reconstruction declined"
    return approved


def extend(base, head, settings, prior, eligible, *, enabled=True):
    proof = {}
    reasons = {}
    if enabled:
        remaining = sorted(set(eligible) - set(prior))
        if len(remaining) > 256:
            reasons = dict.fromkeys(remaining, "caller budget")
        else:
            proof = study(base, head, remaining, settings, reasons)
    return dict(order=[*prior, *sorted(proof)], proofs=proof, refusals=reasons)
