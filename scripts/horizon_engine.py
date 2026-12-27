"""Label-free Horizon projections. All paths start at a head test ID.

Only confirmed, complete withdrawals cross both the graph and source boundaries.
Diagnostics have no weight. The experimental ranker diversifies operations once.
"""

import ast
import re
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    horizon_annotations,
    horizon_callable,
    horizon_cut,
    horizon_driver,
    horizon_lookup,
)
from scripts import horizon_package as package
from scripts.atlas_core import DECLINE, SIDES, Context, module, span
from scripts.safeconfig_policy import ORDER, _inventory

OPTIONS = (
    "safety",
    "callable",
    "lookup",
    "annotation",
    "binding",
    "guard",
    "positive",
    "exclusion",
    "driver",
    "nested",
    "session",
    "explicit",
    "returned",
    "eager",
    "model",
    "source",
    "combined",
    "ranking",
)
MAX_TESTS = 128
MAX_WORK = 512


def closure(old, sid):
    """Forward walk from the test. Preserve the actual predecessor witness."""
    w = old.witnesses[sid]
    path = w["evidence_path"]
    require(
        len(old.edges) <= 2048
        and w["path_revision"] == "both"
        and w["kind"] in {"resolved", "conservative"}
        and len(path) > 1
        and path[0] == sid,
        "Unknown or partial evidence",
    )
    for a, k, b in zip(path[:-1], w["evidence_edges"], path[1:], strict=True):
        edge = old.edges.get(k)
        require(
            edge and edge[0] == a and edge[2] == b and edge[3] and edge[4],
            "Missing or reversed dependency",
        )
    result = {}
    for index, key in enumerate(("base", "head"), 3):
        reached = set()
        edges = {}
        todo = [sid]
        while todo:
            source = todo.pop()
            if source in reached:
                continue
            reached.add(source)
            for k, e in old.edges.items():
                if e[0] == source and e[index]:
                    todo.append(e[2])
                    edges[k] = e
            require(len(edges) <= 512 and len(reached) <= 256, "Graph traversal limit")
        result[key] = dict(
            edges=sorted(edges), targets=sorted(reached & {c["symbol"] for c in old.changes})
        )
    return result


def startup(ctx):
    for key, _ in SIDES:
        rev = getattr(ctx, key)
        config = {p: v for p, v in rev.extra.items() if PurePosixPath(p).name in ORDER}
        _inventory(rev.files, config, rev.receipt)
        for p, text in config.items():
            require(len(text) < 16384, "Config limit")
            if p == "tox.ini":
                require(
                    re.fullmatch(
                        r"\[tox\]\s+envlist *= *py[0-9]+(?:, *py[0-9]+)*\s+"
                        r"\[testenv\]\s+deps *=\s+(?:pytest|mock)(?:\s+(?:mock|pytest))*"
                        r"\s+commands *= *(?:pytest|py\.test)\s*",
                        text.strip(),
                    ),
                    "Unknown pytest options",
                )
                continue
            require(p == "pyproject.toml", "Unresolved runner")
            settings = tomllib.loads(text)
            tool = settings.get("tool", {})
            require(
                not settings.get("project", {}).get("entry-points")
                and not tool.get("poetry", {}).get("plugins")
                and tool.get("pytest", {})
                in (
                    {},
                    {
                        "ini_options": {
                            "addopts": "--strict-markers --strict-config",
                            "xfail_strict": True,
                        }
                    },
                ),
                "Active collection options",
            )


def command_links(rev, keys):
    # Syntactic lead only. A literal command spelling and an in-handler
    # use justify inspecting option delivery, never a selection.
    result = {}
    for path in sorted(rev.files):
        src = rev.files[path]
        if ".command" not in src or not any(key in src for key in keys):
            continue
        try:
            for fn in rev.tree(path).body:
                if not isinstance(fn, ast.FunctionDef):
                    continue
                for d in fn.decorator_list:
                    if not isinstance(d, ast.Call) or getattr(d.func, "attr", None) != "command":
                        continue
                    for option in d.keywords:
                        if option.arg != "name" or not isinstance(option.value, ast.Constant):
                            continue
                        if any(
                            isinstance(x, ast.Call)
                            and getattr(x.func, "attr", getattr(x.func, "id", None)) in keys
                            for x in ast.walk(fn)
                        ):
                            result[option.value.value] = (path, d.lineno)
        except DECLINE:
            continue
    return result


