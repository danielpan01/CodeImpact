"""Isolate inactive readers in an ordinary class with properties.

Use the historical byte scanner only after independently checking its changed
operation, wrapper and static environment. No binary contents are consumed.
"""

import ast
from collections import defaultdict

from codeimpact.analyzer import import_targets, module_name
from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, dotted
from scripts import package_exports
from scripts import receiver_methods as stored
from scripts.argument_syntax import DECLINE, body, expect, guard, one, site
from scripts.package_formatter import definition
from scripts.scope_companion import check
from scripts.semantic_isolation_collection import added_test, test_header
from scripts.semantic_isolation_imports import DYNAMIC

BUILTINS = {
    "classmethod",
    "staticmethod",
    "property",
    "int",
    "len",
    "chr",
    "enumerate",
    "list",
    "bytes",
    "bytearray",
    "isinstance",
    "IndexError",
    "reversed",
    "type",
    "str",
}
OBJECTS = {"classmethod", "property"}
LIBRARIES = {
    "pytest",
    "calendar",
    "datetime",
    "functools",
    "hashlib",
    "os",
    "pathlib",
    "typing",
    "urllib",
    "tempfile",
    "uuid",
    "operator",
    "codecs",
    "math",
}


def ordinary_class(tree):
    guard(not (tree.bases or tree.keywords or tree.decorator_list or tree.type_params))
    members = defaultdict(list)
    for fn in body(tree):
        guard(isinstance(fn, ast.FunctionDef) and fn.name not in BUILTINS | DYNAMIC)
        stored.passive_header(fn)
        marks = [dotted(n) for n in fn.decorator_list]
        if fn.name in members:
            guard(
                len(members[fn.name]) == 1
                and marks == [fn.name + ".setter"]
                and [dotted(x) for x in members[fn.name][0].decorator_list] == ["property"]
            )
        else:
            guard(not marks or (len(marks) == 1 and marks[0] in OBJECTS))
        members[fn.name].append(fn)
    return members


def class_source(rev, p, name):
    sites = []
    for _ in range(5):
        t = rev.tree(p)
        guard(rev.scopes[p].counts[name] == 1)
        for n in body(t):
            if isinstance(n, ast.ClassDef) and n.name == name:
                return p, n, [*sites, site(p, n)]
            if isinstance(n, ast.ImportFrom):
                bindings = dict(import_targets(n, p, rev.modules)[0])
                if name in bindings:
                    mod, _, name = bindings[name].rpartition(".")
                    guard(mod in rev.modules and mod + "." + name not in rev.modules)
                    sites.append(site(p, n))
                    p = rev.modules[mod]
                    break
        else:
            guard(False)
    guard(False)


def inactive_fixture(tree):
    for n in body(tree):
        if isinstance(n, ast.Import):
            expect([n], "import pytest")
            continue
        stored.passive_header(n)
        mark = one(n.decorator_list)
        guard(ast.unparse(mark) in {"pytest.fixture", "pytest.fixture(scope='session')"})
        guard(isinstance(one(body(n)), ast.Return))
        for item in ast.walk(n.body[0]):
            if isinstance(item, ast.Call):
                guard(dotted(item.func) == "str")


def environment(rev, path):
    """No reflective access to class or method objects, collection hooks or implicit fixtures."""
    guard(sum(1 for t in rev.parsed.values() for _ in ast.walk(t)) <= 24000)
    guard(
        not (rev.modules.keys() & {"pytest", "typing", "pathlib", "codecs", "operator", "datetime"})
    )
    guard(not {module_name(p).partition(".")[0] for p in rev.parsed} & LIBRARIES)
    for p, t in rev.parsed.items():
        if p.endswith("conftest.py"):
            inactive_fixture(t)
        if p.endswith("/__init__.py"):
            for stmt in body(t):
                if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
                    continue
                guard(isinstance(stmt, ast.Assign) and isinstance(one(stmt.targets), ast.Name))
                for call in ast.walk(stmt.value):
                    if isinstance(call, ast.Call):
                        guard(
                            dotted(call.func) == "map"
                            or isinstance(call.func, ast.Attribute)
                            and call.func.attr == "join"
                            and isinstance(call.func.value, ast.Constant)
                        )
        for n in ast.walk(t):
            if isinstance(n, ast.Name):
                guard(n.id not in DYNAMIC | {"getattr", "hasattr"})
            elif isinstance(n, ast.Attribute):
                guard(n.attr not in DYNAMIC | {"getattr", "hasattr"})
            elif isinstance(n, ast.alias):
                guard(n.name != "*" and not n.asname and n.name not in DYNAMIC)
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                guard(
                    n.name not in DYNAMIC
                    and not n.name.startswith(("pytest_", "setup_", "teardown_"))
                )
            elif isinstance(n, (ast.NamedExpr, ast.Global, ast.Nonlocal, ast.Match)):
                guard(False)
        if is_test_file(p) or p == path:
            names = audit(t.body).counts
            guard(not BUILTINS & names.keys() and all(v == 1 for v in names.values()))
            for n in body(t):
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    continue
                if p == path and isinstance(n, ast.ClassDef):
                    continue
                if isinstance(n, ast.Assign):
                    if isinstance(n.value, ast.Lambda):
                        guard(not (n.value.args.defaults or n.value.args.kw_defaults))
                        continue
                    guard(
                        isinstance(one(n.targets), ast.Name)
                        and not any(isinstance(item, ast.Call) for item in ast.walk(n.value))
                    )
                else:
                    guard(isinstance(n, ast.FunctionDef) and not n.decorator_list)
                    stored.passive_header(n)


