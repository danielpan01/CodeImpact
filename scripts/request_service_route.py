"""Source-level callback and effect facts. Nothing here selects a test."""

import ast
from dataclasses import dataclass

from scripts.relay_delivery_syntax import body
from scripts.request_service_config import constructor, field_write
from scripts.request_service_syntax import (
    declaration,
    exact,
    kw,
    one_statement,
    simple_name,
    string,
)
from scripts.wsgi_sources import (
    Open,
    dotted,
    lexical,
    ordinary,
    path_id,
    plain_assignment,
    require,
    site,
)


def definition(index, line, step, name):
    local = line.local.get((step.owner, name))
    if local:
        require(local.lineno < step.node.lineno, "callback used before definition")
        return step.path, local, step.owner + "." + name
    p, fn = index.resolve(step.path, name)
    return p, fn, path_id(p, fn.name)


def value(index, line, step, node):
    """Only inert values from this lexical scope may enter argument binding."""
    if type(node) is ast.Constant and type(node.value) in {str, int, bool, type(None)}:
        return
    if type(node) is ast.Lambda:
        require(
            not node.args.defaults
            and not node.args.kw_defaults
            and not any(isinstance(v, ast.Yield) for v in ast.walk(node)),
            "lazy factory",
        )
        return
    if type(node) is ast.Name:
        _, cls, _ = definition(index, line, step, node.id)
        require(type(cls) is ast.ClassDef, "opaque argument")
        return
    require(
        type(node) is ast.Call
        and not node.keywords
        and all(type(v) is ast.Constant for v in node.args),
        "unknown argument creation",
    )
    _, cls, _ = definition(index, line, step, simple_name(node.func))
    constructor(cls, len(node.args))


def service_values(index, line, step, fn):
    x = step.node
    fields = [v.arg for v in fn.args.args[1:]]
    require(0 < len(x.args) <= len(fields), "provider arguments")
    opts = kw(x, fields[len(x.args) :])
    for k, v in list(zip(fields, x.args, strict=False)) + list(opts.items()):
        require(
            type(v) is not ast.Constant or k == fields[-1] and type(v.value) is str,
            "dynamic provider name",
        )
        value(index, line, step, v)


@dataclass(frozen=True)
class Callback:
    owner: str
    file: str
    fn: ast.FunctionDef
    request: str
    receiver: str | None
    forwarding: tuple
    args: tuple
    keywords: tuple


def callback(index, line, step):
    x = step.node
    (expr,) = x.args
    if step.kind == "root":
        require(not x.keywords and type(expr) is ast.Name, "dynamic root")
    else:
        options = kw(x, {"name", "renderer", "context"})
        if "renderer" in options:
            require(string(options["renderer"]) == "string", "unknown renderer")
        if "context" in options:
            cls = index.bindings[step.path][simple_name(options["context"])]
            constructor(cls, 0)
    if type(expr) is ast.Name:
        p, fn, owner = definition(index, line, step, expr.id)
        args = declaration(fn, len(fn.args.args))
        require(len(args) == 1 or (step.kind == "view" and len(args) == 2), "callback arity")
        return Callback(owner, p, fn, args[-1], None, (), (), ())
    require(type(expr) is ast.Call, "view construction")
    p, cls, owner = definition(index, line, step, simple_name(expr.func))
    methods = ordinary(cls)
    fn = methods["__call__"]
    this, req = declaration(fn, 2)
    init = methods["__init__"]
    a = init.args
    require(
        not init.decorator_list and len(a.args) == 1 and a.vararg and a.kwarg and not a.defaults,
        "variadic view constructor",
    )
    names = {}
    for stmt in body(init):
        key = field_write(stmt, a.args[0].arg)
        require(key not in methods and key not in names, "forwarding field override")
        names[key] = simple_name(stmt.value)
    require(
        len(names) == 2 and set(names.values()) == {a.vararg.arg, a.kwarg.arg},
        "incomplete view fields",
    )
    inverse = {v: k for k, v in names.items()}
    for v in [*expr.args, *[k.value for k in expr.keywords]]:
        value(index, line, step, v)
    return Callback(
        owner + ".__call__",
        p,
        fn,
        req,
        this,
        (inverse[a.vararg.arg], inverse[a.kwarg.arg]),
        tuple(expr.args),
        tuple(expr.keywords),
    )


def view_key(x):
    options = kw(x.node, {"context", "name", "renderer"})
    return (
        path_id(x.path, simple_name(options["context"])) if "context" in options else None,
        string(options["name"]) if "name" in options else "",
    )


def resource(index, p, fn):
    stmt = one_statement(fn)
    require(type(stmt) is ast.Return and type(stmt.value) is ast.Call, "unknown traversal")
    ctor = stmt.value
    name = simple_name(ctor.func)
    exact(ctor, name, 0)
    cls = index.bindings[p][name]
    constructor(cls, 0)
    require("__init__" not in ordinary(cls), "resource initialization effects")
    return cls


def descend(index, cb, url):
    """Return the exact traversal witnesses, final context and residual view name."""
    path = url.split("?", 1)[0]
    parts = path.strip("/").split("/") if path != "/" else []
    require(len(parts) <= 3, "path depth")
    if cb is None:
        require(not parts, "default root traversal")
        return [], None, ""
    lexical(cb.fn, index.bindings[cb.file])
    cls = resource(index, cb.file, cb.fn)
    trace = [site(index, "root result", cb.owner, one_statement(cb.fn))]
    while parts and "__getitem__" in ordinary(cls):
        next_fn = ordinary(cls)["__getitem__"]
        declaration(next_fn, 2)
        lexical(next_fn, index.bindings[cb.file])
        trace.append(site(index, "traversal", path_id(cb.file, cls.name + ".__getitem__"), next_fn))
        cls = resource(index, cb.file, next_fn)
        parts.pop(0)
    require(len(parts) <= 1, "unresolved subpath")
    return trace, path_id(cb.file, cls.name), parts[0] if parts else ""


