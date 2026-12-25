"""Prove a fixture's construction and field copies, conditional on successful setup.

Evidence stops at the object returned by pytest. Routing a test, running a watcher
and reaching a loop body all require separate facts.
"""

import ast
import warnings
from pathlib import PurePosixPath

from codeimpact.analyzer import Index
from codeimpact.cached_registration import ordinary_args
from codeimpact.call_arguments import UNKNOWN, Query, Uncertain
from codeimpact.discovery import is_test_file
from codeimpact.equality import body
from codeimpact.partial_bindings import audit, dotted
from codeimpact.pytest_fixtures import direct_pytest_import, fixture_decorator
from scripts.package_formatter import MAX_CHARS, MAX_FILES, definition, single, syntax
from scripts.postponed_imports import plain
from scripts.scope_companion import Blocked, check, site


def ordinary_class(scope, path, cls):
    check(
        isinstance(cls, ast.ClassDef)
        and not (cls.keywords or cls.decorator_list or cls.type_params)
        and [dotted(b) for b in cls.bases] in ([], ["object"]),
        "Custom class construction",
    )
    names = audit(cls.body)
    check(
        all(count == 1 for count in names.counts.values())
        and not any(
            n.startswith("__") and n.endswith("__") and n != "__init__" for n in names.counts
        )
        and not ({"object", "staticmethod", "classmethod", "pytest"} & names.counts.keys())
        and not ({"object", "staticmethod", "classmethod"} & scope.scopes[path].counts.keys()),
        "Class hook or shadowed builtin",
    )


def request(scope, client, owner, method):
    cls = scope.binding(client, owner)
    ordinary_class(scope, client, cls)
    test = definition(cls, method)
    check(ordinary_args(test, 2) and not test.decorator_list, "Decorated or indirect request")
    first, parameter = test.args.args
    name = parameter.arg
    local = audit(test.body, local=True)
    check(
        name != first.arg
        and name not in local.counts
        and name not in local.blocked
        and name not in scope.scopes[client].counts,
        "Competing fixture parameter",
    )
    fixture = definition(cls, name)
    mark = fixture_decorator(fixture)
    check(
        mark
        and ordinary_args(fixture, 1)
        and direct_pytest_import(scope.binding(client, "pytest", mark)),
        "Unverified fixture source",
    )
    for fn in cls.body:
        if fn is fixture or plain(fn):
            continue
        check(
            isinstance(fn, ast.FunctionDef)
            and (
                (fn.name.startswith("test_") and not fn.decorator_list)
                or (
                    fn.name in {"setup_class", "teardown_class"}
                    and [dotted(d) for d in fn.decorator_list] == ["classmethod"]
                )
            ),
            "Other class registration",
        )
    return test, parameter, fixture


def constructor(scope, client, call, local):
    """Bind an explicit from-import to a uniquely defined ordinary initializer."""
    check(isinstance(call, ast.Call) and isinstance(call.func, ast.Name), "Indirect factory")
    name = call.func.id
    source = scope.binding(client, name, call)
    check(
        name not in local and isinstance(source, ast.ImportFrom) and not source.level,
        "Shadowed or missing import",
    )
    module, _, member = scope.imports[client][name][0].rpartition(".")
    check(module in scope.modules and f"{module}.{member}" not in scope.modules, "Unknown provider")
    path = scope.modules[module]
    cls = scope.binding(path, member)
    ordinary_class(scope, path, cls)
    init = definition(cls, "__init__")
    args = init.args
    check(
        args.args
        and len({a.arg for a in args.args}) == len(args.args)
        and not (args.vararg or args.kwarg or args.posonlyargs or args.kwonlyargs)
        and all(isinstance(d, ast.Constant) for d in args.defaults)
        and not init.decorator_list,
        "Uncertain initializer signature",
    )
    for node in cls.body:
        if plain(node):
            continue
        check(
            (
                isinstance(node, ast.FunctionDef)
                and [dotted(d) for d in node.decorator_list] in ([], ["staticmethod"])
            )
            or (
                isinstance(node, ast.Assign)
                and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
            ),
            "Dynamic member",
        )
    sid = f"{path}::{member}"
    keys = [kw.arg for kw in call.keywords]
    check(None not in keys and len(set(keys)) == len(keys), "Dynamic keyword expansion")
    Query(Index(), set()).bind(
        sid + ".__init__", init, [UNKNOWN] * (1 + len(call.args)), dict.fromkeys(keys, UNKNOWN)
    )
    return (
        cls,
        init,
        {
            "class": sid,
            "import": site(client, source),
            "definition": site(path, cls),
            "constructor": site(path, init),
            "call": site(client, call),
        },
    )


