"""Slice A. Prove an independent policy binding at construction.

Only a first literal construction and a leading super call. The last
star export must unconditionally supply the class. No response dispatch
or subsequent use of those options is inferred from construction.
"""

import ast
import tomllib
from functools import lru_cache
from itertools import pairwise

from codeimpact import analyzer
from codeimpact.models import Recommendation, SourceLocation, SourceRange
from codeimpact.partial_bindings import audit, dotted, passive
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require, span


def one(items):
    values = list(items)
    require(len(values) == 1)
    return values[0]


def module(source, names):
    tree = ast.parse(source)
    scope = audit(tree.body)
    require(not scope.wildcard and names.isdisjoint(scope.blocked))
    for node in ast.walk(tree):
        for dec in getattr(node, "decorator_list", []):
            if isinstance(dec, ast.Call):
                require(
                    dotted(dec.func) == "pytest.mark.parametrize"
                    and not any(
                        isinstance(arg, ast.Call) for arg in ast.walk(dec) if arg is not dec
                    )
                )
            else:
                require(
                    dotted(dec) in {"abc.abstractmethod", "property", "abstractmethod", "dataclass"}
                )
        if isinstance(node, ast.ClassDef):
            require(
                not node.keywords
                and all(
                    isinstance(v, (ast.FunctionDef, ast.AsyncFunctionDef))
                    or isinstance(v, ast.Expr)
                    and isinstance(v.value, ast.Constant)
                    or isinstance(v, ast.AnnAssign)
                    and isinstance(v.target, ast.Name)
                    and (v.value is None or passive(v.value))
                    for v in node.body
                )
            )
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            require(
                not any(
                    isinstance(n, ast.Call)
                    for d in node.args.defaults + node.args.kw_defaults
                    if d
                    for n in ast.walk(d)
                )
            )
    for stmt in tree.body:
        if isinstance(
            stmt, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            continue
        if isinstance(stmt, ast.If):
            require(
                all(isinstance(x, (ast.Import, ast.ImportFrom)) for x in stmt.body + stmt.orelse)
            )
            require(not any(isinstance(n, ast.Call) for n in ast.walk(stmt.test)))
        else:
            require(
                isinstance(stmt, ast.Assign)
                and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
                and (passive(stmt.value) or isinstance(stmt.value, ast.Subscript))
                and not any(isinstance(n, ast.Call) for n in ast.walk(stmt.value))
            )
    return tree, scope.counts


def initializer(tree, name, bases):
    cls = one(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)
    require(
        not cls.keywords
        and not cls.decorator_list
        and not cls.type_params
        and [dotted(b) for b in cls.bases] == bases
    )
    for stmt in cls.body:
        require(
            isinstance(stmt, ast.FunctionDef)
            and (not stmt.name.startswith("__") or stmt.name == "__init__")
            and all(dotted(d) == "abc.abstractmethod" for d in stmt.decorator_list)
        )
    fn = one(n for n in cls.body if n.name == "__init__")
    args = fn.args
    require(
        not fn.decorator_list
        and not fn.type_params
        and not args.kwonlyargs
        and not args.vararg
        and not args.kwarg
        and not args.posonlyargs
        and args.args
        and args.args[0].arg == "self"
        and all(passive(d) for d in args.defaults)
        and not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            for n in ast.walk(fn)
        )
    )
    return fn


def bind(fn, call):
    names = [p.arg for p in fn.args.args[1:]]
    defaults = fn.args.defaults
    require(not call.args and len(names) == len(set(names)))
    kwargs = {k.arg: k.value for k in call.keywords}
    require(
        len(call.keywords) == len(kwargs)
        and kwargs.keys() <= set(names)
        and set(names[: len(names) - len(defaults)]) <= kwargs.keys()
    )
    return dict(zip(names[len(names) - len(defaults) :], defaults, strict=True)) | kwargs


