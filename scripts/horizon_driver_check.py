"""Cold certificate consumer. Read from the changed site back to the driver request.

Low-level syntax and argument grammars are shared. An independent structural check
binds every activation to its provider, owner, invocation and entry terminal.
"""

import ast

from codeimpact.partial_bindings import dotted
from codeimpact.real_evaluate import require
from scripts.argument_syntax import one
from scripts.atlas_core import event, name, span
from scripts.horizon_driver import METHOD, OPEN, SETUP, identity
from scripts.horizon_driver_delivery import fixture_site, receiver_site
from scripts.horizon_driver_hooks import CONFIGURE, MODIFY, OPTIONS, configure, requests
from scripts.horizon_driver_runner import launch
from scripts.horizon_driver_scope import EXPLICIT, INSTALLED, text
from scripts.lifecycle_fixtures import arguments


def _events(steps, phase):
    return [e for e in steps if e["phase"] == phase]


def _site(rev, step, kind):
    return one(
        n
        for n in ast.walk(rev.node(step["symbol"]))
        if isinstance(n, kind) and span(n) == step["site"]
    )


def _origins(run, steps):
    rev = run.rev
    parent = rev.node(run.sid)
    if run.generated:
        invoke = one(
            e
            for e in _events(steps, "invocation")
            if e["symbol"] == run.sid and e["site"] == span(run.execution)
        )
        call = _site(rev, invoke, ast.Call)
        driver = name(call.func.value)
        require(
            driver in {"testdir", "pytester"}
            and driver in arguments(parent)
            and dotted(call.func) == driver + ".runpytest"
            and call is run.execution,
            "Detached launch",
        )
        write = one(
            e
            for e in _events(steps, "storage")
            if e["symbol"] == run.sid and e["site"] == span(one(run.generated.args))
        )
        require(
            write["site"][2:] <= invoke["site"][:2]
            and dotted(run.generated.func) == driver + ".makepyfile"
            and run.unit.path == parent.name + ".py",
            "Detached generated source",
        )
        declaration = one(
            e
            for e in _events(steps, "plugin")
            if e["symbol"] != run.sid and e["symbol"].endswith("conftest.py::<module>")
        )
        stmt = _site(rev, declaration, ast.Assign)
        val = stmt.value
        require(
            name(one(stmt.targets)) == "pytest_plugins"
            and text(one(val.elts) if isinstance(val, (ast.List, ast.Tuple)) else val)
            == "pytester",
            "Missing runner registration",
        )
    activation = _events(steps, "activation")[0]
    if run.mode == INSTALLED:
        require(
            rev.receipt
            and activation["symbol"] == run.plugin.path + "::<module>"
            and any(e["phase"] == "plugin" and "pytest11" in e["detail"] for e in steps),
            "Unattested installation scenario",
        )
    else:
        require(
            run.mode == EXPLICIT and activation["symbol"] != run.plugin.path + "::<module>",
            "Missing explicit selection",
        )


def _requests(run, steps, roots, mark):
    """Backtrack explicit/implicit requests independently from the terminal owner."""
    test = run.test
    explicit = arguments(test)
    if test.decorator_list:
        marker = one(test.decorator_list)
        if mark:
            edge = one(
                e
                for e in _events(steps, "activation")
                if e["symbol"] == run.plugin.path + "::" + MODIFY
            )
            append = _site(run.rev, edge, ast.Expr).value
            require(
                append.func.attr == "insert" and append.args[0].value == 0 and mark is marker,
                "Missing marker insertion",
            )
            explicit.insert(0, text(append.args[1]))
        else:
            require(dotted(marker.func) == "pytest.mark.usefixtures", "Unresolved fixture mark")
            explicit.insert(0, text(one(marker.args)))
    expected = {k for k, p in run.providers.items() if p.auto} | set(explicit)
    require(expected == set(roots), "Unbound fixture request")
    primary = run.providers[roots[0]]
    requested = one(_events(steps, "fixture"))
    require(
        requested["symbol"] == primary.symbol
        or requested["symbol"] == run.target
        and any(e["symbol"] == primary.symbol for e in _events(steps, "request")),
        "Detached fixture setup",
    )
    require(
        requested["site"] == span(one(run.rev.node(requested["symbol"]).decorator_list)),
        "Mismatched provider",
    )


def inspect_site(rev, key, sid, target, record, assumptions):
    require(
        record.keys() == {"steps", "target", "expression"} and record["target"] == target,
        "Unknown terminal",
    )
    steps = record["steps"]
    terminal = steps[-1]
    fn = rev.node(target)
    require(
        isinstance(fn, ast.FunctionDef) and terminal["symbol"] == target, "Wrong callable owner"
    )
    run = launch(rev, sid, target)
    require(assumptions == [run.mode], "Wrong external assumption")
    _origins(run, steps)
    run.steps.insert(1, event("prerequisite", sid, rev.node(sid), identity(rev, key)))
    prefix, opening = configure(run)
    if terminal["detail"] == OPEN:
        entry, call = opening
        require(
            OPTIONS in run.plugin.hooks and CONFIGURE in run.plugin.hooks,
            "Missing registered loader",
        )
        invoke = _events(steps, "invocation")[-1]
        dispatch = _site(rev, invoke, ast.Call)
        binding = _site(
            rev,
            one(
                [
                    e
                    for e in _events(steps, "binding")
                    if e["symbol"] == run.plugin.path + "::<module>"
                ]
            ),
            ast.Name,
        )
        require(
            invoke["symbol"] == run.plugin.path + "::" + CONFIGURE
            and isinstance(dispatch.func, ast.Subscript)
            and binding.id == fn.name
            and dotted(call.func) == "codecs.open",
            "Loader identity",
        )
        expr = call if terminal["site"] == span(call) else entry
        route = ("loader", entry, call)
    else:
        require(not opening, "Incompatible activation")
        roots, mark = requests(run, prefix)
        _requests(run, steps, roots, mark)
        if terminal["detail"] == METHOD:
            constructor = _site(rev, one(_events(steps, "constructor")), ast.Call)
            require(
                target == run.plugin.path + "::" + name(constructor.func) + "." + fn.name
                and one(_events(steps, "yield"))["site"]
                == span(
                    one(
                        n
                        for n in ast.walk(rev.node(one(_events(steps, "fixture"))["symbol"]))
                        if isinstance(n, ast.Yield)
                    )
                ),
                "Wrong receiver identity",
            )
            expr = receiver_site(run, roots, prefix)
            route = ("receiver", None, None)
        else:
            require(terminal["detail"] == SETUP, "Unknown lifecycle conclusion")
            expr = fixture_site(run, one(roots), prefix, mark)
            require(
                not any(
                    isinstance(node, (ast.Yield, ast.YieldFrom)) and node.lineno < expr.lineno
                    for node in ast.walk(fn)
                ),
                "Post-yield operation",
            )
            route = ("fixture", None, None)
    require(
        record["expression"] == span(expr)
        and steps[:-1] == run.steps
        and terminal == event("operation", target, expr, terminal["detail"]),
        "Mismatched source, transition or order",
    )
    return route
