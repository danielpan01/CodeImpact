"""Resolve a closed, ordered surface of Python re-exports from captured text."""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import Index, import_targets, module_name
from codeimpact.call_arguments import UNKNOWN, Query, Uncertain
from codeimpact.partial_bindings import audit, dotted, module_nodes
from scripts.scope_companion import Blocked, check, site

MAX_DEPTH = 6
MAX_FILES = 32
MAX_TEXT = 150_000
MAX_STEPS = 128
MAX_NAMES = 96
MAX_CALLS = 160
MAX_NODES = 12_000
REFLECTION = {"exec", "eval", "setattr", "delattr", "locals", "vars", "globals", "__import__"}
DECLINE = (Blocked, SyntaxError, ValueError, RecursionError, Uncertain)


def passive(expr):
    return isinstance(expr, (ast.Name, ast.Constant)) or (
        isinstance(expr, (ast.Tuple, ast.List)) and all(passive(n) for n in expr.elts)
    )


def safe_namespace(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            check(
                n.id not in REFLECTION and (n.id != "__all__" or isinstance(n.ctx, ast.Store)),
                "Dynamic namespace",
            )
        if isinstance(n, ast.Attribute):
            check(
                n.attr not in {"__dict__", "__all__", "modules"} | REFLECTION, "Mutable namespace"
            )
        check(not isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr)), "Unstable namespace")


def exports(tree):
    scope = audit(tree.body)
    check(not {"__getattr__", "__dir__", "__all__"} & scope.blocked, "Dynamic exports")
    check(not {"__getattr__", "__dir__"} & scope.counts.keys(), "Module hook")
    names = None
    for n in tree.body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.FunctionDef):
            check(not n.decorator_list and not n.type_params, "Wrapped definition")
            args = n.args
            check(
                all(v is None or passive(v) for v in [*args.defaults, *args.kw_defaults, n.returns])
                and all(
                    v.annotation is None or passive(v.annotation)
                    for v in ast.walk(args)
                    if isinstance(v, ast.arg)
                ),
                "Eager header",
            )
            continue
        check(
            isinstance(n, ast.Assign)
            and all(isinstance(x, ast.Name) for x in n.targets)
            and passive(n.value),
            "Conditional or eager binding",
        )
        if any(x.id == "__all__" for x in n.targets):
            check(
                len(n.targets) == 1
                and names is None
                and isinstance(n.value, (ast.Tuple, ast.List))
                and len(n.value.elts) <= MAX_NAMES
                and all(
                    isinstance(x, ast.Constant)
                    and type(x.value) is str
                    and x.value.isidentifier()
                    and not x.value.startswith("__")
                    for x in n.value.elts
                ),
                "Unknown __all__",
            )
            names = [x.value for x in n.value.elts]
            check(
                len(set(names)) == len(names)
                and all(scope.counts[k] or scope.wildcard for k in names),
                "Invalid __all__",
            )
    check(scope.counts["__all__"] == int(names is not None), "Unverified export filter")
    return names


