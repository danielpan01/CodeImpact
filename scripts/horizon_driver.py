"""Positive-only conditional pytest delivery. No invocation of any runner or target."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import DECLINE, SIDES, Context, check_sites, event, span
from scripts.horizon_driver_delivery import fixture_site, receiver_site
from scripts.horizon_driver_hooks import configure, requests
from scripts.horizon_driver_runner import launch
from scripts.horizon_driver_scope import DIGEST, authenticate
from scripts.scope_companion import check

DECLINED = (*DECLINE, OSError, LookupError)
REASON = "Under the selected pytest scenario, the driver reaches an edited operation."
OPEN = "Enter the changed opening statement. No file content is evaluated."
SETUP = "Evaluate the edited provider expression before returning or yielding."
METHOD = "Evaluate the edited invocation. No result or cleanup is inferred."


def applicable(pair, target):
    """Cheap negative filter. A spelling does not establish any positive evidence."""
    path, _, key = target.partition("::")
    files = pair.head.files
    if (
        not key
        or key.startswith("<")
        or path not in pair.base.files
        or path not in files
        or len(files) > 32
    ):
        return False
    source = files[path]
    return "pytest_configure" in source or (
        "fixture" in source
        and any("pytest_plugins" in text for p, text in files.items() if p.endswith("conftest.py"))
    )


def identity(rev, key):
    stamp = canonical_hash([key, dict(rev.files), dict(rev.extra), rev.receipt, DIGEST])
    return f"Runner inputs and contract · {stamp}"


def proof(ctx, sid, target):
    authenticate(ctx)
    result = dict(action="add", kind="driver", reason=REASON)
    records = []
    for key, _ in SIDES:
        rev = getattr(ctx, key)
        run = launch(rev, sid, target)
        run.steps.insert(1, event("prerequisite", sid, rev.node(sid), identity(rev, key)))
        check(result.setdefault("assumptions", [run.mode]) == [run.mode], "Mixed runner scenarios")
        setting, opening = configure(run)
        if opening:
            group = "loader"
            terminal, call = opening
            detail = OPEN
            # When both revisions enter a context manager, isolate the opening call.
            record = (run, group, terminal, call, detail)
        else:
            names, mark = requests(run, setting)
            if "." in target.partition("::")[2]:
                check(not mark and names, "Unresolved receiver request")
                terminal = receiver_site(run, names, setting)
                record = (run, "receiver", terminal, None, METHOD)
            else:
                check(len(names) == 1, "Unresolved fixture order")
                terminal = fixture_site(run, names[0], setting, mark)
                record = (run, "fixture", terminal, None, SETUP)
        records.append(record)
    check(records[0][1] == records[1][1], "Conflicting delivery")
    choose_call = all(isinstance(record[2], ast.With) for record in records)
    for (_, side), (run, _, terminal, call, detail) in zip(SIDES, records, strict=True):
        expr = call if choose_call else terminal
        run.add("operation", target, expr, detail)
        result[side] = dict(target=target, steps=run.steps, expression=span(expr))
    check_sites(ctx, sid, result)
    return result


def prove(pair, sid, target, *, extra=None, revisions=None):
    if applicable(pair, target):
        try:
            return proof(Context(pair, extra, revisions), sid, target)
        except DECLINED:
            return None
    return None


def verify(pair, sid, target, row, *, extra=None, revisions=None):
    """Check every site against fresh syntax, including the selected activation route."""
    from scripts.horizon_driver_check import inspect_site

    try:
        ctx = Context(pair, extra, revisions)
        authenticate(ctx)
        require(
            set(row) == {"kind", "action", "reason", "assumptions", "before", "after"}
            and row["kind"] == "driver"
            and row["action"] == "add"
            and row["reason"] == REASON,
            "Invalid driver decision",
        )
        check_sites(ctx, sid, row)
        routes = []
        for key, side in SIDES:
            routes.append(
                inspect_site(getattr(ctx, key), key, sid, target, row[side], row["assumptions"])
            )
        require(routes[0][0] == routes[1][0], "Different driver strategies")
        if routes[0][0] == "loader":
            use_call = all(isinstance(entry, ast.With) for _, entry, call in routes)
            for (_, side), (_, entry, call) in zip(SIDES, routes, strict=True):
                require(
                    row[side]["expression"] == span(call if use_call else entry),
                    "Detached opening boundary",
                )
    except DECLINED as exc:
        raise ValueError(f"Unverified activation: {exc}") from exc
