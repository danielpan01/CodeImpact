"""Independent backward checker for isolated companion and helper bypasses.

Consumes source, authenticated configuration and the original graph. The
proposal supplies only its target and changed operand locations. These are
checked by masking and comparing the remaining syntax. The checker never
reads the forward walk or any of its bindings, calls or branch decisions.
"""

import ast
import builtins
import copy
import hashlib
import inspect
import json
import sys
import tomllib
from collections import defaultdict
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.github import MAX_TREE_ENTRIES
from codeimpact.real_evaluate import blob_hash, canonical_hash, require
from scripts import prism_cut_contract as policy
from scripts import prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, check_sites, module, only, span


def changed(ctx, old, sid, row):
    """Each changed operand must suffice and be necessary to erase the pair diff."""
    target = row["before"]["target"]
    path, _, key = target.partition("::")
    owner = sid.partition("::")[0]
    required = {module(path), module(owner), target}
    rest = set()
    for c in old.changes:
        require(c["path"] == c["symbol"].partition("::")[0], "Wrong edit owner")
        if c["symbol"] in required:
            require(c["status"] == "modified", "Missing revision")
        else:
            require(c["path"] == owner, "Other operation")
            rest.add(c["symbol"])
    require(
        len(old.changes) == 3 + len(rest)
        and required == required.intersection(c["symbol"] for c in old.changes),
        "Incomplete edit set",
    )
    child = "." in sid.partition("::")[2]
    companion = only(s for s in rest if isinstance(ctx.head.node(s), ast.FunctionDef))
    require(
        "." not in key
        and not is_test_file(path)
        and is_test_file(owner)
        and ctx.base.files.keys() == ctx.head.files.keys()
        and [
            p
            for p in ctx.head.files
            if p not in {owner, path} and ctx.head.files[p] != ctx.base.files[p]
        ]
        == []
        and companion != sid
        and ctx.head.node(companion).name.startswith("test_"),
        "Invalid isolated pair",
    )
    if child:
        cls = companion.rpartition(".")[0]
        require(rest == {companion, cls} and cls != sid.rpartition(".")[0], "Companion receiver")
        require(all(c["status"] == "modified" for c in old.changes), "Changed inventory")
    else:
        require(
            len(rest) == 1
            and only(c["status"] for c in old.changes if c["symbol"] == companion) == "added",
            "Active companion",
        )

    residual = []
    operations = []
    for k, side in SIDES:
        rev = getattr(ctx, k)
        provider = rev.tree(path)
        consumer = rev.tree(owner)
        fn = rev.node(target)
        require(isinstance(fn, ast.FunctionDef) and fn in provider.body, "Wrong function")
        points = row[side]["operations"]
        require(len(points) in range(1, 5) and points == sorted(points), "Unordered edits")
        nodes = [
            only(
                node
                for stmt in fn.body
                for node in ast.walk(stmt)
                if isinstance(node, ast.expr) and span(node) == point
            )
            for point in points
        ]
        require(len(set(nodes)) == len(points), "Duplicate operand")
        operations.append(nodes)
        mask = {n: ast.Constant(None) for n in nodes}
        if child or k == "head":
            peer = rev.node(companion)
            if child:
                mask[peer] = ast.copy_location(
                    ast.FunctionDef(
                        name=peer.name,
                        args=peer.args,
                        body=[],
                        decorator_list=peer.decorator_list,
                        returns=peer.returns,
                        type_params=peer.type_params,
                    ),
                    peer,
                )
            else:
                require(peer in consumer.body, "Nested registration")
        masked = copy.deepcopy(provider, {id(n): v for n, v in mask.items()})
        clone = copy.deepcopy(consumer, {id(n): v for n, v in mask.items()})
        if not child and k == "head":
            clone.body.pop(consumer.body.index(peer))
        residual.append((ast.dump(masked), ast.dump(clone)))
    require(residual[0] == residual[1], "Independent syntax difference")
    for a, b in zip(*operations, strict=True):
        require(
            ast.dump(a) != ast.dump(b)
            and (
                (isinstance(a, ast.Constant) and isinstance(b, ast.Constant))
                or child
                and isinstance(a, ast.Subscript)
                and isinstance(a.slice, ast.Constant)
                and isinstance(b, ast.Name)
                and ast.dump(a.value) == ast.dump(b)
            ),
            "Unrecognized operand",
        )
    return target, companion, child, operations


