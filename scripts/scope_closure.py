"""Distinguish selecting an unchanged closure from entering the edited alternative."""

import ast
from copy import deepcopy

from codeimpact.partial_bindings import audit, dotted
from scripts import wrapper_bindings as bindings
from scripts import wrapper_calls as calls
from scripts.formatter_bindings import code
from scripts.formatter_exports import DECLINE
from scripts.postponed_imports import require, span
from scripts.scope_body import MAX_NODES, hook, site

# Only ordinary dictionary access, an exact callback and a verified key function.
UNLOCKED = (
    """k = key(*args, **kwargs)
if k not in cache:
    cache[k] = func(*args, **kwargs)
return cache[k]""",
    """k = key(*args, **kwargs)
try:
    return cache[k]
except KeyError:
    pass
v = func(*args, **kwargs)
try:
    cache[k] = v
except ValueError:
    pass
return v""",
)


def assignment(stmt):
    require(
        isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], ast.Name)
    )
    return stmt.targets[0].id, stmt.value


def constant(expr):
    return (
        isinstance(expr, ast.Constant)
        and type(expr.value) in {int, float, str}
        or isinstance(expr, ast.Tuple)
        and all(constant(v) for v in expr.elts)
    )


def assertions(stmts, wrapper, store, key):
    distinct = set()
    require(1 <= len(stmts) <= 32)
    for stmt in stmts:
        require(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call))
        call = stmt.value
        require(len(call.args) == 2 and not call.keywords)
        expr, expected = call.args
        if dotted(call.func) in {"self.assertIn", "self.assertNotIn"}:
            require(key and dotted(expected) == store and isinstance(expr, ast.Call))
            require(dotted(expr.func) == key and len(expr.args) == 1 and not expr.keywords)
            require(constant(expr.args[0]))
            continue
        require(dotted(call.func) == "self.assertEqual")
        if dotted(expr) == wrapper + ".__wrapped__":
            require(dotted(expected) == "self.func")
            continue
        require(constant(expected) and isinstance(expr, ast.Call))
        if store and ast.unparse(expr) == f"len({store})":
            continue
        require(dotted(expr.func) == wrapper and all(constant(a) for a in expr.args))
        require(all(k.arg and constant(k.value) for k in expr.keywords))
        if store:
            require(len(expr.args) == 1 and not expr.keywords)
            arg = expr.args[0]
            require(
                isinstance(arg, ast.Constant)
                and type(arg.value) in {int, float}
                and 0 <= arg.value <= 1000
            )
            distinct.add(arg.value)
    return len(distinct)


def selection(scope, qualified, exports, modules, info):
    local, spelling, source, classes, funcs = scope
    owner, _, name = qualified.rpartition(".")
    require(not owner or owner in classes)
    namespace = classes[owner][1] if owner else funcs
    require(name in namespace)
    test = namespace[name]
    require(bindings.header(test) == ("self" if owner else "") and not test.decorator_list)
    require(sum(1 for _ in ast.walk(test)) <= MAX_NODES)
    stmts = bindings.statements(test)
    gate = None
    if not owner:
        require(stmts)
        gate, *stmts = stmts
        calls.lock_class(gate)
    require(len(stmts) >= 2)
    store = created = None
    if len(stmts) >= 3 and isinstance(stmts[1], ast.Assign):
        store, created = assignment(stmts.pop(0))
    wrapper, application = assignment(stmts.pop(0))
    names = [wrapper, *([store] if store else []), *([gate.name] if gate else [])]
    require(
        len(names) == len(set(names))
        and not set(names) & (bindings.RESERVED | {local, "self"} | funcs.keys())
    )
    require(
        isinstance(application, ast.Call)
        and not application.keywords
        and len(application.args) == 1
    )
    call = application.func
    require(isinstance(call, ast.Call) and dotted(call.func) == spelling and len(call.args) == 1)
    disabled = ast.unparse(call.args[0]) == "None"
    if disabled:
        require(
            not call.keywords
            or (
                gate
                and len(call.keywords) == 1
                and call.keywords[0].arg == "lock"
                and ast.unparse(call.keywords[0].value) == gate.name + "()"
            )
        )
    else:
        require(store and dotted(call.args[0]) == store and not call.keywords)
    callback = application.args[0]
    if owner and disabled:
        cls, members = classes[owner]
        require(not store and dotted(callback) == "self.func" and "func" in members)
        require(
            code(cls.bases) == ["unittest.TestCase"]
            and all(owner not in code(c.bases) for c, _ in classes.values())
        )
        bindings.method(
            members["func"], "self, *args, **kwargs", "return args + tuple(kwargs.items())"
        )
        sources = [dict(callback=span(members["func"]))]
    else:
        require(created is not None)
        sources = calls.receivers(classes, owner, funcs, callback, created, local, exports, modules)
    if owner:
        # Independent calls to the imported factory or arbitrary helpers fail here.
        key = None
        if info.get("key_export"):
            key = local + ".keys." + info["key_symbol"]
        distinct = assertions(stmts, wrapper, store, key)
        # A miss on a positive, full mapping could call arbitrary eviction
        # methods. At zero capacity the proved setter raises before eviction.
        for receiver in sources:
            capacity = receiver.get("capacity")
            require(capacity in (None, 0) or distinct <= capacity)
            receiver["distinct_bound"] = distinct
    else:
        require(len(stmts) == 1 and isinstance(stmts[0], ast.Assert) and not stmts[0].msg)
        expr = stmts[0].test
        require(
            isinstance(expr, ast.Compare)
            and len(expr.ops) == 1
            and isinstance(expr.ops[0], ast.Eq)
            and constant(expr.comparators[0])
            and isinstance(expr.left, ast.Call)
            and dotted(expr.left.func) == wrapper
            and len(expr.left.args) == 1
            and constant(expr.left.args[0])
            and not expr.left.keywords
        )
    return dict(
        binding=span(source),
        test=span(test),
        application=span(call),
        receivers=sources,
        branch="cache is None" if disabled else "lock is None",
    )


