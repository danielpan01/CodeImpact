"""Reconstruct constructor evidence from pinned inputs, without importing the producer."""

import ast

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import constructor_contract as spec
from scripts import prism_guard
from scripts.atlas_core import DECLINE, body, span


def terminal(pair, change):
    path = change["path"]
    prefix, owner = change["symbol"].split("::")
    clsname, member = owner.split(".")
    require(
        member == "__init__"
        and path == prefix
        and change["status"] == "modified"
        and not is_test_file(path),
        "Not a constructor",
    )
    units = {}
    for side, key in reversed(spec.SIDES):
        trees = spec.syntax(getattr(pair, side).files)
        spec.declarations(trees[path], True)
        [cls] = [n for n in trees[path].body if type(n) is ast.ClassDef and n.name == clsname]
        [fn] = [n for n in body(cls) if n.name == member]
        spec.synchronous(fn)
        require(
            change[key] == {"line": fn.lineno, "end_line": fn.end_lineno}
            and not fn.decorator_list
            and len(fn.args.args) > len(fn.args.defaults),
            "Detached definition",
        )
        units[side] = trees, cls, fn
    old, new = (units[k][2] for k in ("base", "head"))
    require(ast.dump(old.args) == ast.dump(new.args), "Different signature")
    before, after = body(old), body(new)
    require(len(before) == len(after), "Unpaired statements")
    # Work back from the common tail, then compare every preceding statement.
    index = len(after) - 1
    while index >= 0 and ast.dump(before[index]) == ast.dump(after[index]):
        index -= 1
    require(
        0 <= index <= 16 and all(ast.dump(before[i]) == ast.dump(after[i]) for i in range(index)),
        "Unverified prefix",
    )
    start, guard = before[index], after[index]
    require(
        type(start) is ast.Expr
        and type(start.value) is ast.Call
        and type(guard) is ast.If
        and not guard.orelse
        and len(guard.body) == 1
        and ast.dump(guard.body[0]) == ast.dump(start),
        "Changed invocation",
    )
    call = start.value
    receiver = new.args.args[0].arg
    for lookup in (call.func, guard.test):
        require(
            type(lookup) is ast.Attribute
            and type(lookup.value) is ast.Name
            and lookup.value.id == receiver
            and spec.valid(lookup.attr),
            "Unverified receiver",
        )
    require(not call.args and not call.keywords, "Nonempty invocation")
    for _, cls, _ in units.values():
        [helper] = [fn for fn in body(cls) if fn.name == call.func.attr]
        require(not helper.decorator_list and len(helper.args.args) == 1, "Bad helper")
        spec.synchronous(helper)
    return units, index


def owner_paths(trees, test, path, cls):
    # Check the import's physical destination. A stripped src root cannot
    # substitute for the literal component named in the test.
    package, _, leaf = path.rpartition("/")
    facade = package + "/__init__.py"
    exported = None
    for p, t in trees.items():
        if p in (path, test) or not body(t):
            continue
        [stmt] = body(t)
        require(package and p == facade and type(stmt) is ast.ImportFrom, "Competing setup")
        [a] = stmt.names
        destination = stmt.module.replace(".", "/") + ".py"
        require(
            stmt.level in (0, 1)
            and (package + "/" if stmt.level else "") + destination == path
            and a.name == cls.name,
            "Bad re-export",
        )
        exported = a.asname or a.name
        require(spec.valid(exported) and exported + ".py" != leaf, "Export rebound")
    sources = {}
    for n in trees[test].body:
        if type(n) is ast.ImportFrom and n.module != "datetime":
            [a] = n.names
            dest = n.module.replace(".", "/")
            if dest + ".py" == path:
                require(a.name == cls.name, "Wrong class")
            else:
                require(dest == package and a.name == exported, "Wrong package")
            sources[a.asname or a.name] = n
        if type(n) is ast.Assign:
            require(n.value.id in sources, "Unresolved alias")
            sources[n.targets[0].id] = n
    return sources, facade


def bindings(fn, call, values):
    params = [p.arg for p in fn.args.args[1:]]
    require(len(params) >= len(call.args), "Excess arguments")
    named = {}
    for kw in call.keywords:
        require(kw.arg in params[len(call.args) :] and kw.arg not in named, "Invalid keyword")
        named[kw.arg] = kw.value
    args = []
    env = {}
    default_at = len(params) - len(fn.args.defaults)
    for i, name in enumerate(params):
        if i < len(call.args):
            kind, expr = "positional", call.args[i]
        elif name in named:
            kind, expr = "keyword", named[name]
        else:
            require(i >= default_at, "Missing argument")
            kind, expr = "default", fn.args.defaults[i - default_at]
        if type(expr) is ast.Name:
            value = values[expr.id]
        else:
            require(spec.scalar(expr), "Nonliteral")
            value = expr.value
        env[name] = value
        args.append(spec.argument(name, kind, expr, value))
    return args, env


