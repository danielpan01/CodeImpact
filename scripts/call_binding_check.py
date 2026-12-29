"""Verify each selected call against fresh syntax using inert signature slots."""

import ast
import inspect

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_callable, horizon_cut, prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, body, only, span


def _local(test, call, expr):
    if not isinstance(expr, ast.Name):
        return expr
    # Only the authenticated straight-line setup can supply an expansion.
    [value] = [
        stmt.value
        for stmt in test.body
        if isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], ast.Name)
        and stmt.targets[0].id == expr.id
        and (stmt.end_lineno, stmt.end_col_offset) <= (call.lineno, call.col_offset)
    ]
    return value


def _tokens(test, call, receiver):
    require(len(call.args) + len(call.keywords) <= 32, "Too many argument expressions")
    if receiver:
        require(isinstance(call.func.value, ast.Name), "Unknown instance")
        yield "receiver", None, call.func, call.func.value
    for arg in call.args:
        if not isinstance(arg, ast.Starred):
            yield "positional", None, arg, arg
            continue
        seq = _local(test, call, arg.value)
        require(type(seq) in (ast.List, ast.Tuple), "Nonliteral sequence")
        for item in seq.elts:
            yield "star", None, arg, item
    labels = [kw.arg for kw in call.keywords if kw.arg is not None]
    require(len(labels) == len(set(labels)), "Invalid repeated label")
    for kw in call.keywords:
        if kw.arg is not None:
            yield "keyword", kw.arg, kw, kw.value
            continue
        obj = _local(test, call, kw.value)
        require(isinstance(obj, ast.Dict), "Nonliteral expansion")
        keys = [k.value for k in obj.keys if isinstance(k, ast.Constant) and type(k.value) is str]
        require(len(set(keys)) == len(obj.keys), "Indeterminate keys")
        for key, item in zip(keys, obj.values, strict=True):
            yield "mapping", key, kw, item


def reconstruct(fn, call, test, *, receiver=False):
    """Bind indices only. No function, default expression or argument is executed."""
    a = fn.args
    require(
        not (a.posonlyargs or a.vararg or a.kwarg) and len(a.args) + len(a.kwonlyargs) <= 32,
        "Unsupported signature",
    )
    p = inspect.Parameter
    params = {}
    declarations = {}
    for group, values, kind in (
        (a.args, a.defaults, p.POSITIONAL_OR_KEYWORD),
        (a.kwonlyargs, a.kw_defaults, p.KEYWORD_ONLY),
    ):
        for slot, default in zip(group, [None] * (len(group) - len(values)) + values, strict=True):
            require(
                slot.arg not in params and (not receiver or not slot.arg.startswith("__")),
                "Ambiguous parameter",
            )
            if default is not None and not isinstance(default, ast.Constant):
                require(
                    ast.unparse(default) in (("()", "Scope") if receiver else ("()",)),
                    "Unsupported default expression",
                )
            params[slot.arg] = p(slot.arg, kind, default=p.empty if default is None else default)
            declarations[slot.arg] = span(slot)
    signature = inspect.Signature(params.values())
    inputs = []
    sources = []
    keywords = []
    positional = []
    for kind, label, site, expr in _tokens(test, call, receiver):
        require(
            len(inputs) < 32
            and all(
                type(n)
                in (ast.Load, ast.Constant, ast.Name, ast.Attribute, ast.List, ast.Tuple, ast.Dict)
                for n in ast.walk(expr)
            ),
            "Unsupported argument",
        )
        if label is not None:
            keywords.append((label, len(inputs)))
        else:
            positional.append(len(inputs))
        sources.append(expr)
        inputs.append(dict(kind=kind, label=label, site=span(site), origin=span(expr)))
    record = dict(
        call=span(call),
        declaration=span(fn),
        parameters=declarations,
        inputs=inputs,
        bindings={},
        rejection=None,
    )

    def fail(reason, key, index=None):
        record["rejection"] = dict(
            reason=reason,
            name=key,
            index=index,
            site=inputs[index]["site"] if index is not None else span(call),
        )
        return record, {}

    # Duplicate keys stop the merge before signature processing. inspect reports
    # excess positional inputs early, so check keyword prefixes at capacity first.
    seen = set()
    for label, index in keywords:
        if label in seen:
            return fail("duplicate expansion", label, index)
        seen.add(label)
    capacity = len(a.args)
    named = {}
    for label, index in keywords:
        named[label] = index
        try:
            signature.bind_partial(*positional[:capacity], **named)
        except TypeError:
            return fail(
                "multiple values" if label in params else "unexpected keyword", label, index
            )
    if len(positional) > capacity:
        return fail("excess positional", None, positional[capacity])
    try:
        bound = signature.bind(*positional, **named)
    except TypeError:
        assigned = signature.bind_partial(*positional, **named).arguments
        missing = next(
            k for k, v in signature.parameters.items() if v.default is p.empty and k not in assigned
        )
        return fail("missing parameter", missing)
    bound.apply_defaults()
    for key, index in bound.arguments.items():
        if isinstance(index, ast.AST):
            sources.append(index)
            inputs.append(dict(kind="default", label=key, site=span(index), origin=span(index)))
            index = len(sources) - 1
        record["bindings"][key] = index
    return record, {k: sources[i] for k, i in record["bindings"].items()}


