"""Lookup at a first comparison, including an unbound qualifier on one side.

The unit under review is operand evaluation. Neither successful lookup,
comparison result, nor a later branch is inferred.
"""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import (
    DECLINE,
    SIDES,
    Context,
    body,
    check,
    check_sites,
    event,
    module,
    name,
    only,
    span,
)
from scripts.horizon_scope import block, ordinary_module
from scripts.horizon_values import arguments, value

REASON = "An explicit first call reaches the changed threshold lookup."
LIBS = {
    "import datetime",
    "import json",
    "import string",
    "from os.path import exists",
    "import bcrypt",
    "from typing import List",
}
PRIMITIVES = {"str", "bool", "int", "None"}
RESERVED = {
    "TestCase",
    "self",
    "len",
    "str",
    "int",
    "bool",
    "object",
    "__name__",
    "list",
    "setup_module",
    "setup_function",
    "setUpModule",
}


def wildcard(n):
    check(
        isinstance(n, ast.ImportFrom)
        and not n.level
        and n.module
        and "." not in n.module
        and only(n.names).name == "*",
        "Missing direct wildcard",
    )
    ordinary_module(n.module)
    return n.module + ".py"


def providers(rev, path):
    tree = rev.tree(path)
    block(tree)
    exported = {}
    imports = []
    constants = None
    check(
        not any(
            p.startswith("src/")
            or p.endswith("conftest.py")
            or p.split("/")[0].removesuffix(".py")
            in {"datetime", "typing", "bcrypt", "json", "os", "string", "unittest"}
            for p in rev.files
        ),
        "Competing startup",
    )

    def bind(key, node):
        check(
            key.isidentifier()
            and not key.startswith("_")
            and key not in RESERVED
            and key not in exported
            and not key.startswith("pytest_"),
            "Namespace collision",
        )
        exported[key] = node

    for n in body(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            if ast.unparse(n) in LIBS:
                bind(only(n.names).name, n)
            else:
                check(constants is None, "Competing wildcard")
                constants = wildcard(n)
                check(constants[:-3] + "/__init__.py" not in rev.files, "Module collision")
                for s in body(rev.tree(constants)):
                    check(isinstance(s, ast.Assign), "Active constant module")
                    k = name(only(s.targets))
                    check(
                        k.isupper()
                        and all(
                            isinstance(
                                v, (ast.Constant, ast.Dict, ast.Set, ast.Tuple, ast.List, ast.Load)
                            )
                            for v in ast.walk(s.value)
                        ),
                        "Unsupported constant",
                    )
                    if isinstance(s.value, ast.Set):
                        check(
                            all(isinstance(i, ast.Constant) for i in s.value.elts),
                            "Unhashable constant",
                        )
                    else:
                        value(s.value, {})
                    bind(k, s)
                imports.append(n)
        elif isinstance(n, ast.FunctionDef):
            bind(n.name, n)
            check(
                not n.decorator_list
                and not n.type_params
                and not n.args.vararg
                and not n.args.kwarg
                and not n.args.defaults
                and not n.args.kwonlyargs,
                "Active header",
            )
            for ann in [n.returns, *(a.annotation for a in n.args.args + n.args.posonlyargs)]:
                check(
                    not ann
                    or ast.unparse(ann) in PRIMITIVES
                    or ast.unparse(ann) == "List[int]"
                    and isinstance(exported.get("List"), ast.ImportFrom)
                    and exported["List"].module == "typing",
                    "Unknown eager type",
                )
        else:
            check(
                isinstance(n, ast.If)
                and not n.orelse
                and ast.unparse(n.test) == "__name__ == '__main__'"
                and all(isinstance(stmt, ast.Expr) for stmt in n.body)
                and not any(isinstance(v, ast.NamedExpr) for v in ast.walk(n)),
                "Active import",
            )
    return exported, only(imports), constants


def consumer(rev, sid, target):
    file = sid.partition("::")[0]
    path, _, fn = target.partition("::")
    check(
        "/" not in file and "/" not in path and path[:-3] + "/__init__.py" not in rev.files,
        "Only flat module roots",
    )
    block(rev.tree(file))
    unit, imp, cls = body(rev.tree(file))
    check(
        ast.unparse(unit) == "from unittest import TestCase"
        and wildcard(imp) == path
        and isinstance(cls, ast.ClassDef)
        and ast.unparse(only(cls.bases)) == "TestCase"
        and not cls.keywords
        and not cls.decorator_list
        and not cls.type_params,
        "Unverified TestCase",
    )
    seen = set()
    for test in body(cls):
        check(
            isinstance(test, ast.FunctionDef)
            and test.name not in seen
            and test.name.startswith("test")
            and ast.unparse(test.args) == "self"
            and not test.decorator_list
            and not test.type_params
            and not test.returns,
            "Setup override",
        )
        seen.add(test.name)
    test = rev.node(sid)
    check(
        not any(isinstance(v, (ast.Match, ast.AsyncFunctionDef)) for v in ast.walk(test)),
        "Pattern capture or async definition",
    )
    check(
        test in cls.body
        and not any(
            isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Store,
                    ast.Del,
                    ast.Import,
                    ast.ImportFrom,
                    ast.Global,
                    ast.Nonlocal,
                    ast.FunctionDef,
                    ast.Match,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.ExceptHandler,
                ),
            )
            for s in test.body
            for n in ast.walk(s)
        ),
        "Local shadow",
    )
    first = body(test)[0]
    check(
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Call)
        and ast.unparse(first.value.func) in {"self.assertTrue", "self.assertFalse"},
        "Unproved first assertion",
    )
    call = only(first.value.args)
    check(
        isinstance(call, ast.Call)
        and name(call.func) == fn
        and not call.keywords
        and cls.name != fn,
        "Unrelated call",
    )
    return test, imp, call


