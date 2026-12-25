"""Offline isolation of a direct, literal pytest registration in a closed source pair."""

import ast
from collections import defaultdict
from copy import copy
from pathlib import PurePosixPath

from codeimpact.analyzer import Index, import_targets, module_name
from codeimpact.discovery import is_test_file
from codeimpact.explicit_reexports import literal_assignment
from codeimpact.partial_bindings import PartialBindings, dotted, module_nodes
from codeimpact.pytest_fixtures import direct_pytest_import
from codeimpact.pytest_registration import direct_registrations
from scripts.postponed_imports import DYNAMIC, plain

MODULE = "::<module>"
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
MAX_FILES = 20
MAX_CHARS = 95_000
MAX_NODES = 14_000
MAX_EDGES = 512
MAX_TESTS = 64
MAX_REACHED = 96
DRIVERS = {"monkeypatch", "caplog", "event_loop"}
EXTERNAL = {
    "asyncio",
    "collections",
    "datetime",
    "functools",
    "itertools",
    "logging",
    "operator",
    "pytest",
    "random",
    "re",
    "sys",
    "threading",
    "time",
    "traceback",
    "typing",
    "unittest",
    "unittest.mock",
    "warnings",
}
TYPING = {
    "Any",
    "Callable",
    "Dict",
    "Generator",
    "Iterable",
    "Optional",
    "Sequence",
    "Type",
    "TypeVar",
    "Union",
}
BUILTINS = {
    "bool",
    "bytes",
    "dict",
    "enumerate",
    "float",
    "hasattr",
    "int",
    "isinstance",
    "iter",
    "len",
    "list",
    "max",
    "min",
    "next",
    "range",
    "str",
    "tuple",
    "callable",
    "Exception",
    "KeyError",
    "ValueError",
    "StopIteration",
    "TypeError",
    "RuntimeError",
    "DeprecationWarning",
    "RuntimeWarning",
    "UserWarning",
    "print",
}
LEVELS = {"logging." + name for name in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")}
EXTERNAL_READS = LEVELS | {
    "asyncio.get_event_loop",
    "asyncio.iscoroutinefunction",
    "asyncio.set_event_loop",
    "asyncio.sleep",
    "collections.defaultdict",
    "datetime.datetime",
    "functools.partial",
    "functools.wraps",
    "itertools.repeat",
    "logging.getLogger",
    "operator.not_",
    "pytest.mark",
    "pytest.raises",
    "random.random",
    "random.uniform",
    "sys.exc_info",
    "threading.Thread",
    "time.sleep",
    "traceback.format_exception_only",
    "warnings.warn",
}
DENIED = DYNAMIC | {"format", "format_map", "attrgetter", "methodcaller", "patch", "walk_stack"}


class Blocked(Exception):
    """An ambiguity that must keep the prior recommendation."""


def check(condition, reason):
    if not condition:
        raise Blocked(reason)


def site(path, node):
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    return [path, start, node.end_lineno]


def mark_product(mark, scope, path, fn):
    """Unchanged generator of rows over finite log levels and plain function objects."""
    check(len(mark.args) == 2 and not mark.keywords, "Unknown parametrization options")
    names, rows = mark.args
    check(
        isinstance(names, (ast.List, ast.Tuple))
        and isinstance(rows, ast.GeneratorExp)
        and len(rows.generators) == 2
        and isinstance(rows.elt, ast.Tuple),
        "Computed parameter table",
    )
    columns = [n.value for n in names.elts if isinstance(n, ast.Constant)]
    arguments = [a.arg for a in fn.args.args if a.arg not in DRIVERS]
    check(columns == arguments and len(columns) == len(names.elts), "Unbound parameter column")
    first, second = rows.generators
    call = first.iter
    check(
        not any(g.ifs or g.is_async for g in rows.generators)
        and isinstance(first.target, ast.Tuple)
        and isinstance(second.target, ast.Name)
        and isinstance(call, ast.Call)
        and dotted(call.func) == "itertools.product"
        and len(call.args) == len(call.keywords) == 1
        and call.keywords[0].arg == "repeat"
        and isinstance(call.keywords[0].value, ast.Constant)
        and type(call.keywords[0].value.value) is int
        and 1 <= call.keywords[0].value.value == len(first.target.elts) <= 3
        and isinstance(call.args[0], ast.Tuple)
        and 1 <= len(call.args[0].elts) <= 6
        and all(dotted(n) in LEVELS for n in call.args[0].elts)
        and isinstance(second.iter, ast.Tuple)
        and 1 <= len(second.iter.elts) <= 4
        and all(
            isinstance(n, ast.Name) and isinstance(scope.binding(path, n.id, mark), ast.FunctionDef)
            for n in second.iter.elts
        )
        and all(
            isinstance(scope.binding(path, k, mark), ast.Import) for k in ("itertools", "logging")
        ),
        "Unproved parameter generator",
    )
    targets = [*first.target.elts, second.target]
    check(
        all(isinstance(n, ast.Name) for n in targets + rows.elt.elts)
        and sorted(n.id for n in targets) == sorted(n.id for n in rows.elt.elts)
        and len(set(n.id for n in targets)) == len(targets) == len(columns),
        "Ambiguous generator row",
    )


def registration(scope, path, fn, changed):
    args = fn.args
    check(
        not (
            args.defaults
            or args.kw_defaults
            or args.kwarg
            or args.vararg
            or args.posonlyargs
            or args.kwonlyargs
            or any(p.annotation for p in args.args)
            or fn.returns
        ),
        "Unsupported test signature",
    )
    names = [a.arg for a in args.args]
    check(len(set(names)) == len(names) and "request" not in names, "Ambiguous parameters")
    check(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom))
            for stmt in fn.body
            for n in module_nodes(stmt)
        ),
        "Generator test registration",
    )
    marks = list(fn.decorator_list)
    if marks:
        check(direct_pytest_import(scope.binding(path, "pytest", marks[0])), "Unbound pytest mark")
    if isinstance(fn, ast.AsyncFunctionDef):
        check(marks and dotted(marks.pop(0)) == "pytest.mark.asyncio", "Unknown coroutine driver")
    if not marks:
        check(set(names) <= (set() if changed else DRIVERS), "Unknown fixture")
        return False
    check(
        len(marks) == 1
        and isinstance(marks[0], ast.Call)
        and dotted(marks[0].func) == "pytest.mark.parametrize",
        "Unknown test decorator",
    )
    if not changed and any(isinstance(x, ast.GeneratorExp) for x in marks[0].args):
        mark_product(marks[0], scope, path, fn)
        return False
    reduced = copy(fn)
    reduced.decorator_list = marks
    check(
        not set(names) & DRIVERS
        and (len(names) != 1 or marks[0].args and isinstance(marks[0].args[0], ast.Constant))
        and direct_registrations(Index(partials=scope), path, reduced, {"pytest"}),
        "Parametrization is not a direct literal table",
    )
    return True


