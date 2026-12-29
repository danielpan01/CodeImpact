"""Independent reconstruction of logging claims from raw revision inputs.

The source grammar supplies ordered events. Resolve the invoked spelling
backwards, check all uses against preceding definitions, then reconstruct
the operation and field witness. No producer decisions enter this pass.
"""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import logging_routes, prism_guard
from scripts import logging_syntax as g
from scripts.atlas_core import DECLINE, body


def backwards(c):
    s = c.source
    start = c.entry
    effect = None
    if (
        type(start) is ast.Assign
        and isinstance(start.value, ast.Call)
        and type(start.value.func) is ast.Name
    ):
        c.call = start.value
    elif (
        not c.call
        or isinstance(c.call.func, ast.Attribute)
        and ast.unparse(c.call.func.value) == "mock"
    ):
        effect = g.forced_socket(c)
    expr = c.call.func
    trail = []
    for _ in range(9):
        attr = expr.attr if type(expr) is ast.Attribute else None
        name = g.ident(expr.value if attr else expr)
        node = c.table[name]
        if type(node) is ast.Assign:
            require(not attr and node in c.links, "Unsupported alias")
            trail.append(g.location(c.path, node, "alias-binding"))
            expr = node.value
            continue
        require(node in c.links, "Foreign binding")
        [a] = node.names
        if type(node) is ast.Import:
            require(attr and a.name == s.module, "Wrong module")
            key = attr
        else:
            require(not attr, "Unbound attribute")
            if node.module == s.module:
                key = a.name
            else:
                exp = s.exports[a.name]
                [key] = [x.name for x in exp.names if (x.asname or x.name) == a.name]
                require(exp.module == s.module and node.module == s.package, "Wrong export")
                trail.append(g.location(s.facade, exp, "export"))
        trail.append(g.location(c.path, node, "import", module=s.module))
        fn = s.defs[key]
        c.step(c.call, "invoke", binding=key, definition=g.span(fn))
        return logging_routes.build(c, list(reversed(trail)), fn, effect)
    raise ValueError("Binding depth")


def operation(s):
    if s.kind == "logger-filter":
        logging_routes.visible(s, s.fn)
        g.params(s.fn, 2)
        first = body(s.fn)[0]
        require(
            type(first) is ast.Assign
            and len(first.targets) == 1
            and isinstance(first.targets[0], ast.Name)
            and s.imports.get("inspect") == "inspect",
            "Stack prefix",
        )
        op = first.value
        if s.side == "base":
            require(
                type(op) is ast.Subscript
                and type(op.slice) is ast.Slice
                and not op.slice.step
                and not op.slice.upper
                and type(g.literal(op.slice.lower)) is int
                and op.slice.lower.value == 1,
                "Stack slice",
            )
            func = op.value
            expected = "stack"
        else:
            require(type(op) is ast.Attribute and op.attr == "f_back", "Wrong frame")
            func = op.value
            expected = "currentframe"
        require(
            g.ident(func.func.value) == "inspect"
            and func.func.attr == expected
            and not func.args
            and not func.keywords,
            "Lookup",
        )
        return op, [], []
    call, fields, loop = logging_routes.format_prefix(s)
    [branch] = loop.body
    [statement] = branch.body
    require(type(branch) is ast.If and not branch.orelse, "Unknown eligibility")
    if s.side == "head":
        require(type(statement) is ast.Try and statement.handlers, "Protected attempt")
        attempt, append = statement.body
        require(
            type(attempt) is ast.Expr
            and type(attempt.value) is ast.Call
            and not attempt.value.keywords
            and s.imports[g.ident(attempt.value.func)] == "json.dumps",
            "Wrong serialization",
        )
        [arg] = attempt.value.args
    else:
        append = attempt = statement
    pair = g.shape(append, "V_out.append((V_key,V_val))", out=fields)
    key, val = pair["key"], pair["val"]
    if s.side == "head":
        require(g.ident(arg) == val, "Wrong field serialized")
    _, record = g.params(s.fn, 2)
    require(
        len({fields, key, val, record}) == 4
        and type(loop.target) is ast.Tuple
        and [g.ident(x) for x in loop.target.elts] == [key, val],
        "Field binding",
    )
    g.shape(loop.iter, "V_record.__dict__.items()", record=record)
    cond = branch.test
    require(type(cond) is ast.BoolOp and type(cond.op) is ast.And, "Field condition")
    first, last = cond.values
    g.shape(last, "not (hasattr(V_key,'startswith') and V_key.startswith('_'))", key=key)
    require(
        g.ident(first.left) == key and len(first.ops) == 1 and type(first.ops[0]) is ast.NotIn,
        "Reserved condition",
    )
    [reserved] = first.comparators
    exclude = g.strings(s.table[g.ident(reserved)].value)
    return (
        attempt.value,
        [
            g.location(s.path, call, "format-call"),
            g.location(s.path, loop.iter, "iterate"),
            g.location(s.path, cond, "eligible-field"),
        ],
        exclude,
    )


