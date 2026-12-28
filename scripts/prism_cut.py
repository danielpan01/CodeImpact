"""Propose bilateral bypasses of a free-function edit plus a companion test.

Walk the complete, restricted consumer forwards. Unknown arguments do not
prune branches. The independent source checker uses a backwards use graph.
This layer expects paired Git-authenticated inputs from the experiment.
"""

import ast
import builtins
import re
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.github import MAX_TREE_ENTRIES
from scripts import prism_cut_contract as policy
from scripts import prism_events
from scripts.atlas_core import DECLINE, SIDES, Context, body, check, module, name, only, span
from scripts.horizon_scope import block
from scripts.safeconfig_policy import _inventory


def safe_name(key):
    check(
        key.isascii()
        and key.isidentifier()
        and not key.lower().startswith(("__", "setup", "teardown", "pytest", "load_tests"))
        and key not in vars(builtins),
        "Startup binding",
    )


def header(fn, allowed):
    a = fn.args
    check(
        not (fn.type_params or a.posonlyargs or a.kwonlyargs)
        and len(a.args) <= 16
        and all(isinstance(v, ast.Constant) for v in a.defaults),
        "Active header",
    )
    for annotation in (fn.returns, *(x.annotation for x in ast.walk(a) if isinstance(x, ast.arg))):
        if annotation:
            check(ast.unparse(annotation) in policy.ANNOTATIONS, "Annotation")
            check(
                all(
                    n.id in allowed | {"str", "int", "bool", "float", "dict"}
                    for n in ast.walk(annotation)
                    if isinstance(n, ast.Name)
                ),
                "Annotation binding",
            )


def registration(fn, imports):
    check(fn.name.startswith("test_"), "Non-test consumer")
    if not fn.decorator_list:
        check(not fn.args.args, "Fixture")
        return
    mark = only(fn.decorator_list)
    check(
        "pytest" in imports
        and isinstance(mark, ast.Call)
        and ast.unparse(mark.func) == "pytest.mark.parametrize"
        and not mark.keywords,
        "Unknown decorator",
    )
    names, values = mark.args
    check(
        isinstance(names, ast.Constant)
        and [n.strip() for n in names.value.split(",")] == [a.arg for a in fn.args.args]
        and type(names.value) is str
        and "request" not in {a.arg for a in fn.args.args}
        and isinstance(values, ast.List)
        and 0 < len(values.elts) <= 32
        and (
            len(fn.args.args) == 1
            or len(fn.args.args) > 1
            and all(
                isinstance(item, (ast.Tuple, ast.List)) and len(item.elts) == len(fn.args.args)
                for item in values.elts
            )
        )
        and all(
            isinstance(x, (ast.Constant, ast.List, ast.Tuple, ast.Load)) for x in ast.walk(values)
        ),
        "Active parameter construction",
    )


def inert_class(cls, known, test_module):
    check(not cls.keywords and not cls.decorator_list and not cls.type_params, "Dynamic class")
    bases = [ast.unparse(b) for b in cls.bases]
    unit = bases == ["unittest.TestCase"] and test_module and "unittest" in known
    check(unit or set(bases) <= known["classes"] | {"object", "dict"}, "External base")
    check(unit == cls.name.startswith("Test") if test_module else not unit, "Unknown class")
    methods = set()
    for item in body(cls):
        if isinstance(item, ast.FunctionDef):
            header(item, set())
            check(
                item.name not in methods
                and item.name not in {"__init_subclass__", "__class_getitem__", "__set_name__"}
                and not item.decorator_list,
                "Implicit method",
            )
            if unit:
                check(
                    item.name.startswith("test_") and ast.unparse(item.args) == "self",
                    "Independent lifecycle",
                )
            methods.add(item.name)
        elif isinstance(item, ast.Assign) and not unit:
            safe_name(name(only(item.targets)))
            check(
                all(
                    isinstance(n, (ast.Constant, ast.List, ast.Load)) for n in ast.walk(item.value)
                ),
                "Active class data",
            )
        else:
            check(isinstance(item, ast.Pass) and not unit, "Active class")
    if not unit:
        known["classes"].add(cls.name)


