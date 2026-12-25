"""Small, inert syntax contracts shared by the offline argument slices."""

import ast
from functools import lru_cache
from textwrap import dedent

from scripts import package_exports
from scripts.scope_companion import check, site

DECLINE = (*package_exports.DECLINE, LookupError, AttributeError, TypeError, StopIteration)


def guard(condition):
    check(condition, "Unsupported argument path")


@lru_cache(maxsize=192)
def template(text):
    # Only analyzer-owned patterns reach this cache. No snapshot ASTs are stored.
    return tuple(ast.dump(n) for n in ast.parse(dedent(text)).body)


def match(nodes, text):
    return tuple(ast.dump(n) for n in nodes) == template(text)


def expect(nodes, text):
    guard(match(nodes, text))


def one(nodes):
    material = list(nodes)
    guard(len(material) == 1)
    return material[0]


def body(node):
    rows = node.body
    return rows[1:] if ast.get_docstring(node, clean=False) is not None else rows


def function(node, name, params=None):
    fn = one(n for n in body(node) if isinstance(n, ast.FunctionDef) and n.name == name)
    guard(not fn.decorator_list and not fn.type_params)
    if params is not None:
        args = fn.args
        guard(not (args.vararg or args.kwarg or args.posonlyargs or args.kwonlyargs))
        guard([a.arg for a in args.args] == params.split())
    return fn


def revision(snapshot):
    files = snapshot.files
    guard(len(files) <= 32 and sum(map(len, files.values())) <= 150000)
    guard(not any(p.split("/")[-1] == "conftest.py" for p in files))
    rev = package_exports.Revision(snapshot)
    guard(sum(1 for t in rev.parsed.values() for _ in ast.walk(t)) <= 30000)
    for path in rev.files:
        rev.tree(path)
    return rev


def clean(fn, allowed=()):
    """A late local binding can also make an early load unbound."""
    protected = set(allowed)
    scope = package_exports.audit(fn.body, local=True)
    guard(not protected.intersection(scope.counts.keys() | scope.blocked))
    guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)))


def calls(node, name):
    return one(
        n
        for n in ast.walk(node)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name
    )


def hop(path, fn, node):
    return (path + "::" + fn.name, site(path, node))


def entry(steps, last, **facts):
    return dict(
        reach=True, path=[s for s, _ in steps] + [last], calls=[p for _, p in steps], **facts
    )