def checked_level(raw):
    if type(raw) is int and raw in g.LEVELS.values():
        return raw
    return g.LEVELS[raw]


def raw_bindings(r):
    """Resolve call-site keywords independently of the forward parameter binder."""
    s, c = r.s, r.c
    [entry] = [e for e in r.steps if e["role"] == "invoke"]
    target = s.defs[entry["binding"]]
    require(
        entry["definition"] == g.span(target) and entry["site"] == g.span(c.call), "Detached entry"
    )
    facts = {}
    context = {}
    if type(target) is ast.ClassDef:
        ctor = g.method(target, "__init__")
        names = [p.arg for p in ctor.args.args]
        facts[names[1]] = g.literal(c.call.args[0])
        facts[names[3]] = g.severity(ctor.args.defaults[-1], s.imports)
        context = g.mapping(c.call.args[1]) if len(c.call.args) == 2 else {}
        if isinstance(c.rows[1], ast.Assign):
            context.update(g.mapping(c.rows[1].value.args[0]))
        [record] = [e for e in r.steps if e["role"] == "merge-instance"]
        require(canonical_hash(record["fields"]) == canonical_hash(context), "Wrong instance merge")
    elif target.decorator_list:
        params = [p.arg for p in target.args.args]
        args = dict(zip(params[-len(target.args.defaults) :], target.args.defaults, strict=True))
        for i, n in enumerate(c.call.args):
            args[params[i]] = n
        for kw in c.call.keywords:
            require(kw.arg in params[len(c.call.args) :], "Conflicting keyword")
            args[kw.arg] = kw.value
        output = body(target)[0].body[-1].value.value
        factory = s.defs[g.ident(output.func)]
        for param, arg in zip(factory.args.args, output.args, strict=True):
            if isinstance(arg, ast.Name):
                value = args[arg.id]
                if (
                    isinstance(value, ast.Constant)
                    and type(value.value) is str
                    and param is factory.args.args[0]
                ):
                    facts[param.arg] = value.value
                else:
                    imports = s.imports if value in target.args.defaults else c.imports
                    facts[param.arg] = g.severity(value, imports)
        for i, role in enumerate(("push-normal", "push-error"), 1):
            [push] = [e for e in r.steps if e["role"] == role]
            require(
                canonical_hash(g.mapping(args[params[i]])) == canonical_hash(push["fields"]),
                "Unbound context",
            )
    return facts