def assist(pair, tests, selected, targets):
    """At most five source-linked questions per empty queue. Never add them to an order."""
    if selected or not targets or len(tests) > MAX_TESTS:
        return []
    rev = Context(pair).head
    result = []
    keys = {t.partition("::")[2].split(".")[-1] for t in targets}
    commands = command_links(rev, keys)
    for sid in sorted(tests):
        try:
            test = rev.node(sid)
            for n in ast.walk(test):
                if isinstance(n, ast.Call) and getattr(n.func, "attr", None) in {
                    "runpytest",
                    "runpytest_inprocess",
                    "makepyfile",
                }:
                    message = (
                        "Check generated source, runner selection and installed plugin activation."
                    )
                elif (
                    isinstance(n, ast.Call)
                    and getattr(n.func, "attr", None) == "invoke"
                    and len(n.args) >= 2
                    and isinstance(n.args[1], (ast.List, ast.Tuple))
                    and n.args[1].elts
                    and isinstance(n.args[1].elts[0], ast.Constant)
                    and n.args[1].elts[0].value in commands
                ):
                    path, line = commands[n.args[1].elts[0].value]
                    message = (
                        f"Check activation at {path}:{line}, then option and input delivery."
                    )[:320]
                elif (
                    isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute)
                    and n.func.attr in {"get", "post"}
                    and isinstance(n.func.value, ast.Attribute)
                    and n.func.value.attr == "client"
                    and any(
                        t.partition("::")[2].endswith(".__call__")
                        and t.partition("::")[2].split(".")[0]
                        == sid.partition("::")[2].split(".")[0]
                        for t in targets
                    )
                ):
                    message = "Check middleware, route, authentication and response status."
                elif isinstance(n, ast.FunctionDef) and n is not test and n.decorator_list:
                    message = "Check the receiver and wrapper call before claiming delivery."
                elif (
                    isinstance(n, ast.Call)
                    and getattr(n.func, "attr", getattr(n.func, "id", None)) in keys
                ):
                    message = "Check the matched name, arguments and earlier exits."
                else:
                    continue
                result.append(dict(test=sid, site=span(n), symbol=sid, reason=message))
                break
        except DECLINE:
            continue
        if len(result) == 5:
            break
    return result


def identities(pair, extra, revisions):
    return {
        k: canonical_hash(
            [k, getattr(pair, k).files, (extra or {}).get(k), (revisions or {}).get(k)]
        )
        for k, _ in SIDES
    }


def targets(old):
    return sorted(
        c["symbol"]
        for c in old.changes
        if c["status"] == "modified"
        and not is_test_file(c["path"])
        and not c["symbol"].endswith("::<module>")
    )


def gate(old, sid, row, graph):
    side = row["before"]
    path = side["target"].partition("::")[0]
    edited = {c["symbol"] for c in old.changes}
    if row["kind"] == "isolation":
        expect = {module(path)}
        require(all(s.partition("::")[0] == path for s in edited), "Unclosed modules")
    else:
        require(side["operations"].keys() == row["after"]["operations"].keys(), "Mixed execution")
        require(edited == {module(path), *side["operations"]}, "Missing changed provider")
        expect = {module(path)} if side["cut"] == "postponed" else edited
        if side["cut"] != "postponed":
            require(
                old.witnesses[sid]["evidence_path"] == [sid, side["provider"], side["target"]],
                "Another binding",
            )
            for k in set(graph["base"]["edges"]) | set(graph["head"]["edges"]):
                src, kind, dest = old.edges[k][:3]
                require(
                    kind == "module"
                    or (
                        kind == "import"
                        and src == module(sid.partition("::")[0])
                        and dest == module(path)
                    )
                    or (
                        kind == "call"
                        and (
                            (src == sid and dest == side["provider"])
                            or src.partition("::")[0] == path
                        )
                    ),
                    "Independent path",
                )
    require(all(set(s["targets"]) == expect for s in graph.values()), "Alternative graph route")