def added_keywords(old, new):
    """A new keyword-only slot cannot displace any previous argument."""
    reduced = copy(new.args)
    names = {n.arg for n in old.args.kwonlyargs}
    reduced.kwonlyargs = []
    reduced.kw_defaults = []
    for param, default in zip(new.args.kwonlyargs, new.args.kw_defaults, strict=True):
        if param.arg in names:
            reduced.kwonlyargs.append(param)
            reduced.kw_defaults.append(default)
        else:
            check(
                (default is None or isinstance(default, ast.Constant))
                and (
                    param.annotation is None or dotted(param.annotation) in {"bool", "int", "str"}
                ),
                "New eager argument expression",
            )
    check(
        ast.dump(reduced) == ast.dump(old.args)
        and ast.dump(new.returns or ast.Pass()) == ast.dump(old.returns or ast.Pass()),
        "Changed default or signature",
    )


def changes(a, b):
    """Account for every changed top-level statement, including import order."""
    targets = set()
    for path in sorted(a.trees):
        left, right = a.trees[path].body, b.trees[path].body
        check(len(left) <= len(right), "Deleted registration or declaration")
        for i, new in enumerate(right):
            old = left[i] if i < len(left) else None
            if old and ast.dump(old) == ast.dump(new):
                continue
            check(
                isinstance(new, FUNCTIONS)
                and (old is None or type(old) is type(new) and old.name == new.name),
                "Changed initialization or declaration order",
            )
            if is_test_file(path):
                check(new.name.startswith("test_"), "Changed test helper")
                if old is None:
                    check(
                        not any(
                            isinstance(n, ast.Name) and n.id == new.name
                            for n in ast.walk(a.trees[path])
                        ),
                        "New binding captures a prior lookup",
                    )
            else:
                check(old is not None, "New production binding")
                added_keywords(old, new)
            targets.add(path + "::" + new.name)
    return targets


