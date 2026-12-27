"""Positive evidence for eagerly built decorators and explicitly invoked wrappers."""

import ast
from dataclasses import dataclass

from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import (
    DECLINE,
    SIDES,
    Context,
    body,
    check,
    check_sites,
    event,
    method,
    name,
    only,
    span,
)
from scripts.horizon_delivery import MODEL, code, imported, prefix, unique
from scripts.horizon_scope import bound_names
from scripts.horizon_values import arguments

REASON = "The decorator expression reaches the edited operation on a bound receiver."


def active(tree, cls, model):
    from scripts.horizon_scope import block

    block(tree)
    declarations = unique(tree)
    for fn in body(cls):
        if isinstance(fn, ast.FunctionDef):
            check(
                not fn.decorator_list
                or code(fn.decorator_list) == ["contextmanager"]
                and "contextmanager" in declarations,
                "Active descriptor",
            )
            for d in (*fn.args.defaults, *fn.args.kw_defaults):
                check(
                    d is None
                    or isinstance(d, ast.Constant)
                    or isinstance(d, ast.Tuple)
                    and not d.elts
                    or isinstance(d, ast.Name)
                    and d.id == "Scope"
                    and d.id in declarations,
                    "Active default",
                )
            if not model:
                check(
                    not fn.returns
                    and not any(a.annotation for a in ast.walk(fn.args) if isinstance(a, ast.arg)),
                    "Eager method annotation",
                )
        # A yield anywhere in a claimed synchronous prefix changes call semantics.
        for n in ast.walk(fn):
            check(
                not isinstance(
                    n,
                    (
                        ast.Global,
                        ast.Nonlocal,
                        ast.NamedExpr,
                        ast.Import,
                        ast.ImportFrom,
                        ast.YieldFrom,
                    ),
                ),
                "Dynamic or competing binding",
            )
            if isinstance(n, ast.Yield):
                check(
                    isinstance(fn, ast.FunctionDef)
                    and code(fn.decorator_list) == ["contextmanager"],
                    "Generator factory",
                )
    unique(tree)
    for n in body(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)) or n is cls:
            continue
        check(
            isinstance(n, ast.Assign) and ast.unparse(n.value) == "Scope(value=None)",
            "Unclosed provider initialization",
        )
    if model:
        imp, a = imported(tree, "BaseModel")
        check(imp.module == "pydantic" and a.name == "BaseModel" and not imp.level, "Unknown model")
    else:
        for key, source in (
            ("deque", "collections"),
            ("defaultdict", "collections"),
            ("wraps", "functools"),
            ("contextmanager", "contextlib"),
        ):
            if key in unique(tree):
                imp, a = imported(tree, key)
                check(
                    imp.module == source and not imp.level and a.name == key,
                    "Rebound support function",
                )


def bind(path, route, outer):
    fn = route.factory.func
    key = fn.attr if isinstance(fn, ast.Attribute) else "__call__"
    call = route.factory
    env = route.captures
    hops = []
    for _ in range(4):
        current = method(route.owner, key)
        check(not current.decorator_list and not current.type_params, "Unknown method descriptor")
        result = arguments(current, call, env, receiver=route.instance)
        check(result.state == "bound", "Factory arguments")
        owner = route.instance.symbol + "." + key
        hops.append(
            event("argument", owner, current, "Bound receiver and arguments for " + key + ".")
        )
        env = result.values
        if current is outer:
            return tuple(hops), env
        ret = only(body(current))
        check(
            isinstance(ret, ast.Return) and isinstance(ret.value, ast.Call), "Unproven forwarding"
        )
        call = ret.value
        check(
            isinstance(call.func, ast.Attribute) and env[name(call.func.value)] == route.instance,
            "Distinct receiver",
        )
        key = call.func.attr
        hops.append(
            event("invocation", owner, call, "Forward to another method on the same instance.")
        )
    raise ValueError("Forwarding depth")