def inspect_codec(rev, path):
    tree = rev.tree(path)
    owner = one(n for n in body(tree) if isinstance(n, ast.ClassDef))
    members = ordinary_class(owner)
    guard(not rev.written & ({owner.name} | members.keys() | BUILTINS))
    methods = [stored.method(owner, name) for name in members]
    decoder = one(fn for fn in methods if any(isinstance(n, ast.While) for n in body(fn)))
    branch, actual, op = stored.decoder(decoder)
    # The historical recognizer need not prove the non-token exit. For
    # negative evidence require an immediate raise and no secondary calls.
    error = one(branch.orelse)
    guard(
        isinstance(error, ast.Raise)
        and error.cause is None
        and isinstance(error.exc, ast.Call)
        and isinstance(error.exc.func, ast.Name)
        and not error.exc.keywords
        and sum(isinstance(n, ast.Call) for n in ast.walk(error)) == 1
    )
    if isinstance(op, ast.Try):
        handler = one(op.handlers)
        raised = one(handler.body)
        guard(
            isinstance(raised, ast.Raise)
            and isinstance(raised.exc, ast.Call)
            and dotted(raised.exc.func) == error.exc.func.id
        )
        guard(
            all(
                n is raised.exc or dotted(n.func) == "encoded.decode"
                for n in ast.walk(raised)
                if isinstance(n, ast.Call)
            )
        )
    entry = one(
        fn
        for fn in methods
        if len(body(fn)) == 2
        and isinstance(body(fn)[0], ast.If)
        and isinstance(body(fn)[1], ast.Return)
    )
    guard(ast.unparse(entry.args) == "cls, string: Union[str, bytes], *, byte_keys: Set[str]=None")
    expect(
        body(entry),
        f"""
        if not isinstance(string,(bytes,bytearray)): string=string.encode()
        return cls.{decoder.name}(string,byte_keys=byte_keys)
    """,
    )
    # All other class methods are tainted unless they demonstrably do not
    # refer to their class or any other method.
    clean = set()
    for fn in methods:
        if not any(
            isinstance(n, ast.Name)
            and n.id in {"cls", owner.name}
            or isinstance(n, ast.Attribute)
            and n.attr in members
            for n in ast.walk(fn)
        ):
            clean.add(fn.name)
    guard(decoder.name not in clean)
    return dict(
        owner=owner,
        target=decoder,
        reader=entry,
        operation=op,
        branch=branch,
        error=error,
        inactive=clean,
        exception=error.exc.func.id,
    )


def delegation(fn, codec):
    guard(ast.unparse(one(fn.decorator_list)) == "classmethod" and len(fn.args.args) == 2)
    stmt = one(body(fn))
    guard(
        isinstance(stmt, ast.Return)
        and isinstance(stmt.value, ast.Call)
        and not stmt.value.keywords
        and dotted(stmt.value.func) == fn.args.args[0].arg
    )
    action = one(stmt.value.args)
    guard(
        isinstance(action, ast.Call)
        and dotted(action.func) == codec["owner"].name + "." + codec["reader"].name
        and dotted(one(action.args)) == fn.args.args[1].arg
    )
    for k in action.keywords:
        guard(
            k.arg == "byte_keys"
            and isinstance(k.value, ast.Set)
            and all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in k.value.elts)
        )
    return action


