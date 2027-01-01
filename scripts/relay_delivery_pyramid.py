"""Pyramid configurator, explicit included policy factory and WebTest client."""

import ast

from scripts.relay_delivery_syntax import (
    Route,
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


def fixture(index, parameter, trace):
    conf = index.load(index.conf)
    env = imports(conf)
    need(env.get("pytest") == "pytest" and env.get("pyramid") == "pyramid")
    need(
        any(
            isinstance(n, ast.Import) and ast.unparse(n) == "import pyramid.testing"
            for n in body(conf)
        )
    )
    fn = unique(n for n in body(conf) if not isinstance(n, (ast.Import, ast.ImportFrom)))
    params(fn, 0, decorated=True)
    need(
        fn.name == parameter
        and dotted(unique(fn.decorator_list)) in ("pytest.fixture", "pytest.yield_fixture")
    )
    create, include, supply, *tail = body(fn)
    cfg = name(put(create))
    opts = call(create.value, "pyramid.testing.setUp", allowed={"settings", "autocommit"})
    need(literal(opts["autocommit"]) is False and cfg not in env)
    values = mapping(opts["settings"]) if "settings" in opts else {}
    call(sent(include), cfg + ".include", 1)
    package = literal(include.value.args[0])
    need(isinstance(supply, ast.Expr) and isinstance(supply.value, ast.Yield))
    trace.receivers.append((cfg, name(supply.value.value)))
    if tail:
        call(sent(unique(tail)), "pyramid.testing.tearDown")
    owner = index.conf + "::" + fn.name
    trace.at("configure", owner, create.value)
    trace.at("include", owner, include.value)
    trace.at("fixture yield", owner, supply.value)
    return package, values


def client(trace, fn, module, package, target, values):
    (config,) = params(fn, 1)
    env = imports(module)
    need(env.get("webtest") == "webtest" and config not in env)
    need(all(isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)) for n in body(module)))
    need(
        not any(
            n.decorator_list or n.name in {config, "setUpModule"}
            for n in body(module)
            if isinstance(n, ast.FunctionDef)
        )
    )
    bound = set(env) | {config}
    defs = set()
    imported = {}
    seq = iter(body(fn))

    def local(key):
        need(key not in bound and key not in ("Exception", "object"))
        bound.add(key)

    for stmt in seq:
        if isinstance(stmt, ast.ImportFrom):
            need(stmt.module == package and not stmt.level)
            for item in stmt.names:
                key = item.asname or item.name
                local(key)
                imported[key] = item.name
            continue
        if isinstance(stmt, ast.FunctionDef):
            params(stmt, 1)
            local(stmt.name)
            defs.add(stmt.name)
            continue
        if isinstance(stmt, ast.ClassDef):
            need(
                not (stmt.decorator_list or stmt.keywords)
                and name(unique(stmt.bases)) == "Exception"
                and isinstance(unique(body(stmt)), ast.Pass)
            )
            local(stmt.name)
            continue
        if isinstance(stmt, ast.Assign):
            key = name(put(stmt))
            val = stmt.value
            if isinstance(val, ast.Call) and dotted(val.func) in {
                "webtest.TestApp",
                config + ".make_wsgi_app",
            }:
                break
            local(key)
            if isinstance(val, ast.List):
                need(all(name(v) in bound for v in val.elts))
            else:
                call(val)
                cls = declaration(target, imported[name(val.func)], ast.ClassDef)
                need(name(unique(cls.bases)) == "Exception" and not body(cls))
            continue
        invoke = sent(stmt)
        if isinstance(invoke.func, ast.Name):
            # An explicit exception-marking helper on the local exception type.
            helper = declaration(target, imported[name(invoke.func)])
            params(helper, 1)
            call(invoke, None, 1)
            need(name(invoke.args[0]) in bound)
            need(isinstance(unique(body(helper)), ast.If))
            need(
                not any(
                    isinstance(n, ast.Call)
                    and dotted(n.func)
                    not in {
                        "isinstance",
                        "issubclass",
                        "inspect.isclass",
                        "classImplements",
                        "alsoProvides",
                        "ValueError",
                    }
                    for n in ast.walk(helper)
                )
            )
            continue
        need(name(invoke.func.value) == config)
        if invoke.func.attr == "add_settings":
            call(invoke, None, 1)
            updates = mapping(invoke.args[0])
            values.update(updates)
            trace.at("settings override", trace.test, invoke)
        else:
            method = invoke.func.attr
            need(method in {"add_view", "add_exception_view", "add_subscriber"})
            need(len(invoke.args) == (2 if method == "add_subscriber" else 1))
            need(name(invoke.args[0]) in defs)
            need(all(name(a) in imported for a in invoke.args[1:]))
            attrs = {kw.arg for kw in invoke.keywords}
            need(None not in attrs and len(attrs) == len(invoke.keywords))
            for kw in invoke.keywords:
                need(isinstance(kw.value, ast.Constant) or name(kw.value) in imported)
    else:
        raise ValueError("no application construction")
    # Either wrap the newly built app inline or keep its exact latest local binding.
    if dotted(val.func) == "webtest.TestApp":
        wrapper = val
        build = unique(val.args)
        wrapped = key
        local(key)
    else:
        build = val
        local(key)
        wrapper_stmt = next(seq, None)
        wrapper = wrapper_stmt.value
        wrapped = name(put(wrapper_stmt))
        if wrapped != key:
            local(wrapped)
        trace.receivers.append((key, name(unique(wrapper.args))))
    call(build, config + ".make_wsgi_app")
    call(wrapper, "webtest.TestApp", 1)
    trace.application = trace.test + "::" + wrapped
    trace.at("build and commit", trace.test, build)
    req = next(seq, None)
    if isinstance(req, ast.With):
        need(env.get("pytest") == "pytest")
        item = unique(req.items)
        need(item.optional_vars is None)
        call(item.context_expr, "pytest.raises", 1)
        need(name(item.context_expr.args[0]) == "Exception")
        req = unique(req.body)
    need(isinstance(req, (ast.Expr, ast.Assign)))
    send = req.value
    call(send, None, 1)
    trace.receivers.append((wrapped, name(send.func.value)))
    trace.method = send.func.attr
    trace.route = literal(send.args[0])
    # A router execution policy runs before any view predicate is consulted.
    trace.allowed = {"get", "post", "put", "delete", "patch", "head"}
    trace.endpoints = [(trace.route, True)]
    return wrapper, send, defs


