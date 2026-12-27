"""First demand, without executing a generator or assuming anything after a yield."""

import ast

from scripts.argument_syntax import match
from scripts.atlas_core import (
    DECLINE,
    Context,
    bilateral,
    body,
    check,
    check_sites,
    event,
    method,
    module,
    name,
    only,
    unknown,
)
from scripts.atlas_framework import assigned, kw, plain, statements


def first(node, env):
    if isinstance(node, ast.Expr):
        node = node.value
    if isinstance(node, ast.Assert):
        node = node.test
    if isinstance(node, ast.For):
        return node.iter
    if isinstance(node, ast.ListComp):
        g = only(node.generators)
        check(not g.is_async, "No asynchronous iteration")
        return g.iter
    check(
        isinstance(node, ast.Call)
        and name(node.func) == "next"
        and not node.keywords
        and "next" not in env,
        "No first consumption",
    )
    value = only(node.args)
    if (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and env.get(value.func.id) == "itertools.islice"
    ):
        child, size = value.args
        check(
            not value.keywords
            and isinstance(size, ast.Constant)
            and type(size.value) is int
            and 0 < size.value <= 100,
            "Empty or unresolved islice",
        )
        return child
    return value


def ordinary(rev, sid, target):
    from scripts.atlas_prerequisites import check_entry
    from scripts.safeconfig_policy import _inventory

    _inventory(rev.files, {}, rev.receipt)
    check_entry(rev, sid, target, "source")
    t, _ = sid.split("::")
    p, leaf = target.split("::")
    check(
        "/" not in t + p and p != t and rev.files.keys() == {p, t} and not rev.extra,
        "Requires two plain modules under isolated collection",
    )
    test = rev.node(sid)
    env, tests = statements(body(rev.tree(t)))
    check(
        all(
            isinstance(x, ast.FunctionDef)
            and not x.decorator_list
            and x.name.startswith("test")
            and not ast.unparse(x.args)
            and not (x.returns or x.type_params)
            and x.name not in env
            for x in tests
        )
        and all(v.startswith(p[:-3] + ".") or v == "itertools.islice" for v in env.values()),
        "Setup, registration or another import",
    )
    check(
        p[:-3].isidentifier()
        and p[:-3] not in ("itertools", "sys", "pytest", "builtins")
        and not any(
            isinstance(x, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            or isinstance(x, ast.Name)
            and isinstance(x.ctx, ast.Store)
            and x.id in env.keys() | {"next"}
            for x in ast.walk(test)
        ),
        "Rebound consumer or scheduler",
    )
    funcs = body(rev.tree(p))
    check(
        all(
            isinstance(x, ast.FunctionDef)
            and not x.decorator_list
            and not ast.unparse(x.args)
            and not (x.returns or x.type_params)
            and not x.name.startswith(("__", "setup", "pytest_"))
            for x in funcs
        ),
        "Competing module binding",
    )
    use = body(test)[0]
    value = first(use, env)
    check(not value.args and not value.keywords, "Unbound generator arguments")
    prefix, entry = env[name(value.func)].split(".")
    check(prefix == p[:-3], "Wrong generator provider")
    steps = [
        event("test", sid, test, "Single synchronous test in a two-module source pair."),
        event("iteration", sid, use, "First consumer demands a result."),
    ]
    for _ in range(6):
        symbol = p + "::" + entry
        fn = rev.node(symbol)
        node = body(fn)[0]
        check(isinstance(node, ast.Expr), "Control before first result")
        if symbol == target:
            check(
                isinstance(node.value, ast.Yield) and isinstance(node.value.value, ast.Constant),
                "Unsupported first yield",
            )
            return [
                *steps,
                event("operation", target, node.value.value, "First yielded literal is evaluated."),
            ]
        check(isinstance(node.value, ast.YieldFrom), "Earlier result or suspended generator")
        call = node.value.value
        check(not call.args and not call.keywords, "Unknown forwarding")
        steps.append(
            event("yield", symbol, node, "Delegate immediately without consuming a prior item.")
        )
        entry = name(call.func)
    raise ValueError("Generator delegation depth")


def source(ctx: Context, sid, target):
    try:
        row = bilateral(
            ctx,
            sid,
            target,
            "generator",
            "Explicit first consumption reaches the changed literal.",
            lambda rev: ordinary(rev, sid, target),
        )
        check_sites(ctx, sid, row)
        return row
    except DECLINE as exc:
        return unknown("generator", exc)


def consumer(rev, sid, root):
    t, key = sid.split("::")
    folder, _ = t.split("/")
    check(not body(rev.tree(folder + "/__init__.py")), "Test package initializer")
    env, classes = statements(body(rev.tree(t)))
    cls = only(classes)
    plain(cls, "unittest.TestCase")
    check(
        cls.name == key.split(".")[0]
        and env.get("unittest") == "unittest"
        and all(
            isinstance(f, ast.FunctionDef)
            and ast.unparse(f.args) == "self"
            and not f.returns
            and not f.type_params
            and (
                not f.decorator_list
                or ast.unparse(only(f.decorator_list)) == "classmethod"
                and f.name in {"setUp", "tearDown", "setUpClass"}
            )
            for f in body(cls)
        ),
        "Nonstandard TestCase",
    )
    test = rev.node(sid)
    setup = method(cls, "setUpClass")
    check(
        not test.decorator_list
        and setup.decorator_list
        and not any(
            isinstance(x, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom))
            or isinstance(x, ast.Name)
            and isinstance(x.ctx, ast.Store)
            for x in ast.walk(setup)
        ),
        "Unestablished class setup",
    )
    step = body(setup)[0]
    check(
        isinstance(step, ast.Assign) and name(only(step.targets).value) == "self",
        "No direct class result",
    )
    call = first(step.value, env)
    search = call.func.value
    check(
        not call.args
        and not call.keywords
        and not search.args
        and list(kw(search)) == ["id_list"]
        and isinstance(kw(search)["id_list"], ast.List)
        and 0 < len(kw(search)["id_list"].elts) <= 8
        and all(
            isinstance(a, ast.Constant)
            and isinstance(a.value, str)
            and a.value.isascii()
            and len(a.value) <= 80
            for a in kw(search)["id_list"].elts
        ),
        "Unknown query arguments",
    )
    alias = name(search.func.value)
    check(
        set(env.values()) <= {"os", "shutil", "tempfile", "unittest", env[alias]}
        and env[alias].split(".")[0] == root
        and not env.keys() & {"next", "classmethod", cls.name},
        "Import or consumer shadow",
    )
    proof = [
        event("test", sid, test, "The isolated method first requires synchronous class setup.")
    ]
    if "." in env[alias]:
        sub = root + "/" + env[alias].split(".")[1] + ".py"
        wild, warnings, warn = body(rev.tree(sub))
        check(
            match([wild, warnings], "from .__init__ import *\nimport warnings")
            and ast.unparse(warn.value.func) == "warnings.warn"
            and isinstance(only(warn.value.args), ast.Constant)
            and not warn.value.keywords,
            "Ambiguous package facade",
        )
        proof.append(
            event(
                "import",
                module(sub),
                wild,
                "Compatibility import under its own module identity. Warnings are nonfatal.",
            )
        )
    origin = t + "::" + cls.name + ".setUpClass"
    return search.func.attr, call.func.attr, proof, origin, step


