"""Offline constructor admission. A call and a guard have different terminals."""

import ast

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import constructor_contract as spec
from scripts import prism_effects
from scripts.atlas_core import DECLINE, body, only, span
from scripts.horizon_scope import bound_names
from scripts.prism_reach import bind, literal


def admit(pair, change):
    """Select just one changed instance call wrapped by a field guard."""
    path = change["path"]
    file, qual = change["symbol"].split("::")
    owner, name = qual.split(".")
    require(
        name == "__init__"
        and file == path
        and change["status"] == "modified"
        and not is_test_file(path),
        "Not a modified constructor",
    )
    units = []
    for side, slot in spec.SIDES:
        trees = spec.syntax(getattr(pair, side).files)
        root = trees[path]
        spec.declarations(root, True)
        cls = only(c for c in body(root) if isinstance(c, ast.ClassDef) and c.name == owner)
        ctor = only(f for f in body(cls) if f.name == name)
        require(
            not ctor.decorator_list
            and ctor.args.args
            and len(ctor.args.defaults) < len(ctor.args.args)
            and change[slot] == dict(line=ctor.lineno, end_line=ctor.end_lineno),
            "Wrong declaration",
        )
        spec.synchronous(ctor)
        units.append((trees, cls, ctor))
    left, right = [body(u[2]) for u in units]
    i = only(
        k for k, (a, b) in enumerate(zip(left, right, strict=True)) if ast.dump(a) != ast.dump(b)
    )
    require(
        i <= 16
        and isinstance(left[i], ast.Expr)
        and isinstance(left[i].value, ast.Call)
        and isinstance(right[i], ast.If)
        and not right[i].orelse
        and ast.dump(only(right[i].body)) == ast.dump(left[i]),
        "Unsupported edit",
    )
    call, guard = left[i].value, right[i].test
    for _, cls, ctor in units:
        receiver = ctor.args.args[0].arg
        require(
            all(
                isinstance(n, ast.Attribute)
                and isinstance(n.value, ast.Name)
                and n.value.id == receiver
                and spec.valid(n.attr)
                for n in (guard, call.func)
            )
            and not (call.args or call.keywords),
            "Unknown receiver",
        )
        helper = only(m for m in body(cls) if m.name == call.func.attr)
        require(not helper.decorator_list and len(helper.args.args) == 1, "Unknown bound method")
        spec.synchronous(helper)
    require(ast.dump(units[0][2].args) == ast.dump(units[1][2].args), "Changed signature")
    return units, i


def imports(trees, path, owner, test):
    module = path.removesuffix(".py").replace("/", ".")
    package, _, leaf = module.rpartition(".")
    # Discover the published symbols, enforcing a single, explicit export.
    public = {(module, owner.name): []}
    for p, tree in trees.items():
        if p in (test, path) or not body(tree):
            continue
        n = only(body(tree))
        require(
            package
            and p == path.rsplit("/", 1)[0] + "/__init__.py"
            and isinstance(n, ast.ImportFrom)
            and (n.level, n.module) in {(1, leaf), (0, module)},
            "Unknown package initialization",
        )
        a = only(n.names)
        key = a.asname or a.name
        require(a.name == owner.name and spec.valid(key) and key != leaf, "Child collision")
        public[package, key] = [spec.link(p, n)]
    env = {}
    for n in body(trees[test]):
        if isinstance(n, ast.ImportFrom) and n.module != "datetime":
            a = only(n.names)
            env[a.asname or a.name] = [spec.link(test, n)] + public[n.module, a.name]
        elif isinstance(n, ast.Assign):
            env[n.targets[0].id] = [spec.link(test, n)] + env[n.value.id]
    return env


def argument_value(expr, values):
    if isinstance(expr, ast.Name):
        return values[expr.id]
    require(spec.scalar(expr), "Unknown literal")
    return literal(expr)