def runner(rev):
    check(rev.receipt and rev.extra.keys() <= {"pyproject.toml"}, "Runner")
    _inventory(rev.files, rev.extra, rev.receipt)
    raw = rev.extra.get("pyproject.toml", "")
    check(len(raw) <= 8192, "Runner size")
    settings = tomllib.loads(raw)
    check(
        settings.keys() <= {"tool", "build-system"}
        and settings.get("tool", {}).keys() <= {"poetry"}
        and not (settings.get("tool", {}).get("poetry", {}).keys() & {"plugins", "scripts"}),
        "External runner or plugin",
    )


def startup(rev, consumer, path, child_mode):
    runner(rev)
    package, unit = path.removeprefix("src/").removesuffix(".py").split("/")
    prefix = path.rsplit("/", 1)[0]
    tests = consumer.rsplit("/", 1)[0]
    check(
        "/" not in tests
        and tests != package
        and not {package, tests, unit} & (sys.stdlib_module_names | policy.IMPORTS)
        and f"{prefix}/__init__.py" in rev.files
        and unit != "__init__",
        "Non-flat layout",
    )
    safe_name(package)
    safe_name(unit)
    safe_name(tests)
    functions = {}
    binding = None
    provider_names = set()
    owner_names = set()
    externals = set()
    for source in sorted(rev.files, key=lambda p: (p != path, p)):
        tree = rev.tree(source)
        block(tree)
        p = PurePosixPath(source)
        root = str(p.parent)
        check(p.stem.isidentifier() and p.stem.isascii(), "Path")
        check(p.stem not in sys.stdlib_module_names | policy.IMPORTS, "Shadowed dependency")
        check(
            (p.name == "__init__.py" and root in {prefix, tests, ".", "src"})
            or source in {consumer, path}
            or child_mode
            and root in {prefix, tests}
            and p.stem != "conftest",
            "Open sibling",
        )
        imported = set()
        namespace = {"classes": set()}
        test_module = root == tests
        for n in body(tree):
            keys = []
            if isinstance(n, ast.Import):
                for a in n.names:
                    check(
                        not a.asname
                        and (a.name in policy.IMPORTS or child_mode and a.name == package),
                        "External import",
                    )
                    keys.append(a.name)
            elif isinstance(n, ast.ImportFrom):
                check(not any(a.asname for a in n.names), "Facade alias")
                keys = [a.name for a in n.names]
                if n.level == 0 and n.module in policy.MEMBERS:
                    check(set(keys) <= set(policy.MEMBERS[n.module]), "External member")
                elif n.level == 1 and p.name == "__init__.py":
                    if not n.module and child_mode:
                        for key in keys:
                            check(
                                str(p.parent / (key + ".py")) in rev.files
                                or str(p.parent / key / "__init__.py") in rev.files,
                                "Unresolved sibling",
                            )
                    else:
                        check(
                            not child_mode
                            and root == prefix
                            and n.module == unit
                            and unit not in keys
                            and set(keys) <= functions.keys(),
                            "Competing package publication",
                        )
                elif child_mode and not n.level and n.module == package:
                    check(all(f"{prefix}/{k}.py" in rev.files for k in keys), "Non-child")
                    if source == consumer:
                        check(keys == [unit] and binding is None, "Competing child")
                        binding = n
                elif (
                    source == consumer
                    and not child_mode
                    and not n.level
                    and n.module == f"{package}.{unit}"
                ):
                    check(binding is None, "Duplicate export")
                    binding = n
                    if keys == ["*"]:
                        keys = sorted(k for k in provider_names if not k.startswith("_"))
                    else:
                        check(set(keys) <= functions.keys(), "Foreign provider")
                else:
                    raise ValueError("Active import")
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                check(p.name != "__init__.py", "Package definition")
                safe_name(n.name)
                if isinstance(n, ast.ClassDef):
                    check(child_mode and source != path, "Nonordinary provider")
                    inert_class(n, namespace, test_module)
                else:
                    header(n, imported)
                    if test_module:
                        check(not (n.args.vararg or n.args.kwarg or n.args.defaults), "Fixture")
                        registration(n, imported)
                    else:
                        check(not n.decorator_list and not n.name.startswith("test"), "Hook")
                        if source == path:
                            functions[n.name] = n
                check(n.name not in namespace, "Rebinding")
                namespace[n.name] = n
                continue
            else:
                raise ValueError("Executable initialization")
            for key in keys:
                if source == path and isinstance(n, ast.Import):
                    externals.add(key)
                if n == binding and key in externals and isinstance(namespace.get(key), ast.Import):
                    continue  # Same external module through the wildcard.
                if key != "pytest" or not (
                    isinstance(n, ast.Import) or not child_mode and n == binding
                ):
                    safe_name(key)
                check(
                    key not in namespace
                    and not key.startswith("test_")
                    or (p.name == "__init__.py" and root == tests and key not in namespace),
                    "Competing startup name",
                )
                namespace[key] = n
                imported.add(key)
        if source == path:
            provider_names = namespace.keys() - {"classes"}
        if source == consumer:
            owner_names = namespace.keys() - {"classes"}
    check(binding is not None and len(functions) <= 16, "Missing provider")
    return functions, binding, owner_names, provider_names, unit