def diversify(order, kinds, rows):
    # Stable first representatives of distinct new terminal definitions, then original tail.
    direct = [s for s in order if kinds[s] == "direct"]
    seen = set()
    reps = []
    for sid in order:
        row = rows.get(sid)
        if row and row["action"] == "add":
            target = row["after"]["target"]
            if target not in seen:
                reps.append(sid)
                seen.add(target)
    chosen = set(direct + reps)
    return direct + reps + [s for s in order if s not in chosen]


def project(old, atlas, decisions):
    orders = {}
    categories = {}
    for arm in OPTIONS:
        include = arm in {"combined", "ranking"}
        baseline = "conditional" if include else "combined"
        order = list(atlas["orders"][baseline])
        kinds = atlas["categories"][baseline].copy()
        for sid, row in sorted(decisions.items()):
            if row["action"] == "restore":
                # The predecessor's position relative to surviving neighbors.
                start = set(old.order[: old.order.index(sid)])
                order.insert(sum(s in start for s in order), sid)
                kinds[sid] = old.evidence[sid]
            elif row["action"] == "remove":
                cut = row["before"]["cut"]
                isolated = "annotation" if cut == "postponed" else cut
                if include or arm in {"exclusion", "source", isolated}:
                    order.remove(sid)
                    kinds.pop(sid)
            else:
                group = "model" if row["kind"] == "callable" and row["assumptions"] else row["kind"]
                components = {group}
                if group == "driver":
                    phases = [x["phase"] for x in row["after"]["steps"]]
                    components.add(
                        "nested" if "request" in phases[: phases.index("activation")] else "session"
                    )
                    if "pytest-nested-v1" in row["assumptions"]:
                        components.add("explicit")
                elif group in {"callable", "model"}:
                    components.add(
                        "returned"
                        if any(x["phase"] == "return" for x in row["after"]["steps"])
                        else "eager"
                    )
                if (
                    include
                    or arm in components
                    or arm in {"source", "positive"}
                    and not row["assumptions"]
                ):
                    order.append(sid)
                    kinds[sid] = row["kind"]
        orders[arm] = diversify(order, kinds, decisions) if arm == "ranking" else order
        categories[arm] = kinds
    return dict(orders=orders, categories=categories)


def coverage(tests, pool, active, limited, remaining, support):
    if not tests:
        return "No tests discovered in the supported subset."
    return (
        "No unchanged tests discovered."
        if not pool
        else "No modified production target in the supported subset."
        if not active
        else "Expansion limit reached."
        if limited
        else "Selections available."
        if remaining
        else "Check unresolved delivery."
        if support
        else "No supported path. Inspect imports, fixtures and runner settings."
    )