def config_values(config, settings, prefix, values, defs):
    """Establish positive integer settings and optional direct or dotted callback values."""
    resolved = {}
    for stmt in prefix:
        key = put(stmt)
        val = stmt.value
        if isinstance(key, ast.Subscript):
            need(name(key.value) == settings and literal(key.slice) in values)
            need(values[literal(key.slice)] == resolved[name(val)])
            continue
        dst = name(key)
        need(dst not in {config, settings, "int"})
        if isinstance(val.func, ast.Name):
            call(val, "int", 1)
            alt = val.args[0]
            need(isinstance(alt, ast.BoolOp) and isinstance(alt.op, ast.Or))
            getter, default = alt.values
            call(getter, settings + ".get", 1)
            k = literal(getter.args[0])
            value = literal(values[k]) if k in values else literal(default)
            need(type(value) is int and value > 0)
            resolved[dst] = value
            values[k] = value
        elif dotted(val.func) == config + ".maybe_dotted":
            call(val, None, 1)
            need(name(val.args[0]) == dst and dst in resolved)
        else:
            call(val, settings + ".get", 1)
            k = literal(val.args[0])
            if k in values:
                need(name(values[k]) in defs)
            resolved[dst] = None
    need(all(type(v) is int or isinstance(v, ast.Name) and v.id in defs for v in values.values()))
    return resolved


