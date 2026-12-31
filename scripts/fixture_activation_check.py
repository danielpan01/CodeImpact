"""Reconstruct the invoked closure, its first edited value and its fixture caller."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts import call_binding_check, fixture_identity_check, runner_evidence_check
from scripts import fixture_activation_contract as contract
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_identity_syntax import identifier


def _receiver(rev, path, sid):
    file = path["requests"][sid]["path"]
    tree = rev.tree(file)
    entry = one(n for n in tree.body if isinstance(n, ast.FunctionDef))
    first, second, *_ = body(entry)
    match second:
        case ast.Expr(
            value=ast.Call(func=ast.Attribute(value=ast.Name(id=local), attr=key)) as call
        ):
            identifier(local)
        case _:
            raise ValueError("No direct method invocation")
    match first:
        case ast.Assign(
            targets=[ast.Name(id=obj)],
            value=ast.Call(
                func=ast.Attribute(value=ast.Name(id=module), attr=cls_name), args=[], keywords=[]
            ) as create,
        ):
            require(obj == local, "Receiver mismatch")
        case _:
            raise ValueError("Unknown receiver initialization")
    scope = audit(entry.body, local=True)
    require(
        not scope.wildcard and not scope.counts[module] and module not in scope.blocked,
        "Late binding",
    )
    imp, definition = body(tree)
    require(definition is entry and isinstance(imp, ast.Import), "Unknown fixture initialization")
    alias = one(imp.names)
    require((alias.asname or alias.name) == module, "Imported alias mismatch")
    package = identifier(alias.name) + "/__init__.py"
    export = body(rev.tree(package))[0]
    require(isinstance(export, ast.ImportFrom) and export.level == 1, "Missing export")
    item = one(export.names)
    require(item.name == cls_name and not item.asname, "Overwritten export")
    file = package.removesuffix("__init__.py") + identifier(export.module) + ".py"
    cls = one(c for c in rev.tree(file).body if isinstance(c, ast.ClassDef) and c.name == cls_name)
    method = one(f for f in cls.body if isinstance(f, ast.FunctionDef) and f.name == key)
    contract.binding_inputs(method, call)
    binding, values = call_binding_check.reconstruct(method, call, entry, receiver=True)
    require(binding["rejection"] is None, "Rejected method call")
    record = dict(
        **contract.origin(path, sid),
        import_site=span(imp),
        package=package,
        export=span(export),
        construct=span(create),
        binding=binding,
    )
    return file, cls, method, values, record


def _container(rev, path, file, cls, fn, closure):
    # Locate the call that is actually inside the with suite. A call under
    # the true branch or a function declaration alone is not an activation.
    branch = one(n for n in fn.body if isinstance(n, ast.If))
    block = one(branch.orelse)
    require(isinstance(block, ast.With), "No managed invocation")
    site = one(block.body)
    require(isinstance(site, ast.Expr), "Unsupported invocation")
    enter = one(block.items).context_expr
    members = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
    manager = members[enter.func.attr]
    pause = one(
        n.value for n in manager.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Yield)
    )
    require(
        name(one(manager.decorator_list)) == "contextmanager",
        "No context-manager binding",
    )
    getter = members[branch.test.attr]
    require(
        match(body(getter), "return self._composable_node_list is not None"),
        "Unverified context check",
    )
    initial = one(
        n
        for n in cls.body
        if isinstance(n, ast.AnnAssign) and name(n.target) == "_composable_node_list"
    )
    require(isinstance(initial.value, ast.Constant) and initial.value.value is None, "Busy context")
    send = one(body(closure)).value
    mapping = one(node.value for node in send.keywords if node.arg == "parameters")
    digest = contract.audited(rev, path, file, mapping)
    steps = {
        "kind": "container",
        "digest": digest,
        "constructor": span(members["__init__"]),
        "initial": span(initial),
        "prefix": [span(n) for n in body(fn) if n.lineno < closure.lineno],
        "property": span(getter),
        "condition": span(branch.test),
        "branch": "else",
        "enter": span(enter),
        "yield": span(pause),
    }
    return site.value, mapping, steps


def _source(rev, path, sid):
    file, cls, fn, bound, row = _receiver(rev, path, sid)
    nested = one(n for n in fn.body if isinstance(n, ast.FunctionDef))
    identifier(nested.name)
    if cls.bases:
        call, mapping, ctx = _container(rev, path, file, cls, fn, nested)
    else:
        contract.plain(rev, path, row["package"], file, cls, fn)
        define, use = body(fn)
        returned = one(body(nested))
        require(
            define is nested and isinstance(use, ast.Return) and isinstance(returned, ast.Return),
            "Unreached dictionary",
        )
        call, mapping, ctx = use.value, returned.value, dict(kind="plain")
    require(
        isinstance(call, ast.Call)
        and not (call.args or call.keywords)
        and name(call.func) == nested.name
        and nested.name not in bound,
        "Invocation does not match closure",
    )
    require(
        not (nested.type_params or nested.returns or nested.decorator_list)
        and ast.dump(nested.args)
        == ast.dump(
            ast.arguments(
                posonlyargs=[],
                args=[],
                vararg=None,
                kwonlyargs=[],
                kw_defaults=[],
                kwarg=None,
                defaults=[],
            )
        ),
        "Open closure",
    )
    require(isinstance(mapping, ast.Dict) and 1 <= len(mapping.keys) <= 16, "Not a small mapping")
    args = contract.parameters(fn, bound, bool(cls.bases))
    for key, value in zip(mapping.keys, mapping.values, strict=True):
        require(
            isinstance(key, ast.Constant) and type(key.value) is str and 0 < len(key.value) <= 64,
            "Open dictionary key",
        )
        require(
            contract.scalar(value) or isinstance(value, ast.Name) and value.id in args,
            "Unknown value",
        )
    keys = [k.value for k in mapping.keys]
    require(len(keys) == len(set(keys)), "Ambiguous dictionary")
    target = file + "::" + ".".join([cls.name, fn.name, nested.name])
    row.update(context=ctx, activate=span(call), closure=span(nested))
    return target, row, args, keys, mapping.values


def _witness(row, args, expression):
    source = args[expression.id] if isinstance(expression, ast.Name) else expression
    return dict(
        **row,
        expression=ast.dump(expression),
        operation=span(expression),
        origin=span(source),
        value=source.value,
    )


def _reconstruct(revs, paths, sid):
    new, right, params, keys, after = _source(revs["head"], paths["head"], sid)
    old, left, args, previous, before = _source(revs["base"], paths["base"], sid)
    require(new == old and keys == previous, "Incompatible dictionary alignment")
    for i, (a, b) in enumerate(zip(before, after, strict=True)):
        if ast.dump(a) != ast.dump(b):
            return contract.claim(
                sid, keys[i], old, _witness(left, args, a), _witness(right, params, b)
            )
    raise ValueError("No edited operand")


def verify(pair, evidence, *, pins, extra, revisions):
    """Check the complete set against independent archive pins. Never modify a prior order."""
    try:
        require(evidence.keys() == {"paths", "runner", "claims", "inventory"}, "Incomplete receipt")
        paths = fixture_identity_check.verify(pair, evidence["paths"])
        revs = contract.prepare(pair, paths, extra)
        detail = paths["revisions"]
        require(evidence["inventory"] == canonical_hash(detail), "Wrong fixture inventory")
        digest, links = runner_evidence_check._links(
            pair, pins, evidence["runner"], extra, revisions
        )
        candidates = {}
        tests = detail["base"]["requests"]
        for sid in sorted(tests):
            try:
                candidates[sid] = _reconstruct(revs, detail, sid)
            except DECLINE:
                continue
        proposed = evidence["claims"]
        require(
            candidates == proposed and canonical_hash(candidates) == canonical_hash(proposed),
            "Altered or missing activation evidence",
        )
        require(
            links == {sid: canonical_hash([sid, row, digest]) for sid, row in candidates.items()},
            "Runner link detached",
        )
        return dict(
            status="verified" if candidates else "no-proof",
            candidates=candidates,
            unproved=sorted(tests.keys() - candidates.keys()),
            runner_sha256=digest,
        )
    except DECLINE:
        return dict(status="unverified")
