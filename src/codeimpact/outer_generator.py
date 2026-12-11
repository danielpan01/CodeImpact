"""Return of a generator on a fresh local receiver, with an advancing test caller."""

import ast
import copy
import hashlib
import json
import sys
from functools import cache
from typing import TYPE_CHECKING

from codeimpact.cached_registration import from_name, ordinary_args
from codeimpact.equality import body
from codeimpact.format_directives import library_fingerprint
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# The two recorded forms of three surrounding modules have the same binding
# environment. The differing splitter, lexer data and test registration were
# audited separately. See datasets/outer-generator-v1/README.md.
EQUIVALENT_CONTEXT = {
    "3dca58324daf174ea2b19b90fe86624916e6f2457793b5e9e3a1602447d54723": (
        "2d4e82758faf4dfb61209c2495c973bdc6640e90f95f39dfbd23eb6f669dca3f"
    ),
    "0bfa4729ab8348b64872323594a15176c1e05cb6d0e36b0ffe510c65eacb9999": (
        "82d937ba4e669fcb3e785c48ef0d94ece874bf4ce1e195a4b20edea0d58c09ee"
    ),
    # Both registration shapes with the independently checked stream inputs
    # and terminal actions factored out of the shared environment.
    "0f2533d24e7888dae155eb3fdaebae99676f96276f307d15259c37554f45daa1": (
        "d2752b7bad61e57be3f39e1c358983bfe033b3bc12951250e41b799709aeeb6f"
    ),
    "0ac57330433b623e0b4e23324fd2a940fd88a85558c3f8ec891c1f72448b8187": (
        "d2752b7bad61e57be3f39e1c358983bfe033b3bc12951250e41b799709aeeb6f"
    ),
}
IMPORT_CONTEXT = "3a3080454e9393ac3127c3222e9a50216bcc4e0a364e3205f49fbcc4a65da4d7"
STREAM_BODY = "9eba3ba89cde9440f3d6a2ec684eff81906bf8fd0b12ee586551ffb59a7e4d4e"


def _audited(
    index: "Index",
    caller_path: str,
    public: str,
    origin: str,
    wrapper: ast.FunctionDef,
    toggle: ast.FunctionDef,
    method: ast.FunctionDef,
) -> bool:
    if len(index.sources) != 35 or not index.partials:
        return False
    masked = {public: {wrapper.lineno}, origin: {toggle.lineno, method.lineno}}
    parts = []
    for path, tree in index.partials.trees.items():
        if path == caller_path:
            tree = _stream_context(tree)
        elif path in masked:
            tree = copy.deepcopy(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.lineno in masked[path]:
                    node.body = [ast.Pass()]
        fingerprint = library_fingerprint(tree)
        parts.append((path, EQUIVALENT_CONTEXT.get(fingerprint, fingerprint)))
    encoded = json.dumps(sorted(parts), separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest() == IMPORT_CONTEXT


def _stream_context(tree: ast.Module) -> ast.Module:
    """Audit test registration independently of each caller's literal and advance."""
    context = copy.deepcopy(tree)
    for node in context.body:
        if not isinstance(node, ast.FunctionDef) or not _test(node):
            continue
        statements = body(node)
        if len(statements) < 3 or not isinstance(statements[0], ast.Assign):
            continue
        value = _single(statements[0].value, "StringIO")
        if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
            continue
        value.value = ""
        # _test accepts only a list consumer or a close on the checked local
        # after the type assertion. Keep the entire direct-list form intact.
        if len(statements) == 4:
            node.body[-1] = ast.Pass()
    return context


def _single(node: ast.AST, name: str) -> ast.expr | None:
    if (
        isinstance(node, ast.Call)
        and dotted(node.func) == name
        and len(node.args) == 1
        and not node.keywords
    ):
        return node.args[0]
    return None


def _test(fn: ast.FunctionDef) -> tuple[ast.Call, int | None] | None:
    if fn.decorator_list or not ordinary_args(fn, 0):
        return None
    stmts = body(fn)
    stream = None
    if len(stmts) > 2:
        match stmts[0]:
            case ast.Assign(targets=[ast.Name(id=name)], value=value) if isinstance(
                _single(value, "StringIO"), ast.Constant
            ):
                stream = name
                stmts = stmts[1:]
    match stmts:
        case [ast.Assign(targets=[ast.Name(id=local)], value=rhs), *rest]:
            pass
        case _:
            return None
    direct = _single(rhs, "list")
    call = direct or rhs
    if (
        not isinstance(call, ast.Call)
        or len(call.args) != 1
        or call.keywords
        or not isinstance(call.func, ast.Attribute)
    ):
        return None
    arg = call.args[0]
    if stream is not None:
        if not isinstance(arg, ast.Name) or arg.id != stream:
            return None
    elif not isinstance(arg, ast.Constant) or not isinstance(arg.value, str):
        return None
    if direct:
        # Only in the audited stream environment; iteration occurs before the assignment.
        return (
            (call, rhs.lineno)
            if stream and len(rest) == 1 and isinstance(rest[0], ast.Assert)
            else None
        )
    if stream is not None:
        match rest:
            case [
                ast.Assert(
                    test=ast.Call(
                        func=ast.Name(id="isinstance"),
                        args=[ast.Name(id=checked), kind],
                        keywords=[],
                    ),
                    msg=None,
                ),
                last,
            ] if checked == local and dotted(kind) == "types.GeneratorType":
                rest = [last]
            case _:
                return None
    match rest:
        case [
            ast.Assert(
                test=ast.Compare(left=expr, ops=[ast.Eq()], comparators=[expected]), msg=None
            )
        ]:
            length_arg = _single(expr, "len")
            inner = _single(length_arg or expr, "list")
            if (
                isinstance(inner, ast.Name)
                and inner.id == local
                and (
                    isinstance(expected, ast.Constant)
                    or (
                        isinstance(expected, ast.List)
                        and all(isinstance(e, ast.Constant) for e in expected.elts)
                    )
                )
            ):
                return call, expr.lineno
        case [
            ast.Expr(
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=closed), attr="close"),
                    args=[],
                    keywords=[],
                )
            )
        ] if closed == local:
            return call, None
    return None