def member(cls, key, signature):
    fn = method(cls, key)
    check(
        not fn.decorator_list and ast.unparse(fn.args) == signature,
        "Different signature or decorator",
    )
    return fn


def namespace(rev, p):
    env, rows = statements(body(rev.tree(p)))
    check(
        all(env.get(k) == k for k in ("requests", "itertools", "warnings", "math", "logging"))
        and env.get("urlencode") == "urllib.parse.urlencode"
        and env.get("Enum") == "enum.Enum"
        and env.get("annotations") == "__future__.annotations"
        and not env.keys() & {"iter", "DeprecationWarning", "object", "__name__"},
        "Unverified external binding",
    )
    check(
        match(rows[:2], "logger=logging.getLogger(__name__)\n_DEFAULT_TIME=datetime.min"),
        "Logging or startup",
    )
    seen = set()
    for c in rows[2:]:
        if (
            isinstance(c, ast.FunctionDef)
            and c.name.startswith("_")
            and not c.name.startswith("__")
            and not c.decorator_list
            and not c.args.defaults
            and not c.returns
            and not c.args.kwonlyargs
            and not c.type_params
            and all(not a.annotation for a in c.args.args)
        ):
            continue
        check(
            isinstance(c, ast.ClassDef)
            and c.name
            not in seen | env.keys() | {"logger", "__all__", "object", "iter", "DeprecationWarning"}
            and not (c.decorator_list or c.keywords or c.type_params),
            "Rebound package namespace",
        )
        seen.add(c.name)
    return [c for c in rows[2:] if isinstance(c, ast.ClassDef)]