def graph(old, sid, target, child, files):
    witness = old.witnesses[sid]
    consumer = module(sid.partition("::")[0])
    provider = module(target.partition("::")[0])
    key = only(witness["evidence_edges"])
    start, kind, end, base, head = old.edges[key]
    require(
        sid in old.order
        and sid not in old.proof
        and sid not in old.veto
        and witness["symbol"] == sid
        and witness["path_revision"] == "both"
        and witness["evidence_path"] == [sid, end]
        and start == sid
        and (kind, end, witness["kind"])
        == (("call", target, "resolved") if child else ("module", consumer, "conservative"))
        and base
        and head
        and len(old.edges) <= 2048,
        "Detached prior path",
    )
    for side in (3, 4):
        # Saturate the original adjacency matrix before looking at edge types.
        seen = {sid}
        while True:
            larger = seen | {e[2] for e in old.edges.values() if e[0] in seen and e[side]}
            require(len(larger) <= 32, "Traversal bound")
            if larger == seen:
                break
            seen = larger
        require({provider, consumer} <= seen, "Missing dependency")
        for edge, (a, k, b, *sites) in old.edges.items():
            if a not in seen or not sites[side - 3]:
                continue
            require(
                edge
                == hashlib.sha256(json.dumps((a, b, k), ensure_ascii=True).encode()).hexdigest()
                and a.partition("::")[0] in files
                and b.partition("::")[0] in files,
                "Invalid edge or source owner",
            )
            if k == "module":
                require(b == module(a.partition("::")[0]), "Foreign module")
            elif k == "import":
                require(a.endswith("::<module>") and b.endswith("::<module>"), "Non-global import")
            else:
                require(child and edge == key, "Independent dependency")


def configuration(rev):
    """Validate the local source inventory against the supplied authenticated tree."""
    raw = rev.extra.get("pyproject.toml", "")
    require(len(raw) <= 8192 and rev.extra.keys() <= {"pyproject.toml"}, "Nonstandard runner")
    data = tomllib.loads(raw)
    for table, fields in data.items():
        if table == "build-system":
            continue
        require(
            table == "tool"
            and all(
                name == "poetry" and "plugins" not in entries and "scripts" not in entries
                for name, entries in fields.items()
            ),
            "Alternate registration",
        )
    tree = rev.receipt["receipt"]["tree"]
    require(
        tree["truncated"] is False and len(tree["tree"]) <= MAX_TREE_ENTRIES, "Incomplete inventory"
    )
    tracked = {p: blob_hash(content.encode()) for p, content in (rev.files | rev.extra).items()}
    for entry in tree["tree"]:
        p = entry["path"]
        if p.endswith(".py") or PurePosixPath(p).name in {
            "pytest.ini",
            ".pytest.ini",
            "pyproject.toml",
            "tox.ini",
            "setup.cfg",
        }:
            require(
                entry["mode"] in ("100644", "100755") and tracked.pop(p) == entry["sha"],
                "Source identity",
            )
    require(not tracked, "Missing inventory")


def plain(fn, imports):
    a = fn.args
    require(
        not (a.posonlyargs or a.kwonlyargs or fn.type_params) and len(a.args) <= 16,
        "Parameter bound",
    )
    for d in a.defaults:
        require(isinstance(d, ast.Constant), "Eager default")
    annotations = [fn.returns] + [p.annotation for p in ast.walk(a) if isinstance(p, ast.arg)]
    for node in filter(None, annotations):
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        require(
            ast.unparse(node) in policy.ANNOTATIONS
            and names - {"str", "bool", "int", "float", "dict"} <= imports,
            "Eager annotation",
        )