def demand(rev, sid, r):
    path = sid.partition("::")[0]
    ident = r.original.name
    todo = list(r.rest)
    events = []
    if isinstance(todo[0], ast.Assign):
        alias = todo.pop(0)
        check(name(alias.value) == ident, "Not a stored wrapper")
        ident = name(only(alias.targets))
        check(ident not in r.captures and ident != r.receiver, "Aliased capture")
        events.append(
            event("storage", sid, alias, "Preserve the identity of the returned function.")
        )
    nxt = todo.pop(0)
    if isinstance(nxt, ast.With):
        item = only(nxt.items)
        check(item.optional_vars is None or name(item.optional_vars) != ident, "Replaced wrapper")
        context = item.context_expr
        check(isinstance(context, ast.Call), "Unknown context prerequisite")
        if ast.unparse(context) == "pytest.raises(RuntimeError)":
            stmt, a = imported(rev.tree(path), "pytest")
            check(
                isinstance(stmt, ast.Import)
                and a.name == "pytest"
                and "RuntimeError" not in unique(rev.tree(path)),
                "Competing context",
            )
        else:
            check(
                r.registered
                and isinstance(context.func, ast.Attribute)
                and name(context.func.value) == r.receiver
                and r.fields.get("overrides") == "deque",
                "Unverified context",
            )
            handler = method(r.owner, context.func.attr)
            check(
                code(handler.decorator_list) == ["contextmanager"]
                and code(body(handler)[:3])
                == [
                    "_scope = scope(factory=factory, value=value)",
                    "self.overrides[feature].append(_scope)",
                    "yield",
                ],
                "Context prefix",
            )
            values = arguments(
                handler, context, r.captures, receiver=r.instance, defaults={"Scope": "default"}
            ).values
            check(
                values["scope"] == "default"
                and len(context.args) == 1
                and all(v.arg == "value" for v in context.keywords)
                and values["feature"].role == "object"
                and values["value"].role == "Mock",
                "Storage context",
            )
            events.append(
                event(
                    "yield",
                    r.instance.symbol + "." + handler.name,
                    body(handler)[2],
                    "The temporary binding reaches yield before cleanup.",
                )
            )
        events.append(
            event("prerequisite", sid, context, "Enter the context before invoking the wrapper.")
        )
        nxt = nxt.body[0]
    check(
        isinstance(nxt, (ast.Expr, ast.Return))
        and isinstance(nxt.value, ast.Call)
        and name(nxt.value.func) == ident,
        "No explicit call",
    )
    return events, nxt.value


def annotation(rev, tree, node, model):
    check(
        not any(isinstance(s, ast.ImportFrom) and s.module == "__future__" for s in tree.body),
        "Postponed annotations",
    )
    check(node and len(list(ast.walk(node))) <= 16, "Annotation limit")
    for n in ast.walk(node):
        if isinstance(n, ast.Name):
            if n.id in ("str", "bool", "int", "bytes"):
                check(n.id not in unique(tree), "Shadowed annotation")
                continue
            imp, a = imported(tree, n.id)
            if n.id == "Union":
                check(
                    imp.module == "typing" and not imp.level and a.name == "Union", "Rebound typing"
                )
            else:
                check(model and imp.module and not imp.level, "Unknown annotation alias")
                src = imp.module.replace(".", "/") + ".py"
                defs = rev.tree(src)
                declared = only(
                    k
                    for k in defs.body
                    if isinstance(k, ast.AnnAssign) and name(k.target) == a.name
                )
                check(
                    ast.unparse(declared.annotation) == "TypeAlias"
                    and isinstance(declared.value, ast.Subscript)
                    and name(declared.value.value) == "Callable",
                    "Unsupported callable alias",
                )
                check(
                    imported(defs, "Callable")[0].module == "typing"
                    and imported(defs, "TypeAlias")[0].module == "typing",
                    "Typing identity",
                )
        elif isinstance(n, ast.Constant):
            check(n.value is None, "Unsupported forward reference")
        else:
            check(
                isinstance(n, (ast.Load, ast.Tuple, ast.Subscript))
                and (not isinstance(n, ast.Subscript) or name(n.value) == "Union"),
                "Evaluated annotation",
            )
    return node