def infer(pair, old, tests, atlas, *, extra=None, revisions=None, cold=False):

    ctx = Context(pair, extra, revisions)
    examiner = Context(pair)
    decisions = {}
    audits = {}
    diagnostics = {}
    selected = set(atlas["orders"]["conditional"])
    for sid, row in sorted(atlas["decisions"].items()):
        if row["action"] != "exclude":
            continue
        try:
            require(row["kind"] == "isolation", "Unknown inherited exclusion")
            target = row["before"]["target"]
            graph = closure(old, sid)
            gate(old, sid, row, graph)
            certificate = package.certificate(ctx, sid, target)
            package.validate(Context(pair), sid, target, certificate)
            audits[sid] = dict(bindings=certificate, graph=graph)
        except DECLINE:
            decisions[sid] = dict(
                action="restore",
                kind="veto",
                reason="Incomplete provider closure or child binding conflict.",
                assumptions=[],
            )
    active = targets(old)
    limited = len(tests) > MAX_TESTS or len(active) > 12 or len(active) * len(tests) > MAX_WORK
    invalid = set(old.veto) | set(atlas["invalid"])
    if active and not limited and len(pair.head.files) <= 32:
        mechanisms = []
        direct = set()
        for target in active:
            path, _, key = target.partition("::")
            src = pair.head.files.get(path, "")
            if not src or path not in pair.base.files:
                continue
            if key.count(".") in (2, 3) and any("@" in t for t in pair.head.files.values()):
                mechanisms.append(("callable", target))
            if horizon_driver.applicable(pair, target):
                mechanisms.append(("driver", target))
            if "." not in key:
                if "import *" in src and "len(" in src and "/" not in path:
                    mechanisms.append(("lookup", target))
                if (
                    "from __future__ import annotations" in src
                    and "from typing import" in src
                    and len(active) == 1
                ):
                    direct.add("postponed")
                if "raise " in src and len(active) <= 4:
                    direct.add("rejection")
        ready = False
        if mechanisms or direct:
            try:
                startup(ctx)
                ready = True
            except DECLINE:
                pass
        for sid in sorted(set(tests) - invalid - decisions.keys()):
            if sid not in selected:
                for mech, target in mechanisms:
                    work = Context(pair, extra, revisions) if cold else ctx
                    work.begin()
                    if mech == "driver":
                        try:
                            row = horizon_driver.proof(work, sid, target)
                        except horizon_driver.DECLINED:
                            row = None
                    elif mech == "lookup":
                        row = horizon_lookup.prove(pair, sid, target) if ready else None
                    else:
                        row = horizon_callable.attempt(work, sid, target) if ready else None
                    if row:
                        decisions[sid] = row
                        break
                continue
            witness = old.witnesses.get(sid)
            if not (
                ready
                and direct
                and witness
                and sid in old.order
                and sid in atlas["orders"]["combined"]
                and sid not in atlas["decisions"]
                and sid not in old.proof
                and revisions
                and witness["path_revision"] == "both"
            ):
                continue
            if witness["kind"] == "resolved" and "rejection" in direct:
                target = witness["evidence_path"][-1]
                row = horizon_cut.prove(pair, sid, target) if target in active else None
            elif witness["kind"] == "conservative" and "postponed" in direct:
                work = Context(pair) if cold else ctx
                work.begin()
                row = horizon_annotations.attempt(work, sid, active[0])
            else:
                continue
            if row:
                try:
                    graph = closure(old, sid)
                    gate(old, sid, row, graph)
                    checker = (
                        horizon_annotations if row["before"]["cut"] == "postponed" else horizon_cut
                    )
                    if checker is horizon_annotations and not cold:
                        examiner.begin()
                        checker.validate(examiner, sid, row["before"]["target"], row)
                    else:
                        checker.verify(pair, sid, row["before"]["target"], row)
                    audits[sid] = dict(graph=graph)
                    decisions[sid] = row
                except DECLINE:
                    diagnostics[sid] = (
                        "A competing route or incomplete independent check protects this pick."
                    )
    result = project(old, atlas, decisions)
    direct = {s for s in tests if old.evidence.get(s) == "direct"}
    pool = sorted(set(tests) - direct)
    remaining = set(result["orders"]["combined"]) - direct
    support = assist(
        pair, sorted(set(pool) - decisions.keys() - audits.keys() - invalid), remaining, active
    )
    for record in support:
        diagnostics[record["test"]] = record["reason"]
    return dict(
        **result,
        decisions=decisions,
        audits=audits,
        coverage=coverage(tests, pool, active, limited, remaining, support),
        assistance=support,
        diagnostics=diagnostics,
        identities=identities(pair, extra, revisions) if decisions or audits else {},
    )