def raw_sites(r):
    """Re-index the actual statements. Check decisive facts against the AST,
    even if the shared event decoder returns a well-formed but wrong value.
    """
    s = r.s
    known = raw_bindings(r)
    index = {}
    for p in (r.c.path, s.path):
        for n in ast.walk(s.trees[p]):
            if type(n) in (ast.Assign, ast.Expr, ast.Call):
                index[p, tuple(g.span(n)), type(n)] = n

    def value(n):
        if type(n) is ast.Name and n.id in known:
            return known[n.id]
        if isinstance(n, ast.Constant):
            return g.literal(n)
        return g.severity(n, s.imports)

    effects = {
        "format": "setFormatter",
        "standard-format": "setFormatter",
        "filter": "addFilter",
        "threshold": "setLevel",
        "attach": "addHandler",
    }
    for e in r.steps:
        role = e["role"]
        if role not in effects and role not in (
            "constant",
            "logger",
            "handler",
            "component",
            "emit",
            "alias",
        ):
            continue
        key = e["receiver"]
        site = (e["path"], tuple(e["site"]))
        if role in effects:
            call = index[(*site, ast.Expr)].value
            require(
                g.ident(call.func.value) == key and call.func.attr == effects[role],
                "Wrong registration",
            )
            [arg] = call.args
            if role == "threshold":
                require(checked_level(value(arg)) == checked_level(e["value"]), "Wrong threshold")
            elif role == "attach":
                require(g.ident(arg) == e["handler"], "Handler identity")
            elif role != "standard-format":
                if type(arg) is ast.Name:
                    require(e["reference"] == arg.id, "Component alias")
                else:
                    require(g.ident(arg.func) == e["component"], "Registration class")
        elif role == "emit":
            call = index[(*site, ast.Call)]
            require(
                call.func.attr == e["verb"] and g.ident(call.func.value) == key, "Wrong emission"
            )
            extras = g.mapping(call.keywords[0].value) if call.keywords else {}
            require(canonical_hash(e["extra"]) == canonical_hash(extras), "Unbound record")
        elif role == "logger" and (*site, ast.Expr) in index:
            init = index[(*site, ast.Expr)]
            args = g.shape(init, "super().__init__(V_name,V_level)")
            require(
                e["initial"] == known[args["level"]] and e["name"] == known[args["name"]],
                "Constructor default",
            )
        elif role == "handler" and (*site, ast.Call) in index:
            call = index[(*site, ast.Call)]
            require(g.framework(call.func, s.imports) == "logging.StreamHandler", "Yielded handler")
        else:
            stmt = index[(*site, ast.Assign)]
            require(g.ident(g.only(stmt.targets)) == key, "Wrong assignment")
            expr = stmt.value
            if role == "constant":
                v = value(expr.left) + value(expr.right) if type(expr) is ast.BinOp else value(expr)
                require(e["value"] == v, "Constant drift")
                known[key] = v
            elif role == "alias":
                require(g.ident(expr) == e["source"], "Wrong alias")
            elif role == "logger":
                require(
                    g.framework(expr.func, s.imports) == e["source"]
                    and value(expr.args[0]) == e["name"],
                    "Logger identity",
                )
                initial = value(expr.args[1]) if len(expr.args) > 1 else None
                require(initial == e["initial"], "Wrong logger level")
            elif role == "handler":
                require(
                    g.framework(expr.func, s.imports)
                    in ("logging.FileHandler", "logging.StreamHandler"),
                    "Foreign handler",
                )
            else:
                require(g.ident(expr.func) == e["component"], "Wrong component")


