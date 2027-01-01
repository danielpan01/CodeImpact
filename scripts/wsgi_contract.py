"""Closed, side-effect-free language for the WebTest prefix, shared by both walks."""

import ast

from scripts.relay_delivery_syntax import body
from scripts.wsgi_sources import (
    dotted,
    immutable,
    lexical,
    method,
    ordinary,
    path_id,
    plain_assignment,
    require,
    site,
)


def registration(src, application, methods, fields):
    """Allow only decorators that append to a fresh, unread registry.

    The callable stored in it is never entered by this proof. Check both
    layers of a decorator factory, including any eager nested decorations.
    """
    p, binding, _, _ = application
    out = []
    for file, fn in src.decorators:
        require(len(fn.decorator_list) <= 4, "decorator stack limit")
        for dec in reversed(fn.decorator_list):
            require(
                file == p
                and isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and dotted(dec.func.value) == binding
                and all(immutable(v) for v in dec.args)
                and all(k.arg and immutable(k.value) for k in dec.keywords),
                "competing decorator",
            )
            maker = methods.get(dec.func.attr)
            require(
                maker
                and not maker.decorator_list
                and maker.args.args
                and not maker.args.kwonlyargs
                and maker.args.args[0].arg == "self",
                "unverified registration",
            )
            require(
                src.bindings[file][binding].lineno < dec.lineno, "registration before application"
            )
            parameters = [arg.arg for arg in maker.args.args[1:]]
            given = parameters[: len(dec.args)] + [k.arg for k in dec.keywords]
            require(
                len(dec.args) <= len(parameters)
                and len(given) == len(set(given))
                and set(given) <= set(parameters)
                and set(parameters[: len(parameters) - len(maker.args.defaults)]) <= set(given)
                and not (maker.args.vararg or maker.args.kwarg or maker.args.posonlyargs),
                "registration arguments",
            )
            nested = [n for n in maker.body if type(n) is ast.FunctionDef]
            require(
                len(nested) == 1
                and not nested[0].decorator_list
                and isinstance(maker.body[-1], ast.Return)
                and dotted(maker.body[-1].value) == nested[0].name,
                "dynamic decorator factory",
            )
            src.defaults(nested[0])
            require(
                len(nested[0].args.args) == 1
                and not (
                    nested[0].args.kwonlyargs
                    or nested[0].args.posonlyargs
                    or nested[0].args.vararg
                    or nested[0].args.kwarg
                ),
                "registration signature",
            )
            for stmt in maker.body[:-1]:
                if stmt is nested[0]:
                    continue
                # Simple normalization of a literal list from decorator arguments.
                require(
                    isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.ListComp),
                    "registration side effect",
                )
                target = plain_assignment(stmt)
                comp = stmt.value
                (g,) = comp.generators
                require(
                    target in {a.arg for a in maker.args.args[1:]}
                    and dotted(g.iter) == target
                    and not g.ifs
                    and not g.is_async
                    and isinstance(comp.elt, ast.Call)
                    and not comp.elt.args
                    and not comp.elt.keywords
                    and dotted(comp.elt.func) == dotted(g.target) + ".lower",
                    "registration loop",
                )
            for stmt in nested[0].body:
                if type(stmt) is ast.FunctionDef:
                    # Delayed wrapper. Only functools.wraps runs here.
                    src.defaults(stmt)
                    for d in stmt.decorator_list:
                        require(
                            isinstance(d, ast.Call)
                            and src.external(application[2], d.func) == "functools.wraps"
                            and len(d.args) == 1
                            and type(d.args[0]) is ast.Name
                            and not d.keywords,
                            "eager wrapper",
                        )
                    continue
                if isinstance(stmt, ast.Return) and type(stmt.value) is ast.Name:
                    continue
                require(
                    isinstance(stmt, ast.Expr) and type(stmt.value) is ast.Call,
                    "registration mutates receiver",
                )
                call = stmt.value
                root, attr, op = dotted(call.func).split(".")
                require(
                    root == "self"
                    and attr in fields
                    and op == "append"
                    and len(call.args) == 1
                    and not call.keywords,
                    "registration alias",
                )
                item = call.args[0]
                if isinstance(item, ast.Call):
                    require(
                        not item.keywords
                        and all(type(x) is ast.Name and x.id != "self" for x in item.args),
                        "registration escape",
                    )
                    cls = src.bindings[application[2]].get(dotted(item.func))
                    ctor = ordinary(cls)["__init__"]
                    require(
                        not ctor.decorator_list
                        and len(ctor.args.args) == len(item.args) + 1
                        and not (
                            ctor.args.kwonlyargs
                            or ctor.args.posonlyargs
                            or ctor.args.kwarg
                            or ctor.args.vararg
                        ),
                        "registration arity",
                    )
                    args = [a.arg for a in ctor.args.args]
                    for line in body(ctor):
                        require(
                            isinstance(line, ast.Assign)
                            and len(line.targets) == 1
                            and type(line.targets[0]) is ast.Attribute
                            and dotted(line.targets[0].value) == args[0]
                            and all(
                                isinstance(
                                    n, (ast.Constant, ast.Name, ast.Load, ast.Attribute, ast.IfExp)
                                )
                                for n in ast.walk(line.value)
                            ),
                            "registered value effects",
                        )
                else:
                    require(type(item) is ast.Name and item.id != "self", "stored application")
            out.extend(
                [
                    site(src, "registration", path_id(p, fn.name), dec),
                    site(
                        src,
                        "register only",
                        path_id(application[2], application[3] + "." + maker.name),
                        maker,
                    ),
                ]
            )
    return out