def trace(unit, path, sid, index, side, identity):
    trees, cls, ctor = unit
    test, key = sid.split("::")
    spec.inventory(trees, path, test)
    aliases = imports(trees, path, cls, test)
    fn = only(f for f in body(trees[test]) if isinstance(f, ast.FunctionDef) and f.name == key)
    require(not fn.decorator_list and not fn.args.args, "Framework setup")
    spec.synchronous(fn)
    local = bound_names(fn)
    for word in local:
        aliases.pop(word, None)
    os_ready = "os" not in local and any(
        isinstance(n, ast.Import) and any(a.name == "os" for a in n.names) for n in trees[test].body
    )
    values = {}
    prefix = []
    for stmt in body(fn)[:9]:
        require(isinstance(stmt, (ast.Assign, ast.Expr)), "Unresolved control flow")
        expr = stmt.value
        if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name):
            chain = aliases[expr.func.id]
            call = expr
            break
        require(
            isinstance(stmt, ast.Assign) and isinstance(only(stmt.targets), ast.Name),
            "Unverified prefix",
        )
        dest = stmt.targets[0].id
        require(dest not in aliases and dest not in values, "Rebinding")
        if isinstance(expr, ast.Name) and expr.id in aliases:
            aliases[dest] = [spec.link(test, stmt)] + aliases[expr.id]
        elif isinstance(expr, ast.Call):
            require(
                os_ready
                and ast.unparse(expr.func) == "os.path.join"
                and not expr.keywords
                and 1 <= len(expr.args) <= 8
                and all(spec.scalar(x) and type(x.value) is str for x in expr.args),
                "Unsupported call",
            )
            values[dest] = dict(join=[x.value for x in expr.args])
        else:
            values[dest] = argument_value(expr, values)
        prefix.append(span(stmt))
    else:
        raise ValueError("No direct construction")
    require(
        all(k.arg for k in call.keywords)
        and len({k.arg for k in call.keywords}) == len(call.keywords),
        "Unknown arguments",
    )
    bound = bind(
        ctor,
        [object()] + [argument_value(n, values) for n in call.args],
        {k.arg: argument_value(k.value, values) for k in call.keywords},
    )
    receiver = ctor.args.args[0].arg
    del bound[receiver]
    names = list(bound)
    sources = {
        k: ("default", v)
        for k, v in zip(
            names[len(names) - len(ctor.args.defaults) :], ctor.args.defaults, strict=True
        )
    }
    sources.update({k: ("positional", v) for k, v in zip(names, call.args, strict=False)})
    sources.update({k.arg: ("keyword", k.value) for k in call.keywords})
    arguments = [spec.argument(k, *sources[k], v) for k, v in bound.items()]
    methods = {m.name: m for m in body(cls)}
    fields = []
    state = {}
    for stmt in body(ctor)[:index]:
        require(isinstance(stmt, ast.Assign), "Possible earlier exit")
        dest = only(stmt.targets)
        require(
            isinstance(dest, ast.Attribute)
            and isinstance(dest.value, ast.Name)
            and dest.value.id == receiver
            and spec.valid(dest.attr)
            and dest.attr not in methods
            and dest.attr not in state,
            "Unknown field owner",
        )
        expr = stmt.value
        value = {} if isinstance(expr, ast.Dict) and not expr.keys else argument_value(expr, bound)
        state[dest.attr] = value
        fields.append(spec.field(stmt, value))
    stmt = body(ctor)[index]
    if side == "head":
        op = stmt.test
        guarded = only(stmt.body).value
        called = state[op.attr]
        require(type(called) is bool, "Unknown truth value")
    else:
        op, guarded, called = stmt.value, None, True
    target = path + "::" + cls.name + ".__init__"
    return spec.evidence(
        identity,
        sid,
        fn,
        chain,
        prefix,
        call,
        target,
        cls,
        ctor,
        arguments,
        fields,
        op,
        guarded,
        called,
        methods[(guarded or op).func.attr],
    )


def infer(pair, change, eligible, *, extra, revisions):
    try:
        units, index = admit(pair, change)
    except DECLINE:
        return spec.report(None, eligible, {})
    claims = {}
    try:
        require(len(eligible) <= spec.MAX_CASES, "Test bound")
        prism_effects.runner(pair, extra, revisions)
        identities = {}
        for side, _ in spec.SIDES:
            spec.configuration(extra[side], revisions[side])
            identities[side] = spec.identity(
                side, getattr(pair, side).files, extra[side], revisions[side]
            )
    except DECLINE:
        return spec.report(change["symbol"], eligible, {})
    for sid in sorted(eligible):
        try:
            test = sid.split("::")[0]
            require(pair.base.files[test] == pair.head.files[test], "Edited caller")
            claims[sid] = {
                side: trace(u, change["path"], sid, index, side, identities[side])
                for u, (side, _) in zip(units, spec.SIDES, strict=True)
            }
        except DECLINE:
            continue
    return spec.report(change["symbol"], eligible, claims)
