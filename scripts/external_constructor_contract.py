"""Bounds and records for a plain external class alongside the pinned fixture parent."""

import ast
from copy import copy

from codeimpact.real_evaluate import require
from scripts import dependency_lifecycle_contract as lifecycle
from scripts import receiver_state_contract as state
from scripts import scalar_conversion_contract as scalars
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.external_activation_contract import outside
from scripts.fixture_activation_contract import scalar
from scripts.fixture_identity_syntax import identifier


def _initializer(cls):
    require(
        not (cls.bases or cls.type_params or cls.keywords or cls.decorator_list), "Open allocation"
    )
    fn = one(body(cls))
    require(
        isinstance(fn, ast.FunctionDef)
        and fn.name == "__init__"
        and not (fn.decorator_list or fn.type_params or fn.returns),
        "Open initializer",
    )
    a = fn.args
    params = [*a.args, *a.kwonlyargs]
    if a.kwarg:
        params.append(a.kwarg)
    require(
        not (a.posonlyargs or a.vararg)
        and len(a.defaults) < len(a.args)
        and len({p.arg for p in params}) == len(params) <= 9
        and all(identifier(p.arg) and p.annotation is None for p in params)
        and all(d is None or scalar(d) for d in [*a.defaults, *a.kw_defaults])
        and 1 <= len(body(fn)) <= 8,
        "Constructor signature",
    )
    receiver = a.args[0].arg
    for stmt in body(fn):
        if isinstance(stmt, ast.Pass):
            continue
        require(isinstance(stmt, ast.Assign), "Open constructor body")
        dst = one(stmt.targets)
        require(
            isinstance(dst, ast.Attribute) and name(dst.value) == receiver and identifier(dst.attr),
            "Foreign constructor write",
        )
        expr = stmt.value
        require(
            scalar(expr)
            or isinstance(expr, ast.Name)
            or (
                isinstance(expr, ast.Subscript)
                and a.kwarg
                and name(expr.value) == a.kwarg.arg
                and isinstance(expr.slice, ast.Constant)
            ),
            "Open constructor expression",
        )
    return fn


def scope(rev, path, file, cls, row, previous, source, resolve):
    owners, entry, obj, calls, imports = state.frame(rev, path, file, cls, row, forwarding=True)
    base = one(n for n in imports if span(n) == previous["base"]["site"])
    parent_name = state.parent_import(cls, base, previous)
    stmt = one(n for n in imports if n is not base)
    alias = one(stmt.names)
    local = identifier(alias.asname or alias.name)
    root, files = source["root"], source["files"]
    require(
        root == previous["binding"]["root"]
        and local not in {parent_name, cls.name, "super"}
        and (
            (isinstance(stmt, ast.Import) and alias.name == root)
            or (isinstance(stmt, ast.ImportFrom) and not stmt.level and stmt.module == root)
        ),
        "Different dependency",
    )
    public = None if isinstance(stmt, ast.Import) else identifier(alias.name)
    path = root + ".py"
    export = None
    if len(files) == 2:
        export = one(lifecycle.parse(files[root + "/__init__.py"]))
        require(
            isinstance(export, ast.ImportFrom) and export.level == 1 and len(export.names) == 2,
            "Open publication",
        )
        module = identifier(export.module)
        path = root + "/" + module + ".py"
    rows = lifecycle.parse(files[path])
    require(
        len(rows) == 2
        and all(isinstance(n, ast.ClassDef) and identifier(n.name) for n in rows)
        and rows[0].name != rows[1].name,
        "Competing providers",
    )
    parent, product, member = resolve(rows, export, one(base.names).name)
    require(
        not parent.bases
        and parent is not product
        and public in (None, member)
        and previous["target"] == root + "." + one(base.names).name,
        "Wrong export",
    )
    owners.append((path + "::" + parent.name, state.members(parent)))
    init = _initializer(product)
    record = state.record(row, owners, previous)
    record["external"] = dict(
        alias=local,
        member=member,
        direct=public is not None,
        public=root + "." + member,
        import_site=span(stmt),
        export=span(export) if export else None,
        class_id=path + "::" + product.name,
        definition=span(product),
        initializer=span(init),
        source_sha256=record["binding"]["files"][path],
    )
    return owners, entry, obj, calls, init, record


