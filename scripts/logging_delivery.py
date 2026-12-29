"""Forward logging proof for previously undecided tests, with no runtime imports."""

import ast

from codeimpact.real_evaluate import require
from scripts import logging_routes, prism_effects
from scripts import logging_syntax as g
from scripts.atlas_core import DECLINE, body, only


def resolve(c):
    s = c.source
    env = {}
    for n in c.links:
        links = []
        if type(n) is ast.Assign:
            dest = g.ident(only(n.targets))
            if type(n.value) is ast.Attribute:
                prior, module = env[g.ident(n.value.value)]
                require(module is None, "Unknown alias source")
                key = n.value.attr
            else:
                prior, key = env[g.ident(n.value)]
            env[dest] = (prior + [g.location(c.path, n, "alias-binding")], key)
            continue
        [a] = n.names
        if type(n) is ast.Import:
            key = None
        else:
            key = a.name
            if n.module == s.package:
                exp = s.exports[key]
                key = only(i for i in exp.names if (i.asname or i.name) == key).name
                links.append(g.location(s.facade, exp, "export"))
        links.insert(0, g.location(c.path, n, "import", module=s.module))
        env[a.asname or a.name] = (links, key)
    event = None
    if (
        type(c.entry) is ast.Assign
        and type(c.entry.value) is ast.Call
        and type(c.entry.value.func) is ast.Name
    ):
        c.call = c.entry.value
    elif (
        c.call is None
        or type(c.call.func) is ast.Attribute
        and g.ident(c.call.func.value) == "mock"
    ):
        event = g.forced_socket(c)
    f = c.call.func
    if type(f) is ast.Attribute:
        links, key = env[g.ident(f.value)]
        require(key is None, "Unknown module")
        key = f.attr
    else:
        links, key = env[g.ident(f)]
    require(key and key != "__getattr__", "Missing entry")
    fn = s.defs[key]
    c.step(c.call, "invoke", binding=key, definition=g.span(fn))
    return logging_routes.build(c, links, fn, event)


def target(s):
    fn = s.fn
    if s.kind == "logger-filter":
        g.params(fn, 2)
        stmt = body(fn)[0]
        require(
            type(stmt) is ast.Assign
            and type(only(stmt.targets)) is ast.Name
            and s.imports["inspect"] == "inspect",
            "Unknown lookup",
        )
        logging_routes.visible(s, fn)
        g.shape(
            stmt.value,
            "inspect.stack()[1:]" if s.side == "base" else "inspect.currentframe().f_back",
        )
        return stmt.value, [], []
    call, fields, loop = logging_routes.format_prefix(s)
    record = fn.args.args[1].arg
    g.shape(loop.iter, "V_record.__dict__.items()", record=record)
    names = [g.ident(x) for x in loop.target.elts]
    key, value = names
    require(
        type(loop.target) is ast.Tuple and len({key, value, fields, record}) == 4, "Field aliasing"
    )
    guard = only(loop.body)
    require(type(guard) is ast.If and not guard.orelse, "Uncertain branch")
    cond = g.shape(
        guard.test,
        "V_key not in V_reserved and not (hasattr(V_key,'startswith') and V_key.startswith('_'))",
        key=key,
    )
    reserved = g.strings(s.table[cond["reserved"]].value)
    stmt = only(guard.body)
    if s.side == "head":
        require(type(stmt) is ast.Try and stmt.handlers, "No serialization attempt")
        op, append = stmt.body
        require(
            s.imports[g.shape(op, "V_dump(V_value)", value=value)["dump"]] == "json.dumps",
            "Wrong serializer",
        )
    else:
        op = append = stmt
    g.shape(append, "V_fields.append((V_key,V_value))", fields=fields, key=key, value=value)
    return (
        op.value,
        [
            g.location(s.path, call, "format-call"),
            g.location(s.path, loop.iter, "iterate"),
            g.location(s.path, guard.test, "eligible-field"),
        ],
        reserved,
    )


def rank(value):
    if type(value) is str:
        return g.LEVELS[value]
    require(type(value) is int and value in g.LEVELS.values(), "Unknown level")
    return value


