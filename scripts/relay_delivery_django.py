"""Legacy Django Client, literal URL patterns and settings-bound two-field authentication."""

import ast
import re

from scripts.relay_delivery_syntax import (
    Route,
    assignment,
    body,
    call,
    declaration,
    dotted,
    imports,
    literal,
    mapping,
    name,
    need,
    params,
    put,
    sent,
    unique,
)

MIDDLEWARE = {
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
}


def configuration(index, trace):
    conf = index.load(index.conf)
    env = imports(conf)
    need(
        all(
            env[key] == origin
            for key, origin in (
                ("os", "os"),
                ("django", "django"),
                ("settings", "django.conf.settings"),
            )
        )
    )
    fn = unique(n for n in body(conf) if not isinstance(n, (ast.Import, ast.ImportFrom)))
    need(fn.name == "pytest_configure")
    params(fn, 0)
    guard, initialize = body(fn)
    need(
        isinstance(guard, ast.If)
        and not guard.orelse
        and ast.unparse(guard.test) == "not settings.configured"
    )
    binding = unique(guard.body)
    need(ast.unparse(put(binding)) == "os.environ['DJANGO_SETTINGS_MODULE']")
    need(isinstance(initialize, ast.Try) and not (initialize.orelse or initialize.finalbody))
    call(sent(unique(initialize.body)), "django.setup")
    caught = unique(initialize.handlers)
    need(name(caught.type) == "AttributeError" and isinstance(unique(caught.body), ast.Pass))
    trace.application = literal(binding.value)
    path, app = index.module(trace.application)
    trace.at("settings", index.conf + "::" + fn.name, binding)
    trace.at("setup", index.conf + "::" + fn.name, initialize.body[0].value)
    for n in body(app):
        need(
            isinstance(n, ast.Assign)
            and not any(
                isinstance(v, (ast.Call, ast.Attribute, ast.Subscript)) for v in ast.walk(n.value)
            )
        )
    keys = {name(put(n)) for n in body(app)}
    need(
        keys.isdisjoint(
            {
                "FORCE_SCRIPT_NAME",
                "SECURE_SSL_REDIRECT",
                "MIDDLEWARE",
                "TEST_RUNNER",
                "ABSOLUTE_URL_OVERRIDES",
            }
        )
    )
    root = assignment(app, "ROOT_URLCONF")
    middleware = assignment(app, "MIDDLEWARE_CLASSES")
    need(isinstance(middleware.value, (ast.List, ast.Tuple)))
    names = [literal(a) for a in middleware.value.elts]
    need(set(names) <= MIDDLEWARE and len(set(names)) == len(names))
    trace.at("middleware", path + "::<module>", middleware)
    trace.at("URL configuration", path + "::<module>", root)
    return keys, literal(root.value)


