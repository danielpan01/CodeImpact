"""Compare module projections after removing writes behind proved-false guards."""

import ast
import sys
from copy import deepcopy
from dataclasses import dataclass
from itertools import islice
from typing import TYPE_CHECKING

from codeimpact.format_directives import library_fingerprint
from codeimpact.partial_bindings import dotted
from codeimpact.xml_declaration import direct_assignment, dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


# The complex recursive renderer has one audited residual program, shared by
# both edits. The compact constructor/record grammar below needs no source pin.
ARRAY_KERNEL = "b1134f3b05b19471bf65e00f4426c2ed1dc2cd10862515255e350d5c9b131f2f"
ARRAY_COLLECTION = "68757b4eff1895582e3db55e073f70789a2cc73363bb2f3b31b18993d3b5b891"


# This distribution setup has no pytest plugin entry point.
ARRAY_SETUP = "fb8588e24403c1aca89810d54f4b1ec2c2060472aabc41453b00e1d4d7bff78f"


def within_budget(tree: ast.AST, maximum: int) -> bool:
    return next(islice(ast.walk(tree), maximum, maximum + 1), None) is None


def inert(node: ast.AST, names: set[str], budget: int = 5) -> bool:
    if budget <= 0:
        return False
    if isinstance(node, ast.Name):
        return node.id in names
    if isinstance(node, ast.Constant):
        return type(node.value) in (str, int, bool, type(None))
    if isinstance(node, (ast.List, ast.Tuple)):
        return len(node.elts) <= 16 and all(inert(x, names, budget - 1) for x in node.elts)
    if isinstance(node, ast.Dict):
        return len(node.keys) <= 16 and all(
            k is not None and inert(k, names, budget - 1) and inert(v, names, budget - 1)
            for k, v in zip(node.keys, node.values, strict=True)
        )
    return False


@dataclass(frozen=True)
class Route:
    constructor: str
    method: str
    inputs: tuple[ast.expr, ...]


def literal_route(fn: ast.FunctionDef, marker: str) -> Route | None:
    if len(fn.decorator_list) != 1 or len(fn.body) != 2 or fn.returns or fn.type_params:
        return None
    mark = fn.decorator_list[0]
    if not (
        isinstance(mark, ast.Call)
        and dotted(mark.func) == f"{marker}.parametrize"
        and len(mark.args) == 2
        and not mark.keywords
        and isinstance(mark.args[0], ast.Constant)
        and type(mark.args[0].value) is str
        and isinstance(mark.args[1], (ast.List, ast.Tuple))
        and 1 <= len(mark.args[1].elts) <= 16
    ):
        return None
    columns = [v.strip() for v in mark.args[0].value.split(",")]
    args = fn.args
    if (
        columns != [v.arg for v in args.args]
        or len(columns) != len(set(columns))
        or args.posonlyargs
        or args.kwonlyargs
        or args.vararg
        or args.kwarg
        or args.defaults
        or any(v.annotation for v in args.args)
    ):
        return None
    assignment = direct_assignment(fn.body[0])
    if not assignment:
        return None
    local, call = assignment
    if not (
        isinstance(local, ast.Name)
        and isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and isinstance(factory := call.func.value, ast.Call)
        and isinstance(factory.func, ast.Name)
        and len(factory.args) == 1
        and isinstance(param := factory.args[0], ast.Name)
        and param.id in columns
        and not factory.keywords
        and not call.keywords
        and len(call.args) == 1
        and isinstance(call.args[0], ast.Constant)
        and type(call.args[0].value) is str
        and not {local.id, factory.func.id, marker.split(".")[0], "str"} & set(columns)
        and local.id != factory.func.id
    ):
        return None
    assertion = fn.body[1]
    if not (
        isinstance(assertion, ast.Assert)
        and assertion.msg is None
        and isinstance(comp := assertion.test, ast.Compare)
        and dotted(comp.left) == local.id
        and len(comp.ops) == 1
        and isinstance(comp.ops[0], ast.Eq)
        and isinstance(comp.comparators[0], ast.Dict)
        and inert(comp.comparators[0], set(columns))
    ):
        return None
    inputs = []
    for row in mark.args[1].elts:
        if not isinstance(row, (ast.Tuple, ast.List)) or len(row.elts) != len(columns):
            return None
        if not all(inert(cell, {"str"}) for cell in row.elts):
            return None
        inputs.append(row.elts[columns.index(param.id)])
    return Route(factory.func.id, call.func.attr, tuple(inputs))


