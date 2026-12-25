"""Trace a formatter argument through a returned pytest fixture callable.

The evidence describes source bindings and possible setup, not an observation
of the logging registry or a reason to withdraw a recommendation.
"""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets, module_name
from codeimpact.partial_bindings import PartialBindings, audit, dotted
from scripts.postponed_imports import plain
from scripts.scope_companion import Blocked, check, site
from scripts.scope_engine import FALLBACK

MAX_FILES = 32
MAX_CHARS = 150_000
MAX_NODES = 20_000
MAX_TESTS = 48


def single(values, reason):
    values = list(values)
    check(len(values) == 1, reason)
    return values[0]


def syntax(snapshot):
    trees = {}
    left = MAX_NODES
    for path, text in sorted(snapshot.files.items()):
        tree = ast.parse(text)
        left -= sum(1 for _ in ast.walk(tree))
        check(left >= 0, "Source review limit exceeded")
        trees[path] = tree
    modules = {module_name(path): path for path in trees}
    check(len(modules) == len(trees), "Ambiguous module names")
    check(not modules.keys() & {"pytest", "logging"}, "Local driver shadows a library")
    return PartialBindings(trees, modules, import_targets)


def definition(parent, name, kind=ast.FunctionDef):
    bindings = audit(parent.body)
    check(bindings.counts[name] == 1 and name not in bindings.blocked, "Ambiguous declaration")
    return single(
        (n for n in parent.body if isinstance(n, kind) and n.name == name),
        "Missing direct declaration",
    )


def resolve(scope, client, expr, local=None):
    """A direct module import, explicit re-export, then at most one class alias."""
    spelling = dotted(expr)
    check(spelling and "." in spelling, "Computed or unqualified selection")
    root, *children, member = spelling.split(".")
    source = local if local is not None else scope.binding(client, root)
    check(isinstance(source, ast.Import), "Missing unique module import")
    name = single(
        (a.name for a in source.names if (a.asname or a.name.split(".")[0]) == root),
        "Ambiguous module import",
    )
    check(not children or name == ".".join([root, *children]), "Implicit child import")
    check(name in scope.modules, "Module outside the snapshot")
    path = scope.modules[name]
    bindings = [site(client, source)]
    node = scope.binding(path, member)
    if isinstance(node, ast.ImportFrom):
        bindings.append(site(path, node))
        target, _ = scope.imports[path][member]
        module, _, member = target.rpartition(".")
        check(module in scope.modules, "Export provider unavailable")
        path = scope.modules[module]
        node = scope.binding(path, member)
    alias = isinstance(node, ast.Assign)
    if alias:
        check(isinstance(node.value, ast.Name), "Computed alias")
        bindings.append(site(path, node))
        node = scope.binding(path, node.value.id, node)
    check(isinstance(node, (ast.ClassDef, ast.FunctionDef)), "Unknown exported member")
    check(not node.decorator_list, "Decorator may replace the target")
    return path, node, alias, bindings + [site(path, node)]


def receiver(scope, client, expr, edited, local=None):
    path, cls, alias, bindings = resolve(scope, client, expr, local)
    check(isinstance(cls, ast.ClassDef) and not cls.keywords, "Unknown constructor")
    init = definition(cls, "__init__")
    sid = f"{path}::{cls.name}"
    data = dict(
        bindings=bindings,
        receiver=sid,
        constructor=site(path, init),
        edited=sid in edited,
        alias=alias,
    )
    if sid in edited:
        dispatch = definition(cls, "format")
        check(not dispatch.decorator_list and not init.decorator_list, "Decorated method")
        data["format"] = site(path, dispatch)
        # Evaluation of the default expression precedes dictionary lookup.
        for stmt in init.body:
            if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call):
                call = stmt.value
                if (
                    isinstance(call.func, ast.Attribute)
                    and call.func.attr == "get"
                    and len(call.args) == 2
                    and isinstance(call.args[1], ast.Call)
                ):
                    data["eager_default"] = site(path, call.args[1])
    return data


def returned(fn):
    body = [n for n in fn.body if not plain(n)]
    check(
        len(body) == 2
        and isinstance(body[0], ast.FunctionDef)
        and not body[0].decorator_list
        and isinstance(body[1], ast.Return)
        and dotted(body[1].value) == body[0].name,
        "Fixture does not directly return the inner function",
    )
    return body[0]


def fixture(scope, path, name):
    fn = definition(scope.trees[path], name)
    mark = single(fn.decorator_list, "Missing or competing fixture registration")
    check(
        isinstance(mark, ast.Call)
        and dotted(mark.func) == "pytest.fixture"
        and not mark.args
        and not mark.keywords
        and isinstance(scope.binding(path, "pytest", fn), ast.Import)
        and scope.imports[path]["pytest"][0] == "pytest",
        "Unverified fixture registration",
    )
    return fn


def assignment(node):
    check(
        isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Call),
        "Expected a direct call assignment",
    )
    return node.targets[0].id, node.value