def class_members(cls, definitions, imports, test):
    require(not (cls.keywords or cls.decorator_list or cls.type_params), "Dynamic class")
    unit = test and cls.name.startswith("Test")
    if unit:
        require(
            ast.unparse(only(cls.bases)) == "unittest.TestCase" and "unittest" in imports,
            "Runner base",
        )
    else:
        require(
            all(
                isinstance(n, ast.Name) and n.id in definitions | {"dict", "object"}
                for n in cls.bases
            ),
            "Unknown base",
        )
    methods = set()
    for n in cls.body:
        if isinstance(n, ast.FunctionDef):
            plain(n, set())
            require(
                not n.decorator_list
                and n.name
                not in methods | {"__init_subclass__", "__set_name__", "__class_getitem__"},
                "Method",
            )
            methods.add(n.name)
            if unit:
                require(
                    n.name.startswith("test_") and ast.unparse(n.args) == "self", "Lifecycle entry"
                )
        elif isinstance(n, ast.Assign) and not unit:
            require(
                isinstance(only(n.targets), ast.Name)
                and not n.targets[0].id.startswith("__")
                and all(
                    isinstance(x, (ast.Constant, ast.List, ast.Load)) for x in ast.walk(n.value)
                ),
                "Eager class state",
            )
        else:
            require(
                isinstance(n, ast.Pass)
                and not unit
                or isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Constant),
                "Execution at class creation",
            )
    if not unit:
        definitions.add(cls.name)


