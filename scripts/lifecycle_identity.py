"""Identity noninterference in a closed matcher.

A fresh singleton can enter the data path only through a read of its binding.
Audit every such read in the import closure and in this test, including local
helpers. Do not generalize equality or lack of a lexical name to identity.
"""

import ast

from codeimpact.analyzer import dotted, import_targets
from scripts.argument_syntax import DECLINE, body, one
from scripts.lifecycle_ir import Revision, event, package_chain
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import SIDES
from scripts.semantic_pattern import contract

FRAMEWORK = {"unittest", "functools", "collections", "typing", "itertools", "re", "sys", "inspect"}
REFLECT = {
    "globals",
    "vars",
    "locals",
    "getattr",
    "setattr",
    "delattr",
    "dir",
    "eval",
    "exec",
    "type.__getattribute__",
    "__import__",
    "help",
    "breakpoint",
    "open",
    "compile",
}
ATTRS = {
    "format",
    "compile",
    "assertEqual",
    "assertTrue",
    "assertFalse",
    "assertIn",
    "assertRaises",
    "exception",
    "items",
    "append",
    "keys",
    "remove",
    "get",
    "groups",
    "search",
    "getsource",
    "obj",
    "__init__",
    "version_info",
    "major",
    "minor",
    "exit",
    "TestCase",
}


def link(rev, p, name):
    return one(
        (full, n)
        for n in rev.tree(p).body
        if isinstance(n, (ast.ImportFrom, ast.Import))
        for alias, full in import_targets(n, p, rev.modules)[0]
        if name == alias
    )


def source(rev, p, name):
    check(rev.names(p).counts[name] == 1 and name not in rev.names(p).blocked, "Competing import")
    return link(rev, p, name)[0]


def surface(rev, start):
    seen = set()
    todo = [start]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        todo.extend(package_chain(rev, p))
        tree = rev.tree(p)
        for n in tree.body:
            if not isinstance(n, (ast.Import, ast.ImportFrom)):
                continue
            for full in import_targets(n, p, rev.modules)[1]:
                root = full.split(".")[0]
                if root in FRAMEWORK:
                    if isinstance(n, ast.ImportFrom):
                        check(
                            all(
                                full
                                in {
                                    "collections.Iterable",
                                    "collections.abc.Iterable",
                                    "functools.reduce",
                                    "itertools.zip_longest",
                                    "typing.Pattern",
                                    "typing.Tuple",
                                    "typing.List",
                                }
                                for _, full in import_targets(n, p, rev.modules)[0]
                            ),
                            "External alias",
                        )
                    else:
                        check(full in FRAMEWORK, "Unverified module")
                    check(all(mod.split(".")[0] != root for mod in rev.modules), "Shadowed library")
                else:
                    check(full in rev.modules, "Incomplete import inventory")
                    todo.append(rev.modules[full])
                    parts = full.split(".")
                    for j in range(1, len(parts)):
                        ancestor = ".".join(parts[:j])
                        if ancestor in rev.modules:
                            todo.append(rev.modules[ancestor])
    return seen


def fresh(rev, p, marker):
    decl = one(
        n
        for n in rev.tree(p).body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == marker for t in n.targets)
    )
    check(
        len(decl.targets) == 1
        and isinstance(decl.value, ast.Call)
        and not decl.value.args
        and not decl.value.keywords
        and isinstance(decl.value.func, ast.Name),
        "Unknown sentinel allocation",
    )
    name = decl.value.func.id
    options = [p]
    for n in rev.tree(p).body:
        if isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names):
            origin = rev.modules[import_targets(n, p, rev.modules)[1][0]]
            check(
                not rev.names(origin).counts["__all__"]
                and not rev.names(origin).wildcard
                and not rev.names(origin).counts[marker]
                and n.lineno < decl.lineno,
                "Competing wildcard",
            )
            options.append(origin)
    check(sum(rev.names(q).counts[name] for q in options) == 1, "Competing allocator")
    cls = one(
        n
        for q in options
        for n in rev.tree(q).body
        if isinstance(n, ast.ClassDef) and n.name == name
    )
    check(
        cls not in rev.tree(p).body or cls.end_lineno < decl.lineno,
        "Allocation precedes the class binding",
    )
    check(
        not cls.bases
        and not cls.keywords
        and not cls.decorator_list
        and all(
            isinstance(n, ast.Pass)
            or isinstance(n, ast.FunctionDef)
            and n.name == "__repr__"
            and not n.decorator_list
            and len(n.body) == 1
            and isinstance(n.body[0], ast.Return)
            and isinstance(n.body[0].value, ast.Constant)
            for n in body(cls)
        ),
        "Custom allocation",
    )
    return decl