class Revision:
    """Only trees within this source snapshot can share parsed syntax."""

    def __init__(self, snapshot):
        self.files = snapshot.files
        self.modules = {module_name(p): p for p in sorted(self.files)}
        check(len(self.modules) == len(self.files), "Ambiguous module layout")
        self.trees = {}
        self.filters = {}
        self.scopes = {}
        self.parents = {}
        self.steps = 0
        # A second reference, even in a different initializer, can write
        # through to the same module. Reject unresolved namespace access
        # and attribute writes to any link in a candidate binding.
        self.written = set()
        self.parsed = {}
        for path in sorted(self.files):
            tree = self.parsed[path] = ast.parse(self.files[path])
            for n in ast.walk(tree):
                if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
                    self.written.add(n.attr)
                if isinstance(n, (ast.alias, ast.Attribute, ast.Name)):
                    word = (
                        n.attr
                        if isinstance(n, ast.Attribute)
                        else n.id
                        if isinstance(n, ast.Name)
                        else n.name
                    )
                    check(
                        word not in REFLECTION | {"__dict__", "modules", "patch", "patch_object"},
                        "Indirect writes",
                    )

    def tree(self, path):
        if path not in self.trees:
            tree = self.parsed[path]
            check(sum(1 for _ in ast.walk(tree)) <= MAX_NODES, "Syntax limit")
            safe_namespace(tree)
            self.trees[path] = tree
            self.scopes[path] = audit(tree.body)
            self.parents[path] = {
                child: n for n in ast.walk(tree) for child in ast.iter_child_nodes(n)
            }
        return self.trees[path]

    def binding(self, mod, name, stack=(), *, star=False):
        self.steps += 1
        check(len(stack) < MAX_DEPTH and self.steps <= MAX_STEPS, "Export bound")
        check(
            mod not in stack and mod in self.modules and mod and name.isidentifier(),
            "Missing or cyclic provider",
        )
        components = mod.split(".")
        check(
            all(
                self.modules.get(".".join(components[:i]), "").endswith("/__init__.py")
                for i in range(1, len(components))
            ),
            "Non-package ancestor",
        )
        check(name not in self.written, "Alternate write")
        check(mod + "." + name not in self.modules, "Package member can be a submodule")
        path = self.modules[mod]
        tree = self.tree(path)
        if path not in self.filters:
            self.filters[path] = exports(tree)
        names = self.filters[path]
        scope = self.scopes[path]
        if star and names is not None:
            for public in names:
                if not scope.counts[public]:
                    check(self.binding(mod, public, stack), "Unknown wildcard entry")
        if star and (name not in names if names is not None else name.startswith("_")):
            return None
        check(name not in scope.blocked, "Mutated provider")
        final = None
        sites = []
        for n in tree.body:
            hit = None
            if isinstance(n, ast.FunctionDef) and n.name == name:
                hit = (path + "::" + name, [])
            elif isinstance(n, ast.ImportFrom):
                check(
                    n.level <= len(mod.split(".")) - int(not path.endswith("/__init__.py")),
                    "Relative import escapes package",
                )
                base = import_targets(n, path, self.modules)[1][0]
                if n.names[0].name == "*":
                    hit = self.binding(base, name, (*stack, mod), star=True)
                else:
                    aliases = [a.name for a in n.names if (a.asname or a.name) == name]
                    if aliases:
                        check(len(aliases) == 1, "Duplicate alias")
                        hit = self.binding(base, aliases[0], (*stack, mod))
                        check(hit, "Unknown explicit import")
            elif isinstance(n, ast.Import):
                check(name not in dict(import_targets(n, path, self.modules)[0]), "Module binding")
            elif isinstance(n, ast.Assign):
                check(all(x.id != name for x in n.targets), "Assigned binding")
            if hit:
                target, trace = hit
                check(
                    not final or (final == target and not isinstance(n, ast.FunctionDef)),
                    "Conflicting export",
                )
                final = target
                sites.append(site(path, n))
                sites.extend(trace)
        if star and names is not None:
            check(final, "Unbound __all__ entry")
        return (final, sites) if final else None

    def lookup(self, path, tree, fn, call):
        spelling = dotted(call.func)
        check(spelling and len(spelling.split(".")) <= 2, "Computed callee")
        parts = spelling.split(".")
        local = parts[0]
        check(all(not k.startswith("__") for k in parts), "Mangled name")
        module = self.scopes[path]
        inner = audit(fn.body, local=True)
        check(
            local not in module.blocked | inner.blocked | inner.counts.keys()
            and not any(isinstance(a, ast.arg) and a.arg == local for a in ast.walk(fn.args)),
            "Shadowed call",
        )
        found = []
        explicit = 0
        self.steps = 0
        for node in tree.body:
            if not isinstance(node, (ast.ImportFrom, ast.Import)):
                continue
            if isinstance(node, ast.ImportFrom):
                check(
                    node.level
                    <= len(module_name(path).split(".")) - int(not path.endswith("/__init__.py")),
                    "Relative escape",
                )
            mapping, origins = import_targets(node, path, self.modules)
            star = isinstance(node, ast.ImportFrom) and node.names[0].name == "*"
            if star:
                check(len(parts) == 1, "Wildcard receiver")
                base = origins[0]
                member = local
            else:
                targets = [q for alias, q in mapping if alias == local]
                if not targets:
                    continue
                check(len(targets) == 1, "Duplicate client alias")
                explicit += 1
                if isinstance(node, ast.Import):
                    check(
                        len(parts) == 2 and all("." not in a.name for a in node.names),
                        "Module import",
                    )
                if len(parts) == 2:
                    check(isinstance(node, ast.Import), "Ambiguous module attribute")
                    base, member = targets[0], parts[-1]
                else:
                    base, _, member = targets[0].rpartition(".")
            check("." not in base, "Unverified parent binding")
            check(self.modules.get(base, "").endswith("/__init__.py"), "Not a package export")
            result = self.binding(base, member, star=star)
            check(star or result, "Missing explicit binding")
            if result:
                target, bindings = result
                if len(parts) == 2:
                    check(
                        all(
                            isinstance(parent, ast.Attribute) and parent.value is n
                            for n, parent in self.parents[path].items()
                            if isinstance(n, ast.Name)
                            and n.id == local
                            and isinstance(n.ctx, ast.Load)
                        ),
                        "Package object escapes",
                    )
                provider, member = target.split("::")
                definition = next(
                    n
                    for n in self.trees[provider].body
                    if isinstance(n, ast.FunctionDef) and n.name == member
                )
                check(
                    not any(
                        isinstance(n, (ast.Yield, ast.YieldFrom))
                        for stmt in definition.body
                        for n in module_nodes(stmt)
                    ),
                    "Deferred generator",
                )
                keywords = {k.arg: UNKNOWN for k in call.keywords}
                check(
                    None not in keywords
                    and len(keywords) == len(call.keywords)
                    and not any(isinstance(a, ast.Starred) for a in call.args),
                    "Unverified expansion",
                )
                Query(Index(), set()).bind(target, definition, [UNKNOWN] * len(call.args), keywords)
                check(target != path + "::" + fn.name, "Self reference")
                found.append((target, [site(path, node), *bindings]))
        check(
            len({t for t, _ in found}) == 1 and module.counts[local] == explicit, "Unknown client"
        )
        return found[0][0], [loc for _, bindings in found for loc in bindings]