def boundaries(rev, path, source, owner, codec):
    """Follow all syntactic imports, including nested ones. Only the two
    proved providers may use codec or receiver operations outside tests.
    """
    package = module_name(path).partition(".")[0]
    pending = [p for p in rev.parsed if is_test_file(p) or p.endswith("conftest.py")]
    pending.append(rev.modules[package])
    seen = set()
    while pending:
        p = pending.pop()
        if p in seen:
            continue
        seen.add(p)
        t = rev.parsed[p]
        guard(len(seen) <= 24)
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom):
                links, mods = import_targets(n, p, rev.modules)
                if mods[0] in rev.modules:
                    guard(
                        mods[0].partition(".")[0] == package
                        and all(qualified not in rev.modules for _, qualified in links)
                    )
                    pending.append(rev.modules[mods[0]])
                    continue
                guard(not n.level and mods[0].partition(".")[0] in LIBRARIES)
            if isinstance(n, ast.Import):
                guard(
                    all(
                        a.name in LIBRARIES
                        or (a.name == "requests" and n.col_offset > 0 and p not in {path, source})
                        for a in n.names
                    )
                )
            if p == source and isinstance(n, ast.Attribute):
                guard(n.attr != codec["owner"].name)
            if p not in {path, source} and not is_test_file(p):
                guard(
                    not (
                        isinstance(n, ast.Name)
                        and n.id in {owner, codec["owner"].name}
                        or isinstance(n, ast.Attribute)
                        and n.attr in {owner, codec["owner"].name, codec["reader"].name}
                    )
                )
    guard({path, source} <= seen)


def initial_state(init):
    """Only plain data storage is admitted on this fresh instance."""
    guard(not (init.decorator_list or init.args.kwonlyargs or init.args.vararg or init.args.kwarg))
    receiver, arg = init.args.args
    default = one(init.args.defaults)
    guard(isinstance(default, ast.Constant) and default.value is None)
    normalize, store, *rest = body(init)
    guard(
        isinstance(normalize, ast.AnnAssign)
        and dotted(normalize.target) == arg.arg
        and isinstance(normalize.value, ast.BoolOp)
        and isinstance(normalize.value.op, ast.Or)
    )
    value, empty = normalize.value.values
    guard(
        dotted(value) == arg.arg
        and isinstance(empty, ast.Dict)
        and all(isinstance(k, (ast.Dict, ast.Constant)) for k in ast.walk(empty))
    )
    dest = one(store.targets)
    guard(
        dotted(store.value) == arg.arg
        and isinstance(dest, ast.Attribute)
        and dotted(dest.value) == receiver.arg
    )
    for other in rest:
        guard(
            isinstance(other, ast.AnnAssign)
            and isinstance(other.target, ast.Attribute)
            and dotted(other.target.value) == receiver.arg
            and isinstance(other.value, ast.Constant)
        )
    return dest.attr


def receiver(rev, edit, codec, path):
    """A finite graph contains implicit property access and every invocation, including aliases."""
    provider = codec["owner"].name
    client = rev.tree(edit.path)
    first = one(
        n
        for n in body(client)
        if isinstance(n, ast.ImportFrom)
        and n is not (edit.imports[-1] if edit.imports else None)
        and n.module in rev.modules
        and n.module != edit.imports[0].module
    )
    source, owner, links = class_source(rev, edit.path, one(first.names).name)
    guard(source != path and owner.name not in rev.written)
    boundaries(rev, path, source, owner.name, codec)
    for p, _, _ in links:
        if p not in {source, edit.path}:
            guard(all(isinstance(n, ast.ImportFrom) for n in body(rev.tree(p))))
    t = rev.tree(source)
    guard(not BUILTINS & rev.scopes[source].counts.keys())
    for n in body(t):
        if n is owner or isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.ClassDef):
            guard(not n.keywords and not n.decorator_list and dotted(one(n.bases)) == "NamedTuple")
            guard(
                all(
                    isinstance(a, ast.AnnAssign)
                    and not a.value
                    and isinstance(a.annotation, ast.Name)
                    for a in body(n)
                )
            )
        else:
            guard(
                isinstance(n, ast.Assign)
                and isinstance(n.value, ast.Tuple)
                and all(
                    isinstance(v, ast.Name) and v.id in {"list", "tuple", "set"}
                    for v in n.value.elts
                )
            )
    guard(class_source(rev, source, provider)[:2] == (path, codec["owner"]))
    methods = ordinary_class(owner)
    field_name = initial_state(one(methods["__init__"]))
    guard(field_name not in methods)
    reads = defaultdict(set)
    blocked = set()
    candidate = []
    for name, entries in methods.items():
        for fn in entries:
            parent = {c: n for n in ast.walk(fn) for c in ast.iter_child_nodes(n)}
            receiver_name = fn.args.args[0].arg
            constructor = [dotted(n) for n in fn.decorator_list] == ["classmethod"]
            for n in ast.walk(fn):
                if isinstance(n, ast.Name) and n.id in {receiver_name, owner.name}:
                    # Never let a function outside the member closure receive this object.
                    use = parent[n]
                    guard(
                        isinstance(use, ast.Attribute)
                        or constructor
                        and isinstance(use, ast.Call)
                        and use.func is n
                    )
                if isinstance(n, ast.Attribute):
                    reads[name].add(n.attr)
                if isinstance(n, ast.Name) and n.id == provider:
                    attr = parent[n]
                    if isinstance(attr, ast.Attribute) and attr.attr in codec["inactive"]:
                        continue
                    blocked.add(name)
                    if isinstance(attr, ast.Attribute) and attr.attr == codec["reader"].name:
                        candidate.append(fn)
    adapter = one(candidate)
    delegate = delegation(adapter, codec)
    for _ in range(12):
        expanded = {name for name, keys in reads.items() if keys & blocked}
        if expanded <= blocked:
            break
        blocked |= expanded
    else:
        guard(False)
    guard("__init__" not in blocked and not any(k.startswith("__") for k in blocked))
    return dict(
        name=owner.name,
        field=field_name,
        source=source,
        adapter=adapter,
        links=links,
        methods=methods,
        blocked=blocked,
        delegate=delegate,
    )