def request(index, trace, path, module, cls, fn):
    env = imports(module)
    need(env[name(unique(cls.bases))] == "django.test.TestCase" and not cls.keywords)
    need(
        all(
            dotted(d) == "pytest.mark.django_db" and env["pytest"] == "pytest"
            for d in cls.decorator_list
        )
    )
    need(all(isinstance(n, (ast.Import, ast.ImportFrom, ast.ClassDef)) for n in body(module)))
    need(
        all(
            isinstance(n, ast.FunctionDef)
            and not n.decorator_list
            and (n.name == "setUp" or n.name.startswith("test_"))
            for n in body(cls)
        )
    )
    setup = declaration(cls, "setUp")
    (obj,) = params(setup, 1)
    prefix = body(setup)
    attrs = set()
    for stmt in prefix:
        target = put(stmt)
        need(name(target.value) == obj and target.attr not in attrs)
        attrs.add(target.attr)
        value = stmt.value
        if stmt is prefix[-1]:
            call(value)
            need(env[name(value.func)] == "django.test.client.Client")
            client = target.attr
            trace.at("client", path + "::" + cls.name + ".setUp", value)
        elif isinstance(value, ast.Dict):
            need(all(name(v.value) == obj and v.attr in attrs for v in mapping(value).values()))
        elif isinstance(value, ast.Call):
            need(dotted(value.func).endswith(".objects.create_user") and not value.keywords)
            need(all(name(a.value) == obj and a.attr in attrs for a in value.args))
        else:
            literal(value)
    (self,) = params(fn, 1)
    fields = {}
    payloads = set()
    tokens = set()
    for stmt in body(fn):
        need(isinstance(stmt, (ast.Expr, ast.Assign)))
        val = stmt.value
        if (
            isinstance(val, ast.Call)
            and isinstance(val.func, ast.Attribute)
            and isinstance(val.func.value, ast.Attribute)
        ):
            send = val
            break
        dest = put(stmt)
        if isinstance(dest, ast.Subscript):
            need(name(dest.value) in payloads and type(literal(dest.slice)) is str)
            literal(val)
            continue
        key = name(dest)
        need(key not in {self, *fields, *tokens, *payloads, *env})
        if isinstance(val, ast.Constant):
            fields[key] = literal(val)
        elif isinstance(val.func.value, ast.Constant):
            call(val, None, 1)
            pattern = literal(val.func.value)
            need(val.func.attr == "format" and re.fullmatch(r"[a-zA-Z0-9_-]+ \{0?\}", pattern))
            need(name(val.args[0]) in tokens)
            fields[key] = pattern.partition(" ")[0] + " token"
            trace.at("format header", trace.test, val)
        else:
            call(val, None, 1)
            utility = env[name(val.func.value)]
            source, tree = index.module(utility)
            factory = declaration(tree, val.func.attr)
            (arg,) = params(factory, 1)
            if isinstance(val.args[0], ast.Attribute):
                need(name(val.args[0].value) == self and val.args[0].attr in attrs)
                need(
                    isinstance(body(factory)[-1], ast.Return)
                    and isinstance(body(factory)[-1].value, ast.Dict)
                )
                need(
                    not any(
                        isinstance(n, (ast.Yield, ast.YieldFrom, ast.Raise))
                        or isinstance(n, ast.Return)
                        and n is not body(factory)[-1]
                        for n in ast.walk(factory)
                    )
                )
                payloads.add(key)
            else:
                need(name(val.args[0]) in payloads)
                use, ret = body(factory)
                need(isinstance(use, ast.ImportFrom) and isinstance(ret, ast.Return))
                convert = ret.value
                call(convert, None, 1)
                need(convert.func.attr == "decode" and literal(convert.args[0]) == "utf-8")
                encode = convert.func.value
                need(dotted(encode.func) == "jwt.encode" and imports(tree)["jwt"] == "jwt")
                need(name(encode.args[0]) == arg and not encode.keywords)
                need(all(isinstance(v, ast.Attribute) for v in encode.args[1:]))
                tokens.add(key)
                trace.at("token encoding", source + "::" + factory.name, encode)
    else:
        raise ValueError("no request")
    kwargs = call(send, None, 1, {"content_type", "HTTP_AUTHORIZATION"})
    if "content_type" in kwargs:
        need(type(literal(kwargs["content_type"])) is str)
    header = kwargs["HTTP_AUTHORIZATION"]
    trace.header = literal(header) if isinstance(header, ast.Constant) else fields[name(header)]
    trace.receivers.append((self + "." + client, dotted(send.func.value)))
    trace.route = literal(send.args[0])
    trace.method = send.func.attr
    trace.at("request", trace.test, send)


def route(index, trace, root):
    path, registry = index.module(root)
    env = imports(registry)
    patterns = assignment(registry, "urlpatterns")
    need(all(n is patterns or isinstance(n, (ast.Import, ast.ImportFrom)) for n in body(registry)))
    rows = patterns.value
    need(env[name(rows.func)] == "django.conf.urls.patterns")
    need(not rows.keywords and literal(rows.args[0]) == "")
    matches = []
    for pair in rows.args[1:]:
        need(isinstance(pair, ast.Tuple))
        pattern, provider = pair.elts
        raw = literal(pattern)
        need(re.fullmatch(r"\^[A-Za-z0-9_/-]*\$", raw))
        url = "/" + raw[1:-1]
        if isinstance(provider, ast.Call):
            call(provider)
            need(provider.func.attr == "as_view")
            view = env[name(provider.func.value)]
            if trace.route == url:
                matches.append((view, pair))
        else:
            need(type(literal(provider)) is str)
        trace.endpoints.append((url, isinstance(provider, ast.Call)))
    target, row = unique(matches)
    trace.at("URL match", path + "::<module>", row)
    module, key = target.rsplit(".", 1)
    source, tree = index.module(module)
    view = declaration(tree, key, ast.ClassDef)
    scope = imports(tree)
    need(not (view.keywords or view.decorator_list))
    mixin, base = view.bases
    need(scope[name(base)] == "django.views.generic.View")
    for method in body(view):
        params(method)
        need(method.name in {"get", "post", "put", "delete", "head", "patch"})
        need(method.name not in trace.allowed)
        trace.allowed.add(method.name)
    trace.at("view", source + "::" + view.name, view)
    return scope[name(mixin)]


