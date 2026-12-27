"""A single context-manager patch before the first reachable request.

Registration, fixture execution, context entry and proxy construction each
have independent obligations. There is no evidence of successful teardown.
"""

import ast

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, one
from scripts.atlas_core import name
from scripts.atlas_plugin_proxy import Factory, Roles, _expression, _kwargs, _resolve, _test_prefix
from scripts.atlas_plugin_scope import fresh_globals, one_string, parameters, signature
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import valid_name
from scripts.scope_companion import Blocked, check


def _function(p, key, scope):
    provider = p.providers[key]
    symbol = provider.symbol
    check(provider.scope == scope and not provider.auto, "Unexpected fixture activation")
    fn = p.rev.definition(symbol)
    check(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            for stmt in body(fn)
            if not isinstance(stmt, ast.FunctionDef)
            for n in ast.walk(stmt)
        ),
        "Unsupported fixture delivery",
    )
    return symbol, fn


def _defaults(p, keys):
    check(len(set(keys)) == len(p.options) == 2, "Missing option or duplicate name")
    options = set()
    for key in keys:
        symbol, fn = _function(p, key, "session")
        check(
            symbol.startswith(p.plugin + "::") and arguments(fn) == ["request"],
            "Competing option fixture",
        )
        stmt = one(body(fn))
        call = stmt.value
        check(
            isinstance(stmt, ast.Return)
            and isinstance(call, ast.Call)
            and dotted(call.func) == "request.config.getoption"
            and not call.keywords,
            "Unsupported fixture lookup",
        )
        option = one_string(one(call.args))
        check(option in p.options and option not in options, "Unknown option")
        options.add(option)
        p.add("fixture", symbol, call, "No command line flag. Session option " + key + " is False.")


def _closure(p, key, target):
    sid, fn = _function(p, key, "function")
    path = sid.partition("::")[0]
    provider, tmp = arguments(fn)
    check(path in p.confs and tmp == "tmp_path", "Missing fresh storage")
    ret = one(body(fn))
    call = ret.value
    check(
        isinstance(ret, ast.Return)
        and isinstance(call, ast.Call)
        and p.env[path][name(call.func)] == "functools.partial"
        and name(one(call.args)) == provider
        and name(one(call.keywords).value) == tmp,
        "Expected fixture-bound storage",
    )
    fresh_globals(fn, [call.func.id])
    symbol, provide = _function(p, provider, "function")
    check(symbol.startswith(p.plugin + "::"), "Shadowed provider")
    request, patch, *flags = arguments(provide)
    check(request == "request" and patch == "monkeypatch", "Unresolved fixture dependencies")
    inner, returned = body(provide)
    check(
        isinstance(inner, ast.FunctionDef)
        and isinstance(returned, ast.Return)
        and name(returned.value) == inner.name
        and inner.name not in parameters(provide),
        "Invalid context factory",
    )
    env = p.env[p.plugin]
    signature(inner, env)
    dec = one(inner.decorator_list)
    check(
        dotted(dec) == "contextlib.contextmanager" and env["contextlib"] == "contextlib",
        "Unverified context manager",
    )
    p.add(
        "request",
        p.sid,
        p.test.args.args[0],
        "Request the local partial and its plugin dependencies.",
    )
    _defaults(p, flags)
    p.add(
        "fixture",
        symbol,
        one(provide.decorator_list),
        "Provide a synchronous context factory with a fresh monkeypatch fixture.",
    )
    p.add("return", symbol, returned, "Return the factory without starting the generator.")
    p.add(
        "fixture",
        sid,
        one(fn.decorator_list),
        "Function-scoped local fixture receives the factory and a new tmp_path.",
    )
    p.add("binding", sid, call, "Bind fresh storage with functools.partial.")
    # A late local binding in the provider can invalidate a default or annotation.
    check(
        not ((parameters(provide) - set(flags)) & env.keys()) and inner.name not in env,
        "Captured name conflict",
    )
    args = inner.args
    store, override, unlocked, remove, encode, decode, debug = [v.arg for v in args.kwonlyargs]
    directory, replace, empty, erase, write, read, last = args.kw_defaults
    check(
        not (args.args or args.posonlyargs or args.kwarg)
        and args.vararg
        and one(call.keywords).arg == store
        and isinstance(directory, ast.Constant)
        and all(
            isinstance(n, ast.Constant) and n.value is None for n in [replace, empty, erase, last]
        )
        and p.refs[env[name(write)]] == target
        and isinstance(env[name(read)], ast.FunctionDef)
        and not parameters(inner) & parameters(provide),
        "Incompatible binding or overridden encoder",
    )
    for value in (write, read):
        check(value.id not in parameters(provide), "Shadowed default")
    role = Roles(
        targets=args.vararg.arg,
        storage=store,
        override=override,
        unlock=unlocked,
        remove=remove,
        encoder=encode,
        decoder=decode,
        debug=debug,
        first=flags[0],
        second=flags[1],
        request=request,
        patch=patch,
    )
    return role, set(flags), symbol + "." + inner.name, inner


