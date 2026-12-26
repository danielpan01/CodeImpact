"""Source half of the versioned pytest controller contract.

This recognizes a plugin *shape*, independently of the entry point, module,
option, controller class, constructor fields and aliases chosen by its author.
It makes no claim about the outcome of a nested test or callback after startup.
"""

import ast
import re
from dataclasses import dataclass

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, function, match, one
from scripts.scope_companion import check
from scripts.semantic_pattern import contract


def step(kind, symbol, node, detail):
    path = symbol.partition("::")[0]
    return dict(kind=kind, symbol=symbol, site=[path, node.lineno, node.end_lineno], detail=detail)


def string(node):
    check(isinstance(node, ast.Constant) and type(node.value) is str, "Expected literal text")
    return node.value


def name(node):
    check(isinstance(node, ast.Name), "Expected one name")
    return node.id


def assignment(stmt):
    check(isinstance(stmt, ast.Assign) and len(stmt.targets) == 1, "Expected single assignment")
    return stmt.targets[0], stmt.value


def keywords(call):
    result = {kw.arg: kw.value for kw in call.keywords}
    check(None not in result and len(result) == len(call.keywords), "Unknown keyword expansion")
    return result


def literals(value):
    check(isinstance(value, (ast.List, ast.Tuple)), "Expected literal sequence")
    return [string(n) for n in value.elts]


def plain(fn, *, closure=False):
    names = [a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)]
    check(len(names) == len(set(names)), "Duplicate formal parameter")
    check(
        not (
            fn.type_params
            or fn.returns
            or any(a.annotation for a in ast.walk(fn.args) if isinstance(a, ast.arg))
        ),
        "Eager header",
    )
    if not closure:
        check(
            all(isinstance(n, ast.Constant) for n in (*fn.args.defaults, *fn.args.kw_defaults)),
            "Eager default",
        )


def command(files):
    """Only an ordinary tox pytest invocation, independent of packaging commands."""
    check(set(files) == {"tox.ini"} and len(files["tox.ini"]) <= 8192, "Unknown driver settings")
    sections = {}
    for raw in files["tox.ini"].splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("["):
            check(line.endswith("]") and line not in sections, "Ambiguous tox section")
            sections[line] = []
            section = line
        else:
            check(sections, "Missing tox section")
            sections[section].append(line)
    check(set(sections).isdisjoint({"[pytest]", "[tool:pytest]"}), "Additional pytest settings")
    check(
        not any(s.lower().startswith(("[testenv:py", "[testenv:cp")) or "{" in s for s in sections),
        "Version-specific environment override",
    )
    check(
        all(line.startswith("envlist =") for line in sections.get("[tox]", [])),
        "Additional tox settings",
    )
    env = sections.get("[testenv]", [])
    check(
        len(env) >= 6
        and env[0] == "deps ="
        and env[-2] == "commands ="
        and set(env[1:-2])
        in ({"pytest", "pytest-xdist", "flaky"}, {"pytest", "pytest-xdist", "flaky", "coverage"})
        and env[-1]
        in ("pytest -v", "python -m pytest -v", "coverage run --parallel -m pytest -v {posargs}"),
        "Runner options or dependencies beyond audited scenario",
    )


def requirement(text):
    """Only unconditional names, exact pins or a release-number lower bound."""
    versions = {"pytest": (7, 4, 4), "pytest-metadata": (3, 1, 1)}
    match = re.fullmatch(
        r"(pytest(?:-metadata)?)(?:(==|>=)([0-9]{1,3}(?:\.[0-9]{1,3}){0,2}))?", text
    )
    check(match, "Unknown version marker or operator")
    key, op, value = match.groups()
    if op:
        parts = tuple(map(int, value.split(".")))
        requested = parts + (0,) * (3 - len(parts))
        check(
            versions[key] == requested or op == ">=" and versions[key] > requested,
            "Package requirement excludes the driver scenario",
        )
    return key