def surface(cls):
    plain(cls, "object")
    names = set()
    for n in body(cls):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if isinstance(n, ast.AnnAssign) and n.value is None:
            continue
        if isinstance(n, ast.Assign):
            k, v = assigned(n)
            check(isinstance(v, ast.Constant), "Dynamic class field")
        else:
            check(
                isinstance(n, ast.FunctionDef)
                and not n.decorator_list
                and not n.type_params
                and not n.args.kwonlyargs
                and all(
                    isinstance(d, (ast.Constant, ast.Attribute, ast.List)) for d in n.args.defaults
                ),
                "Active member",
            )
            k = n.name
        check(
            k not in names
            and (
                not k.startswith("__")
                or k in {"__init__", "__repr__", "__str__"}
                or not k.endswith("__")
            )
            and not k.startswith("_" + cls.name + "__"),
            "Descriptor or competing receiver",
        )
        names.add(k)


def session(rev, p, search, c, collection, classes):
    init = method(search, "__init__")
    check(
        [a.arg for a in init.args.args]
        == ["self", "query", "id_list", "max_results", "sort_by", "sort_order"]
        and not (init.args.vararg or init.args.kwarg or init.args.posonlyargs)
        and [ast.unparse(d) for d in init.args.defaults][:3] == ["''", "[]", "None"]
        and len(init.args.defaults) == 5,
        "Unexpected query defaults",
    )
    for d in init.args.defaults[3:]:
        enum = only(n for n in classes if n.name == name(d.value))
        plain(enum, "Enum")
        check(
            enum.lineno < search.lineno
            and all(
                isinstance(x, ast.Assign)
                and isinstance(x.value, ast.Constant)
                and isinstance(x.value.value, str)
                for x in body(enum)
                if not isinstance(x, ast.Expr)
            )
            and d.attr in {name(only(x.targets)) for x in body(enum) if isinstance(x, ast.Assign)},
            "Unknown enumeration default",
        )
    check(
        match(
            body(init),
            """
        self.query=query
        self.id_list=id_list
        self.max_results=None if max_results==math.inf else max_results
        self.sort_by=sort_by
        self.sort_order=sort_order
    """,
        ),
        "Unverified query state",
    )
    launch = member(search, collection, "self, offset: int=0")
    warning, forward = body(launch)
    check(
        ast.unparse(warning.value.func) == "warnings.warn"
        and len(warning.value.args) == 2
        and isinstance(warning.value.args[0], ast.Constant)
        and name(warning.value.args[1]) == "DeprecationWarning"
        and list(kw(warning.value)) == ["stacklevel"]
        and ast.unparse(kw(warning.value)["stacklevel"]) == "2"
        and isinstance(forward, ast.Return)
        and ast.unparse(forward.value) == c.name + "()." + collection + "(self, offset=offset)",
        "Unverified delegation to fresh client",
    )
    alloc = member(
        c, "__init__", "self, page_size: int=100, delay_seconds: float=3.0, num_retries: int=3"
    )
    check(
        match(
            body(alloc),
            """
        self.page_size=page_size
        self.delay_seconds=delay_seconds
        self.num_retries=num_retries
        self._last_request_dt=None
        self._session=requests.Session()
    """,
        ),
        "Missing fresh session",
    )
    driver = member(c, collection, "self, search: " + search.name + ", offset: int=0")
    a, b, d = body(driver)
    check(
        match(
            [a, b],
            """
        limit=search.max_results-offset if search.max_results else None
        if limit and limit<0:
            return iter(())
    """,
        )
        and isinstance(d, ast.Return)
        and ast.unparse(d.value.func) == "itertools.islice"
        and not d.value.keywords
        and len(d.value.args) == 2
        and name(d.value.args[1]) == "limit",
        "Unverified islice limit",
    )
    gen = d.value.args[0]
    check(
        ast.unparse(gen) == "self." + gen.func.attr + "(search, offset)",
        "Actual delegated generator",
    )
    return (
        init,
        launch,
        alloc,
        driver,
        member(c, gen.func.attr, "self, search: " + search.name + ", offset: int=0"),
    )


