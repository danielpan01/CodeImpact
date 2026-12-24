"""Record policy bypasses. Withhold only for an isolated result-protocol edit."""

import ast
import sys

from codeimpact.real_evaluate import require as check
from scripts import policy_calls, retry_policy
from scripts.initialization_impact import MODULE, hop
from scripts.policy_library import TARGET, provider
from scripts.postponed_imports import require, span
from scripts.retry_contracts import function

FALLBACK = "Conservative module/import dependency"


def closed(snapshot, sid, root, edges, side):
    """Calling and immediately closing a fresh native coroutine never enters its body."""
    client, name = sid.split("::")
    names, imported = policy_calls.scope(snapshot, client, root)
    policy, job, driver = function(names[name], "", coro=True, decorators=["pytest.mark.asyncio"])
    require(isinstance(driver, ast.Expr) and isinstance(driver.value, ast.Call))
    close = driver.value
    require(
        isinstance(close.func, ast.Attribute)
        and close.func.attr == "close"
        and not close.args
        and not close.keywords
    )
    call = close.func.value
    require(
        isinstance(call, ast.Call)
        and not call.args
        and not call.keywords
        and isinstance(call.func, ast.Name)
        and call.func.id == job.name
        and policy.name != job.name
        and not {policy.name, job.name} & policy_calls.RESERVED
    )
    # Local definitions have no evaluated defaults, annotations or other decorators.
    function(policy, "info")
    (fail,) = function(job, "", coro=True, decorators=[f"retry({policy.name})"])
    policy_calls.failure(fail)
    lib = provider(snapshot, root)
    package = root + "/__init__.py" + MODULE
    source = root + "/retry.py"
    job_id = sid + "." + job.name
    decorator = span(job.decorator_list[0])
    used = [
        hop(edges, client + MODULE, package, "import", side, [imported]),
        hop(edges, package, source + MODULE, "import", side, [lib["export"]]),
        hop(edges, job_id, source + MODULE, "call", side, [decorator]),
        hop(edges, sid, job_id, "call", side, [span(call)]),
    ]
    return dict(
        outcome="closed",
        name=job.name,
        call=span(call),
        close=span(close),
        decorator=decorator,
        modern=lib["modern"],
        operations={},
    ), sorted(e.id for e in used)


def exit_row(sid, source, row):
    # Name only reached operations. The second branch of the optional hook
    # lookup and the entire dispatch on a missing receiver are never executed.
    kind = row["outcome"]
    ops = {}
    if kind != "closed":
        require(kind in ("lookup", "success"))
        ops["lookup"] = row["lookups"][0]
        key = "attempt" if kind == "success" else "lookup_failure"
        ops[key] = row[key]
    return dict(
        client=sid.split("::")[0],
        provider=source,
        call=row["call"],
        outcome=kind,
        operations=ops,
        **{k: row[k] for k in ("success", "close", "name", "decorator", "source_id") if k in row},
    )


def isolated(pair, report, rec, proof, root, edges):
    """The only changed code must be inside the skipped policy handler."""
    sid = rec.symbol
    client, test = sid.split("::")
    source = root + "/retry.py"
    package = root + "/__init__.py"
    if (
        set(report.changed) != {source + MODULE, root + TARGET}
        or root in sys.stdlib_module_names
        or pair.base.files.keys() != {source, package, client}
        or pair.head.files.keys() != pair.base.files.keys()
        or any(pair.base.files[p] != pair.head.files[p] for p in (client, package))
        or rec.evidence_path != [sid, sid + "." + proof["before"]["name"], source + MODULE]
        or not set(rec.evidence_edges) <= set(proof["verified_edges"])
    ):
        return False
    # Reject any other registration or helper, including implicit setup hooks.
    # The accepted body is already fully constrained by trace() or closed().
    names, _ = policy_calls.scope(pair.head, client, root)
    if set(names) != {test}:
        return False
    # The client is byte-identical. Both call edges must resolve to exactly
    # this decorated definition, including the leading decorator line.
    job = names[test].body[-2]
    require(isinstance(job, ast.AsyncFunctionDef) and job.name == proof["before"]["name"])
    job_id = sid + "." + job.name
    for side, snap in (("before", pair.base), ("after", pair.head)):
        for key, start, end in (
            ((sid, job_id, "call"), job.decorator_list[0].lineno, job.end_lineno),
            ((job_id, source + MODULE, "call"), 1, len(snap.files[source].splitlines())),
            (
                (client + MODULE, package + MODULE, "import"),
                1,
                len(snap.files[package].splitlines()),
            ),
            (
                (package + MODULE, source + MODULE, "import"),
                1,
                len(snap.files[source].splitlines()),
            ),
        ):
            (site,) = getattr(edges[key], side)
            loc = site.target_location
            require(
                site.location.path == key[0].split("::")[0]
                and loc.path == key[1].split("::")[0]
                and (loc.line, loc.end_line) == (start, end)
            )

    def outside(snapshot):
        nodes = ast.parse(snapshot.files[source]).body
        # provider() on each side checked the *whole* perform definition,
        # with just the two possible blocks at this position.
        perform = nodes[-3]
        require(isinstance(perform, ast.AsyncFunctionDef) and perform.name == "perform")
        return [ast.dump(n) for n in nodes if n is not perform]

    return outside(pair.base) == outside(pair.head)


