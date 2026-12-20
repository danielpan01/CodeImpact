"""Single-pass offline candidate for an isolated postponed typing import change."""

import ast
from pathlib import PurePosixPath

from codeimpact import analyzer
from codeimpact.discovery import is_test_file
from codeimpact.explicit_reexports import DYNAMIC_NAMES, NAMESPACE_ATTRS
from codeimpact.partial_bindings import audit

build_index = analyzer.build_index
MAX_FILES = 16
MAX_BYTES = 65_536
TYPES = {"IO", "BinaryIO", "TextIO", "Any", "Optional", "Union", "Dict", "List", "Tuple"}
SCALARS = {"bytes", "str", "int", "float", "bool", "list", "dict", "tuple"}
STANDARD = {"collections", "datetime", "decimal", "types", "string", "typing", "__future__"}
BUILDERS = {"frozenset", "range", "chr", "ord"}
DYNAMIC = (
    DYNAMIC_NAMES
    | NAMESPACE_ATTRS
    | {
        "__annotations__",
        "__annotate__",
        "__signature__",
        "get_type_hints",
        "get_annotations",
        "signature",
        "getmembers",
        "getfullargspec",
        "dir",
        "getmodule",
        "_getframe",
        "currentframe",
        "f_globals",
        "__subclasses__",
    }
)


def require(condition):
    if not condition:
        raise Unsupported


class Unsupported(Exception):
    """A missing proof always leaves the original selection in place."""


def span(node):
    return [node.lineno, node.end_lineno]


def plain(node):
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def annotations(fn):
    args = fn.args
    return [(a, "annotation") for a in (*args.posonlyargs, *args.args, *args.kwonlyargs)] + [
        (fn, "returns")
    ]


def provider(tree, changed):
    """Check top-level effects and binding identity independently on each side."""
    # Only simple statements below can bind module names. Nested imports,
    # assignment expressions and global/nonlocal declarations fail isolation.
    bindings = set(SCALARS | BUILDERS | {"__all__", "__getattr__", "__builtins__", "*"})

    def bind(name):
        require(name not in bindings)
        bindings.add(name)

    imports = {}
    functions = {}
    for n in tree.body:
        if plain(n):
            continue
        if isinstance(n, ast.ImportFrom):
            require(not n.level and n.module in STANDARD | {"collections.abc"})
            require(all(not a.asname for a in n.names))
            require(n.module not in imports)
            for a in n.names:
                bind(a.name)
            imports[n.module] = n
        elif isinstance(n, ast.Import):
            require(all(a.name in STANDARD - {"typing"} and not a.asname for a in n.names))
            for a in n.names:
                bind(a.name)
        elif isinstance(n, ast.FunctionDef):
            bind(n.name)
            require(
                not n.decorator_list
                and not n.type_params
                and not n.args.vararg
                and not n.args.kwarg
                and not n.name.startswith("__")
            )
            require(
                all(
                    d is None or isinstance(d, ast.Constant)
                    for d in [*n.args.defaults, *n.args.kw_defaults]
                )
            )
            functions[n.name] = n
        elif isinstance(n, ast.ClassDef):
            bind(n.name)
            require(
                "typing" in imports and any(a.name == "NamedTuple" for a in imports["typing"].names)
            )
            require(
                not n.keywords
                and not n.decorator_list
                and not n.type_params
                and len(n.bases) == 1
                and ast.unparse(n.bases[0]) == "NamedTuple"
                and all(
                    isinstance(s, ast.AnnAssign)
                    and s.value is None
                    and isinstance(s.target, ast.Name)
                    for s in n.body
                )
            )
        else:
            require(
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
            )
            bind(n.targets[0].id)
            require(
                all(
                    isinstance(c.func, ast.Name)
                    and (
                        c.func.id in BUILDERS
                        or (
                            c.func.id == "MappingProxyType"
                            and "types" in imports
                            and any(a.name == "MappingProxyType" for a in imports["types"].names)
                        )
                    )
                    for c in ast.walk(n.value)
                    if isinstance(c, ast.Call)
                )
            )
    future = imports.get("__future__")
    require(future and [a.name for a in future.names] == ["annotations"])
    require(future is tree.body[int(plain(tree.body[0]))])
    typing = imports.get("typing")
    require(typing and changed in functions and typing.lineno < functions[changed].lineno)
    bound = {a.name for a in typing.names}
    require(bound <= TYPES | {"NamedTuple"})
    return functions, typing, bound


def isolated(tree, changed, names):
    # No deferred import, mutation, dynamic access, or escape of the edited object.
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            require(n.id != changed and n.id not in DYNAMIC and n.id not in names)
        elif isinstance(n, ast.Attribute):
            require(n.attr not in DYNAMIC and n.attr not in names)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            require(not any(s in n.value for s in names))
        elif isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr)):
            raise Unsupported
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            require(n in tree.body)