def construction(scope, client, fixture):
    statements = body(fixture)
    check(len(statements) == 3, "Other fixture effects")
    options, worker, result = statements
    check(
        all(
            isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and isinstance(n.targets[0], ast.Name)
            and isinstance(n.value, ast.Call)
            for n in (options, worker)
        )
        and isinstance(result, ast.Return)
        and isinstance(result.value, ast.Call),
        "Indirect fixture result",
    )
    names = [n.targets[0].id for n in (options, worker)]
    local = {fixture.args.args[0].arg, *names}
    config, receiver, batch = (s.value for s in statements)
    check(
        len(local) == 3
        and not config.args
        and all(isinstance(k.value, ast.Constant) for k in config.keywords)
        and not receiver.args
        and not receiver.keywords
        and not batch.keywords
        and [dotted(arg) for arg in batch.args] == names,
        "Shadowed argument or uncertain constructor inputs",
    )
    roles = {
        role: constructor(scope, client, call, local)
        for role, call in (("config", config), ("receiver", receiver), ("batch", batch))
    }
    bindings = {role: data for role, (_, _, data) in roles.items()}
    classes = {role: data["class"] for role, data in bindings.items()}
    check(len(set(classes.values())) == 3, "Conflated roles")
    owner, init, _ = roles["batch"]
    check(ordinary_args(init, 3), "Non-positional storage")
    for role, arg, actual in zip(("config", "receiver"), init.args.args[1:], names, strict=True):
        bindings[role].update(formal=arg.arg, actual=actual)
    result = {
        **classes,
        "bindings": bindings,
        "boolean_options": all(
            k.arg in {"debug", "verbose"} and type(k.value.value) is bool for k in config.keywords
        ),
        "batch_construction": site(client, batch),
        "receiver_construction": site(client, receiver),
    }
    return result, owner, init, roles["config"][1]


def storage(route, owner, init, options):
    instance, config, receiver = (arg.arg for arg in init.args.args)
    fields = {}
    for statement in body(init):
        check(
            isinstance(statement, ast.Assign) and len(statement.targets) == 1,
            "Other construction effects",
        )
        target = statement.targets[0]
        check(
            isinstance(target, ast.Attribute)
            and dotted(target.value) == instance
            and not target.attr.startswith("__")
            and target.attr not in fields,
            "Replaced argument or field",
        )
        value = statement.value
        check(
            isinstance(value, ast.Constant)
            or dotted(value) in {config, receiver}
            or (isinstance(value, ast.Attribute) and dotted(value.value) == config),
            "Indirect storage",
        )
        fields[target.attr] = statement
    check(not fields.keys() & audit(owner.body).counts.keys(), "Class member shadows field")

    def copied(parameter):
        return single(
            (k for k, s in fields.items() if dotted(s.value) == parameter), "Missing copy"
        )

    attribute = copied(receiver)
    logger = single(
        (k for k, s in fields.items() if isinstance(s.value, ast.Attribute)),
        "Ambiguous configuration accessor",
    )
    source = fields[logger].value.attr
    assignment = single(
        (
            s
            for s in body(options)
            if isinstance(s, ast.Assign)
            and len(s.targets) == 1
            and dotted(s.targets[0]) == f"{options.args.args[0].arg}.{source}"
        ),
        "Missing configuration field",
    )
    path = route["bindings"]["batch"]["definition"][0]
    route.update(
        attribute=attribute,
        config_attribute=copied(config),
        logger_attribute=logger,
        logger_source=source,
        storage=site(path, fields[attribute]),
        config_storage=site(path, fields[copied(config)]),
        logger_storage=site(path, fields[logger]),
        logger_assignment=site(route["bindings"]["config"]["definition"][0], assignment),
    )
    return {fields[key].targets[0] for key in (attribute, copied(config), logger)} | {
        assignment.targets[0]
    }