def app_setup(src, p, cls, allocation):
    """Per-tree immutable facts, copied into each distinct allocation record."""
    key = p, cls, allocation
    if key not in src.initializers:
        rows = initialization(src, p, cls, allocation)
        require(len(rows) < 120, "initialization budget")
        src.initializers[key] = tuple(
            (r["phase"], r["owner"], r["kind"], tuple(r["span"]), r["syntax"]) for r in rows
        )
    return [
        dict(phase=phase, owner=owner, kind=kind, span=list(span), syntax=syntax)
        for phase, owner, kind, span, syntax in src.initializers[key]
    ]


def initialization(src, p, cls, allocation):
    members = ordinary(cls)
    out = []
    fields = set()
    assigned = set()
    if "__init__" in members:
        init, (this,) = method(members, "__init__", 1)
        for s in body(init):
            if isinstance(s, ast.Pass):
                continue
            require(
                isinstance(s, ast.Assign)
                and len(s.targets) == 1
                and type(s.targets[0]) is ast.Attribute
                and dotted(s.targets[0].value) == this
                and s.targets[0].attr not in members
                and not s.targets[0].attr.startswith("__")
                and immutable(s.value),
                "application state or method replacement",
            )
            require(s.targets[0].attr not in assigned, "repeated application field")
            assigned.add(s.targets[0].attr)
            if isinstance(s.value, ast.List) and not s.value.elts:
                fields.add(s.targets[0].attr)
            out.append(site(src, "initialize", path_id(p, cls.name + ".__init__"), s))
    if src.decorators:
        require(all(allocation), "decorator owner unavailable")
        out.extend(registration(src, (*allocation, p, cls.name), members, fields))
    return out


def changed_value(src, p, expr, env):
    """A changed assignment must be evaluable, even if its enclosing call runs."""
    if type(expr) is ast.Constant:
        return
    if isinstance(expr, ast.Call) and dotted(expr.func) == env + ".get":
        require(
            1 <= len(expr.args) <= 2
            and all(isinstance(x, ast.Constant) for x in expr.args)
            and type(expr.args[0].value) is str
            and not expr.keywords,
            "unknown environment read",
        )
        return
    if isinstance(expr, ast.Call):
        require(
            src.external(p, expr.func) == "wsgiref.headers.Headers"
            and len(expr.args) == 1
            and not expr.keywords,
            "unverified field constructor",
        )
        seq = expr.args[0]
        require(
            isinstance(seq, ast.Call)
            and dotted(seq.func) == "list"
            and not seq.keywords
            and len(seq.args) == 1,
            "header list conversion",
        )
        items = seq.args[0]
        require(
            isinstance(items, ast.Call)
            and isinstance(items.func, ast.Attribute)
            and items.func.attr == "items"
            and not (items.args or items.keywords),
            "header dictionary",
        )
        expr = items.func.value
    require(
        isinstance(expr, ast.DictComp) and len(expr.generators) == 1, "unknown changed expression"
    )
    g = expr.generators[0]
    require(
        type(g.target) is ast.Tuple
        and len(g.target.elts) == 2
        and all(type(x) is ast.Name for x in g.target.elts),
        "environment iteration",
    )
    k, v = map(dotted, g.target.elts)
    require(
        k != v
        and not g.is_async
        and dotted(expr.key) == k
        and dotted(expr.value) == v
        and isinstance(g.iter, ast.Call)
        and dotted(g.iter.func) == env + ".items"
        and not (g.iter.args or g.iter.keywords)
        and len(g.ifs) == 1,
        "environment comprehension",
    )
    test = g.ifs[0]
    require(
        type(test) is ast.Call
        and dotted(test.func) == k + ".startswith"
        and not test.keywords
        and len(test.args) == 1
        and type(test.args[0]) is ast.Constant
        and test.args[0].value in ("HTTP", "HTTP_"),
        "unknown header predicate",
    )


