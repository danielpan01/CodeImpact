"""Independent checks from authenticated bytes. Never imports candidate inference."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import prism_cut_check, prism_guard, prism_reach_check
from scripts.atlas_core import SIDES, Context, check_sites, span
from scripts.lifecycle_inventory import alternatives


def _literal_call(rev, sid, record):
    """Unpack a single finite list or tuple without the inference binder."""
    from scripts import horizon_lookup

    target = record["target"]
    path, _, key = target.partition("::")
    test = rev.node(sid)
    fn = rev.node(target)
    require(
        isinstance(fn, ast.FunctionDef) and not fn.decorator_list and not fn.args.kwonlyargs,
        "Lookup owner",
    )
    [first, *_] = [
        n for n in test.body if not isinstance(n, ast.Expr) or not isinstance(n.value, ast.Constant)
    ]
    require(
        isinstance(first, ast.Expr)
        and ast.unparse(first.value.func) in {"self.assertTrue", "self.assertFalse"},
        "Assertion order",
    )
    [inner] = first.value.args
    require(
        isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name) and inner.func.id == key,
        "Lookup demand",
    )
    args = prism_guard.strings(inner)
    slots = [a.arg for a in [*fn.args.posonlyargs, *fn.args.args]]
    require(len(set(slots)) == len(slots) == len(args), "Unverified positional binding")
    [condition, *_] = [
        n for n in fn.body if not isinstance(n, ast.Expr) or not isinstance(n.value, ast.Constant)
    ]
    require(
        isinstance(condition, ast.If) and isinstance(condition.test, ast.Compare),
        "Earlier statement",
    )
    [operand] = condition.test.comparators
    lhs = condition.test.left
    [item] = lhs.args
    require(
        ast.unparse(lhs.func) == "len" and isinstance(item, ast.Name) and item.id in slots,
        "Wrong length argument",
    )
    [unit, relay, owner] = [
        n for n in rev.tree(sid.split("::")[0]).body if not isinstance(n, ast.Expr)
    ]
    require(
        ast.unparse(unit) == "from unittest import TestCase"
        and ast.unparse(relay) == "from " + path[:-3] + " import *"
        and test in owner.body,
        "Lookup import",
    )
    [wild] = [
        n for n in rev.tree(path).body if isinstance(n, ast.ImportFrom) and n.names[0].name == "*"
    ]
    qualifier = isinstance(operand, ast.Attribute)
    require(not qualifier or ast.unparse(operand.value) == wild.module, "Wrong qualifier")
    symbol = operand.attr if qualifier else operand.id
    source = wild.module + ".py"
    [decl] = [
        n
        for n in rev.tree(source).body
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == symbol
    ]
    require(
        type(decl.value.value) is int and record["expression"] == span(operand),
        "Unexpected operand",
    )
    nodes = [test, relay, wild, decl, inner, lhs, operand]
    require(
        [e["site"] for e in record["steps"]] == list(map(span, nodes))
        and [e["phase"] for e in record["steps"]]
        == ["test", "import", "binding", "binding", "invocation", "argument", "operation"],
        "Changed assertion trace",
    )
    # Old grammar still owns the surrounding namespace/activation restrictions.
    horizon_lookup.providers(rev, path)
    horizon_lookup.consumer(rev, sid, target)
    return args, qualifier, symbol


def _receiver(rev, sid, record):
    target = record["target"]
    path, _, method = target.partition("::")
    expected = path + "::" + method.partition(".")[0]
    alloc = [x for x in record["steps"] if x["phase"] == "allocation"]
    [point] = alloc
    entry = point["symbol"].partition("::")[0]
    [node] = [
        n for n in ast.walk(rev.tree(entry)) if isinstance(n, ast.Call) and span(n) == point["site"]
    ]
    contexts = prism_guard._reconstruct(rev.files, entry, all_modules=True)
    fn = node.func
    if isinstance(fn, ast.Name):
        owner = contexts[entry][fn.id]
    else:
        require(
            isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name),
            "Unknown receiver expression",
        )
        pkg = contexts[entry][fn.value.id]
        require(pkg.endswith("::<module>"), "Non-module provider")
        owner = contexts[pkg.split("::")[0]][fn.attr]
    require(
        owner == expected and isinstance(rev.node(expected), ast.ClassDef), "Invalid constructor"
    )
    require(
        any(x["phase"] == "constructor" and x["symbol"] == expected for x in record["steps"]),
        "Different class",
    )
    return dict(receiver=owner, entry=entry, allocation=span(node))


def _cut(rev, sid, record):
    for p in {sid.split("::")[0], record["target"].split("::")[0]}:
        for cls in ast.walk(rev.tree(p)):
            if isinstance(cls, ast.ClassDef):
                for n in ast.walk(cls):
                    spelling = (
                        getattr(
                            n, "id", getattr(n, "arg", getattr(n, "attr", getattr(n, "name", "")))
                        )
                        or ""
                    )
                    if isinstance(n, ast.alias):
                        spelling = n.asname or n.name.partition(".")[0]
                    require(
                        not (spelling[:2] == "__" and spelling[-2:] != "__"),
                        "Private key not normalized by predecessor",
                    )
    return prism_guard.observation(rev.files)


def _terminal(ctx, old, row):
    symbol = row["before"]["target"]
    [change] = [c for c in old.changes if c["symbol"] == symbol]
    require(
        row["after"]["target"] == symbol and change["status"] == "modified", "Detached operation"
    )
    for key, side in SIDES:
        node = getattr(ctx, key).node(symbol)
        require(
            change[side]
            == dict(
                line=min(n.lineno for n in [node, *node.decorator_list]), end_line=node.end_lineno
            ),
            "Changed source range",
        )


def examine(pair, old, tests, atlas, h, result, *, extra, revisions, cold):
    from scripts import horizon_annotations, horizon_callable, horizon_cut, horizon_driver

    new = result["decisions"]
    require(
        set(result["unsupported"]) <= set(tests) - new.keys()
        and all(
            type(reason) is str and 0 < len(reason) <= 256
            for reason in result["unsupported"].values()
        ),
        "Invalid diagnostic",
    )
    veto = result["vetoes"]
    prior = h["decisions"]
    ctx = Context(pair)
    evidence = result["safety"]
    safe = {sid for sid, row in prior.items() if row["action"] != "restore" and sid not in veto}
    require(set(evidence) == safe and not safe.intersection(new), "Unaccounted safety evidence")
    captured = False
    for sid in sorted((h["audits"].keys() - prior.keys()) - veto.keys()):
        if cold or not captured:
            captured = prism_guard.runner(pair, extra, revisions)
        from scripts import review_atlas

        for side in review_atlas.inspect_pair(
            pair, sid, atlas["decisions"][sid]["before"]["target"]
        ).values():
            require(not side["collisions"], "Collision with implicit parent write")
    for sid in sorted(safe):
        row = prior[sid]
        if cold:
            ctx = Context(pair)
        ctx.begin()
        _terminal(ctx, old, row)
        target = row["before"]["target"]
        if row["action"] == "remove" or row["kind"] == "driver":
            if cold or not captured:
                captured = prism_guard.runner(pair, extra, revisions)
        if row["kind"] == "lookup":
            check_sites(ctx, sid, row)
            base, one, a = _literal_call(ctx.base, sid, row["before"])
            head, two, b = _literal_call(ctx.head, sid, row["after"])
            require(a == b and one != two and row["assumptions"] == [], "Different threshold")
            expected = dict(base=dict(supplied=base), head=dict(supplied=head))
        elif row["kind"] == "callable":
            expected = {k: _receiver(getattr(ctx, k), sid, row[side]) for k, side in SIDES}
            horizon_callable.validate(ctx, sid, target, row)
        elif row["action"] == "remove":
            expected = {k: _cut(getattr(ctx, k), sid, row[side]) for k, side in SIDES}
            if row["before"]["cut"] == "postponed":
                horizon_annotations.validate(ctx, sid, target, row)
            else:
                horizon_cut.verify(pair, sid, target, row)
        else:
            require(row["kind"] == "driver", "Unknown predecessor evidence")
            horizon_driver.verify(pair, sid, target, row, extra=extra, revisions=revisions)
            expected = {}
        require(
            canonical_hash(evidence[sid]) == canonical_hash(expected),
            "Detached predecessor obligation",
        )
    reach = prism_reach_check if cold else prism_reach_check.Audit()
    removed = set()
    forbidden = (
        set(old.veto)
        | set(atlas["invalid"])
        | set(prior)
        | set(h["audits"])
        | set(atlas["decisions"])
    )
    for sid, row in sorted(new.items()):
        require(sid in tests and sid not in forbidden, "Protected predecessor")
        ctx.begin()
        _terminal(ctx, old, row)
        if row["action"] == "remove" or row["kind"] in {"script", "console"}:
            if cold or not captured:
                captured = prism_guard.runner(pair, extra, revisions)
        if row["action"] == "remove":
            require(
                sid in h["orders"]["combined"]
                and sid in old.order
                and sid not in old.proof
                and old.witnesses[sid]["path_revision"] == "both"
                and old.evidence[sid] in {"resolved", "conservative"},
                "Protected withdrawal",
            )
            graph = alternatives(dict(edges=old.edges, changes=old.changes), [sid])[sid]
            require(
                all(not s.pop("incomplete") for s in graph.values())
                and graph == result["graphs"][sid],
                "Independent graph mismatch",
            )
            prism_cut_check.verify(pair, old, sid, row, extra=extra, revisions=revisions)
            removed.add(sid)
        else:
            require(
                sid not in h["orders"]["combined"] and sid not in old.order, "Duplicate positive"
            )
            reach.verify(pair, old, sid, row, extra=extra, revisions=revisions)
    require(set(result["graphs"]) == removed, "Incomplete graph ledger")
    arms = {
        "safe",
        "prefix",
        "session",
        "table",
        "script",
        "console",
        "closed-call",
        "reach",
        "cuts",
        "source",
        "combined",
    }
    require(
        set(result["orders"]) == arms == set(result["categories"]), "Unknown or missing projection"
    )
    stamp = {}
    if evidence or new or h["audits"]:
        for key in ("base", "head"):
            meta = extra.get(key) if isinstance(extra, dict) else None
            receipt = revisions.get(key) if isinstance(revisions, dict) else None
            stamp[key] = canonical_hash([key, getattr(pair, key).files, meta, receipt])
    require(stamp == result["identities"], "Revision identity mismatch")
    for sid, v in veto.items():
        require(
            sid in tests and v["reason"] and v.keys() == {"action", "reason"}, "Invalid safety veto"
        )
        if v["action"] == "decline":
            require(
                sid in prior and prior[sid]["action"] == "add" and sid not in old.order,
                "Cannot decline an inherited selection",
            )
        elif v["action"] == "restore":
            require(
                sid in h["audits"] or prior[sid]["action"] == "remove", "No exclusion to restore"
            )
        else:
            require(
                v["action"] == "retain" and sid not in new and sid not in prior, "Invalid blocker"
            )
    for arm, order in result["orders"].items():
        before = "source" if arm == "source" else "combined"
        applicable = {
            s
            for s, r in new.items()
            if arm in {r["kind"], "combined"}
            or (arm == "source" and r["assumptions"] == [])
            or (arm == "cuts" and s in removed)
            or (arm == "reach" and s not in removed)
        }
        withdrawn = removed & applicable
        additions = sorted(applicable - removed)
        restored = {s for s, v in veto.items() if v["action"] == "restore"}
        declined = {s for s, v in veto.items() if v["action"] == "decline"}
        retained = [s for s in h["orders"][before] if s not in withdrawn | declined | restored]
        require(
            set(order) == set(retained) | restored | set(additions)
            and order[len(retained) + len(restored) :] == additions,
            "Invalid ablation or survivor order",
        )
        require(
            all(result["categories"][arm][s] == new[s]["kind"] for s in additions)
            and all(result["categories"][arm][s] == old.evidence[s] for s in restored),
            "Inconsistent evidence type",
        )
        require(
            [s for s in order if s in retained] == retained
            and len(set(order)) == len(order)
            and set(order) <= set(tests)
            and set(order) == result["categories"][arm].keys(),
            "Reordered or duplicate evidence",
        )
        require(
            all(result["categories"][arm][s] == h["categories"][before][s] for s in retained),
            "Inherited evidence changed",
        )
    for sid, v in veto.items():
        if v["action"] == "restore":
            require(
                sid in old.order
                and sid in result["orders"]["combined"]
                and sid not in h["orders"]["combined"],
                "Invalid restoration",
            )
    require(
        set(result["orders"]["combined"])
        == (
            set(h["orders"]["combined"])
            - removed
            - {s for s, v in veto.items() if v["action"] == "decline"}
        )
        | {s for s, v in veto.items() if v["action"] == "restore"}
        | (set(new) - removed),
        "Invalid combined membership",
    )