def scope(rev, sid, target, child):
    """Prove sole ownership by considering every possible publisher of a name."""
    configuration(rev)
    path = target.partition("::")[0]
    consumer = sid.partition("::")[0]
    package, unit = path.removeprefix("src/").removesuffix(".py").split("/")
    folder = PurePosixPath(path).parent
    tests = PurePosixPath(consumer).parent
    require(
        str(folder / "__init__.py") in rev.files
        and tests.name == str(tests)
        and tests.name != package
        and unit != "__init__"
        and {tests.name, package}.isdisjoint(sys.stdlib_module_names | policy.IMPORTS)
        and len(rev.files) <= 10,
        "Ambiguous package",
    )
    functions = {}
    declarations = {}
    linked = []
    for p in sorted(rev.files, key=lambda s: s != path):
        file = PurePosixPath(p)
        init = file.name == "__init__.py"
        require(
            file.stem.isidentifier()
            and file.stem not in sys.stdlib_module_names | policy.IMPORTS
            and file.stem.isascii()
            and file.name != "conftest.py"
            and (
                file.parent in {folder, tests}
                and (child or init or p in {path, consumer})
                or init
                and str(file.parent) in {".", "src"}
            ),
            "Foreign sibling",
        )
        names = {}
        classes = set()
        imported = set()
        for n in rev.tree(p).body:
            batch = []
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
                continue
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                require(not init, "Declaration in facade")
                if isinstance(n, ast.FunctionDef):
                    plain(n, imported)
                    if file.parent == tests:
                        require(
                            n.name.startswith("test_")
                            and not (n.args.vararg or n.args.kwarg or n.args.defaults),
                            "Consumer fixture",
                        )
                        if n.decorator_list:
                            mark = only(n.decorator_list)
                            require(
                                "pytest" in imported
                                and isinstance(mark, ast.Call)
                                and ast.unparse(mark.func) == "pytest.mark.parametrize"
                                and not mark.keywords,
                                "Unknown decorator",
                            )
                            params, rows = mark.args
                            fields = [arg.arg for arg in n.args.args]
                            require(
                                isinstance(params, ast.Constant)
                                and fields
                                and "request" not in fields
                                and fields == [s.strip() for s in params.value.split(",")]
                                and isinstance(rows, ast.List)
                                and 0 < len(rows.elts) <= 32
                                and all(
                                    isinstance(v, (ast.List, ast.Tuple, ast.Load, ast.Constant))
                                    for v in ast.walk(rows)
                                ),
                                "Eager parameter",
                            )
                            if len(fields) > 1:
                                for item in rows.elts:
                                    require(
                                        isinstance(item, (ast.List, ast.Tuple))
                                        and len(item.elts) == len(fields),
                                        "Parameter arity",
                                    )
                        else:
                            require(not n.args.args, "Fixture request")
                    else:
                        require(
                            not n.decorator_list and not n.name.startswith("test"),
                            "Production hook",
                        )
                        if p == path:
                            functions[n.name] = n
                else:
                    require(child and p != path, "Unsupported provider class")
                    class_members(n, classes, imported, file.parent == tests)
                batch = [(n.name, "declaration")]
            else:
                require(
                    isinstance(n, (ast.Import, ast.ImportFrom))
                    and all(not a.asname for a in n.names),
                    "Active startup",
                )
                keys = [a.name for a in n.names]
                if isinstance(n, ast.Import):
                    require(
                        set(keys) <= policy.IMPORTS | ({package} if child else set()),
                        "Unknown prerequisite",
                    )
                    batch = [(k, "external") for k in keys]
                elif n.level:
                    require(init and n.level == 1, "Partial import")
                    if n.module:
                        require(
                            not child
                            and file.parent == folder
                            and n.module == unit
                            and unit not in keys
                            and set(keys) <= functions.keys(),
                            "Competing package binding",
                        )
                    else:
                        require(
                            child
                            and all(
                                str(file.parent / f"{k}.py") in rev.files
                                or str(file.parent / k / "__init__.py") in rev.files
                                for k in keys
                            ),
                            "Missing child",
                        )
                elif n.module in policy.MEMBERS:
                    require(set(keys) <= set(policy.MEMBERS[n.module]), "Foreign member")
                elif child:
                    require(
                        n.module == package
                        and all(str(folder / f"{k}.py") in rev.files for k in keys),
                        "Unknown publisher",
                    )
                    if p == consumer:
                        require(keys == [unit], "Not the child")
                        linked.append(n)
                else:
                    require(p == consumer and n.module == f"{package}.{unit}", "Unknown provider")
                    linked.append(n)
                    exports = declarations[path]
                    if keys == ["*"]:
                        batch = [(k, v) for k, v in exports.items() if not k.startswith("_")]
                    else:
                        require(set(keys) <= functions.keys(), "Unknown export")
                if not batch:
                    batch = [(k, "named") for k in keys]
                imported.update(k for k, _ in batch)
            for k, kind in batch:
                require(
                    k.isascii()
                    and k not in vars(builtins)
                    and (
                        k == "pytest"
                        and kind == "external"
                        or not k.lower().startswith(
                            ("__", "pytest", "setup", "teardown", "load_tests")
                        )
                    )
                    and (k not in names or names[k] == kind == "external"),
                    "Global overwrite",
                )
                names[k] = kind
        declarations[p] = names
    require(0 < len(functions) <= 16, "Declaration count")
    return functions, only(linked), declarations