def discard_dead_write(
    block: list[ast.stmt], pos: int, *, absent: str = "", present: str = ""
) -> None:
    """Only a pure, false condition and a local literal-key write disappear.

    Keeping the else suite preserves every still-reachable statement. An
    assignment expression, local binder or effectful guard cannot vanish.
    """
    if pos >= len(block) or not isinstance(guard := block[pos], ast.If) or len(guard.body) != 1:
        return
    pair = direct_assignment(guard.body[0])
    if (
        not pair
        or not isinstance(pair[0], ast.Subscript)
        or not isinstance(pair[0].value, ast.Name)
    ):
        return
    if not isinstance(pair[0].slice, ast.Constant) or not (
        isinstance(pair[1], ast.Constant) or dotted(pair[1])
    ):
        return
    cond = guard.test
    if isinstance(cond, ast.BoolOp) and isinstance(cond.op, ast.And) and len(cond.values) == 2:
        tail = cond.values[1]
        if not (
            isinstance(tail, ast.UnaryOp)
            and isinstance(tail.op, ast.Not)
            and isinstance(tail.operand, ast.Name)
        ):
            return
        cond = cond.values[0]
    if (absent and dotted(cond) == absent) or (
        present
        and isinstance(cond, ast.Compare)
        and len(cond.ops) == 1
        and isinstance(cond.ops[0], ast.Is)
        and dotted(cond.left) == present
        and isinstance(cond.comparators[0], ast.Constant)
        and cond.comparators[0].value is None
    ):
        block[pos : pos + 1] = guard.orelse


def array_kernel(tree: ast.Module, route: Route, class_name: str) -> bool:
    if class_name != "Schema" or route.method != "json_schema" or not within_budget(tree, 6000):
        return False
    # A nonempty array of exact ints recursively constructs unnamed Schema
    # instances over one int or Or(*ints). A singleton builtin str follows
    # TYPE. No comparable value or singleton Or alternative can be None.
    for value in route.inputs:
        if not isinstance(value, ast.List) or not 1 <= len(value.elts) <= 16:
            return False
        if not (len(value.elts) == 1 and dotted(value.elts[0]) == "str") and not all(
            isinstance(cell, ast.Constant) and type(cell.value) is int for cell in value.elts
        ):
            return False
    residual = deepcopy(tree)
    functions = [
        nested
        for cls in residual.body
        if isinstance(cls, ast.ClassDef) and cls.name == class_name
        for method in cls.body
        if isinstance(method, ast.FunctionDef) and method.name == route.method
        for nested in method.body
        if isinstance(nested, ast.FunctionDef) and nested.name == "_json_schema"
    ]
    if len(functions) != 1:
        return False
    slots = {
        dump(ast.parse(expr, mode="eval").body): expr
        for expr in (
            "allow_reference and schema.as_reference",
            "flavor == COMPARABLE",
            "len(or_values) == 1",
        )
    }
    for node in ast.walk(functions[0]):
        if not isinstance(node, ast.If):
            continue
        # Only project the three lexical slots in the audited renderer.
        condition = slots.pop(dump(node.test), None)
        if condition == "allow_reference and schema.as_reference":
            discard_dead_write(node.orelse, 0, absent="schema.name")
        elif condition == "flavor == COMPARABLE":
            discard_dead_write(node.body, 0, present="s")
        elif condition == "len(or_values) == 1":
            discard_dead_write(node.body, 1, present="or_value")
    if slots:
        return False
    return library_fingerprint(residual) == ARRAY_KERNEL


