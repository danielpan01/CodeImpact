"""Reconstruct possible source observations backwards from the consumer."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_annotations, prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, body, only, span


def _message(path, node, parents):
    """From a string conversion, recover a unique adjacent context binding."""
    call = parents[node]
    require(
        isinstance(node.value, ast.Name)
        and isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "str"
        and call.args == [node]
        and not call.keywords,
        "Unknown exception use",
    )
    local = node.value.id
    use = parents[call]
    if isinstance(use, ast.Compare):
        use = parents[use]
    require(
        isinstance(use, ast.Call)
        and isinstance(use.func, ast.Attribute)
        and use.func.attr in {"assertEqual", "assertTrue"}
        and isinstance(use.func.value, ast.Name)
        and use.func.value.id == "self"
        and isinstance(parents[use], ast.Expr),
        "Escaped exception text",
    )
    line = parents[use]
    suite = parents[line]
    require(
        isinstance(suite, (ast.FunctionDef, ast.For))
        and line in suite.body
        and suite.body.index(line) > 0,
        "Unresolved assertion scope",
    )
    previous = suite.body[suite.body.index(line) - 1]
    require(isinstance(previous, ast.With), "Missing adjacent capture")
    [item] = previous.items
    binding = item.optional_vars
    capture = item.context_expr
    require(
        isinstance(binding, ast.Name)
        and binding.id == local
        and isinstance(capture, ast.Call)
        and isinstance(capture.func, ast.Attribute)
        and capture.func.attr == "assertRaises"
        and isinstance(capture.func.value, ast.Name)
        and capture.func.value.id == "self"
        and all(isinstance(stmt, ast.Expr) for stmt in previous.body),
        "Unresolved exception binding",
    )
    return [path, local, span(binding), span(node), span(call)]


def _inventory(rev):
    """An unaccounted capture anywhere can invalidate an absence claim."""
    sites = []
    messages = []
    pending = set()
    for path in rev.files:
        root = rev.tree(path)
        parents = {c: n for n in ast.walk(root) for c in ast.iter_child_nodes(n)}
        for node in parents:
            if not isinstance(node, ast.Attribute):
                continue
            attr = node.attr
            if attr not in {
                "raises",
                "assertRaises",
                "exception",
                "traceback",
                "getrepr",
                "frame",
                "fullsource",
                "statement",
                "source",
                "tb",
                "extract_tb",
                "getsourcefile",
                "findsource",
                "f_code",
            }:
                continue
            require(len(sites) < 64, "Too many observations")
            sites.append([path, span(node), attr])
            if attr == "exception":
                messages.append(_message(path, node, parents))
                continue
            if attr == "assertRaises":
                continue
            parent = parents[node]
            if attr == "raises" and isinstance(parent, ast.Call) and parent.func is node:
                item = parents[parent]
                if (
                    isinstance(item, ast.withitem)
                    and item.optional_vars is None
                    and isinstance(parents[item], ast.With)
                ):
                    continue
            pending.add(node)
    return sorted(sites), sorted(messages), pending


def _stack(rev, sid, target, block):
    """Resolve the helper from the edited module back through its facade."""
    path, _, test = sid.partition("::")
    provider = target.partition("::")[0]
    _, package, file = provider.split("/")
    client = rev.tree(path)
    [item] = block.items
    capture = item.context_expr
    [kind] = capture.args
    [stmt] = block.body
    call = stmt.value
    require(
        isinstance(stmt, ast.Expr)
        and isinstance(call, ast.Call)
        and not call.args
        and not call.keywords
        and isinstance(kind, ast.Name)
        and kind.id in {"ValueError", "TypeError", "RuntimeError"}
        and not capture.keywords
        and capture.func.attr == "raises",
        "Unproved capture",
    )
    helper = call.func.attr
    symbol = provider + "::" + helper
    fn = rev.node(symbol)
    [stop] = body(fn)
    require(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and not fn.returns
        and not ast.unparse(fn.args)
        and not fn.type_params
        and isinstance(stop, ast.Raise)
        and stop.cause is None
        and isinstance(stop.exc, ast.Call)
        and isinstance(stop.exc.func, ast.Name)
        and stop.exc.func.id == kind.id
        and not stop.exc.keywords
        and len(stop.exc.args) <= 1
        and all(isinstance(x, ast.Constant) and type(x.value) is str for x in stop.exc.args),
        "No unique literal exception",
    )
    # Refuse a changed global exception constructor or any competing declaration.
    for declaration in body(rev.tree(provider)):
        require(
            isinstance(declaration, (ast.ImportFrom, ast.FunctionDef))
            and getattr(declaration, "name", None) != kind.id
            and all((a.asname or a.name) != kind.id for a in getattr(declaration, "names", ())),
            "Unverified provider startup",
        )
    [export] = body(rev.tree("src/" + package + "/__init__.py"))
    require(
        isinstance(export, ast.ImportFrom)
        and export.level == 1
        and export.module + ".py" == file
        and any(a.name == helper and not a.asname for a in export.names),
        "Unverified export",
    )
    *imports, consumer = body(client)
    require(
        consumer is rev.node(sid)
        and isinstance(consumer, ast.FunctionDef)
        and not consumer.decorator_list
        and not ast.unparse(consumer.args)
        and not consumer.returns
        and not consumer.type_params
        and len(imports) == 2
        and all(isinstance(n, ast.Import) and len(n.names) == 1 for n in imports),
        "Unverified consumer",
    )
    aliases = {i.names[0].asname or i.names[0].name: i.names[0].name for i in imports}
    required = {call.func.value.id: package, capture.func.value.id: "pytest"}
    require(
        len(required) == 2
        and aliases == required
        and not (set(aliases) | {test}) & {"str", kind.id},
        "Unresolved import",
    )
    return [dict(symbol=sid, site=span(call)), dict(symbol=symbol, site=span(stop))]


def _trace(rev, sid, target, pending):
    test = rev.node(sid)
    block, *assignments, assertion = body(test)
    require(
        len(assignments) <= 12
        and isinstance(block, ast.With)
        and isinstance(assertion, ast.Assert)
        and assertion.msg is None,
        "Unresolved observation",
    )
    stack = _stack(rev, sid, target, block)
    [item] = block.items
    pending.remove(item.context_expr.func)
    expr = assertion.test
    require(
        isinstance(expr, ast.Compare)
        and isinstance(only(expr.ops), ast.In)
        and isinstance(expr.left, ast.Constant)
        and type(expr.left.value) is str,
        "Unknown assertion",
    )
    chain = []
    names = set()

    def peel(node):
        # Work towards the only definition of the name underlying this expression.
        for _ in range(16):
            if isinstance(node, ast.Name):
                chain.append(("load", node, node.id))
                return node.id
            if isinstance(node, ast.Call):
                require(
                    isinstance(node.func, ast.Name) and node.func.id == "str" and not node.keywords,
                    "Unexpected call",
                )
                chain.append(("str", node, None))
                node = only(node.args)
            elif isinstance(node, ast.Subscript):
                number = node.slice
                sign = 1
                if isinstance(number, ast.UnaryOp) and isinstance(number.op, ast.USub):
                    number = number.operand
                    sign = -1
                require(
                    isinstance(number, ast.Constant)
                    and type(number.value) is int
                    and -2 <= sign * number.value < 2,
                    "Unknown frame index",
                )
                chain.append(("entry", node, sign * number.value))
                node = node.value
            else:
                require(
                    isinstance(node, ast.Attribute)
                    and node.attr in {"value", "traceback", "frame", "code", "fullsource"},
                    "Unknown reader",
                )
                pending.discard(node)
                chain.append((node.attr, node, None))
                node = node.value
        raise ValueError("Observation depth")

    chain.append(("contains", expr, None))
    key = peel(only(expr.comparators))
    for stmt in reversed(assignments):
        require(isinstance(stmt, ast.Assign), "Conditional observation")
        dest = only(stmt.targets)
        require(
            isinstance(dest, ast.Name) and dest.id == key and key not in names, "Competing write"
        )
        names.add(key)
        chain.append(("assign", dest, key))
        key = peel(stmt.value)
    dest = item.optional_vars
    require(
        isinstance(dest, ast.Name)
        and dest.id == key
        and key not in names
        and not (names | {key})
        & {
            "str",
            item.context_expr.func.value.id,
            block.body[0].value.func.value.id,
            item.context_expr.args[0].id,
        }
        and not pending
        and len(chain) < 48,
        "Unresolved capture or other reader",
    )
    chain.append(("capture", dest, key))
    steps = [
        dict(step=i, site=span(node), op=op, value=value)
        for i, (op, node, value) in enumerate(reversed(chain))
    ]
    ops = [s["op"] for s in steps if s["op"] not in {"assign", "load"}]
    source = None
    if ops != ["capture", "value", "str", "contains"]:
        require(
            ops
            == ["capture", "traceback", "entry", "frame", "code", "fullsource", "str", "contains"],
            "Unsupported observation",
        )
        index = only(s["value"] for s in steps if s["op"] == "entry")
        source = stack[index]["symbol"].partition("::")[0]
    return dict(frames=stack, steps=steps, source=source)


def _verify(ctx, sid, row, proof, facts, unresolved):
    target = row["before"]["target"]
    horizon_annotations.validate(ctx, sid, target, row)
    expected = dict(test=sid, claim=canonical_hash(row))
    observed = False
    for side, _ in SIDES:
        # Consumption of a site applies only to this single caller.
        pending = unresolved[side].copy()
        trace = _trace(getattr(ctx, side), sid, target, pending) if pending else None
        expected[side] = dict(**facts[side], target=target, trace=trace)
        if trace and trace["source"] == target.partition("::")[0]:
            observed = True
    require(
        canonical_hash(expected) == canonical_hash(proof), "Missing or altered observation evidence"
    )
    return "edited source observed" if observed else None


def _prepare(pair, extra, revisions):
    """Verifier-owned source facts. No producer ASTs, receipts or decisions enter this step."""
    prism_guard.runner(pair, extra, revisions)
    ctx = Context(pair)
    facts = {}
    pending = {}
    for side, _ in SIDES:
        rev = getattr(ctx, side)
        require(
            len({prism_guard._module(p) for p in rev.files}) == len(rev.files), "Ambiguous layout"
        )
        sites, messages, pending[side] = _inventory(rev)
        facts[side] = dict(
            commit=revisions[side]["receipt"]["commit"]["sha"],
            sites=sites,
            messages=messages,
            readers=prism_guard.observation(rev.files)["readers"],
        )
    return ctx, facts, pending


def project(pair, old, prior, cuts, receipts, *, extra, revisions):
    """Only the verified parent's withdrawals can be reconsidered."""
    order = list(prior["order"])
    categories = prior["categories"].copy()
    require(
        set(order) == set(categories)
        and len(order) == len(categories)
        and cuts.keys() <= set(old.order) - set(order),
        "Unrelated observation claims",
    )
    checks = {}
    try:
        ctx, facts, unresolved = _prepare(pair, extra, revisions)
    except DECLINE as exc:
        failure = "unsupported: " + str(exc)
    else:
        failure = None
    for sid, row in sorted(cuts.items()):
        try:
            reason = failure or _verify(ctx, sid, row, receipts.get(sid), facts, unresolved)
        except DECLINE as exc:
            reason = "unsupported: " + str(exc)
        if reason:
            earlier = set(old.order[: old.order.index(sid)])
            order.insert(max((i + 1 for i, s in enumerate(order) if s in earlier), default=0), sid)
            categories[sid] = old.evidence[sid]
        checks[sid] = dict(action="restore" if reason else "keep", reason=reason or "verified")
    return dict(order=order, categories=categories, checks=checks)
