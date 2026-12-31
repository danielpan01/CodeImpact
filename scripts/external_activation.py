"""Follow constructor writes until the first outside exposure, then stop that path."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import require
from scripts import external_activation_contract as contract
from scripts import (
    fixture_activation,
    fixture_activation_contract,
    fixture_identity,
    fixture_identity_check,
    runner_evidence,
)
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_activation_contract import scalar
from scripts.fixture_identity_syntax import direct, identifier, literal


def _value(expr, receiver, values):
    if scalar(expr):
        return dict(kind="scalar", value=expr.value, origin=span(expr))
    if isinstance(expr, ast.Name) and expr.id == receiver:
        return dict(kind="receiver", origin=span(expr))
    require(isinstance(expr, ast.Attribute) and name(expr.value) == receiver, "Unknown operand")
    return dict(values[expr.attr], read=span(expr))


def _initialize(cls, method, fn, imports, row):
    receiver = contract.initializer(fn)
    row["initializer"] = span(fn)
    fields = {}
    for stmt in body(fn):
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Assign):
            dest = one(stmt.targets)
            require(
                isinstance(dest, ast.Attribute)
                and name(dest.value) == receiver
                and identifier(dest.attr) != method.name,
                "Method replacement",
            )
            value = _value(stmt.value, receiver, fields)
            row["writes"].append(dict(field=dest.attr, site=span(stmt), **value))
            fields[dest.attr] = value
            continue
        require(isinstance(stmt, ast.Expr), "Unknown constructor action")
        call = stmt.value
        if row["base"]:
            require(match([stmt], "super().__init__()"), "Unresolved base dispatch")
            row["blocker"] = contract.exposure(row["base"]["target"] + ".__init__", call)
            return
        require(
            isinstance(call, ast.Call) and not call.keywords and len(call.args) <= 8, "Open call"
        )
        local = name(call.func)
        require(local != receiver and local != cls.name, "Shadowed external")
        target = imports[local]
        args = [_value(n, receiver, fields) for n in call.args]
        row["calls"].append(dict(target=target, site=span(call), arguments=args))
        if any(n["kind"] == "receiver" for n in args):
            row["blocker"] = contract.exposure(target, call)
            return
        # Even immutable text could be a project path or a callback name.
        require(not any(isinstance(n["value"], str) for n in args), "Possible name or path")
        if len(row["calls"]) == 1:
            row["needs"].append(["isolation", contract.ISOLATION])
        row["needs"].append(["external", target])


def _outside_base(rev, file, cls, method, row):
    # This is diagnostic only. Even an apparent super call cannot establish
    # that the external allocator or initializer preserves ordinary lookup.
    key = name(one(cls.bases))
    tree = rev.tree(file)
    scope = audit(tree.body)
    require(
        not scope.wildcard and scope.counts[key] == 1 and not scope.counts["super"],
        "Unresolved external base",
    )
    stmt, alias = one(
        (s, a)
        for s in tree.body
        if isinstance(s, ast.ImportFrom) and not s.level and s.lineno < cls.lineno
        for a in s.names
        if (a.asname or a.name) == key
    )
    root = contract.outside(rev, stmt.module)
    target = stmt.module + "." + alias.name
    row["needs"].append(["dependency", root])
    row["base"] = dict(target=target, site=span(stmt), use=span(cls.bases[0]))
    row["blocker"] = dict(reason="external-construction", target=target, site=row["construct"])
    init = [s for s in cls.body if isinstance(s, ast.FunctionDef) and s.name == "__init__"]
    if init:
        fn = one(init)
        scope = audit(fn.body, local=True)
        require(not scope.counts["super"] and contract.initializer(fn) != "super", "Shadowed super")
        _initialize(cls, method, fn, {}, row)
    return row


def _closure(fn, values, row):
    nested, use = body(fn)
    require(
        isinstance(nested, ast.FunctionDef)
        and not (
            nested.decorator_list
            or nested.returns
            or nested.type_params
            or list(ast.iter_child_nodes(nested.args))
        )
        and identifier(nested.name) not in values,
        "Unbound closure",
    )
    require(
        isinstance(use, ast.Return) and name(direct(use.value, 0)) == nested.name, "No invocation"
    )
    result = one(body(nested))
    require(
        isinstance(result, ast.Return)
        and isinstance(result.value, ast.Dict)
        and 0 < len(result.value.keys) <= 16,
        "Unsupported operation",
    )
    row["target"] = f"{row['provider']}::{row['owner']}.{fn.name}.{nested.name}"
    row["activate"] = span(use.value)
    row["operands"] = {}
    params = fixture_activation_contract.parameters(fn, values, False)
    for k, v in zip(result.value.keys, result.value.values, strict=True):
        key = literal(k)
        require(0 < len(key) <= 64 and key not in row["operands"], "Ambiguous key")
        source = v if scalar(v) else params[name(v)]
        row["operands"][key] = dict(
            expression=ast.dump(v), site=span(v), origin=span(source), value=source.value
        )
    row["key_order"] = list(row["operands"])


def _forward(rev, path, sid):
    file, cls, fn, values, call = fixture_activation._dispatch(rev, path, sid)
    row = contract.common(path, sid, file, cls, fn, call)
    if cls.bases:
        return _outside_base(rev, file, cls, fn, row)
    imports = {}
    for stmt in contract.envelope(rev, path, file, cls, fn, row):
        alias = one(stmt.names)
        local = alias.asname or alias.name
        require(local not in imports and local != cls.name, "Duplicate import")
        imports[local] = stmt.module + "." + alias.name
        row["needs"].append(["dependency", stmt.module.split(".")[0]])
        row.setdefault("imports", []).append(
            dict(local=local, target=imports[local], site=span(stmt))
        )
    for member in body(cls):
        if member.name == "__init__":
            _initialize(cls, fn, member, imports, row)
    if not row["blocker"]:
        row["binding"] = call["binding"]
        _closure(fn, values, row)
    return row


def record(left, right):
    """Serialize only bilateral activation evidence. Exposure always takes precedence."""
    if left.get("blocker") or right.get("blocker"):
        status = "withheld"
    elif "operands" not in left or "operands" not in right:
        status = "unproved"
    else:
        a, b = left["operands"], right["operands"]
        if left["target"] == right["target"] and list(a) == list(b):
            for key in a:
                if a[key]["expression"] != b[key]["expression"]:
                    external = any(side["needs"] != contract.ENTRY for side in (left, right))
                    return dict(
                        status="conditional" if external else "local",
                        base=left,
                        head=right,
                        operation=dict(target=left["target"], key=key, base=a[key], head=b[key]),
                    )
        status = "unproved"
    return dict(status=status, base=left, head=right)


def propose(pair, *, extra, revisions):
    try:
        paths = fixture_identity.propose(pair)
        verified = fixture_identity_check.verify(pair, paths)
        revs = fixture_activation_contract.prepare(pair, verified, extra)
        tests = {}
        for sid in verified["revisions"]["base"]["requests"]:
            sides = []
            for side, rev in revs.items():
                try:
                    sides.append(_forward(rev, verified["revisions"][side], sid))
                except DECLINE:
                    sides.append(dict(unsupported=True))
            tests[sid] = record(*sides)
        runner = runner_evidence.propose(pair, tests, extra=extra, revisions=revisions)
        require(runner is not None, "Missing runner")
        return dict(paths=paths, tests=tests, runner=runner)
    except DECLINE:
        return None