def zero_list(test, provider, sid, target, nodes):
    """Start at the edited iterable and demand dominating statements in reverse."""
    first, condition, output = provider.body[
        int(ast.get_docstring(provider, clean=False) is not None) :
    ]
    loop = only(condition.orelse)
    require(
        isinstance(loop, ast.For)
        and [loop.iter] == nodes
        and isinstance(condition, ast.If)
        and not provider.args.vararg
        and not provider.args.kwarg
        and not any(
            isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.NamedExpr,
                    ast.Nonlocal,
                    ast.Global,
                    ast.Try,
                    ast.Import,
                    ast.ImportFrom,
                    ast.Delete,
                    ast.ClassDef,
                    ast.FunctionDef,
                    ast.Match,
                ),
            )
            for n in ast.walk(loop)
        ),
        "Other route into edited operation",
    )
    argument = only(provider.args.args).arg
    local = only(first.targets).id
    require(
        not {argument, local} & {"len", "list"}
        and argument != local
        and isinstance(first, ast.Assign)
        and ast.unparse(first.value) == "{}"
        and isinstance(output, ast.Return)
        and isinstance(output.value, ast.Name)
        and output.value.id == local
        and not any(
            isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id in {"len", "list"}
            for n in ast.walk(provider)
        ),
        "Mutated input or builtin",
    )
    guard = condition.test
    require(
        isinstance(guard, ast.Compare)
        and isinstance(only(guard.ops), ast.Eq)
        and isinstance(only(guard.comparators), ast.Constant)
        and type(guard.comparators[0].value) is int
        and guard.comparators[0].value == 0
        and ast.unparse(guard.left) == f"len(list({argument}))",
        "Nonempty case",
    )
    yes = only(condition.body)
    key = only(yes.targets)
    require(
        isinstance(yes, ast.Assign)
        and isinstance(yes.value, ast.Constant)
        and isinstance(key, ast.Subscript)
        and isinstance(key.slice, ast.Constant)
        and ast.unparse(key.value) == local,
        "Additional route",
    )
    create, entry, *suffix = test.body[int(ast.get_docstring(test, clean=False) is not None) :]
    call = entry.value
    alias = only(create.targets).id
    result = only(entry.targets).id
    child = PurePosixPath(target.partition("::")[0]).stem
    require(
        isinstance(entry, ast.Assign)
        and isinstance(create, ast.Assign)
        and isinstance(create.value, ast.List)
        and not create.value.elts
        and alias != result
        and not alias.startswith("__")
        and not result.startswith("__")
        and {alias, result}.isdisjoint({child, "self"})
        and isinstance(call, ast.Call)
        and not call.keywords
        and ast.unparse(call.func) == f"{child}.{provider.name}"
        and isinstance(only(call.args), ast.Name)
        and call.args[0].id == alias,
        "No sole empty list witness",
    )
    for stmt in suffix:
        assertion = stmt.value
        require(
            isinstance(stmt, ast.Expr)
            and isinstance(assertion, ast.Call)
            and ast.unparse(assertion.func) == "self.assertEqual"
            and not assertion.keywords
            and len(assertion.args) == 2
            and ast.unparse(assertion.args[0]) == result
            and all(
                isinstance(n, (ast.Constant, ast.Dict, ast.List, ast.Load))
                for n in ast.walk(assertion.args[1])
            ),
            "Later invocation",
        )
    return [(sid, call, target)], [(target, guard, "empty", [], loop)], []


def bind(fn, node):
    args = fn.args
    require(not (args.vararg or args.kwarg), "Forwarding")
    defaults = [inspect.Parameter.empty] * (len(args.args) - len(args.defaults)) + args.defaults
    parameters = [
        inspect.Parameter(param.arg, inspect.Parameter.POSITIONAL_OR_KEYWORD, default=d)
        for param, d in zip(args.args, defaults, strict=True)
    ]
    values = inspect.Signature(parameters).bind(
        *node.args, **{kw.arg: kw.value for kw in node.keywords}
    )
    values.apply_defaults()
    return values.arguments


def selector(fn, node, arguments):
    # Find a dominating string-equality test with no stores to its formal.
    for branch in ast.walk(fn):
        if not isinstance(branch, ast.If):
            continue
        check = branch.test
        if not (
            isinstance(check, ast.Compare)
            and len(check.ops) == 1
            and isinstance(check.ops[0], ast.Eq)
            and isinstance(check.left, ast.Name)
            and check.left.id in arguments
            and isinstance(check.comparators[0], ast.Constant)
            and type(check.comparators[0].value) is str
            and len(check.comparators[0].value) <= 64
        ):
            continue
        value = arguments[check.left.id]
        if not (
            isinstance(value, ast.Constant)
            and value.value == check.comparators[0].value
            and any(node in ast.walk(stmt) for stmt in branch.orelse)
        ):
            continue
        require(
            all(
                isinstance(n.ctx, ast.Load)
                for n in ast.walk(fn)
                if isinstance(n, ast.Name) and n.id == check.left.id
            ),
            "Selector rebound",
        )
        return check, value.value
    raise ValueError("Edited function remains reachable")