def simple_args(fn: ast.FunctionDef) -> list[str] | None:
    a = fn.args
    if (
        fn.decorator_list
        or fn.returns
        or fn.type_params
        or a.posonlyargs
        or a.kwonlyargs
        or a.vararg
        or a.kwarg
        or any(x.annotation for x in a.args)
    ):
        return None
    return [n.arg for n in a.args]


def compact_projection(tree: ast.Module, route: Route, class_name: str) -> str | None:
    """Derive guard facts from an ordinary field-only constructor and fresh dict."""
    if (
        len(tree.body) != 1
        or not isinstance(tree.body[0], ast.ClassDef)
        or not within_budget(tree, 250)
    ):
        return None
    result = deepcopy(tree)
    cls = result.body[0]
    assert isinstance(cls, ast.ClassDef)
    if (
        cls.name != class_name
        or cls.bases
        or cls.keywords
        or cls.type_params
        or cls.decorator_list
        or len(cls.body) != 2
        or not isinstance(init := cls.body[0], ast.FunctionDef)
        or not isinstance(method := cls.body[1], ast.FunctionDef)
        or init.name != "__init__"
        or method.name != route.method
        or method.name.startswith("_")
    ):
        return None
    params = simple_args(init)
    formals = simple_args(method)
    if (
        not params
        or len(params) < 2
        or len(init.args.defaults) != len(params) - 2
        or not all(isinstance(x, ast.Constant) and x.value is None for x in init.args.defaults)
        or not formals
        or len(formals) != 2
        or method.args.defaults
        or len(method.body) < 2
    ):
        return None
    fields = {}
    for stmt in init.body:
        pair = direct_assignment(stmt)
        if not (
            pair
            and isinstance(pair[0], ast.Attribute)
            and dotted(pair[0].value) == params[0]
            and not pair[0].attr.startswith("_")
            and pair[0].attr != method.name
            and isinstance(pair[1], ast.Name)
            and pair[1].id in params[1:]
        ):
            return None
        fields[f"{formals[0]}.{pair[0].attr}"] = pair[1].id
    start = direct_assignment(method.body[0])
    if not (
        start
        and isinstance(start[0], ast.Name)
        and start[0].id not in formals
        and isinstance(start[1], ast.Dict)
        and not start[1].keys
    ):
        return None
    record = start[0].id
    end = method.body[-1]
    if (
        not isinstance(end, ast.Return)
        or not isinstance(end.value, ast.Name)
        or end.value.id != record
    ):
        return None
    # Apart from discarded arms, accept only inert writes into this fresh
    # dict. No value or receiver can be rebound, observed or passed elsewhere.
    for i in reversed(range(1, len(method.body) - 1)):
        for field, param in fields.items():
            if param != params[1]:
                discard_dead_write(method.body, i, absent=field)
            elif all(not (isinstance(x, ast.Constant) and x.value is None) for x in route.inputs):
                discard_dead_write(method.body, i, present=field)
    for stmt in method.body[1:-1]:
        pair = direct_assignment(stmt)
        if not (
            pair
            and isinstance(pair[0], ast.Subscript)
            and dotted(pair[0].value) == record
            and isinstance(pair[0].slice, ast.Constant)
            and type(pair[0].slice.value) is str
            and (isinstance(pair[1], ast.Constant) or dotted(pair[1]) in fields)
        ):
            return None
    return library_fingerprint(result)