def verify(pair, old, tests, atlas, result, *, extra=None, revisions=None, cold=False):
    """Independent completeness, prerequisite, operation and graph checks."""
    from scripts.lifecycle_inventory import alternatives

    ctx = Context(pair, extra, revisions)
    try:
        rows = result["decisions"]
        audits = result["audits"]
        require(
            result["identities"] == (identities(pair, extra, revisions) if rows or audits else {}),
            "Revision identity",
        )
        inherited = {s for s, r in atlas["decisions"].items() if r["action"] == "exclude"}
        restored = {s for s, r in rows.items() if r["action"] == "restore"}
        removed = {s for s, r in rows.items() if r["action"] == "remove"}
        require(
            restored <= inherited
            and set(audits) == (inherited - restored) | removed
            and not set(rows) & (set(old.veto) | set(atlas["invalid"])),
            "Lost veto or closure",
        )
        for sid in sorted(audits):
            graph = alternatives(dict(edges=old.edges, changes=old.changes), [sid])[sid]
            require(all(not side.pop("incomplete") for side in graph.values()), "Incomplete graph")
            require(graph == audits[sid]["graph"] == closure(old, sid), "Changed graph")
            record = atlas["decisions"][sid] if sid in inherited else rows[sid]
            gate(old, sid, record, graph)
            if sid in inherited:
                package.validate(
                    Context(pair), sid, record["before"]["target"], audits[sid]["bindings"]
                )
        verified_startup = False
        for sid, row in sorted(rows.items()):
            if cold:
                ctx = Context(pair, extra, revisions)
            ctx.begin()
            if sid in restored:
                require(row["kind"] == "veto" and not row["assumptions"], "Forged restoration")
                try:
                    cert = package.certificate(
                        ctx, sid, atlas["decisions"][sid]["before"]["target"]
                    )
                    package.validate(ctx, sid, atlas["decisions"][sid]["before"]["target"], cert)
                    gate(old, sid, atlas["decisions"][sid], closure(old, sid))
                except DECLINE:
                    continue
                raise ValueError("Unsupported restoration")
            target = row["before"]["target"]
            require(
                target in targets(old) and row["after"]["target"] == target, "Wrong operation owner"
            )
            change = only_change(old, target)
            for k, side in SIDES:
                n = getattr(ctx, k).node(target)
                require(
                    change[side]
                    == dict(
                        line=min(x.lineno for x in (n, *n.decorator_list)), end_line=n.end_lineno
                    ),
                    "Terminal range",
                )
            if row["kind"] != "driver" and (cold or not verified_startup):
                startup(ctx)
                verified_startup = True
            if row["action"] == "add":
                require(
                    sid not in atlas["orders"]["conditional"] and sid not in old.order,
                    "Borrowed or duplicate positive",
                )
            if row["action"] == "remove":
                require(
                    sid in atlas["orders"]["combined"]
                    and sid not in atlas["decisions"]
                    and old.witnesses[sid]["path_revision"] == "both"
                    and revisions
                    and sid not in old.proof
                    and sid in old.order
                    and old.evidence[sid] in {"conservative", "resolved"},
                    "Protected evidence",
                )
                checker = (
                    horizon_annotations if row["before"]["cut"] == "postponed" else horizon_cut
                )
                if checker is horizon_annotations:
                    checker.validate(ctx, sid, target, row)
                else:
                    checker.verify(pair, sid, target, row)
            elif row["kind"] == "driver":
                horizon_driver.verify(pair, sid, target, row, extra=extra, revisions=revisions)
            else:
                if row["kind"] == "lookup":
                    horizon_lookup.verify(pair, sid, target, row)
                else:
                    horizon_callable.validate(ctx, sid, target, row)
        active = targets(old)
        limited = len(tests) > MAX_TESTS or len(active) > 12 or len(tests) * len(active) > MAX_WORK
        require(
            not (set(rows) - restored) or (not limited and len(pair.head.files) <= 32),
            "Expansion limit",
        )
        expected = project(old, atlas, rows)
        for arm in OPTIONS:
            order = result["orders"][arm]
            require(
                len(set(order)) == len(order)
                and set(order) <= set(tests)
                and not set(order) & set(old.veto)
                and order == expected["orders"][arm]
                and result["categories"][arm] == expected["categories"][arm],
                "Invalid order, evidence or veto",
            )
        direct = {s for s in tests if old.evidence.get(s) == "direct"}
        require(
            result["coverage"]
            == coverage(
                tests,
                set(tests) - direct,
                active,
                limited,
                set(expected["orders"]["combined"]) - direct,
                result["assistance"],
            ),
            "Coverage drift",
        )
        require(
            result["assistance"]
            == assist(
                pair,
                sorted(
                    set(tests)
                    - direct
                    - rows.keys()
                    - audits.keys()
                    - set(old.veto)
                    - set(atlas["invalid"])
                ),
                set(result["orders"]["combined"]) - direct,
                targets(old),
            ),
            "Detached assistance",
        )
        # Completeness only. No re-run substitutes for any independent
        # source, event, order or alternate-route check above.
        cold_result = infer(pair, old, tests, atlas, extra=extra, revisions=revisions, cold=True)
        require(
            canonical_hash(cold_result) == canonical_hash(result),
            "Different cold inventory of claims or diagnostics",
        )
    except DECLINE as exc:
        raise ValueError(f"Horizon evidence: {exc}") from exc


def only_change(old, target):
    [record] = [c for c in old.changes if c["symbol"] == target]
    return record