def expressions(a, b):
    """Return every edited operand. Only constants and indexed-to-whole iterables."""
    edits = []
    todo = [(a, b)]
    while todo:
        x, y = todo.pop()
        if (
            isinstance(x, ast.Constant)
            and isinstance(y, ast.Constant)
            and ast.dump(x) != ast.dump(y)
        ) or (
            isinstance(x, ast.Subscript)
            and isinstance(x.value, ast.Name)
            and isinstance(x.slice, ast.Constant)
            and isinstance(y, ast.Name)
            and y.id == x.value.id
        ):
            edits.append((x, y))
            continue
        check(type(x) is type(y), "Structural change")
        if isinstance(x, ast.AST):
            todo.extend((getattr(x, k), getattr(y, k)) for k in x._fields)
        elif isinstance(x, list):
            todo.extend(zip(x, y, strict=True))
        else:
            check(x == y, "Another edit")
    check(0 < len(edits) <= 4, "Operation count")
    return sorted(edits, key=lambda p: span(p[0]))


def edits(ctx, old, sid):
    names = {c["symbol"]: c["status"] for c in old.changes}
    consumer = sid.partition("::")[0]
    target = only(
        s for s in names if not is_test_file(s.partition("::")[0]) and not s.endswith("::<module>")
    )
    path, _, key = target.partition("::")
    check(
        "." not in key
        and ctx.base.files.keys() == ctx.head.files.keys()
        and {p for p in ctx.base.files if ctx.base.files[p] != ctx.head.files[p]}
        == {path, consumer}
        and len(names) == len(old.changes)
        and all(names[s] == "modified" for s in (module(consumer), module(path), target)),
        "Another change",
    )
    companion = only(
        s
        for s in names
        if s.startswith(consumer + "::") and s.split(".")[-1].split("::")[-1].startswith("test_")
    )
    child = "." in sid.partition("::")[2]
    check(names[companion] == ("modified" if child else "added"), "Companion kind")
    if child:
        cls = companion.rpartition(".")[0]
        check(
            len(names) == 5 and names[cls] == "modified" and cls != sid.rpartition(".")[0],
            "Shared test owner",
        )
    else:
        check(len(names) == 4, "Extra change")
    for source, owner in ((path, target), (consumer, companion)):
        left, right = ctx.base.tree(source), ctx.head.tree(source)
        ignored = set()
        if source == consumer and not child:
            ignored.add(ctx.head.node(owner))
        else:
            a, b = ctx.base.node(owner), ctx.head.node(owner)
            check(isinstance(a, ast.FunctionDef) and isinstance(b, ast.FunctionDef), "Test type")
            ignored.update((*a.body, *b.body))

        def signature(node, ignored=ignored):
            if isinstance(node, ast.AST):
                return (type(node), tuple(signature(v) for _, v in ast.iter_fields(node)))
            if isinstance(node, list):
                return tuple(signature(v) for v in node if v not in ignored)
            return node

        check(signature(left) == signature(right), "Change outside isolated bodies")
    a, b = ctx.base.node(target), ctx.head.node(target)
    check(ast.get_docstring(a) == ast.get_docstring(b), "Docstring change")
    return target, companion, child, expressions(a, b)


