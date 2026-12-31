"""Source limits and conditional alias locations for the returned-object study."""

import ast
from copy import copy

from codeimpact.real_evaluate import require
from scripts import external_constructor_contract as constructors
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_identity_syntax import identifier


def scope(rev, path, file, cls, row, previous, source, resolve):
    methods = []

    def split(rows, export, base):
        parent, product, member = resolve(rows, export, base)
        # Copying the declaration below would hide two exports of the same class.
        require(parent is not product, "Parent reused as returned class")
        definitions = body(product)
        init = one(
            f for f in definitions if isinstance(f, ast.FunctionDef) and f.name == "__init__"
        )
        extra = [f for f in definitions if f is not init]
        require(len(extra) <= 8, "Method budget")
        methods.extend(state.functions(extra, forwarding=True))
        for fn in methods:
            require(
                len(body(fn)) <= 8 and not any(isinstance(s, ast.FunctionDef) for s in body(fn)),
                "Open external method",
            )
        # Validate every other declaration above. Give the original constructor
        # validator just the initializer, retaining the original class span.
        declaration = copy(product)
        declaration.body = [init]
        return parent, declaration, member

    owners, entry, obj, calls, init, record = constructors.scope(
        rev, path, file, cls, row, previous, source, split
    )
    record["external"]["methods"] = {fn.name: span(fn) for fn in methods}
    return owners, entry, obj, calls, init, record, methods


def chained(node, env, receiver):
    """The inner call was evaluated once. Preserve its source location for the binder."""
    if receiver["kind"] != "external-object":
        raise state.Stop("different-receiver", node.func)
    token = ast.copy_location(ast.Name(id="<result>", ctx=ast.Load()), node.func.value)
    call = copy(node)
    call.func = copy(node.func)
    call.func.value = token
    return call, {**env, token.id: receiver}


def alias(row, caller, stmt, env, value):
    key = identifier(name(one(stmt.targets)))
    old = env.get(key)
    if value["kind"] != "external-object" or old and old["kind"] != "external-object":
        raise state.Stop("open-alias", stmt)
    index = state.emit(
        row, "alias", caller, stmt, local=key, source=span(stmt.value), previous=old, value=value
    )
    env[key] = dict(value, alias=index)


def _field(node, receiver, field):
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == receiver
        and node.attr == field
    )


def _region(fn, field, member):
    """A syntactic save and restore on either side of a yield is not a proved lifetime."""
    save, replace, _, pause, _, use, restore = body(fn)
    receiver = fn.args.args[0].arg
    local = name(one(save.targets))
    call = use.value
    require(
        isinstance(save, ast.Assign)
        and _field(save.value, receiver, field)
        and local != receiver
        and isinstance(replace, ast.Assign)
        and _field(one(replace.targets), receiver, field)
        and isinstance(replace.value, ast.Call)
        and isinstance(pause, ast.Expr)
        and isinstance(pause.value, ast.Yield)
        and isinstance(use, ast.Expr)
        and isinstance(call, ast.Call)
        and _field(call.func, local, member)
        and isinstance(restore, ast.Assign)
        and _field(one(restore.targets), receiver, field)
        and name(restore.value) == local,
        "Different alias sites",
    )
    return dict(
        method=fn.name,
        local=local,
        save=span(save),
        replace=span(replace),
        suspend=span(pause),
        use=span(call),
        restore=span(restore),
    )


def diagnostic(rev, old, previous):
    if not old.get("external_calls"):
        return old
    try:
        argument, result = old["external_calls"]
        file, owner = old["owner"].split("::")
        cls = one(n for n in rev.tree(file).body if isinstance(n, ast.ClassDef) and n.name == owner)
        methods = [f for f in body(cls) if isinstance(f, ast.FunctionDef) and f.args.args]
        consumer = argument["consumer"]
        call = one(
            n for n in ast.walk(cls) if isinstance(n, ast.Call) and span(n) == consumer["site"]
        )
        field = identifier(call.func.value.attr)
        member = identifier(call.func.attr)
        write = one(
            w for w in previous["prefix"] if w["field"] == field and w["kind"] == "receiver"
        )
        barrier = old["boundary"]["site"]
        require(
            write["site"][2:] <= barrier[:2] and span(one(call.args)) == argument["site"],
            "Detached dispatch",
        )
        dispatch = dict(
            field=field,
            member=member,
            site=span(call),
            write=write["site"],
            barrier=barrier,
            receiver=None,
            callee=None,
        )
        returned = result["consumer"]["field"]
        reads = []
        regions = []
        for fn in methods:
            receiver = fn.args.args[0].arg
            for stmt in body(fn):
                if isinstance(stmt, ast.Assign) and _field(stmt.value, receiver, field):
                    if isinstance(one(stmt.targets), ast.Name):
                        regions.append(_region(fn, field, member))
                if not isinstance(stmt, (ast.Assign, ast.Return)) or not _field(
                    stmt.value, receiver, returned
                ):
                    continue
                record = dict(method=fn.name, site=span(stmt), read=span(stmt.value))
                if isinstance(stmt, ast.Return):
                    reads.append(dict(record, kind="return"))
                else:
                    dest = one(stmt.targets)
                    require(
                        isinstance(dest, ast.Subscript)
                        and isinstance(dest.slice, ast.Constant)
                        and type(dest.slice.value) is str,
                        "Untracked destination",
                    )
                    reads.append(
                        dict(record, kind="mapping", mapping=name(dest.value), key=dest.slice.value)
                    )
        facts = dict(
            status="syntax-only",
            dispatch=dispatch,
            separate_scope=one(regions),
            returned_field=returned,
            reads=reads,
        )
        return dict(old, alias_sites=facts)
    except DECLINE:
        return old