def matcher(rev, target):
    p = target.split("::")[0]
    fn = rev.definition(target)
    check(
        isinstance(fn, ast.FunctionDef)
        and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn))
        and rev.names(p).counts[fn.name] == 1
        and not fn.decorator_list
        and len(fn.args.args) == 2
        and not fn.args.defaults
        and not (fn.args.posonlyargs or fn.args.kwonlyargs or fn.args.vararg or fn.args.kwarg),
        "Matcher signature",
    )
    first, second = [a.arg for a in fn.args.args]
    names = contract(
        body(fn)[:3],
        """
        if not isinstance(role_x, Iterable) or not isinstance(role_y, Iterable):
            return False, []
        role_acc = []
        role_pairs = list(zip_longest(role_x, role_y, fillvalue=role_pad))
    """,
        x=first,
        y=second,
    )
    loop = body(fn)[3]
    check(isinstance(loop, ast.For) and isinstance(loop.target, ast.Tuple), "Unverified iteration")
    idx, pair = loop.target.elts
    key, value = pair.elts
    check(
        len({key.id, value.id, idx.id, first, second, names["acc"], names["pairs"]}) == 7,
        "Overlapping loop bindings",
    )
    check(
        dotted(loop.iter.func) == "enumerate"
        and not loop.iter.keywords
        and one(loop.iter.args).id == names["pairs"],
        "Unverified index",
    )
    gate = loop.body[0]
    check(
        isinstance(gate, ast.If)
        and isinstance(gate.test, ast.Compare)
        and gate.test.left.id == key.id
        and isinstance(one(gate.test.ops), ast.Is),
        "Not an identity guard",
    )
    marker = one(gate.test.comparators).id
    op = gate.body[0].test
    check(
        isinstance(op, ast.Compare)
        and op.left.id == idx.id
        and isinstance(one(op.comparators), ast.Constant)
        and op.comparators[0].value == 0,
        "Not a position comparison",
    )
    check(
        source(rev, p, "zip_longest") == "itertools.zip_longest"
        and source(rev, p, "Iterable") in ("collections.Iterable", "collections.abc.Iterable"),
        "Unknown pairing",
    )
    check(
        not {marker, "zip_longest", "Iterable", "enumerate", "list", "isinstance"}
        & (rev.locals(fn).counts.keys() | {first, second}),
        "Shadowed matcher",
    )
    check(
        all(not rev.names(p).counts[k] for k in ("enumerate", "list", "isinstance")),
        "Shadowed builtin",
    )
    return p, marker, fresh(rev, p, marker), loop, gate, op


def preceding(rev, p, gate):
    # One prior pair, equal small integers. Check the actual successful prefix.
    call = gate.orelse
    if isinstance(call[0], ast.If):
        test = call[0].test
        check(
            isinstance(test, ast.Compare)
            and isinstance(one(test.ops), ast.Is)
            and test.left.id == gate.test.left.id
            and one(test.comparators).id != gate.test.comparators[0].id,
            "Unknown alternate",
        )
        call = call[0].orelse
    names = contract(
        call,
        """
        role_ok, role_out = role_helper(role_k, role_v)
        if not role_ok:
            return False, []
        else:
            role_dest += role_out
    """,
        k=gate.test.left.id,
    )
    fn = rev.definition(p + "::" + names["helper"])
    a, b = fn.args.args
    check(not fn.decorator_list and rev.names(p).counts[fn.name] == 1, "Wrapped helper")
    branch = body(fn)[0]
    contract(branch.body, "return False, []")
    check(
        isinstance(branch.test, ast.Compare)
        and branch.test.left.id == b.arg
        and isinstance(one(branch.test.ops), ast.Is),
        "Unknown padding",
    )
    role = contract(
        [ast.Expr(value=branch.orelse[0].test)], "isinstance(role_first, role_types)", first=a.arg
    )
    assignment = one(
        n
        for n in rev.tree(p).body
        if isinstance(n, ast.Assign) and dotted(n.targets[0]) == role["types"]
    )
    check("int" in [dotted(x) for x in assignment.value.elts], "Unknown scalar types")
    contract(
        branch.orelse[0].body,
        """
        role_same=role_x==role_y
        role_eq=type(role_x)==type(role_y)
        return role_same and role_eq,[]
    """,
        x=a.arg,
        y=b.arg,
    )
    return fn


