"""Rebuild a certificate from its sources. No dependency on the forward walker."""

import ast
from copy import deepcopy

from scripts.operation_record import digest
from scripts.relay_delivery_syntax import FAILURES, body
from scripts.request_service_config import directive, function_site, read_setup
from scripts.request_service_route import (
    arguments,
    callback,
    property_read,
    resource,
    service_values,
    view_key,
)
from scripts.request_service_syntax import (
    Timeline,
    declaration,
    exact,
    prepare,
    simple_name,
    string,
    wire,
)
from scripts.wsgi_sources import (
    dotted,
    lexical,
    ordinary,
    path_id,
    plain_assignment,
    require,
    site,
)


def only(values):
    (item,) = values
    return item


def utility(index, setup):
    """Reconstruct the utility write from the registry sink to its allocation."""
    path = setup.path
    token = index.bindings[path][setup.utility]
    require(
        type(token) is ast.ClassDef
        and index.external(path, only(token.bases)) == "zope.interface.Interface",
        "unverified utility key",
    )
    (config,) = declaration(setup.entry, 1)
    receivers = {config}
    writes = []
    handlers = {}
    for stmt in body(setup.entry):
        if type(stmt) is ast.Assign:
            require(simple_name(stmt.value) in receivers, "alias source")
            receivers.add(plain_assignment(stmt))
            continue
        x = stmt.value
        recv, api = dotted(x.func).split(".", 1)
        require(recv in receivers, "different configurator")
        if api == "add_directive":
            token_name, fn = x.args
            handlers[string(token_name)] = index.resolve(path, simple_name(fn))[1]
        elif api == "registry.registerUtility":
            obj, key = x.args
            require(simple_name(key) == setup.utility, "unrelated interface")
            writes.append(obj)
        elif api != "add_request_method":
            fn = handlers[api]
            parameter, value = declaration(fn, 2)
            activation = body(fn)[-1].value
            action = body(fn)[0]
            require(
                simple_name(activation.args[1]) == action.name
                and dotted(activation.func) == parameter + ".action",
                "unattached action",
            )
            put = only(body(action)).value
            obj, key = exact(put, parameter + ".registry.registerUtility", 2)
            require(
                simple_name(key) == setup.utility and simple_name(obj) == value,
                "substituted instance",
            )
            writes.append(only(x.args))
    obj = only(writes)
    require(
        not obj.args
        and not obj.keywords
        and index.external(path, obj.func)
        in {"wired.ServiceRegistry", "wired.container.ServiceRegistry"},
        "foreign provider",
    )


def relationships(index, line):
    """Start at the consumption site. Follow reaching definitions backwards."""
    steps = line.steps
    index_of = {s.dest: i for i, s in enumerate(steps) if s.dest}

    def producer(i):
        ref = steps[i].use
        for _ in range(72):
            j = index_of[ref]
            require(j < i, "use before allocation")
            if steps[j].kind != "alias":
                return steps[j]
            i, ref = j, steps[j].use
        raise ValueError("alias depth")

    state = {
        key: only(s for s in steps if s.kind == key)
        for key in ("configure", "build", "client", "GET", "include")
    }
    for consumer, source in [("GET", "client"), ("client", "build"), ("build", "configure")]:
        require(producer(steps.index(state[consumer])) is state[source], "wrong allocation")
    include = state["include"]
    (mod,) = exact(include.node, dotted(include.node.func), 1)
    setup = read_setup(index, string(mod))
    utility(index, setup)
    first = steps.index(include)
    last = steps.index(state["build"])
    records = []
    for i, s in enumerate(steps):
        records.append(s.record(index))
        if s.kind == "alias":
            producer(i)
        if s.kind == "local declaration" and type(s.node) is ast.ClassDef:
            cls = s.node
            require(
                not cls.keywords
                and type(only(cls.body)) is ast.Pass
                and type(index.bindings[s.path][simple_name(only(cls.bases))]) is ast.ClassDef,
                "local type",
            )
        if s.kind in {"include", "directive", "view", "root"}:
            require(first <= i < last and producer(i) is state["configure"], "configuration order")
            if s is include:
                records.extend(setup.proof)
            if s.kind == "directive":
                name = s.node.func.attr
                service_values(index, line, s, setup.directives[name])
                records.extend(directive(index, setup, name))
    return state, setup, records