def metadata(rows, kw):
    """Accept plain declarations and a conventional long-description read as syntax.

    No file is opened. Availability of the installed distribution is an explicit
    prerequisite, distinct from proving a package build would succeed.
    """
    doc = None
    if not match(rows, "from setuptools import setup"):
        bindings = contract(
            rows,
            """
            from os import path
            import sys
            from setuptools import setup
            if sys.version_info < (3, 0):
                from io import open
            role_directory = path.abspath(path.dirname(__file__))
            with open(path.join(role_directory, ANY_CONSTANT), encoding="utf-8") as role_file:
                role_description = role_file.read()
            """,
        )
        names = set(bindings.values())
        check(
            len(names) == 3 and names.isdisjoint({"setup", "open", "sys", "path", "__file__"}),
            "Shadowed packaging metadata",
        )
        doc = bindings["description"]
    for key, value in kw.items():
        if key in {"install_requires", "entry_points", "packages"}:
            continue
        if key == "classifiers":
            literals(value)
        elif key == "long_description" and doc:
            check(name(value) == doc, "Unverified packaging description")
        else:
            check(
                key
                in {
                    "name",
                    "description",
                    "long_description",
                    "long_description_content_type",
                    "author",
                    "author_email",
                    "version",
                    "url",
                    "license",
                },
                "Unsupported package customization",
            )
            string(value)


def registration(rev):
    """Check the declared installed target, without running packaging code."""
    tree = rev.tree("setup.py")
    names = rev.names("setup.py")
    check(
        not names.wildcard
        and names.counts["setup"] == 1
        and "setup" not in names.blocked
        and any(match([s], "from setuptools import setup") for s in body(tree)),
        "Unresolved packaging callable",
    )
    row = body(tree)[-1]
    check(
        isinstance(row, ast.Expr)
        and isinstance(row.value, ast.Call)
        and dotted(row.value.func) == "setup"
        and not row.value.args,
        "Missing setup declaration",
    )
    kw = keywords(row.value)
    metadata(body(tree)[:-1], kw)
    deps = literals(kw["install_requires"])
    check(
        len(deps) == 2 and {requirement(x) for x in deps} == {"pytest", "pytest-metadata"},
        "Dependencies inconsistent with scenario",
    )
    eps = kw["entry_points"]
    check(
        isinstance(eps, ast.Dict) and string(one(eps.keys)) == "pytest11", "Missing pytest11 group"
    )
    entry = one(literals(one(eps.values)))
    key, sep, module = entry.partition("=")
    key, module = key.strip(), module.strip()
    check(
        sep
        and key.isidentifier()
        and "." in module
        and all(part.isidentifier() for part in module.split("."))
        and module.rpartition(".")[0] in literals(kw["packages"])
        and module in rev.modules,
        "Unresolved pytest11 module",
    )
    check(
        rev.modules[module].endswith(".py") and not rev.modules[module].startswith("src/"),
        "Unsupported package mapping",
    )
    return rev.modules[module], step(
        "registration",
        "setup.py::<module>",
        eps,
        f"Installed pytest11 scenario selects {key} → {module}",
    )


def option_table(tree, path):
    fn = function(tree, "pytest_addoption", "parser")
    first, *rest = body(fn)
    group, call = assignment(first)
    check(
        isinstance(call, ast.Call)
        and dotted(call.func) == "parser.getgroup"
        and 1 <= len(call.args) <= 2
        and all(string(a) for a in call.args)
        and not call.keywords
        and not fn.args.defaults,
        "Unknown option group",
    )
    dests = {}
    for row in rest:
        check(
            isinstance(row, ast.Expr) and isinstance(row.value, ast.Call), "Unsupported option code"
        )
        call = row.value
        check(
            dotted(call.func) in {name(group) + ".addoption", name(group) + "._addoption"},
            "Unresolved option registration",
        )
        flag = string(one(call.args))
        check(re.fullmatch(r"--[a-z][a-z0-9-]{1,62}", flag), "Unsupported flag")
        dest = flag[2:].replace("-", "_")
        check(dest not in dests, "Competing option bindings")
        kw = keywords(call)
        if "help" in kw:
            string(kw.pop("help"))
        if set(kw) == {"action", "default"} and string(kw["action"]) == "store_true":
            check(
                isinstance(kw["default"], ast.Constant) and kw["default"].value is False,
                "Unknown activation default",
            )
            t = "bool"
        elif set(kw) == {"default", "nargs"} and string(kw["nargs"]) == "+":
            check(
                isinstance(kw["default"], ast.List) and not kw["default"].elts,
                "Unresolved list default",
            )
            t = "list"
        elif set(kw) == {"type"} and dotted(kw["type"]) == "int":
            t = "int"
        elif (
            set(kw) == {"type", "default"}
            and string(kw["default"])
            and match([ast.Expr(value=kw["type"])], "lambda x: None if x.lower() == 'none' else x")
        ):
            t = "optional-file"
        else:
            check(False, "Unverified option converter")
        dests[dest] = (flag, t, step("argument", path + "::" + fn.name, call, f"{flag} ({t})"))
    return dests


