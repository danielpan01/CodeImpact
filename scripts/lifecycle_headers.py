"""Eager dependencies for supported declarations. Never evaluate annotations."""

import ast

from codeimpact.analyzer import import_targets, module_name
from scripts.lifecycle_ir import FUNCTION, package_chain, valid_name
from scripts.scope_companion import check

BUILTINS = {
    "int",
    "type",
    "dict",
    "list",
    "set",
    "tuple",
    "str",
    "float",
    "bytes",
    "bool",
    "object",
    "None",
    "BaseException",
    "Exception",
    "staticmethod",
    "classmethod",
    "property",
}
TYPING = {
    "Optional",
    "Dict",
    "List",
    "Set",
    "Tuple",
    "Callable",
    "Mapping",
    "Literal",
    "Union",
    "Unpack",
    "Sequence",
    "Any",
    "ClassVar",
    "Iterable",
    "Annotated",
    "Type",
    "TypeVar",
    "Generic",
    "Protocol",
}


def annotations(rev, p, node, *, strict=False):
    names = rev.names(p)
    imports = {
        a: b
        for stmt in rev.tree(p).body
        if isinstance(stmt, (ast.Import, ast.ImportFrom))
        for a, b in import_targets(stmt, p, rev.modules)[0]
    }

    def hint(root):
        if root is None:
            return
        for n in ast.walk(root):
            check(
                isinstance(
                    n,
                    (
                        ast.Name,
                        ast.Attribute,
                        ast.Load,
                        ast.Constant,
                        ast.Subscript,
                        ast.Tuple,
                        ast.List,
                        ast.BinOp,
                        ast.BitOr,
                    ),
                ),
                "Unsupported evaluated annotation",
            )
            if isinstance(n, ast.BinOp):
                check(isinstance(n.op, ast.BitOr), "Computed annotation")
            if isinstance(n, ast.Subscript):
                check(
                    isinstance(n.value, (ast.Name, ast.Attribute))
                    and getattr(n.value, "id", None)
                    not in BUILTINS - {"list", "dict", "set", "tuple", "type"},
                    "Unverified subscription",
                )
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                check(valid_name(n.value), "Invalid annotation name")
            if isinstance(n, ast.Attribute):
                check(
                    isinstance(n.value, ast.Name)
                    and n.value.id in imports
                    and (imports[n.value.id] != "typing" or n.attr in TYPING),
                    "Unknown annotation owner",
                )
            if isinstance(n, ast.Name):
                check(
                    n.id not in names.blocked
                    and names.counts[n.id] == (0 if n.id in BUILTINS else 1),
                    "Unresolved or shadowed annotation",
                )
                if n.id in TYPING:
                    check(
                        imports.get(n.id) in {"typing." + n.id, "collections.abc." + n.id},
                        "Shadowed typing construct",
                    )
                if strict and n.id in imports and imports[n.id].startswith("typing."):
                    check(n.id == imports[n.id][7:], "Aliased typing construct")
                if n.id not in BUILTINS and not any(
                    isinstance(x, ast.ImportFrom)
                    and x.module == "__future__"
                    and any(a.name == "annotations" for a in x.names)
                    for x in rev.tree(p).body
                ):
                    check(
                        any(
                            s.lineno < n.lineno
                            and (
                                isinstance(s, (ast.ImportFrom, ast.Import))
                                and n.id in dict(import_targets(s, p, rev.modules)[0])
                                or isinstance(s, ast.ClassDef)
                                and n.id == s.name
                            )
                            for s in rev.tree(p).body
                        ),
                        "Late type binding",
                    )

    if isinstance(node, FUNCTION):
        hint(node.returns)
        for arg in ast.walk(node.args):
            if isinstance(arg, ast.arg):
                hint(arg.annotation)
    if isinstance(node, ast.AnnAssign):
        hint(node.annotation)


def declaration(rev, p, n):
    annotations(rev, p, n)
    if not isinstance(n, FUNCTION):
        return
    for default in (*n.args.defaults, *n.args.kw_defaults):
        if default is None:
            continue
        check(
            isinstance(default, ast.Constant)
            or isinstance(default, ast.Attribute)
            and isinstance(default.value, ast.Name)
            and rev.names(p).counts[default.value.id] == 1
            or isinstance(default, (ast.List, ast.Tuple))
            and not default.elts,
            "Unverified default value",
        )
    for d in n.decorator_list:
        expr = d.func if isinstance(d, ast.Call) else d
        while isinstance(expr, ast.Attribute):
            expr = expr.value
        check(isinstance(expr, ast.Name), "Computed decorator")
        if expr.id not in BUILTINS:
            check(
                any(
                    isinstance(k, (ast.Import, ast.ImportFrom))
                    and k.lineno < d.lineno
                    and expr.id in dict(import_targets(k, p, rev.modules)[0])
                    for k in rev.tree(p).body
                ),
                "Late decorator binding",
            )


def inert(value):
    return (
        value is None
        or isinstance(value, ast.Constant)
        or isinstance(value, (ast.List, ast.Tuple))
        and all(isinstance(item, ast.Constant) for item in value.elts)
    )