def version_guard(rev, path, statement):
    """The only active import branch is a known Python compatibility guard."""
    check(source(rev, path, "sys") == "sys", "Unverified version source")
    unpack = one(
        n
        for n in rev.tree(path).body
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Tuple)
        and n.lineno < statement.lineno
    )
    major, minor = one(unpack.targets).elts
    check(
        [dotted(x) for x in unpack.value.elts]
        == ["sys.version_info.major", "sys.version_info.minor"],
        "Version source",
    )
    for name, limit in ((major.id, 3), (minor.id, 6)):
        test = statement.test
        call = one(statement.body).value
        check(
            rev.names(path).counts[name] == 1
            and test.left.id == name
            and isinstance(one(test.ops), ast.Lt)
            and one(test.comparators).value == limit
            and dotted(call.func) == "sys.exit"
            and isinstance(one(call.args), ast.Constant)
            and not call.keywords,
            "Active import branch",
        )
        if name == major.id:
            statement = one(statement.orelse)
    check(not statement.orelse, "Competing import branch")


def closed(rev, sid, target, shape):
    p, marker, decl, loop, gate, op = shape
    q = sid.partition("::")[0]
    owner = sid.rpartition(".")[0]
    test = rev.definition(sid)
    cls = rev.definition(owner)
    check(
        dotted(one(cls.bases)) == "unittest.TestCase"
        and source(rev, q, "unittest") == "unittest"
        and not cls.decorator_list
        and not cls.keywords
        and not test.decorator_list
        and len(test.args.args) == 1
        and not test.args.defaults,
        "Unverified lifecycle",
    )
    check(not any(k.endswith("conftest.py") for k in rev.files), "Competing setup")
    paths = surface(rev, q)
    check(p in paths, "Missing provider")
    names = {marker}
    # The package may expose a different spelling via explicit imports.
    for _ in range(8):
        old = names.copy()
        for path in sorted(paths):
            for n in rev.tree(path).body:
                if isinstance(n, ast.ImportFrom):
                    names.update(a.asname or a.name for a in n.names if a.name in names)
        if names == old:
            break
    else:
        raise Blocked("Alias limit")
    check(rev.names(p).counts[marker] == 1, "Rebound singleton")
    provider = next(mod for mod, path in rev.modules.items() if path == p)
    binding = None
    for path in sorted(paths):
        tree = rev.tree(path)
        check(
            not any(
                k.startswith(("pytest_", "setup_", "tearDown", "setUp", "teardown_", "__get"))
                or k == "pytestmark"
                for k in rev.names(path).counts
            ),
            "Registration or module hook",
        )
        for s in body(tree):
            if isinstance(s, (ast.Import, ast.ImportFrom)):
                continue
            if path == q:
                check(s is cls, "Shared test module execution")
                continue
            if isinstance(s, ast.Assign):
                check(not any(isinstance(t, ast.Attribute) for t in s.targets), "Module mutation")
                if isinstance(s.value, ast.Call):
                    check(
                        isinstance(s.value.func, ast.Name)
                        and not s.value.args
                        and not s.value.keywords,
                        "Unknown initialization",
                    )
                else:
                    check(not any(isinstance(n, ast.Call) for n in ast.walk(s)), "Eager call")
            elif isinstance(s, ast.If):
                version_guard(rev, path, s)
            else:
                check(
                    isinstance(s, (ast.FunctionDef, ast.ClassDef)) and not s.decorator_list,
                    "Unsupported initialization",
                )
        for n in rev.walk(path):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                check(n in tree.body, "Nested imports can supply the singleton")
            if isinstance(n, (ast.Nonlocal, ast.Global)):
                raise Blocked("Mutable namespace")
            if isinstance(n, ast.alias):
                check(n.name not in REFLECT, "Reflective import")
            if path == q:
                if isinstance(n, ast.alias):
                    check(n.name != "*", "Open test import")
                continue
            if isinstance(n, ast.Name):
                check(
                    n.id not in REFLECT
                    and (
                        not n.id.startswith("__")
                        or isinstance(n.ctx, ast.Store)
                        and n.id in {"__version__", "__all__"}
                    ),
                    "Reflective access",
                )
                if n.id in names:
                    if n is decl.targets[0]:
                        continue
                    check(
                        any(
                            isinstance(c, ast.Compare)
                            and c.comparators == [n]
                            and isinstance(one(c.ops), ast.Is)
                            for c in rev.walk(path)
                        ),
                        "Singleton can escape as data",
                    )
            if isinstance(n, ast.Attribute):
                check(n.attr in ATTRS and n.attr not in names, "Unknown dependency attribute")
            if isinstance(n, ast.ClassDef):
                check(
                    not n.decorator_list
                    and not n.keywords
                    and all(
                        isinstance(m, ast.FunctionDef) or isinstance(m, ast.Pass) for m in body(n)
                    ),
                    "Active class body",
                )
            if isinstance(n, ast.FunctionDef):
                check(not n.decorator_list, "Unknown wrapper")
    for fn in body(cls):
        check(
            isinstance(fn, ast.FunctionDef)
            and not fn.decorator_list
            and not fn.args.defaults
            and not fn.args.kw_defaults
            and not fn.returns
            and not (fn.args.vararg or fn.args.kwarg or fn.args.posonlyargs or fn.args.kwonlyargs)
            and len(fn.args.args) == 1
            and all(a.annotation is None for a in fn.args.args),
            "Eager class expression",
        )
        if fn.name == "setUp":
            stmt = one(body(fn))
            check(
                isinstance(stmt, ast.Assign)
                and len(stmt.targets) == 1
                and stmt.targets[0].value.id == one(fn.args.args).arg,
                "Competing setup",
            )
            ref = stmt.value
            check(
                ref.value.id != one(fn.args.args).arg,
                "Receiver shadows the imported provider",
            )
            mod = source(rev, q, ref.value.id)
            root = rev.modules[mod]
            check(
                source(rev, root, ref.attr) == provider + "." + target.partition("::")[2],
                "Unverified re-export",
            )
            binding = stmt.targets[0].attr, stmt, fn
        else:
            check(fn.name.startswith("test"), "Unknown helper or lifecycle")
    check(len({n.name for n in body(cls)}) == len(body(cls)), "Overridden test method")
    return names, binding, provider


