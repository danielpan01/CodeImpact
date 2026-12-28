"""Audit process evidence backwards from changed operation to command origin.

Only a claimed ordinary interpreter script or an authenticated local console
entry may cross this conditional boundary. This module never imports the
producer or uses its object identities, syntax, or command vectors.
"""

import ast
import re
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts.prism_guard import runner

code = ast.unparse


def verify_if(truth):
    require(truth, "Unverified command prerequisite")


def literal(node):
    verify_if(type(node) is ast.Constant and type(node.value) is str and len(node.value) <= 300)
    verify_if("\0" not in node.value)
    return node.value


def ordinary(path):
    parts = path.split("/")
    verify_if(all(re.fullmatch(r"[a-zA-Z0-9_.-]+", x) and x not in [".", ".."] for x in parts))
    return path


def ids(node):
    words = set()
    for item in ast.walk(node):
        verify_if(
            not isinstance(
                item, (ast.Yield, ast.YieldFrom, ast.NamedExpr, ast.Global, ast.Nonlocal)
            )
        )
        if isinstance(item, ast.Name) and not isinstance(item.ctx, ast.Load):
            words.add(item.id)
        if isinstance(item, ast.arg):
            words.add(item.arg)
        if isinstance(item, ast.alias):
            words.add(item.asname or item.name.split(".")[0])
        if item is not node and isinstance(
            item,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.ExceptHandler,
                ast.MatchAs,
                ast.MatchStar,
            ),
        ):
            words.add(item.name)
        if isinstance(item, ast.MatchMapping):
            words.add(item.rest)
    return words


def args(fn, count, marked=False):
    verify_if(
        type(fn) is ast.FunctionDef and not fn.type_params and (marked or not fn.decorator_list)
    )
    ids(fn)
    a = fn.args
    verify_if(not any((a.vararg, a.kwarg, a.kwonlyargs, a.posonlyargs, a.defaults)))
    names = [item.arg for item in a.args]
    verify_if(len(names) == count == len(set(names)))
    return names


def statements(node):
    return node.body[int(ast.get_docstring(node, clean=False) is not None) :]


def validate_function(fn, entries, member):
    verify_if(type(fn) is ast.FunctionDef and not fn.type_params)
    verify_if(
        fn.name not in ("staticmethod", "classmethod")
        and not fn.name.startswith(("setUp", "setup_"))
    )
    if fn.decorator_list:
        [deco] = fn.decorator_list
        if member:
            verify_if(code(deco) == "staticmethod")
        else:
            verify_if(entries["pytest"] == "pytest" and code(deco.func) == "pytest.fixture")
    for part in [*fn.args.defaults, *fn.args.kw_defaults]:
        verify_if(part is None or type(part) is ast.Constant)
    pending = [fn.returns, *[v.annotation for v in ast.walk(fn.args) if type(v) is ast.arg]]
    while pending:
        n = pending.pop()
        if n is None or isinstance(n, ast.Constant):
            continue
        if type(n) is ast.Tuple:
            pending.extend(n.elts)
        elif type(n) is ast.Subscript:
            verify_if(entries[n.value.id] in {"typing.List", "typing.Tuple", "typing.Optional"})
            pending.append(n.slice)
        else:
            verify_if(type(n) is ast.Name and n.id in set(entries) | {"bool", "int", "str"})


