"""Forward evidence for possible traceback readers in postponed-annotation cuts."""

import ast
from copy import deepcopy

from codeimpact.real_evaluate import canonical_hash, require
from scripts import prism_effects, prism_events
from scripts.atlas_core import DECLINE, SIDES, Context, body, name, only, span

# Direct readers remain subject to the preceding file-provenance proof.
TRACE = {
    "traceback",
    "frame",
    "fullsource",
    "getrepr",
    "statement",
    "source",
    "tb",
    "f_code",
    "findsource",
    "getsourcefile",
    "extract_tb",
}


def _messages(path, tree):
    """Pair a capture with its next assertion in this suite, including loop bodies."""
    for scope in ast.walk(tree):
        if not isinstance(scope, (ast.FunctionDef, ast.For)):
            continue
        for stmt, use in zip(scope.body, scope.body[1:], strict=False):
            if not isinstance(stmt, ast.With) or not isinstance(use, ast.Expr):
                continue
            item = stmt.items[0]
            if not (
                isinstance(item.optional_vars, ast.Name)
                and isinstance(item.context_expr, ast.Call)
                and ast.unparse(item.context_expr.func) == "self.assertRaises"
            ):
                continue
            local = item.optional_vars.id
            for call in ast.walk(use):
                if (
                    isinstance(call, ast.Call)
                    and ast.unparse(call.func) == "str"
                    and len(call.args) == 1
                    and ast.unparse(call.args[0]) == local + ".exception"
                ):
                    yield [path, local, span(item.optional_vars), span(call.args[0]), span(call)]


def inventory(rev):
    sites = []
    messages = []
    indirect = False
    for path in sorted(rev.files):
        tree = rev.tree(path)
        if any(isinstance(n, ast.Attribute) and n.attr == "exception" for n in ast.walk(tree)):
            messages.extend(_messages(path, tree))
        bare = {
            item.context_expr.func
            for stmt in ast.walk(tree)
            if isinstance(stmt, ast.With)
            for item in stmt.items
            if item.optional_vars is None and isinstance(item.context_expr, ast.Call)
        }
        for n in ast.walk(tree):
            if not isinstance(n, ast.Attribute) or n.attr not in TRACE | {
                "raises",
                "assertRaises",
                "exception",
            }:
                continue
            require(len(sites) < 64, "Observation limit")
            sites.append([path, span(n), n.attr])
            if n.attr in TRACE or (n.attr == "raises" and n not in bare):
                indirect = True
    require(len(messages) == sum(s[2] == "exception" for s in sites), "Unresolved exception reader")
    return sorted(sites), sorted(messages), indirect


def frames(rev, sid, stmt):
    """Follow a direct package export to an immediate literal raise."""
    path = sid.partition("::")[0]
    [item] = stmt.items
    context = item.context_expr
    [request] = stmt.body
    call = request.value
    imports = {
        a.asname or a.name: a
        for n in rev.tree(path).body
        if isinstance(n, ast.Import)
        for a in n.names
    }
    require(
        context.func.attr == "raises"
        and imports[name(context.func.value)].name == "pytest"
        and not context.keywords
        and not call.args
        and not call.keywords,
        "Capture setup",
    )
    package = imports[name(call.func.value)].name
    facade = "src/" + package + "/__init__.py"
    method = call.func.attr
    [export] = [
        imp
        for imp in rev.tree(facade).body
        if isinstance(imp, ast.ImportFrom)
        and any(a.name == method and not a.asname for a in imp.names)
    ]
    require(export.level == 1, "Indirect export")
    symbol = f"src/{package}/{export.module}.py::{method}"
    fn = rev.node(symbol)
    [exit_node] = body(fn)
    require(
        isinstance(exit_node, ast.Raise)
        and not exit_node.cause
        and name(exit_node.exc.func) == name(only(context.args)),
        "Unproved exception",
    )
    return [dict(symbol=sid, site=span(call)), dict(symbol=symbol, site=span(exit_node))]


def trace(rev, sid):
    test = rev.node(sid)
    first, *writes, last = body(test)
    require(
        isinstance(first, ast.With) and isinstance(last, ast.Assert) and len(writes) <= 12,
        "Unresolved traceback consumer",
    )
    stack = frames(rev, sid, first)
    item = only(first.items)
    current = name(item.optional_vars)
    events = []
    selected = None
    observed = None

    def event(node, op, value=None):
        require(len(events) < 48, "Traceback limit")
        events.append(dict(step=len(events), site=span(node), op=op, value=value))

    def apply(node, depth=0):
        nonlocal selected, observed
        require(depth < 16, "Expression limit")
        if isinstance(node, ast.Name):
            require(node.id == current, "Escaped traceback")
            event(node, "load", node.id)
            return state
        if isinstance(node, ast.Subscript):
            require(apply(node.value, depth + 1) == "traceback", "Unknown sequence")
            index = {"0": 0, "1": 1, "-1": -1, "-2": -2}[ast.unparse(node.slice)]
            selected = stack[index]["symbol"].partition("::")[0]
            event(node, "entry", index)
            return "entry"
        if isinstance(node, ast.Attribute):
            source = apply(node.value, depth + 1)
            require(
                (source, node.attr)
                in {
                    ("capture", "value"),
                    ("capture", "traceback"),
                    ("entry", "frame"),
                    ("frame", "code"),
                    ("code", "fullsource"),
                },
                "Unknown observation",
            )
            if node.attr == "fullsource":
                observed = selected
            event(node, node.attr)
            return node.attr
        require(
            isinstance(node, ast.Call)
            and name(node.func) == "str"
            and not node.keywords
            and apply(only(node.args), depth + 1) in {"value", "fullsource"},
            "Unknown conversion",
        )
        event(node, "str")
        return "text"

    event(item.optional_vars, "capture", current)
    state = "capture"
    for stmt in writes:
        require(isinstance(stmt, ast.Assign), "Nonlinear reader")
        state = apply(stmt.value)
        dest = only(stmt.targets)
        current = name(dest)
        event(dest, "assign", current)
    check = last.test
    require(
        isinstance(check, ast.Compare)
        and isinstance(only(check.ops), ast.In)
        and isinstance(check.left, ast.Constant)
        and type(check.left.value) is str
        and apply(only(check.comparators)) == "text",
        "Unverified assertion",
    )
    event(check, "contains")
    return dict(frames=stack, steps=events, source=observed)


def propose(pair, cuts, *, extra, revisions):
    """One local inventory per revision. Each withdrawal gets its own witness."""
    try:
        prism_effects.runner(pair, extra, revisions)
        require(not prism_events.layout(pair), "Ambiguous source layout")
        ctx = Context(pair)
        facts = {}
        indirect = {}
        for side, _ in SIDES:
            rev = getattr(ctx, side)
            sites, messages, indirect[side] = inventory(rev)
            facts[side] = dict(
                commit=revisions[side]["receipt"]["commit"]["sha"],
                sites=sites,
                messages=messages,
                readers=prism_effects.observation(rev.files)["readers"],
            )
    except DECLINE:
        return dict.fromkeys(cuts)
    result = {}
    for sid, row in sorted(cuts.items()):
        try:
            proof = dict(test=sid, claim=canonical_hash(row))
            for side, phase in SIDES:
                require(row[phase]["cut"] == "postponed", "Wrong cut")
                proof[side] = dict(
                    **deepcopy(facts[side]),
                    target=row[phase]["target"],
                    trace=trace(getattr(ctx, side), sid) if indirect[side] else None,
                )
            result[sid] = proof
        except DECLINE:
            result[sid] = None
    return result
