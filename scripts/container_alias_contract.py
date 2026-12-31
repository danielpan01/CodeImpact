"""Bounds for exact built-in containers and syntax-only locations in the captured source."""

import ast
from copy import copy

from codeimpact.real_evaluate import require
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_identity_syntax import identifier

LIMIT = 8


def literal(node):
    if isinstance(node, ast.List):
        pairs = [(i, None, expr) for i, expr in enumerate(node.elts)]
        kind = "list"
    else:
        if None in node.keys:
            raise state.Stop("open-container", node)
        pairs = [(key(k), span(k), v) for k, v in zip(node.keys, node.values, strict=True)]
        kind = "dict"
    if len(pairs) > LIMIT or len({label for label, _, _ in pairs}) != len(pairs):
        raise state.Stop("open-container", node)
    for _, _, expr in pairs:
        if not isinstance(expr, (ast.Name, ast.Attribute, ast.Subscript)):
            raise state.Stop("open-element", expr)
    return kind, pairs


def key(node):
    if (
        not isinstance(node, ast.Constant)
        or type(node.value) is not str
        or not 0 < len(node.value) <= 64
    ):
        raise state.Stop("open-key", node)
    return node.value


def index(node, kind):
    if kind == "dict":
        return key(node)
    if not isinstance(node, ast.Constant) or type(node.value) is not int or node.value < 0:
        raise state.Stop("open-index", node)
    return node.value


def container(node, env, read):
    if isinstance(node, ast.Name) and env.get(node.id, {}).get("kind") == "mapping":
        return None  # Leave keyword captures to the earlier binder.
    if not isinstance(node, (ast.Name, ast.Attribute)):
        raise state.Stop("open-container", node)
    obj = read(node, env)
    if obj["kind"] != "container":
        raise state.Stop("open-container", node)
    return obj["container"]


def field(expr, obj):
    # Delegate lookup to the previous resolver with an already evaluated receiver.
    node = copy(expr)
    node.value = ast.copy_location(ast.Name(id="<element>", ctx=ast.Load()), expr.value)
    return node, {node.value.id: obj}


def local(row, caller, stmt, env, value):
    label = identifier(name(one(stmt.targets)))
    previous = env.get(label)
    if previous is not None and previous["kind"] != value["kind"]:
        raise state.Stop("open-alias", stmt)
    event = "container-alias" if value["kind"] == "container" else "scalar-snapshot"
    pos = state.emit(
        row,
        event,
        caller,
        stmt,
        local=label,
        previous=previous,
        value=value,
        source=span(stmt.value),
    )
    env[label] = dict(value, binding_site=pos)


def lifecycle(parent):
    # Object mutation -> constructor -> scalar -> keywords -> effects -> receiver -> lifecycle.
    for _ in range(6):
        parent = parent["parent"]
    return parent


def diagnostic(rev, old):
    """Describe possible sharing and interruption without activating any archived method."""
    if "alias_sites" not in old:
        return old
    try:
        facts = old["alias_sites"]
        path, owner = old["owner"].split("::")
        cls = one(
            n for n in body(rev.tree(path)) if isinstance(n, ast.ClassDef) and n.name == owner
        )
        methods = [n for n in body(cls) if isinstance(n, ast.FunctionDef)]
        read = one(r for r in facts["reads"] if r["kind"] == "mapping")
        helper = one(fn for fn in methods if fn.name == read["method"])
        guard, write, result = body(helper)
        parameter = read["mapping"]
        require(
            helper.args.args[1].arg == parameter
            and isinstance(guard, ast.If)
            and not guard.orelse
            and isinstance(guard.test, ast.Compare)
            and name(guard.test.left) == parameter
            and isinstance(one(guard.test.ops), ast.Is)
            and isinstance(one(guard.test.comparators), ast.Constant)
            and guard.test.comparators[0].value is None,
            "Missing None branch",
        )
        fresh = one(guard.body)
        require(
            isinstance(fresh, ast.Assign)
            and name(one(fresh.targets)) == parameter
            and isinstance(fresh.value, ast.Dict)
            and not fresh.value.keys
            and span(write) == read["site"]
            and isinstance(result, ast.Return)
            and name(result.value) == parameter,
            "Different mapping flow",
        )
        calls = []
        for fn in methods:
            for stmt in body(fn):
                if not isinstance(stmt, ast.Assign) or not isinstance(stmt.value, ast.Call):
                    continue
                target = stmt.value.func
                if (
                    isinstance(target, ast.Attribute)
                    and target.attr == helper.name
                    and isinstance(target.value, ast.Name)
                    and fn.args.args
                    and target.value.id == fn.args.args[0].arg
                    and not stmt.value.keywords
                    and name(one(stmt.targets)) == name(one(stmt.value.args))
                ):
                    calls.append(dict(method=fn.name, local=name(stmt.targets[0]), site=span(stmt)))
        region = facts["separate_scope"]
        method = one(fn for fn in methods if fn.name == region["method"])
        save, replace, push, pause, pop, use, restore = body(method)
        require(
            [span(n) for n in (save, replace, pause.value, use.value, restore)]
            == [region[k] for k in ("save", "replace", "suspend", "use", "restore")]
            and isinstance(push, ast.Expr)
            and isinstance(push.value, ast.Call)
            and isinstance(pop, ast.Expr)
            and isinstance(pop.value, ast.Call),
            "Different resumption",
        )
        mapping = dict(
            parameter=parameter,
            guard=span(guard.test),
            fresh=span(fresh),
            write=read["site"],
            key=read["key"],
            returned=span(result),
            calls=calls,
            container=None,
            shared=None,
        )
        lifetime = dict(
            saved=region["save"],
            replaced=region["replace"],
            before=span(push.value),
            suspend=region["suspend"],
            after=[span(pop.value), region["use"]],
            assignment=region["restore"],
            finally_guarded=False,
            resumed=None,
            restored=None,
        )
        return dict(
            old, container_sites=dict(status="syntax-only", mapping=mapping, lifetime=lifetime)
        )
    except DECLINE:
        return old