def parse_module(files, path):
    root = ast.parse(files[path])
    verify_if(len(list(ast.walk(root))) <= 10000)
    entries = {}

    def bind(k, v):
        verify_if(
            k not in entries
            and k not in {"__file__", "__name__", "list", "staticmethod", "__getattr__"}
            and k not in ("__test__", "pytestmark", "request")
            and not k.startswith(("setup_", "setUp", "pytest_"))
        )
        entries[k] = v

    for n in statements(root):
        if isinstance(n, ast.ImportFrom):
            verify_if(not n.level)
            for item in n.names:
                verify_if(item.name != "*")
                bind(item.asname or item.name, n.module + "." + item.name)
        elif isinstance(n, ast.Import):
            for item in n.names:
                bind(item.asname or item.name, item.name)
        elif isinstance(n, ast.Assign):
            k, val = assigned(n)
            verify_if(isinstance(val, ast.Constant) or code(val) == "Path(__file__).parent")
            bind(k, val)
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef)):
            if isinstance(n, ast.FunctionDef):
                validate_function(n, entries, False)
            else:
                verify_if(not n.keywords and not n.type_params and not n.decorator_list)
                parent = None
                if n.bases:
                    [base] = n.bases
                    parent = code(base)
                    verify_if(
                        parent in {"logging.Formatter", "typing.Protocol", "unittest.TestCase"}
                        and entries[base.value.id] == base.value.id
                    )
                for member in statements(n):
                    if isinstance(member, ast.FunctionDef):
                        validate_function(member, entries, True)
                        continue
                    verify_if(parent in {"logging.Formatter", "unittest.TestCase"})
                    attr, expr = assigned(member)
                    verify_if(
                        not attr.startswith("__") and attr not in ("staticmethod", "classmethod")
                    )
                    if parent == "logging.Formatter":
                        for node in ast.walk(expr):
                            verify_if(
                                type(node)
                                in (
                                    ast.Name,
                                    ast.BinOp,
                                    ast.Dict,
                                    ast.Attribute,
                                    ast.Constant,
                                    ast.Load,
                                    ast.Add,
                                )
                            )
            bind(n.name, n)
        elif n == root.body[-1] and type(n) is ast.If:
            verify_if(not n.orelse and code(n.test) == "__name__ == '__main__'")
            [dispatch] = n.body
            bind("<guard>", dispatch)
        else:
            raise ValueError("Nonliteral module startup")
    verify_if(
        sum(type(fn) is ast.FunctionDef and bool(fn.decorator_list) for fn in entries.values()) <= 1
    )
    return entries


def assigned(stmt):
    verify_if(type(stmt) is ast.Assign)
    [key] = stmt.targets
    return key.id, stmt.value


def kwargs(call):
    verify_if(isinstance(call, ast.Call))
    result = {}
    for k in call.keywords:
        verify_if(k.arg and k.arg not in result)
        result[k.arg] = k.value
    return result


class Notes:
    def __init__(self, receipt, target):
        verify_if(
            receipt.keys() == {"target", "expression", "steps"} and receipt["target"] == target
        )
        verify_if(
            len(receipt["steps"]) <= 32 and all(type(i) is int for i in receipt["expression"])
        )
        self.pending = list(receipt["steps"])
        verify_if(receipt["expression"] == self.pending[-1]["site"])

    def pop(self, kind, sid, where, text):
        location = [where.lineno, where.col_offset, where.end_lineno, where.end_col_offset]
        item = self.pending.pop()
        verify_if(item == dict(phase=kind, symbol=sid, site=location, detail=text))
        verify_if(len(text) <= 400 and all(type(i) is int for i in item["site"]))


def program(fn, cli):
    verify_if(cli["argparse"] == "argparse" and "argparse" not in ids(fn))
    start, *remaining = statements(fn)
    target, build = assigned(start)
    verify_if(code(build.func) == "argparse.ArgumentParser")
    if build.args:
        [argument] = build.args
        verify_if(not kwargs(build) and literal(argument))
    else:
        verify_if(
            code(build) == "argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter)"
        )
    occupied = {"-h", "--help"}
    definitions = {}
    while isinstance(remaining[0], ast.Expr):
        option = remaining.pop(0).value
        verify_if(code(option.func) == target + ".add_argument")
        long, *short = map(literal, option.args)
        verify_if(re.fullmatch("--[a-z][a-z0-9-]*", long))
        if short:
            [extra] = short
            verify_if(re.fullmatch("-[a-z]", extra))
        for label in (long, *short):
            verify_if(label not in occupied)
            occupied.add(label)
        flags = kwargs(option)
        verify_if(flags.keys() <= {"help", "action", "required"})
        if "help" in flags:
            literal(flags["help"])
        if "required" in flags:
            verify_if(code(flags["required"]) == "True")
        if "action" in flags:
            verify_if(literal(flags["action"]) == "store_true")
        definitions[long] = flags
    return target, build, definitions, remaining