def inspect_side(rev, sid, target, shape):
    names, binding, provider = closed(rev, sid, target, shape)
    p, marker, decl, loop, gate, op = shape
    q = sid.partition("::")[0]
    test = rev.definition(sid)
    root = event("test", sid, test, "Unittest entry")
    terminal = event("operation", target, op, "Edited position comparison")
    uses = []
    for n in ast.walk(test):
        if isinstance(n, ast.Name):
            check(
                n.id not in REFLECT and not n.id.startswith("__"),
                "Reflection can reach other tests",
            )
            if n.id in names:
                uses.append(n)
        if isinstance(n, ast.Attribute):
            check(
                n.attr not in names and (n.attr in ATTRS or binding and n.attr == binding[0]),
                "Dynamic field or independent call",
            )
        check(
            not isinstance(n, (ast.ImportFrom, ast.Import, ast.Global, ast.Nonlocal)),
            "Local dynamic binding",
        )
    check(
        not any(isinstance(n, (ast.Yield, ast.YieldFrom, ast.NamedExpr)) for n in ast.walk(test)),
        "Unsupported test delivery",
    )
    if not uses:
        return "remove", dict(
            target=target,
            steps=[
                root,
                event(
                    "alias",
                    p + "::<module>",
                    decl,
                    "Unique allocation. All provider reads compare identity.",
                ),
                event(
                    "bypass",
                    target,
                    gate.test,
                    "No input, helper or setup path supplies that object.",
                ),
                terminal,
            ],
        )
    check(binding, "Indirect singleton delivery is unresolved")
    field, stmt, setup = binding
    first = body(test)[0]

    def unshadowed(name):
        check(
            name != test.args.args[0].arg and name not in rev.locals(test).counts,
            "Shadowed argument",
        )

    if isinstance(first, ast.With):
        context = one(first.items)
        guard = context.context_expr
        check(
            not context.optional_vars
            and dotted(guard.func) == test.args.args[0].arg + ".assertRaises"
            and isinstance(one(guard.args), ast.Name)
            and not guard.keywords,
            "Unverified context",
        )
        exception = guard.args[0].id
        unshadowed(exception)
        if (
            exception not in {"ValueError", "TypeError", "Exception"}
            or rev.names(q).counts[exception]
        ):
            mod, _, value = source(rev, q, exception).rpartition(".")
            location, _, cls = source(rev, rev.modules[mod], value).rpartition(".")
            check(
                location == provider
                and rev.names(p).counts[cls] == 1
                and not rev.names(p).counts["Exception"]
                and dotted(one(rev.definition(p + "::" + cls).bases)) == "Exception",
                "Unresolved exception class",
            )
        call = first.body[0].value
    else:
        call = first.value
        if dotted(call.func) == test.args.args[0].arg + ".assertEqual":
            call = call.args[0]
    check(
        dotted(call.func) == test.args.args[0].arg + "." + field and not call.keywords,
        "Different stored field",
    )
    patterns, values = call.args
    check(
        isinstance(patterns, (ast.List, ast.Tuple))
        and isinstance(values, (ast.List, ast.Tuple))
        and all(isinstance(n, (ast.Name, ast.Constant)) for n in patterns.elts)
        and all(isinstance(n, ast.Constant) for n in values.elts),
        "Computed input",
    )
    for n in patterns.elts:
        if isinstance(n, ast.Name):
            unshadowed(n.id)
            mod, _, value = source(rev, q, n.id).rpartition(".")
            origin = source(rev, rev.modules[mod], value)
            check(
                origin.rpartition(".")[0] == provider
                and rev.names(p).counts[origin.rpartition(".")[2]] == 1,
                "Unresolved sequence element",
            )
    pos = next(i for i, x in enumerate(patterns.elts) if isinstance(x, ast.Name) and x.id in names)
    name = patterns.elts[pos].id
    mod, _, remote = source(rev, q, name).rpartition(".")
    check(source(rev, rev.modules[mod], remote) == provider + "." + marker, "Different singleton")
    steps = [
        root,
        event(
            "setup",
            sid.rpartition(".")[0] + ".setUp",
            stmt,
            "Store re-exported callable on instance",
        ),
        event("invoke", sid, call, "Invoke stored field with literal sequences"),
    ]
    if pos:
        pad = loop.body[0].test.comparators[0].id
        check(
            pad == marker and not rev.names(p).counts["int"] and not rev.names(p).counts["type"],
            "Competing builtin",
        )
        check(
            pos == 1
            and values.elts
            and type(patterns.elts[0].value) is int
            and type(values.elts[0].value) is int
            and patterns.elts[0].value == values.elts[0].value,
            "Unknown earlier pair",
        )
        helper = preceding(rev, p, gate)
        steps.append(
            event("branch", p + "::" + helper.name, helper, "Equal integers continue to next pair")
        )
    steps.extend([event("branch", target, gate.test, f"Same sentinel at position {pos}"), terminal])
    return "add", dict(target=target, steps=steps)


