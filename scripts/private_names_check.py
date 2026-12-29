"""Reconstruct source names and call sites independently of private_names."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_callable, horizon_cut, prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, span


def _key(owner, name):
    require(name.isidentifier() and len(name) <= 255, "Invalid identifier")
    if name[:2] != "__" or name[-2:] == "__":
        return name
    start = next((i for i, c in enumerate(owner) if c != "_"), len(owner))
    if start == len(owner):
        return name
    result = "_" + owner[start:] + name
    require(len(result) <= 255, "Implementation-dependent private identifier")
    return result


def _call(tree, where):
    [call] = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and span(n) == where]
    return call


def _factories(files, sid, claim):
    """Locate each receiving method from its declaration, back to the caller."""
    path, _, qual = claim["target"].partition("::")
    cls, outer, *_ = qual.split(".")
    [owner] = [
        n for n in ast.parse(files[path]).body if isinstance(n, ast.ClassDef) and n.name == cls
    ]
    steps = claim["steps"]
    indices = [i for i, s in enumerate(steps) if s["phase"] == "argument"]
    require(
        0 < len(indices) <= 4 and steps[indices[-1]]["symbol"] == path + "::" + cls + "." + outer,
        "Missing factory path",
    )
    calls = []
    issues = []
    for i in indices:
        step = steps[i]
        [fn] = [n for n in owner.body if isinstance(n, ast.FunctionDef) and span(n) == step["site"]]
        require(step["symbol"] == path + "::" + cls + "." + fn.name, "Wrong method owner")
        caller = steps[i - 1]
        require(
            caller["phase"] == ("invocation" if calls else "receiver")
            and caller["symbol"] == (calls[-1]["owner"] if calls else sid),
            "Unlinked call",
        )
        call = _call(ast.parse(files[caller["symbol"].partition("::")[0]]), caller["site"])
        require(
            fn.name == (call.func.attr if isinstance(call.func, ast.Attribute) else "__call__"),
            "Different factory",
        )
        args = fn.args
        params = []
        for group in (args.posonlyargs, args.args, args.kwonlyargs, [args.vararg, args.kwarg]):
            for p in group:
                if p:
                    params.append([p.arg, _key(cls, p.arg), span(p)])
        require(len(params) <= 64, "Signature budget")
        keys = [p[1] for p in params]
        if len(set(keys)) != len(keys):
            issues.append("duplicate parameter after mangling")
        changed = {spelling: key for spelling, key, _ in params if spelling != key}
        # Keyword labels at the call site do not acquire the callee's class prefix.
        # A changed label also cannot safely be assumed to land in **kwargs.
        if changed:
            require(
                not any(isinstance(a, ast.Starred) for a in call.args)
                and all(k.arg is not None for k in call.keywords),
                "Expanded private call",
            )
            labels = {k.arg for k in call.keywords}
            if labels.intersection(changed) or labels.intersection(changed.values()):
                issues.append("private keyword mismatch")
        calls.append(
            dict(
                step=len(calls),
                owner=step["symbol"],
                declaration=span(fn),
                call=span(call),
                parameters=params,
                keywords=[[k.arg, span(k)] for k in call.keywords],
                positional=list(map(span, call.args)),
            )
        )
    return calls, issues


def _locals(files, sid, claim):
    """For each local read, independently search earlier writes by runtime key."""
    filename, _, qual = sid.partition("::")
    owner, name = qual.split(".")
    [cls] = [
        c
        for c in ast.parse(files[filename]).body
        if isinstance(c, ast.ClassDef) and c.name == owner
    ]
    [fn] = [f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == name]
    [site] = [s["site"] for s in claim["steps"] if s["phase"] == "argument"]
    call = _call(fn, site)
    [end] = [i for i, n in enumerate(fn.body) if call in ast.walk(n)]
    require(end <= 64, "Local prefix budget")
    writes = []
    for i, stmt in enumerate(fn.body[:end]):
        if (
            i == 0
            and isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and isinstance(stmt.value.value, str)
        ):
            continue
        require(
            isinstance(stmt, ast.Assign)
            and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name),
            "Unknown local write",
        )
        writes.append(stmt.targets[0])
    reads = [a for a in call.args if isinstance(a, ast.Name)]
    reads.extend(k.value for k in call.keywords if isinstance(k.value, ast.Name))
    issues = []
    events = []
    require(isinstance(call.func, ast.Name), "Unknown dispatcher")
    for i, node in enumerate([*writes, call.func, *reads]):
        key = _key(cls.name, node.id)
        prior = next((w for w in reversed(writes[:i]) if _key(cls.name, w.id) == key), None)
        action = "write"
        if i == len(writes):
            action = "callee"
            if prior or key != node.id:
                issues.append("private dispatcher shadow")
        elif i > len(writes):
            action = "read"
            require(prior is not None, "Unbound argument")
            if prior.id != node.id:
                issues.append("private local overwritten")
        events.append(
            dict(
                step=i,
                owner=sid,
                action=action,
                site=span(node),
                spelling=node.id,
                key=key,
                previous=span(prior) if prior else None,
            )
        )
    return dict(call=span(call), events=events), issues


def audit(pair, sid, row, receipt, *, cut, revisions, extra):
    prism_guard.runner(pair, extra, revisions)
    target = row["before"]["target"]
    if cut:
        horizon_cut.verify(pair, sid, target, row)
    else:
        horizon_callable.validate(Context(pair), sid, target, row)
    expected = dict(test=sid, claim=canonical_hash(row))
    problems = []
    for side, phase in SIDES:
        files = getattr(pair, side).files
        require(len({prism_guard._module(p) for p in files}) == len(files), "Ambiguous layout")
        facts, issues = (_locals if cut else _factories)(files, sid, row[phase])
        expected[side] = dict(commit=revisions[side]["receipt"]["commit"]["sha"], facts=facts)
        problems.extend(issues)
    require(
        canonical_hash(expected) == canonical_hash(receipt), "Missing or inconsistent name events"
    )
    return problems[0] if problems else None


def project(pair, old, prior, additions, cuts, receipts, *, revisions, extra):
    """Veto only. The parent already owns the graph, baseline order and other safety checks."""
    order = list(prior["order"])
    kinds = prior["categories"].copy()
    require(
        set(order) == set(kinds)
        and len(order) == len(kinds)
        and additions.keys() == {s for s in order if kinds[s] == "callable"}
        and not additions.keys() & set(old.order)
        and cuts.keys() <= set(old.order) - set(order),
        "Wrong selection boundary",
    )
    checks = {}
    for sid, row in sorted((additions | cuts).items()):
        cut = sid in cuts
        try:
            reason = audit(
                pair, sid, row, receipts.get(sid), cut=cut, revisions=revisions, extra=extra
            )
        except DECLINE as exc:
            reason = "unsupported: " + str(exc)
        action = "keep"
        if reason and cut:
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
