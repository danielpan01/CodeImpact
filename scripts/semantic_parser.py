"""Bilateral path closure for finite parser inputs. Never run a target parser."""

import ast
from copy import copy

from codeimpact.analyzer import import_targets
from codeimpact.discovery import is_test_file
from scripts import semantic_cursor, semantic_exception
from scripts.argument_syntax import DECLINE, body, guard, one
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import DYNAMIC, SIDES, Context, literal, private
from scripts.semantic_literal import scan as scan

EXTERNAL = {
    "__future__",
    "typing",
    "typing_extensions",
    "collections",
    "string",
    "sys",
    "inspect",
    "textwrap",
    "pytest",
    "unittest",
    "re",
    "django",
    "rest_framework",
    "math",
}
PROTECTED = {
    "pytest_plugins",
    "pytestmark",
    "setup_function",
    "setup_module",
    "teardown_function",
    "teardown_module",
    "setUpModule",
    "tearDownModule",
    "classmethod",
    "staticmethod",
    "property",
    "len",
    "Exception",
    "ValueError",
    "__getattr__",
    "__getattribute__",
    "__init_subclass__",
    "__setattr__",
    "__new__",
    "__get__",
    "__set__",
    "__set_name__",
    "__class__",
    "__dict__",
    "__del__",
}


def shell(n, **changes):
    clone = copy(n)
    for k, v in changes.items():
        setattr(clone, k, v)
    return ast.dump(clone)


def passive(fn, test=False):
    guard(
        not fn.type_params
        and not fn.args.posonlyargs
        and not fn.args.kw_defaults
        and not (fn.args.vararg or fn.args.kwarg)
    )
    guard(all(literal(x) for x in fn.args.defaults))
    if test:
        guard(not fn.args.defaults)
        guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)))
    for root in (fn.args, fn.returns):
        if root:
            guard(
                not any(
                    isinstance(n, (ast.Call, ast.NamedExpr, ast.Lambda)) for n in ast.walk(root)
                )
            )
    if fn.decorator_list:
        d = one(fn.decorator_list)
        if test and isinstance(d, ast.Call):
            semantic_cursor.params(fn)
        else:
            guard(isinstance(d, ast.Name) and d.id in ({"classmethod"} if test else {"property"}))


def imports(rev, path, n):
    names, modules = import_targets(n, path, rev.modules)
    guard(len(names) == len(n.names))
    guard(all(m in rev.modules or m.split(".")[0] in EXTERNAL for m in modules))
    guard(all(local not in PROTECTED and local not in DYNAMIC for local, _ in names))
    critical = {
        "re",
        "string",
        "sys",
        "cast",
        "pytest",
        "Literal",
        "TestCase",
        "unittest",
        "runtime_checkable",
        "__future__",
    }
    guard(all(not a.asname or a.asname not in critical for a in n.names))
    if isinstance(n, ast.ImportFrom):
        for a in n.names:
            if a.name in critical:
                guard(
                    (
                        n.module in {"typing", "typing_extensions"}
                        and a.name in {"cast", "Literal", "runtime_checkable"}
                    )
                    or (n.module == "unittest" and a.name == "TestCase")
                )


def environment(rev, provider):
    guard(EXTERNAL.isdisjoint(k.split(".")[0] for k in rev.modules))
    for path in rev.modules.values():
        if path == "setup.py":
            continue
        guard(not path.endswith("conftest.py"))
        test = is_test_file(path)
        tree = rev.tree(path)
        names = rev.names(path)
        guard(
            not names.wildcard
            and PROTECTED.isdisjoint(names.counts)
            and "__test__" not in names.counts
        )
        guard(
            all(
                v == 1
                for k, v in names.counts.items()
                if k not in {"Self", "Protocol", "Literal", "runtime_checkable"}
            )
        )
        for item in body(tree):
            if isinstance(item, (ast.ImportFrom, ast.Import)):
                imports(rev, path, item)
            elif isinstance(item, ast.If) and not test:
                guard(ast.unparse(item.test) in ("TYPE_CHECKING", "sys.version_info >= (3, 8)"))
                for n in [*item.body, *item.orelse]:
                    guard(
                        isinstance(n, ast.ImportFrom)
                        and n.module in {"typing", "typing_extensions"}
                    )
                    imports(rev, path, n)
            elif isinstance(item, ast.FunctionDef):
                guard(not item.name.startswith(("setup_", "teardown_", "pytest_")))
                passive(item, test)
                if test:
                    guard(item.name.startswith("test_"))
                    guard(item.decorator_list or not ast.unparse(item.args))
            elif isinstance(item, ast.ClassDef):
                guard(not (item.type_params or item.keywords))
                guard(
                    all(
                        isinstance(b, ast.Name) or ast.unparse(b) == "unittest.TestCase"
                        for b in item.bases
                    )
                )
                guard(all(ast.unparse(d) == "runtime_checkable" for d in item.decorator_list))
                members = set()
                for n in body(item):
                    if isinstance(n, ast.FunctionDef):
                        guard(
                            not private(n.name)
                            and n.name not in PROTECTED
                            and n.name not in members
                        )
                        members.add(n.name)
                        guard(not n.name.startswith("pytest_"))
                        passive(n, test)
                    elif isinstance(n, ast.AnnAssign) and not test and path != provider:
                        guard(
                            n.value is None
                            or literal(n.value)
                            or isinstance(n.value, ast.List)
                            and not n.value.elts
                        )
                        guard(n.target.id not in PROTECTED)
                    elif (
                        isinstance(n, ast.Assign)
                        and isinstance(n.value, ast.Tuple)
                        and not n.value.elts
                    ):
                        guard(one(n.targets).id not in PROTECTED)
                    elif isinstance(n, ast.Assign) and path == provider:
                        guard(one(n.targets).id not in PROTECTED)
                        guard(
                            literal(n.value)
                            or (
                                isinstance(n.value, ast.Call)
                                and ast.unparse(n.value.func) == "re.compile"
                            )
                        )
                    else:
                        guard(isinstance(n, ast.Pass))
            else:
                guard(
                    isinstance(item, ast.Assign) and one(item.targets).id == "__all__" and not test
                )
                guard(
                    isinstance(item.value, (ast.List, ast.Tuple))
                    and all(literal(x) for x in item.value.elts)
                )
        for n in rev.walk(path):
            if isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr)):
                guard(False)
            if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
                guard(n.attr not in PROTECTED | {"digits", "whitespace", "compile", "parametrize"})
                guard(
                    isinstance(n.value, ast.Name)
                    and (n.value.id in {"self", "node"} or n.attr == "mutable")
                )
            if isinstance(n, ast.Name):
                if n.id in DYNAMIC:
                    # Deferred visitor utilities live in a different, non-importing module.
                    guard(not test and path != provider and n.id in {"setattr", "vars"})
            if isinstance(n, ast.Attribute):
                guard(n.attr not in DYNAMIC)
            if isinstance(n, ast.alias):
                guard(n.name not in DYNAMIC)