def route(old, sid, target, child, files):
    check(sid not in old.veto and sid not in old.proof and sid in old.order, "Protected")
    owner = module(sid.partition("::")[0])
    proof = old.witnesses[sid]
    check(
        len(old.edges) <= 2048
        and proof["path_revision"] == "both"
        and proof["kind"] == ("resolved" if child else "conservative")
        and proof["evidence_path"] == [sid, target if child else owner],
        "Earlier witness",
    )
    for side in (3, 4):
        pending, seen = [sid], set()
        while pending:
            source = pending.pop()
            if source in seen:
                continue
            seen.add(source)
            check(len(seen) <= 32, "Graph budget")
            for edge in old.edges.values():
                if edge[0] != source or not edge[side]:
                    continue
                _, kind, dest = edge[:3]
                check(
                    (
                        kind == "import"
                        and source.endswith("::<module>")
                        and dest.endswith("::<module>")
                    )
                    or kind == "module"
                    and dest == module(source.partition("::")[0])
                    or (child and kind == "call" and source == sid and dest == target),
                    "Independent path",
                )
                pending.append(dest)
        check({owner, module(target.partition("::")[0])} <= seen, "Missing module link")
        check(seen <= {sid, target, *map(module, files)}, "Unknown graph owner")


def safe_body(fn, protected):
    forbidden = (
        ast.Import,
        ast.ImportFrom,
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.ClassDef,
        ast.Global,
        ast.Nonlocal,
        ast.Yield,
        ast.YieldFrom,
        ast.NamedExpr,
        ast.Delete,
        ast.Match,
        ast.Try,
        ast.AnnAssign,
        ast.Starred,
    )
    parents = {c: n for stmt in body(fn) for n in ast.walk(stmt) for c in ast.iter_child_nodes(n)}
    for stmt in body(fn):
        for n in ast.walk(stmt):
            check(not isinstance(n, forbidden), "Dynamic execution")
            if isinstance(n, ast.Name):
                check(not n.id.startswith("__"), "Reflection")
                if isinstance(n.ctx, ast.Store):
                    check(n.id not in protected, "Local shadow")
                if n.id in protected:
                    p = parents[n]
                    check(
                        isinstance(p, ast.Call)
                        and p.func == n
                        or isinstance(p, ast.Attribute)
                        and p.value == n
                        or n.id in {"Exception", "ValueError", "FileNotFoundError"},
                        "Escaped binding",
                    )
            if isinstance(n, ast.Attribute):
                check(
                    n.attr in policy.ATTRIBUTES
                    and (isinstance(n.ctx, ast.Load) or n.attr == "index"),
                    "Unrecognized attribute",
                )
            if isinstance(n, ast.Lambda):
                check(
                    len(n.args.args) == 1
                    and not (
                        n.args.defaults
                        or n.args.kw_defaults
                        or n.args.vararg
                        or n.args.kwarg
                        or n.args.posonlyargs
                    )
                    and n.args.args[0].arg not in protected
                    and isinstance(n.body, ast.Subscript)
                    and name(n.body.value) == n.args.args[0].arg
                    and isinstance(n.body.slice, ast.Constant),
                    "Active callback",
                )
    return parents