def header_source(index, trace, full):
    key, symbol = full.rsplit(".", 1)
    path, module = index.module(key)
    fn = declaration(module, symbol)
    (obj,) = params(fn, 1)
    read, convert, ret = body(fn)
    token = name(put(read))
    need(ast.unparse(read.value) == f"{obj}.META.get('HTTP_AUTHORIZATION', b'')")
    need(isinstance(convert, ast.If) and not convert.orelse)
    need(ast.unparse(convert.test) == f"isinstance({token}, type(''))")
    encode = unique(convert.body)
    need(
        name(put(encode)) == token and ast.unparse(encode.value) == f"{token}.encode('iso-8859-1')"
    )
    need(isinstance(ret, ast.Return) and name(ret.value) == token)
    trace.at("header read", path + "::" + symbol, read.value)


def authenticate(index, trace, full):
    mod, key = full.rsplit(".", 1)
    path, tree = index.module(mod)
    scope = imports(tree)
    mixin = declaration(tree, key, ast.ClassDef)
    need(name(unique(mixin.bases)) == "object" and not (mixin.keywords or mixin.decorator_list))
    members = set()
    for stmt in body(mixin):
        if isinstance(stmt, ast.FunctionDef):
            params(stmt, variadic=True)
            slot = stmt.name
        else:
            slot = name(put(stmt))
            literal(stmt.value)
        need(
            slot not in members
            and slot not in {"as_view", "__init__", "__new__", "__getattribute__"}
        )
        members.add(slot)
    dispatch = declaration(mixin, "dispatch")
    obj, req = params(dispatch, 2, variadic=True)
    guarded = body(dispatch)[0]
    need(isinstance(guarded, ast.Try))
    first = guarded.body[0]
    put(first)
    invoke = first.value
    call(invoke, None, 1)
    need(name(invoke.func.value) == obj and name(invoke.args[0]) == req)
    owner = path + "::" + key + "."
    trace.at("dispatch", owner + "dispatch", invoke)
    method = declaration(mixin, invoke.func.attr)
    _, req = params(method, 2)
    read, scheme, check, arity, try_decode, *_ = body(method)
    auth = name(put(read))
    split = read.value
    call(split)
    need(split.func.attr == "split")
    get = split.func.value
    call(get, None, 1)
    need(name(get.args[0]) == req)
    header_source(index, trace, scope[name(get.func)])
    prefix = name(put(scheme))
    need(len({*params(method, 2), auth, prefix}) == 4)
    call(scheme.value)
    need(scheme.value.func.attr == "lower")
    field = scheme.value.func.value
    settings = name(field.value)
    need(isinstance(check, ast.If) and not check.orelse and isinstance(arity, ast.If))
    second = unique(arity.orelse)
    need(isinstance(second, ast.If) and not second.orelse)
    # The conversion is a Django string coercion, not an arbitrary predicate.
    convert = check.test.values[1].left.func
    compat, convert_name = scope[name(convert)].rsplit(".", 1)
    need(convert_name == "smart_text")
    helpers = index.by_path[index.modules[compat]]
    # Only the explicit try/import branch and its named fallback may bind the coercion.
    for n in body(helpers):
        need(isinstance(n, ast.Try) and not n.finalbody)
        need(all(isinstance(a, (ast.Import, ast.ImportFrom)) for a in n.body))
        for arm in n.handlers:
            need(
                name(arm.type) == "ImportError"
                and all(isinstance(a, (ast.Import, ast.ImportFrom)) for a in arm.body)
            )
        for stmt in n.orelse:
            need(isinstance(stmt, ast.Assign) and name(put(stmt)) != "smart_text")
            call(stmt.value, "get_user_model")
    bindings = [
        n
        for n in ast.walk(helpers)
        if isinstance(n, ast.alias) and (n.asname or n.name) == "smart_text"
    ]
    need([n.name for n in bindings] == ["smart_text", "smart_unicode"])
    need(
        any(
            isinstance(n, ast.ImportFrom)
            and n.module == "django.utils.encoding"
            and any(a.name == "smart_text" and not a.asname for a in n.names)
            for n in ast.walk(helpers)
        )
    )
    need(ast.unparse(check.test) == f"not {auth} or {name(convert)}({auth}[0].lower()) != {prefix}")
    need(
        ast.unparse(arity.test) == f"len({auth}) == 1"
        and ast.unparse(second.test) == f"len({auth}) > 2"
    )
    need(all(isinstance(branch.body[-1], ast.Raise) for branch in (check, arity, second)))
    need(isinstance(try_decode, ast.Try))
    assignment_node = try_decode.body[0]
    put(assignment_node)
    handler = assignment_node.value
    call(handler, None, 1)
    need(ast.unparse(handler.args[0]) == auth + "[1]")
    owner += method.name
    trace.at("scheme check", owner, check.test)
    trace.at("missing credentials", owner, arity.test)
    trace.at("excess credentials", owner, second.test)
    trace.at("invoke handler", owner, handler)
    configured = assignment(tree, name(handler.func))
    need(name(configured.value.value) == settings)
    trace.at("handler binding", path + "::<module>", configured)
    return scope[settings], field.attr, configured.value.attr