def deliver(r):
    """Apply only ordered events on one logger, with one local handler."""
    s = r.s
    aliases = set()
    components = {}
    logger = threshold = sink = formatter = attached = registered = directory = file = saved = None
    handler_level = 0
    for e in r.steps:
        op = e["role"]
        key = e.get("receiver")
        if op == "logger":
            require(logger is None, "Multiple loggers")
            logger = e["name"]
            aliases.add(key)
            threshold = rank(e["initial"]) if e["initial"] is not None else None
        elif op == "alias":
            require(e["source"] in aliases, "Foreign alias")
            aliases.add(key)
        elif op == "threshold":
            if key in aliases:
                threshold = rank(e["value"])
            else:
                require(key == sink, "Unbound threshold")
                handler_level = rank(e["value"])
        elif op == "directory":
            directory = key
        elif op == "file":
            require(directory and directory == e["directory"], "Unbound directory")
            file = key
        elif op == "handler":
            require(sink is None and file == e.get("file"), "Competing or unowned handler")
            sink = key
        elif op == "component":
            components[key] = e["component"]
        elif op == "empty":
            require(
                key in aliases and not (attached if e["group"] == "handlers" else registered),
                "Existing configuration",
            )
        elif op in ("format", "standard-format"):
            require(key == sink and formatter is None, "Other or replaced formatter")
            formatter = e.get("component") or (
                components[e["reference"]] if op == "format" else "logging.Formatter"
            )
        elif op == "attach":
            require(key in aliases and sink == e["handler"] and not attached, "Wrong handler")
            attached = sink
        elif op == "filter":
            require(key in aliases and not registered, "Wrong filter")
            registered = e.get("component") or components[e["reference"]]
        elif op in ("local-only", "truth", "store", "return", "emit"):
            require(key in aliases, "Wrong logger")
            if op == "store":
                saved = e["key"]
            if op == "return":
                saved = True
        elif op in ("load", "yield"):
            require(saved == e.get("key", True), "Logger not returned")
            aliases = {key}
        elif op in ("construct", "child"):
            require(e["source"] in aliases and attached, "Unconstructed logger")
            aliases = {key}
        elif op == "non-info":
            require(registered == r.filter, "Unknown context filter")
    emitted = g.LEVELS["ERROR" if r.exception else r.emit["verb"].upper()]
    require(threshold and emitted >= threshold, "Disabled emission")
    require(not r.extra.keys() & g.RESERVED, "Conflicting extra")
    fields = dict(r.extra)
    if r.filter:
        fields.update(
            {
                k: v
                for k, v in (r.context | (r.error if emitted != 20 else {})).items()
                if k not in r.drop
            }
        )
    else:
        fields.update(r.context)
    require(not fields.keys() & g.RESERVED, "Reserved field")
    operation, tail, excluded = target(s)
    keys = sorted(k for k in fields if not k.startswith("_") and k not in excluded)
    if s.kind == "logger-filter":
        require(registered == s.cls, "No logger filter")
    else:
        require(
            registered == r.filter and attached and formatter == s.cls and emitted >= handler_level,
            "No formatter delivery",
        )
        require(keys, "No explicit public field")
    return g.certificate(r, logger, threshold, emitted, handler_level, keys, operation, tail)


def infer(pair, change, eligible, *, extra, revisions):
    claims = {}
    try:
        require(0 < len(eligible) <= 64 and len(eligible) == len(set(eligible)), "Caller bound")
        prism_effects.runner(pair, extra, revisions)
        sources = [
            g.Source(pair, change, side, key, extra[side], revisions[side]) for side, key in g.SIDES
        ]
        require(
            sources[0].kind == sources[1].kind and g.same(sources[0].fn.args, sources[1].fn.args),
            "Mismatched operations",
        )
    except DECLINE:
        return g.report(eligible, {})
    for sid in sorted(eligible):
        try:
            callers = [g.Caller(s, sid) for s in sources]
            require(g.same(callers[0].fn, callers[1].fn), "Modified caller")
            claims[sid] = {c.source.side: deliver(resolve(c)) for c in callers}
        except DECLINE:
            continue
    return g.report(eligible, claims)