def imported(scope, node):
    check(all(not a.asname and a.name != "*" for a in node.names), "Aliased or wildcard import")
    if isinstance(node, ast.Import):
        check(
            all(a.name in EXTERNAL or a.name in scope.modules for a in node.names),
            "Unknown import initialization",
        )
        return
    check(not node.level and node.module, "Relative import")
    permitted = {"typing": TYPING, "datetime": {"timedelta"}}
    for name in node.names:
        member = name.name
        if node.module in permitted:
            check(member in permitted[node.module], "Unknown external member")
            continue
        check(
            node.module in scope.modules
            and not member.startswith(("test", "pytest", "__"))
            and (
                (node.module + "." + member in scope.modules)
                != (scope.scopes[scope.modules[node.module]].counts[member] == 1)
            ),
            "Unknown or competing import binding",
        )


def eager(expr, types):
    if isinstance(expr, ast.Subscript):
        return dotted(expr.value) in types and eager(expr.slice, types)
    if isinstance(expr, (ast.Tuple, ast.List)):
        return all(eager(n, types) for n in expr.elts)
    if isinstance(expr, ast.Constant):
        return expr.value is None or expr.value is Ellipsis
    return dotted(expr) in types | {"bool", "int", "str", "float", "Exception"}


def typing_alias(expr, types):
    if isinstance(expr, ast.Call):
        return (
            "TypeVar" in types
            and dotted(expr.func) == "TypeVar"
            and len(expr.args) == 1
            and isinstance(expr.args[0], ast.Constant)
            and type(expr.args[0].value) is str
            and all(k.arg == "bound" and eager(k.value, types) for k in expr.keywords)
        )
    return isinstance(expr, ast.Subscript) and eager(expr, types)


def header(fn, types, stable):
    check(not fn.decorator_list, "Eager decorator")
    args = fn.args
    annotations = [a.annotation for a in ast.walk(args) if isinstance(a, ast.arg)]
    check(all(n is None or eager(n, types) for n in [*annotations, fn.returns]), "Eager annotation")
    for n in [*args.defaults, *args.kw_defaults]:
        check(
            n is None
            or isinstance(n, ast.Constant)
            or dotted(n) in stable
            or isinstance(n, ast.Lambda)
            and not n.args.defaults
            and not n.args.kw_defaults
            and isinstance(n.body, ast.Constant),
            "Eager default",
        )