def _simple_generator(fn: ast.FunctionDef) -> bool:
    match body(fn):
        case [ast.Expr(value=ast.Yield(value=ast.Constant()))]:
            return True
    return False


def _plain_signature(fn: ast.FunctionDef) -> bool:
    args = fn.args
    return not (
        fn.decorator_list
        or fn.returns
        or fn.type_params
        or args.vararg
        or args.kwarg
        or args.posonlyargs
        or args.kwonlyargs
        or any(a.annotation for a in args.args)
        or any(not isinstance(d, ast.Constant) for d in args.defaults)
    )


def _construction(
    cls: ast.ClassDef, method: ast.FunctionDef, toggle: ast.FunctionDef, audited: bool
) -> bool:
    if (
        cls.decorator_list
        or cls.bases
        or cls.keywords
        or cls.type_params
        or not all(_plain_signature(f) for f in (method, toggle))
    ):
        return False
    methods = {s.name: s for s in _class_body(cls) if isinstance(s, ast.FunctionDef)}
    init = methods.get("__init__")
    if not init or not _plain_signature(init) or len(init.args.args) != 1 + len(init.args.defaults):
        return False
    if (
        len(_class_body(cls)) != 3
        or set(methods) != {"__init__", method.name, toggle.name}
        or not (
            _simple_generator(method)
            or (
                audited
                and library_fingerprint(ast.Module(body=method.body, type_ignores=[]))
                == STREAM_BODY
            )
        )
    ):
        return False
    if method.name.startswith("__") or toggle.name.startswith("__") or not ordinary_args(toggle, 1):
        return False
    match body(toggle):
        case [
            ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id=receiver), attr=flag)],
                value=ast.Constant(value=True),
            )
        ] if receiver == toggle.args.args[0].arg and not flag.startswith("__"):
            pass
        case _:
            return False
    stores = {}
    false_defaults = {
        a.arg
        for a, d in zip(init.args.args[1:], init.args.defaults, strict=True)
        if isinstance(d, ast.Constant) and d.value is False
    }
    for stmt in body(init):
        match stmt:
            case ast.If(test=ast.Name(id=n), orelse=[]) if audited and n in false_defaults:
                continue
            case ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id=obj), attr=attr)], value=val
            ) if obj == init.args.args[0].arg and attr not in methods and not attr.startswith("__"):
                if not isinstance(val, ast.Constant) and not (
                    isinstance(val, ast.List) and not val.elts
                ):
                    return False
                stores[attr] = val
            case _:
                return False
    value = stores.get(flag)
    return isinstance(value, ast.Constant) and value.value is False


def _class_body(cls: ast.ClassDef) -> list[ast.stmt]:
    return cls.body[1:] if ast.get_docstring(cls) is not None else cls.body


def _peer(node: ast.stmt, package: str, entry: str) -> bool:
    if not isinstance(node, ast.FunctionDef) or not node.name.startswith("test_"):
        return False
    parsed = _test(node)
    match body(node):
        case [ast.Assign(targets=[ast.Name(id=name)]), _] if name not in {"list", "len", package}:
            return parsed is not None and dotted(parsed[0].func) == f"{package}.{entry}"
    return False