def proof(snap, path, ids, changed):
    """One ownership audit for this exact revision, confined to this call."""
    found = {}
    root, init, exports, modules = bindings.package(snap, path)
    require(
        not any(
            p.removesuffix(".py").split("/")[-1] in {"operator", "abc", "builtins"}
            for p in snap.files
        )
    )
    # Additional edits may occur in a never-imported sibling. Every loaded
    # module, including this one, must pass the closed package initializer.
    require(not (modules.keys() & (changed.keys() - {path})))
    clients = sorted({sid.split("::")[0] for sid in ids})
    for public, (origin, fn, export) in sorted(exports.items()):
        if origin != path or fn.name not in changed[path]:
            continue
        try:
            info = calls.factory(modules, path, fn)
            info["key_symbol"] = dotted(fn.args.defaults[0])
            info["key_export"] = info["key_module"] != path
            if info["key_export"]:
                origin, token, _ = modules[path]["links"][info["key_symbol"]]
                require(
                    origin == init.removesuffix("__init__.py") + "keys.py"
                    and token.name == info["key_symbol"]
                    and "keys" not in audit(ast.parse(snap.files[init]).body).counts
                )
            require(info["key_symbol"] not in {"cache", "key", "lock", "functools"})
        except DECLINE:
            continue
        # Compare the whole factory except the mutually exclusive locked
        # function body. This also protects the headers and the other returns.
        copy = deepcopy(fn)
        dec = bindings.statements(copy)[0]
        decision = bindings.statements(dec)[0]
        other = decision.orelse[0]
        disabled, unlocked, locked = decision.body[0], other.body[0], other.orelse[0]
        require(code(disabled.body) == ["return func(*args, **kwargs)"])
        require(any(code(unlocked.body) == code(ast.parse(src).body) for src in UNLOCKED))
        require(
            not {fn.name, dec.name, locked.name} & {"func", "key", "cache", "lock", "functools"}
        )
        locked.body = []
        # The AST stays private. Only the serialized skeleton and new source
        # facts leave this revision. Reconstruction calls this function anew.
        skeleton = ast.dump(copy)
        for client in clients:
            if client in modules:
                continue
            try:
                tree = ast.parse(snap.files[client])
                require(not any(hook(name) for name in audit(tree.body).counts))
                require(sum(1 for _ in ast.walk(tree)) <= MAX_NODES)
                scope = calls.client(snap, client, root, public, modules)
            except DECLINE:
                continue
            for sid in ids:
                if sid.split("::")[0] != client or sid in found:
                    continue
                try:
                    selected = selection(scope, sid.split("::")[1], exports, modules, info)
                except DECLINE:
                    continue
                branch = disabled if selected["branch"] == "cache is None" else unlocked
                data = dict(
                    **selected,
                    export=site(init, export),
                    definition=site(path, fn),
                    selected=site(path, branch),
                    excluded=site(path, locked),
                    edit=[path, *info["operation"]["site"]],
                    imports=sorted(modules),
                )
                for key in ("test", "binding", "application"):
                    data[key] = [client, *data[key]]
                found[sid] = (skeleton, data)
    return found


def excluded(pair, path, ids, changed):
    before = proof(pair.base, path, ids, changed)
    if not before:
        return {}
    after = proof(pair.head, path, sorted(before), changed)
    out = {}
    for sid, (new, b) in after.items():
        old, a = before[sid]
        if old == new and a["branch"] == b["branch"]:
            out[sid] = dict(before=a, after=b)
    return out