def request(c, search, gen, target):
    a, b = body(gen)[:2]
    check(any(isinstance(n, ast.Yield) for n in ast.walk(gen)), "No generator")
    url, encode = assigned(a)
    _, dispatch = assigned(b)
    check(
        ast.unparse(encode) == "self." + encode.func.attr + "(search, offset, self.page_size)"
        and ast.unparse(dispatch)
        == "self." + dispatch.func.attr + "(" + url + ", first_page=True)",
        "Prior yield or different first page",
    )
    fmt = member(
        c, encode.func.attr, "self, search: " + search.name + ", start: int, page_size: int"
    )
    build, update, send = body(fmt)
    check(
        ast.unparse(build) == "url_args = search." + build.value.func.attr + "()"
        and match(
            [update, send],
            """
        url_args.update({'start':start,'max_results':page_size})
        return self.query_url_format.format(urlencode(url_args))
    """,
        ),
        "Unverified request encoding",
    )
    pattern = only(
        n.value
        for n in body(c)
        if isinstance(n, ast.Assign) and name(only(n.targets)) == "query_url_format"
    ).value
    check(
        isinstance(pattern, str)
        and pattern.count("{") == pattern.count("}") == 1
        and "{}" in pattern,
        "Dynamic format string",
    )
    args = member(search, build.value.func.attr, "self")
    check(
        match(
            body(args),
            """
        return {'search_query':self.query,'id_list':','.join(self.id_list),
                'sortBy':self.sort_by.value,'sortOrder':self.sort_order.value}
    """,
        ),
        "Unsupported query input",
    )
    page = member(c, dispatch.func.attr, "self, url: str, first_page: bool=True, _try_index: int=0")
    call = body(page)[0]
    leaf = member(c, target, "self, url: str, first_page: bool, try_index: int")
    check(
        isinstance(call, ast.Try)
        and ast.unparse(call.body[0])
        == "return self." + target + "(url, first_page=first_page, try_index=_try_index)",
        "Different page dispatch",
    )
    guard, log, stmt = body(leaf)[:3]
    check(
        isinstance(guard, ast.If)
        and ast.unparse(guard.test) == "self._last_request_dt is not None"
        and not guard.orelse
        and isinstance(log, ast.Expr)
        and ast.unparse(log.value.func) == "logger.info"
        and isinstance(log.value.args[0], ast.Constant)
        and [name(x) for x in log.value.args[1:]] == ["first_page", "try_index", "url"]
        and not log.value.keywords,
        "Prior request or unverified control",
    )
    _, value = assigned(stmt)
    headers = kw(value)["headers"]
    check(
        ast.unparse(value.func) == "self._session.get"
        and name(only(value.args)) == "url"
        and len(kw(value)) == 1
        and isinstance(headers, ast.Dict)
        and isinstance(only(headers.keys), ast.Constant)
        and isinstance(only(headers.values), ast.Constant)
        and isinstance(headers.values[0].value, str),
        "Unbound session or dynamic header",
    )
    for f in (args, fmt, page, leaf):
        check(
            not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(f)),
            "Deferred earlier operation",
        )
    return args, fmt, page, guard, headers.values[0]


def path(rev, sid, target):
    p, qual = target.split("::")
    key, leaf = qual.split(".")
    root, file = p.split("/")
    check(file == "__init__.py", "Unresolved package initializer")
    search_name, collection, steps, origin, step = consumer(rev, sid, root)
    classes = namespace(rev, p)
    search = only(n for n in classes if n.name == search_name)
    client = only(n for n in classes if n.name == key)
    surface(search)
    surface(client)
    init, entry, alloc, driver, gen = session(rev, p, search, client, collection, classes)
    args, fmt, page, guard, terminal = request(client, search, gen, leaf)
    for cls, node, phase, detail in (
        (
            search,
            init,
            "constructor",
            "Known string identifiers, no result cap and ordinary enumeration defaults.",
        ),
        (
            search,
            entry,
            "invocation",
            "Forward offset zero to a fresh client. Warnings are nonfatal.",
        ),
        (client, alloc, "constructor", "Fresh session with no preceding request."),
        (client, driver, "yield", "Create an unbounded islice without consuming it."),
    ):
        steps.append(event(phase, p + "::" + cls.name + "." + node.name, body(node)[-1], detail))
    steps.append(
        event("iteration", origin, step, "Class setup demands the first result with next.")
    )
    for cls, fn, detail in (
        (client, gen, "Begin the generator before any yield."),
        (client, fmt, "Construct the first page URL."),
        (search, args, "Only primitive URL inputs."),
        (client, page, "First page with retry index zero."),
    ):
        steps.append(event("invocation", p + "::" + cls.name + "." + fn.name, body(fn)[0], detail))
    return [
        *steps,
        event(
            "guard",
            target,
            guard.test,
            "No previous request timestamp, so the delay branch is skipped.",
        ),
        event(
            "operation",
            target,
            terminal,
            "Header literal evaluated before calling the session. No response or send inferred.",
        ),
    ]