def access(index, line, step, cb):
    """The first non-local operation must read on the supplied request."""
    lexical(cb.fn, index.bindings[cb.file])
    aliases = {cb.request}
    taken = {a.arg for a in cb.fn.args.args}
    events = []
    for s in body(cb.fn):
        if type(s) is ast.Assign:
            (dest,) = s.targets
            if type(dest) is ast.Subscript:
                name = simple_name(dest.value)
                flag = line.flags[step.owner, name]
                require(
                    cb.owner.startswith(step.owner + ".")
                    and flag.lineno < cb.fn.lineno
                    and name not in taken
                    and not any(
                        type(n) is ast.Name and type(n.ctx) is ast.Store and n.id == name
                        for n in ast.walk(cb.fn)
                    )
                    and type(dest.slice) is ast.Constant
                    and type(dest.slice.value) is int
                    and dest.slice.value == 0
                    and type(s.value) is ast.Constant
                    and s.value.value is True,
                    "nonlocal mutation",
                )
                events.append(site(index, "local flag", cb.owner, s))
                continue
            if isinstance(s.value, ast.Name) and s.value.id in aliases:
                key = plain_assignment(s)
                require(key not in taken, "request alias rebound")
                aliases.add(key)
                taken.add(key)
                events.append(site(index, "request alias", cb.owner, s))
                continue
        require(type(s) in (ast.Return, ast.Expr, ast.Assign), "callback branch or exit")
        expr = s.value
        if isinstance(expr, ast.Attribute):
            attr = expr
        elif type(expr) is ast.Call and type(expr.func) is ast.Attribute:
            attr = expr.func
            if isinstance(attr.value, ast.Attribute):
                attr = attr.value
        else:
            raise Open("no first request access")
        require(simple_name(attr.value) in aliases, "other request or prior effect")
        return events, expr, attr
    raise Open("no callback invocation")


def arguments(index, line, step, cb, call, fn):
    if cb.receiver:
        (args,) = call.args
        (opts,) = call.keywords
        require(
            type(args) is ast.Starred
            and opts.arg is None
            and dotted(args.value) == cb.receiver + "." + cb.forwarding[0]
            and dotted(opts.value) == cb.receiver + "." + cb.forwarding[1],
            "wrong forwarded arguments",
        )
        supplied, options = cb.args, cb.keywords
    else:
        supplied, options = call.args, call.keywords
        for node in (*supplied, *[o.value for o in options]):
            require(cb.file == step.path or type(node) is ast.Constant, "foreign argument scope")
            value(index, line, step, node)
    names = [v.arg for v in fn.args.args]
    bound = names[: 1 + len(supplied)] + [o.arg for o in options]
    require(
        len(supplied) < len(names)
        and len(set(names)) == len(names)
        and len(set(bound)) == len(bound)
        and set(bound) <= set(names)
        and set(names[: len(names) - len(fn.args.defaults)]) <= set(bound)
        and not fn.args.vararg
        and not fn.args.kwarg,
        "lookup argument binding",
    )
    return bound


def property_read(index, reg):
    """Only an optional marker/default-context check can precede the read."""
    fn = reg.fn
    names = index.bindings[reg.path]
    lexical(fn, names)
    req = fn.args.args[0].arg
    lines = body(fn)
    for default in fn.args.defaults:
        if type(default) is ast.Name:
            node = names[default.id]
            require(
                node.lineno < fn.lineno
                and (
                    type(node) is ast.Assign
                    and type(node.value) is ast.Call
                    or index.external(reg.path, default) == "zope.interface.Interface"
                ),
                "unverified method default",
            )
    if len(lines) == 2:
        guard = lines[0]
        require(type(guard) is ast.If and not guard.orelse, "unknown lookup branch")
        pred = guard.test
        require(
            type(pred) is ast.Compare and len(pred.ops) == 1 and type(pred.ops[0]) is ast.Is,
            "context guard",
        )
        marker = simple_name(pred.comparators[0])
        arg = simple_name(pred.left)
        defaults = dict(
            zip(
                [a.arg for a in fn.args.args][-len(fn.args.defaults) :],
                fn.args.defaults,
                strict=True,
            )
        )
        require(
            simple_name(defaults[arg]) == marker and type(names[marker]) is ast.Assign,
            "sentinel identity",
        )
        (s,) = guard.body
        require(plain_assignment(s) == arg and arg != req, "request replacement")
        obj, key, default = exact(s.value, "getattr", 3)
        require(
            simple_name(obj) == req and string(key) == "context" and literal_none(default),
            "context read",
        )
    require(len(lines) in (1, 2) and type(lines[-1]) is ast.Return, "getter use")
    x = lines[-1].value
    if type(x) is ast.Call:
        require(type(x.func) is ast.Attribute, "missing receiver")
        x = x.func.value
    require(type(x) is ast.Attribute and simple_name(x.value) == req, "unrelated cached receiver")
    return x


def literal_none(node):
    return type(node) is ast.Constant and node.value is None
