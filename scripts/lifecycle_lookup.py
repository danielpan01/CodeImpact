"""Bilateral proof for an inherited keyword assertion with a failing int conversion."""

import ast
from pathlib import PurePosixPath

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import DECLINE, body, one
from scripts.lifecycle_headers import declaration
from scripts.lifecycle_ir import FUNCTION, Revision, event, scalar
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import SIDES
from scripts.semantic_pattern import contract

BUILTINS = {
    "getattr",
    "len",
    "bool",
    "int",
    "str",
    "ValueError",
    "AttributeError",
    "type",
    "Exception",
}


def startup(rev, paths):
    """Guard module initialization separately from the body of the inherited helper."""
    check(not any(PurePosixPath(p).name == "conftest.py" for p in rev.files), "External test setup")
    initializers = {str(d / "__init__.py") for p in paths for d in PurePosixPath(p).parents}
    for path in sorted(set(paths) | (initializers & rev.files.keys())):
        names = rev.names(path)
        check(
            not names.wildcard
            and max(names.counts.values(), default=0) <= 1
            and not any(
                k in {"setUpModule", "tearDownModule", "pytestmark", "__getattr__"}
                or k.startswith(("pytest_", "setup_"))
                for k in names.counts
            ),
            "Unknown package setup",
        )
        for n in body(rev.tree(path)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                continue
            if isinstance(n, ast.Try):
                # Optional imports may extend a literal export list. No calls
                # or rebinding of the application provider in either branch.
                handler = one(n.handlers)
                check(
                    not n.orelse
                    and not n.finalbody
                    and dotted(handler.type) == "ImportError"
                    and isinstance(one(handler.body), ast.Pass)
                    and all(isinstance(s, ast.ImportFrom) for s in n.body[:-1]),
                    "Unresolved optional package setup",
                )
                call = n.body[-1].value
                check(
                    isinstance(n.body[-1], ast.Expr)
                    and isinstance(call, ast.Call)
                    and dotted(call.func) == "__all__.extend"
                    and not call.keywords
                    and isinstance(one(call.args), ast.List)
                    and all(isinstance(x, ast.Constant) for x in call.args[0].elts),
                    "Unknown optional registration",
                )
                continue
            if isinstance(n, ast.Assign):
                check(
                    isinstance(one(n.targets), ast.Name)
                    and all(
                        isinstance(x, (ast.Constant, ast.Load, ast.List, ast.Tuple))
                        for x in ast.walk(n.value)
                    ),
                    "Module or class replacement",
                )
                continue
            if isinstance(n, ast.ClassDef):
                check(
                    not (n.keywords or n.decorator_list or n.type_params)
                    and all(dotted(b) for b in n.bases),
                    "Active class declaration",
                )
                for member in body(n):
                    if isinstance(member, ast.Pass):
                        continue
                    if isinstance(member, ast.Assign):
                        check(
                            isinstance(one(member.targets), ast.Name)
                            and isinstance(member.value, ast.Constant),
                            "Dynamic class effect",
                        )
                    else:
                        check(
                            isinstance(member, ast.FunctionDef)
                            and all(
                                dotted(d) in {"staticmethod", "classmethod"}
                                for d in member.decorator_list
                            ),
                            "Unknown class activation",
                        )
                        declaration(rev, path, member)
                continue
            check(
                isinstance(n, ast.FunctionDef)
                and all(dotted(d) == "contextlib.contextmanager" for d in n.decorator_list),
                "Additional eager effect",
            )
            declaration(rev, path, n)


def helper(fn):
    check(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and len(fn.args.args) == 2
        and fn.args.kwarg
        and not (fn.args.vararg or fn.args.defaults or fn.args.kwonlyargs or fn.args.posonlyargs),
        "Unsupported assertion",
    )
    lookup, loop, ret = body(fn)
    check(isinstance(lookup, ast.FunctionDef) and not lookup.decorator_list, "Wrapped key helper")
    args = lookup.args
    check(
        not (
            args.kwonlyargs
            or args.kwarg
            or args.vararg
            or args.defaults
            or args.posonlyargs
            or lookup.returns
            or lookup.type_params
        )
        and all(a.annotation is None or dotted(a.annotation) == "str" for a in args.args),
        "Lookup signature or eager default",
    )
    getter = body(lookup)
    data, key = [arg.arg for arg in lookup.args.args]
    branch = getter[1].body[0].orelse[0].orelse[0]
    handler = one(branch.body[0].handlers)
    inner = one(handler.body)
    change = isinstance(inner, ast.Try)
    access = one(inner.body) if change else inner
    fetch = "role_v = getattr(role_v, role_part[1:])"
    if change:
        fetch = """try:
                     role_v = getattr(role_v, role_part[1:])
                 except AttributeError:
                     role_v = role_v[role_part[1:]]"""
    inner_names = contract(
        getter,
        """
     role_v = role_data
     for role_part in role_key.split("__"):
         if role_part == "length":
             role_v = len(role_v)
         elif role_part == "bool":
             role_v = bool(role_v)
         elif role_part.startswith("_"):
             try:
                 role_v = role_v[int(role_part[1:])]
             except ValueError:
                 """
        + fetch
        + """
         else:
             try:
                 role_v = role_v[int(role_part)]
             except ValueError:
                 role_v = role_v[role_part]
     return role_v
    """,
        data=data,
        key=key,
    )
    names = contract(
        [loop, ret],
        """
        for role_key, role_expected in role_expects.items():
            role_actual = role_get(role_data,role_key)
            try:
                role_self.assertEqual(role_expected,role_actual,
                    ANY_CONSTANT.format(role_key,role_expected,type(role_expected),role_actual,type(role_actual)))
            except Exception:
                print(ANY_CONSTANT)
                print(ANY_CONSTANT.format(role_data))
                print(ANY_CONSTANT.format(role_expects))
                raise
        return role_self
    """,
        expects=fn.args.kwarg.arg,
        get=lookup.name,
        data=fn.args.args[1].arg,
        self=fn.args.args[0].arg,
    )
    check(
        all(
            len(set(group.values())) == len(group) and BUILTINS.isdisjoint(group.values())
            for group in (inner_names, names)
        ),
        "Overlapping assertion bindings",
    )
    message = loop.body[1].body[0].value.args[2].func.value.value
    check(
        message.count("{}") == 5 and not any(x in message.replace("{}", "") for x in "{}"),
        "Computed formatting",
    )
    return lookup, handler, access, change


def fields(rev, p, n):
    if isinstance(n, ast.Dict):
        keys = [scalar(k).data for k in n.keys]
        check(
            len(keys) <= 16 and len(set(keys)) == len(keys) and all(type(k) is str for k in keys),
            "Unknown literal keys",
        )
        return {k: fields(rev, p, v) for k, v in zip(keys, n.values, strict=True)}
    if isinstance(n, ast.List):
        check(len(n.elts) <= 16, "List bound")
        return [fields(rev, p, v) for v in n.elts]
    if isinstance(n, ast.Call):
        cls = rev.definition(p + "::" + n.func.id)
        check(
            isinstance(cls, ast.ClassDef)
            and rev.names(p).counts[cls.name] == 1
            and not cls.decorator_list
            and not cls.bases
            and not cls.keywords
            and not n.args
            and not n.keywords
            and all(
                isinstance(a, ast.Assign)
                and isinstance(a.value, ast.Constant)
                and isinstance(one(a.targets), ast.Name)
                and not a.targets[0].id.startswith("__")
                for a in body(cls)
            ),
            "Unproved receiver allocation",
        )
        return cls
    return scalar(n).data


def check_side(rev, sid, target):
    p = sid.split("::")[0]
    q = target.split("::")[0]
    cls = sid.rpartition(".")[0]
    method = target.rpartition(".")[2]
    startup(rev, (p, q))
    mro = rev.lineage(cls)
    check(
        "unittest.TestCase" in mro
        and rev.method(cls, method) == target
        and not (method.startswith("assert") and not method.startswith("assert_")),
        "Inherited provider unknown",
    )
    for base in mro:
        if "::" in base:
            node = rev.definition(base)
            check(
                all(
                    isinstance(n, ast.Pass)
                    or isinstance(n, FUNCTION)
                    and n.name not in {"run", "skipTest", "setUp", "setUpClass", "assertEqual"}
                    and not n.name.startswith("_")
                    for n in body(node)
                ),
                "Competing lifecycle",
            )
    fn = rev.definition(target)
    test = rev.definition(sid)
    check(
        isinstance(test, ast.FunctionDef)
        and not test.decorator_list
        and len(body(test)) <= 24
        and len(test.args.args) == 1
        and not (
            test.args.kwonlyargs
            or test.args.posonlyargs
            or test.args.vararg
            or test.args.kwarg
            or test.args.defaults
        )
        and not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Nonlocal, ast.Global))
            for n in ast.walk(test)
        ),
        "Unverified delivery",
    )
    lookup, handler, op, change = helper(fn)
    check(
        not rev.names(q).wildcard and BUILTINS.isdisjoint(rev.names(q).counts),
        "Shadowed builtin",
    )
    self_name = test.args.args[0].arg
    bindings = {}
    count = 0
    for stmt in body(test):
        if isinstance(stmt, ast.Assign):
            key = one(stmt.targets).id
            check(key != self_name and key not in rev.names(p).counts, "Shadowed receiver")
            bindings[key] = fields(rev, p, stmt.value)
            continue
        check(
            isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call), "Unknown predecessor"
        )
        call = stmt.value
        check(
            call.func.value.id == self_name
            and call.func.attr == method
            and call.keywords
            and len({k.arg for k in call.keywords}) == len(call.keywords),
            "Independent call",
        )
        data = bindings[one(call.args).id]
        for kw in call.keywords:
            scalar(kw.value)
        for kw in call.keywords:
            check(
                kw.arg.isascii()
                and len(kw.arg) < 72
                and kw.arg not in {a.arg for a in fn.args.args},
                "Unsupported keyword",
            )
            count += 1
            check(count <= 32, "Assertion budget")
            obj = data
            for token in kw.arg.split("__"):
                if token.startswith("_") and token[1:].isalpha():
                    return dict(
                        target=target,
                        handler=change,
                        steps=[
                            event("test", sid, test, "Inherited unittest assertion"),
                            event(
                                "invoke",
                                sid,
                                call,
                                f"Keyword {count} after matching earlier expectations",
                            ),
                            event("argument", sid, kw, "Lookup component " + token),
                            event("method", target, lookup, "Split keyword on double underscore"),
                            event(
                                "exception", target, handler, "Nonnumeric suffix raises ValueError"
                            ),
                            event("operation", target, op, "Attempt attribute lookup"),
                        ],
                    )
                if token.isdigit() or token.startswith("_") and token[1:].isdigit():
                    check(type(obj) is list and len(token) <= 3, "Unsupported index")
                    obj = obj[int(token.lstrip("_"))]
                elif token == "length":
                    obj = len(obj)
                elif token == "bool":
                    obj = bool(obj)
                else:
                    check(type(obj) is dict and token.isalpha(), "Unknown key")
                    obj = obj[token]
            check(
                type(obj) in (str, int, bool) and obj == kw.value.value, "Earlier expectation fails"
            )
    raise Blocked("No conversion fails before the edited lookup")


def prove(pair, sid, target, *, revisions=None):
    try:
        revs = revisions or [Revision(pair.base), Revision(pair.head)]
        sides = {s: check_side(rev, sid, target) for (s, _), rev in zip(SIDES, revs, strict=True)}
        check(
            sides["before"]["handler"] != sides["after"]["handler"], "Unchanged exception boundary"
        )
        return dict(
            kind="inputs",
            features=["inherited", "receiver"],
            action="add",
            contract=None,
            reason="Integer conversion fails in inherited assertion.",
            **sides,
        )
    except DECLINE as exc:
        return dict(
            kind="inputs",
            action="retain",
            contract=None,
            reason=str(exc)[:180] or "Lookup unresolved",
        )