def registration(rev, edit, who, codec):
    check(
        edit.owner is None and edit.imported == codec["exception"], "Additional exception binding"
    )
    path = rev.modules[edit.imports[0].module]
    parents = {"Exception", "ValueError"}
    for cls in body(rev.tree(path)):
        guard(
            isinstance(cls, ast.ClassDef)
            and not cls.decorator_list
            and not cls.keywords
            and dotted(one(cls.bases)) in parents
            and all(isinstance(stmt, ast.Pass) for stmt in body(cls))
        )
        parents.add(cls.name)
    guard(edit.imported in parents)
    guard(
        any(
            isinstance(n, ast.Import) and ast.unparse(n) == "import pytest"
            for n in body(rev.tree(edit.path))
        )
    )
    for n in body(edit.method):
        if isinstance(n, ast.With):
            expect_call = one(n.items).context_expr
            guard(not n.items[0].optional_vars or isinstance(n.items[0].optional_vars, ast.Name))
            guard(
                dotted(expect_call.func) == "pytest.raises"
                and dotted(one(expect_call.args)) == edit.imported
                and not expect_call.keywords
            )
            call = one(n.body).value
            guard(
                isinstance(one(n.body), ast.Expr)
                and not call.keywords
                and dotted(call.func) == who["name"] + "." + who["adapter"].name
                and isinstance(one(call.args), ast.Constant)
            )
        else:
            guard(
                isinstance(n, ast.Assert) and not any(isinstance(x, ast.Call) for x in ast.walk(n))
            )


