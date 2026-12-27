"""Eager package imports that reach Flask registration. Never invoke the registered callable."""

import ast
import re
from pathlib import PurePosixPath

from codeimpact.real_evaluate import blob_hash
from scripts.argument_syntax import match
from scripts.atlas_core import body, check, event, method, module, name, only
from scripts.atlas_framework import assigned, kw, plain, statements


def yaml_mapping(text):
    """An inert subset. Only indentation, plain keys, scalar leaves and singleton lists."""
    rows = text.splitlines()
    check(0 < len(rows) <= 128 and len(text) <= 8192, "Template limit")
    depth = 0
    groups = {}
    follows = False
    for i, row in enumerate(rows):
        offset = len(row) - len(row.lstrip(" "))
        check(
            offset <= 24
            and offset % 2 == 0
            and offset <= (depth + 2 if follows else depth)
            and (not follows or offset == depth + 2),
            "Unknown template indentation",
        )
        depth = offset
        if row.lstrip().startswith("- "):
            check(
                follows and re.fullmatch(r"- [a-zA-Z][a-zA-Z ]*", row.strip()), "Unknown sequence"
            )
            follows = False
            continue
        key, sep, rest = row.strip().partition(":")
        check(
            sep
            and re.fullmatch(r'([a-zA-Z$/][a-zA-Z0-9_/$]*|"[0-9]+")', key)
            and (not rest or rest.startswith(" ")),
            "Dynamic template structure",
        )
        if follows or i == 0:
            groups[depth] = set()
        check(key not in groups[depth], "Duplicate key")
        groups[depth].add(key)
        follows = not rest
        if not follows:
            check(
                re.fullmatch(
                    r"""[a-zA-Z][a-zA-Z ]*|'[a-zA-Z0-9#./ ]+'|"[a-zA-Z0-9. ]+" """.strip(),
                    rest.strip(),
                ),
                "Unknown template value",
            )
    check(not follows, "Missing leaf")


def template(rev, arg):
    check(isinstance(arg, ast.Constant) and isinstance(arg.value, str), "Unknown template path")
    p = PurePosixPath(arg.value)
    key = p.as_posix()
    check(
        not p.is_absolute()
        and ".." not in p.parts
        and p.suffix in (".yml", ".yaml")
        and rev.receipt
        and arg.value in (key, "./" + key),
        "No ordinary template provenance",
    )
    blob = only(r for r in rev.receipt["receipt"]["tree"]["tree"] if r["path"] == key)
    data = rev.extra[key]
    check(
        blob["mode"] == "100644"
        and blob["type"] == "blob"
        and blob["size"] == len(data.encode())
        and blob_hash(data.encode()) == blob["sha"],
        "Unverified template",
    )
    yaml_mapping(data)
    return key


def functions(cls, package=None):
    seen = set()
    for s in body(cls):
        if isinstance(s, ast.Assign) and package:
            k, v = assigned(s)
            check(k.isupper() and k not in seen, "Active class binding")
            if isinstance(v, ast.JoinedStr):
                check(
                    k == "STATIC_DIR"
                    and len(v.values) == 2
                    and ast.unparse(v.values[0].value) == "getattr(" + package + ", '__path__')[0]"
                    and v.values[1].value == "/static/"
                    and v.values[0].format_spec is None,
                    "Dynamic package path",
                )
            else:
                check(
                    all(
                        isinstance(x, (ast.Dict, ast.Constant, ast.Tuple, ast.Set, ast.Load))
                        for x in ast.walk(v)
                    ),
                    "Class initializer",
                )
        else:
            check(
                isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
                and s.name not in seen
                and (not s.name.startswith("__") or package and s.name == "__init__")
                and not s.type_params,
                "Active construction or competing method",
            )
            k = s.name
            check(
                not s.decorator_list
                or package
                and ast.unparse(only(s.decorator_list)) in {"property", "staticmethod"},
                "Unresolved decorator",
            )
            for a in (*s.args.defaults, *s.args.kw_defaults):
                if a is None or isinstance(a, ast.Constant) or ast.unparse(a) == "tuple()":
                    continue
                check(
                    "STATIC_DIR" in seen
                    and isinstance(a, ast.Call)
                    and ast.unparse(a.func) == "os.path.join"
                    and not a.keywords
                    and len(a.args) == 2
                    and name(a.args[0]) == "STATIC_DIR"
                    and isinstance(a.args[1].value, str),
                    "Evaluated default",
                )
            for ann in [
                s.returns,
                *[a.annotation for a in ast.walk(s.args) if isinstance(a, ast.arg)],
            ]:
                if ann:
                    check(
                        all(
                            isinstance(
                                x,
                                (
                                    ast.Name,
                                    ast.Load,
                                    ast.Constant,
                                    ast.Attribute,
                                    ast.Subscript,
                                    ast.Tuple,
                                    ast.List,
                                ),
                            )
                            for x in ast.walk(ann)
                        ),
                        "Evaluated annotation",
                    )
        seen.add(k)
    return seen


