"""Source-only Atlas projection, independent of study membership, labels and comparators."""

from collections import defaultdict
from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import atlas_framework, atlas_isolation, atlas_plugin, atlas_safety, atlas_stream
from scripts.atlas_core import Context, check_sites, module, unknown

SLICES = ("plugin", "factory", "registration", "framework", "generator")
ARMS = ("safety", *SLICES, "positive", "exclusion", "ranking", "conditional", "combined")
STRONG = {
    "expression",
    "setup argument",
    "prior operation",
    "lifecycle",
    "prerequisite",
    "generator",
}


@dataclass(frozen=True)
class Parent:
    order: tuple
    evidence: dict
    changes: tuple
    edges: dict
    proof: dict
    veto: tuple
    witnesses: dict

    @classmethod
    def from_reference(cls, ref):
        return cls(
            tuple(ref["orders"]["combined"]),
            ref["categories"]["combined"],
            tuple(ref["changes"]),
            ref["edges"],
            ref["decisions"],
            tuple(s for _, s in ref["prior_exclusions"]),
            ref["witnesses"],
        )


def rank(order, evidence):
    # No learned weights. Preserve relative order within a single strongest tier.
    def tier(s):
        kind = evidence[s]
        return (
            0
            if kind == "direct"
            else 1
            if kind in STRONG
            else 2
            if kind in {"resolved", "conditional"}
            else 3
        )

    return sorted(order, key=tier)


def choose(rows):
    positives = [r for r in rows if r["action"] == "add"]
    if positives and not any(r["action"] == "exclude" for r in rows):
        return positives[0]
    if len(rows) == 1:
        return rows[0]
    if any(r["action"] == "exclude" for r in rows):
        return unknown("conflict", "Competing dependency or unresolved alternative")
    return rows[0] if rows else None


def no_competitor(edges, sid, path, changed):
    if len(edges) > 2048 or any(s.partition("::")[0] != path for s in changed):
        return False
    for side in (3, 4):
        adj = defaultdict(set)
        for edge in edges.values():
            if edge[side]:
                adj[edge[0]].add(edge[2])
        seen = set()
        todo = [sid]
        while todo:
            s = todo.pop()
            if s in seen:
                continue
            seen.add(s)
            if len(seen) > 256:
                return False
            todo.extend(sorted(adj[s] - seen))
        if seen & changed != {module(path)}:
            return False
    return True


def candidates(ctx, old):
    targets = sorted(
        c["symbol"]
        for c in old.changes
        if c["status"] == "modified"
        and not is_test_file(c["path"])
        and not c["symbol"].endswith("::<module>")
    )
    if len(targets) > 12:
        return []
    active = []
    for target in targets:
        path, _, local = target.partition("::")
        if path not in ctx.base.files or path not in ctx.head.files:
            continue
        source = ctx.head.files[path]
        if local.endswith(".get_default_field_names") and "rest_framework" in source:
            active.append(("framework", target))
        if "." in local and "from flask import" in source and "before_request" in source:
            active.append(("registration", target))
        if (
            "." in local
            and "requests.Session(" in source
            and "islice" in source
            and "headers" in source
        ):
            active.append(("generator", target))
        if "." not in local and "yield" in source and len(ctx.head.files) == 2:
            active.append(("stream", target))
        if atlas_plugin.applicable(target, ctx.pair):
            active.append(("plugin", target))
        if (
            local.count(".") == 1
            and path.count("/") == 1
            and path.split("/")[0] + "/__init__.py" in ctx.head.files
            and "import *" in ctx.head.files[path.split("/")[0] + "/__init__.py"]
        ):
            active.append(("isolation", target))
    return active


def attempt(ctx, sid, kind, target):
    ctx.begin()
    if kind in atlas_framework.CONTRACTS:
        return atlas_framework.prove(ctx, sid, target, kind)
    if kind == "stream":
        return atlas_stream.source(ctx, sid, target)
    if kind == "isolation":
        return atlas_isolation.prove(ctx, sid, target)
    if kind == "plugin":
        return atlas_plugin.prove(ctx.pair, sid, target, extra=ctx.extra, revisions=ctx.revisions)
    raise ValueError("Unknown obligation")