def collection(
    tree: ast.Module, candidate: ast.FunctionDef, owner: str, class_name: str
) -> str | None:
    """Separate eager imports, decorators and hooks from uncalled test bodies."""
    if not within_budget(tree, 20000):
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)) or (
            isinstance(node, ast.Name)
            and node.id
            in {
                "__builtins__",
                "__import__",
                "delattr",
                "eval",
                "exec",
                "getattr",
                "globals",
                "setattr",
                "vars",
            }
        ):
            return None
        if isinstance(node, ast.Attribute) and (
            node.attr.startswith("__")
            or isinstance(node.ctx, (ast.Store, ast.Del))
            and dotted(node.value) != "self"
        ):
            return None
    eager: list[ast.stmt] = []
    simple = True
    names: set[str] = set()
    for stmt in tree.body:
        if not isinstance(stmt, ast.FunctionDef):
            eager.append(stmt)
            if not (
                isinstance(stmt, ast.ImportFrom)
                and not stmt.level
                and (
                    (stmt.module == owner and all(a.name == class_name for a in stmt.names))
                    or (stmt.module == "pytest" and all(a.name == "mark" for a in stmt.names))
                )
                or isinstance(stmt, ast.Import)
                and all(a.name == "pytest" for a in stmt.names)
            ):
                simple = False
            continue
        if stmt.name in names or stmt.name.startswith(("pytest_", "setup", "teardown", "__")):
            return None
        names.add(stmt.name)
        if stmt is candidate:
            continue
        if (
            stmt.type_params
            or stmt.returns
            or stmt.args.defaults
            or stmt.args.kwonlyargs
            or any(arg.annotation for arg in (*stmt.args.posonlyargs, *stmt.args.args))
            or stmt.args.vararg
            or stmt.args.kwarg
        ):
            return None
        for decorator in stmt.decorator_list:
            eager.append(ast.Expr(value=decorator))
        if stmt.decorator_list or not all(isinstance(n, ast.Pass) for n in stmt.body):
            simple = False
    scaffold = ast.Module(body=eager, type_ignores=[])
    if names & {n.id for n in ast.walk(scaffold) if isinstance(n, ast.Name)}:
        return None
    if simple:
        return "compact"
    return "array" if library_fingerprint(scaffold) == ARRAY_COLLECTION else None


def test_revision(
    index: "Index", sid: str, test_path: str, changed_paths: set[str]
) -> tuple[str, str] | None:
    resolver = index.partials
    fn = index.syntax.get(sid)
    if resolver is None or not isinstance(fn, ast.FunctionDef) or not fn.decorator_list:
        return None
    if resolver.binding(test_path, fn.name) is not fn:
        return None
    bindings = {
        name: target
        for name, (target, stmt) in resolver.imports[test_path].items()
        if resolver.binding(test_path, name, fn) is stmt
    }
    for name, target in bindings.items():
        if target not in ("pytest.mark", "pytest"):
            continue
        route = literal_route(fn, name if target == "pytest.mark" else f"{name}.mark")
        if not route:
            continue
        owner, _, cls = bindings.get(route.constructor, "").rpartition(".")
        path = resolver.modules.get(owner)
        if (
            not path
            or path not in changed_paths
            or owner in sys.stdlib_module_names
            or owner == "pytest"
            or path not in (f"{owner}.py", f"{owner}/__init__.py")
            or resolver.scopes[test_path].counts.get("str")
            or "pytest" in resolver.modules
        ):
            continue
        if not isinstance(resolver.binding(path, cls), ast.ClassDef):
            continue
        style = collection(resolver.trees[test_path], fn, owner, cls)
        extra = set(index.sources) - {path, test_path}
        if style == "compact" and not extra:
            residual = compact_projection(resolver.trees[path], route, cls)
            if residual:
                return path, residual
        if (
            style == "array"
            and extra == {"setup.py"}
            and "setup.py" not in changed_paths
            and "setup.py" in resolver.trees
            and library_fingerprint(resolver.trees["setup.py"]) == ARRAY_SETUP
        ):
            if array_kernel(resolver.trees[path], route, cls):
                return path, ARRAY_KERNEL
    return None


