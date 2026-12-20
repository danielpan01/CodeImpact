"""Closed import-time grammar for a provider, its siblings and one exception export."""

import ast
from pathlib import PurePosixPath

from scripts.postponed_imports import (
    BUILDERS,
    SCALARS,
    TYPES,
    Unsupported,
    annotations,
    isolated,
    plain,
    require,
    span,
)

# These are bindings, not a list of projects. No Python imports are performed.
LIBRARY = {
    "__future__": {"annotations"},
    "typing": TYPES | {"NamedTuple", "Callable"},
    "collections.abc": {"Iterable", "Mapping", "Generator"},
    "types": {"MappingProxyType"},
    "datetime": {"date", "datetime", "time", "timedelta", "timezone", "tzinfo"},
    "functools": {"lru_cache"},
}
BUILTINS = SCALARS | BUILDERS | {"ValueError", "Exception", "object"}
RESERVED = BUILTINS | {"__name__", "__all__", "__builtins__", "__getattr__", "__path__"}


def typing_change(trees, name):
    """Compare everything except the exact typing delta and immediate changed slots."""
    imports = []
    slots = []
    for tree in trees:
        typing = [
            n
            for n in tree.body
            if isinstance(n, ast.ImportFrom) and not n.level and n.module == "typing"
        ]
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        require(len(typing) == len(funcs) == 1 and typing[0].lineno < funcs[0].lineno)
        imports.append(typing[0])
        slots.append(annotations(funcs[0]))
    bound = [{a.name for a in n.names} for n in imports]
    changed = bound[0] ^ bound[1]
    require(changed and changed <= TYPES and len(slots[0]) == len(slots[1]))
    masks = []
    fields = [[], []]
    seen = [set(), set()]
    for args in zip(*slots, strict=True):
        nodes = [getattr(obj, key) for obj, key in args]
        if all(n is None for n in nodes):
            continue
        require(all(nodes))
        if ast.dump(nodes[0]) == ast.dump(nodes[1]):
            continue
        masks.append(args)
        for i, node in enumerate(nodes):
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
                    require(part.id in bound[i] | SCALARS)
                    seen[i].add(part.id)
                if isinstance(part, ast.Constant):
                    require(part.value is None)
            fields[i].append(span(node))
    for i, names in enumerate(bound):
        require(names & changed <= seen[i])
    return imports, masks, changed, fields


def compare(trees, name, delta):
    """The initialization checks have already inspected the unmasked private trees."""
    imports, masks, changed, fields = delta
    # Mask exact slots. Two fields may share a source line.
    for args in masks:
        for obj, key in args:
            setattr(obj, key, None)
    evidence = []
    for i, (tree, stmt) in enumerate(zip(trees, imports, strict=True)):
        names = [a.name for a in stmt.names if a.name in changed]
        evidence.append(dict(typing_import=span(stmt), names=names, fields=fields[i]))
        stmt.names = [a for a in stmt.names if a.name not in changed]
        isolated(tree, name, changed)
    require(ast.dump(trees[0]) == ast.dump(trees[1]))
    return evidence


def constant(node, known):
    """Check literal construction syntax and the origins of any referenced names."""
    if isinstance(node, ast.Name):
        require(node.id in BUILTINS or known.get(node.id) in {"stdlib", "value", "typing", "types"})
    elif isinstance(node, ast.Attribute):
        require(
            isinstance(node.value, ast.Name)
            and known.get(node.value.id) == "stdlib"
            and (node.value.id, node.attr)
            in {
                ("string", "ascii_letters"),
                ("string", "digits"),
                ("string", "hexdigits"),
                ("re", "compile"),
                ("re", "VERBOSE"),
            }
        )
    elif isinstance(node, ast.Call):
        target = ast.unparse(node.func)
        require(
            target in BUILDERS | {"re.compile"}
            or target == "MappingProxyType"
            and known.get(target) == "types"
        )
    elif isinstance(node, ast.Subscript):
        require(
            isinstance(node.value, ast.Name)
            and node.value.id in {"Callable", "Tuple"}
            and known.get(node.value.id) == "typing"
        )
    elif isinstance(node, ast.GeneratorExp):
        require(len(node.generators) == 1)
        loop = node.generators[0]
        require(
            isinstance(loop.target, ast.Name)
            and not loop.ifs
            and not loop.is_async
            and isinstance(loop.iter, ast.Call)
            and ast.unparse(loop.iter.func) == "range"
            and isinstance(node.elt, ast.Call)
            and ast.unparse(node.elt.func) == "chr"
            and not node.elt.keywords
            and len(node.elt.args) == 1
            and isinstance(node.elt.args[0], ast.Name)
            and node.elt.args[0].id == loop.target.id
        )
        constant(loop.iter, known)
        return
    else:
        require(
            isinstance(
                node,
                (
                    ast.Constant,
                    ast.Load,
                    ast.Tuple,
                    ast.List,
                    ast.Dict,
                    ast.BinOp,
                    ast.Add,
                    ast.Sub,
                    ast.BitOr,
                    ast.JoinedStr,
                    ast.FormattedValue,
                    ast.keyword,
                ),
            )
        )
    for child in ast.iter_child_nodes(node):
        constant(child, known)


def function(fn, *, cache=False):
    require(not fn.type_params and not fn.args.kwarg and not fn.args.vararg)
    require(
        not fn.decorator_list
        or (cache and [ast.unparse(d) for d in fn.decorator_list] == ["lru_cache(maxsize=None)"])
    )
    require(
        all(
            n is None or isinstance(n, ast.Constant) or isinstance(n, ast.Name) and n.id == "float"
            for n in [*fn.args.defaults, *fn.args.kw_defaults]
        )
    )


