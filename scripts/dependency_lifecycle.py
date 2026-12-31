"""Trace a pinned parent's effects before the fixture's first method lookup."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import dependency_lifecycle_contract as contract
from scripts import external_activation, fixture_activation, fixture_identity_check
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import DECLINE, name, span
from scripts.external_activation_contract import initializer
from scripts.fixture_activation_contract import prepare, scalar
from scripts.fixture_identity_syntax import identifier


def _routes(sites):
    routes = []

    def visit(caller, prefix):
        for call in sites:
            if call["caller"] != caller:
                continue
            chain = [*prefix, call]
            if call["field"]:
                routes.append(chain)
                require(len(routes) <= 64, "Route budget")
            elif len(chain) < 3 and call["member"] not in {s["caller"] for s in chain}:
                visit(call["member"], chain)

    visit("__init__", [])
    return sorted(routes, key=lambda r: [step["site"] for step in r])


def _provider(source, member):
    root, files = source["root"], source["files"]
    path = root + ".py"
    export = None
    if len(files) == 2:
        package = root + "/__init__.py"
        stmt = one(contract.parse(files[package]))
        require(isinstance(stmt, ast.ImportFrom) and stmt.level == 1, "Unknown publication")
        alias = one(stmt.names)
        require(alias.name == member and not alias.asname, "Wrong export")
        path = root + "/" + identifier(stmt.module) + ".py"
        export = dict(path=package, site=span(stmt))
    cls = one(contract.parse(files[path]))
    require(
        isinstance(cls, ast.ClassDef)
        and cls.name == identifier(member)
        and not (cls.bases or cls.keywords or cls.decorator_list or cls.type_params),
        "Unknown allocation",
    )
    item = one(body(cls))
    ctor = None
    if not isinstance(item, ast.Pass):
        require(isinstance(item, ast.FunctionDef) and item.name == "__init__", "Open lookup")
        initializer(item)
        ctor = item
    info = dict(
        path=path,
        export=export,
        declaration=span(cls),
        allocation="object.__new__",
        initializer=span(ctor) if ctor else None,
    )
    return info, ctor


def _writes(fn, statements, phase):
    obj = initializer(fn)
    result = []
    for stmt in statements:
        if isinstance(stmt, ast.Pass):
            continue
        require(isinstance(stmt, ast.Assign), "Other effect")
        attr = one(stmt.targets)
        require(isinstance(attr, ast.Attribute) and name(attr.value) == obj, "Nonlocal write")
        field = identifier(attr.attr)
        if scalar(stmt.value):
            value = dict(literal=stmt.value.value)
        else:
            require(phase != "parent" and name(stmt.value) == obj, "Unknown effect")
            value = dict(receiver=True)
        result.append(dict(phase=phase, site=span(stmt), field=field, **value))
    return result


def _run(ctor, base, method, previous):
    statements = body(ctor)
    position = one(i for i, s in enumerate(statements) if match([s], "super().__init__()"))
    require(
        span(statements[position].value) == previous["blocker"]["site"]
        and initializer(ctor) != "super",
        "Unrelated handoff",
    )
    before = _writes(ctor, statements[:position], "before")
    parent = [] if base is None else _writes(base, body(base), "parent")
    tail = _writes(ctor, statements[position + 1 :], "after")
    writes = before + parent + tail
    seen = set()
    for w in writes:
        if w["field"] == method.name:
            return writes, "method-shadow"
        if w["phase"] == "parent" and w["field"] in seen:
            return writes, "field-conflict"
        if w["phase"] == "before":
            seen.add(w["field"])
    return writes, None


def _side(rev, path, sid, previous, revision, source, pin):
    if not previous.get("base"):
        return dict(status="no-parent")
    file, cls, method, args, row = fixture_activation._dispatch(rev, path, sid)
    member, facts, sites = contract.context(revision, previous, pin, cls)
    facts["followups"] = _routes(sites)
    if pin is None:
        return dict(status="unbound", **facts)
    stage = "open-provider"
    try:
        facts["parent"], base = _provider(source, member)
        stage = "open-constructor"
        ctor = contract.frame(rev, path, file, cls, method, row)
        facts["writes"], blocker = _run(ctor, base, method, previous)
        if blocker:
            return dict(status=blocker, **facts)
        stage = "open-method"
        change = dict(provider=file, owner=cls.name)
        external_activation._closure(method, args, change)
        return dict(status="supported", **facts, call=row["binding"], activation=change)
    except DECLINE:
        return dict(status=stage, **facts)


def _test(sides):
    left, right = sides["base"], sides["head"]
    if all(s["status"] == "no-parent" for s in sides.values()):
        return dict(status="out-of-scope")
    if all(s["status"] == "supported" for s in sides.values()):
        a, b = left["activation"], right["activation"]
        if a["target"] == b["target"] and a["key_order"] == b["key_order"]:
            for key in a["key_order"]:
                old, new = a["operands"][key], b["operands"][key]
                if old["expression"] != new["expression"]:
                    return dict(
                        status="conditional",
                        **sides,
                        needs=contract.assumptions(),
                        operation=dict(target=a["target"], key=key, base=old, head=new),
                    )
        return dict(status="unproved", **sides)
    return dict(status="withheld", **sides)


def propose(pair, *, runner, sources):
    """A proposal can describe supplied bytes. It never gets the expected environment pins."""
    try:
        require(sources.keys() == set(contract.SIDES), "Source sides")
        prior = external_activation.propose(pair, **runner)
        paths = fixture_identity_check.verify(pair, prior["paths"])
        revs = prepare(pair, paths, runner["extra"])
        material = prior["runner"]["sides"]
        observed = {
            k: contract.binding(k, material[k]["identity"], sources[k]) for k in contract.SIDES
        }
        tests = {}
        for sid, previous in prior["tests"].items():
            sides = {
                k: _side(
                    revs[k],
                    paths["revisions"][k],
                    sid,
                    previous[k],
                    runner["revisions"][k],
                    sources[k],
                    observed[k],
                )
                for k in contract.SIDES
            }
            tests[sid] = _test(sides)
        links = {
            sid: canonical_hash([prior["runner"]["links"][sid], row]) for sid, row in tests.items()
        }
        return dict(parent=prior, tests=tests, links=links)
    except (*DECLINE, OSError):
        return None