def controller(tree, path, options):
    fn = function(tree, "pytest_configure", "config")
    cond, switch, create, *tail = body(fn)
    check(
        not fn.args.defaults
        and isinstance(cond, ast.If)
        and isinstance(cond.test, ast.UnaryOp)
        and isinstance(cond.test.op, ast.Not)
        and isinstance(cond.test.operand, ast.Attribute)
        and dotted(cond.test.operand.value) == "config.option"
        and not cond.orelse
        and match(cond.body, "return"),
        "Unproved enable gate",
    )
    flag, kind, enable = options[cond.test.operand.attr]
    check(kind == "bool", "Non-boolean activation")
    check(
        isinstance(switch, ast.If)
        and match([ast.Expr(value=switch.test)], "hasattr(config, 'workerinput')"),
        "Unresolved controller role",
    )
    local, receiver = assignment(one(switch.orelse))
    worker, other = assignment(one(switch.body))
    target, call = assignment(create)
    binding = {name(local), name(target), name(receiver), name(other), "config", "hasattr"}
    check(
        len(binding) == 6
        and name(local) == name(worker)
        and isinstance(call, ast.Call)
        and name(call.func) == name(local)
        and name(one(call.args)) == "config"
        and not call.keywords,
        "Unknown receiver or constructor argument",
    )
    check(len(tail) in (1, 2), "Unknown registration")
    if len(tail) == 2:
        field, value = assignment(tail[0])
        check(
            isinstance(field, ast.Attribute)
            and name(field.value) == "config"
            and name(value) == name(target),
            "Unknown config assignment",
        )
    register = tail[-1]
    check(
        isinstance(register, ast.Expr)
        and isinstance(register.value, ast.Call)
        and dotted(register.value.func) == "config.pluginmanager.register"
        and name(one(register.value.args)) == name(target)
        and not register.value.keywords,
        "Unknown plugin registration shape",
    )
    symbol = path + "::" + fn.name
    return (
        name(receiver),
        flag,
        [
            enable,
            step("driver", symbol, cond, f"pytest_configure sees {flag} enabled"),
            step("branch", symbol, switch.orelse[0], f"No workerinput, select {name(receiver)}"),
            step("constructor", symbol, call, f"{name(local)}(config) constructs {name(receiver)}"),
        ],
    )


def class_init(tree, cls):
    check(
        not cls.keywords and not cls.decorator_list and not cls.type_params,
        "Unknown controller class creation",
    )
    init = function(cls, "__init__")
    for method in body(cls):
        if isinstance(method, ast.FunctionDef):
            check(
                not method.name.startswith("__") or method.name == "__init__",
                "Special receiver semantics",
            )
        else:
            # pytest 7.4.4 defines this hook. The compatibility arm is dormant.
            check(
                isinstance(method, ast.If)
                and not method.orelse
                and match(
                    [ast.Expr(value=method.test)],
                    "not hasattr(_pytest.hookspec, 'pytest_warning_recorded')",
                ),
                "Unknown controller class effect",
            )
    return init


def params(fn):
    args = fn.args
    check(not args.kwonlyargs and not args.posonlyargs, "Unsupported constructor signature")
    return [a.arg for a in args.args]


