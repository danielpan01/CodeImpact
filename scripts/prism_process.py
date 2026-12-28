"""Explicit local command vectors and *conditional* argparse delivery.

Two source producers feed one restricted parser grammar. There is no
interpreter discovery, process execution, filesystem probing or shell.
The authenticated script identity is distinct from environment availability.
"""

import ast
import re
import tomllib
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require
from scripts.atlas_core import DECLINE, body, event, headers, module, name, only, span
from scripts.horizon_scope import block, bound_names
from scripts.prism_effects import runner

CONTRACTS = {
    "script": ["python-script-v1"],
    "console": ["posix-pipe-v1", "project-script-v1", "pytest-param-v1"],
}


def ok(value):
    require(value, "Unestablished command delivery")


def opts(call):
    result = {k.arg: k.value for k in call.keywords}
    ok(None not in result and len(result) == len(call.keywords) <= 12)
    return result


def text(n):
    ok(
        isinstance(n, ast.Constant)
        and type(n.value) is str
        and len(n.value) <= 300
        and "\0" not in n.value
    )
    return n.value


def same(n, spelling):
    ok(ast.unparse(n) == spelling)


def assignment(n):
    ok(isinstance(n, ast.Assign))
    return name(only(n.targets)), n.value


def safe(s):
    ok(re.fullmatch(r"[A-Za-z0-9_./-]+", s) and all(w not in ("", ".", "..") for w in s.split("/")))
    return s


def plain(fn, count, deco=False):
    a = fn.args
    ok(isinstance(fn, ast.FunctionDef) and (deco or not fn.decorator_list) and not fn.type_params)
    ok(
        not (a.vararg or a.kwarg or a.posonlyargs or a.kwonlyargs or a.defaults)
        and len(a.args) == count
    )
    ok(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            for n in ast.walk(fn)
        )
    )
    return [p.arg for p in a.args]


def header(fn, names, *, method):
    ok(isinstance(fn, ast.FunctionDef) and not fn.type_params)
    ok(
        not fn.name.startswith(("setup_", "setUp"))
        and fn.name not in {"classmethod", "staticmethod"}
    )
    if fn.decorator_list:
        dec = only(fn.decorator_list)
        if method:
            same(dec, "staticmethod")
        else:
            same(dec.func, "pytest.fixture")
            ok(names["pytest"] == "pytest")
    spec = fn.args
    ok(all(v is None or isinstance(v, ast.Constant) for v in [*spec.defaults, *spec.kw_defaults]))
    for n in [fn.returns, *(p.annotation for p in ast.walk(spec) if isinstance(p, ast.arg))]:
        if n is None:
            continue
        for term in ast.walk(n):
            ok(isinstance(term, (ast.Name, ast.Subscript, ast.Load, ast.Tuple, ast.Constant)))
            if isinstance(term, ast.Name):
                ok(term.id in names or term.id in {"str", "bool", "int"})
            if isinstance(term, ast.Subscript):
                ok(names[name(term.value)] in ("typing.Optional", "typing.List", "typing.Tuple"))