def arguments(fn, call):
    a = fn.args
    keys = [arg.arg for arg in a.args]
    check(not (a.vararg or a.kwarg) and len(call.args) <= len(keys), "Arguments")
    bound = dict(zip(keys[: len(call.args)], call.args, strict=True))
    for kw in call.keywords:
        check(kw.arg in keys and kw.arg not in bound, "Unresolved keyword")
        bound[kw.arg] = kw.value
    for key, default in zip(reversed(keys), reversed(a.defaults), strict=False):
        bound.setdefault(key, default)
    check(bound.keys() == set(keys), "Unbound argument")
    return bound


def protected_read(fn, call, bound, functions):
    check(
        len(call.args) == 2 and not call.keywords and ast.unparse(call.args[1]) == "'r'",
        "Read mode",
    )
    key = name(call.args[0])
    stmt = body(fn)[0]
    check(isinstance(stmt, ast.Assign) and name(only(stmt.targets)) == key, "Unknown path")
    validator = stmt.value
    source = name(only(validator.args))
    value = bound[source].value
    check(
        isinstance(bound[source], ast.Constant)
        and type(value) is str
        and re.fullmatch(r"[A-Za-z0-9_/\-]+\.[a-zA-Z0-9]{1,12}", value)
        and not value.startswith("/")
        and "//" not in value
        and not value.lower().endswith((".py", ".pyc", ".pyo"))
        and len(value) <= 128,
        "Possible source read",
    )
    helper = functions[name(validator.func)]
    result = only(x for x in ast.walk(helper) if isinstance(x, ast.Return))
    tmp = name(result.value)
    assign = only(
        n for n in ast.walk(helper) if isinstance(n, ast.Assign) and name(only(n.targets)) == tmp
    )
    parameter = helper.args.args[0].arg
    check(
        tmp not in {p.arg for p in helper.args.args}
        and assign in body(helper)
        and result in body(helper)
        and body(helper).index(assign) < body(helper).index(result)
        and ast.unparse(assign.value) == f"os.path.abspath(os.path.normpath({parameter}))"
        and all(
            len(
                [
                    n
                    for n in ast.walk(f)
                    if isinstance(n, ast.Name) and n.id == k and isinstance(n.ctx, ast.Store)
                ]
            )
            == count
            for f, k, count in [
                (fn, key, 1),
                (fn, source, 0),
                (helper, tmp, 1),
                (helper, parameter, 0),
            ]
        ),
        "Unknown path transformation",
    )
    return value


def same_data(ctx, path):
    # A clean worktree either contains the same ordinary blob on both
    # sides, or lacks that relative path entirely. Never open it here.
    facts = []
    for rev in (ctx.base, ctx.head):
        entries = rev.receipt["receipt"]["tree"]["tree"]
        check(len(entries) <= MAX_TREE_ENTRIES, "Data inventory bound")
        matches = [e for e in entries if e["path"].casefold() == path.casefold()]
        if not matches:
            facts.append(None)
            continue
        e = only(matches)
        check(
            e["type"] == "blob" and e["path"] == path and e["mode"] in {"100644", "100755"},
            "Ambiguous data path",
        )
        facts.append((e["sha"], e["mode"], e["size"]))
    check(facts[0] == facts[1], "Changed data")
    return facts[0][0] if facts[0] else None