def emissions(scope, path, exercise):
    """Identify callback arguments and where the helper actually calls them."""
    emit = returned(exercise)
    check(emit.args.args, "Missing logger receiver")
    logger = emit.args.args[0].arg
    calls = single(
        (n.value for n in emit.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.List)),
        "Missing literal record driver",
    )
    check(0 < len(calls.elts) <= 16, "Unknown number of logging calls")
    callbacks = {}
    helpers = set()
    for call in calls.elts:
        check(
            isinstance(call, ast.Call)
            and isinstance(call.func, ast.Name)
            and len(call.args) >= 3
            and isinstance(call.args[1], ast.Attribute)
            and dotted(call.args[1].value) == logger
            and call.args[1].attr not in callbacks,
            "Unknown logging callback",
        )
        callbacks[call.args[1].attr] = site(path, call)
        helpers.add(call.func.id)
    helper = definition(scope.trees[path], single(helpers, "Mixed logging drivers"))
    check(len(helper.args.args) >= 3 and not helper.decorator_list, "Indirect logging helper")
    invoke = single(
        (
            n.value
            for n in helper.body
            if isinstance(n, ast.Expr)
            and isinstance(n.value, ast.Call)
            and dotted(n.value.func) == helper.args.args[1].arg
        ),
        "Callback invocation missing",
    )
    return dict(driver=site(path, emit), emit=site(path, invoke), callbacks=callbacks)


def setup(scope, path, name):
    factory = fixture(scope, path, name)
    driver = single(factory.args.args, "Ambiguous driver")
    inner = returned(factory)
    check(inner.args.vararg and inner.args.kwarg, "Missing forwarding parameters")
    args, kwargs = inner.args.vararg.arg, inner.args.kwarg.arg
    steps = inner.body
    check(len(steps) == 10, "Additional setup operation")
    validator, first = assignment(steps[0])
    choice, pop = assignment(steps[1])
    instance, creation = assignment(steps[2])
    handler, handler_call = assignment(steps[3])
    logger, lookup = assignment(steps[6])
    check(
        len({args, kwargs, choice, instance, handler, logger, validator, driver.arg}) == 8
        and dotted(first.func) == dotted(pop.func) == kwargs + ".pop"
        and len(first.args) == len(pop.args) == 2
        and all(isinstance(c.args[0], ast.Constant) and not c.keywords for c in (first, pop))
        and isinstance(pop.args[0].value, str)
        and first.args[0].value != pop.args[0].value
        and ast.unparse(creation) == f"{choice}(*{args}, **{kwargs})",
        "Unverified keyword consumption or forwarding",
    )
    check(
        ast.unparse(steps[4]) == f"{handler}.setLevel(logging.DEBUG)"
        and ast.unparse(steps[5]) == f"{handler}.setFormatter({instance})"
        and dotted(lookup.func) == "logging.getLogger"
        and ast.unparse(steps[7]) == f"{logger}.setLevel(logging.DEBUG)"
        and ast.unparse(steps[8]) == f"{logger}.addHandler({handler})"
        and ast.unparse(steps[9]) == f"return {driver.arg}({logger}, {validator})",
        "Unknown handler installation or logger driver",
    )
    exercise = fixture(scope, path, driver.arg)
    marks = [
        site(path, n)
        for n in scope.trees[path].body
        if isinstance(n, ast.FunctionDef)
        and any(ast.unparse(d) == "pytest.fixture(autouse=True)" for d in n.decorator_list)
    ]
    dependencies = [
        site(path, fixture(scope, path, arg.arg))
        for arg in exercise.args.args
        if arg.arg != "capsys"
    ]
    return (
        pop.args[0].value,
        pop.args[1],
        dict(
            fixture=site(path, factory),
            returned=site(path, inner),
            selection=site(path, pop),
            construction=site(path, creation),
            handler=site(path, handler_call),
            attachment=site(path, steps[5]),
            registry=site(path, lookup),
            add_handler=site(path, steps[8]),
            delivery=site(path, steps[9]),
            **emissions(scope, path, exercise),
            dependencies=dependencies,
            autouse=marks,
        ),
    )


def fixture_call(scope, path, test, conf, name, edited):
    check(
        not audit(test.body, local=True).counts[name] and not scope.scopes[path].counts[name],
        "Local binding may replace the fixture",
    )
    calls = [
        n.value
        for n in test.body
        if isinstance(n, (ast.Expr, ast.Assign))
        and isinstance(n.value, ast.Call)
        and dotted(n.value.func) == name
    ]
    call = single(calls, "Missing unique direct fixture invocation")
    keywords = {kw.arg: kw.value for kw in call.keywords}
    check(
        not call.args and None not in keywords and len(keywords) == len(call.keywords),
        "Unresolved positional or expanded formatter arguments",
    )
    key, default, chain = setup(scope, conf, name)
    default_data = receiver(scope, conf, default, edited)
    if key in keywords:
        root = (dotted(keywords[key]) or "").split(".")[0]
        local = audit(test.body, local=True)
        check(
            not local.counts[root]
            and root not in local.blocked
            and not any(isinstance(n, ast.arg) and n.arg == root for n in ast.walk(test.args)),
            "Formatter provider shadowed at the call",
        )
    data = receiver(scope, path, keywords[key], edited) if key in keywords else default_data
    mode = "default" if key not in keywords else ("alias" if data["alias"] else "explicit")
    return dict(
        **data,
        **chain,
        mode=mode,
        call=site(path, call),
        default=default_data["receiver"],
        argument=site(path, keywords[key]) if key in keywords else site(conf, default),
    )