def direct_calls(fn):
    # A straight-line invocation can establish a static call dependency.
    # Conditional execution and nested scopes need other evidence.
    for stmt in fn.body:
        if not isinstance(stmt, (ast.Expr, ast.Assign, ast.Assert, ast.Return)):
            break
        value = stmt.test if isinstance(stmt, ast.Assert) else stmt.value
        if value is None:
            break
        if not any(
            isinstance(
                n,
                (
                    ast.Lambda,
                    ast.IfExp,
                    ast.BoolOp,
                    ast.comprehension,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Await,
                ),
            )
            or (isinstance(n, ast.Compare) and len(n.ops) > 1)
            for n in ast.walk(value)
        ):
            for node in ast.walk(value):
                if isinstance(node, ast.Call):
                    yield node
        if isinstance(stmt, ast.Return):
            break


def declarations(tree):
    owner = audit(tree.body)
    for n in tree.body:
        if not isinstance(n, (ast.FunctionDef, ast.ClassDef)) or owner.counts[n.name] != 1:
            continue
        if isinstance(n, ast.FunctionDef):
            yield n.name, n
        elif isinstance(n, ast.ClassDef) and not n.decorator_list and not n.keywords:
            members = audit(n.body)
            for fn in n.body:
                if isinstance(fn, ast.FunctionDef) and members.counts[fn.name] == 1:
                    yield n.name + "." + fn.name, fn


def callers(rev, ids):
    result = {}
    seen = 0
    for path in sorted({sid.split("::")[0] for sid in ids}):
        if path not in rev.files:
            continue
        try:
            tree = rev.tree(path)
        except DECLINE:
            continue
        for name, fn in declarations(tree):
            sid = path + "::" + name
            if sid not in ids or fn.decorator_list:
                continue
            for call in direct_calls(fn):
                seen += 1
                check(seen <= MAX_CALLS, "Call limit")
                try:
                    target, bindings = rev.lookup(path, tree, fn, call)
                except DECLINE:
                    continue
                result.setdefault(sid, []).append((target, site(path, call), bindings))
    return result


def resolve(pair, report):
    if any(
        len(s.files) > MAX_FILES
        or sum(map(len, s.files.values())) > MAX_TEXT
        or not any(
            PurePosixPath(p).name == "__init__.py" and "import " in t for p, t in s.files.items()
        )
        for s in (pair.base, pair.head)
    ):
        return {}
    ids = (
        {n.id for n in report.nodes if n.kind == "test"} - set(report.changed) - set(report.removed)
    )
    try:
        a, b = (callers(Revision(s), ids) for s in (pair.base, pair.head))
    except DECLINE:
        return {}
    out = {}
    available = {n.id for n in report.nodes if n.kind == "function"} - set(report.removed)
    for sid in sorted(a.keys() & b.keys()):
        if [x[0] for x in a[sid]] != [x[0] for x in b[sid]]:
            continue
        for old, new in zip(a[sid], b[sid], strict=True):
            if old[0] in available:
                out.setdefault(sid, []).append(
                    dict(
                        target=old[0],
                        before=old[1],
                        after=new[1],
                        bindings=dict(before=old[2], after=new[2]),
                    )
                )
    return out