def environment(expr, env, method_name, url):
    """The only known scalar keys. No filesystem or runner interaction."""
    if isinstance(expr, ast.Subscript) and dotted(expr.value) == env:
        key = expr.slice
    elif isinstance(expr, ast.Call) and dotted(expr.func) == env + ".get":
        require(
            1 <= len(expr.args) <= 2
            and not expr.keywords
            and all(isinstance(x, ast.Constant) for x in expr.args),
            "unknown environment key",
        )
        key = expr.args[0]
    else:
        return None
    require(isinstance(key, ast.Constant) and type(key.value) is str, "environment key")
    if key.value == "REQUEST_METHOD":
        return method_name
    if key.value == "PATH_INFO":
        return url.partition("?")[0]
    if key.value == "QUERY_STRING":
        return url.partition("?")[2]
    if key.value == "CONTENT_TYPE" and method_name == "POST":
        return "application/x-www-form-urlencoded"
    require(isinstance(expr, ast.Call), "missing environment value")
    return None


def condition(test, this, fields, env, verb, url, bindings):
    require(type(test) is ast.Compare and len(test.ops) == 1, "unknown control flow")
    lhs = test.left
    if isinstance(lhs, ast.Attribute) and dotted(lhs.value) == this:
        value = fields.get(lhs.attr)
    else:
        value = environment(lhs, env, verb, url)
    require(isinstance(value, str), "unverified field read")
    right = test.comparators[0]
    if isinstance(right, ast.Name):
        binding = bindings.get(right.id)
        require(
            type(binding) is ast.Assign and plain_assignment(binding) == right.id, "guard binding"
        )
        right = binding.value
    if isinstance(test.ops[0], (ast.In, ast.NotIn)):
        require(
            isinstance(right, (ast.List, ast.Tuple))
            and all(type(x) is ast.Constant and type(x.value) is str for x in right.elts),
            "unknown membership",
        )
        return (value in [x.value for x in right.elts]) == isinstance(test.ops[0], ast.In)
    require(
        isinstance(test.ops[0], (ast.Eq, ast.NotEq))
        and type(right) is ast.Constant
        and type(right.value) is str,
        "unknown predicate",
    )
    return (value == right.value) == isinstance(test.ops[0], ast.Eq)