def attachment(fn):
    call = single(
        (
            n
            for n in ast.walk(fn)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "setFormatter"
        ),
        "No unique formatter installation",
    )
    check(len(call.args) == 1 and isinstance(call.args[0], ast.Call), "Indirect formatter")
    return call, call.args[0]


def trace(scope, sid, conf, edited):
    path, qualified = sid.split("::")
    owner, _, name = qualified.rpartition(".")
    parent = scope.trees[path]
    if owner:
        parent = definition(parent, owner, ast.ClassDef)
        check(not parent.bases and not parent.decorator_list, "Unknown inherited test setup")
    test = definition(parent, name)
    check(not test.decorator_list, "Decorated test")
    requested = [
        a.arg
        for a in test.args.args
        if any(
            isinstance(n, ast.FunctionDef) and n.name == a.arg and n.decorator_list
            for n in scope.trees[conf].body
        )
    ]
    if requested:
        fixture_name = single(requested, "Multiple potential formatter fixtures")
        if returned(fixture(scope, conf, fixture_name)).args.kwarg:
            return fixture_call(scope, path, test, conf, fixture_name, edited)

    local = [n for n in test.body if isinstance(n, ast.Import)]
    if local:
        source = single(local, "Ambiguous local import")
        setter, creation = attachment(test)
        check(source.end_lineno < setter.lineno, "Import follows use")
        data = receiver(scope, path, creation.func, edited, source)
        return dict(
            **data,
            mode="local",
            call=site(path, creation),
            construction=site(path, creation),
            attachment=site(path, setter),
        )
    caller = single(
        (
            n.value
            for n in test.body
            if isinstance(n, ast.Expr)
            and isinstance(n.value, ast.Call)
            and isinstance(n.value.func, ast.Attribute)
        ),
        "No unique wrapper call",
    )
    provider, wrapper, _, imports = resolve(scope, path, caller.func)
    check(isinstance(wrapper, ast.FunctionDef), "Unknown wrapper")
    helper = single(
        (n for n in wrapper.body if isinstance(n, ast.FunctionDef)), "Ambiguous wrapper helper"
    )
    uses = [
        site(provider, n)
        for n in ast.walk(wrapper)
        if isinstance(n, ast.Call) and dotted(n.func) == helper.name
    ]
    check(uses, "Wrapper helper is not called")
    setter, creation = attachment(helper)
    return dict(
        **receiver(scope, provider, creation.func, edited),
        mode="wrapper",
        call=site(path, caller),
        wrapper=imports,
        helper=site(provider, helper),
        uses=sorted(uses),
        construction=site(provider, creation),
        attachment=site(provider, setter),
    )


def decide(pair, report):
    """Attach diagnostics only to existing fallback witnesses, preserving all orders."""
    changed = set(report.changed)
    edited = {
        sid.removesuffix(".__init__")
        for sid in changed
        if sid.endswith(".__init__") and sid.removesuffix(".__init__") + ".format" in changed
    }
    if not edited:
        return {}
    for snapshot in (pair.base, pair.head):
        if len(snapshot.files) > MAX_FILES or sum(map(len, snapshot.files.values())) > MAX_CHARS:
            return {}
    candidates = {}
    for r in report.recommendations:
        if r.reason == FALLBACK:
            conf = str(PurePosixPath(r.symbol.split("::")[0]).with_name("conftest.py"))
            if conf in pair.base.files or conf in pair.head.files:
                candidates[r.symbol] = conf
    if not candidates or len(candidates) > MAX_TESTS:
        return {}
    rows = {sid: dict(remove=False) for sid in sorted(candidates)}
    for side, snapshot in (("before", pair.base), ("after", pair.head)):
        try:
            scope = syntax(snapshot)
        except (Blocked, ValueError, SyntaxError, RecursionError):
            for row in rows.values():
                row[side] = dict(mode="unknown", blocker="Incomplete source review")
            continue
        for sid, row in rows.items():
            try:
                row[side] = trace(scope, sid, candidates[sid], edited)
            except (Blocked, KeyError, ValueError, RecursionError) as exc:
                why = str(exc) if isinstance(exc, Blocked) else "Unresolved source binding"
                row[side] = dict(mode="unknown", blocker=why)
    for row in rows.values():
        facts = [row["before"], row["after"]]
        if any(f.get("edited") for f in facts):
            reason = "The formatter choice refers to the edited class."
        elif any("blocker" in f for f in facts):
            reason = next(f["blocker"] for f in facts if "blocker" in f)
        elif any(f["mode"] == "local" for f in facts):
            reason = "The local import can run package initialization before handler setup."
        elif any(f["mode"] == "wrapper" for f in facts):
            reason = "Root handler state and independent package initialization are unresolved."
        else:
            reason = "The selected class differs, but collection and logger state remain open."
        row["reason"] = reason
    return rows