def literal_expectation(stmt: ast.stmt) -> ast.expr | None:
    if (
        isinstance(stmt, ast.Assert)
        and stmt.msg is None
        and isinstance(test := stmt.test, ast.Compare)
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and inert(test.comparators[0], set(), 12)
    ):
        return test.left
    return None


def passive_addition(fn: ast.FunctionDef) -> bool:
    # New test registration establishes a function. Restrict its body as well:
    # no mutation or callback can install a binding for a subsequent test.
    if (
        len(fn.body) != 2
        or not (pair := direct_assignment(fn.body[0]))
        or not isinstance(pair[0], ast.Name)
    ):
        return False
    assertion = literal_expectation(fn.body[1])
    if not (
        isinstance(assertion, ast.Call)
        and dotted(assertion.func) == f"{pair[0].id}.json_schema"
        and len(assertion.args) == 1
        and inert(assertion.args[0], set())
        and not assertion.keywords
    ):
        return False
    if not isinstance(pair[1], ast.Call) or dotted(pair[1].func) != "Schema":
        return False
    for node in ast.walk(pair[1]):
        if isinstance(node, ast.Call):
            if dotted(node.func) not in {"Schema", "Or"} or any(
                k.arg not in {"name", "description"} for k in node.keywords
            ):
                return False
        elif isinstance(node, ast.Name):
            if node.id not in {"Schema", "Or"}:
                return False
        elif not isinstance(
            node, (ast.keyword, ast.Load, ast.List, ast.Dict, ast.Tuple, ast.Constant)
        ):
            return False
    return True


def closed_test_edit(old: ast.Module, new: ast.Module) -> bool:
    def split(tree: ast.Module) -> tuple[list[str], dict[str, ast.FunctionDef]]:
        fixed = []
        tests = {}
        for stmt in tree.body:
            if (
                isinstance(stmt, ast.FunctionDef)
                and stmt.name.startswith("test_")
                and simple_args(stmt) == []
            ):
                tests[stmt.name] = stmt
            else:
                fixed.append(dump(stmt))
        return fixed, tests

    before, left = split(old)
    after, right = split(new)
    if before != after:
        return False
    for name in left.keys() & right.keys():
        a, b = left[name].body, right[name].body
        if len(a) != len(b):
            return False
        for x, y in zip(a, b, strict=True):
            if dump(x) == dump(y):
                continue
            first, second = literal_expectation(x), literal_expectation(y)
            if first is None or second is None or dump(first) != dump(second):
                return False
    removed, added = left.keys() - right.keys(), right.keys() - left.keys()
    if any(
        isinstance(n, ast.Name) and n.id in removed | added
        for tree in (old, new)
        for n in ast.walk(tree)
    ):
        return False
    # Match a renamed, otherwise identical definition before checking additions.
    unmatched = [[dump(s) for s in left[name].body] for name in sorted(removed)]
    for name in sorted(added):
        body = [dump(s) for s in right[name].body]
        if body in unmatched:
            unmatched.remove(body)
        elif not passive_addition(right[name]):
            return False
    return not unmatched


def guarded_write_exclusions(
    before: "Index", after: "Index", changed_paths: set[str]
) -> dict[str, set[str]]:
    """A closed test may shed only its aggregate production and collection seeds."""
    exclusions: dict[str, set[str]] = {}
    if not changed_paths or set(before.sources) != set(after.sources):
        return exclusions
    for sid, node in after.nodes.items():
        if (
            node.kind != "test"
            or sid not in before.nodes
            or before.nodes[sid].fingerprint != node.fingerprint
        ):
            continue
        old = test_revision(before, sid, node.path, changed_paths)
        if old and test_revision(after, sid, node.path, changed_paths) == old:
            assert before.partials is not None and after.partials is not None
            if not closed_test_edit(
                before.partials.trees[node.path], after.partials.trees[node.path]
            ):
                continue
            exclusions[sid] = {old[0], node.path}
    return exclusions