def legacy_form(src, p, fn, this, fields):
    """Recognize bounded URL-encoded form parsing or the seekable byte reader."""
    lines = body(fn)

    def stream(v):
        return (
            isinstance(v, ast.Subscript)
            and isinstance(v.value, ast.Attribute)
            and dotted(v.value.value) == this
            and fields.get(v.value.attr) is ENV
            and isinstance(v.slice, ast.Constant)
            and v.slice.value == "wsgi.input"
        )

    if len(lines) == 6 and isinstance(lines[0], ast.Assign) and stream(lines[0].value):
        fp = plain_assignment(lines[0])
        buf = plain_assignment(lines[3])
        require(fp != buf and fp != this and buf != this, "input stream alias")
        spec = (
            f"if not {fp}: return ''\n{fp}.seek(0)\n"
            f"{buf}={fp}.read()\n{fp}.seek(0)\nreturn {buf}.decode()"
        )
        require(
            [ast.dump(x) for x in lines[1:]] == [ast.dump(x) for x in ast.parse(spec).body],
            "stream prefix",
        )
        return "decoded bytes"
    require(len(lines) == 6, "opaque form processing")
    first, second, guard, create, loop, end = lines
    a, b = map(plain_assignment, (first, second))
    require(
        a != b and all(type(n.value) is ast.Dict and not n.value.keys for n in (first, second)),
        "nonlocal form state",
    )
    require(
        type(guard) is ast.If
        and not guard.orelse
        and len(guard.body) == 1
        and not condition(guard.test, this, fields, "", "POST", "/", {}),
        "unverified content type",
    )
    var = plain_assignment(create)
    call = create.value
    require(
        isinstance(call, ast.Call)
        and src.external(p, call.func) == "cgi.FieldStorage"
        and not call.args
        and len(call.keywords) == 2,
        "form decoder",
    )
    kw = {x.arg: x.value for x in call.keywords}
    require(
        stream(kw["fp"])
        and isinstance(kw["environ"], ast.Attribute)
        and dotted(kw["environ"].value) == this
        and fields.get(kw["environ"].attr) is ENV,
        "form source",
    )
    require(
        isinstance(loop, ast.For)
        and not loop.orelse
        and dotted(loop.iter) == var + ".list"
        and isinstance(loop.target, ast.Name)
        and len(loop.body) == 1,
        "unproven form iteration",
    )
    x = loop.target.id
    require(len({x, a, b, var, this}) == 5, "reused form variable")
    branch = loop.body[0]
    require(
        type(branch) is ast.If
        and dotted(branch.test) == x + ".filename"
        and len(branch.orelse) == 1,
        "file-bearing form",
    )
    expected = ast.parse(f"{a}.setdefault({x}.name, {x}.value)").body[0]
    require(
        ast.dump(branch.orelse[0]) == ast.dump(expected)
        and isinstance(end, ast.Return)
        and isinstance(end.value, ast.Tuple)
        and [dotted(z) for z in end.value.elts] == [a, b],
        "unknown form continuation",
    )
    return "form pair"


ENV = object()


def update(src, p, cls, stmt, this, env, fields, verb, url):
    """Check one eager request prefix assignment and return any helper witnesses."""
    require(isinstance(stmt, ast.Assign) and len(stmt.targets) == 1, "request constructor prefix")
    methods = ordinary(cls)
    value = stmt.value
    target = stmt.targets[0]
    names = target.elts if isinstance(target, ast.Tuple) else [target]
    require(
        all(
            isinstance(x, ast.Attribute)
            and dotted(x.value) == this
            and x.attr not in methods
            and not x.attr.startswith("__")
            for x in names
        ),
        "request field ownership",
    )
    val = None
    facts = []
    if isinstance(value, ast.Name) and value.id == env:
        val = ENV
    elif immutable(value):
        val = value.value if type(value) is ast.Constant else None
    elif isinstance(value, ast.Call) and src.external(p, value.func) == "cgi.parse_qs":
        facts.append(
            site(
                src,
                "query parser import",
                path_id(p, "<module>"),
                src.imports[p][dotted(value.func).split(".")[0]][1],
            )
        )
        require(
            len(value.args) == 1
            and not value.keywords
            and isinstance(value.args[0], ast.Attribute)
            and dotted(value.args[0].value) == this
            and fields.get(value.args[0].attr) == url.partition("?")[2],
            "query parsing",
        )
    elif (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Attribute)
        and dotted(value.func.value) == this
    ):
        require(
            verb == "POST" and not value.args and not value.keywords, "unverified parser invocation"
        )
        helper, (receiver,) = method(methods, value.func.attr, 1)
        lexical(helper, src.bindings[p])
        mode = legacy_form(src, p, helper, receiver, fields)
        require(
            (len(names) == 2 and type(target) is ast.Tuple)
            if mode == "form pair"
            else type(target) is ast.Attribute,
            "parser return type",
        )
        facts = [site(src, mode, path_id(p, cls.name + "." + helper.name), helper)]
    else:
        require(isinstance(value, (ast.Call, ast.Subscript)), "unsupported constructor expression")
        if isinstance(value, ast.Call):
            require(dotted(value.func) == env + ".get", "unknown constructor call")
        else:
            require(dotted(value.value) == env, "unknown constructor read")
        val = environment(value, env, verb, url)
    require(
        type(target) is ast.Attribute or (facts and facts[0]["phase"] == "form pair"),
        "ambiguous unpacking",
    )
    for x in names:
        fields[x.attr] = val
    return facts
