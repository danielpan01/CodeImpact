"""Reconstruct field owners from fresh source and authenticated revision identities."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_annotations, horizon_callable, meridian_recheck, prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, span


def _receiver(fn):
    # Only a plain instance method receives the object in its first positional slot.
    require(not fn.decorator_list and not fn.args.posonlyargs and fn.args.args, "Unknown receiver")
    first = fn.args.args[0]
    return [first.arg, span(first)]


def registration(files, sid, claim):
    """Walk backwards from each field use to the write on the same allocation."""
    steps = claim["steps"]
    registrations = [s for s in steps if s["phase"] == "registration"]
    if not registrations:
        return None
    [register] = registrations
    [creation] = [s for s in steps if s["phase"] == "allocation"]
    [call] = [
        s
        for s in steps[: next(i for i, s in enumerate(steps) if s["phase"] == "receiver")]
        if s["phase"] == "invocation"
    ]
    path, _, qualified = register["symbol"].partition("::")
    owner, member = qualified.split(".")
    [cls] = [
        c for c in ast.parse(files[path]).body if isinstance(c, ast.ClassDef) and c.name == owner
    ]
    [reg] = [f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == member]
    [init] = [f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == "__init__"]
    require(
        not cls.decorator_list
        and not cls.keywords
        and span(reg) == register["site"]
        and claim["target"].startswith(path + "::" + owner + "."),
        "Detached owner",
    )
    caller = ast.parse(files[sid.partition("::")[0]])
    [expr] = [n for n in ast.walk(caller) if isinstance(n, ast.Call) and span(n) == call["site"]]
    require(
        call["symbol"] == sid
        and isinstance(expr.func, ast.Attribute)
        and expr.func.attr == member
        and isinstance(expr.func.value, ast.Name),
        "Detached registration",
    )
    first = _receiver(reg)
    origin = _receiver(init)
    # The inherited proof authenticates the two empty maps and the registration grammar.
    # A subscript assignment mutates a map. It does not replace the field on its holder.
    parents = {child: n for n in ast.walk(reg) for child in ast.iter_child_nodes(n)}
    fields = {"providers", "aliases"}
    reads = [n for n in parents if isinstance(n, ast.Attribute) and n.attr in fields]
    require({a.attr for a in reads} == fields and len(reads) <= 32, "Incomplete registration")
    sites = []
    for n in sorted(reads, key=span):
        require(
            isinstance(n.value, ast.Name) and isinstance(n.ctx, ast.Load), "Unproven field owner"
        )
        [assignment] = [
            s
            for s in reversed(init.body)
            if isinstance(s, ast.Assign)
            and len(s.targets) == 1
            and isinstance(s.targets[0], ast.Attribute)
            and s.targets[0].attr == n.attr
        ]
        lhs = assignment.targets[0]
        require(
            isinstance(lhs.value, ast.Name)
            and lhs.value.id == origin[0]
            and isinstance(assignment.value, ast.Dict)
            and not assignment.value.keys,
            "No fresh map",
        )
        parent = parents[n]
        store = (
            isinstance(parent, ast.Subscript)
            and parent.value is n
            and isinstance(parent.ctx, ast.Store)
        )
        sites.append(
            dict(
                step=len(sites),
                field=n.attr,
                site=span(n),
                name=n.value.id,
                action="item store" if store else "read",
                write=span(lhs) if n.value.id == first[0] else None,
            )
        )
    return dict(
        owner=path + "::" + owner,
        allocation=[creation["symbol"], creation["site"]],
        call=span(expr),
        receiver=expr.func.value.id,
        method=register["symbol"],
        initializer=origin,
        parameter=first,
        sites=sites,
    )


def holders(files, inventory):
    """Re-locate each target by span and check potential method owners separately."""
    require(not inventory["blocked"] and not inventory["limit"], "Blocked inventory")
    evidence = []
    issues = []
    if not any(e["role"] == "separate field" for e in inventory["events"]):
        return evidence, issues
    trees = {p: ast.parse(text) for p, text in files.items()}
    for item in inventory["events"]:
        if item["role"] != "separate field":
            continue
        require(len(evidence) < 32, "Field budget")
        path = item["path"]
        [(cls, fn, stmt)] = [
            (c, f, s)
            for c in trees[path].body
            if isinstance(c, ast.ClassDef)
            for f in c.body
            if isinstance(f, ast.FunctionDef) and f.name == "__init__"
            for s in f.body
            if isinstance(s, ast.Assign)
            and len(s.targets) == 1
            and span(s.targets[0]) == item["site"]
        ]
        receiver, param = _receiver(fn)
        dest = stmt.targets[0]
        require(
            isinstance(dest, ast.Attribute)
            and isinstance(dest.value, ast.Name)
            and dest.value.id == receiver
            and isinstance(stmt.value, ast.Name)
            and stmt.value.id in {p.arg for p in fn.args.args[1:]}
            and item["name"] == cls.name + "." + dest.attr,
            "Unowned copy",
        )
        require(
            sum(
                isinstance(n, ast.Attribute)
                and n.attr == dest.attr
                and isinstance(n.ctx, ast.Store)
                for n in ast.walk(fn)
            )
            == 1,
            "Repeated initializer write",
        )
        methods = []
        for p, tree in trees.items():
            for node in ast.walk(tree):
                if not isinstance(node, ast.ClassDef):
                    continue
                for f in node.body:
                    if (
                        isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and f.name == dest.attr
                    ):
                        # Only independent plain roots prove separation. Even single
                        # inheritance can install this field on the method's receiver.
                        if (
                            node is cls
                            or node not in tree.body
                            or node.keywords
                            or node.decorator_list
                            or node.bases
                            and not (
                                len(node.bases) == 1
                                and isinstance(node.bases[0], ast.Name)
                                and node.bases[0].id == "object"
                            )
                        ):
                            issues.append("method owner may inherit field")
                        methods.append(
                            dict(
                                owner=p + "::" + node.name,
                                site=span(f),
                                bases=list(map(ast.unparse, node.bases)),
                            )
                        )
        methods.sort(key=lambda m: (m["owner"], m["site"]))
        evidence.append(
            dict(
                owner=path + "::" + cls.name,
                field=dest.attr,
                site=span(dest),
                receiver=receiver,
                value=stmt.value.id,
                parameter=param,
                methods=methods,
            )
        )
    return evidence, issues


def audit(pair, sid, row, proof, *, cut, extra, revisions):
    prism_guard.runner(pair, extra, revisions)
    ctx = Context(pair)
    target = row["before"]["target"]
    if cut:
        horizon_annotations.validate(ctx, sid, target, row)
    else:
        horizon_callable.validate(ctx, sid, target, row)
    expected = dict(test=sid, claim=canonical_hash(row))
    reasons = []
    for key, phase in SIDES:
        files = getattr(pair, key).files
        require(len({prism_guard._module(p) for p in files}) == len(files), "Ambiguous modules")
        inv = meridian_recheck.inspect(
            files, sid, row["kind"], target.partition("::")[0], (), row[phase]["steps"]
        )
        copies, issues = holders(files, inv)
        reg = None if cut else registration(files, sid, row[phase])
        if reg and any(s["write"] is None for s in reg["sites"]):
            reasons.append("different registration receiver")
        reasons.extend(issues)
        expected[key] = dict(
            commit=revisions[key]["receipt"]["commit"]["sha"], holders=copies, registration=reg
        )
    require(canonical_hash(proof) == canonical_hash(expected), "Missing or altered field evidence")
    return reasons[0] if reasons else None


def project(pair, old, prior, additions, cuts, receipts, *, extra, revisions):
    """Only remove an unsupported addition or restore an unsupported cut."""
    order = list(prior["order"])
    kinds = prior["categories"].copy()
    require(
        len(order) == len(kinds)
        and set(order) == set(kinds)
        and additions.keys() <= {s for s in order if kinds[s] == "callable"}
        and not additions.keys() & set(old.order)
        and cuts.keys() <= set(old.order) - set(order),
        "Unrelated field claims",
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