def read_path(fn, node, bound, functions):
    require(
        len(node.args) == 2 and not node.keywords and ast.unparse(node.args[1]) == "'r'",
        "Open mode",
    )
    path = node.args[0].id
    assign = fn.body[1 if ast.get_docstring(fn, clean=False) is not None else 0]
    require(isinstance(assign, ast.Assign) and only(assign.targets).id == path, "Earlier read")
    invoke = assign.value
    param = only(invoke.args).id
    literal = bound[param]
    require(
        isinstance(literal, ast.Constant) and type(literal.value) is str, "Unknown read operand"
    )
    raw = literal.value
    file = PurePosixPath(raw)
    require(
        0 < len(raw) <= 128
        and raw.isascii()
        and str(file) == raw
        and not file.is_absolute()
        and all(s not in (".", "..") for s in file.parts)
        and raw.count(".") == 1
        and file.suffix
        and file.suffix.lower() not in {".py", ".pyc", ".pyo"},
        "Possible source observation",
    )
    validator = functions[invoke.func.id]
    result = only(n for n in ast.walk(validator) if isinstance(n, ast.Return)).value.id
    form = validator.args.args[0].arg
    store = only(
        n for n in ast.walk(validator) if isinstance(n, ast.Assign) and only(n.targets).id == result
    )
    require(
        ast.unparse(store.value) == f"os.path.abspath(os.path.normpath({form}))"
        and result not in {p.arg for p in validator.args.args}
        and store in validator.body
        and isinstance(validator.body[-1], ast.Return)
        and path != param,
        "Untrusted transform",
    )
    for actor, a, b in ((validator, form, result), (fn, param, path)):
        writes = [
            n.id
            for n in ast.walk(actor)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id in {a, b}
        ]
        require(writes == [b], "Reassigned path")
    return raw


def inspect_actor(fn, protected):
    """Check every use, including escapes and possible implicit calls."""
    loads = set()
    callees = set()
    ordinary = []
    for stmt in fn.body:
        for n in ast.walk(stmt):
            require(
                not isinstance(
                    n,
                    (
                        ast.ClassDef,
                        ast.FunctionDef,
                        ast.AsyncFunctionDef,
                        ast.Yield,
                        ast.YieldFrom,
                        ast.Import,
                        ast.ImportFrom,
                        ast.Global,
                        ast.Nonlocal,
                        ast.Starred,
                        ast.NamedExpr,
                        ast.Match,
                        ast.Try,
                        ast.TryStar,
                        ast.AnnAssign,
                        ast.Delete,
                    ),
                ),
                "Unsupported body",
            )
            if isinstance(n, ast.Lambda):
                require(
                    ast.unparse(n.args) == only(n.args.args).arg
                    and isinstance(n.body, ast.Subscript)
                    and isinstance(n.body.slice, ast.Constant)
                    and ast.unparse(n.body.value) == n.args.args[0].arg,
                    "Unknown callback",
                )
            if isinstance(n, ast.Attribute):
                require(
                    n.attr in policy.ATTRIBUTES
                    and (n.attr == "index" or isinstance(n.ctx, ast.Load)),
                    "Dynamic member",
                )
                callees.add(n.value)
            if isinstance(n, ast.Name):
                require(not n.id.startswith("__"), "Reflective access")
                if n.id in protected:
                    require(isinstance(n.ctx, ast.Load), "Shadowed binding")
                    if n.id not in {"Exception", "ValueError", "FileNotFoundError"}:
                        loads.add(n)
            if isinstance(n, ast.Call):
                callees.add(n.func)
                if isinstance(n.func, ast.Attribute):
                    require(
                        n.func.attr in policy.MEMBER_CALLS
                        or ast.unparse(n.func) in policy.SAFE_CALLS,
                        "Unknown method",
                    )
                else:
                    require(isinstance(n.func, ast.Name), "Unresolved call")
                    ordinary.append(n)
    require(
        loads <= callees
        and not {n.arg for n in ast.walk(fn) if isinstance(n, ast.arg)} & protected,
        "Alias or rebinding",
    )
    return ordinary