def _scope(rev, symbol, fn, value, steps):
    """Only a declaration default referring to the proven constructor qualifies."""
    if (
        not isinstance(value, ast.Name)
        or value.id != "Scope"
        or value not in fn.args.defaults + fn.args.kw_defaults
    ):
        return False
    owner = symbol.rpartition(".")[0]
    path = owner.partition("::")[0]
    cls = rev.node(owner)
    [imp] = [
        s
        for s in rev.tree(path).body
        if isinstance(s, ast.ImportFrom)
        and any(a.name == "Scope" and (a.asname or a.name) == "Scope" for a in s.names)
    ]
    source = path.rpartition("/")[0] + "/" + imp.module + ".py::Scope.__init__"
    return (
        imp.level == 1
        and imp.lineno < cls.lineno
        and not any(getattr(s, "name", None) == "Scope" and s.lineno < fn.lineno for s in cls.body)
        and any(
            s["phase"] == "constructor"
            and s["symbol"] == source
            and s["site"] == span(rev.node(source))
            for s in steps
        )
    )


def _calls(rev, sid, claim, cut):
    test = rev.node(sid)
    steps = claim["steps"]

    def at(site):
        return only(n for n in ast.walk(test) if isinstance(n, ast.Call) and span(n) == site)

    if cut:
        symbol = claim["provider"]
        fn = rev.node(symbol)
        call = at(only(s["site"] for s in steps if s["phase"] == "argument"))
        record, values = reconstruct(fn, call, test)
        if record["rejection"]:
            require(claim["cut"] == "binding", "Unentered guard")
        else:
            require(claim["cut"] == "guard", "No binding error")
            guard = body(fn)[0].test
            key = guard.left.id
            arg = _local(test, call, values[key])
            require(
                isinstance(arg, ast.Constant)
                and type(arg.value) is str
                and isinstance(only(guard.ops), ast.NotIn)
                and arg.value not in [n.value for n in only(guard.comparators).elts],
                "Unconfirmed guard input",
            )
            record["guard"] = dict(parameter=key, site=span(guard))
        return {symbol: record}, None

    end = next(i for i, s in enumerate(steps) if s["phase"] == "receiver")
    [symbol] = [s["symbol"] for s in steps[:end] if s["phase"] == "registration"]
    [site] = [s["site"] for s in steps[:end] if s["phase"] == "invocation"]
    pairs = [(symbol, site)]
    if any(s["phase"] == "yield" for s in steps):
        pairs.append(
            (
                only(s["symbol"] for s in steps if s["phase"] == "yield"),
                only(s["site"] for s in steps if s["phase"] == "prerequisite"),
            )
        )
    calls = {}
    issue = None
    for symbol, site in pairs:
        fn = rev.node(symbol)
        call = at(site)
        require(
            symbol not in calls
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == fn.name,
            "Detached method",
        )
        record, values = reconstruct(fn, call, test, receiver=True)
        require(not record["rejection"], "Rejected prerequisite")
        if not _scope(rev, symbol, fn, values["scope"], steps):
            issue = "unverified scope provider"
        calls[symbol] = record
    return calls, issue


def audit(pair, sid, row, proof, *, cut, extra, revisions):
    prism_guard.runner(pair, extra, revisions)
    target = row["before"]["target"]
    if cut:
        horizon_cut.verify(pair, sid, target, row)
    else:
        horizon_callable.validate(Context(pair), sid, target, row)
    ctx = Context(pair)
    expected = dict(test=sid, claim=canonical_hash(row))
    reason = None
    for side, phase in SIDES:
        rev = getattr(ctx, side)
        require(
            len({prism_guard._module(p) for p in rev.files}) == len(rev.files), "Ambiguous layout"
        )
        calls, issue = _calls(rev, sid, row[phase], cut)
        expected[side] = dict(commit=revisions[side]["receipt"]["commit"]["sha"], calls=calls)
        reason = reason or issue
    require(canonical_hash(proof) == canonical_hash(expected), "Missing or altered call evidence")
    return reason


def project(pair, old, prior, additions, cuts, receipts, *, extra, revisions):
    """The verified parent supplies the obligations. A receipt cannot introduce one."""
    order = list(prior["order"])
    kinds = prior["categories"].copy()
    require(
        len(order) == len(kinds)
        and set(order) == set(kinds)
        and additions.keys() <= {s for s in order if kinds[s] == "callable"}
        and not additions.keys() & set(old.order)
        and cuts.keys() <= set(old.order) - set(order),
        "Unrelated call claims",
    )
    checks = {}
    for sid, row in sorted((additions | cuts).items()):
        try:
            reason = audit(
                pair, sid, row, receipts.get(sid), cut=sid in cuts, extra=extra, revisions=revisions
            )
        except DECLINE as exc:
            reason = "unsupported: " + str(exc)
        action = "keep"
        if reason and sid in cuts:
            earlier = set(old.order[: old.order.index(sid)])
            order.insert(max((i + 1 for i, s in enumerate(order) if s in earlier), default=0), sid)
            kinds[sid] = old.evidence[sid]
            action = "restore"
        elif reason:
            order.remove(sid)
            del kinds[sid]
            action = "withhold"
        checks[sid] = dict(action=action, reason=reason or "verified")
    return dict(order=order, categories=kinds, checks=checks)
