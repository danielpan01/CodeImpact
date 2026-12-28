"""Independent namespace check. Build a stack of suspended import statements.

No access to inference syntax, decisions, event histories or module indexes.
A package publication happens on successful return from a child frame.
"""

import ast
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require


def _module(path):
    parts = list(PurePosixPath(path).parts)
    if parts[0] == "src":
        parts.pop(0)
    parts[-1] = parts[-1].removesuffix(".py")
    if parts[-1] == "__init__":
        parts.pop()
    return tuple(parts)


def _reconstruct(files, entry, *, all_modules=False):
    require(
        entry in files and len(files) <= 32 and sum(len(t) for t in files.values()) <= 150000,
        "Source limit",
    )
    routes = {_module(p): p for p in files}
    require(len(routes) == len(files), "Ambiguous package")
    names = {}
    all_keys = {}
    pending = set()
    total = 0
    writes = 0

    def bind(here, local, identity):
        nonlocal writes
        writes += 1
        require(
            writes <= 512
            and local not in ("__getattr__", "__dir__", "__path__", "__class__", "__all__"),
            "Unsafe binding",
        )
        names[here][local] = identity

    def is_package(key):
        return key in routes and PurePosixPath(routes[key]).name == "__init__.py"

    def frame(key):
        nonlocal total
        filename = routes[key]
        ns = names[key] = {}
        root = ast.parse(files[filename])
        for part in ast.walk(root):
            total += 1
            require(
                total <= 30000 and not isinstance(part, (ast.NamedExpr, ast.Nonlocal, ast.Global)),
                "Nonlocal binding or syntax limit",
            )
        for stmt in root.body:
            if isinstance(stmt, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                require(stmt.name not in ns, "Duplicate source declaration")
                bind(key, stmt.name, filename + "::" + stmt.name)
            elif isinstance(stmt, ast.ImportFrom):
                suffix = tuple((stmt.module or "").split(".")) if stmt.module else ()
                if stmt.level:
                    base = key if is_package(key) else key[:-1]
                    require(len(base) >= stmt.level, "Invalid relative import")
                    source = base[: 1 - stmt.level] + suffix if stmt.level > 1 else base + suffix
                else:
                    source = suffix
                require(len(stmt.names) <= 64, "Long from-list")
                if source[:1] not in routes:
                    require(
                        not stmt.level and not any(a.name == "*" for a in stmt.names),
                        "Unknown public names",
                    )
                    for a in stmt.names:
                        bind(key, a.asname or a.name, "external:" + ".".join((*source, a.name)))
                    continue
                yield source
                exports = names[source]
                if stmt.names[0].name == "*":
                    public = (
                        all_keys[source]
                        if source in all_keys
                        else tuple(k for k in exports if k[:1] != "_")
                    )
                    requested = [(i, i) for i in public]
                else:
                    requested = [(a.name, a.asname or a.name) for a in stmt.names]
                require(len(requested) <= 64, "Export limit")
                for remote, _ in requested:
                    if remote not in exports:
                        require(is_package(source), "Missing ordinary export")
                        yield (*source, remote)
                # Resolve aliases from the final provider, never from a saved preflight value.
                for remote, local in requested:
                    require(remote in exports, "Absent package member")
                    bind(key, local, exports[remote])
            elif isinstance(stmt, ast.Import):
                require(len(stmt.names) <= 64, "Import size")
                for a in stmt.names:
                    parts = tuple(a.name.split("."))
                    chosen = parts if a.asname else parts[:1]
                    if parts[:1] in routes:
                        yield parts
                        origin = routes[chosen] + "::<module>"
                        if len(chosen) > 1:
                            for i, member in enumerate(chosen[1:], 1):
                                require(
                                    names[chosen[:i]].get(member)
                                    == routes[chosen[: i + 1]] + "::<module>",
                                    "Replaced parent member",
                                )
                    else:
                        origin = "external:" + ".".join(chosen)
                    bind(key, a.asname or parts[0], origin)
            elif isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                [dest] = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
                require(isinstance(dest, ast.Name) and stmt.value is not None, "Unsupported target")
                if dest.id == "__all__":
                    require(
                        key not in all_keys and isinstance(stmt.value, (ast.Tuple, ast.List)),
                        "Dynamic wildcard",
                    )
                    public = [
                        n.value
                        for n in stmt.value.elts
                        if isinstance(n, ast.Constant)
                        and isinstance(n.value, str)
                        and n.value.isidentifier()
                    ]
                    require(
                        len(public) == len(set(public)) == len(stmt.value.elts) <= 64,
                        "Malformed exports",
                    )
                    all_keys[key] = public
                elif isinstance(stmt.value, ast.Name):
                    bind(key, dest.id, ns[stmt.value.id])
                else:
                    require(
                        {n.id for n in ast.walk(stmt.value) if isinstance(n, ast.Name)}.isdisjoint(
                            {"__all__", "globals", "locals", "__import__", "setattr", "delattr"}
                        ),
                        "Indirect write",
                    )
                    bind(key, dest.id, "value:" + filename + "::" + dest.id)
            elif isinstance(stmt, ast.Delete):
                for n in stmt.targets:
                    require(isinstance(n, ast.Name) and n.id in ns, "Unresolved deletion")
                    del ns[n.id]
            elif isinstance(stmt, ast.Pass):
                continue
            else:
                require(
                    isinstance(stmt, ast.Expr)
                    and isinstance(stmt.value, ast.Constant)
                    and isinstance(stmt.value.value, str),
                    "Active or conditional initializer",
                )

    target = _module(entry)
    stack = [(None, iter([target]))]
    work = 0
    while stack:
        key, iterator = stack[-1]
        request = next(iterator, None)
        if request is None:
            stack.pop()
            if key is not None:
                pending.remove(key)
                if (
                    len(key) > 1
                    and key[:-1] in names
                    and any(active is not None for active, _ in stack)
                ):
                    bind(key[:-1], key[-1], routes[key] + "::<module>")
            continue
        work += 1
        require(
            work <= 256 and len(stack) <= 12 and request in routes and request not in pending,
            "Cycle, missing child or expansion limit",
        )
        if request in names:
            continue
        if len(request) > 1 and request[:-1] in routes:
            require(is_package(request[:-1]), "Missing initializer")
            if request[:-1] not in names:
                # Install a continuation for the original request.
                stack.append((None, iter((request[:-1], request))))
                continue
        elif len(request) > 1:
            require(request == target, "Namespace package")
        pending.add(request)
        stack.append((request, frame(request)))
    if all_modules:
        return {routes[key]: ns for key, ns in names.items()}
    return names[target]


def check_import(files, consumer_path, name, expected, *, revision="head"):
    require(
        revision in {"base", "head"} and isinstance(expected, str) and expected,
        "Missing import identity",
    )
    try:
        found = _reconstruct(files, consumer_path)
        require(found.get(name) == expected, "Different final binding")
    except (SyntaxError, RecursionError, KeyError, TypeError, IndexError) as exc:
        raise ValueError("Unverifiable import") from exc


def runner(pair, extra, revisions):
    """Independently tie raw objects, commit metadata, sources and config to each revision."""
    import base64

    from codeimpact.real_evaluate import blob_hash, validate_revision
    from scripts.evaluate_fixed_budget import SampleRevision

    try:
        require(set(revisions) == set(extra) == {"base", "head"}, "Missing runner sides")
        previous = None
        for side in ("base", "head"):
            snapshot = getattr(pair, side)
            record = revisions[side]
            require(
                record.keys() == {"raw_commit_base64", "receipt"}
                and len(record["raw_commit_base64"]) <= 131072,
                "Missing raw commit",
            )
            raw = base64.b64decode(record["raw_commit_base64"], validate=True)
            receipt = SampleRevision.model_validate(record["receipt"])
            commit = receipt.commit
            lines, body = raw.split(b"\n\n", 1)
            parents = [s[7:].decode() for s in lines.splitlines() if s.startswith(b"parent ")]
            require(
                lines.splitlines()[0] == b"tree " + receipt.tree.sha.encode()
                and body == commit.message.encode()
                and parents == [p.sha for p in commit.parents],
                "Detached commit fields",
            )
            if previous:
                require(
                    parents
                    and parents[0] == previous.commit.sha
                    and receipt.license.spdx == previous.license.spdx,
                    "Mismatched revisions",
                )
            validate_revision(snapshot, receipt, blob_hash(raw, "commit"), receipt.license.spdx)
            extra_files = extra[side]
            require(
                not set(extra_files).intersection(snapshot.files) and len(extra_files) <= 16,
                "Extra files",
            )
            remaining = 131072
            missing = set(extra_files)
            for e in receipt.tree.tree:
                name = PurePosixPath(e.path).name
                if e.mode == "040000":
                    require(
                        name
                        not in {
                            "pyproject.toml",
                            "setup.cfg",
                            "pytest.ini",
                            ".pytest.ini",
                            "tox.ini",
                        }
                        and not name.endswith(".py"),
                        "Ambiguous directory",
                    )
                    continue
                require(
                    e.mode in {"100644", "100755"} and "/bin/activate" not in "/" + e.path.lower(),
                    "Unknown runner path",
                )
                if e.path.endswith(".py"):
                    require(e.path in snapshot.files, "Missing Python source")
                if (
                    name in {"pyproject.toml", "setup.cfg", "pytest.ini", ".pytest.ini", "tox.ini"}
                    or e.path in missing
                ):
                    content = extra_files[e.path].encode()
                    remaining -= len(content)
                    require(
                        blob_hash(content) == e.sha
                        and len(content) == e.size <= 32768
                        and remaining >= 0,
                        "Unowned configuration",
                    )
                    missing.remove(e.path)
            require(not missing, "Detached extra")
            previous = receipt
        return True
    except (TypeError, KeyError, ValueError, AttributeError, IndexError, RecursionError) as exc:
        raise ValueError("Unverifiable runner record") from exc


def strings(call):
    if call.keywords or len(call.args) > 16:
        raise ValueError("Unsupported binding")
    positional = []
    for operand in call.args:
        if type(operand) is ast.Constant:
            positional.append(operand)
        elif (
            isinstance(operand, ast.Starred)
            and type(operand.value) in (ast.List, ast.Tuple)
            and len(operand.value.elts) <= 16
        ):
            positional.extend(operand.value.elts)
        else:
            raise ValueError("Nonliteral argument")
    require(
        0 < len(positional) <= 16
        and all(
            type(x) is ast.Constant and isinstance(x.value, str) and len(x.value) <= 1024
            for x in positional
        ),
        "Nonstring argument",
    )
    return [n.value for n in positional]


def _separate(n, root, parents, depth=0, kind="data"):
    """Validate one consumer by following its definitions backwards in lexical scope."""
    if depth >= 14:
        return False

    def origin(value, want):
        return _separate(value, root, parents, depth + 1, want)

    def literal(x):
        return (
            isinstance(x, ast.Constant)
            and isinstance(x.value, str)
            and len(x.value) <= 255
            and not x.value.startswith(("/", "\\"))
            and ".." not in x.value.split("/")
            and x.value.endswith((".txt", ".json", ".toml"))
        )

    if isinstance(n, ast.Constant):
        return kind == "data" and literal(n)
    if isinstance(n, ast.BinOp):
        if isinstance(n.op, ast.Add) and kind == "series":
            return origin(n.left, kind) and origin(n.right, kind)
        return (
            isinstance(n.op, ast.Div)
            and kind in {"path", "data"}
            and isinstance(n.right, ast.Constant)
            and type(n.right.value) is str
            and (kind == "path" or literal(n.right))
            and origin(n.left, "path")
        )
    if isinstance(n, ast.Attribute):
        return kind == "path" and n.attr == "parent" and origin(n.value, "path")
    if isinstance(n, ast.Call) and len(n.args) == 1 and not n.keywords:
        [arg] = n.args
        if isinstance(n.func, ast.Name) and n.func.id == "tuple" and kind == "series":
            return origin(arg, "series")
        if isinstance(n.func, ast.Name) and n.func.id == "Path" and kind == "path":
            return (
                origin(n.func, "pathlib")
                and isinstance(arg, ast.Name)
                and (arg.id == "__file__" or origin(arg, "temporary"))
            )
        if not isinstance(n.func, ast.Attribute) or not literal(arg):
            return False
        if kind == "series":
            return n.func.attr == "glob" and origin(n.func.value, "path")
        return kind == "data" and n.func.attr == "with_suffix" and origin(n.func.value, "data")
    if not isinstance(n, ast.Name):
        return False

    def owner(expr):
        while not isinstance(
            expr, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
        ):
            expr = parents[expr]
        return expr

    local = owner(n)
    scope = {root, local}
    if local is not root:
        above = owner(parents[local])
        if isinstance(above, ast.ClassDef):
            above = owner(parents[above])
        if above is not root:
            return False
    if not isinstance(local, (ast.Module, ast.FunctionDef)):
        return False
    writes = []
    for x in ast.walk(root):
        if isinstance(x, ast.arg) and n.id == x.arg and owner(x) in scope:
            writes.append(x)
        if (
            isinstance(x, (ast.ClassDef, ast.AsyncFunctionDef, ast.FunctionDef))
            and n.id == x.name
            and owner(parents[x]) in scope
        ):
            return False
        if (
            isinstance(x, ast.alias)
            and (x.asname or x.name.partition(".")[0]) == n.id
            and owner(x) in scope
        ):
            writes.append(x)
        if (
            isinstance(x, ast.Name)
            and x.id == n.id
            and not isinstance(x.ctx, ast.Load)
            and owner(x) in scope
        ):
            writes.append(x)
    if len(writes) != 1 or (writes[0].lineno, writes[0].col_offset) >= (n.lineno, n.col_offset):
        return False
    [x] = writes
    parent = parents[x]
    if isinstance(x, ast.alias):
        return kind == "pathlib" and ast.unparse(parent) == "from pathlib import Path"
    if isinstance(x, ast.arg):
        if (
            local not in root.body
            or not local.name.startswith("test_")
            or ast.unparse(local.args) != n.id
        ):
            return False
        if kind == "path":
            return (
                n.id == "tmp_path"
                and local.name.startswith("test_")
                and not local.decorator_list
                and ast.unparse(local.args) == "tmp_path"
            )
        return (
            kind == "data"
            and len(local.decorator_list) == 1
            and any(
                isinstance(imported, ast.Import)
                and ast.unparse(imported) == "import pytest"
                and imported.lineno < local.lineno
                for imported in root.body
            )
            and any(
                isinstance(d, ast.Call)
                and ast.unparse(d.func) == "pytest.mark.parametrize"
                and len(d.args) == 2
                and isinstance(d.args[0], ast.Constant)
                and d.args[0].value == n.id
                and not any(k.arg != "ids" for k in d.keywords)
                and origin(d.args[1], "series")
                for d in local.decorator_list
            )
        )
    if isinstance(parent, ast.withitem):
        return (
            kind == "temporary"
            and ast.unparse(parent.context_expr) == "tempfile.TemporaryDirectory()"
        )
    if isinstance(parent, ast.Assign) and len(parent.targets) == 1:
        return origin(parent.value, kind)
    if isinstance(parent, ast.For):
        return kind == "data" and origin(parent.iter, "series")
    if (
        isinstance(parent, ast.Tuple)
        and isinstance(loop := parents[parent], ast.For)
        and isinstance(loop.iter, ast.Call)
        and isinstance(loop.iter.func, ast.Name)
        and loop.iter.func.id == "zip"
        and parent.elts[0] is x
        and loop.iter.args
    ):
        return kind == "data" and origin(loop.iter.args[0], "series")
    return False


def observation(files):
    readers = []
    require(len(files) <= 32 and sum(len(t) for t in files.values()) <= 150000, "Observation limit")
    work = 0
    test_consumers = set()
    users = set()
    for path, source in sorted(files.items()):
        root = ast.parse(source)
        parents = {c: n for n in ast.walk(root) for c in ast.iter_child_nodes(n)}
        work += len(parents)
        require(work <= 30000, "Syntax limit")
        for node in ast.walk(root):
            if (
                isinstance(node, ast.FunctionDef)
                and node.name.startswith("test_")
                and node.args.args
            ):
                if node.args.args[0].arg == "tmp_path" or any(
                    isinstance(d, ast.Call) and ast.unparse(d.func) == "pytest.mark.parametrize"
                    for d in node.decorator_list
                ):
                    require(node.name not in test_consumers, "Non-unique runner consumer")
                    test_consumers.add(node.name)
            if isinstance(node, (ast.Name, ast.alias, ast.Attribute)):
                users.add(getattr(node, "id", getattr(node, "attr", getattr(node, "name", ""))))
            name = getattr(node, "attr", getattr(node, "id", getattr(node, "name", "")))
            require(
                name
                not in {
                    "__cached__",
                    "__code__",
                    "getfile",
                    "linecache",
                    "getsource",
                    "getsourcelines",
                    "__loader__",
                    "__spec__",
                    "get_source",
                    "get_data",
                },
                "Potential source observer",
            )
            if name in {"Path", "pytest", "tempfile"}:
                if isinstance(node, ast.alias):
                    require(
                        ast.unparse(parents[node])
                        in {"from pathlib import Path", "import tempfile", "import pytest"},
                        "Provider import",
                    )
                elif isinstance(node, ast.Name):
                    require(
                        isinstance(node.ctx, ast.Load)
                        and isinstance(
                            parents[node],
                            (ast.Attribute, ast.arg, ast.AnnAssign, ast.Call, ast.FunctionDef),
                        ),
                        "Provider escape",
                    )
                elif not isinstance(node, ast.Attribute):
                    raise ValueError("Shadowed provider")
            if isinstance(node, ast.arg):
                require(node.arg not in {"pytest", "Path", "tempfile"}, "Shadowed API")
            if isinstance(node, ast.alias):
                require(node.asname not in {"Path", "pytest", "tempfile"}, "Shadowed provider")
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                require(
                    node.name not in {"tmp_path", "__truediv__", "__rtruediv__", "__fspath__"},
                    "Path override",
                )
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
                require(
                    node.attr
                    not in {
                        "glob",
                        "TemporaryDirectory",
                        "parametrize",
                        "parent",
                        "with_suffix",
                        "Path",
                        "zip",
                        "tuple",
                        "mark",
                        "read_text",
                        "read_bytes",
                        "open",
                    }
                    and (node.attr == "__module__" or not node.attr.startswith("__")),
                    "Path protocol write",
                )
            blocker = {
                "__fspath__",
                "setattr",
                "delattr",
                "getattr",
                "__dict__",
                "symlink",
                "hardlink_to",
                "lstat",
                "stat",
                "symlink_to",
                "link_to",
                "rename",
                "getsize",
                "getmtime",
                "getctime",
                "readlink",
                "link",
                "sendfile",
                "move",
                "copyfileobj",
                "copyfile",
            }
            require(name not in blocker, "Source metadata or file mutation")
            if name == "replace":
                call = parents[node]
                require(
                    isinstance(call, ast.Call)
                    and len(call.args) == 2
                    and [getattr(x, "value", None) for x in call.args] == ["\r\n", "\n"],
                    "Unproved path rename",
                )
            if name == "__file__":
                parent = parents[node]
                require(
                    isinstance(node, ast.Name)
                    and isinstance(node.ctx, ast.Load)
                    and isinstance(parent, ast.Call)
                    and ast.unparse(parent) == "Path(__file__)"
                    and getattr(parents[parent], "attr", None) == "parent",
                    "Unconfined __file__",
                )
            if name in {"tuple", "zip"}:
                require(
                    isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load),
                    "Replaced builtin",
                )
            if isinstance(node, ast.alias):
                require(node.asname not in {"tuple", "zip", "__file__"}, "Aliased builtin")
            if name in {"open", "read_text", "read_bytes"}:
                call = parents.get(node)
                require(
                    len(readers) < 40 and isinstance(call, ast.Call) and call.func is node,
                    "Unsupported indirect read",
                )
                expr = (
                    node.value
                    if isinstance(node, ast.Attribute)
                    else call.args[0]
                    if call.args
                    else None
                )
                require(_separate(expr, root, parents), "Unverified data provenance")
                readers.append(
                    [
                        path,
                        [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset],
                        name,
                    ]
                )
    require(not test_consumers.intersection(users), "Manual call of parameter consumer")
    return dict(readers=readers)