def tree(files, path):
    root = ast.parse(files[path])
    headers(root)
    block(root)
    ok(sum(1 for _ in ast.walk(root)) <= 10000)
    names = {}
    for stmt in body(root):
        pairs = []
        if isinstance(stmt, ast.Import):
            pairs = [(a.asname or a.name, a.name) for a in stmt.names]
        elif isinstance(stmt, ast.ImportFrom):
            ok(not stmt.level and stmt.module)
            pairs = [(a.asname or a.name, stmt.module + "." + a.name) for a in stmt.names]
        elif isinstance(stmt, ast.Assign):
            key, value = assignment(stmt)
            ok(isinstance(value, ast.Constant) or ast.unparse(value) == "Path(__file__).parent")
            pairs = [(key, value)]
        elif isinstance(stmt, (ast.FunctionDef, ast.ClassDef)):
            if isinstance(stmt, ast.FunctionDef):
                header(stmt, names, method=False)
            else:
                ok(not (stmt.keywords or stmt.type_params or stmt.decorator_list))
                bases = list(map(ast.unparse, stmt.bases))
                ok(bases in ([], ["typing.Protocol"], ["unittest.TestCase"], ["logging.Formatter"]))
                if bases:
                    key = bases[0].split(".")[0]
                    ok(names[key] == key)
                for child in body(stmt):
                    if isinstance(child, ast.Assign):
                        ok(bases in (["unittest.TestCase"], ["logging.Formatter"]))
                        word, expression = assignment(child)
                        ok(
                            word not in ("classmethod", "staticmethod")
                            and not word.startswith("__")
                        )
                        if bases == ["logging.Formatter"]:
                            ok(
                                all(
                                    isinstance(
                                        t,
                                        (
                                            ast.Add,
                                            ast.BinOp,
                                            ast.Dict,
                                            ast.Name,
                                            ast.Load,
                                            ast.Attribute,
                                            ast.Constant,
                                        ),
                                    )
                                    for t in ast.walk(expression)
                                )
                            )
                    else:
                        header(child, names, method=True)
            pairs = [(stmt.name, stmt)]
        elif isinstance(stmt, ast.If) and stmt is root.body[-1]:
            same(stmt.test, "__name__ == '__main__'")
            ok(not stmt.orelse)
            pairs = [("<main>", only(stmt.body))]
        else:
            raise ValueError("Competing startup")
        for k, v in pairs:
            ok(
                k not in names
                and k not in {"__name__", "__file__", "staticmethod", "list", "__getattr__"}
                and k not in {"*", "__test__", "pytestmark", "request"}
                and not k.startswith(("setup_", "setUp", "pytest_"))
            )
            names[k] = v
    decorated = [n for n in names.values() if isinstance(n, ast.FunctionDef) and n.decorator_list]
    ok(len(decorated) <= 1)
    return names


def add(steps, phase, symbol, node, detail):
    ok(len(steps) < 32)
    steps.append(event(phase, symbol, node, detail))


def launch_args(fn, receiver, helper):
    """First launch inside a new temporary directory, optionally in a finite loop."""
    scope = body(fn)[0]
    ok(isinstance(scope, ast.With))
    item = only(scope.items)
    create = item.context_expr
    same(create.func, "tempfile.TemporaryDirectory")
    ok(not create.args and set(opts(create)) == {"suffix"})
    safe(text(opts(create)["suffix"]))
    temp = name(item.optional_vars)
    ok(not bound_names(fn) & {"os", "tempfile"} and receiver != temp)
    n, *tail = scope.body
    key, value = assignment(n)
    ok(key not in {receiver, temp})
    if isinstance(value, ast.List):
        ok(
            0 < len(value.elts) <= 16
            and all(isinstance(e, ast.Constant) and type(e.value) is str for e in value.elts)
        )
        first = safe(text(value.elts[0]))
        loop = tail[0]
        ok(isinstance(loop, ast.For) and name(loop.iter) == key and not loop.orelse)
        var = name(loop.target)
        split, mkdir, run, *_ = loop.body
        left, right = only(split.targets).elts
        fields = {name(left), name(right), var, key, receiver, temp}
        ok(len(fields) == 6 and "/" not in first)
        same(split.value, f"os.path.split({var})")
        dest = f"os.path.join({temp}, {name(left)})"
        same(mkdir, f"os.makedirs({dest}, exist_ok=True)")
        expected = name(right)
    else:
        first = safe(text(value))
        run = tail[0]
        expected = key
        dest = temp
    _, call = assignment(run)
    same(call.func, f"{receiver}.{helper}")
    a, b = call.args
    same(b, expected)
    ok(set(opts(call)) == {"cwd"})
    same(opts(call)["cwd"], dest)
    return create, call, [safe(text(a)), first]


