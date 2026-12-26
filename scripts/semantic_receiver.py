"""Guard inherited stored bindings and prove simple fresh return identities."""

import ast

from codeimpact.analyzer import Index
from codeimpact.call_arguments import Query
from scripts import receiver_methods
from scripts.argument_syntax import DECLINE, body, clean, guard, one, site
from scripts.semantic_core import DECORATORS, SIDES, Binding, Context, Revision, literal, private

SPECIAL = {
    "__new__",
    "__get__",
    "__set__",
    "__delete__",
    "__set_name__",
    "__init_subclass__",
    "__getattr__",
    "__getattribute__",
    "__setattr__",
    "__delattr__",
    "__class__",
    "__slots__",
}


def header(fn):
    guard(isinstance(fn, ast.FunctionDef) and not fn.type_params)
    args = fn.args
    guard(not any(private(a.arg) for a in [*args.args, *args.kwonlyargs]))
    guard(not (args.vararg or args.kwarg or args.posonlyargs))
    guard(all(literal(x) for x in [*args.defaults, *args.kw_defaults] if x is not None))
    for root in [fn.returns, *(a.annotation for a in [*args.args, *args.kwonlyargs])]:
        if root:
            for sub in ast.walk(root):
                if isinstance(sub, ast.Subscript):
                    guard(
                        isinstance(sub.value, ast.Name)
                        and sub.value.id in {"Set", "Union", "Tuple"}
                    )
            guard(
                all(
                    isinstance(n, (ast.Name, ast.Constant, ast.Load, ast.Subscript, ast.Tuple))
                    for n in ast.walk(root)
                )
            )
    guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)))


def plain(cls):
    guard(
        isinstance(cls, ast.ClassDef)
        and not (cls.bases or cls.keywords or cls.type_params or cls.decorator_list)
    )
    methods = {}
    for fn in body(cls):
        header(fn)
        guard(
            not private(fn.name) and fn.name not in SPECIAL | DECORATORS and fn.name not in methods
        )
        if fn.decorator_list:
            decorator = one(fn.decorator_list)
            guard(
                isinstance(decorator, ast.Name) and decorator.id in {"classmethod", "staticmethod"}
            )
        methods[fn.name] = fn
    return methods


def unshadowed(rev, path):
    names = rev.names(path)
    guard(not names.wildcard and DECORATORS.isdisjoint(names.counts.keys() | names.blocked))


def safe(pair, sid, target):
    """Recheck the actual stored entry and target, before accepting a #175 addition."""
    try:
        sides = []
        for _, key in SIDES:
            snap = getattr(pair, key)
            facts = receiver_methods.trace(snap, sid, target)
            rev = Revision(snap)
            path, qual = target.split("::")
            name, inner = qual.split(".")
            unshadowed(rev, path)
            guard("__test__" not in rev.names(sid.partition("::")[0]).counts)
            methods = plain(rev.definition(path + "::" + name))
            entry = facts["path"][1].split(".")[-1]
            guard(all(k in methods and not private(k) for k in (inner, entry)))
            for file in sorted({b[0] for b in facts["bindings"]}):
                unshadowed(rev, file)
                typing = {
                    a.name
                    for n in rev.tree(file).body
                    if isinstance(n, ast.ImportFrom) and n.module == "typing" and not n.level
                    for a in n.names
                    if not a.asname
                }
                for stmt in body(rev.tree(file)):
                    if isinstance(stmt, ast.FunctionDef):
                        header(stmt)
                    if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Subscript):
                        guard(stmt.value.value.id in typing & {"Set", "Union", "Tuple"})
                    if isinstance(stmt, ast.Assign):
                        guard(all(isinstance(t, ast.Name) for t in stmt.targets))
                        guard(
                            isinstance(
                                stmt.value,
                                (ast.Lambda, ast.Attribute, ast.Name, ast.Constant, ast.Subscript),
                            )
                        )
                        guard(
                            not any(
                                isinstance(n, (ast.NamedExpr, ast.Call))
                                for n in ast.walk(stmt.value)
                                if not isinstance(stmt.value, ast.Lambda)
                            )
                        )
                for node in rev.walk(file):
                    if isinstance(node, ast.arg) and node.annotation:
                        for sub in ast.walk(node.annotation):
                            if isinstance(sub, ast.Subscript):
                                guard(
                                    sub.value.id in typing
                                    and rev.names(file).counts[sub.value.id] == 1
                                )
            rev.check_writes({name, inner, entry, *DECORATORS})
            sides.append((facts["path"], facts["receiver"], facts["input"]))
        return sides[0] == sides[1]
    except DECLINE:
        return False


def closed(rev, names):
    """Small passive package. Avoid effects from dynamic collection and eager headers."""
    rev.check_writes(names | DECORATORS)
    for path in rev.modules.values():
        guard(not path.endswith("conftest.py"))
        unshadowed(rev, path)
        scope = rev.names(path)
        guard(
            not scope.blocked
            and not {"pytestmark", "pytest_plugins", "__test__"} & scope.counts.keys()
        )
        guard(all(v == 1 for v in scope.counts.values()))
        for v in rev.walk(path):
            if isinstance(v, ast.arg) and v.annotation:
                guard(isinstance(v.annotation, (ast.Name, ast.Constant)))
            if isinstance(v, ast.FunctionDef) and v.returns:
                guard(isinstance(v.returns, (ast.Name, ast.Constant)))
        for n in body(rev.tree(path)):
            if isinstance(n, ast.ClassDef):
                plain(n)
            elif isinstance(n, ast.FunctionDef):
                header(n)
                guard(
                    not n.decorator_list
                    and not n.name.startswith(("pytest_", "setup_", "teardown_"))
                )
            elif isinstance(n, ast.Import):
                guard(
                    all(
                        (a.name in ("math", "typing", "os", "sys") and a.name not in rev.modules)
                        or (
                            a.name in rev.modules
                            and "." not in a.name
                            and a.name not in {"math", "typing", "os", "sys"}
                        )
                        for a in n.names
                    )
                )
            elif isinstance(n, ast.ImportFrom):
                for a in n.names:
                    rev.binding(path, a.asname or a.name)
            else:
                guard(isinstance(n, ast.Assign) and isinstance(one(n.targets), ast.Name))
                if not literal(n.value):
                    b = rev.binding(path, n.targets[0].id)
                    if b.attribute:
                        guard(b.attribute in plain(b.definition) and not private(b.attribute))