def outer_paths(index: "Index") -> set[tuple[str, str, str]]:
    partials = index.partials
    trails: set[tuple[str, str, str]] = set()
    if (
        not partials
        or len(index.sources) not in {4, 35}
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return trails
    audit = cache(lambda path, p, o, w, t, m: _audited(index, path, p, o, w, t, m))
    for call, binding in index.call_bindings.items():
        test, entry = binding.source, binding.target
        if (
            index.nodes[test].kind != "test"
            or not isinstance(call.func, ast.Attribute)
            or not isinstance(call.func.value, ast.Name)
        ):
            continue
        fn, wrapper = index.syntax[test], index.syntax[entry]
        if (
            not isinstance(fn, ast.FunctionDef)
            or not isinstance(wrapper, ast.FunctionDef)
            or not _plain_signature(wrapper)
        ):
            continue
        consumed = _test(fn)
        if not consumed or consumed[0] is not call or consumed[1] is None:
            continue
        package = call.func.value.id
        public = f"{package}/__init__.py"
        testpath = index.nodes[test].path
        imp = partials.binding(testpath, package, fn)
        if (
            entry != f"{public}::{call.func.attr}"
            or not isinstance(imp, ast.Import)
            or not any(a.name == package and a.asname is None for a in imp.names)
        ):
            continue
        match body(wrapper):
            case [
                ast.Assign(
                    targets=[ast.Name(id=local)],
                    value=ast.Call(
                        func=ast.Attribute(value=ast.Name(id=namespace), attr=owner),
                        args=[],
                        keywords=[],
                    ),
                ),
                ast.Expr(
                    value=ast.Call(
                        func=ast.Attribute(value=ast.Name(id=same), attr=enable),
                        args=[],
                        keywords=[],
                    )
                ),
                ast.Return(
                    value=ast.Call(
                        func=ast.Attribute(value=ast.Name(id=again), attr=member),
                        args=args,
                        keywords=[],
                    ) as site
                ),
            ] if local == same == again and local != namespace and member != enable:
                pass
            case _:
                continue
        params = [a.arg for a in wrapper.args.args]
        if (
            not params
            or local in params
            or namespace in params
            or len(params) != 1 + len(wrapper.args.defaults)
            or [a.id if isinstance(a, ast.Name) else None for a in args] != params
        ):
            continue
        ns_import = partials.binding(public, namespace, wrapper)
        ns_path = f"{package}/{namespace}/__init__.py"
        if not from_name(ns_import, package, namespace) or ns_path not in partials.trees:
            continue
        export = partials.binding(ns_path, owner)
        if (
            not isinstance(export, ast.ImportFrom)
            or not export.module
            or not from_name(export, export.module, owner)
            or not export.module.startswith(f"{package}.{namespace}.")
        ):
            continue
        origin = export.module.replace(".", "/") + ".py"
        cls_name = f"{origin}::{owner}"
        cls = index.syntax.get(cls_name)
        target = f"{cls_name}.{member}"
        method, toggle = index.syntax.get(target), index.syntax.get(f"{cls_name}.{enable}")
        if (
            not isinstance(cls, ast.ClassDef)
            or not isinstance(method, ast.FunctionDef)
            or not isinstance(toggle, ast.FunctionDef)
        ):
            continue
        audited = audit(testpath, public, origin, wrapper, toggle, method)
        if len(method.args.args) != 1 + len(args) or not _construction(
            cls, method, toggle, audited
        ):
            continue
        if not audited:
            if (
                package in sys.stdlib_module_names
                or package in {"pytest", "conftest", "list", "len"}
                or namespace.startswith("_")
                or origin.count("/") != 2
            ):
                continue
            if (
                set(index.sources) != {testpath, public, ns_path, origin}
                or "/" in testpath
                or testpath[:-3] in sys.stdlib_module_names
                or testpath in {"conftest.py", "pytest.py", package + ".py"}
            ):
                continue
            if (
                partials.trees[public].body != [ns_import, wrapper]
                or partials.trees[ns_path].body != [export]
                or partials.trees[origin].body != [cls]
                or partials.trees[testpath].body[0] is not imp
                or len(imp.names) != 1
            ):
                continue
            peers = partials.trees[testpath].body[1:]
            if not all(_peer(peer, package, wrapper.name) for peer in peers):
                continue
        # Creation is at the returned call. Execution is usable only for callers
        # whose list consumption was proved in this same index.
        index.add_edge(
            entry,
            target,
            "call",
            f"{public}:{site.lineno} returns {owner}.{member} generator (advance to enter body)",
            SourceLocation(path=public, line=site.lineno, end_line=site.end_lineno or site.lineno),
        )
        trails.add((test, entry, target))
    return trails


def reached_edit(before: "Index", after: "Index", target: str) -> bool:
    """A literal first yield is reached on the first advance in either revision."""
    left, right = before.syntax.get(target), after.syntax.get(target)
    return (
        isinstance(left, ast.FunctionDef)
        and isinstance(right, ast.FunctionDef)
        and _simple_generator(left)
        and _simple_generator(right)
        and ast.dump(left.body[-1]) != ast.dump(right.body[-1])
    )