def policy(trace, source, tree, values, defs):
    include = declaration(tree, "includeme")
    (config,) = params(include, 1)
    statements = list(body(include))
    settings = None
    prefix = []
    if isinstance(statements[0], ast.Assign):
        first = statements.pop(0)
        settings = name(put(first))
        call(first.value, config + ".get_settings")
        need(settings != config)
    while (
        isinstance(statements[0], ast.Expr)
        and dotted(sent(statements[0]).func) == config + ".add_view_predicate"
    ):
        register = sent(statements.pop(0))
        call(register, None, 2)
        need(type(literal(register.args[0])) is str)
        declaration(tree, name(register.args[1]), ast.ClassDef)
    owner = source + "::" + include.name
    trace.at("inclusion", owner, include)
    if isinstance(statements[0], ast.FunctionDef):
        install, action = statements
        params(install, 0)
        need(install.name not in {config, settings})
        deferred = sent(action)
        opts = call(deferred, config + ".action", 2, {"order"})
        need(literal(deferred.args[0]) is None and name(deferred.args[1]) == install.name)
        need(imports(tree)[name(opts["order"])] == "pyramid.config.PHASE1_CONFIG")
        trace.at("deferred registration", owner, deferred)
        owner += "." + install.name
        statements = body(install)
    final = sent(statements[-1])
    call(final, config + ".set_execution_policy", 1)
    arg = final.args[0]
    if isinstance(arg, ast.Name):
        *prefix, made, _ = statements
        need(name(put(made)) == arg.id and arg.id != config)
        factory = made.value
    else:
        need(len(statements) == 1)
        factory = arg
    need(not prefix or settings is not None)
    actual = config_values(config, settings, prefix, values, defs)
    maker = declaration(tree, name(factory.func))
    keys = params(maker, defaults=True)
    need(maker.name not in {config, settings, *actual})
    need(len(factory.args) <= len(keys))
    kwargs = call(factory, None, len(factory.args), keys[len(factory.args) :])
    given = dict(zip(keys[: len(factory.args)], factory.args, strict=True)) | kwargs
    defaults = maker.args.defaults
    bound = {
        k: literal(v) for k, v in zip(keys[len(keys) - len(defaults) :], defaults, strict=True)
    }
    for k, v in given.items():
        bound[k] = actual[name(v)] if isinstance(v, ast.Name) else literal(v)
    need(set(bound) == set(keys))
    *requirements, inner, ret = body(maker)
    for stmt in requirements:
        need(isinstance(stmt, ast.Assert) and isinstance(stmt.test, ast.Compare))
        test = stmt.test
        need(isinstance(unique(test.ops), ast.Gt) and literal(unique(test.comparators)) == 0)
        need(type(bound[name(test.left)]) is int and bound[name(test.left)] > 0)
    env, router = params(inner, 2)
    need(isinstance(ret, ast.Return) and name(ret.value) == inner.name)
    need(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(inner)))
    trace.at("policy factory", owner, factory)
    trace.at("return callback", source + "::" + maker.name, ret)
    trace.at("install policy", owner, final)
    return inner, source + "::" + maker.name + "." + inner.name, env, router


def extract(index, sid):
    _, module, cls, fn = index.caller(sid)
    need(cls is None)
    trace = Route("pyramid", sid)
    trace.at("test", sid, fn)
    package, values = fixture(index, fn.args.args[0].arg, trace)
    path, tree = index.module(package)
    need(
        all(
            isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))
            or isinstance(n, ast.Assign)
            and isinstance(n.value, ast.Constant)
            for n in body(tree)
        )
    )
    # Immediate include runs before fixture yield. A deferred action starts
    # only on commit, after any test-specific settings overrides.
    yielded = trace.sites.pop()
    wrapper, send, defs = client(trace, fn, module, package, tree, values)
    start = len(trace.sites)
    inner, owner, env, router = policy(trace, path, tree, values, defs)
    pending = trace.sites[start:]
    del trace.sites[start:]
    after_include = next(i for i, (key, _, _) in enumerate(trace.sites) if key == "include") + 1
    if any(k == "deferred registration" for k, _, _ in pending):
        trace.sites[after_include:after_include] = [*pending[:2], yielded]
        trace.sites.extend(pending[2:])
    else:
        trace.sites[after_include:after_include] = [*pending, yielded]
    trace.at("WebTest", sid, wrapper)
    trace.at("request", sid, send)
    trace.at("execution policy", owner, inner)
    statements = body(inner)
    if isinstance(statements[0], ast.Assign):
        ctx, begin, *statements = statements
        key = name(put(ctx))
        call(ctx.value, router + ".request_context", 1)
        need(name(ctx.value.args[0]) == env)
        call(begin.value, key + ".begin")
        need(len({env, router, key, name(put(begin))}) == 4)
        trace.at("context", owner, ctx.value)
        trace.at("begin", owner, begin.value)
    start = statements[0]
    if isinstance(start, ast.Expr):
        start = sent(start)
        need(name(start.func.value) == router and not start.keywords)
        need(all(isinstance(x, ast.Constant) or name(x) == env for x in start.args))
    need(isinstance(start, (ast.If, ast.Try, ast.Call)))
    trace.at("policy operation", owner, start)
    return trace
