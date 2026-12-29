"""Closed syntax and certificate vocabulary for constructor-flow-v1.

Declarations are inert. The two proof passes bind imports, arguments,
fields and the first difference separately.
"""

import ast
import keyword
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import body, headers, span
from scripts.meridian_ownership import source_text

VERSION = "constructor-flow-v1"
SIDES = (("base", "before"), ("head", "after"))
TYPES = {"str", "bool", "int", "dict", "list", "float", "tuple", "bytes", "set"}
STANDARD = {"os", "logging", "datetime", "pickle", "pytest"}
MAX_CASES = 64


def valid(word):
    return (
        word.isascii()
        and word.isidentifier()
        and not keyword.iskeyword(word)
        and not word.startswith("__")
    )


def scalar(n):
    return isinstance(n, ast.Constant) and (
        type(n.value) in (bool, type(None))
        or type(n.value) is str
        and len(n.value) <= 512
        or type(n.value) is int
        and n.value.bit_length() <= 64
    )


def annotation(n):
    if n is None or isinstance(n, ast.Constant) and n.value is None:
        return
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr):
        require(
            not (isinstance(n.left, ast.Constant) and isinstance(n.right, ast.Constant)),
            "Two nulls cannot form a type union",
        )
        annotation(n.left)
        annotation(n.right)
    else:
        require(isinstance(n, ast.Name) and n.id in TYPES, "Unresolved annotation")


def plain(fn):
    a = fn.args
    require(
        isinstance(fn, ast.FunctionDef)
        and not fn.type_params
        and not (a.posonlyargs or a.vararg or a.kwarg or a.kwonlyargs)
        and len(a.args) <= 12
        and all(scalar(n) for n in a.defaults),
        "Unsupported signature",
    )
    for arg in a.args:
        require(valid(arg.arg), "Private parameter")
        annotation(arg.annotation)
    annotation(fn.returns)


def synchronous(fn):
    require(
        not any(
            isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Await,
                    ast.AsyncFor,
                    ast.AsyncWith,
                    ast.Global,
                    ast.Nonlocal,
                ),
            )
            for n in ast.walk(fn)
        ),
        "Deferred or external binding",
    )


def startup_import(n):
    if isinstance(n, ast.Import):
        require(all(a.name in STANDARD and a.asname is None for a in n.names), "Unverified startup")
        return [a.name for a in n.names]
    require(
        isinstance(n, ast.ImportFrom)
        and not n.level
        and n.module == "datetime"
        and all(a.name in ("datetime", "timedelta") and not a.asname for a in n.names),
        "Unknown external import",
    )
    return [a.name for a in n.names]


def literal_tree(n):
    return all(
        isinstance(x, (ast.Dict, ast.List, ast.Tuple, ast.Load)) or scalar(x) for x in ast.walk(n)
    ) and not any(isinstance(x, ast.Dict) and not all(map(scalar, x.keys)) for x in ast.walk(n))


def declarations(tree, provider):
    """No executable class bodies, descriptors, collection hooks or ambient rebinding."""
    seen = set()
    require(sum(isinstance(n, ast.Assign) for n in tree.body) <= 8, "Module alias bound")
    for n in body(tree):
        if isinstance(n, ast.Import) or isinstance(n, ast.ImportFrom) and n.module == "datetime":
            keys = startup_import(n)
        elif provider and isinstance(n, ast.Assign):
            require(
                "logging" in seen
                and ast.unparse(n.value) == "logging.getLogger(__name__)"
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name),
                "Unclosed startup",
            )
            keys = [n.targets[0].id]
        elif provider:
            require(
                isinstance(n, ast.ClassDef)
                and not (n.bases or n.keywords or n.decorator_list or n.type_params)
                and len(n.body) <= 64,
                "Dynamic class",
            )
            keys = [n.name]
            methods = set()
            for fn in body(n):
                plain(fn)
                require(
                    fn.name not in methods
                    and (valid(fn.name) or fn.name == "__init__")
                    and fn.name not in TYPES | {"staticmethod"}
                    and (
                        not fn.decorator_list
                        or len(fn.decorator_list) == 1
                        and isinstance(fn.decorator_list[0], ast.Name)
                        and fn.decorator_list[0].id == "staticmethod"
                    ),
                    "Dynamic class binding",
                )
                methods.add(fn.name)
        elif isinstance(n, ast.ImportFrom):
            require(
                not n.level and n.module and len(n.names) == 1 and valid(n.names[0].name),
                "Unsupported test import",
            )
            keys = [n.names[0].asname or n.names[0].name]
        elif isinstance(n, ast.Assign):
            require(
                len(n.targets) == 1
                and type(n.targets[0]) is ast.Name
                and type(n.value) is ast.Name
                and n.value.id in seen,
                "Unclosed alias",
            )
            keys = [n.targets[0].id]
        else:
            plain(n)
            require(n.name.startswith("test_"), "Module hook")
            require(len(n.decorator_list) <= 1, "Stacked registration")
            for dec in n.decorator_list:
                synchronous(n)
                require(
                    "pytest" in seen
                    and isinstance(dec, ast.Call)
                    and ast.unparse(dec.func) == "pytest.mark.parametrize"
                    and len(dec.args) == 2
                    and not dec.keywords
                    and len(n.args.args) == 1
                    and not n.args.defaults
                    and isinstance(dec.args[0], ast.Constant)
                    and dec.args[0].value == n.args.args[0].arg != "request"
                    and isinstance(dec.args[1], (ast.List, ast.Tuple))
                    and 0 < len(dec.args[1].elts) <= 64
                    and literal_tree(dec.args[1]),
                    "Dynamic registration",
                )
            keys = [n.name]
        for key in keys:
            require(
                valid(key)
                and (
                    key not in STANDARD
                    or isinstance(n, ast.Import)
                    or isinstance(n, ast.ImportFrom)
                    and n.module == "datetime"
                )
                and key not in seen | TYPES | {"staticmethod", "pytestmark"}
                and not key.startswith(("setup_", "pytest_")),
                "Competing binding",
            )
            seen.add(key)