def arguments(fn, call, prefix):
    guard(len(call.args) + len(call.keywords) <= 12)
    guard(all(literal(v) for v in [*call.args, *(k.value for k in call.keywords)]))
    guard(
        all(k.arg for k in call.keywords)
        and len({k.arg for k in call.keywords}) == len(call.keywords)
    )
    return Query(Index(), set()).bind(
        fn.name,
        fn,
        [*prefix, *(a.value for a in call.args)],
        {k.arg: k.value.value for k in call.keywords},
    )


def make(fn, owner, call, methods):
    deco = one(fn.decorator_list).id if fn.decorator_list else None
    classmethod = deco == "classmethod"
    args = arguments(fn, call, [owner] if classmethod else [])
    name = fn.args.args[0].arg if classmethod else owner
    if not classmethod:
        guard(owner not in args)
    clean(fn, {name})
    *prefix, ret = body(fn)
    guard(isinstance(ret, ast.Return))
    value = ret.value
    if prefix:
        stmt = one(prefix)
        guard(isinstance(stmt, ast.Assign) and one(stmt.targets).id == value.id)
        value = stmt.value
    guard(
        isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == name
    )
    guard(not value.args and not value.keywords)
    if "__init__" in methods:
        init = methods["__init__"]
        guard(not init.decorator_list and ast.unparse(init.args) == "self")
        for op in body(init):
            if isinstance(op, ast.Pass):
                continue
            guard(isinstance(op, ast.Assign) and literal(op.value))
            field = one(op.targets)
            guard(
                field.value.id == "self"
                and field.attr not in methods
                and not field.attr.startswith("__")
            )
    return value, ret


def resolve(rev, sid, target):
    path, name = sid.split("::")
    src, qual = target.split("::")
    owner, method = qual.split(".")
    guard("." not in name and not private(method))
    test = rev.definition(sid)
    guard(isinstance(test, ast.FunctionDef) and not ast.unparse(test.args))
    first, *rest = body(test)
    guard(isinstance(first, ast.Assign) and 1 <= len(rest) <= 8)
    call = first.value
    guard(isinstance(call, ast.Call))
    if isinstance(call.func, ast.Name):
        root = call.func.id
        binding = rev.binding(path, root)
    else:
        guard(isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name))
        root = call.func.value.id
        stmt, mod = one(
            (n, a.name)
            for n in rev.tree(path).body
            if isinstance(n, ast.Import)
            for a in n.names
            if (a.asname or a.name) == root
        )
        guard(mod + "." + call.func.attr not in rev.modules)
        sub = rev.binding(rev.modules[mod], call.func.attr)
        binding = Binding(
            sub.file, sub.definition, sub.attribute, (tuple(site(path, stmt)), *sub.links)
        )
    clean(test, {root})
    guard(binding.file == src)
    methods = plain(rev.definition(src + "::" + owner))
    if isinstance(binding.definition, ast.FunctionDef):
        factory = binding.definition
        guard(not binding.attribute and not factory.decorator_list)
        identity = src + "::" + factory.name
    else:
        guard(
            binding.definition.name == owner
            and binding.attribute
            and not private(binding.attribute)
        )
        factory = methods[binding.attribute]
        guard(factory.decorator_list)
        identity = src + "::" + owner + "." + factory.name
    closed(rev, {name, owner, method, factory.name, root})
    value, ret = make(factory, owner, call, methods)
    aliases = {one(first.targets).id}
    for item in rest[:-1]:
        guard(isinstance(item, ast.Assign) and item.value.id in aliases)
        new = one(item.targets).id
        guard(new not in aliases)
        aliases.add(new)
    use = rest[-1]
    guard(isinstance(use, (ast.Expr, ast.Assert)))
    invoke = use.value if isinstance(use, ast.Expr) else use.test
    guard(
        isinstance(invoke, ast.Call)
        and invoke.func.value.id in aliases
        and invoke.func.attr == method
    )
    writer = methods[method]
    guard(not writer.decorator_list and len(writer.args.args) > 0)
    arguments(writer, invoke, [owner])
    op = one(body(writer))
    guard(isinstance(op, (ast.Assign, ast.Return, ast.Expr, ast.Raise)))
    return dict(
        path=[sid, target],
        hops=[dict(call=site(path, invoke), target=site(src, writer))],
        factory=identity,
        receiver=src + "::" + owner,
        operation=site(src, op),
        sites=[
            *[list(x) for x in binding.links],
            site(path, call),
            site(src, value),
            site(src, ret),
            site(path, invoke),
            site(src, op),
        ],
        outcome="method entry on the returned instance",
    ), ast.dump(op)


def returned(pair, sid, target, *, cold=False, context=None):
    try:
        ctx = context or Context(pair, cold=cold)
        (a, x), (b, y) = (resolve(ctx.revision(key), sid, target) for _, key in SIDES)
        guard(x != y and a["factory"] == b["factory"] and a["receiver"] == b["receiver"])
        return dict(before=a, after=b)
    except DECLINE:
        return {}