def declarations(scope, targets):
    aliases = {
        path: {
            n.targets[0].id
            for n in tree.body
            if isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and isinstance(n.targets[0], ast.Name)
            and (
                isinstance(n.value, ast.Subscript)
                or isinstance(n.value, ast.Call)
                and dotted(n.value.func) == "TypeVar"
            )
        }
        for path, tree in scope.trees.items()
    }
    literal = set()
    functions = {}
    for path, tree in scope.trees.items():
        bindings = scope.scopes[path]
        check(
            not bindings.wildcard
            and not bindings.blocked.intersection(bindings.counts)
            and all(
                c == 1
                and not k.lower().startswith(("setup", "teardown", "pytest_"))
                and k not in BUILTINS | DRIVERS | {"request", "pytestmark", "load_tests"}
                and (not k.startswith("__") or k in {"__all__", "__version__"})
                for k, c in bindings.counts.items()
            ),
            "Hook, shadow or rebinding",
        )
        types = set()
        stable = set()
        loggers = set()
        for n in tree.body:
            if plain(n):
                continue
            if isinstance(n, (ast.ImportFrom, ast.Import)):
                imported(scope, n)
                if isinstance(n, ast.Import):
                    for name in n.names:
                        if name.name == "logging":
                            types.add("logging.Logger")
                            stable.update(LEVELS)
                        if name.name == "operator":
                            stable.add("operator.not_")
                if isinstance(n, ast.ImportFrom):
                    for name in n.names:
                        source = scope.modules.get(n.module)
                        if n.module == "typing" or source and name.name in aliases[source]:
                            types.add(name.name)
                        if (
                            source
                            and source + "::" + name.name not in targets
                            and isinstance(scope.binding(source, name.name), FUNCTIONS)
                        ):
                            stable.add(name.name)
                continue
            if isinstance(n, FUNCTIONS):
                sid = path + "::" + n.name
                functions[sid] = n
                check(not n.type_params, "Generic definition")
                if is_test_file(path) and n.name.startswith("test_"):
                    if registration(scope, path, n, sid in targets):
                        literal.add(sid)
                else:
                    header(n, types, stable)
                if sid not in targets:
                    stable.add(n.name)
                continue
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
            ):
                name = n.targets[0].id
                if literal_assignment(n) or (
                    name == "__version__"
                    and isinstance(n.value, ast.Constant)
                    and type(n.value.value) is str
                ):
                    continue
                if typing_alias(n.value, types):
                    types.add(name)
                    continue
                if isinstance(n.value, ast.Call) and dotted(n.value.func) == "logging.getLogger":
                    check(
                        isinstance(scope.binding(path, "logging", n), ast.Import)
                        and not n.value.keywords
                        and len(n.value.args) == 1
                        and isinstance(n.value.args[0], ast.Constant)
                        and type(n.value.args[0].value) is str,
                        "Dynamic logger",
                    )
                    loggers.add(name)
                    continue
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
                call = n.value
                if isinstance(call.func, ast.Attribute) and dotted(call.func.value) in loggers:
                    if (
                        len(call.args) == 1
                        and not call.keywords
                        and (
                            call.func.attr == "setLevel"
                            and dotted(call.args[0]) in LEVELS
                            or call.func.attr == "addHandler"
                            and ast.unparse(call.args[0]) == "logging.NullHandler()"
                        )
                    ):
                        continue
            raise Blocked("Unsupported module or class initialization")
    return functions, literal


def source(snapshot):
    files = snapshot.files
    modules = {module_name(p): p for p in sorted(files)}
    check(
        len(modules) == len(files)
        and all(
            name
            and not set(PurePosixPath(path[:-3]).parts) & EXTERNAL
            and PurePosixPath(path).name != "conftest.py"
            for name, path in modules.items()
        ),
        "Fixture or driver shadowing",
    )
    trees = {p: ast.parse(files[p]) for p in sorted(files)}
    check(
        sum(sum(1 for _ in ast.walk(t)) for t in trees.values()) <= MAX_NODES,
        "Syntax budget exceeded",
    )
    for tree in trees.values():
        for node in ast.walk(tree):
            check(
                not isinstance(node, (ast.Global, ast.NamedExpr, ast.Delete))
                and not (isinstance(node, (ast.Import, ast.ImportFrom)) and node not in tree.body),
                "Runtime import or namespace mutation",
            )
            if isinstance(node, ast.arguments):
                params = [*node.posonlyargs, *node.args, *node.kwonlyargs]
                params.extend(a for a in (node.kwarg, node.vararg) if a)
                check(len(params) == len({a.arg for a in params}), "Ambiguous function signature")
    return PartialBindings(trees, modules, import_targets)


def member(scope, package, name):
    """Follow only same-spelling explicit re-exports, with no module escapes."""
    seen = set()
    while package in scope.modules and package not in seen:
        seen.add(package)
        value = scope.binding(scope.modules[package], name)
        if isinstance(value, FUNCTIONS):
            return True
        if not isinstance(value, ast.ImportFrom):
            return False
        package = value.module
    return False