def refine(request, report, *, withhold=False, bypasses=None, delegated=None):
    roots = [s.removesuffix(TARGET) for s in report.changed if s.endswith(TARGET)]
    if (
        len(roots) != 1
        or report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 32 or sum(map(len, s.files.values())) > 150000
            for s in (request.base, request.head)
        )
    ):
        return {}
    root = roots[0]
    source = root + "/retry.py"
    if bypasses is None:
        _, bypasses = retry_policy.bilateral(request, report)
    records = (delegated or {}) | bypasses
    eligible = [
        r
        for r in report.recommendations
        if r.reason == FALLBACK and r.path_revision == "both" and r.symbol not in report.changed
    ]
    if len(eligible) > 64:
        return {}
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    out = {}
    removed = set()
    for rec in eligible:
        sid = rec.symbol
        try:
            if sid not in records:
                if ".close" not in request.head.files[sid.split("::")[0]]:
                    continue
                a, used = closed(request.base, sid, root, edges, "before")
                b, after = closed(request.head, sid, root, edges, "after")
                require(used == after and a["name"] == b["name"] and a["modern"] != b["modern"])
                proof = dict(before=a, after=b, verified_edges=used)
            else:
                proof = records[sid]
                a, b = proof["before"], proof["after"]
                require(
                    a["outcome"] == b["outcome"] and not a["operations"] and not b["operations"]
                )
                if sid in bypasses:
                    for side, row in (("before", a), ("after", b)):
                        require(
                            retry_policy.verify(edges, root, sid, side, row)
                            == proof["verified_edges"]
                        )
            indirect = sid in (delegated or {})
            safe = not indirect and isolated(request, report, rec, proof, root, edges)
            drop = safe and withhold
            out[sid] = dict(
                before=exit_row(sid, source, a),
                after=exit_row(sid, source, b),
                verified_edges=proof["verified_edges"],
                withheld=drop,
                disposition="withheld" if drop else "retained",
                reason=(
                    "Only the bypassed policy decision changed."
                    if safe
                    else "Delegated exit leaves other dependencies open."
                    if indirect
                    else "Competing initialization, registration or call path remains possible."
                ),
            )
            if drop:
                removed.add(sid)
        except retry_policy.DECLINE:
            continue
    if removed:
        report.recommendations = [r for r in report.recommendations if r.symbol not in removed]
        report.impacted = [s for s in report.impacted if s not in removed]
        report.stats.update(
            recommended_tests=len(report.recommendations), impacted=len(report.impacted)
        )
    return out