def loop(leaf, env, args):
    first = body(leaf)[0]
    if isinstance(first, ast.Return):
        check(isinstance(first.value, ast.Constant), "Not a literal return")
        return (), first.value
    check(isinstance(first, ast.For) and name(first.iter) in env, "No captured input")
    data = env[name(first.iter)]
    check(type(data) is dict and data and all(type(k) is str for k in data), "Empty capture")
    key = name(first.target)
    check(key != first.iter.id and first.iter.id not in args, "Shadowed capture")
    stmt = first.body[0]
    if isinstance(stmt, ast.Assign):
        op = stmt.value
        check(
            isinstance(op, ast.Subscript)
            and name(op.value) == name(first.iter)
            and name(op.slice) == key,
            "Unknown lookup",
        )
    else:
        check(
            isinstance(stmt, ast.If)
            and isinstance(stmt.test, ast.Compare)
            and isinstance(only(stmt.test.ops), ast.NotIn)
            and name(stmt.test.left) == key
            and type(args[name(only(stmt.test.comparators))]) is dict,
            "Missing keyword guard",
        )
        op = stmt.test
    return (first,), op


@dataclass(frozen=True)
class Facts:
    model: bool
    demand: bool
    setup: tuple
    bind: tuple
    delivery: tuple
    operation: ast.AST


def facts(rev, sid, target):
    path, _, qual = target.partition("::")
    parts = qual.split(".")
    check(len(parts) in (3, 4), "Decorator depth")
    r = prefix(rev, sid, target)
    tree = rev.tree(path)
    active(tree, r.owner, r.model)
    from scripts.horizon_startup import activation

    activation(rev, sid, target, r.model)
    check(
        not any(
            p.split("/")[0].removesuffix(".py")
            in {"pytest", "typing", "pydantic", "contextlib", "functools", "collections", "mock"}
            for p in rev.files
        ),
        "Shadowed dependency",
    )
    outer = method(r.owner, parts[1])
    hops, env = bind(path, r, outer)
    inner = rev.node(".".join([r.instance.symbol, *parts[1:3]]))
    check(
        isinstance(inner, ast.FunctionDef)
        and not inner.decorator_list
        and not inner.type_params
        and body(outer)[0] is inner
        and not inner.args.defaults
        and not inner.args.kwonlyargs,
        "Unknown decorator creation",
    )
    if len(parts) == 3:
        annotations = [
            a.annotation for a in ast.walk(inner.args) if isinstance(a, ast.arg) and a.annotation
        ]
        names = {
            n.id
            for ann in [*annotations, inner.returns]
            if ann
            for n in ast.walk(ann)
            if isinstance(n, ast.Name)
        }
        check(not names & bound_names(outer), "Local shadows evaluated annotation")
        for ann in annotations:
            annotation(rev, tree, ann, r.model)
        return Facts(
            r.model, False, r.events, hops, (), annotation(rev, tree, inner.returns, r.model)
        )
    leaf = rev.node(target)
    check(
        isinstance(leaf, ast.FunctionDef)
        and body(inner)[0] is leaf
        and not leaf.type_params
        and not leaf.returns
        and not leaf.args.defaults
        and not leaf.args.kwonlyargs,
        "Unsupported wrapper",
    )
    check(
        not r.original.type_params
        and not r.original.returns
        and not r.original.args.defaults
        and not r.original.args.kwonlyargs
        and not any(a.annotation for a in ast.walk(r.original.args) if isinstance(a, ast.arg)),
        "Original header",
    )
    check(
        len(body(outer)) == len(body(inner)) == 2
        and isinstance(body(outer)[1], ast.Return)
        and name(body(outer)[1].value) == inner.name
        and isinstance(body(inner)[1], ast.Return)
        and name(body(inner)[1].value) == leaf.name,
        "Unreturned decorator or wrapper",
    )
    fn = only(inner.args.args)
    check(
        ast.unparse(inner.args) == fn.arg
        and not fn.annotation
        and not inner.returns
        and not any(a.annotation for a in ast.walk(leaf.args) if isinstance(a, ast.arg)),
        "Unverified decorator signature",
    )
    if leaf.decorator_list:
        check(
            code(leaf.decorator_list) == ["wraps(" + fn.arg + ")"]
            and imported(tree, "wraps")[0].module == "functools"
            and "wraps" not in bound_names(outer),
            "Unknown wrapper",
        )
    # Reject late-bound cells replaced by a nested declaration or local assignment.
    check(
        not {inner.name, leaf.name, fn.arg}.intersection(env) and fn.arg != leaf.name,
        "Replaced capture",
    )
    events, call = demand(rev, sid, r)
    bound = arguments(leaf, call, r.captures)
    check(bound.state == "bound", "Wrapper binding")
    loops, op = loop(leaf, env, bound.values)
    for item in loops:
        capture = name(item.iter)
        check(capture not in bound_names(leaf), "Late-bound capture")
    delivery = [
        event(
            "return",
            r.instance.symbol + "." + outer.name,
            body(outer)[1],
            "Return a closure retaining the factory arguments.",
        ),
        event("invocation", sid, r.original, "Apply the returned decorator to the local function."),
        event(
            "return",
            target.rpartition(".")[0],
            body(inner)[1],
            "Store the returned wrapper under the local name.",
        ),
        *events,
        event("invocation", sid, call, "Explicit call enters the wrapper."),
        *(
            event(
                "iteration",
                target,
                n,
                "At least one captured keyword supplies the first iteration.",
            )
            for n in loops
        ),
    ]
    return Facts(r.model, True, r.events, hops, tuple(delivery), op)