def collection(test, target, fn, unit, ops):
    assign, invoke, *rest = body(test)
    check(
        isinstance(assign, ast.Assign)
        and isinstance(assign.value, ast.List)
        and not assign.value.elts,
        "Not an empty list",
    )
    source = name(only(assign.targets))
    result = name(only(invoke.targets))
    call = invoke.value
    check(
        isinstance(invoke, ast.Assign)
        and isinstance(call, ast.Call)
        and ast.unparse(call.func) == f"{unit}.{fn.name}"
        and not call.keywords
        and name(only(call.args)) == source
        and {source, result}.isdisjoint({"self", unit})
        and source != result
        and not source.startswith("__")
        and not result.startswith("__"),
        "Unknown list identity",
    )
    for stmt in rest:
        expr = stmt.value
        check(
            isinstance(stmt, ast.Expr)
            and isinstance(expr, ast.Call)
            and ast.unparse(expr.func) == "self.assertEqual"
            and len(expr.args) == 2
            and name(expr.args[0]) == result
            and not expr.keywords
            and all(
                isinstance(n, (ast.Constant, ast.List, ast.Dict, ast.Load))
                for n in ast.walk(expr.args[1])
            ),
            "Additional call",
        )
    param = only(arguments(fn, call).keys())
    init, branch, ret = body(fn)
    state = name(only(init.targets))
    check(
        not {state, param} & {"list", "len"}
        and state != param
        and isinstance(init, ast.Assign)
        and isinstance(init.value, ast.Dict)
        and not init.value.keys
        and isinstance(branch, ast.If)
        and ast.unparse(branch.test) == f"len(list({param})) == 0"
        and isinstance(ret, ast.Return)
        and name(ret.value) == state,
        "Unresolved guard",
    )
    active = only(branch.body)
    slot = only(active.targets)
    loop = only(branch.orelse)
    check(
        isinstance(active, ast.Assign)
        and isinstance(active.value, ast.Constant)
        and isinstance(slot, ast.Subscript)
        and name(slot.value) == state
        and isinstance(slot.slice, ast.Constant)
        and isinstance(loop, ast.For)
        and ops == [loop.iter]
        and not any(
            isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Import,
                    ast.ImportFrom,
                    ast.Global,
                    ast.Nonlocal,
                    ast.Try,
                    ast.Match,
                    ast.NamedExpr,
                    ast.FunctionDef,
                    ast.ClassDef,
                    ast.Delete,
                ),
            )
            or (
                isinstance(n, ast.Name) and n.id in {"len", "list"} and isinstance(n.ctx, ast.Store)
            )
            for n in ast.walk(loop)
        ),
        "Additional operation",
    )
    return [call], [(target, branch.test, "empty", [], loop)]


def consumers(sid, test, target, functions, owner_names, provider_names):
    path, _, key = target.partition("::")
    pending = [(sid, test, {}, True)]
    seen = set()
    calls, guards, reads = [], [], []
    while pending:
        owner, fn, bound, direct = pending.pop()
        if owner in seen:
            check(
                not any(isinstance(n, ast.Name) and n.id in {key, "open"} for n in ast.walk(fn)),
                "Repeated dispatch",
            )
            continue
        seen.add(owner)
        imports = owner_names if owner == sid else provider_names
        protected = set(vars(builtins)) | imports
        check(not protected.intersection(arg.arg for arg in fn.args.args), "Shadowed parameter")
        parents = safe_body(fn, protected)
        for stmt in body(fn):
            for n in ast.walk(stmt):
                if not isinstance(n, ast.Call):
                    continue
                if isinstance(n.func, ast.Attribute):
                    check(
                        n.func.attr in policy.MEMBER_CALLS
                        or ast.unparse(n.func) in policy.SAFE_CALLS,
                        "Unknown receiver",
                    )
                    continue
                dest = name(n.func)
                if dest in policy.SAFE_CALLS:
                    if dest == "open":
                        check(direct and owner != sid, "Unproven read source")
                        reads.append((owner, n, protected_read(fn, n, bound, functions)))
                    continue
                check(dest in functions and dest in imports, "Unknown call")
                if dest == key:
                    # The entire call must lie *inside* the excluded suite.
                    check(direct and owner != sid, "Direct use of edited function")
                    cur = n
                    while cur in parents:
                        container = parents[cur]
                        if isinstance(container, ast.If) and cur in container.orelse:
                            expr = container.test
                            if isinstance(expr, ast.Compare) and isinstance(only(expr.ops), ast.Eq):
                                expected = only(expr.comparators)
                                value = bound[name(expr.left)]
                                if (
                                    isinstance(expected, ast.Constant)
                                    and isinstance(value, ast.Constant)
                                    and type(expected.value) is str
                                    and value.value == expected.value
                                    and len(value.value) <= 64
                                    and not any(
                                        isinstance(x, ast.Name)
                                        and x.id == expr.left.id
                                        and isinstance(x.ctx, ast.Store)
                                        for x in ast.walk(fn)
                                    )
                                ):
                                    guards.append((owner, expr, "selector", value.value, n))
                                    break
                        cur = container
                    else:
                        raise ValueError("Unprotected edit")
                else:
                    symbol = path + "::" + dest
                    calls.append((owner, n, symbol))
                    pending.append(
                        (symbol, functions[dest], arguments(functions[dest], n), owner == sid)
                    )
                check(len(calls) + len(guards) + len(reads) <= policy.LIMIT, "Use limit")
    check(calls, "No consumed helper")
    return calls, guards, reads