def verify_spans(snapshot, sid, row, edges, side):
    """Independent AST site checks. No policy tracing or provider matcher here."""
    client, source = row["client"], row["provider"]
    check(sid.split("::")[0] == client, "Wrong exit client")
    tree = ast.parse(snapshot.files[client])
    target = row.get("source_id", sid)
    (owner,) = [
        n
        for n in tree.body
        if isinstance(n, ast.AsyncFunctionDef) and n.name == target.split("::")[1]
    ]
    calls = [n for n in ast.walk(owner) if isinstance(n, ast.Call)]
    kind = row["outcome"]
    if kind == "closed":
        invoked = [
            n.func.value
            for n in calls
            if isinstance(n.func, ast.Attribute)
            and n.func.attr == "close"
            and span(n) == row["close"]
        ]
    else:
        invoked = [n.value for n in ast.walk(owner) if isinstance(n, ast.Await)]
    check(
        any(isinstance(c, ast.Call) and span(c) == row["call"] for c in invoked), "Exit call drift"
    )
    check(
        any(
            isinstance(c.func, ast.Name) and c.func.id == "retry" and span(c) == row["decorator"]
            for c in calls
        ),
        "Exit decorator drift",
    )
    if "source_id" not in row:
        job = sid + "." + row["name"]
        required = [(sid, job, row["call"]), (job, source + MODULE, row["decorator"])]
        for start, end, site in required:
            check(
                any(
                    e.source == start
                    and e.target == end
                    and e.kind == "call"
                    and [[ev.location.line, ev.location.end_line] for ev in getattr(e, side)]
                    == [site]
                    for e in edges
                ),
                "Wrong exit edge",
            )
    nodes = list(ast.walk(ast.parse(snapshot.files[source])))
    roles = {
        "success": {"lookup", "attempt"},
        "lookup": {"lookup", "lookup_failure"},
        "closed": set(),
    }
    if kind == "success":
        check(
            any(isinstance(n, ast.Return) and span(n) == row["success"] for n in ast.walk(owner)),
            "Missing successful return",
        )
    ops = row["operations"]
    check(ops.keys() == roles[kind], "Unreached operation claimed")
    for role, site in ops.items():
        check(
            any(
                span(n) == site
                and (
                    role == "lookup"
                    and isinstance(n, ast.Call)
                    and ast.unparse(n) == "get_method(retry_policy, args, 'retry_policy')"
                    or role == "attempt"
                    and isinstance(n, ast.Await)
                    and ast.unparse(n) == "await fn(*args, **kwargs)"
                    or role == "lookup_failure"
                    and isinstance(n, ast.Raise)
                    and isinstance(n.exc, ast.Call)
                    and ast.unparse(n.exc.func) == "RuntimeError"
                )
                for n in nodes
                if isinstance(n, (ast.Call, ast.Await, ast.Raise))
            ),
            "Invalid exit operation",
        )


def validate(pair, prior, current, exits):
    """Validate the delta against the frozen engine, allowing additive A/B edges."""
    old = {r.symbol: r for r in prior.recommendations}
    now = {r.symbol: r for r in current.recommendations}
    withheld = {sid for sid, rec in exits.items() if rec["withheld"]}
    check(
        old.keys() - now.keys() == withheld
        and not set(current.impacted).intersection(withheld)
        and set(prior.impacted) - set(current.impacted) <= withheld,
        "Unjustified policy suppression",
    )
    if not exits:
        return
    previous = {e.id: e for e in prior.edges}
    edges = {e.id: e for e in current.edges}
    for sid, record in exits.items():
        check(
            sid in old
            and old[sid].reason == FALLBACK
            and old[sid].path_revision == "both"
            and (sid in withheld or now[sid] == old[sid])
            and record["before"]["outcome"] == record["after"]["outcome"],
            "Suppressed independent evidence",
        )
        used = [edges.get(k) for k in record["verified_edges"]]
        check(
            used and all(e and e == previous.get(e.id) and e.before and e.after for e in used),
            "Missing bilateral exit edge",
        )
        for side, snap in (("before", pair.base), ("after", pair.head)):
            verify_spans(snap, sid, record[side], used, side)
        if sid in withheld:
            source = record["before"]["provider"]
            check(
                not prior.removed
                and set(prior.changed) == {source + MODULE, source + "::perform"}
                and set(old[sid].evidence_edges) <= set(record["verified_edges"])
                and pair.base.files.keys() == pair.head.files.keys()
                and len(pair.base.files) == 3
                and all(
                    pair.base.files[p] == pair.head.files[p] for p in pair.base.files if p != source
                ),
                "Other initialization or caller edit",
            )
            # Remove only the two exception-decision blocks, independently
            # checking that no sibling definition or earlier operation changed.
            normalized = []
            for snap in (pair.base, pair.head):
                tree = ast.parse(snap.files[source])
                (perform,) = [
                    n
                    for n in tree.body
                    if isinstance(n, ast.AsyncFunctionDef) and n.name == "perform"
                ]
                (decision,) = [
                    n
                    for n in ast.walk(perform)
                    if isinstance(n, ast.Try)
                    and isinstance(n.body[0], ast.Assign)
                    and ast.unparse(n.body[0].value) == "retry_policy(info)"
                ]
                decision.body.clear()
                normalized.append(ast.dump(tree))
            check(normalized[0] == normalized[1], "Companion edit")