def terminal(target, node):
    return event(
        "operation", target, node, "Reach the changed expression. No later result is assumed."
    )


def prove(pair, sid, target):
    return attempt(Context(pair), sid, target)


def attempt(ctx, sid, target):
    try:
        out = dict(kind="callable", action="add", reason=REASON, assumptions=[])
        for k, s in SIDES:
            f = facts(getattr(ctx, k), sid, target)
            if k == "base":
                previous = f
            else:
                check(
                    (f.model, f.demand) == (previous.model, previous.demand)
                    and ast.dump(f.operation) != ast.dump(previous.operation),
                    "Ambiguous operation pair",
                )
            if f.model:
                out["assumptions"] = [MODEL]
            steps = [*f.setup, *f.bind, *f.delivery, terminal(target, f.operation)]
            check(len(steps) <= 32, "Step limit")
            out[s] = dict(target=target, steps=steps, expression=span(f.operation))
        return out
    except DECLINE:
        return None


def verify(pair, sid, target, row):
    """Check the certificate backwards from the changed expression to the test."""
    validate(Context(pair), sid, target, row)


def validate(ctx, sid, target, row):
    try:
        check_sites(ctx, sid, row)
        require(
            set(row) == {"kind", "action", "reason", "assumptions", "before", "after"}
            and row["kind"] == "callable"
            and row["action"] == "add"
            and row["reason"] == REASON,
            "Callable identity",
        )
        for k, s in SIDES:
            rev = getattr(ctx, k)
            claim = row[s]
            leaf = rev.node(target)
            require(
                set(claim) == {"steps", "target", "expression"} and claim["target"] == target,
                "Wrong callable",
            )
            # Shared source premises, independently enforced order and terminal grammar.
            f = facts(rev, sid, target)
            require(row["assumptions"] == ([MODEL] if f.model else []), "Model assumption")
            queue = list(claim["steps"])
            if f.demand:
                start = body(leaf)[0]
                if isinstance(start, ast.For):
                    first = start.body[0]
                    op = first.test if isinstance(first, ast.If) else first.value
                    require(queue[-2]["phase"] == "iteration", "No first iteration")
                else:
                    op = start.value
                require(
                    [e["phase"] for e in f.delivery][:3] == ["return", "invocation", "return"]
                    and sum(e["phase"] == "invocation" for e in f.delivery) == 2,
                    "Uninvoked wrapper",
                )
            else:
                op = leaf.returns
                require(
                    not f.delivery and target.count(".") >= 2, "Annotation follows construction"
                )
            require(op is f.operation and queue.pop() == terminal(target, op), "Wrong operation")
            for chain in (f.delivery, f.bind, f.setup):
                for expected in reversed(chain):
                    require(
                        canonical_hash(queue.pop()) == canonical_hash(expected),
                        "Detached transition",
                    )
            require(
                not queue
                and f.setup[0]["symbol"] == sid
                and f.bind[-1]["symbol"] == target.rsplit(".", 2 if f.demand else 1)[0],
                "Different receiver path",
            )
    except DECLINE as exc:
        raise ValueError(f"Callable verification: {exc}") from exc