def lookup_prefix(trees, test, fn, sources, facade, path):
    # Python considers later stores local to the entire function.
    local = set()
    for n in ast.walk(fn):
        if type(n) is ast.Name and type(n.ctx) is not ast.Load:
            local.add(n.id)
        if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n != fn:
            local.add(n.name)
        if type(n) is ast.arg:
            local.add(n.arg)
        if type(n) is ast.alias:
            local.add(n.asname or n.name.split(".")[0])
        if isinstance(n, (ast.ExceptHandler, ast.MatchStar, ast.MatchAs)):
            local.add(n.name)
        if type(n) is ast.MatchMapping:
            local.add(n.rest)
    refs = {k: v for k, v in sources.items() if k not in local}
    vals = {}
    prefix = []
    for stmt in body(fn)[:9]:
        require(type(stmt) in (ast.Expr, ast.Assign), "Unproven control flow")
        v = stmt.value
        if type(v) is ast.Call and type(v.func) is ast.Name:
            key = v.func.id
            links = []
            # Resolve the called spelling backwards through local and global aliases.
            table = refs
            for _ in range(17):  # Eight local and eight global aliases, then the import.
                source = table[key]
                links.append(spec.link(test, source))
                if type(source) is ast.ImportFrom:
                    if source.module.replace(".", "/") + ".py" != path:
                        links.append(spec.link(facade, body(trees[facade])[0]))
                    return v, links, prefix, vals
                key = source.value.id
                if source in trees[test].body:
                    table = sources
            raise ValueError("Alias bound")
        require(
            type(stmt) is ast.Assign
            and len(stmt.targets) == 1
            and type(stmt.targets[0]) is ast.Name,
            "Not a simple binding",
        )
        dest = stmt.targets[0].id
        require(dest not in vals and dest not in refs, "Local rebinding")
        if type(v) is ast.Name and v.id in refs:
            refs[dest] = stmt
        elif type(v) is ast.Name:
            vals[dest] = vals[v.id]
        elif spec.scalar(v):
            vals[dest] = v.value
        else:
            require(
                type(v) is ast.Call
                and type(v.func) is ast.Attribute
                and v.func.attr == "join"
                and type(v.func.value) is ast.Attribute
                and v.func.value.attr == "path"
                and type(v.func.value.value) is ast.Name
                and v.func.value.value.id == "os"
                and "os" not in local
                and any(
                    type(s) is ast.Import and any(a.name == "os" for a in s.names)
                    for s in trees[test].body
                )
                and not v.keywords
                and 1 <= len(v.args) <= 8
                and all(spec.scalar(x) and type(x.value) is str for x in v.args),
                "Unknown path",
            )
            vals[dest] = {"join": [x.value for x in v.args]}
        prefix.append(span(stmt))
    raise ValueError("No call")


def rebuild(unit, index, sid, target, side, identity):
    path = target.split("::")[0]
    trees, cls, ctor = unit
    test, name = sid.split("::")
    spec.inventory(trees, path, test)
    [fn] = [x for x in trees[test].body if type(x) is ast.FunctionDef and x.name == name]
    require(not fn.args.args and not fn.decorator_list, "Unproved setup")
    spec.synchronous(fn)
    sources, facade = owner_paths(trees, test, path, cls)
    call, links, prefix, values = lookup_prefix(trees, test, fn, sources, facade, path)
    args, env = bindings(ctor, call, values)
    changed = body(ctor)[index]
    nested = changed.body[0].value if side == "head" else None
    op = changed.test if nested else changed.value
    helper_name = (nested or op).func.attr
    [helper] = [x for x in body(cls) if x.name == helper_name]
    fields = []
    used = {m.name for m in body(cls)}
    for n in reversed(body(ctor)[:index]):
        require(type(n) is ast.Assign, "Earlier control flow")
        [dest] = n.targets
        require(
            type(dest) is ast.Attribute
            and type(dest.value) is ast.Name
            and dest.value.id == ctor.args.args[0].arg
            and spec.valid(dest.attr)
            and dest.attr not in used,
            "Overwritten member",
        )
        used.add(dest.attr)
        if type(n.value) is ast.Name:
            value = env[n.value.id]
        elif spec.scalar(n.value):
            value = n.value.value
        else:
            require(type(n.value) is ast.Dict and not n.value.keys, "Unknown initializer")
            value = {}
        fields.insert(0, spec.field(n, value))
    called = True
    if nested:
        [called] = [f["value"] for f in fields if f["name"] == op.attr]
        require(type(called) is bool, "Unsupported guard")
    return spec.evidence(
        identity,
        sid,
        fn,
        links,
        prefix,
        call,
        target,
        cls,
        ctor,
        args,
        fields,
        op,
        nested,
        called,
        helper,
    )


def expected(pair, change, eligible, extra, revisions):
    try:
        units, index = terminal(pair, change)
    except DECLINE:
        return spec.report(None, eligible, {})
    target = change["symbol"]
    claims = {}
    identities = {}
    try:
        require(len(eligible) <= spec.MAX_CASES, "Too many tests")
        prism_guard.runner(pair, extra, revisions)
        for side, _ in spec.SIDES:
            spec.configuration(extra[side], revisions[side])
            identities[side] = spec.identity(
                side, getattr(pair, side).files, extra[side], revisions[side]
            )
    except DECLINE:
        return spec.report(target, eligible, {})
    for sid in sorted(eligible):
        try:
            file = sid.partition("::")[0]
            require(pair.base.files[file] == pair.head.files[file], "Changed caller")
            claims[sid] = {
                s: rebuild(units[s], index, sid, target, s, identities[s]) for s in ("head", "base")
            }
        except DECLINE:
            continue
    return spec.report(target, eligible, claims)


def verify(pair, change, eligible, result, *, extra, revisions):
    try:
        proof = expected(pair, change, eligible, extra, revisions)
        require(canonical_hash(result) == canonical_hash(proof), "Invalid constructor evidence")
    except DECLINE as exc:
        raise ValueError(f"Constructor verification: {exc}") from exc