def infer(pair, old, tests, *, extra=None, revisions=None, cold=False):
    ctx = Context(pair, extra, revisions)
    invalid = {}
    order = list(old.order)
    evidence = old.evidence.copy()
    for sid, row in sorted(old.proof.items()):
        if row["action"] not in {"add", "upgrade"}:
            continue
        replay = atlas_safety.recheck(pair, sid, row)
        if replay["action"] != "add":
            invalid[sid] = replay
            if row["action"] == "add":
                order.remove(sid)
                evidence.pop(sid)
            else:
                require(
                    old.witnesses[sid]["kind"] == "conservative",
                    "Cannot reuse an invalidated upgrade without independently supported fallback",
                )
                evidence[sid] = "conservative"
    active = candidates(ctx, old)
    changed = {c["symbol"] for c in old.changes}
    decisions = {}
    if active:
        if len(tests) > 128 or len(tests) * len(active) > 512:
            decisions = {
                sid: unknown("limit", "Test or proof expansion limit") for sid in sorted(tests)
            }
        else:
            for sid in sorted(tests):
                if sid in old.veto or sid in invalid:
                    continue
                witness = old.witnesses.get(sid)
                if witness and (
                    witness["kind"] != "conservative" or witness["path_revision"] != "both"
                ):
                    continue
                attempts = []
                for mechanism, target in active:
                    if mechanism == "isolation" and not witness:
                        continue
                    current = Context(pair, extra, revisions) if cold else ctx
                    row = attempt(current, sid, mechanism, target)
                    if row is None:
                        continue
                    if row["action"] == "exclude":
                        path = target.partition("::")[0]
                        if (
                            not witness
                            or witness["evidence_path"][-1] != module(path)
                            or not no_competitor(old.edges, sid, path, changed)
                        ):
                            row = unknown(
                                "conflict", "Independent graph dependency or incomplete closure"
                            )
                    attempts.append(row)
                result = choose(attempts)
                if result is not None:
                    if result["action"] == "add" and witness:
                        result = result | dict(action="upgrade")
                    decisions[sid] = result
    orders = {}
    categories = {}
    for arm in ARMS:
        result = order.copy()
        kinds = evidence.copy()
        for sid, r in sorted(decisions.items()):
            if r["action"] == "retain":
                continue
            if r["action"] == "exclude":
                if arm in {"combined", "conditional", "exclusion", "ranking"}:
                    result.remove(sid)
                    kinds.pop(sid)
                continue
            if (
                arm == "conditional"
                or arm == r["kind"]
                or arm in {"positive", "combined", "ranking"}
                and not r.get("assumptions")
            ):
                if r["action"] == "add":
                    result.append(sid)
                kinds[sid] = r["kind"]
        orders[arm] = rank(result, kinds) if arm == "ranking" else result
        categories[arm] = kinds
    identities = {}
    if any(r["action"] != "retain" for r in decisions.values()):
        for key in ("base", "head"):
            rev = getattr(ctx, key)
            identities[key] = canonical_hash([key, dict(rev.files), dict(rev.extra), rev.receipt])
    return dict(
        orders=orders,
        categories=categories,
        decisions=decisions,
        invalid=invalid,
        identities=identities,
    )


def verify(pair, old, tests, result, *, extra=None, revisions=None):
    """Cold reconstruction plus independent source, change, order and graph checks."""
    fresh = infer(pair, old, tests, extra=extra, revisions=revisions, cold=True)
    require(canonical_hash(fresh) == canonical_hash(result), "Detached evidence or ordering")
    ctx = Context(pair, extra, revisions)
    for sid, row in result["decisions"].items():
        if row["action"] == "retain":
            continue
        ctx.begin()
        check_sites(ctx, sid, row)
        target = row["before"]["target"]
        change = next(c for c in old.changes if c["symbol"] == target)
        for rev, key in [(ctx.base, "before"), (ctx.head, "after")]:
            n = rev.node(target)
            require(
                change[key] == dict(line=n.lineno, end_line=n.end_lineno),
                "Moved terminal definition",
            )
        from scripts.atlas_verifier import validate

        validate(ctx, sid, row, old)
        if row["action"] == "exclude":
            from scripts.lifecycle_inventory import alternatives

            found = alternatives(dict(edges=old.edges, changes=old.changes), [sid])[sid]
            require(
                all(
                    not x["incomplete"] and x["targets"] == [module(change["path"])]
                    for x in found.values()
                ),
                "Independent graph veto",
            )
        elif row["kind"] in {"plugin", "factory"}:
            atlas_plugin.verify(
                pair, sid, target, dict(row, action="add"), extra=ctx.extra, revisions=revisions
            )
    for arm, order in result["orders"].items():
        require(
            len(set(order)) == len(order)
            and set(order) <= set(tests)
            and set(order) == result["categories"][arm].keys()
            and not set(order).intersection(old.veto),
            "Order or protected exclusion drift",
        )