def delta(old, new, changed):
    """Mask only the changed type fields and unmatched import names, then compare ASTs."""
    sides = [provider(t, changed) for t in (old, new)]
    shared = sides[0][2] & sides[1][2]
    names = sides[0][2] ^ sides[1][2]
    require(names and names <= TYPES)
    slots = [annotations(fns[changed]) for fns, _, _ in sides]
    require(len(slots[0]) == len(slots[1]))
    evidence = []
    masks = []
    for i, (fns, stmt, bound) in enumerate(sides):
        accepted = []
        seen = set()
        for pos, (obj, field) in enumerate(slots[i]):
            node = getattr(obj, field)
            other, key = slots[1 - i][pos]
            peer = getattr(other, key)
            if node is None and peer is None:
                continue
            require(node is not None and peer is not None)
            if ast.dump(node) == ast.dump(peer):
                continue
            for part in ast.walk(node):
                require(
                    isinstance(
                        part,
                        (
                            ast.Name,
                            ast.Subscript,
                            ast.Load,
                            ast.Tuple,
                            ast.BinOp,
                            ast.BitOr,
                            ast.Constant,
                        ),
                    )
                )
                if isinstance(part, ast.Name):
                    require(part.id in bound | SCALARS)
                    seen.add(part.id)
                if isinstance(part, ast.Constant):
                    require(part.value is None)
            accepted.append((pos, span(node)))
        require(accepted and bound - shared <= seen)
        masks.append(accepted)
        evidence.append(
            {
                "function": span(fns[changed]),
                "import": span(stmt),
                "typing_names": sorted(bound - shared),
                "fields": [site for _, site in accepted],
            }
        )
    # Both trees are private parses. Do not change a shared analyzer index.
    for i, (tree, (_, stmt, _)) in enumerate(zip((old, new), sides, strict=True)):
        for pos, _ in masks[i]:
            obj, field = slots[i][pos]
            setattr(obj, field, None)
        stmt.names = [a for a in stmt.names if a.name in shared]
        isolated(tree, changed, names)
    require(ast.dump(old) == ast.dump(new))
    return sides[0][0].keys(), evidence


def exports(tree, module, functions, changed):
    scope = audit(tree.body)
    require(not scope.wildcard and all(c == 1 for c in scope.counts.values()))
    public = {}
    declared = None
    for n in tree.body:
        if plain(n):
            continue
        if isinstance(n, ast.ImportFrom):
            require((n.level, n.module) in {(1, module.split(".")[1]), (0, module)})
            for a in n.names:
                name = a.asname or a.name
                require(
                    a.name in functions
                    and not name.startswith("__")
                    and name != module.split(".")[1]
                )
                public[name] = (a.name, span(n))
        else:
            require(
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
            )
            if n.targets[0].id == "__all__":
                require(
                    isinstance(n.value, (ast.List, ast.Tuple))
                    and all(
                        isinstance(v, ast.Constant) and isinstance(v.value, str)
                        for v in n.value.elts
                    )
                )
                declared = {v.value for v in n.value.elts}
            else:
                require(n.targets[0].id == "__version__" and isinstance(n.value, ast.Constant))
    require(declared is None or declared == public.keys())
    require(sum(target == changed for target, _ in public.values()) == 1)
    return public


def uses(nodes, bindings, public):
    """A package or imported function may only occur as a direct call target."""
    calls = []
    consumed = set()
    references = set()
    for n in nodes:
        if isinstance(n, ast.Name):
            require(n.id not in DYNAMIC)
            if n.id in bindings:
                references.add(n)
        elif isinstance(n, ast.Attribute):
            require(n.attr not in DYNAMIC)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            require(n.name not in bindings)
        elif isinstance(n, (ast.Match, ast.ExceptHandler)):
            raise Unsupported
        elif isinstance(n, ast.arg):
            require(n.arg not in bindings)
        elif isinstance(n, ast.Call):
            root = n.func.value if isinstance(n.func, ast.Attribute) else n.func
            if not isinstance(root, ast.Name) or root.id not in bindings:
                continue
            imported, site = bindings[root.id]
            if imported is None:
                require(isinstance(n.func, ast.Attribute))
                imported = n.func.attr
            else:
                require(n.func is root)
            require(imported in public)
            target, export = public[imported]
            consumed.add(root)
            calls.append(
                {"call": span(n), "function": target, "client_import": site, "export": export}
            )
    require(references == consumed)
    return calls