def operands(rev, sid, target):
    file, _, fn = target.partition("::")
    defs, star, constants = providers(rev, file)
    test, imp, call = consumer(rev, sid, target)
    function = defs[fn]
    check(isinstance(function, ast.FunctionDef) and function is rev.node(target), "Wrong provider")
    args = arguments(function, call, {})
    check(args.state == "bound", "Argument rejection")
    first = body(function)[0]
    check(
        isinstance(first, ast.If)
        and isinstance(first.test, ast.Compare)
        and len(first.test.ops) == 1,
        "Earlier exit",
    )
    left = first.test.left
    check(
        isinstance(left, ast.Call)
        and name(left.func) == "len"
        and not left.keywords
        and type(args.values[name(only(left.args))]) is str,
        "Unknown length",
    )
    right = only(first.test.comparators)
    k = right.attr if isinstance(right, ast.Attribute) else name(right)
    check(
        k in defs and isinstance(defs[k], ast.Assign) and type(value(defs[k].value, {})) is int,
        "Threshold binding",
    )
    for n in ast.walk(function):
        check(
            not isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Global,
                    ast.Nonlocal,
                    ast.Import,
                    ast.ImportFrom,
                    ast.ExceptHandler,
                    ast.ClassDef,
                    ast.AsyncFunctionDef,
                    ast.Lambda,
                    ast.Match,
                ),
            )
            and not (isinstance(n, ast.FunctionDef) and n is not function)
            and not (
                isinstance(n, ast.Name)
                and not isinstance(n.ctx, ast.Load)
                and n.id in {k, "len", constants[:-3]}
            ),
            "Generator or local shadow",
        )
    check(not {k, "len", constants[:-3]} & set(args.values), "Parameter shadow")
    qualifier = isinstance(right, ast.Attribute)
    if qualifier:
        check(
            name(right.value) == constants[:-3] and constants[:-3] not in defs, "Unknown qualifier"
        )
    events = [
        event("test", sid, test, "Synchronous TestCase with no setup override."),
        event(
            "import",
            module(sid.partition("::")[0]),
            imp,
            "The wildcard includes the unique public function.",
        ),
        event(
            "binding",
            module(file),
            star,
            "This wildcard imports constants without binding their module name.",
        ),
        event("binding", module(constants), defs[k], "The threshold is an integer constant."),
        event("invocation", sid, call, "Invoke the provider in the first assertion."),
        event("argument", target, left, "The builtin length receives a string literal."),
        event(
            "operation",
            target,
            right,
            "Start lookup with an unbound qualifier. No attribute value is claimed."
            if qualifier
            else "Load the imported constant. No comparison outcome is claimed.",
        ),
    ]
    return dict(steps=events, target=target, expression=span(right)), (k, qualifier)


def prove(pair, sid, target):
    try:
        ctx = Context(pair)
        out = dict(kind="lookup", action="add", reason=REASON, assumptions=[])
        out["before"], (key, old) = operands(ctx.base, sid, target)
        out["after"], (other, new) = operands(ctx.head, sid, target)
        check(key == other and old != new, "Different threshold")
        return out
    except DECLINE:
        return None


def verify(pair, sid, target, row):
    try:
        ctx = Context(pair)
        check_sites(ctx, sid, row)
        require(
            len(row) == 6
            and row["kind"] == "lookup"
            and row["action"] == "add"
            and row["reason"] == REASON
            and row["assumptions"] == [],
            "Lookup identity",
        )
        keys = []
        for k, field in SIDES:
            rev = getattr(ctx, k)
            test, _, call = consumer(rev, sid, target)
            fn = rev.node(target)
            guard = body(fn)[0].test
            qual = only(guard.comparators)
            keys.append((qual.attr if isinstance(qual, ast.Attribute) else name(qual), type(qual)))
            params = [p.arg for p in fn.args.posonlyargs + fn.args.args]
            require(
                len(params) == len(call.args)
                and isinstance(body(test)[0], ast.Expr)
                and not fn.args.kwonlyargs
                and ast.unparse(guard.left.func) == "len",
                "Malformed arguments",
            )
            supplied = call.args[params.index(name(only(guard.left.args)))]
            require(
                isinstance(supplied, ast.Constant) and type(supplied.value) is str, "Unknown input"
            )
            expected, _ = operands(rev, sid, target)
            require(
                canonical_hash(expected) == canonical_hash(row[field])
                and span(qual) == row[field]["expression"],
                "Detached lookup",
            )
        require(
            keys[0][0] == keys[1][0] and {keys[0][1], keys[1][1]} == {ast.Name, ast.Attribute},
            "Operation pairing",
        )
    except DECLINE as exc:
        raise ValueError(f"Lookup: {exc}") from exc