def from_script(files, sid, target, steps):
    path, _, qualified = sid.partition("::")
    cls, method = qualified.split(".")
    src = tree(files, path)
    ok(
        all(src[k] == k for k in ("os", "sys", "unittest", "tempfile"))
        and src["Popen"] == "subprocess.Popen"
    )
    owner = src[cls]
    ok([n for n in src.values() if isinstance(n, ast.ClassDef)] == [owner])
    ok(not any(isinstance(n, ast.FunctionDef) and n.decorator_list for n in src.values()))
    same(only(owner.bases), "unittest.TestCase")
    ok(not (owner.keywords or owner.decorator_list or owner.type_params))
    first, second, *methods = body(owner)
    root, expr = assignment(first)
    argv, vector = assignment(second)
    ok(root != argv and not {root, argv} & {"os", "sys", "staticmethod"})
    ok(cls.strip("_") and not root.startswith("__") and not argv.startswith("__"))
    same(expr, "os.path.dirname(os.path.dirname(__file__))")
    ok(isinstance(vector, ast.List))
    exe, script = vector.elts
    same(exe, "sys.executable")
    same(script.func, "os.path.join")
    ok(not script.keywords and name(script.args[0]) == root)
    _, relative = script.args
    dest = str(PurePosixPath(path).parent.parent / safe(text(relative)))
    ok(target.partition("::")[0] == dest and path.count("/") >= 1)
    seen = {root, argv}
    for m in methods:
        ok(isinstance(m, ast.FunctionDef))
        mangled = (
            "_" + cls.lstrip("_") + m.name
            if m.name.startswith("__") and not m.name.endswith("__")
            else m.name
        )
        ok(mangled not in seen and not m.name.startswith(("setUp", "__get", "__init__", "__new__")))
        seen.add(mangled)
    test = only(m for m in methods if m.name == method)
    helper = only(m for m in methods if m.decorator_list)
    ok(all(v.name.startswith("test_") or v is helper for v in methods))
    ok(
        helper.name
        not in {
            "run",
            "debug",
            "skipTest",
            "fail",
            "setUp",
            "tearDown",
            "setUpClass",
            "tearDownClass",
            "doCleanups",
            "doClassCleanups",
        }
        and not helper.name.endswith("__")
        and not helper.name.startswith("_call")
    )
    same(only(helper.decorator_list), "staticmethod")
    [receiver] = plain(test, 1)
    start, call, args = launch_args(test, receiver, helper.name)
    a = helper.args
    ok(not (a.args or a.posonlyargs or a.kwarg or helper.type_params) and len(a.kwonlyargs) == 1)
    ok(not bound_names(helper) & {"Popen", "list", cls})
    ok(not any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(helper)))
    _, popen = assignment(body(helper)[0])
    same(popen.func, "Popen")
    same(only(popen.args), f"{cls}.{argv} + list({a.vararg.arg})")
    ok(set(opts(popen)) == {"cwd"})
    ok(a.kwonlyargs[0].arg == "cwd")
    same(opts(popen)["cwd"], "cwd")
    ok(len([v for v in ast.walk(owner) if isinstance(v, ast.Attribute) and v.attr == argv]) == 1)
    add(steps, "test", sid, test, "Enter a plain unittest method.")
    add(steps, "binding", path + "::" + cls, vector, f"Interpreter script anchored at {dest}.")
    add(steps, "prerequisite", sid, start, "Assume creation of a temporary directory.")
    add(steps, "invocation", sid, call, f"First launch arguments {args!r}.")
    add(
        steps,
        "activation",
        path + "::" + cls + "." + helper.name,
        popen,
        "Assume the current interpreter executes the captured script.",
    )
    cli = tree(files, dest)
    function = target.split("::")[1]
    ok(cli["sys"] == "sys")
    same(cli["<main>"], f"{function}(sys.argv)")
    plain(cli[function], 1)
    add(
        steps,
        "invocation",
        module(dest),
        cli["<main>"],
        "Script guard forwards the argument vector.",
    )
    return cli, target, args