def disjoint(rev, test, sid, target, functions, declarations):
    path = target.partition("::")[0]
    owner = sid.partition("::")[0]
    actors = {path + "::" + name: fn for name, fn in functions.items()} | {sid: test}
    # Compute possible consumers of each provider without knowing a branch result.
    users = defaultdict(list)
    for caller, fn in actors.items():
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in functions:
                users[path + "::" + n.func.id].append((caller, n))
    active = {sid}
    while True:
        reachable = active | {
            callee
            for callee, sites in users.items()
            if callee != target and any(caller in active for caller, _ in sites)
        }
        if reachable == active:
            break
        active = reachable
    calls, guards, reads = [], [], []
    for caller in sorted(active):
        fn = actors[caller]
        names = declarations[caller.partition("::")[0]]
        ordinary = inspect_actor(fn, set(names) | set(vars(builtins)))
        incoming = [node for caller_site, node in users[caller] if caller_site in active]
        for node in ordinary:
            key = node.func.id
            if key in functions:
                dest = path + "::" + key
                require(key in names, "Absent export")
                if caller == sid:
                    prism_guard.check_import(rev.files, owner, key, dest)
                if dest != target:
                    bind(functions[key], node)
                    calls.append((caller, node, dest))
                    continue
            elif key != "open":
                require(key in policy.SAFE_CALLS, "Unresolved callable")
                continue
            require(
                caller != sid and (sid, only(incoming)) in users[caller], "Unsupported forwarding"
            )
            bound = bind(fn, incoming[0])
            if key == "open":
                reads.append((caller, node, read_path(fn, node, bound, functions)))
            else:
                condition, value = selector(fn, node, bound)
                guards.append((caller, condition, "selector", value, node))
    require(calls and len(calls) + len(guards) + len(reads) <= policy.LIMIT, "Call budget")
    return calls, guards, reads


def verify(pair, old, sid, row, *, extra, revisions):
    """Fail closed on any changed premise, malformed source or invented site."""
    try:
        require(extra and revisions, "Missing environment")
        ctx = Context(pair, extra, revisions)
        check_sites(ctx, sid, dict(row, action="exclude"))
        target, companion, child, ops = changed(ctx, old, sid, row)
        graph(old, sid, target, child, ctx.head.files)
        expected = dict(action="remove", kind="closed-call", reason=policy.REASON, assumptions=[])
        for i, (key, side) in enumerate(SIDES):
            rev = getattr(ctx, key)
            functions, statement, names = scope(rev, sid, target, child)
            test = rev.node(sid)
            require(
                isinstance(test, ast.FunctionDef)
                and not test.decorator_list
                and test.name.startswith("test_")
                and ast.unparse(test.args) == ("self" if child else ""),
                "Independent setup",
            )
            data = {}
            if child:
                facts = zero_list(test, rev.node(target), sid, target, ops[i])
            else:
                facts = disjoint(rev, test, sid, target, functions, names)
                for _, _, path in facts[2]:
                    matches = []
                    for version in (ctx.base, ctx.head):
                        entries = version.receipt["receipt"]["tree"]["tree"]
                        require(len(entries) <= MAX_TREE_ENTRIES, "Large data inventory")
                        candidates = [e for e in entries if e["path"].lower() == path.lower()]
                        if candidates:
                            entry = only(candidates)
                            require(
                                entry["path"] == path
                                and entry["type"] == "blob"
                                and entry["mode"] in ("100644", "100755"),
                                "Data identity",
                            )
                        matches.append(candidates)
                    require(matches[0] == matches[1], "Observed data edited")
                    data[path] = matches[i][0]["sha"] if matches[i] else None
            peer = rev.node(companion) if (child or i) else None
            expected[side] = policy.side(sid, target, test, statement, ops[i], peer, *facts)
            expected[side]["data"] = data
        require(
            expected["before"]["cut"] == expected["after"]["cut"]
            and canonical_hash(expected) == canonical_hash(row),
            "Inconsistent withdrawal",
        )
    except DECLINE as exc:
        raise ValueError(f"Unverified companion bypass: {exc}") from exc