def inherited(rev, pkg, env, cls, ctor):
    base = name(only(cls.bases))
    origin = env[base]
    check(origin.startswith(".") and origin.count(".") == 2, "Unresolved parent module")
    source, kind = origin[1:].split(".")
    path = pkg + "/" + source + ".py"
    aliases, rest = statements(body(rev.tree(path)))
    check(
        all(aliases.get(k) == k for k in (pkg, "yaml", "os", "json", "typing"))
        and set(aliases.values())
        <= {
            pkg,
            "yaml",
            "os",
            "json",
            "typing",
            "collections.OrderedDict",
            "xmltodict",
            "copy",
            "jsonschema_rs",
        }
        and not aliases.keys() & {"open", "getattr", "tuple", "staticmethod", "property", kind},
        "Competing constructor binding",
    )
    parent = only(rest)
    plain(parent)
    check(parent.name == kind, "Unresolved parent class")
    functions(parent, pkg)
    init = method(parent, "__init__")
    load = method(parent, "load_file")
    parameters = [a.arg for a in init.args.args]
    check(
        not (
            init.decorator_list
            or init.args.kwonlyargs
            or init.args.vararg
            or init.args.kwarg
            or init.args.posonlyargs
        )
        and parameters[0] == "self"
        and len(init.args.defaults) == len(parameters) - 1
        and "template" in parameters
        and list(kw(ctor)) == ["template"],
        "Invalid constructor arguments",
    )
    key = template(rev, kw(ctor)["template"])
    loaded = []
    reserved = {
        s.name
        for s in body(parent) + body(cls)
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    for x in body(init):
        slot = only(x.targets) if isinstance(x, ast.Assign) else x.target
        check(
            isinstance(slot, ast.Attribute)
            and name(slot.value) == "self"
            and not slot.attr.startswith("__")
            and slot.attr not in reserved,
            "Receiver replacement",
        )
        if ast.unparse(x.value) == "self.load_file(template)":
            loaded.append(x)
        else:
            check(
                isinstance(x.value, ast.Name)
                and x.value.id in parameters
                or isinstance(x.value, ast.Constant)
                or ast.unparse(x.value) == "{}",
                "Constructor prerequisite",
            )
    check(
        [ast.unparse(d) for d in load.decorator_list] == ["staticmethod"]
        and ast.unparse(load.args) == "file_path: str"
        and match(
            body(load),
            """
        with open(file_path) as f:
            if file_path.endswith("json"):
                return json.load(f)
            else:
                return yaml.safe_load(f)
    """,
        ),
        "Unsupported template loader",
    )
    return [
        event(
            "constructor",
            path + "::" + kind + ".__init__",
            only(loaded),
            "Inherited initializer binds template to " + key,
        ),
        event(
            "prerequisite",
            path + "::" + kind + ".load_file",
            body(load)[0],
            "Pinned ordinary YAML blob. Readability under the repository root is conditional.",
        ),
    ]


def entry(rev, app_path, site, alias, pkg, target):
    env, rest = statements(body(rev.tree(app_path)))
    p, q = target.split("::")
    cname, meth = q.split(".")
    check(
        env.get("Flask") == "flask.Flask"
        and env[alias] == p[:-3].replace("/", ".") + "." + cname
        and all(v.startswith("flask.") or v == "pytest" or k == alias for k, v in env.items()),
        "Application import or competing entry point",
    )
    app, f = assigned(rest[0])
    obj, g = assigned(rest[1])
    check(
        app != obj
        and not {app, obj} & (env.keys() | {"__name__"})
        and ast.unparse(f) == "Flask(__name__)"
        and name(g.func) == alias
        and not g.args
        and ast.unparse(rest[2]) == obj + "." + meth + "(" + app + ")",
        "No eager call on the same app and extension",
    )
    check(not body(rev.tree(pkg + "/__init__.py")), "Package initializer")
    env, decl = statements(body(rev.tree(p)))
    cls = decl[0]
    check(
        len(decl) == 1
        or len(decl) == 2
        and isinstance(decl[1], ast.Assign)
        and name(only(decl[1].targets)) not in {cname, "__getattr__"}
        and name(decl[1].value) == cname,
        "Competing provider",
    )
    check(
        cname == cls.name
        and cname not in env
        and env.get("Flask") == "flask.Flask"
        and all(v.startswith(("flask.", "jinja2.", ".")) or v == "typing" for v in env.values()),
        "Competing Flask import",
    )
    plain(cls, name(only(cls.bases)) if cls.bases else None)
    keys = functions(cls)
    steps = [
        event("constructor", module(app_path), f, "Construct one Flask application."),
        event("constructor", module(app_path), g, "Construct extension from the imported class."),
    ]
    if cls.bases:
        check("load_file" not in keys, "Template loader replaced")
        steps.extend(inherited(rev, pkg, env, cls, g))
    else:
        check(not g.keywords, "No matching constructor")
    steps.append(
        event(
            "invocation", module(app_path), rest[2], "Eager initialization with that application."
        )
    )
    fn = method(cls, meth)
    check(
        not fn.decorator_list
        and len(fn.args.args) == 2
        and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)),
        "Deferred initialization",
    )
    arg = fn.args.args[1].arg
    check(
        ast.unparse(fn.args) in ("self, " + arg, "self, " + arg + ": Flask"), "Unbound application"
    )
    rows = body(fn)
    if isinstance(rows[0], ast.Assign):
        bind = only(rows[0].targets)
        check(
            isinstance(bind, ast.Subscript)
            and ast.unparse(bind.value) == arg + ".extensions"
            and isinstance(bind.slice, ast.Constant)
            and isinstance(bind.slice.value, str)
            and name(rows[0].value) == "self",
            "Other initializer",
        )
        rows = rows[1:]
    call = rows[0].value
    check(
        isinstance(rows[0], ast.Expr)
        and isinstance(call, ast.Call)
        and ast.unparse(call.func) in {arg + ".before_request", arg + ".before_first_request"}
        and not call.keywords
        and isinstance(only(call.args), ast.Lambda)
        and not ast.unparse(call.args[0].args),
        "Registration unsupported",
    )
    return [
        *steps,
        event(
            "registration",
            target,
            rows[0],
            "A zero-argument callback is supplied, not invoked here.",
        ),
        event(
            "operation",
            target,
            call.func,
            "Resolve the changed Flask registration method on the constructed application.",
        ),
    ]