def script(files, sid, target, notes):
    file, entry = target.split("::")
    cli = parse_module(files, file)
    fn = cli[entry]
    args(fn, 1)
    parser, build, _, tail = program(fn, cli)
    group, sub = assigned(tail[0])
    verify_if(code(sub.func) == parser + ".add_subparsers" and not sub.args)
    fields = kwargs(sub)
    verify_if(set(fields) == {"required", "dest"} and code(fields["required"]) == "True")
    literal(fields["dest"])
    _, register = assigned(tail[1])
    verify_if(code(register.func) == group + ".add_parser")
    [name] = register.args
    literal(name)
    verify_if(list(kwargs(register)) == ["help"])
    changed = literal(kwargs(register)["help"])
    notes.pop(
        "operation",
        target,
        tail[1],
        "Register the changed subparser help before parsing arguments.",
    )
    notes.pop("constructor", target, build, "Initialize the argument parser.")
    guard = cli["<guard>"]
    verify_if(cli["sys"] == "sys" and code(guard) == entry + "(sys.argv)")
    notes.pop(
        "invocation", file + "::<module>", guard, "Script guard forwards the argument vector."
    )
    path, qual = sid.split("::")
    owner, key = qual.split(".")
    src = parse_module(files, path)
    verify_if(
        src["Popen"] == "subprocess.Popen"
        and all(src[x] == x for x in ("os", "sys", "tempfile", "unittest"))
    )
    cls = src[owner]
    verify_if(owner.strip("_") and sum(type(n) is ast.ClassDef for n in src.values()) == 1)
    verify_if(not any(type(n) is ast.FunctionDef and n.decorator_list for n in src.values()))
    verify_if(
        len(cls.bases) == 1
        and code(cls.bases[0]) == "unittest.TestCase"
        and not (cls.keywords or cls.type_params or cls.decorator_list)
    )
    top, command, *methods = statements(cls)
    root, parent = assigned(top)
    vector, base = assigned(command)
    verify_if(code(parent) == "os.path.dirname(os.path.dirname(__file__))")
    verify_if(len({vector, root, "os", "sys", "staticmethod"}) == 5 and isinstance(base, ast.List))
    exe, script_path = base.elts
    anchor, rel = script_path.args
    verify_if(
        code(exe) == "sys.executable"
        and code(script_path.func) == "os.path.join"
        and not script_path.keywords
        and code(anchor) == root
    )
    verify_if("/" in path and str(PurePosixPath(path).parents[1] / ordinary(literal(rel))) == file)
    verify_if(sum(isinstance(x, ast.Attribute) and x.attr == vector for x in ast.walk(cls)) == 1)
    used = {vector, root}
    for method in methods:
        verify_if(isinstance(method, ast.FunctionDef))
        word = method.name
        verify_if(not word.startswith(("__new__", "__init__", "__get", "setUp")))
        if word[:2] == "__" and word[-2:] != "__":
            word = "_" + owner.lstrip("_") + word
        verify_if(word not in used)
        used.add(word)
    [fn] = [f for f in methods if f.decorator_list]
    verify_if(all(n is fn or n.name.startswith("test_") for n in methods))
    verify_if(
        fn.name
        not in (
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
        )
        and not fn.name.endswith("__")
        and not fn.name.startswith("_call")
    )
    [dec] = fn.decorator_list
    verify_if(code(dec) == "staticmethod" and not fn.type_params)
    spec = fn.args
    [pwd] = spec.kwonlyargs
    verify_if(pwd.arg == "cwd" and not (spec.kwarg or spec.posonlyargs or spec.args))
    verify_if(not ids(fn) & {"list", "Popen", owner})
    _, launch = assigned(statements(fn)[0])
    verify_if(code(launch) == f"Popen({owner}.{vector} + list({spec.vararg.arg}), cwd=cwd)")
    notes.pop(
        "activation",
        path + "::" + owner + "." + fn.name,
        launch,
        "Assume the current interpreter executes the captured script.",
    )

    [test] = [m for m in methods if m.name == key]
    [this] = args(test, 1)
    verify_if(not ids(test) & {"tempfile", "os"})
    context = statements(test)[0]
    verify_if(type(context) is ast.With)
    [managed] = context.items
    folder = managed.optional_vars.id
    create = managed.context_expr
    verify_if(
        this != folder and code(create.func) == "tempfile.TemporaryDirectory" and not create.args
    )
    verify_if(list(kwargs(create)) == ["suffix"])
    ordinary(literal(kwargs(create)["suffix"]))
    first, second, *_ = context.body
    bound, item = assigned(first)
    verify_if(bound not in {this, folder})
    if isinstance(item, ast.List):
        verify_if(
            len(item.elts) <= 16
            and all(type(x) is ast.Constant and type(x.value) is str for x in item.elts)
        )
        value = ordinary(literal(item.elts[0]))
        verify_if(
            "/" not in value
            and type(second) is ast.For
            and not second.orelse
            and second.iter.id == bound
        )
        it = second.target.id
        unpack, mkdir, do, *_ = second.body
        [pair] = unpack.targets
        x, y = pair.elts
        verify_if(type(pair) is ast.Tuple and type(unpack) is ast.Assign)
        verify_if(len({x.id, y.id, it, this, folder, bound}) == 6)
        verify_if(code(unpack.value) == f"os.path.split({it})")
        cwd = f"os.path.join({folder}, {x.id})"
        verify_if(code(mkdir) == f"os.makedirs({cwd}, exist_ok=True)")
        token = y.id
    else:
        cwd, token, value, do = folder, bound, ordinary(literal(item)), second
    _, request = assigned(do)
    command_name = ordinary(literal(request.args[0]))
    verify_if(code(request) == f"{this}.{fn.name}({command_name!r}, {token}, cwd={cwd})")
    notes.pop("invocation", sid, request, f"First launch arguments {[command_name, value]!r}.")
    notes.pop("prerequisite", sid, create, "Assume creation of a temporary directory.")
    notes.pop("binding", path + "::" + owner, base, f"Interpreter script anchored at {file}.")
    notes.pop("test", sid, test, "Enter a plain unittest method.")
    return changed