def prove(pair, sid, target, *, revisions=None):
    try:
        revs = revisions or [Revision(pair.base), Revision(pair.head)]
        shapes = [matcher(r, target) for r in revs]
        a, b = [s[-1] for s in shapes]
        check(ast.dump(a) != ast.dump(b), "No position edit")
        # Outside this one comparison every source file must be unchanged.
        path = target.partition("::")[0]
        for p in sorted(pair.base.files.keys() | pair.head.files.keys()):
            if p == path:

                def mask(text, n):
                    lines = text.splitlines(keepends=True)
                    check(n.lineno == n.end_lineno, "Multiline guard")
                    line = lines[n.lineno - 1]
                    check(line.isascii(), "Unverified column offset")
                    lines[n.lineno - 1] = line[: n.col_offset] + "?" + line[n.end_col_offset :]
                    return lines

                check(
                    mask(pair.base.files[p], a) == mask(pair.head.files[p], b),
                    "Independent provider change",
                )
            else:
                check(pair.base.files[p] == pair.head.files[p], "Independent edit")
        sides = {}
        actions = set()
        for (side, _), rev, shape in zip(SIDES, revs, shapes, strict=True):
            action, sides[side] = inspect_side(rev, sid, target, shape)
            actions.add(action)
        action = one(actions)
        return dict(
            kind="sentinel",
            contract=None,
            action=action,
            reason=(
                "Closed singleton identity guard."
                if action == "remove"
                else "Setup alias reaches sentinel comparison."
            ),
            **sides,
        )
    except DECLINE as exc:
        return dict(
            kind="sentinel",
            contract=None,
            action="retain",
            reason=str(exc)[:180] or "Unresolved identity",
        )