def syntax(files):
    require(len(files) <= 16 and sum(map(len, files.values())) <= 100000, "Inventory bound")
    remaining = 10000
    trees = {}
    for path, text in sorted(files.items()):
        source_text(text)
        parts = PurePosixPath(path).parts
        require(
            path.endswith(".py")
            and len(parts) <= 6
            and path == "/".join(parts)
            and all(valid(k) for k in parts[:-1])
            and (valid(parts[-1][:-3]) or parts[-1] == "__init__.py")
            and parts[0].removesuffix(".py") not in sys.stdlib_module_names | STANDARD
            and parts[-1] not in {"conftest.py", "sitecustomize.py", "usercustomize.py"}
            and parts[-1][:-3] not in STANDARD,
            "Shadowed module",
        )
        root = ast.parse(text)
        remaining -= sum(1 for _ in ast.walk(root))
        require(remaining >= 0, "Syntax bound")
        headers(root)
        trees[path] = root
    return trees


def inventory(trees, path, test):
    """Restrict the entire import surface to one provider, its packages and the test."""
    require(
        is_test_file(test) and not is_test_file(path) and not path.endswith("/__init__.py"),
        "Invalid roles",
    )
    parents = {
        str(folder / "__init__.py")
        for p in [path, test]
        for folder in PurePosixPath(p).parents
        if folder.parts
    }
    require(trees.keys() <= {path, test} | parents, "Competing module")
    require(
        all(p.removesuffix(".py") + "/__init__.py" not in trees for p in (path, test)),
        "A package takes precedence over the same-named module",
    )
    for folder in PurePosixPath(path).parents:
        if folder.parts:
            require(str(folder / "__init__.py") in trees, "Missing package owner")
    declarations(trees[path], True)
    declarations(trees[test], False)


def configuration(extra, revision):
    require(set(extra) <= {"pyproject.toml"}, "Unresolved runner configuration")
    if extra:
        data = tomllib.loads(extra["pyproject.toml"])
        require(
            data.keys() <= {"project", "build-system", "tool"}
            and data.get("tool", {}).keys() <= {"poetry"}
            and data.get("tool", {}).get("poetry", {}).keys() <= {"group"}
            and not data.get("project", {}).get("entry-points"),
            "Unverified plugin or root",
        )
    for obj in revision["receipt"]["tree"]["tree"]:
        p = obj["path"]
        if not p.endswith(".py"):
            require(
                not p.endswith((".so", ".pth", ".pyd", ".pyc", ".zip", ".egg"))
                and PurePosixPath(p).name not in {"pytest.ini", "tox.ini", "setup.cfg"},
                "Unknown import effect",
            )


def identity(side, files, extra, revision):
    return canonical_hash([VERSION, side, files, extra, revision])


def link(path, node):
    return dict(path=path, site=span(node))


def argument(name, origin, expr, value):
    return dict(name=name, origin=origin, site=span(expr), value=value)


def field(stmt, value):
    return dict(name=stmt.targets[0].attr, site=span(stmt), source=span(stmt.value), value=value)


def evidence(
    identity,
    sid,
    test,
    imports,
    prefix,
    call,
    target,
    owner,
    ctor,
    args,
    fields,
    op,
    guarded,
    called,
    fn,
):
    return dict(
        identity=identity,
        test=sid,
        test_site=span(test),
        imports=imports,
        prefix=prefix,
        call=span(call),
        target=target,
        class_site=span(owner),
        constructor=span(ctor),
        arguments=args,
        fields=fields,
        operation=span(op),
        guarded_call=span(guarded) if guarded else None,
        called=called,
        helper=target.rsplit(".", 1)[0] + "." + fn.name,
        helper_site=span(fn),
    )


def report(target, ids, claims):
    return dict(
        version=VERSION,
        admission=target,
        claims=claims,
        unsupported=sorted(set(ids) - claims.keys()),
    )
