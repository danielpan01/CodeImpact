"""Reconstruct the lifecycle from the requested method and separate source pins."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import dependency_lifecycle_contract as contract
from scripts import (
    external_activation_check,
    fixture_activation_check,
    fixture_identity_check,
)
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.external_activation_contract import equal, initializer
from scripts.fixture_activation_contract import prepare, scalar
from scripts.fixture_identity_syntax import identifier


def _backward(sites):
    routes = []

    def extend(route):
        start = route[0]["caller"]
        if start == "__init__":
            routes.append(route)
            require(len(routes) <= 64, "Route budget")
        elif len(route) < 3:
            for edge in sites:
                if (
                    not edge["field"]
                    and edge["member"] == start
                    and all(step["caller"] != edge["caller"] for step in route)
                ):
                    extend([edge, *route])

    for edge in sites:
        if edge["field"]:
            extend([edge])
    return sorted(routes, key=lambda route: [edge["site"] for edge in route])


def _published(source, member):
    files = source["files"]
    root = source["root"]
    package = root + "/__init__.py"
    path = one(p for p in files if p != package)
    cls = one(contract.parse(files[path]))
    require(isinstance(cls, ast.ClassDef) and identifier(cls.name) == member, "Different parent")
    export = None
    if package in files:
        module = identifier(path.rsplit("/", 1)[-1].removesuffix(".py"))
        require(path == f"{root}/{module}.py", "Ambiguous package")
        stmt = one(contract.parse(files[package]))
        match stmt:
            case ast.ImportFrom(level=1, module=key, names=[ast.alias(name=original, asname=None)]):
                require(key == module and original == cls.name, "Not exported")
            case _:
                raise ValueError("Dynamic export")
        export = dict(path=package, site=span(stmt))
    else:
        require(path == root + ".py", "Unresolved module")
    require(
        not cls.bases and not cls.keywords and not cls.decorator_list and not cls.type_params,
        "Open base class",
    )
    match body(cls):
        case [ast.Pass()]:
            ctor = None
        case [ast.FunctionDef(name="__init__") as ctor]:
            initializer(ctor)
        case _:
            raise ValueError("Nonstandard allocation or lookup")
    info = dict(
        path=path,
        export=export,
        declaration=span(cls),
        allocation="object.__new__",
        initializer=span(ctor) if ctor else None,
    )
    return info, ctor


def _sequence(ctor, parent, method, previous):
    local = initializer(ctor)
    require(local != "super", "Shadowed super")
    events = []
    stage = "before"

    def collect(node, receiver, phase):
        match node:
            case ast.Pass():
                return
            case ast.Assign(targets=[ast.Attribute(value=ast.Name(id=obj), attr=field)], value=v):
                require(obj == receiver, "Not the same receiver")
                event = dict(phase=phase, site=span(node), field=identifier(field))
                if isinstance(v, ast.Name):
                    require(phase != "parent" and v.id == obj, "Foreign reference")
                    event["receiver"] = True
                else:
                    require(scalar(v), "Computed value")
                    event["literal"] = v.value
                events.append(event)
            case _:
                raise ValueError("Unbounded effect")

    for stmt in body(ctor):
        if not isinstance(stmt, ast.Expr):
            collect(stmt, local, stage)
            continue
        call = stmt.value
        require(
            stage == "before"
            and span(call) == previous["blocker"]["site"]
            and isinstance(call, ast.Call)
            and not (call.args or call.keywords)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "__init__"
            and isinstance(call.func.value, ast.Call)
            and name(call.func.value.func) == "super"
            and not (call.func.value.args or call.func.value.keywords),
            "Not direct super",
        )
        if parent:
            for stmt in body(parent):
                collect(stmt, initializer(parent), "parent")
        stage = "after"
    require(stage == "after", "Missing handoff")
    for i, event in enumerate(events):
        if event["field"] == method.name:
            return events, "method-shadow"
        if event["phase"] == "parent" and any(
            e["phase"] == "before" and e["field"] == event["field"] for e in events[:i]
        ):
            return events, "field-conflict"
    return events, None


def _inspect(rev, path, sid, previous, revision, source, pin):
    if not previous.get("base"):
        return dict(status="no-parent")
    file, cls, method, args, row = fixture_activation_check._receiver(rev, path, sid)
    member, facts, sites = contract.context(revision, previous, pin, cls)
    facts["followups"] = _backward(sites)
    if pin is None:
        return dict(status="unbound", **facts)
    try:
        facts["parent"], parent = _published(source, member)
    except DECLINE:
        return dict(status="open-provider", **facts)
    try:
        ctor = contract.frame(rev, path, file, cls, method, row)
        facts["writes"], conflict = _sequence(ctor, parent, method, previous)
    except DECLINE:
        return dict(status="open-constructor", **facts)
    if conflict:
        return dict(status=conflict, **facts)
    activation = dict(provider=file, owner=cls.name)
    try:
        external_activation_check._dictionary(method, args, activation)
    except DECLINE:
        return dict(status="open-method", **facts)
    return dict(status="supported", **facts, call=row["binding"], activation=activation)


def _compare(sides):
    statuses = {v["status"] for v in sides.values()}
    if statuses == {"no-parent"}:
        return dict(status="out-of-scope")
    if statuses != {"supported"}:
        return dict(status="withheld", **sides)
    left, right = (sides[k]["activation"] for k in contract.SIDES)
    a, b = left["operands"], right["operands"]
    if left["target"] == right["target"] and tuple(a) == tuple(b):
        changed = [key for key in a if a[key]["expression"] != b[key]["expression"]]
        if changed:
            key = changed[0]
            return dict(
                status="conditional",
                **sides,
                needs=contract.assumptions(),
                operation=dict(key=key, target=right["target"], base=a[key], head=b[key]),
            )
    return dict(status="unproved", **sides)


def verify(pair, evidence, *, runner, pins, sources, bindings):
    """Expected source bindings must arrive independently of the proposed evidence."""
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Receipt fields")
        prior = evidence["parent"]
        result = external_activation_check.verify(pair, prior, pins=pins, **runner)
        require(result["status"] == "verified", "Missing parent")
        require(sources.keys() == bindings.keys() == set(contract.SIDES), "Incomplete bindings")
        observed = {}
        for k in contract.SIDES:
            computed = contract.binding(k, pins[k], sources[k])
            require(equal(computed, bindings[k]), "Untrusted provider")
            observed[k] = computed
            require(
                computed is None or any(row[k].get("base") for row in result["tests"].values()),
                "Unused source",
            )
        verified = fixture_identity_check.verify(pair, prior["paths"])
        revs = prepare(pair, verified, runner["extra"])
        tests = {}
        for sid, previous in result["tests"].items():
            sides = {
                k: _inspect(
                    revs[k],
                    verified["revisions"][k],
                    sid,
                    previous[k],
                    runner["revisions"][k],
                    sources[k],
                    observed[k],
                )
                for k in reversed(contract.SIDES)
            }
            tests[sid] = _compare(sides)
        require(equal(tests, evidence["tests"]), "Incomplete or altered lifecycle")
        links = {
            sid: canonical_hash([prior["runner"]["links"][sid], row]) for sid, row in tests.items()
        }
        require(links == evidence["links"], "Detached evidence")
        return dict(status="verified", runner_sha256=result["runner_sha256"], tests=tests)
    except (*DECLINE, OSError):
        return dict(status="unverified")