def header(rev, p, n, cls=None):
    """Additional constraints for ordinary lifecycle entry, including unrelated headers."""
    declaration(rev, p, n)
    if isinstance(n, ast.AnnAssign):
        check(isinstance(n.target, ast.Name) and inert(n.value), "Active annotated assignment")
    if not isinstance(n, FUNCTION):
        return
    for d in n.decorator_list:
        marker = d.func if isinstance(d, ast.Call) else d
        val = rev.ref(p, marker)
        check(val.kind == "external", "Unverified decorator")
        if val.key in {"builtins.property", "builtins.classmethod", "builtins.staticmethod"}:
            check(
                cls
                and isinstance(d, ast.Name)
                and not any(
                    isinstance(item, (ast.Assign, ast.AnnAssign))
                    or getattr(item, "name", None) == d.id
                    for item in cls.body
                    if item.lineno < n.lineno
                ),
                "Descriptor shadowing",
            )
        else:
            check(
                val.key
                in {
                    "pytest.fixture",
                    "pytest_asyncio.fixture",
                    "pytest.mark.asyncio",
                    "pytest.mark.usefixtures",
                }
                and (
                    not isinstance(d, ast.Call)
                    or (
                        all(isinstance(a, ast.Constant) for a in d.args)
                        and all(a.arg and inert(a.value) for a in d.keywords)
                    )
                ),
                "Unverified decorator invocation",
            )
    for default in (*n.args.defaults, *n.args.kw_defaults):
        if not isinstance(default, ast.Attribute):
            continue
        val = rev.resolve(p, default.value.id, before=default.lineno).value
        check(
            val.kind == "class"
            and "enum.Enum" in rev.lineage(val.key)
            and any(
                isinstance(s.value, ast.Constant)
                and isinstance(target, ast.Name)
                and target.id == default.attr
                for s in rev.definition(val.key).body
                if isinstance(s, (ast.Assign, ast.AnnAssign))
                for target in ([s.target] if isinstance(s, ast.AnnAssign) else s.targets)
            ),
            "Unverified member default",
        )


def ready(rev, p, stack=()):
    if p in rev.checked:
        return
    check(len(stack) < 12 and p not in stack, "Import cycle or depth")
    for init in package_chain(rev, p):
        if init not in stack:
            ready(rev, init, stack)
    if p in rev.checked:
        return
    for n in rev.tree(p).body:
        if isinstance(n, ast.ImportFrom) and n.level:
            check(
                n.level <= len(module_name(p).split(".")) - (not p.endswith("__init__.py")),
                "Above-root import",
            )
        if isinstance(n, (ast.ImportFrom, ast.Import)):
            links, modules = import_targets(n, p, rev.modules)
            if isinstance(n, ast.ImportFrom):
                for _, full in links:
                    mod, _, field = full.rpartition(".")
                    if mod in rev.modules and full not in rev.modules:
                        names = rev.names(rev.modules[mod])
                        check(
                            names.counts[field] == 1 and field not in names.blocked,
                            "Missing or ambiguous source import",
                        )
            for key in modules:
                if key in rev.modules:
                    ready(rev, rev.modules[key], (*stack, p))
        elif isinstance(n, (*FUNCTION, ast.AnnAssign)):
            header(rev, p, n)
        elif isinstance(n, ast.ClassDef):
            check(
                not n.keywords
                and all(
                    isinstance(base, ast.Name)
                    or isinstance(base, ast.Attribute)
                    and isinstance(base.value, ast.Name)
                    for base in n.bases
                )
                and all(
                    isinstance(d, ast.Name)
                    and d.id == "dataclass"
                    and any(
                        isinstance(i, ast.ImportFrom)
                        and i.module == "dataclasses"
                        and i.lineno < n.lineno
                        and any(a.name == "dataclass" and a.asname is None for a in i.names)
                        for i in rev.tree(p).body
                    )
                    for d in n.decorator_list
                ),
                "Unknown class initialization",
            )
            for base in n.bases:
                name = base.id if isinstance(base, ast.Name) else base.value.id
                check(
                    name in BUILTINS
                    or any(
                        item.lineno < n.lineno
                        and (
                            isinstance(item, ast.ClassDef)
                            and item.name == name
                            or isinstance(item, (ast.Import, ast.ImportFrom))
                            and name in dict(import_targets(item, p, rev.modules)[0])
                        )
                        for item in rev.tree(p).body
                    ),
                    "Unavailable base class",
                )
            for child in n.body:
                check(
                    isinstance(child, (*FUNCTION, ast.Pass))
                    and getattr(child, "name", "") not in {"__init_subclass__", "__set_name__"}
                    or isinstance(child, (ast.Assign, ast.AnnAssign, ast.Expr))
                    and (child.value is None or isinstance(child.value, ast.Constant)),
                    "Active class statement",
                )
                header(rev, p, child, n)
        elif isinstance(n, ast.Assign):
            if isinstance(n.value, ast.Name):
                rev.resolve(p, n.value.id, before=n.lineno)
            check(
                all(isinstance(t, ast.Name) for t in n.targets)
                and (isinstance(n.value, ast.Name) or inert(n.value)),
                "Active module assignment",
            )
        else:
            check(
                isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant), "Active module scope"
            )
    rev.checked.add(p)


def eligible(pair, paths):
    from scripts.argument_syntax import DECLINE
    from scripts.lifecycle_ir import Revision

    try:
        for snap in (pair.base, pair.head):
            rev = Revision(
                snap.model_copy(update={"files": {p: snap.files[p] for p in sorted(paths)}})
            )
            for p in sorted(paths):
                for node in rev.walk(p):
                    annotations(rev, p, node, strict=True)
        return True
    except DECLINE:
        return False