def check_fixture(files, sid):
    path, key = sid.split("::")
    module = parse_module(files, path)
    verify_if(
        module["pytest"] == "pytest"
        and module["Path"] == "pathlib.Path"
        and module["subprocess"] == "subprocess"
    )
    test = module[key]
    [name] = args(test, 1)
    source = statements(test)[0]
    invoke = source.value
    verify_if(type(source) is ast.Assign and invoke.func.id == name and not invoke.args)
    values = {k: literal(v) for k, v in kwargs(invoke).items()}
    fixture = module[name]
    [req] = args(fixture, 1, True)
    verify_if(req == "request")
    [returned] = statements(fixture)
    verify_if(code(returned) == f"return {req}.param")
    [deco] = fixture.decorator_list
    verify_if(code(deco.func) == "pytest.fixture" and not deco.args)
    meta = kwargs(deco)
    verify_if(meta.keys() <= {"ids", "params"} and type(meta["params"]) is ast.List)
    slots = meta["params"].elts
    verify_if(1 <= len(slots) <= 8)
    if "ids" in meta:
        verify_if(
            type(meta["ids"]) is ast.List
            and len(meta["ids"].elts) == len(slots) == len(set(map(literal, meta["ids"].elts)))
        )
    for slot in slots:
        candidate = module[slot.id]
        verify_if(
            type(candidate) is ast.FunctionDef
            and candidate.lineno < fixture.lineno
            and not candidate.decorator_list
        )
    selected = module[slots[0].id]
    verify_if(selected.lineno < fixture.lineno and set(args(selected, len(values))) == set(values))
    init, *rest = statements(selected)
    store, vector = assigned(init)
    verify_if(type(vector) is ast.List and store not in values)
    pieces = [vector]
    while isinstance(rest[0], ast.If):
        branch = rest.pop(0)
        [append] = branch.body
        call = append.value
        verify_if(
            type(append) is ast.Expr
            and not branch.orelse
            and not call.keywords
            and code(call.func) == store + ".extend"
        )
        [more] = call.args
        verify_if(type(more) is ast.List)
        if values[branch.test.id]:
            pieces.append(more)
    command, *argv = [
        values[v.id] if type(v) is ast.Name else literal(v) for piece in pieces for v in piece.elts
    ]
    verify_if(re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", command) and len(argv) <= 16)
    _, launch = assigned(rest[0])
    [param] = launch.args
    verify_if(code(launch.func) == "subprocess.Popen" and param.id == store)
    fields = kwargs(launch)
    verify_if(
        set(fields) == {"stderr", "stdout", "cwd"}
        and code(fields["stderr"]) == "subprocess.STDOUT"
        and code(fields["stdout"]) == "subprocess.PIPE"
    )
    expr = fields["cwd"]
    root = expr.left.value.id
    verify_if(
        type(expr.op) is ast.Div
        and expr.left.attr == "parent"
        and code(module[root]) == "Path(__file__).parent"
    )
    verify_if(not ids(selected) & {root, "subprocess"} and "/" in path)
    cwd = PurePosixPath(path).parents[1] / ordinary(literal(expr.right))
    verify_if(any(cwd in PurePosixPath(f).parents for f in files))

    def consume(notes, entry):
        symbol = path + "::" + selected.name
        notes.pop("argument", symbol, launch, f"Arguments {argv!r} in {cwd}.")
        notes.pop(
            "activation", symbol, launch, f"Assume {command} resolves to [project.scripts] {entry}."
        )
        notes.pop("invocation", sid, invoke, "Bind literal keywords on the returned callable.")
        notes.pop("return", path + "::" + name, returned, "Return the actual request parameter.")
        notes.pop("fixture", path + "::" + name, deco, f"First parameter names {selected.name}.")
        notes.pop("test", sid, test, "Enter the parametrized test.")

    return command, argv, consume


def options(defs, argv):
    values = {}
    i = 0
    while i < len(argv):
        key = argv[i]
        verify_if(key not in values and key in defs)
        i += 1
        if "action" in defs[key]:
            values[key] = True
        else:
            value = argv[i]
            verify_if(re.fullmatch(r"[a-zA-Z0-9_./: -]+", value))
            # A long-option-looking *single token* containing a space is
            # positional in this restricted argparse grammar.
            if value[0] == "-":
                verify_if(value[:2] == "--" and " " in value)
            values[key] = value
            i += 1
    seen = sorted(values)
    args = {}
    for key, meta in defs.items():
        verify_if("required" not in meta or key in values)
        args[key[2:].replace("-", "_")] = values.get(key, False if "action" in meta else None)
    return seen, args


def console(files, extra, sid, target, notes):
    path, name = target.split("::")
    cls, member = name.split(".")
    source = parse_module(files, path)
    verify_if(all(source[k] == k for k in ("os", "subprocess", "shlex")))
    obj = source[cls]
    verify_if(not (obj.keywords or obj.bases or obj.decorator_list or obj.type_params))
    methods = {}
    for fn in statements(obj):
        verify_if(type(fn) is ast.FunctionDef and not fn.decorator_list and fn.name not in methods)
        verify_if(not fn.name.startswith("__") or fn.name == "__init__")
        methods[fn.name] = fn
    receiver = methods[member]
    [this] = args(receiver, 1)
    verify_if(not ids(receiver) & {"os", "subprocess"})
    open_fd, set_fd, protected, *_ = statements(receiver)
    [left] = open_fd.targets
    inp, out = left.elts
    verify_if(type(left) is ast.Tuple and len({inp.id, out.id, this}) == 3)
    verify_if(type(open_fd) is ast.Assign and code(open_fd.value) == "os.pipe()")
    verify_if(code(set_fd) == f"os.set_inheritable({out.id}, True)" and type(protected) is ast.Try)
    stmt = protected.body[0]
    changed = code(stmt.value.func)
    verify_if(
        type(stmt) in (ast.Expr, ast.Assign)
        and changed in ("subprocess.check_call", "subprocess.Popen")
    )
    notes.pop(
        "operation",
        target,
        stmt,
        "Enter the changed subprocess statement before any process result.",
    )
    notes.pop("prerequisite", target, set_fd, "Assume an inheritable write descriptor.")
    notes.pop("prerequisite", target, open_fd, "Assume a successful POSIX pipe.")

    command, argv, finish = check_fixture(files, sid)
    cfg = tomllib.loads(extra["pyproject.toml"])
    entry = cfg["project"]["scripts"][command]
    module, func = entry.split(":")
    package, leaf = module.split(".")
    verify_if(all(n.isidentifier() for n in (package, leaf, func)))
    verify_if(
        cfg["tool"]["setuptools"]["packages"] == [package]
        and not files[package + "/__init__.py"].strip()
    )
    verify_if(cfg["tool"]["pytest"]["ini_options"] == {"testpaths": [sid.split("/")[0]]})
    origin = package + "/" + leaf + ".py"
    table = parse_module(files, origin)
    run = table[func]
    args(run, 0)
    owner = origin + "::" + func
    parser, creation, decl, tail = program(run, table)
    ns, parse = assigned(tail[0])
    verify_if(code(parse) == parser + ".parse_args()")
    used, values = options(decl, argv)
    handle, ctor = assigned(tail[1])
    _, result = assigned(tail[2])
    verify_if(result.func.id in table and not result.args and result.func.id not in ids(run))
    invocation = result.keywords[0].value
    verify_if(code(invocation) == f"{handle}.{member}()")
    notes.pop(
        "invocation", owner, invocation, "Evaluate the first keyword before invoking the consumer."
    )
    verify_if(
        "/" in path
        and table[ctor.func.id] == path[:-3].replace("/", ".") + "." + cls
        and ctor.func.id not in ids(run)
    )
    verify_if(not ctor.args)
    init = methods["__init__"]
    verify_if(
        not ids(init) & {"shlex", "subprocess"}
        and all(type(d) is ast.Constant for d in init.args.defaults)
    )
    a = init.args
    verify_if(not any((a.vararg, a.kwarg, a.kwonlyargs, a.posonlyargs)))
    first, *fields = [f.arg for f in a.args]
    given = kwargs(ctor)
    verify_if(set(given) == set(fields))
    attrs = set()
    for line in statements(init):
        [field] = line.targets
        verify_if(
            isinstance(line, ast.Assign)
            and field.value.id == first
            and field.attr.startswith("__")
            and not field.attr.endswith("__")
            and field.attr not in attrs
        )
        attrs.add(field.attr)
        key = line.value.test.id
        prop = given[key]
        verify_if(prop.value.id == ns)
        if type(values[prop.attr]) is bool:
            verify_if(code(line.value) == f"None if {key} else subprocess.DEVNULL")
        else:
            verify_if(code(line.value) == f"shlex.split({key}) if {key} else []")
    notes.pop("constructor", owner, ctor, f"Construct {path}::{cls} from validated parser values.")
    notes.pop("argument", owner, parse, f"Accept the complete option vector {used!r}.")
    notes.pop("constructor", owner, creation, "Initialize the argument parser.")
    finish(notes, entry)
    return changed


def side(files, extra, sid, target, kind, receipt):
    try:
        verify_if(len(files) <= 32 and sum(map(len, files.values())) <= 150000)
        verify_if(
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
        notes = Notes(receipt, target)
        if kind == "script":
            changed = script(files, sid, target, notes)
        else:
            verify_if(kind == "console")
            changed = console(files, extra, sid, target, notes)
        verify_if(not notes.pending)
        return changed
    except (
        KeyError,
        AttributeError,
        IndexError,
        TypeError,
        RecursionError,
        SyntaxError,
        OverflowError,
    ) as exc:
        raise ValueError("Incomplete source evidence") from exc


def verify(pair, old, sid, row, *, extra, revisions):
    runner(pair, extra, revisions)
    try:
        verify_if(
            set(row) == {"before", "after", "action", "kind", "assumptions"}
            and row["action"] == "add"
        )
        target = row["before"]["target"]
        path = target.split("::")[0]
        verify_if(
            is_test_file(sid.split("::")[0]) and not is_test_file(path) and sid not in old.veto
        )
        verify_if(
            any(
                v["symbol"] == target and v["status"] == "modified" and v["path"] == path
                for v in old.changes
            )
        )
        expected = {
            "console": ["posix-pipe-v1", "project-script-v1", "pytest-param-v1"],
            "script": ["python-script-v1"],
        }
        verify_if(row["assumptions"] == expected[row["kind"]])
        before = side(pair.base.files, extra["base"], sid, target, row["kind"], row["before"])
        after = side(pair.head.files, extra["head"], sid, target, row["kind"], row["after"])
        verify_if(before != after)
    except (KeyError, AttributeError, IndexError, TypeError) as exc:
        raise ValueError("Inconsistent process certificate") from exc