def from_fixture(files, extra, sid, steps):
    path, _, key = sid.partition("::")
    source = tree(files, path)
    ok(
        source["pytest"] == "pytest"
        and source["subprocess"] == "subprocess"
        and source["Path"] == "pathlib.Path"
    )
    test = source[key]
    [fixture] = plain(test, 1)
    call = body(test)[0].value
    ok(isinstance(body(test)[0], ast.Assign) and name(call.func) == fixture and not call.args)
    supplied = {k: text(v) for k, v in opts(call).items()}
    fn = source[fixture]
    [request] = plain(fn, 1, True)
    ok(request == "request")
    same(only(body(fn)), f"return {request}.param")
    decorator = only(fn.decorator_list)
    same(decorator.func, "pytest.fixture")
    options = opts(decorator)
    ok(not decorator.args and options.keys() <= {"params", "ids"})
    params = options["params"]
    ok(isinstance(params, ast.List) and 1 <= len(params.elts) <= 8)
    if "ids" in options:
        ids = options["ids"]
        ok(isinstance(ids, ast.List) and len(ids.elts) == len(params.elts))
        ok(len(set(map(text, ids.elts))) == len(params.elts))
    for ref in params.elts:
        provider = source[name(ref)]
        ok(
            isinstance(provider, ast.FunctionDef)
            and not provider.decorator_list
            and provider.lineno < fn.lineno
        )
    first = name(params.elts[0])
    producer = source[first]
    ok(producer.lineno < fn.lineno and set(plain(producer, len(supplied))) == supplied.keys())
    ok("subprocess" not in bound_names(producer))
    init, *rest = body(producer)
    vector, expr = assignment(init)
    ok(isinstance(expr, ast.List) and vector not in supplied)

    def values(expr):
        ok(isinstance(expr, ast.List))
        return [supplied[n.id] if isinstance(n, ast.Name) else text(n) for n in expr.elts]

    argv = values(expr)
    for stmt in rest:
        if not isinstance(stmt, ast.If):
            break
        ok(not stmt.orelse)
        extend = only(stmt.body).value
        ok(isinstance(stmt.body[0], ast.Expr) and not extend.keywords)
        same(extend.func, vector + ".extend")
        vals = values(only(extend.args))
        if supplied[name(stmt.test)]:
            argv.extend(vals)
    _, popen = assignment(stmt)
    same(popen.func, "subprocess.Popen")
    ok(name(only(popen.args)) == vector)
    flags = opts(popen)
    ok(set(flags) == {"stdout", "stderr", "cwd"})
    same(flags["stdout"], "subprocess.PIPE")
    same(flags["stderr"], "subprocess.STDOUT")
    cwd = flags["cwd"]
    ok(isinstance(cwd, ast.BinOp) and isinstance(cwd.op, ast.Div) and cwd.left.attr == "parent")
    anchor = name(cwd.left.value)
    same(source[anchor], "Path(__file__).parent")
    ok(anchor not in bound_names(producer) and "/" in path)
    folder = str(PurePosixPath(path).parent.parent / safe(text(cwd.right)))
    ok(any(p.startswith(folder + "/") for p in files))
    command, *args = argv
    ok(re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", command) and len(args) <= 16)
    cfg = tomllib.loads(extra["pyproject.toml"])
    entry = cfg["project"]["scripts"][command]
    mod, func = entry.split(":")
    package, leaf = mod.split(".")
    ok(all(s.isidentifier() for s in (package, leaf, func)))
    ok(
        cfg["tool"]["setuptools"]["packages"] == [package]
        and cfg["tool"]["pytest"]["ini_options"] == {"testpaths": [path.split("/")[0]]}
    )
    ok(not files[package + "/__init__.py"].strip())
    dest = package + "/" + leaf + ".py"
    cli = tree(files, dest)
    plain(cli[func], 0)
    add(steps, "test", sid, test, "Enter the parametrized test.")
    add(steps, "fixture", path + "::" + fixture, decorator, f"First parameter names {first}.")
    add(steps, "return", path + "::" + fixture, body(fn)[0], "Return the actual request parameter.")
    add(steps, "invocation", sid, call, "Bind literal keywords on the returned callable.")
    add(
        steps,
        "activation",
        path + "::" + first,
        popen,
        f"Assume {command} resolves to [project.scripts] {entry}.",
    )
    add(steps, "argument", path + "::" + first, popen, f"Arguments {args!r} in {folder}.")
    return cli, dest + "::" + func, args


def parse(cli, owner, argv, steps):
    """Only simple, distinct option strings. No abbreviations, defaults or converters."""
    fn = cli[owner.split("::")[1]]
    ok(cli["argparse"] == "argparse" and "argparse" not in bound_names(fn))
    first, *tail = body(fn)
    parser, factory = assignment(first)
    same(factory.func, "argparse.ArgumentParser")
    ok(
        not factory.args
        and ast.unparse(factory)
        == "argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter)"
        or len(factory.args) == 1
        and text(factory.args[0])
        and not factory.keywords
    )
    add(steps, "constructor", owner, factory, "Initialize the argument parser.")
    seen = {"-h", "--help"}
    options = {}
    required = set()
    while tail and isinstance(tail[0], ast.Expr):
        stmt = tail.pop(0)
        call = stmt.value
        same(call.func, parser + ".add_argument")
        keys = list(map(text, call.args))
        ok(1 <= len(keys) <= 2 and re.fullmatch(r"--[a-z][a-z0-9-]*", keys[0]))
        if len(keys) > 1:
            ok(re.fullmatch("-[a-z]", keys[1]))
        ok(not seen.intersection(keys))
        seen.update(keys)
        params = opts(call)
        ok(params.keys() <= {"action", "required", "help"})
        if "action" in params:
            ok(text(params["action"]) == "store_true")
        if "required" in params:
            same(params["required"], "True")
            required.add(keys[0])
        if "help" in params:
            text(params["help"])
        options[keys[0]] = False if "action" in params else None
    next_key, next_call = assignment(tail.pop(0))
    if ast.unparse(next_call.func) == parser + ".add_subparsers":
        same(opts(next_call)["required"], "True")
        ok(not next_call.args and set(opts(next_call)) == {"dest", "required"})
        text(opts(next_call)["dest"])
        _, register = assignment(tail[0])
        same(register.func, next_key + ".add_parser")
        text(only(register.args))
        ok(set(opts(register)) == {"help"})
        text(opts(register)["help"])
        add(
            steps,
            "operation",
            owner,
            tail[0],
            "Register the changed subparser help before parsing arguments.",
        )
        return
    same(next_call, parser + ".parse_args()")
    used = set()
    while argv:
        flag = argv.pop(0)
        ok(flag in options and flag not in used)
        used.add(flag)
        value = True if options[flag] is False else argv.pop(0)
        ok(
            value is True
            or (
                value
                and (not value.startswith("-") or value.startswith("--") and " " in value)
                and re.fullmatch("[a-zA-Z0-9_./: -]+", value)
            )
        )
        options[flag] = value
    ok(required <= used)
    add(steps, "argument", owner, next_call, f"Accept the complete option vector {sorted(used)!r}.")
    return next_key, {key[2:].replace("-", "_"): v for key, v in options.items()}, tail


def collector(files, cli, owner, state, target, steps):
    ns, opts_in, tail = state
    instance, ctor = assignment(tail[0])
    symbol = name(ctor.func)
    ok(symbol not in bound_names(cli[owner.split("::")[1]]) and not ctor.args)
    cls_key, method = target.split("::")[1].split(".")
    path = target.split("::")[0]
    ok(cli[symbol] == path[:-3].replace("/", ".") + "." + cls_key and "/" in path)
    library = tree(files, path)
    ok(all(library[k] == k for k in ("os", "shlex", "subprocess")))
    cls = library[cls_key]
    ok(not (cls.bases or cls.decorator_list or cls.type_params or cls.keywords))
    methods = body(cls)
    ok(
        all(
            isinstance(m, ast.FunctionDef)
            and not m.decorator_list
            and (m.name == "__init__" or not m.name.startswith("__"))
            for m in methods
        )
    )
    ok(len(set(m.name for m in methods)) == len(methods))
    init = only(m for m in methods if m.name == "__init__")
    invoke = only(m for m in methods if m.name == method)
    params = init.args
    ok(not (params.posonlyargs or params.vararg or params.kwarg or params.kwonlyargs))
    supplied = opts(ctor)
    this, *args = [a.arg for a in params.args]
    ok(set(args) == set(supplied) and not bound_names(init) & {"shlex", "subprocess"})
    ok(all(isinstance(n, ast.Constant) for n in params.defaults))
    ok(not any(isinstance(n, (ast.YieldFrom, ast.Yield)) for n in ast.walk(init)))
    assigned = set()
    for stmt in body(init):
        field = only(stmt.targets)
        ok(
            isinstance(stmt, ast.Assign)
            and name(field.value) == this
            and field.attr not in assigned
            and field.attr.startswith("__")
            and not field.attr.endswith("__")
        )
        assigned.add(field.attr)
        opt = name(stmt.value.test)
        ref = supplied[opt]
        ok(name(ref.value) == ns)
        val = opts_in[ref.attr]
        if type(val) is bool:
            same(stmt.value, f"None if {opt} else subprocess.DEVNULL")
        else:
            ok(val is None or type(val) is str)
            same(stmt.value, f"shlex.split({opt}) if {opt} else []")
    add(
        steps,
        "constructor",
        owner,
        ctor,
        f"Construct {path}::{cls_key} from validated parser values.",
    )
    _, outer = assignment(tail[1])
    ok(
        not outer.args
        and name(outer.func) in cli
        and name(outer.func) not in bound_names(cli[owner.split("::")[1]])
    )
    call = outer.keywords[0].value
    same(call, f"{instance}.{method}()")
    add(
        steps, "invocation", owner, call, "Evaluate the first keyword before invoking the consumer."
    )
    [self_name] = plain(invoke, 1)
    ok(not (bound_names(invoke) & {"os", "subprocess"}))
    pipe, setfd, section, *_ = body(invoke)
    a, b = only(pipe.targets).elts
    ok(
        isinstance(pipe, ast.Assign)
        and isinstance(only(pipe.targets), ast.Tuple)
        and len({self_name, name(a), name(b)}) == 3
    )
    same(pipe.value, "os.pipe()")
    same(setfd, f"os.set_inheritable({name(b)}, True)")
    ok(isinstance(section, ast.Try))
    stmt = section.body[0]
    ok(isinstance(stmt, (ast.Expr, ast.Assign)) and isinstance(stmt.value, ast.Call))
    ok(ast.unparse(stmt.value.func) in {"subprocess.check_call", "subprocess.Popen"})
    add(steps, "prerequisite", target, pipe, "Assume a successful POSIX pipe.")
    add(steps, "prerequisite", target, setfd, "Assume an inheritable write descriptor.")
    add(
        steps,
        "operation",
        target,
        stmt,
        "Enter the changed subprocess statement before any process result.",
    )


def side(files, extra, sid, target, kind):
    try:
        ok(len(files) <= 32 and sum(map(len, files.values())) <= 150000)
        ok(
            not any(
                p.endswith("conftest.py")
                or p.removeprefix("src/").split("/")[0].removesuffix(".py")
                in {
                    "os",
                    "sys",
                    "subprocess",
                    "tempfile",
                    "unittest",
                    "typing",
                    "argparse",
                    "pytest",
                    "shlex",
                    "pathlib",
                }
                for p in files
            )
        )
        steps = []
        cli, owner, args = (
            from_script(files, sid, target, steps)
            if kind == "script"
            else from_fixture(files, extra, sid, steps)
        )
        state = parse(cli, owner, args, steps)
        if kind == "console":
            collector(files, cli, owner, state, target, steps)
        else:
            ok(kind == "script" and state is None)
        return dict(target=target, steps=steps, expression=steps[-1]["site"])
    except DECLINE:
        return None


def changed(files, record, kind):
    path = record["target"].partition("::")[0]
    statement = only(
        n
        for n in ast.walk(ast.parse(files[path]))
        if isinstance(n, ast.stmt) and span(n) == record["expression"]
    )
    return (
        text(opts(statement.value)["help"])
        if kind == "script"
        else ast.unparse(statement.value.func)
    )


def infer(pair, old, pending, extra, revisions):
    if (
        not extra
        or not revisions
        or not any("Popen" in pair.head.files.get(s.split("::")[0], "") for s in pending)
    ):
        return {}
    try:
        runner(pair, extra, revisions)
    except DECLINE:
        return {}
    result = {}
    for change in old.changes:
        target = change["symbol"]
        if change["status"] != "modified" or target.endswith("::<module>"):
            continue
        kind = "console" if target.partition("::")[2].count(".") == 1 else "script"
        for sid in pending:
            if sid in result or ("." in sid.partition("::")[2]) != (kind == "script"):
                continue
            if "Popen" not in pair.head.files.get(sid.split("::")[0], ""):
                continue
            before = side(pair.base.files, extra["base"], sid, target, kind)
            if not before:
                continue
            after = side(pair.head.files, extra["head"], sid, target, kind)
            if after and changed(pair.base.files, before, kind) != changed(
                pair.head.files, after, kind
            ):
                result[sid] = dict(
                    action="add",
                    kind=kind,
                    assumptions=CONTRACTS[kind].copy(),
                    before=before,
                    after=after,
                )
    return result