def references(fn, path, scope):
    """Over-approximate reads, including arguments, branches and nested closures."""
    nodes = list(ast.walk(fn))
    parents = {child: n for n in nodes for child in ast.iter_child_nodes(n)}
    local = {n.arg for n in nodes if isinstance(n, ast.arg)}
    local.update(n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    local.update(n.name for n in nodes if isinstance(n, (*FUNCTIONS, ast.ExceptHandler)))
    available = scope.scopes[path].counts.keys() | local | BUILTINS
    names = set()
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            check(node.id in available and node.id not in DENIED, "Unresolved name or reflection")
            if node.id in scope.imports[path]:
                target = scope.imports[path][node.id][0]
                parent = parents.get(node)
                if target in scope.modules or target in EXTERNAL:
                    check(isinstance(parent, ast.Attribute), "Module namespace escapes")
                    if target in scope.modules:
                        check(member(scope, target, parent.attr), "Unresolved package member")
                    else:
                        check(dotted(parent) in EXTERNAL_READS, "Unsupported external operation")
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            if node.attr == "setattr" and dotted(node.value) == "monkeypatch":
                call = parents[node]
                check(
                    isinstance(call, ast.Call)
                    and call.func is node
                    and not call.keywords
                    and len(call.args) == 2
                    and isinstance(call.args[0], ast.Constant)
                    and call.args[0].value in {"time.sleep", "asyncio.sleep"}
                    and any(a.arg == "monkeypatch" for a in fn.args.args),
                    "Unproved patch target",
                )
                continue
            check(
                (
                    not node.attr.startswith("__")
                    or node.attr == "__name__"
                    and isinstance(node.ctx, ast.Load)
                )
                and node.attr not in DENIED,
                "Reflective attribute or dynamic access",
            )
            names.add(node.attr)
        elif isinstance(node, ast.ClassDef):
            raise Blocked("Local class execution")
    return names


def lexical(scope, functions):
    names = defaultdict(set)
    for sid in functions:
        names[functions[sid].name].add(sid)
    # Compute each definition's possible dependencies once, regardless of how
    # often a helper is visited. Importing under other names was ruled out above.
    reads = {}
    for sid, fn in functions.items():
        try:
            refs = references(fn, sid.split("::")[0], scope)
            reads[sid] = {other for name in refs for other in names.get(name, ())}
        except Blocked as exc:
            reads[sid] = str(exc)
    return reads


def closure(root, reads, targets):
    pending = [root]
    visited = set()
    while pending:
        current = pending.pop()
        if current in visited:
            continue
        check(len(visited) < MAX_REACHED, "Dependency budget exceeded")
        visited.add(current)
        check(current not in targets, "Possible use of edited definition " + current)
        extra = reads[current]
        if isinstance(extra, str):
            raise Blocked(extra + " in " + current)
        pending.extend(sorted(extra - visited, reverse=True))
    return sorted(visited)


def graph(rec, outgoing, changed, covered, row):
    reached = set()
    todo = [rec.symbol]
    edges = row["competing"]
    while todo:
        current = todo.pop()
        if current in reached:
            continue
        reached.add(current)
        check(len(reached) <= MAX_REACHED, "Graph exploration budget exceeded")
        for edge in outgoing[current]:
            edges.append(edge.id)
            check(edge.revision == "both" and edge.before and edge.after, "One-sided dependency")
            check(edge.kind != "fixture", "Independent fixture path")
            if edge.target in changed:
                check(
                    edge.target.endswith(MODULE) and edge.target.removesuffix(MODULE) in covered,
                    "Independent changed dependency " + edge.target,
                )
            if edge.kind == "module":
                check(edge.target == edge.source.split("::")[0] + MODULE, "Independent data read")
            todo.append(edge.target)
    selected = [e for e in outgoing[rec.symbol] if e.id in rec.evidence_edges]
    check(
        len(selected) == 1
        and selected[0].target == rec.evidence_path[-1]
        and selected[0].kind == "module"
        and len(rec.evidence_edges) == 1,
        "Missing module edge",
    )
    edge = selected[0]
    for side in ("before", "after"):
        facts = getattr(edge, side)
        check(
            len(facts) == 1 and facts[0].text == "Conservative dependency on module initialization",
            "Additional module evidence",
        )
        loc = facts[0].location
        check([loc.path, loc.line, loc.end_line] == row[side]["test"], "Mismatched source range")


def decide(request, report):
    """Project only unchanged same-module fallbacks. Never mutate the source reports."""
    candidates = [
        r
        for r in report.recommendations
        if r.reason == "Conservative module/import dependency"
        and r.evidence_path == [r.symbol, r.symbol.split("::")[0] + MODULE]
        and r.symbol not in report.changed
    ]
    if not candidates or len(candidates) > MAX_TESTS:
        return {}
    # All accepted marks use a direct attribute. A missing token can only
    # decline a proof, and saves constructing two bindings tables.
    paths = {r.symbol.split("::")[0] for r in candidates}
    if not any(
        "parametrize" in s.files.get(path, "")
        for path in paths
        for s in (request.base, request.head)
    ):
        return {}
    out = {
        r.symbol: dict(remove=False, reason="", competing=[])
        for r in sorted(candidates, key=lambda r: r.symbol)
    }
    try:
        check(
            not report.removed and request.base.files.keys() == request.head.files.keys(),
            "Deleted definition or changed file inventory",
        )
        check(
            len(report.edges) <= MAX_EDGES
            and len(request.head.files) <= MAX_FILES
            and all(
                sum(map(len, s.files.values())) <= MAX_CHARS for s in (request.base, request.head)
            ),
            "Source or graph size limit",
        )
        changed = set(report.changed)
        for file in report.source_files:
            check(
                file.before
                and file.after
                and file.before.text == request.base.files[file.path]
                and file.after.text == request.head.files[file.path],
                "Stale source capture",
            )
        scopes = [source(s) for s in (request.base, request.head)]
        targets = changes(*scopes)
        check(targets <= changed, "Stale changed definitions")
        definitions = []
        literal = set()
        for scope in scopes:
            functions, proof = declarations(scope, targets)
            literal.update(proof & targets)
            definitions.append((functions, lexical(scope, functions)))
        outgoing = defaultdict(list)
        for edge in sorted(report.edges, key=lambda e: e.id):
            outgoing[edge.source].append(edge)
    except (Blocked, SyntaxError, ValueError, TypeError, LookupError, RecursionError) as exc:
        for row in out.values():
            row["reason"] = (
                str(exc) if isinstance(exc, Blocked) else "Incomplete syntax or bindings"
            )
        return out
    for rec in candidates:
        sid = rec.symbol
        path = sid.split("::")[0]
        row = out[sid]
        try:
            check(
                rec.path_revision == "both" and rec.distance == 1 and path + MODULE in changed,
                "Incomplete bilateral witness",
            )
            check(any(t.startswith(path + "::") for t in literal), "No direct literal row edit")
            production = {t.split("::")[0] for t in targets if not is_test_file(t.split("::")[0])}
            covered = production | {path}
            for side, (funcs, reads) in zip(("before", "after"), definitions, strict=True):
                check(sid in funcs and is_test_file(path), "Unproved top-level test")
                fn = funcs[sid]
                check(
                    all(a.arg == "monkeypatch" for a in fn.args.args), "Additional fixture or row"
                )
                data = row[side] = dict(
                    test=site(path, fn),
                    registration=[
                        site(path, funcs[t])
                        for t in sorted(targets)
                        if t.startswith(path + "::") and t in funcs
                    ],
                    definitions={
                        t: site(t.split("::")[0], funcs[t])
                        for t in sorted(targets)
                        if t.split("::")[0] in production
                    },
                )
                data["references"] = {
                    dep: site(dep.split("::")[0], funcs[dep])
                    for dep in closure(sid, reads, targets)
                }
            graph(rec, outgoing, changed, covered, row)
            row.update(
                remove=True,
                reason="Literal rows register only a sibling. No reachable edit.",
                covered_modules=sorted(covered),
            )
        except Blocked as exc:
            row["reason"] = str(exc)
    return out