def normalization(fn):
    """Walk only passive field copies and None defaults to the set binding."""
    params = {a.arg for a in fn.args.args[1:]}
    require(not params & {"super", "self", "set"})
    default = None
    require(not audit(fn.body, local=True).counts["set"])
    for node in fn.body:
        if isinstance(node, ast.If):
            require(not node.orelse and len(node.body) == 1)
            stmt = node.body[0]
            require(
                isinstance(stmt, ast.Assign)
                and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
            )
            key = stmt.targets[0].id
            require(key in params and ast.unparse(node.test) == f"{key} is None")
            if isinstance(stmt.value, ast.Set):
                require(
                    all(
                        isinstance(x, ast.Constant) and type(x.value) is str
                        for x in stmt.value.elts
                    )
                )
                default = key
            else:
                require(ast.unparse(stmt.value) == "set()")
            continue
        require(
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Attribute)
            and dotted(node.target.value) == "self"
            and node.target.attr in params
        )
        key = node.target.attr
        if key != default:
            require(dotted(node.value) == key)
            continue
        expr = node.value
        if isinstance(expr, ast.SetComp):
            it = one(expr.generators)
            require(
                not it.ifs
                and not it.is_async
                and isinstance(it.target, ast.Name)
                and dotted(it.iter) == key
                and ast.unparse(expr.elt) == f"{it.target.id}.upper()"
            )
        else:
            require(dotted(expr) == key)
        return key, span(node), isinstance(expr, ast.SetComp)
    raise Unsupported


def driver(test, counts, metadata):
    require(
        not any(
            counts[k] for k in ("setup_function", "setup_module", "pytestmark", "aiohttp_client")
        )
    )
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(test)))
    if isinstance(test, ast.FunctionDef):
        require(not ast.unparse(test.args))
        return "ordinary"
    # Treat normal pytest plugin and fixture behavior as a conditional contract.
    require(ast.unparse(test.args) == "aiohttp_client: pytest_aiohttp.plugin.AiohttpClient")
    config = tomllib.loads(metadata.get("pyproject.toml", ""))
    require(
        config["tool"]["pytest"]["ini_options"]["asyncio_mode"] == "auto"
        and any(
            s.startswith("pytest-aiohttp==")
            for s in metadata.get("requirements_ci.txt", "").splitlines()
        )
    )
    return "pytest auto"


def trace(snapshot, sid, target, metadata, parse=module):
    provider, method = target.split("::")
    root, leaf = provider.split("/")
    base = method.split(".")[0]
    package = root + "/__init__.py"
    client, name = sid.split("::")
    files = snapshot.files
    require(root + ".py" not in files and not any(p.startswith("src/" + root + "/") for p in files))
    test_tree, counts = parse(files[client], frozenset())
    test = one(
        n
        for n in test_tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name
    )
    mode = driver(test, counts, metadata)
    stmt = test.body[0]
    require(
        counts[name] == 1
        and not test.decorator_list
        and isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], ast.Name)
        and isinstance(stmt.value, ast.Call)
        and isinstance(stmt.value.func, ast.Name)
    )
    call = stmt.value
    symbol = call.func.id
    scope = audit(test.body, local=True)
    require(
        not scope.wildcard
        and counts[symbol] == 1
        and not scope.counts[symbol]
        and symbol not in scope.blocked | audit(test_tree.body).blocked
        and not any(isinstance(n, ast.arg) and n.arg == symbol for n in ast.walk(test.args))
    )
    imp, child = one(
        (n, a.name)
        for n in test_tree.body
        if isinstance(n, ast.ImportFrom) and not n.level and n.module == root
        for a in n.names
        if (a.asname or a.name) == symbol
    )
    exports = ast.parse(files[package]).body
    require(not child.startswith("_") and exports and len(exports) <= 2)
    watched = {base, child, "super", "set", "__all__", "__getattr__"}
    for item in exports:
        require(
            isinstance(item, ast.ImportFrom)
            and item.level == 1
            and item.module
            and ast.unparse(item) == f"from .{item.module} import *"
            and f"{root}/{item.module}/__init__.py" not in files
        )
        tree, bindings = parse(files[f"{root}/{item.module}.py"], frozenset(watched))
        require(not bindings["__all__"] and not bindings["__getattr__"])
    require(
        exports[-1].module + ".py" == leaf
        and bindings[child] == bindings[base] == 1
        and not bindings["super"]
        and not bindings["set"]
    )
    parent = initializer(tree, base, [])
    ctor = initializer(tree, child, [base])
    values = bind(ctor, call)
    require(
        all(
            isinstance(n, ast.Constant)
            or isinstance(n, ast.Set)
            and all(isinstance(x, ast.Constant) for x in n.elts)
            for n in values.values()
        )
    )
    first = ctor.body[0]
    require(
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Call)
        and ast.unparse(first.value.func) == "super().__init__"
        and not {"super", "__class__", "self"}
        & (values.keys() | audit(ctor.body, local=True).counts.keys())
    )
    forwarded = bind(parent, first.value)
    key, operation, modern = normalization(parent)
    require(
        all(dotted(k.value) in values for k in first.value.keywords)
        and dotted(forwarded[key]) == key
        and isinstance(values[key], ast.Constant)
        and values[key].value is None
    )
    return dict(
        client=client,
        provider=provider,
        call=span(call),
        definition=span(ctor),
        package=package,
        package_import=span(imp),
        export=span(exports[-1]),
        forward=span(first.value),
        target=span(parent),
        outcome="setup",
        driver=mode,
        path=[provider + "::" + child + ".__init__", target],
        modern=modern,
        field=key,
        operations={"normalize" if modern else "assign": operation},
    )


