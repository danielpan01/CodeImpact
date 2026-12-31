"""Follow one verified file request through fresh construction and closure activation."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts import call_binding, fixture_identity, fixture_identity_check, runner_evidence
from scripts import fixture_activation_contract as contract
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, method, name, span
from scripts.fixture_identity_syntax import assignment, direct, identifier, literal


def _dispatch(rev, path, sid):
    file = path["requests"][sid]["path"]
    imp, entry = body(rev.tree(file))
    require(isinstance(imp, ast.Import), "No package import")
    alias = one(imp.names)
    root = identifier(alias.name)
    local = alias.asname or root
    start, use, *_ = body(entry)
    instance = assignment(start)
    scope = audit(entry.body, local=True)
    require(
        not scope.wildcard and local not in scope.counts and local not in scope.blocked,
        "Shadowed package",
    )
    create = direct(start.value, 0)
    require(isinstance(create, ast.Attribute) and name(create.value) == local, "Unknown factory")
    require(isinstance(use, ast.Expr) and isinstance(use.value, ast.Call), "Unknown first use")
    call = use.value
    require(
        isinstance(call.func, ast.Attribute) and name(call.func.value) == instance,
        "Different receiver",
    )
    package = root + "/__init__.py"
    export = body(rev.tree(package))[0]
    require(isinstance(export, ast.ImportFrom) and export.level == 1, "No explicit re-export")
    symbol = one(export.names)
    require(symbol.name == create.attr and not symbol.asname, "Different class")
    source = root + "/" + identifier(export.module) + ".py"
    cls = one(
        n for n in rev.tree(source).body if isinstance(n, ast.ClassDef) and n.name == symbol.name
    )
    fn = method(cls, call.func.attr)
    contract.binding_inputs(fn, call)
    binding = call_binding.bind(fn, call, entry, receiver=True)
    require(binding["rejection"] is None, "First call rejected")
    args = [call.func.value, *call.args, *(kw.value for kw in call.keywords)]
    defaults = {
        tuple(span(v)): v for v in (*fn.args.defaults, *fn.args.kw_defaults) if v is not None
    }
    args.extend(defaults[tuple(i["origin"])] for i in binding["inputs"] if i["kind"] == "default")
    bound = {key: args[i] for key, i in binding["bindings"].items()}
    row = dict(
        **contract.origin(path, sid),
        import_site=span(imp),
        package=package,
        export=span(export),
        construct=span(start.value),
        binding=binding,
    )
    return source, cls, fn, bound, row


def _container(rev, path, source, cls, fn):
    # The audited constructor leaves the class default in effect. Check
    # the false branch and the context manager's first suspension explicitly.
    state = one(
        n
        for n in cls.body
        if isinstance(n, ast.AnnAssign) and name(n.target) == "_composable_node_list"
    )
    require(isinstance(state.value, ast.Constant) and state.value.value is None, "Active container")
    ctor = method(cls, "__init__")
    getter = method(cls, "in_composable_node_context")
    *prefix, closure, branch = body(fn)
    require(isinstance(branch, ast.If) and branch.test.attr == getter.name, "Unproved branch")
    block = one(branch.orelse)
    require(isinstance(block, ast.With), "No context entry")
    enter = one(block.items).context_expr
    context = method(cls, enter.func.attr)
    pause = one(n for n in ast.walk(context) if isinstance(n, ast.Yield))
    invoke = one(block.body).value
    operation = one(body(closure)).value
    mapping = one(k.value for k in operation.keywords if k.arg == "parameters")
    digest = contract.audited(rev, path, source, mapping)
    events = {
        "kind": "container",
        "digest": digest,
        "constructor": span(ctor),
        "initial": span(state),
        "prefix": [span(n) for n in prefix],
        "property": span(getter),
        "condition": span(branch.test),
        "branch": "else",
        "enter": span(enter),
        "yield": span(pause),
    }
    return closure, invoke, mapping, events


def _follow(rev, path, sid):
    source, cls, fn, bound, row = _dispatch(rev, path, sid)
    if cls.bases:
        closure, invoke, mapping, context = _container(rev, path, source, cls, fn)
    else:
        contract.plain(rev, path, row["package"], source, cls, fn)
        closure, caller = body(fn)
        result = one(body(closure))
        require(
            isinstance(caller, ast.Return) and isinstance(result, ast.Return), "No direct return"
        )
        invoke, mapping, context = caller.value, result.value, dict(kind="plain")
    require(
        isinstance(closure, ast.FunctionDef)
        and not closure.decorator_list
        and not closure.returns
        and not closure.type_params
        and not list(ast.iter_child_nodes(closure.args))
        and name(direct(invoke, 0)) == closure.name
        and identifier(closure.name) not in bound,
        "Closure not activated",
    )
    values = contract.parameters(fn, bound, bool(cls.bases))
    require(isinstance(mapping, ast.Dict) and 0 < len(mapping.keys) <= 16, "No bounded dictionary")
    operands = {}
    for key, expr in zip(mapping.keys, mapping.values, strict=True):
        field = literal(key)
        require(field not in operands and 0 < len(field) <= 64, "Duplicate or long key")
        source_value = expr if contract.scalar(expr) else values[name(expr)]
        operands[field] = dict(
            operation=span(expr),
            expression=ast.dump(expr),
            origin=span(source_value),
            value=source_value.value,
        )
    row.update(context=context, activate=span(invoke), closure=span(closure))
    target = f"{source}::{cls.name}.{fn.name}.{closure.name}"
    return target, row, operands


def _candidate(revs, paths, sid):
    left, before, a = _follow(revs["base"], paths["base"], sid)
    right, after, b = _follow(revs["head"], paths["head"], sid)
    require(left == right and list(a) == list(b), "Different definitions or key order")
    field = next(k for k in a if a[k]["expression"] != b[k]["expression"])
    return contract.claim(sid, field, left, before | a[field], after | b[field])


def propose(pair, *, extra, revisions):
    try:
        evidence = fixture_identity.propose(pair)
        paths = fixture_identity_check.verify(pair, evidence)
        revs = contract.prepare(pair, paths, extra)
        claims = {}
        for sid in paths["revisions"]["base"]["requests"]:
            try:
                claims[sid] = _candidate(revs, paths["revisions"], sid)
            except DECLINE:
                continue
        runner = runner_evidence.propose(pair, claims, extra=extra, revisions=revisions)
        require(runner is not None, "Missing runner proof")
        return dict(
            paths=evidence,
            claims=claims,
            runner=runner,
            inventory=canonical_hash(paths["revisions"]),
        )
    except DECLINE:
        return None