def peer_fields(tree, owner, is_test):
    """Separate writes on other classes' own instances from possible alias writes."""
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef) or cls is owner:
            continue
        for method in cls.body:
            if (
                not isinstance(method, ast.FunctionDef)
                or not method.args.args
                or method.decorator_list
            ):
                continue
            if method.name != "__init__" and not (is_test and cls.name.startswith("Test")):
                continue
            first = method.args.args[0].arg
            if first in audit(method.body, local=True).counts:
                continue
            for statement in method.body:
                if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
                    target = statement.targets[0]
                    if isinstance(target, ast.Attribute) and dotted(target.value) == first:
                        yield target


def stable(scope, route, owner, fixture, writes):
    """Refuse replacement through aliases, hooks, reflective lookup or direct writes."""
    fields = {route[key] for key in ("attribute", "config_attribute", "logger_attribute")}
    protected = {"fixture", route["parameter"], route["logger_source"]}
    protected.update(data["class"].partition("::")[2] for data in route["bindings"].values())
    protected.update(n.name for n in owner.body if isinstance(n, ast.FunctionDef))
    forbidden = {
        "setattr",
        "delattr",
        "globals",
        "locals",
        "vars",
        "exec",
        "eval",
        "patch",
        "monkeypatch",
        "__dict__",
        "__setattr__",
        "__delattr__",
        "__code__",
        "__defaults__",
        "__init__",
        "__class__",
        "modules",
    }
    mark = fixture_decorator(fixture)
    for path, tree in scope.trees.items():
        check(
            not scope.scopes[path].wildcard
            and not any(
                n.startswith("pytest") or n == "__getattr__"
                for n in scope.scopes[path].counts
                if n != "pytest"
            ),
            "Unknown registration",
        )
        other = set(peer_fields(tree, owner, is_test_file(path)))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Name, ast.Attribute)):
                name = node.id if isinstance(node, ast.Name) else node.attr
                check(name not in forbidden, "Dynamic replacement")
                if path == route["fixture_site"][0]:
                    check(name != "fixture" or node is mark, "Other fixture registration")
            if isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load):
                if node not in writes:
                    check(node.attr not in protected, "Alternate write")
                    check(node.attr not in fields or node in other, "Field replacement")


def resolve(snapshot, sid):
    """Return only witnessed construction facts for this revision and this request."""
    client, _, target = sid.partition("::")
    owner, _, method = target.partition(".")
    files = snapshot.files
    if not (
        client in files
        and is_test_file(client)
        and owner.startswith("Test")
        and method.startswith("test_")
        and "fixture" in files[client]
        and len(files) <= MAX_FILES
        and sum(map(len, files.values())) <= MAX_CHARS
        and not any(
            {"conftest.py", "pytest.py", "pytest"} & set(PurePosixPath(p).parts) for p in files
        )
    ):
        return {}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            scope = syntax(snapshot)
        test, parameter, fixture = request(scope, client, owner, method)
        route, cls, init, options = construction(scope, client, fixture)
        route.update(
            fixture=f"{client}::{owner}.{fixture.name}",
            parameter=parameter.arg,
            request=site(client, parameter),
            fixture_site=site(client, fixture),
            test_site=site(client, test),
        )
        writes = storage(route, cls, init, options)
        stable(scope, route, cls, fixture, writes)
        return route
    except (Blocked, Uncertain, SyntaxError, ValueError, RecursionError):
        return {}
