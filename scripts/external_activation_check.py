"""Resolve field reads backwards and recheck activation without using the proposal's trace."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts import external_activation_contract as contract
from scripts import fixture_activation_check, fixture_identity_check, runner_evidence_check
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_activation_contract import prepare, scalar
from scripts.fixture_identity_syntax import identifier


def _resolve(value, earlier, receiver):
    """Walk only writes preceding the read. An overwritten alias cannot leak backwards."""
    read = None
    while isinstance(value, ast.Attribute):
        require(name(value.value) == receiver, "Not an instance read")
        if read is None:
            read = span(value)
        i = next(
            i
            for i in reversed(range(len(earlier)))
            if isinstance(earlier[i], ast.Assign) and one(earlier[i].targets).attr == value.attr
        )
        value = earlier[i].value
        earlier = earlier[:i]
    if isinstance(value, ast.Name):
        require(value.id == receiver, "Open value")
        result = dict(kind="receiver", origin=span(value))
    else:
        require(scalar(value), "Unsafe argument")
        result = dict(kind="scalar", value=value.value, origin=span(value))
    if read is not None:
        result["read"] = read
    return result


def _prefix(fn, method, row):
    receiver = contract.initializer(fn)
    row["initializer"] = span(fn)
    statements = body(fn)
    for i, stmt in enumerate(statements):
        match stmt:
            case ast.Pass():
                continue
            case ast.Assign(targets=[ast.Attribute(value=ast.Name(id=obj), attr=field)]):
                require(
                    obj == receiver and identifier(field) != method.name, "Receiver overwritten"
                )
                fact = _resolve(stmt.value, statements[:i], receiver)
                row["writes"].append(dict(field=field, site=span(stmt), **fact))
            case ast.Expr(value=ast.Call() as call):
                if row["base"]:
                    func = call.func
                    require(
                        isinstance(func, ast.Attribute)
                        and func.attr == "__init__"
                        and isinstance(func.value, ast.Call)
                        and name(func.value.func) == "super"
                        and not (
                            func.value.args or func.value.keywords or call.args or call.keywords
                        ),
                        "Not direct super",
                    )
                    row["blocker"] = contract.exposure(row["base"]["target"] + ".__init__", call)
                    break
                key = name(call.func)
                require(key != receiver and not call.keywords and len(call.args) <= 8, "Open call")
                target = one(r["target"] for r in row.get("imports", []) if r["local"] == key)
                values = [_resolve(arg, statements[:i], receiver) for arg in call.args]
                row["calls"].append(dict(target=target, site=span(call), arguments=values))
                if not all(item["kind"] == "scalar" for item in values):
                    row["blocker"] = contract.exposure(target, call)
                    break
                require(
                    all(type(v["value"]) in (int, bool, type(None)) for v in values),
                    "Possible callback name",
                )
                if not any(kind == "isolation" for kind, _ in row["needs"]):
                    row["needs"].append(["isolation", contract.ISOLATION])
                row["needs"].append(["external", target])
            case _:
                raise ValueError("Unknown prefix")


def _base(rev, file, cls, method, row):
    tree = rev.tree(file)
    key = name(one(cls.bases))
    scope = audit(tree.body)
    require(
        not scope.wildcard and not scope.counts["super"] and scope.counts[key] == 1,
        "Unknown superclass",
    )
    imp, member = one(
        (n, a.name)
        for n in reversed(tree.body[: tree.body.index(cls)])
        if isinstance(n, ast.ImportFrom) and n.level == 0
        for a in n.names
        if (a.asname or a.name) == key
    )
    root = contract.outside(rev, imp.module)
    target = f"{imp.module}.{member}"
    row["base"] = dict(target=target, site=span(imp), use=span(one(cls.bases)))
    row["needs"].append(["dependency", root])
    row["blocker"] = dict(reason="external-construction", target=target, site=row["construct"])
    candidates = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"]
    if candidates:
        init = one(candidates)
        require(
            contract.initializer(init) != "super"
            and not audit(init.body, local=True).counts["super"],
            "Shadowed super",
        )
        _prefix(init, method, row)


def _dictionary(fn, args, row):
    nested, end = body(fn)
    match end:
        case ast.Return(value=ast.Call(func=ast.Name(id=key), args=[], keywords=[]) as call):
            require(
                isinstance(nested, ast.FunctionDef)
                and identifier(key) == nested.name
                and key not in args,
                "No matching closure",
            )
        case _:
            raise ValueError("Missing activation")
    a = nested.args
    require(
        not (
            nested.type_params
            or nested.decorator_list
            or nested.returns
            or a.posonlyargs
            or a.args
            or a.vararg
            or a.kwonlyargs
            or a.kwarg
        ),
        "Open closure",
    )
    result = one(body(nested))
    require(
        isinstance(result, ast.Return) and isinstance(result.value, ast.Dict), "Unsupported return"
    )
    mapping = result.value
    keys = [
        k.value
        for k in mapping.keys
        if isinstance(k, ast.Constant) and type(k.value) is str and 0 < len(k.value) <= 64
    ]
    require(0 < len(set(keys)) == len(mapping.keys) <= 16, "Repeated or unknown dictionary key")
    params = {k: v for k, v in args.items() if k != fn.args.args[0].arg}
    require(all(scalar(v) for v in params.values()), "Unknown argument source")
    operands = {}
    for key, expr in zip(keys, mapping.values, strict=True):
        value = params[expr.id] if isinstance(expr, ast.Name) else expr
        require(scalar(value), "Not an immutable argument")
        operands[key] = dict(
            site=span(expr), expression=ast.dump(expr), origin=span(value), value=value.value
        )
    row.update(
        target=row["provider"] + "::" + ".".join([row["owner"], fn.name, nested.name]),
        activate=span(call),
        key_order=keys,
        operands=operands,
    )


def _rebuild(rev, path, sid):
    file, cls, method, args, source = fixture_activation_check._receiver(rev, path, sid)
    row = contract.common(path, sid, file, cls, method, source)
    if cls.bases:
        _base(rev, file, cls, method, row)
        return row
    items = contract.envelope(rev, path, file, cls, method, row)
    if items:
        records = []
        for stmt in items:
            a = one(stmt.names)
            records.append(
                dict(local=a.asname or a.name, target=f"{stmt.module}.{a.name}", site=span(stmt))
            )
            row["needs"].append(["dependency", stmt.module.partition(".")[0]])
        require(
            len({r["local"] for r in records} | {cls.name}) == len(items) + 1, "Overlapping imports"
        )
        row["imports"] = records
    members = [member for member in body(cls) if member is not method]
    if members:
        _prefix(one(members), method, row)
    if row["blocker"] is None:
        _dictionary(method, args, row)
        row["binding"] = source["binding"]
    return row


def _check_test(revs, paths, sid):
    result = {}
    for side in ("head", "base"):
        try:
            result[side] = _rebuild(revs[side], paths[side], sid)
        except DECLINE:
            result[side] = dict(unsupported=True)
    if any(r.get("blocker") for r in result.values()):
        return dict(status="withheld", **result)
    left, right = result["base"], result["head"]
    if "target" in left and left["target"] == right.get("target"):
        a, b = left["operands"], right["operands"]
        if tuple(a) == tuple(b):
            changed = [k for k in a if a[k]["expression"] != b[k]["expression"]]
            if changed:
                key = changed[0]
                status = "conditional" if "imports" in left or "imports" in right else "local"
                return dict(
                    status=status,
                    operation=dict(target=right["target"], key=key, base=a[key], head=b[key]),
                    **result,
                )
    return dict(status="unproved", **result)


def verify(pair, evidence, *, pins, extra, revisions):
    """Check every request, including negative results and each runner link."""
    try:
        require(evidence.keys() == {"paths", "tests", "runner"}, "Malformed receipt")
        verified = fixture_identity_check.verify(pair, evidence["paths"])
        revs = prepare(pair, verified, extra)
        digest, links = runner_evidence_check._links(
            pair, pins, evidence["runner"], extra, revisions
        )
        paths = verified["revisions"]
        tests = {sid: _check_test(revs, paths, sid) for sid in sorted(paths["head"]["requests"])}
        require(contract.equal(tests, evidence["tests"]), "Detached external boundary")
        require(
            links == {sid: canonical_hash([sid, row, digest]) for sid, row in tests.items()},
            "Missing or extra runner link",
        )
        return dict(status="verified", tests=tests, runner_sha256=digest)
    except DECLINE:
        return dict(status="unverified")