def _context(p, symbol, fn, r, target):
    """Only the first pass of a tuple or dotted-target patch loop is supported."""
    rows = body(fn)
    check(len(rows) == 3, "Competing context setup")
    r.match(
        rows[:2],
        """
        if R_unlock is None:
            R_unlock = R_first
        if R_remove is None:
            R_remove = R_second
    """,
    )
    section = rows[2]
    item = one(section.items)
    check(
        isinstance(section, ast.With)
        and isinstance(item.context_expr, ast.Call)
        and dotted(item.context_expr.func) == r["patch"] + ".context"
        and not item.context_expr.args
        and not item.context_expr.keywords,
        "Unsupported patch context",
    )
    r["manager"] = name(item.optional_vars)
    r.match(section.body[:1], "R_table = {}")
    loop, provide = section.body[1:3]
    check(
        isinstance(loop, ast.For) and name(loop.iter) == r["targets"] and not loop.orelse,
        "Unbounded or competing target loop",
    )
    r["target"] = name(loop.target)
    split, filename, path, reject, erase, memory, cache, original, make, setter, register = (
        loop.body
    )
    alt = one(split.orelse)
    check(isinstance(split, ast.If) and isinstance(alt, ast.If), "Missing target discrimination")
    r.match([ast.Expr(split.test)], "isinstance(R_target, tuple)")
    r.match(split.body, "R_owner, R_name = R_target")
    r.match([ast.Expr(alt.test)], "isinstance(R_target, str)")
    r.match(
        alt.body,
        """
        R_mod, R_name = R_target.rsplit(".", maxsplit=1)
        R_owner = R_importer.import_module(R_mod)
    """,
    )
    r.match(
        [filename, path],
        """
        R_filename = R_override or R_name
        R_path = R_pathlib(R_storage).joinpath(R_request.node.name, R_owner.__name__, R_filename)
    """,
    )
    for guard, condition in [
        (reject, "R_path in R_table"),
        (erase, "R_remove and R_path.exists()"),
        (cache, "R_path.exists()"),
    ]:
        check(isinstance(guard, ast.If) and not guard.orelse, "Unsupported path branch")
        r.match([ast.Expr(guard.test)], condition)
    check(isinstance(one(reject.body), ast.Raise), "Unverified duplicate handling")
    r.match([memory], "R_entries = {}")
    r.match([original], "R_existing = getattr(R_owner, R_name)")
    r.match(
        [make],
        """
        R_made = R_f(R_existing, R_memoryKey=R_entries, R_lockKey=not R_unlock,
                    R_encodeKey=R_encoder, R_decodeKey=R_decoder, R_debugKey=R_debug)
    """,
    )
    r.match(
        [setter, register],
        """
        R_manager.setattr(R_owner, R_name, R_made)
        R_table[R_path] = R_entries
    """,
    )
    r.match([provide], "yield R_table")
    check(
        one(n for n in ast.walk(fn) if isinstance(n, (ast.Yield, ast.YieldFrom))) is provide.value,
        "Multiple context yields",
    )
    r.distinct(
        "targets storage override unlock remove encoder decoder debug first second request patch "
        "manager table target owner name mod filename path entries existing made"
    )
    # The untouched tail could still introduce a local shadow.
    env = p.env[p.plugin]
    r.external(env, importer="importlib", pathlib="pathlib.Path")
    fresh_globals(
        fn,
        [
            "getattr",
            "str",
            "tuple",
            "isinstance",
            *r.keys_for("pathlib importer f request patch first second"),
        ],
    )
    f = Factory(p, env[r["f"]], target)
    check(
        r.keys_for("memoryKey lockKey encodeKey decodeKey debugKey")
        == f.roles.keys_for("mem lock write read debug"),
        "Unverified keyword forwarding",
    )
    return f, section, split, cache, make, setter, provide