def propose(ctx, old, sid):
    target, companion, child, ops = edits(ctx, old, sid)
    path = target.partition("::")[0]
    route(old, sid, target, child, ctx.base.files)
    result = dict(kind="closed-call", action="remove", reason=policy.REASON, assumptions=[])
    for i, (key, side) in enumerate(SIDES):
        rev = getattr(ctx, key)
        test = rev.node(sid)
        check(
            test.name.startswith("test_")
            and not test.decorator_list
            and ast.unparse(test.args) == ("self" if child else ""),
            "Active fixture",
        )
        functions, binding, owner_names, provider_names, unit = startup(
            rev, sid.partition("::")[0], path, child
        )
        operations = [pair[i] for pair in ops]
        extra = rev.node(companion) if child or i else None
        if child:
            invocations, guards = collection(test, target, rev.node(target), unit, operations)
            calls = [(sid, c, target) for c in invocations]
            reads = []
        else:
            calls, guards, reads = consumers(
                sid, test, target, functions, owner_names, provider_names
            )
            namespace = prism_events.resolve(rev.files, sid.partition("::")[0], revision=key)
            for caller, call, destination in calls:
                if caller == sid:
                    check(namespace.names[name(call.func)] == destination, "Wrong provider")
        result[side] = policy.side(
            sid, target, test, binding, operations, extra, calls, guards, reads
        )
        result[side]["data"] = {p: same_data(ctx, p) for _, _, p in reads}
        check(len(result[side]["steps"]) <= 32, "Trace budget")
    check(result["before"]["cut"] == result["after"]["cut"], "Mixed bypass")
    return result


def infer(pair, old, tests, selected, *, extra, revisions, cold=False, unsupported=None):
    if not (
        revisions
        and extra
        and len(tests) <= 128
        and len(pair.head.files) <= 10
        and len(old.changes) in {4, 5}
        and any(is_test_file(c["path"]) for c in old.changes)
    ):
        return {}
    out = {}
    try:
        ctx = Context(pair, extra, revisions)
        if not (ctx.base.receipt and ctx.head.receipt):
            return out
        for sid in sorted(selected.intersection(tests)):
            try:
                work = Context(pair, extra, revisions) if cold else ctx
                work.begin()
                out[sid] = propose(work, old, sid)
            except DECLINE as exc:
                if unsupported is not None:
                    from scripts.scope_companion import Blocked

                    unsupported[sid] = "Bypass not established: " + (
                        str(exc) if isinstance(exc, Blocked) else "unsupported input"
                    )
                continue
    except DECLINE:
        return {}
    return out