def implicit(call):
    """Use the class expression as the site of the synthetic receiver slot."""
    node = copy(call)
    node.func = ast.copy_location(
        ast.Attribute(value=call.func, attr="__init__", ctx=ast.Load()), call.func
    )
    return node


def result(key, call, allocation):
    return dict(kind="external-object", class_id=key, allocation=allocation, origin=span(call))


def assumptions(row):
    scalars.assumptions(row)
    if "needs" in row and any("external" in row[side] for side in state.SIDES):
        row["needs"].append(
            ["allocation", "The selected class uses standard allocation and initialization."]
        )
    return row


def _route(tree, owner, old):
    """Locate the consumer and the separate return, only along the earlier verified route."""
    cls = one(n for n in body(tree) if isinstance(n, ast.ClassDef) and n.name == owner)
    methods = [n for n in body(cls) if isinstance(n, ast.FunctionDef)]
    ctor = one(n for n in methods if n.name == "__init__")
    first, second = old["forwarding"]
    start, dest = (
        one(f for f in methods if f.args.kwarg and span(f.args.kwarg) == item["parameter"])
        for item in (first, second)
    )
    assignment = one(
        s for s in body(ctor) if isinstance(s, ast.Assign) and span(s.value) == first["input"]
    )
    field = one(assignment.targets)
    statement, returned = body(dest)
    outer = statement.value
    nested = one(outer.args)
    other = returned.value
    require(
        isinstance(field, ast.Attribute)
        and name(field.value) == ctor.args.args[0].arg
        and isinstance(returned, ast.Return)
        and isinstance(other, ast.Call)
        and not other.keywords
        and name(one(other.args)) == dest.args.args[1].arg
        and span(nested) == old["projection"]["site"]
        and span(outer) == old["plans"][-1]["site"]
        and ast.unparse(nested.func) == old["projection"]["target"]
        and isinstance(outer.func, ast.Attribute)
        and span(body(start)[-1].value) == second["input"],
        "Detached consumers",
    )
    consumers = (
        dict(kind="argument", callee=ast.unparse(outer.func), site=span(outer), index=0),
        dict(
            kind="field",
            field=identifier(field.attr),
            assignment=span(assignment),
            returns=[span(returned), span(body(start)[-1])],
        ),
    )
    return dest, (nested, other), consumers


def diagnostic(rev, old, previous, lookup):
    """An import path identifies a candidate only. No execution, signature or object follows."""
    projection = old.get("projection", {})
    if projection.get("status") != "conditional":
        return old
    try:
        file, owner = old["owner"].split("::")
        tree = rev.tree(file)
        scalars.closed(tree)
        fn, calls, consumers = _route(tree, owner, old)
        declaration = previous["declaration"]
        items = []
        for call, consumer in zip(calls, consumers, strict=True):
            require(isinstance(call.func, ast.Attribute), "Unknown target")
            key = name(call.func.value)
            stmt, alias = lookup(tree, fn, key)
            require(
                not stmt.level
                and outside(rev, stmt.module) == declaration["name"]
                and stmt.lineno < fn.lineno,
                "Unrelated import",
            )
            items.append(
                dict(
                    status="import-only",
                    declaration=declaration,
                    import_site=span(stmt),
                    candidate=".".join(
                        (stmt.module, identifier(alias.name), identifier(call.func.attr))
                    ),
                    site=span(call),
                    callable_site=span(call.func),
                    positional=projection["positional"],
                    keywords=projection["keywords"] if call.keywords else [],
                    binding=None,
                    object=None,
                    consumer=consumer,
                )
            )
        return dict(old, external_calls=items)
    except DECLINE:
        return old