def reconstruct(r):
    raw_sites(r)
    op, tail, excluded = operation(r.s)
    rows = r.steps

    def sites(kind, end=None):
        return [i for i, x in enumerate(rows[:end]) if x["role"] == kind]

    def singleton(kind, end=None):
        [pos] = sites(kind, end)
        return pos

    creation = singleton("logger")
    logger = rows[creation]

    def owns(key, at):
        for idx in range(at - 1, creation - 1, -1):
            n = rows[idx]
            role = n["role"]
            if role in ("yield", "load", "construct", "child"):
                require(n["receiver"] == key, "Stale receiver")
                if role in ("construct", "child"):
                    require(sites("attach", idx), "No constructor registration")
                    key = n["source"]
                else:
                    source = rows[singleton("return" if role == "yield" else "store", idx)]
                    require(role == "yield" or n["key"] == source["key"], "Wrong cache slot")
                    key = source["receiver"]
            elif role == "alias" and n["receiver"] == key:
                key = n["source"]
        require(at > creation and key == logger["receiver"], "Receiver does not own call")

    emit = singleton("emit")
    for i, e in enumerate(rows):
        if e["role"] in (
            "attach",
            "filter",
            "store",
            "return",
            "truth",
            "local-only",
            "emit",
            "empty",
            "alias",
        ):
            owns(e["source"] if e["role"] == "alias" else e["receiver"], i)
        if e["role"] == "empty":
            require(
                not sites("filter" if e["group"] == "filters" else "attach", i), "Guard bypassed"
            )
        if e["role"] == "file":
            require(
                e["directory"] == rows[singleton("directory", i)]["receiver"], "Unknown directory"
            )
    require(
        len(sites("handler")) <= 1 and len(sites("filter")) <= 1 and len(sites("attach")) <= 1,
        "Competing setup",
    )
    handler = singleton("handler") if sites("handler") else None
    if handler is not None:
        files = sites("file", handler)
        require(
            rows[handler].get("file") == (rows[files[-1]]["receiver"] if files else None),
            "Handler path",
        )

    def uses_handler(i, name):
        require(
            handler is not None and handler < i and rows[handler]["receiver"] == name,
            "Detached handler",
        )

    for i in sites("attach"):
        uses_handler(i, rows[i]["handler"])
    fmt = sites("format") + sites("standard-format")
    require(len(fmt) <= 1, "Changed formatter")
    for i in fmt:
        uses_handler(i, rows[i]["receiver"])

    def component(i):
        e = rows[i]
        if "component" in e:
            return e["component"]
        [definition] = [
            rows[p] for p in sites("component", i) if rows[p]["receiver"] == e["reference"]
        ]
        return definition["component"]

    filt = component(singleton("filter")) if sites("filter") else None
    threshold = checked_level(logger["initial"]) if logger["initial"] is not None else None
    minimum = 0
    for i in sites("threshold"):
        name = rows[i]["receiver"]
        val = checked_level(rows[i]["value"])
        if handler is not None and rows[handler]["receiver"] == name:
            uses_handler(i, name)
            minimum = val
        else:
            owns(name, i)
            threshold = val
    message = rows[emit]
    severity = (g.LEVELS | {"EXCEPTION": 40})[message["verb"].upper()]
    require(threshold and severity >= threshold, "Insufficient level")
    if r.s.kind == "logger-filter":
        require(filt == r.s.cls, "Filter not reached")
    else:
        require(
            filt == r.filter
            and severity >= minimum
            and sites("attach", emit)
            and sites("format", emit)
            and component(singleton("format")) == r.s.cls,
            "Handler not reached",
        )
    fields = set(message["extra"])
    require(fields.isdisjoint(g.RESERVED), "Invalid record")
    if sites("merge-instance"):
        fields.update(rows[singleton("merge-instance")]["fields"])
    if sites("push-normal"):
        context = set(rows[singleton("push-normal")]["fields"])
        if message["verb"] != "info":
            context.update(rows[singleton("push-error")]["fields"])
        require(sites("accept") and filt, "Rejected filter")
        fields.update(context.difference(r.drop))
    require(fields.isdisjoint(g.RESERVED), "Field collision")
    names = sorted(k for k in fields - set(excluded) if not k.startswith("_"))
    require(r.s.kind == "logger-filter" or names, "No eligible field")
    return g.certificate(r, logger["name"], threshold, severity, minimum, names, op, tail)


def expected(pair, change, eligible, extra, revisions):
    try:
        require(len(set(eligible)) == len(eligible) and 0 < len(eligible) <= 64, "Too many callers")
        prism_guard.runner(pair, extra, revisions)
        sources = {
            side: g.Source(pair, change, side, key, extra[side], revisions[side])
            for side, key in reversed(g.SIDES)
        }
        a, b = sources.values()
        require(
            a.kind == b.kind and ast.dump(a.fn.args) == ast.dump(b.fn.args), "Incompatible methods"
        )
    except DECLINE:
        return g.report(eligible, {})
    checked = {}
    for sid in sorted(eligible):
        try:
            calls = [g.Caller(s, sid) for s in sources.values()]
            require(ast.dump(calls[0].fn) == ast.dump(calls[1].fn), "Changed test")
            checked[sid] = {c.source.side: reconstruct(backwards(c)) for c in calls}
        except DECLINE:
            continue
    return g.report(eligible, checked)


def verify(pair, change, eligible, result, *, extra, revisions):
    """Rebuild the entire set, rejecting extra, missing and reordered evidence."""
    try:
        proof = expected(pair, change, eligible, extra, revisions)
        require(canonical_hash(result) == canonical_hash(proof), "Logging evidence mismatch")
    except DECLINE as exc:
        raise ValueError("Invalid logging evidence") from exc


def stops(pair, change, ids, *, extra, revisions):
    """Diagnostic only. Preserve the first unsupported fact in source order."""
    result = {}
    if len(ids) > 64:
        return "caller limit"
    for side, key in g.SIDES:
        try:
            prism_guard.runner(pair, extra, revisions)
            source = g.Source(pair, change, side, key, extra[side], revisions[side])
        except DECLINE:
            return f"{side}: outside authenticated logging grammar"
        for sid in ids:
            if sid in result:
                continue
            try:
                reconstruct(backwards(g.Caller(source, sid)))
            except DECLINE as exc:
                reason = str(exc) if type(exc) is ValueError else "unresolved call or configuration"
                result[sid] = dict(side=side, reason=reason[:128])
    return result or "no matching bilateral operation"