def class_kind(node, known):
    require(not node.keywords and not node.decorator_list and not node.type_params)
    bases = [ast.unparse(b) for b in node.bases]
    if bases in (["ValueError"], ["Exception"]):
        require(all(plain(s) or isinstance(s, ast.Pass) for s in node.body))
        return "exception"
    if bases == ["NamedTuple"]:
        require(
            known.get("NamedTuple") == "typing"
            and all(
                isinstance(s, ast.AnnAssign)
                and isinstance(s.target, ast.Name)
                and s.value is None
                and isinstance(s.annotation, ast.Name)
                and s.annotation.id in known.keys() | SCALARS
                for s in node.body
            )
        )
    else:
        require(not bases)
        for s in node.body:
            if isinstance(s, ast.FunctionDef):
                function(s)
            elif not plain(s):
                require(
                    isinstance(s, ast.Assign)
                    and len(s.targets) == 1
                    and isinstance(s.targets[0], ast.Name)
                    and isinstance(s.value, ast.Constant)
                )
    return "class"


def initialize(trees, root, changed, names, edge):
    """Resolve local imports recursively and reject a read from a running module."""
    done = {}
    visiting = set()
    routes = []

    def visit(path):
        require(path in trees and path not in visiting)
        if path in done:
            return done[path]
        visiting.add(path)
        tree = trees[path]
        require(
            not any(isinstance(n, ast.Attribute) and n.attr == "__module__" for n in ast.walk(tree))
        )
        if path != root:
            isolated(tree, changed, names)
        bindings = {}

        def bind(key, kind):
            require(key not in RESERVED and key not in bindings and not key.startswith("__"))
            bindings[key] = kind

        for pos, n in enumerate(tree.body):
            if plain(n):
                continue
            if isinstance(n, ast.Import):
                for a in n.names:
                    require(not a.asname and a.name in {"string", "re"})
                    bind(a.name, "stdlib")
            elif isinstance(n, ast.ImportFrom):
                require(n.module and all(not a.asname and a.name != "*" for a in n.names))
                if n.level:
                    require(n.level == 1 and n.module.isidentifier() and n.module != "__init__")
                    dep = str(PurePosixPath(path).with_name(n.module + ".py"))
                    target = visit(dep)
                    routes.append(
                        dict(
                            edge=edge(path, dep, n),
                            source=path,
                            target=dep,
                            site=span(n),
                            imports=[a.name for a in n.names],
                        )
                    )
                    for a in n.names:
                        require(a.name in target)
                        bind(a.name, "sibling")
                else:
                    if n.module == "__future__":
                        require(pos == int(plain(tree.body[0])))
                    for a in n.names:
                        require(a.name in LIBRARY.get(n.module, set()))
                        bind(a.name, n.module)
            elif isinstance(n, ast.Assign):
                require(len(n.targets) == 1 and isinstance(n.targets[0], ast.Name))
                constant(n.value, bindings)
                bind(n.targets[0].id, "value")
            elif isinstance(n, ast.FunctionDef):
                require(bindings.get("annotations") == "__future__")
                function(n, cache=path != root and bindings.get("lru_cache") == "functools")
                bind(n.name, "function")
            elif isinstance(n, ast.ClassDef):
                require(path == root and bindings.get("annotations") == "__future__")
                bind(n.name, class_kind(n, bindings))
            else:
                raise Unsupported
        visiting.remove(path)
        done[path] = bindings
        return bindings

    exports = visit(root)
    require(done.keys() == trees.keys())
    return exports, routes


def declaration(n):
    require(
        isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "__all__"
        and isinstance(n.value, (ast.Tuple, ast.List))
        and all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in n.value.elts)
    )
    return [x.value for x in n.value.elts]


def package(tree, root, bindings, changed):
    """One explicit re-export followed by a write to the imported exception only."""
    body = [n for n in tree.body if not plain(n)]
    require(len(body) in (3, 4))
    declared = declaration(body[0])
    if len(body) == 4:
        version = body[1]
        require(
            isinstance(version, ast.Assign)
            and len(version.targets) == 1
            and isinstance(version.targets[0], ast.Name)
            and version.targets[0].id == "__version__"
            and isinstance(version.value, ast.Constant)
        )
    stmt, write = body[-2:]
    require(
        isinstance(stmt, ast.ImportFrom)
        and stmt.level == 1
        and stmt.module == PurePosixPath(root).stem
    )
    public = {}
    for a in stmt.names:
        local = a.asname or a.name
        require(
            local not in public
            and not local.startswith("__")
            and bindings.get(a.name) in {"function", "exception"}
        )
        public[local] = a.name
    require(
        len(declared) == len(public)
        and set(declared) == public.keys()
        and len(public) == len(set(public.values()))
        and changed in public.values()
    )
    require(
        isinstance(write, ast.Assign)
        and len(write.targets) == 1
        and isinstance(write.value, ast.Name)
        and write.value.id == "__name__"
    )
    obj = write.targets[0]
    require(
        isinstance(obj, ast.Attribute)
        and obj.attr == "__module__"
        and isinstance(obj.value, ast.Name)
    )
    error = obj.value.id
    require(
        error in public
        and bindings[public[error]] == "exception"
        and sum(bindings[v] == "exception" for v in public.values()) == 1
    )
    return stmt, public, error, span(write)
