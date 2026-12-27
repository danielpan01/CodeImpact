"""Static prerequisites shared by callable delivery and first-operand proofs."""

import ast
import builtins
import sys

from scripts.scope_companion import check


def ordinary_module(name):
    check(
        name not in sys.stdlib_module_names
        and name not in vars(builtins)
        and not name.startswith("_"),
        "Preloaded or builtin name",
    )


def block(node, depth=0, loops=0, asynchronous=False, func=False):
    """Check parseable but invalid placement of control flow without compiling a module."""
    check(depth <= 64, "Scope depth")
    check(
        not isinstance(node, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.TryStar)),
        "Cross-scope mutation or exception group",
    )
    if isinstance(node, ast.ImportFrom) and depth > 1:
        check(all(a.name != "*" for a in node.names), "Wildcard outside module")
    if isinstance(node, ast.Lambda):
        check(
            not any(isinstance(n, (ast.Await, ast.Yield, ast.YieldFrom)) for n in ast.walk(node)),
            "Deferred lambda",
        )
    if isinstance(node, (ast.Continue, ast.Break)):
        check(loops, "Loop control outside a loop")
    if (
        isinstance(node, (ast.Await, ast.AsyncFor, ast.AsyncWith))
        or isinstance(node, ast.comprehension)
        and node.is_async
    ):
        check(asynchronous, "Asynchronous operation in a synchronous frame")
    if isinstance(node, (ast.Yield, ast.Return, ast.YieldFrom)):
        check(func, "Return or yield outside function")
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        for k in ast.iter_child_nodes(node):
            if k in node.body:
                block(
                    k,
                    depth + 1,
                    0,
                    isinstance(node, ast.AsyncFunctionDef),
                    not isinstance(node, ast.ClassDef),
                )
            else:
                block(k, depth + 1, loops, asynchronous, func)
        return
    for k in ast.iter_child_nodes(node):
        inside = isinstance(node, (ast.For, ast.While, ast.AsyncFor)) and k in node.body
        block(k, depth + 1, loops + int(inside), asynchronous, func)


def bound_names(fn):
    """Conservative binder inventory, including later stores and nested scopes.

    For a disjointness check, counting an inner local twice can only veto.
    """
    result = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            result.add(n.id)
        elif isinstance(n, ast.arg):
            result.add(n.arg)
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if n is not fn:
                result.add(n.name)
        elif isinstance(n, ast.alias):
            result.add(n.asname or n.name.partition(".")[0])
        elif isinstance(n, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            if n.name:
                result.add(n.name)
        elif isinstance(n, ast.MatchMapping) and n.rest:
            result.add(n.rest)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            result.update(n.names)
    return result