def prove(request, report, metadata):
    targets = [s for s in report.changed if s.endswith(".__init__") and s.count("/") == 1]
    if (
        len(targets) != 1
        or report.removed
        or request.base.files.keys() != request.head.files.keys()
    ):
        return {}
    path = targets[0].split("::")[0]
    if ".upper()" not in request.head.files.get(path, "") or any(
        len(s.files) > 16
        or sum(map(len, s.files.values())) > 100000
        or any(p.endswith("conftest.py") for p in s.files)
        or s.files.get("tests/__init__.py", "").strip()
        for s in (request.base, request.head)
    ):
        return {}
    nodes = {n.id: n for n in report.nodes}
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    tests = [s for s, n in nodes.items() if n.kind == "test" and s not in report.changed]
    if len(tests) > 64:
        return {}
    result = {}
    parse = lru_cache(maxsize=16)(module)
    for sid in tests:
        if sid in report.impacted:
            continue
        try:
            rows = {}
            checked = None
            for side, snapshot in (("before", request.base), ("after", request.head)):
                row = trace(
                    snapshot,
                    sid,
                    targets[0],
                    metadata.get("base" if side == "before" else "head", {}),
                    parse,
                )
                previous = checked
                checked = [
                    hop(edges, row[a] + MODULE, row[b] + MODULE, "import", side, [row[site]]).id
                    for a, b, site in (
                        ("client", "package", "package_import"),
                        ("package", "provider", "export"),
                    )
                ]
                require(previous is None or checked == previous)
                require(
                    all(s in nodes for s in row["path"])
                    and all((a, b, "call") not in edges for a, b in pairwise([sid, *row["path"]]))
                )
                rows[side] = row
            a, b = rows.values()
            require(
                not a["modern"]
                and b["modern"]
                and a["path"] == b["path"]
                and a["field"] == b["field"]
                and a["driver"] == b["driver"]
            )
            result[sid] = dict(**rows, verified_edges=checked)
        except (Unsupported, KeyError, ValueError, SyntaxError, RecursionError, TypeError):
            continue
    return result


def add(index, sid, row):
    for (src, dst), site, definition in zip(
        pairwise([sid, *row["path"]]), ("call", "forward"), ("definition", "target"), strict=True
    ):
        start, end = row[site]
        path = src.split("::")[0]
        op, (lo, hi) = next(iter(row["operations"].items()))
        index.ranges[dst] = SourceRange(line=row[definition][0], end_line=row[definition][1])
        index.add_edge(
            src,
            dst,
            "call",
            f"{path}:{start} binds policy options. {op} at {row['provider']}:{lo}-{hi}",
            SourceLocation(path=path, line=start, end_line=end),
        )


def upgrade(report, proof):
    indexes = []
    for side in ("before", "after"):
        index = analyzer.Index(nodes={n.id: n for n in report.nodes})
        for sid, records in proof.items():
            add(index, sid, records[side])
        indexes.append(index)
    edges = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *edges.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    impacted = set(report.impacted)
    for sid, records in proof.items():
        middle, target = records["before"]["path"]
        impacted.update([sid, middle])
        seed = Recommendation(
            symbol=sid,
            reason="Resolved call path",
            path_revision="both",
            score=0,
            distance=0,
            evidence_path=[],
            evidence_edges=[],
        )
        report.recommendations.append(
            replacement(
                report, seed, [edges[sid, middle, "call"], edges[middle, target, "call"]], True
            )
        )
    report.recommendations.sort(key=lambda r: (-r.score, r.symbol))
    report.impacted = sorted(impacted - set(report.changed))
    report.stats.update(
        impacted=len(report.impacted),
        recommended_tests=len(report.recommendations),
        edges=len(report.edges),
    )
