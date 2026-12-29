"""Forward evidence for two field obligations on verified Meridian paths."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_delivery, meridian_ownership, prism_effects, prism_events
from scripts.atlas_core import DECLINE, SIDES, Context, body, method, only, span


def registration(rev, sid, target):
    route = horizon_delivery.prefix(rev, sid, target)
    if not route.registered:
        return None
    init = method(route.owner, "__init__")
    [event] = [e for e in route.events if e["phase"] == "registration"]
    register = method(route.owner, event["symbol"].rsplit(".", 1)[1])
    [use] = [e for e in route.events if e["phase"] == "invocation"]
    [creation] = [e for e in route.events if e["phase"] == "allocation"]
    writes = {}
    sites = []
    for stmt in body(init):
        if isinstance(stmt, ast.Assign):
            dest = only(stmt.targets)
            if isinstance(stmt.value, ast.Dict) and not stmt.value.keys:
                require(
                    dest.attr not in writes and dest.value.id == init.args.args[0].arg,
                    "Unowned or repeated field",
                )
                writes[dest.attr] = span(dest)
    # Record syntax sites, not an assertion that every conditional loop executes.
    for stmt in body(register):
        stores = {
            n.value
            for n in ast.walk(stmt)
            if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store)
        }
        reads = [n for n in ast.walk(stmt) if isinstance(n, ast.Attribute) and n.attr in writes]
        for n in sorted(reads, key=span):
            require(
                isinstance(n.ctx, ast.Load) and isinstance(n.value, ast.Name), "Unsupported write"
            )
            sites.append(
                dict(
                    step=len(sites),
                    field=n.attr,
                    site=span(n),
                    name=n.value.id,
                    action="item store" if n in stores else "read",
                    write=writes[n.attr] if n.value.id == register.args.args[0].arg else None,
                )
            )
    return dict(
        owner=route.instance.symbol,
        allocation=[creation["symbol"], creation["site"]],
        call=use["site"],
        receiver=route.receiver,
        method=event["symbol"],
        initializer=[init.args.args[0].arg, span(init.args.args[0])],
        parameter=[register.args.args[0].arg, span(register.args.args[0])],
        sites=sites,
    )


def holders(files, inventory):
    """A field assigned by a base initializer can also live on a derived instance."""
    require(not inventory["blocked"] and not inventory["limit"], "Earlier veto")
    records = []
    events = [e for e in inventory["events"] if e["role"] == "separate field"]
    if not events:
        return records
    require(len(events) <= 32, "Field budget")
    roots = {p: ast.parse(files[p]) for p in sorted(files)}
    for event in events:
        path = event["path"]
        owner, field = event["name"].split(".")
        [cls] = [n for n in roots[path].body if isinstance(n, ast.ClassDef) and n.name == owner]
        init = method(cls, "__init__")
        [assign] = [s for s in body(init) if span(s.targets[0]) == event["site"]]
        dest = only(assign.targets)
        require(
            dest.value.id == init.args.args[0].arg and dest.attr == field, "Detached assignment"
        )
        conflicts = []
        for filename, tree in roots.items():
            for other in ast.walk(tree):
                if isinstance(other, ast.ClassDef):
                    for fn in other.body:
                        if (
                            isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                            and fn.name == field
                        ):
                            conflicts.append(
                                dict(
                                    owner=filename + "::" + other.name,
                                    site=span(fn),
                                    bases=[ast.unparse(b) for b in other.bases],
                                )
                            )
        records.append(
            dict(
                owner=path + "::" + owner,
                field=field,
                site=span(dest),
                receiver=dest.value.id,
                value=assign.value.id,
                parameter=span(init.args.args[0]),
                methods=sorted(conflicts, key=lambda m: (m["owner"], m["site"])),
            )
        )
    return records


def propose(pair, sid, row, *, extra, revisions):
    try:
        prism_effects.runner(pair, extra, revisions)
        require(not prism_events.layout(pair), "Ambiguous modules")
        ctx = Context(pair)
        receipt = dict(test=sid, claim=canonical_hash(row))
        for side, phase in SIDES:
            rev = getattr(ctx, side)
            claim = row[phase]
            target = claim["target"]
            inv = meridian_ownership.inspect(
                rev.files, sid, row["kind"], target.partition("::")[0], (), claim["steps"]
            )
            receipt[side] = dict(
                commit=revisions[side]["receipt"]["commit"]["sha"],
                holders=holders(rev.files, inv),
                registration=registration(rev, sid, target) if row["kind"] == "callable" else None,
            )
        return receipt
    except DECLINE:
        return None