def writes(nodes, rev, path, instance, argument):
    """Check every statement preceding and including the candidate operation."""
    for stmt in nodes:
        target, value = assignment(stmt)
        check(
            isinstance(target, ast.Attribute)
            and name(target.value) == instance
            and not target.attr.startswith("__"),
            "Unknown constructor mutation",
        )
        if isinstance(value, ast.Call):
            call = dotted(value.func)
            check(
                not value.args
                and not value.keywords
                and call in {"OrderedDict", "logging.getLogger"}
                and any(
                    match(
                        [s],
                        "import logging"
                        if call == "logging.getLogger"
                        else "from collections import OrderedDict",
                    )
                    for s in rev.tree(path).body
                ),
                "Unknown constructor call",
            )
        else:
            check(
                isinstance(value, ast.Constant)
                or (isinstance(value, ast.List) and not value.elts)
                or (argument is not None and dotted(value) == argument),
                "Unknown field value",
            )


@dataclass(frozen=True)
class Controller:
    path: str
    target: str
    flag: str
    options: dict
    prefix: list
    assignments: list


def resolve(rev, supplemental):
    command(supplemental)
    path, entry = registration(rev)
    tree = rev.tree(path)
    names = rev.names(path)
    check(
        not names.wildcard
        and max(names.counts.values(), default=0) == 1
        and {"int", "hasattr", "staticmethod"}.isdisjoint(names.counts),
        "Shadowed plugin binding",
    )
    options = option_table(tree, path)
    receiver, flag, steps = controller(tree, path, options)
    prefix = [entry, *steps]
    classes = {s.name: s for s in tree.body if isinstance(s, ast.ClassDef)}
    cls = classes[receiver]
    init = class_init(tree, cls)
    args = params(init)
    statements = body(init)
    target = path + "::" + receiver + ".__init__"
    if cls.bases:
        base = name(one(cls.bases))
        parent = classes[base]
        base_init = class_init(tree, parent)
        check(
            not parent.bases
            and len(args) == 1
            and not init.args.defaults
            and init.args.vararg
            and init.args.kwarg
            and parent.lineno < cls.lineno,
            "Unsupported controller inheritance",
        )
        forward, *statements = statements
        check(
            isinstance(forward, ast.Expr) and isinstance(forward.value, ast.Call),
            "Missing base delegation",
        )
        call = forward.value
        check(
            dotted(call.func) == base + ".__init__"
            and len(call.args) == 2
            and name(call.args[0]) == args[0]
            and isinstance(call.args[1], ast.Starred)
            and name(call.args[1].value) == init.args.vararg.arg
            and len(call.keywords) == 1
            and call.keywords[0].arg is None
            and name(call.keywords[0].value) == init.args.kwarg.arg
            and base not in {args[0], init.args.vararg.arg, init.args.kwarg.arg},
            "Unresolved forwarded config",
        )
        check(
            len(params(base_init)) == 2 and not (base_init.args.vararg or base_init.args.kwarg),
            "Unknown parent constructor",
        )
        writes(body(base_init), rev, path, *params(base_init))
        prefix.append(step("constructor", target, forward, f"Forward config to {base}.__init__"))
        argument = None
    else:
        check(
            len(args) == 2 and not (init.args.vararg or init.args.kwarg),
            "Unknown constructor signature",
        )
        argument = args[1]
    check(len(statements) <= 32, "Constructor limit")
    writes(statements, rev, path, args[0], argument)
    return Controller(
        path, target, flag, {k: t for k, t, _ in options.values()}, prefix, statements
    )


def operation(old, new):
    """Pair insertion boundaries explicitly. Never invent a statement in the older tree."""
    check(old.target == new.target and old.flag == new.flag, "Controller changed across revisions")
    a, b = ([ast.dump(n) for n in c.assignments] for c in [old, new])
    i = next(i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y)
    if a[i:] == b[i + 1 :]:
        return i, ("boundary", "inserted")
    check(a[i + 1 :] == b[i + 1 :], "Ambiguous constructor edit")
    return i, ("modified", "modified")