def resolve(index, trace, keys, cfg, scheme, target):
    path, tree = index.module(cfg)
    env = imports(tree)
    need(env["settings"] == "django.conf.settings")

    def default(field):
        entry = assignment(tree, field)
        call(entry.value, "getattr", 3)
        obj, key, value = entry.value.args
        need(name(obj) == "settings" and literal(key) == field and field not in keys)
        trace.at("default", path + "::<module>", entry)
        return value

    trace.scheme = literal(default(scheme))
    loader = default(target)
    call(loader, None, 1)
    module, key = env[name(loader.func)].rsplit(".", 1)
    p, utilities = index.module(module)
    fn = declaration(utilities, key)
    (value,) = params(fn, 1)
    guarded = unique(body(fn))
    need(isinstance(guarded, ast.Try) and not guarded.finalbody)
    parts, unpack, download, ret = guarded.body
    names = name(put(parts))
    need(ast.unparse(parts.value) == f"{value}.split('.')")
    a, b = put(unpack).elts
    need(ast.unparse(unpack.value) == f"('.'.join({names}[:-1]), {names}[-1])")
    loaded = name(put(download))
    need(len({value, names, name(a), name(b), loaded}) == 5)
    call(download.value, "importlib.import_module", 1)
    need(imports(utilities)["importlib"] == "importlib" and name(download.value.args[0]) == name(a))
    need(isinstance(ret, ast.Return) and ast.unparse(ret.value) == f"getattr({loaded}, {name(b)})")
    trace.at("import callback", p + "::" + key, ret.value)
    return literal(loader.args[0])


def entry(index, trace, target, cfg):
    module, key = target.rsplit(".", 1)
    p, tree = index.module(module)
    fn = declaration(tree, key)
    (token,) = params(fn, 1)
    use, *prefix, ret = body(fn)
    need(isinstance(use, ast.ImportFrom) and isinstance(ret, ast.Return))
    settings = unique(local for local, source in imports(fn).items() if source == cfg)
    locals = {token}

    def simple(v):
        need(
            isinstance(v, ast.Constant)
            or isinstance(v, ast.Name)
            and v.id in locals
            or isinstance(v, ast.Attribute)
            and name(v.value) == settings
        )

    for stmt in prefix:
        k = name(put(stmt))
        need(k not in {token, settings, "jwt"})
        for item in mapping(stmt.value).values():
            simple(item)
        locals.add(k)
    op = ret.value
    need(isinstance(op, ast.Call) and imports(tree)[name(op.func.value)] == "jwt")
    need(op.func.attr == "decode" and name(op.args[0]) == token)
    need(
        None not in {kw.arg for kw in op.keywords}
        and len({kw.arg for kw in op.keywords}) == len(op.keywords)
    )
    for v in op.args + [kw.value for kw in op.keywords]:
        simple(v)
    trace.at("decode operation", p + "::" + key, op)


def extract(index, sid):
    path, module, cls, fn = index.caller(sid)
    need(cls is not None)
    trace = Route("django", sid)
    trace.at("test", sid, fn)
    keys, root = configuration(index, trace)
    request(index, trace, path, module, cls, fn)
    view = route(index, trace, root)
    cfg, scheme, handler = authenticate(index, trace, view)
    entry(index, trace, resolve(index, trace, keys, cfg, scheme, handler), cfg)
    return trace