def select(index, line, state, records):
    """Recompute traversal and disambiguate the callback by final context AND name."""
    roots = [s for s in line.steps if s.kind == "root"]
    views = [s for s in line.steps if s.kind == "view"]
    options = {view_key(s): (s, callback(index, line, s)) for s in views}
    require(len(options) == len(views), "duplicate view")
    segments = [s for s in string(state["GET"].node.args[0]).partition("?")[0].split("/") if s]
    require(len(segments) <= 3, "depth")
    context = None
    if roots:
        root = only(roots)
        cb = callback(index, line, root)
        records.append(site(index, "root invocation", cb.owner, cb.fn))
        first = body(cb.fn)[0]
        if not (
            type(first) is ast.Return
            and type(first.value) is ast.Call
            and type(first.value.func) is ast.Name
        ):
            return root, cb
        lexical(cb.fn, index.bindings[cb.file])
        cls = resource(index, cb.file, cb.fn)
        records.append(site(index, "root result", cb.owner, first))
        consumed = 0
        for _ in segments:
            methods = ordinary(cls)
            if "__getitem__" not in methods:
                break
            fn = methods["__getitem__"]
            declaration(fn, 2)
            lexical(fn, index.bindings[cb.file])
            records.append(site(index, "traversal", path_id(cb.file, cls.name + "." + fn.name), fn))
            cls = resource(index, cb.file, fn)
            consumed += 1
        context = path_id(cb.file, cls.name)
        segments = segments[consumed:]
    else:
        require(not segments, "unknown route")
    key = only(segments) if segments else ""
    s, cb = only(
        value
        for (target, name), value in options.items()
        if name == key and (target is None or context == target)
    )
    records.append(site(index, "view invocation", cb.owner, cb.fn))
    return s, cb


def first_use(index, line, step, cb, records):
    """Reject intervening reads, seed writes, escape and invalidation independently."""
    lexical(cb.fn, index.bindings[cb.file])
    parent = {}
    args = {x.arg for x in cb.fn.args.args}
    for s in body(cb.fn):
        if type(s) is ast.Assign and type(s.targets[0]) is ast.Subscript:
            t = only(s.targets)
            flag = simple_name(t.value)
            require(
                cb.owner.startswith(step.owner + ".")
                and flag not in args
                and not any(
                    type(n) is ast.Name and type(n.ctx) is ast.Store and n.id == flag
                    for n in ast.walk(cb.fn)
                )
                and line.flags[step.owner, flag].lineno < cb.fn.lineno
                and ast.unparse(t.slice) == "0"
                and ast.unparse(s.value) == "True",
                "flag effects",
            )
            records.append(site(index, "local flag", cb.owner, s))
        elif type(s) is ast.Assign and type(s.value) is ast.Name:
            name = plain_assignment(s)
            require(
                name not in args and name not in parent and s.value.id in {cb.request, *parent},
                "unbound alias",
            )
            parent[name] = s.value.id
            records.append(site(index, "request alias", cb.owner, s))
        else:
            require(type(s) in (ast.Assign, ast.Expr, ast.Return), "intervening control flow")
            x = s.value
            field = x.func if type(x) is ast.Call else x
            require(type(field) is ast.Attribute, "missing attribute")
            if type(x) is ast.Call and type(field.value) is ast.Attribute:
                field = field.value
            name = simple_name(field.value)
            while name in parent:
                name = parent[name]
            require(name == cb.request, "other request")
            return x, field
    raise ValueError("no use")


def find_registration(index, setup, key):
    """Look up an explicit API installation again by exported name in the include body."""
    matches = []
    for s in body(setup.entry):
        if type(s) is not ast.Expr or s.value.func.attr != "add_request_method":
            continue
        x = s.value
        p, fn = index.resolve(setup.path, simple_name(x.args[0]))
        options = {kw.arg: kw.value for kw in x.keywords}
        name = (
            string(x.args[1])
            if len(x.args) == 2
            else string(options["name"])
            if "name" in options
            else fn.name
        )
        if name == key:
            matches.append((x, p, fn, "reify" in options))
    install, p, fn, reified = only(matches)
    result = only(m for m in setup.methods if m.node is install)
    require(
        (result.name, result.path, result.fn, result.cached) == (key, p, fn, reified),
        "registration mismatch",
    )
    return result