def test_receiver(path, fn, who):
    lines = body(fn)
    initial = lines[0]
    guard(isinstance(initial, ast.Assign))
    if isinstance(initial.value, ast.Constant):
        assign, make, assertion = lines
        call = make.value
        guard(
            isinstance(make, ast.Assign)
            and not call.keywords
            and dotted(call.func) == who["name"] + "." + who["adapter"].name
            and dotted(one(call.args)) == one(assign.targets).id
            and isinstance(assertion, ast.Assert)
            and not any(isinstance(n, ast.Call) for n in ast.walk(assertion))
        )
        token = stored.scan(initial.value.value)
        guard(token["kind"] == "scalar")
        output = one(make.targets).id
        guard(
            all(
                not isinstance(n, ast.Attribute)
                or dotted(n.value) == output
                and n.attr == who["field"]
                for n in ast.walk(assertion)
            )
        )
        return dict(
            sites=[site(path, assign), site(path, call), site(who["source"], who["delegate"])],
            outcome="scalar",
            input=initial.value.value,
        )
    guard(
        dotted(initial.value.func) == who["name"]
        and not initial.value.args
        and not initial.value.keywords
    )
    instance = one(initial.targets).id
    guard(audit(lines, local=True).counts[instance] == 1)
    uses = {"__init__"}
    dates = set()
    local = {instance}
    for stmt in lines[1:]:
        if isinstance(stmt, ast.Assert):
            continue
        guard(isinstance(stmt, ast.Assign))
        target = one(stmt.targets)
        if isinstance(target, ast.Attribute):
            guard(dotted(target.value) == instance and target.attr in who["methods"])
        else:
            guard(isinstance(target, ast.Name) and target.id not in dates | {instance, "datetime"})
            local.add(target.id)
            if isinstance(stmt.value, ast.Call):
                guard(
                    dotted(stmt.value.func) == "datetime.now"
                    and not stmt.value.args
                    and not stmt.value.keywords
                )
                dates.add(target.id)
            else:
                guard(
                    all(
                        isinstance(n, (ast.List, ast.Tuple, ast.Load, ast.Constant))
                        for n in ast.walk(stmt.value)
                    )
                )
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            guard(n.id in local | {who["name"], "datetime"})
        if isinstance(n, ast.Attribute):
            guard(n.attr not in who["blocked"])
            if dotted(n.value) == instance and n.attr != who["field"]:
                group = who["methods"].get(n.attr)
                guard(group and (isinstance(n.ctx, ast.Load) or len(group) == 2))
                uses.add(n.attr)
        if isinstance(n, ast.Call) and n is not initial.value:
            guard(
                dotted(n.func) == "datetime.now"
                or isinstance(n.func, ast.Attribute)
                and dotted(n.func.value) in dates
                and n.func.attr == "replace"
                or isinstance(n.func, ast.Attribute)
                and dotted(n.func.value) == instance
                and n.func.attr in who["methods"]
                and not n.args
                and not n.keywords
            )
        guard(not isinstance(n, (ast.Import, ast.ImportFrom, ast.ClassDef, ast.Lambda)))
    calls = [site(who["source"], f) for k in sorted(uses) for f in who["methods"][k]]
    return dict(
        sites=[site(path, initial), *calls],
        outcome="inactive readers",
        excluded_members=sorted(who["blocked"]),
    )


def direct_error(rev, path, fn, codec):
    stmt = one(body(fn))
    guard(isinstance(stmt, ast.With) and len(stmt.items) == 1 and not stmt.items[0].optional_vars)
    ctx = stmt.items[0].context_expr
    guard(
        dotted(ctx.func) == "pytest.raises"
        and not ctx.keywords
        and dotted(one(ctx.args)) == codec["exception"]
    )
    call = one(stmt.body).value
    guard(
        isinstance(one(stmt.body), ast.Expr)
        and dotted(call.func) == codec["owner"].name + "." + codec["reader"].name
        and not call.keywords
    )
    key = one(call.args).value
    trace = stored.scan(key)
    guard(trace["kind"] == "invalid" and trace["offset"] == 0)
    _, cls, links = stored.resolve(rev, path, codec["owner"].name)
    guard(cls is codec["owner"])
    return dict(sites=[site(path, call), *links], outcome="invalid leading token", input=key)


def decoder(projection):
    path = one(p for p in projection.edits if not is_test_file(p))
    client = one(p for p in projection.edits if is_test_file(p))
    revisions = [package_exports.Revision(s) for s in (projection.pair.base, projection.pair.head)]
    edit = added_test(client, *(r.parsed for r in revisions))
    masked = []
    for i, rev in enumerate(revisions):
        environment(rev, path)
        codec = inspect_codec(rev, path)
        branch = codec["branch"]
        try:
            branch.body[0] = ast.Pass()
            masked.append(ast.dump(rev.tree(path)))
        finally:
            branch.body[0] = codec["operation"]
        who = receiver(rev, edit, codec, path)
        registration(rev, edit, who, codec)
        for sid, row in projection.rows.items():
            p, _, name = sid.partition("::")
            try:
                test = definition(rev.tree(p), name)
                test_header(test, False)
                if p == client:
                    facts = test_receiver(p, test, who)
                    facts["sites"].extend(who["links"])
                else:
                    facts = direct_error(rev, p, test, codec)
                facts["sites"].extend(
                    [
                        site(p, test),
                        site(path, codec["reader"]),
                        site(path, branch),
                        site(path, codec["operation"]),
                        *edit.registration(i),
                    ]
                )
                row[("before", "after")[i]] = facts
            except DECLINE:
                row["reason"] = (
                    "External input, fixture, additional invocation or unresolved receiver."
                )
    check(masked[0] == masked[1], "Independent changes outside the edited decoder operation")
    for sid, row in projection.rows.items():
        if "before" not in row or "after" not in row:
            continue
        a, b = row["before"], row["after"]
        if a["outcome"] == b["outcome"]:
            projection.propose(
                sid, "The terminator branch is inactive on every supported call.", a, b
            )