def packaging(a, b):
    """Only a passive version literal differs in packaging, outside collection."""
    for tree in (a, b):
        call = tree.body[-1].value
        guard(isinstance(call, ast.Call) and ast.unparse(call.func) == "setuptools.setup")
        version = one(n for n in call.keywords if n.arg == "version")
        guard(isinstance(version.value, ast.Constant) and type(version.value.value) is str)

    def strip(t):
        call = t.body[-1].value
        return shell(t, body=t.body[:-1]), shell(
            call, keywords=[n for n in call.keywords if n.arg != "version"]
        )

    guard(strip(a) == strip(b))


def normalize(rev, path, provider, edits, test):
    t = rev.tree(path)
    rows = []
    for stmt in t.body:
        if isinstance(stmt, ast.ClassDef):
            members = []
            for n in stmt.body:
                if isinstance(n, ast.FunctionDef):
                    if path == provider and stmt.name + "." + n.name in edits:
                        members.append(shell(n, body=[]))
                        continue
                    if test and n.name.startswith("test_"):
                        guard(not n.decorator_list)
                        continue
                members.append(ast.dump(n))
            rows.append((shell(stmt, body=[]), members))
        elif test and isinstance(stmt, ast.FunctionDef) and stmt.decorator_list:
            semantic_cursor.params(stmt)
            rows.append((shell(stmt, decorator_list=[]), ast.dump(stmt.decorator_list[0].args[0])))
        else:
            rows.append(ast.dump(stmt))
    return rows


def independent(ctx, sid, row):
    a, b = ctx.revision("base"), ctx.revision("head")
    path = sid.partition("::")[0]
    provider, qual = row["provider"].split("::")
    edits = {qual}
    if "dispatch" in row:
        edits.add(row["dispatch"].split("::")[1])
    guard(a.files.keys() == b.files.keys() and a.files[provider] != b.files[provider])
    guard(ast.dump(a.definition(sid)) == ast.dump(b.definition(sid)))
    for file in sorted(b.files):
        if a.files[file] == b.files[file]:
            continue
        if file == "setup.py":
            packaging(a.tree(file), b.tree(file))
            continue
        guard(file in {path, provider})
        guard(
            normalize(a, file, provider, edits, file == path)
            == normalize(b, file, provider, edits, file == path)
        )


def prove(pair, sid, review, *, context=None):
    ctx = context or Context(pair, cold=False)
    kind = "exception" if "." in sid.partition("::")[2] else "parser"
    row = dict(
        kind=kind, action="retain", reason="Missing bilateral construction or cursor evidence."
    )
    try:
        check(
            review and review["base"] and review["base"] == review["head"],
            "Missing or changed test configuration.",
        )
        for path, text in review["head"].items():
            guard(
                not path.endswith(".py")
                and not any(
                    word in text.lower()
                    for word in (
                        "pytest_plugins",
                        "-p ",
                        "pythonpath",
                        "conftest",
                        "usefixtures",
                        "autouse",
                    )
                )
            )
        for side, key in SIDES:
            rev = ctx.revision(key)
            rule = semantic_exception if kind == "exception" else semantic_cursor
            f = rule.proof(rev, sid)
            if kind == "parser":
                shape = f.pop("normalized")
                if side == "before":
                    previous = shape
                else:
                    check(previous == shape, "Different parser effects beyond the signed guard.")
            row[side] = f
            check(f["fails"], f["reason"])
            environment(rev, f["provider"].partition("::")[0])
        a, b = row["before"], row["after"]
        check(a["provider"] == b["provider"], "Receiver changed.")
        if kind == "parser":
            guard(a["dispatch"] == b["dispatch"] and not a["signed"] and b["signed"])
        independent(ctx, sid, a)
        row.update(action="remove", reason=a["reason"])
    except DECLINE as e:
        if isinstance(e, Blocked):
            row["reason"] = str(e)
    return row