def rebuild(index, sid, side):
    line = Timeline(index, sid)
    state, setup, records = relationships(index, line)
    step, cb = select(index, line, state, records)
    expression, field = first_use(index, line, step, cb, records)
    reg = find_registration(index, setup, field.attr)
    owner = cb.owner
    if reg.cached:
        require(
            expression is field
            or (
                isinstance(expression, ast.Call)
                and dotted(expression.func) == dotted(field) + ".get"
            ),
            "invalid direct consumption",
        )
    if not reg.cached:
        require(type(expression) is ast.Call and expression.func is field, "uninvoked method")
        arguments(index, line, step, cb, expression, reg.fn)
        records.extend(
            [
                site(index, "request call", owner, expression),
                function_site(index, setup.path, setup.entry, "method registration", reg.node),
                function_site(index, reg.path, reg.fn, "bound lookup", reg.fn),
            ]
        )
        owner = path_id(reg.path, reg.fn.name)
        field = property_read(index, reg)
        reg = find_registration(index, setup, field.attr)
    require(reg.cached and reg.path == setup.path, "unverified property")
    p, fn = reg.path, reg.fn
    (param,) = declaration(fn, 1)
    lexical(fn, index.bindings[p])
    records.extend(
        [
            site(index, "first read", owner, field),
            function_site(index, p, setup.entry, "property registration", reg.node),
            function_site(index, p, fn, "getter invocation", fn),
        ]
    )
    # Start at the edited call. Match each use to the immediately preceding producer.
    first, create, send = body(fn)[:3]
    require(
        type(send) is ast.Expr and type(send.value) is ast.Call and not send.value.keywords,
        "operation kind",
    )
    call = send.value
    receiver, method = dotted(call.func).split(".")
    req, token = call.args
    require(
        method == {"head": "register_singleton", "base": "set"}[side]
        and simple_name(req) == param
        and index.external(p, token) == "pyramid.interfaces.IRequest",
        "request identity",
    )
    require(plain_assignment(create) == receiver and receiver != param, "not fresh")
    source = plain_assignment(first)
    require(source not in (receiver, param), "alias collision")
    exact(create.value, source + ".create_container", 0)
    (key,) = exact(first.value, param + ".registry.getUtility", 1)
    require(simple_name(key) == setup.utility, "provider mismatch")
    for phase, node in (
        ("utility read", first.value),
        ("fresh container", create.value),
        ("edited operation", call),
    ):
        records.append(function_site(index, p, fn, phase, node))
    return line.result(side, state, setup, step, cb, reg, records), p, call


def audit(base, head, settings, proposals):
    if type(proposals) is not dict or not proposals or len(proposals) > 256:
        return {}
    try:
        trees, pins = prepare(base, head, settings)
    except FAILURES:
        return {}
    decisions = {}
    compared = set()
    for sid, record in proposals.items():
        try:
            a, p, old = rebuild(trees[0], sid, "base")
            b, q, new = rebuild(trees[1], sid, "head")
            require(
                p == q and a["path"][0]["syntax"] == b["path"][0]["syntax"], "test or package drift"
            )
            # No unrelated edit in the provider module may explain the delta.
            if (old, new) not in compared:
                replacement = deepcopy(old.func)
                normalized = deepcopy(trees[1].trees[q], {id(new.func): replacement})
                require(
                    ast.dump(trees[0].trees[p]) == ast.dump(normalized)
                    and ast.dump(old.func.value) == ast.dump(new.func.value),
                    "ambiguous edit",
                )
                compared.add((old, new))

            def path(row):
                return [
                    (
                        s["owner"],
                        s["phase"],
                        s["kind"],
                        s["syntax"]
                        if s["phase"] not in ("getter invocation", "edited operation")
                        else None,
                    )
                    for s in row["path"]
                ]

            require(path(a) == path(b), "revisions disagree on execution")
            decisions[sid] = digest(record) == digest(wire(sid, pins, [a, b]))
        except FAILURES:
            decisions[sid] = False
    return decisions


def verify(base, head, settings, sid, record):
    return audit(base, head, settings, {sid: record}).get(sid) is True