def clients(tree, path, package, public, local_modules):
    """Inspect shared initialization and helpers separately from isolated test bodies."""
    testing = is_test_file(path)
    scope = audit(tree.body)
    require(
        not scope.wildcard
        and not {"__all__", "__getattr__", "__builtins__", "pytest_plugins"}.intersection(
            scope.counts
        )
    )
    bindings = {}
    tests = {}
    imports = set()
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            imports.add(n)
            for a in n.names:
                root = a.name if isinstance(n, ast.Import) else n.module
                require(root and not getattr(n, "level", 0) and a.name != "*")
                if root == package:
                    local = a.asname or a.name
                    require(scope.counts[local] == 1 and local not in scope.blocked)
                    member = None if isinstance(n, ast.Import) else a.name
                    require(member is None or member in public)
                    bindings[local] = (member, span(n))
                else:
                    require(not local_modules.intersection(root.split(".")))
                    require(root.split(".")[0] not in {"sys", "importlib", "builtins", "runpy"})
                    require(
                        a.name not in DYNAMIC - {"signature", "get_annotations", "get_type_hints"}
                    )
        elif isinstance(n, ast.FunctionDef) and testing:
            require(not n.name.lower().startswith(("setup", "teardown", "pytest_", "__")))
            require(
                all(
                    isinstance(d, ast.Call) and analyzer.dotted(d.func) == "pytest.mark.parametrize"
                    for d in n.decorator_list
                )
            )
            if n.name.startswith("test_"):
                require(scope.counts[n.name] == 1)
                tests[n.name] = n
    shared = []
    for n in tree.body:
        if n in imports:
            continue
        if isinstance(n, ast.FunctionDef) and n.name in tests:
            shared.extend(
                x
                for field, v in ast.iter_fields(n)
                if field != "body"
                for child in (v if isinstance(v, list) else [v])
                if isinstance(child, ast.AST)
                for x in ast.walk(child)
            )
        else:
            shared.extend(ast.walk(n))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)):
            require(n in imports)
        elif isinstance(n, ast.Name):
            require(n.id not in tests)
    require(not uses(shared, bindings, public) or not testing)
    for name, fn in tests.items():
        try:
            calls = uses(ast.walk(fn), bindings, public)
        except Unsupported:
            continue
        if calls:
            yield f"{path}::{name}", calls


def proof(pair, report):
    base, head = pair.base.files, pair.head.files
    if len(base) > MAX_FILES or base.keys() != head.keys() or len(report.changes) != 2:
        return {}
    paths = {c.path for c in report.changes}
    if len(paths) != 1 or any(c.status != "modified" for c in report.changes):
        return {}
    path = next(iter(paths))
    module = analyzer.module_name(path)
    if module.count(".") != 1 or path.endswith("__init__.py") or is_test_file(path):
        return {}
    package, child = module.split(".")
    require(path in {f"{package}/{child}.py", f"src/{package}/{child}.py"})
    require(package.isidentifier() and child.isidentifier())
    init = path.rsplit("/", 1)[0] + "/__init__.py"
    if init not in base or any(base[p] != head[p] for p in base if p != path):
        return {}
    if any(sum(len(s.encode()) for s in files.values()) > MAX_BYTES for files in (base, head)):
        return {}
    local_modules = set()
    for p in base:
        parts = PurePosixPath(p).with_suffix("").parts
        require(not (STANDARD | {"conftest", "pytest", "inspect"}).intersection(parts))
        local_modules.update(parts)
        if p not in {init, path}:
            require(package not in parts)
    names = set(report.changed) - {path + "::<module>"}
    require(len(names) == 1)
    changed = names.pop().split("::")[1]
    trees = [ast.parse(s[path], type_comments=True) for s in (base, head)]
    functions, evidence = delta(*trees, changed)
    public = exports(ast.parse(base[init]), module, functions, changed)
    # Shared files are byte-identical. Each original hop must also exist on both sides.
    callers = {}
    for p in sorted(base.keys() - {path, init}):
        callers.update(clients(ast.parse(base[p]), p, package, public, local_modules))
    edges = {e.id: e for e in report.edges}
    require(not any(e.target == path + "::" + changed for e in report.edges))
    result = {}
    for rec in report.recommendations:
        sid = rec.symbol
        client = sid.split("::")[0]
        if (
            sid not in callers
            or rec.path_revision != "both"
            or rec.evidence_path
            != [sid, client + "::<module>", init + "::<module>", path + "::<module>"]
        ):
            continue
        require(all(e in edges for e in rec.evidence_edges))
        hops = [edges[e] for e in rec.evidence_edges]
        require(
            len(hops) == 3
            and all(
                e.before
                and e.after
                and e.revision == "both"
                and e.source == rec.evidence_path[i]
                and e.target == rec.evidence_path[i + 1]
                for i, e in enumerate(hops)
            )
        )
        require([e.kind for e in hops] == ["module", "import", "import"])
        if all(
            any([x.location.line, x.location.end_line] == call[key] for x in getattr(hops[i], side))
            for call in callers[sid]
            for side in ("before", "after")
            for i, key in [(1, "client_import"), (2, "export")]
        ):
            result[sid] = {"before": evidence[0], "after": evidence[1], "both_sites": callers[sid]}
    return result


def exclusions(pair, report):
    try:
        return proof(pair, report)
    except (SyntaxError, ValueError, RecursionError, Unsupported):
        return {}


def analyze(request, **settings):
    report = analyzer.analyze(request, **settings)
    excluded = exclusions(request, report)
    if not excluded:
        return report
    report.recommendations = [r for r in report.recommendations if r.symbol not in excluded]
    report.impacted = [sid for sid in report.impacted if sid not in excluded]
    report.stats.update(
        impacted=len(report.impacted), recommended_tests=len(report.recommendations)
    )
    return report