def _call(p, r, defaults):
    rows, _ = _test_prefix(p, defaults)
    request = rows[0]
    check(isinstance(request, ast.With), "No context entry")
    item = one(request.items)
    call = item.context_expr
    check(
        name(call.func) == p.test.args.args[0].arg and len(call.args) in (1, 2),
        "Unknown factory receiver or target count",
    )
    check(
        not item.optional_vars or isinstance(item.optional_vars, ast.Name), "Active context binding"
    )
    kw = _kwargs(call)
    unlock, remove = r.keys_for("unlock remove")
    check(
        kw.keys() <= {unlock, remove}
        and all(isinstance(v, ast.Constant) and type(v.value) is bool for v in kw.values())
        and (remove not in kw or kw[remove].value is False),
        "Unknown options or storage mutation",
    )
    arg = call.args[0]
    if isinstance(arg, ast.Tuple):
        owner, attr = arg.elts
        cls = _resolve(p, owner)
        key = one_string(attr)
        check(
            isinstance(cls, ast.ClassDef)
            and not cls.bases
            and valid_name(key)
            and not key.startswith("_")
            and len(key) <= 64
            and len(cls.name) <= 64
            and isinstance(
                one(n for n in body(cls) if getattr(n, "name", None) == key), ast.ClassDef
            ),
            "Unverified patch receiver",
        )
        kind = "class"
    else:
        check(
            len(call.args) == 1 and one_string(arg) == "time.perf_counter",
            "Unverified built-in identity",
        )
        kind = "builtin"
    locked = unlock not in kw or not kw[unlock].value
    return request, call, kind, locked


def deliver(p, target):
    key, *rest = arguments(p.test)
    r, defaults, symbol, fn = _closure(p, key, target)
    check(set(rest) <= defaults, "Additional fixture activation")
    f, section, split, cache, make, setter, provide = _context(p, symbol, fn, r, target)
    request, call, kind, locked = _call(p, r, defaults)
    p.add("invocation", p.sid, call, "Invoke the returned partial and enter the context.")
    p.add(
        "setup",
        symbol,
        section.items[0].context_expr,
        "Resolve explicit options or session defaults and enter the patch context.",
    )
    p.add("guard", symbol, split.test, "First target is a " + kind + ".")
    p.add(
        "guard",
        symbol,
        cache.test,
        "New temporary directory and an empty path registry. No prior value is read.",
    )
    p.add(
        "factory",
        symbol,
        make.value,
        "Pass the declared encoder and the first target to the factory.",
    )
    f.dispatch(kind)
    if kind == "builtin":
        f.allocate(None, locked)
        return

    if len(call.args) == 2:
        if ast.dump(call.args[0]) == ast.dump(call.args[1]):
            raise Blocked("Duplicate class path stops before yield. No invocation established.")
        raise Blocked("Competing patch targets")
    p.add("binding", symbol, setter, "Install the partial on the validated class attribute.")
    p.add("yield", symbol, provide, "Yield the registry to the test. Teardown is still pending.")
    owner, attr = call.args[0].elts
    first = _expression(request.body[0])
    if isinstance(first.func, ast.Attribute) and isinstance(first.func.value, ast.Call):
        first = first.func.value
    check(
        isinstance(first, ast.Call) and dotted(first.func) == owner.id + "." + attr.value,
        "No invocation of this patched receiver",
    )
    p.add("invocation", p.sid, first, "Invoke the patch before leaving the context.")
    f.allocate(first, locked)