def path(rev, sid, target):
    t, qual = sid.split("::")
    p, _ = target.split("::")
    pkg, _ = p.split("/")
    parent, _ = t.split("/")
    check(not body(rev.tree(parent + "/__init__.py")), "Test package initializer")
    test = rev.node(sid)
    check(
        isinstance(test, ast.FunctionDef)
        and not test.decorator_list
        and qual.startswith("test")
        and not ast.unparse(test.args),
        "Ambiguous isolated collection",
    )
    rows = body(rev.tree(t))
    env, rest = statements(rows)
    check(
        all(
            isinstance(n, ast.FunctionDef)
            and n.name.startswith("test")
            and not n.decorator_list
            and not ast.unparse(n.args)
            and not n.returns
            for n in rest
        ),
        "Test module effects",
    )
    stmt = rows[len(rows) - len(rest) - 1]
    check(
        isinstance(stmt, ast.ImportFrom)
        and not stmt.level
        and len(stmt.names) <= 8
        and all(v in ("unittest", "os") or v.startswith(stmt.module + ".") for v in env.values()),
        "Conditional or competing imports",
    )
    check(not body(rev.tree(stmt.module + "/__init__.py")), "Application package effects")
    apps = []
    for a in stmt.names:
        key = stmt.module + "/" + a.name + ".py"
        prefix, _ = statements(body(rev.tree(key)))
        for alias, v in prefix.items():
            if v == p[:-3].replace("/", ".") + "." + target.split("::")[1].split(".")[0]:
                apps.append((key, alias))
    app, alias = only(apps)
    return [
        event("test", sid, test, "Collection of this definition requires importing its module."),
        event(
            "import",
            module(t),
            stmt,
            "Import the application. Any earlier sibling examples must already be "
            "available and inert.",
        ),
        *entry(rev, app, stmt, alias, pkg, target),
    ]
