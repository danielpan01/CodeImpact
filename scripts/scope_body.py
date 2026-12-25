"""Prove when resolving a function object is independent of its edited body."""

import ast
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit
from scripts.formatter_exports import DECLINE
from scripts.postponed_imports import plain, require, span

MAX_FILES = 32
MAX_CHARS = 150_000
MAX_CALLERS = 64
MAX_NODES = 4096


def hook(name):
    return name.lower().startswith(("setup", "teardown", "pytest_", "__")) or name in {
        "load_tests",
        "pytestmark",
        "pytest_plugins",
    }


MODULE = "::<module>"


def site(path, node):
    return [path, *span(node)]


def headers(tree):
    """Strictly passive declarations. Even an unchanged eager expression may enter the edit."""
    scope = audit(tree.body)
    require(not scope.wildcard and not scope.blocked)
    require(all(n == 1 for n in scope.counts.values()))
    require(not scope.counts.keys() & {"callable", "load_tests", "pytestmark", "pytest_plugins"})
    for node in tree.body:
        if plain(node):
            continue
        require(isinstance(node, ast.FunctionDef))
        require(
            not node.name.lower().startswith(("__", "setup", "teardown", "pytest_"))
            and not node.decorator_list
            and not node.type_params
            and not node.returns
            and not any(isinstance(a, ast.arg) and a.annotation for a in ast.walk(node.args))
            and all(
                d is None or isinstance(d, ast.Constant)
                for d in [*node.args.defaults, *node.args.kw_defaults]
            )
        )


def imports(source, path, public):
    require(isinstance(source, ast.ImportFrom) and not source.level and len(source.names) == 1)
    alias = source.names[0]
    require(source.module == path and alias.name == public)
    local = alias.asname or alias.name
    require(not local.lower().startswith(("__", "test", "setup", "teardown", "pytest")))
    require(local not in {"load_tests", "callable"})
    return local


def inspect_only(pair, path, sid):
    client, name = sid.split("::")
    require(is_test_file(client) and "/" not in client)
    parts = PurePosixPath(path.removesuffix(".py")).parts
    require(
        len(parts) in (1, 2) and all(p.isidentifier() and not p.startswith("__") for p in parts)
    )
    package = parts[0] + "/__init__.py"
    proof = {}
    for side, snap in (("before", pair.base), ("after", pair.head)):
        needed = {client, path} | ({package} if len(parts) == 2 else set())
        require(needed == snap.files.keys())
        provider = ast.parse(snap.files[path])
        headers(provider)
        (fn,) = [n for n in provider.body if not plain(n)]
        require(not fn.name.startswith("test"))
        # Reject contextual syntax that ast.parse alone accepts, such as
        # break outside a loop. This rule only needs scalar returns.
        (body,) = [n for n in fn.body if not plain(n)]
        require(
            isinstance(body, ast.Return)
            and all(
                isinstance(
                    node,
                    (
                        ast.Return,
                        ast.Constant,
                        ast.Name,
                        ast.Load,
                        ast.BinOp,
                        ast.Add,
                        ast.Sub,
                        ast.Mult,
                        ast.UnaryOp,
                        ast.USub,
                        ast.UAdd,
                    ),
                )
                for node in ast.walk(body)
            )
        )
        public = fn.name
        sites = []
        if len(parts) == 2:
            (export,) = ast.parse(snap.files[package]).body
            require(
                isinstance(export, ast.ImportFrom)
                and export.level == 1
                and export.module == parts[1]
                and len(export.names) == 1
            )
            alias = export.names[0]
            require(alias.name == public)
            public = alias.asname or public
            require(not hook(public) and public != parts[1])
            sites.append(site(package, export))
        tree = ast.parse(snap.files[client])
        source, *rest = tree.body
        local = imports(source, parts[0], public)
        headers(ast.Module(body=rest, type_ignores=[]))
        require(audit(tree.body).counts[local] == 1)
        (test,) = [n for n in rest if isinstance(n, ast.FunctionDef) and n.name == name]
        require(not ast.unparse(test.args) and 1 <= len(test.body) <= 8)
        reads = []
        for statement in test.body:
            require(isinstance(statement, ast.Assert) and statement.msg is None)
            value = statement.test
            if isinstance(value, ast.Compare):
                require(len(value.ops) == 1 and isinstance(value.comparators[0], ast.Constant))
                require(isinstance(value.ops[0], (ast.Eq, ast.NotEq, ast.Is, ast.IsNot)))
                value = value.left
            require(ast.unparse(value) in {local, f"callable({local})", f"{local}.__name__"})
            reads.append(site(client, value))
        proof[side] = dict(
            definition=site(path, fn),
            binding=site(client, source),
            reexports=sites,
            test=site(client, test),
            observations=reads,
        )
    return proof


def edits(pair, paths):
    """Compare whole syntax except ordinary top-level function bodies."""
    records = {}
    for path in paths:
        old, new = [ast.parse(s.files[path]) for s in (pair.base, pair.head)]
        require(all(sum(1 for _ in ast.walk(t)) <= MAX_NODES for t in (old, new)))
        changed = {}
        require(len(old.body) == len(new.body))
        for a, b in zip(old.body, new.body, strict=True):
            if ast.dump(a) == ast.dump(b):
                continue
            require(isinstance(a, ast.FunctionDef) and isinstance(b, ast.FunctionDef))
            require(a.name == b.name and not a.decorator_list and not b.decorator_list)
            require(not a.type_params and not b.type_params and not a.returns and not b.returns)
            require(ast.dump(a.args) == ast.dump(b.args))
            require(ast.get_docstring(a, clean=False) == ast.get_docstring(b, clean=False))
            require(a.name not in changed)
            changed[a.name] = [site(path, a), site(path, b)]
        require(changed)
        records[path] = changed
    return records


def decide(pair, report, *, cold=False):
    if (
        report.removed
        or pair.base.files.keys() != pair.head.files.keys()
        or len(pair.head.files) > MAX_FILES
        or any("conftest" in PurePosixPath(p.removesuffix(".py")).parts for p in pair.head.files)
    ):
        return {}
    paths = sorted(p for p, text in pair.base.files.items() if text != pair.head.files[p])
    if not 1 <= len(paths) <= 2 or any(is_test_file(p) for p in paths):
        return {}
    rows = [
        r
        for r in report.recommendations
        if r.path_revision == "both"
        and r.reason == "Conservative module/import dependency"
        and r.evidence_path[-1].removesuffix(MODULE) in paths
        and r.evidence_path[-1].endswith(MODULE)
        and r.symbol not in report.changed
    ]
    if (
        not rows
        or len(rows) > MAX_CALLERS
        or any(sum(map(len, s.files.values())) > MAX_CHARS for s in (pair.base, pair.head))
    ):
        return {}
    try:
        changed = edits(pair, paths)
    except DECLINE:
        return {}
    out = {}
    for path in paths:
        ids = sorted(r.symbol for r in rows if r.evidence_path[-1] == path + MODULE)
        if not ids:
            continue
        if len(paths) == 1 and len(pair.head.files) <= 3:
            for sid in ids:
                try:
                    proof = inspect_only(pair, path, sid)
                    out[sid] = dict(
                        remove=True,
                        reason="Only the stable function binding is inspected.",
                        changed=changed,
                        **proof,
                    )
                except DECLINE:
                    pass
        if any("." in s.split("::")[1] for s in report.changed if s.startswith(path + "::")):
            from scripts.scope_closure import excluded

            for group in [[sid] for sid in ids] if cold else [ids]:
                try:
                    proofs = excluded(pair, path, group, changed)
                    for sid, proof in proofs.items():
                        out[sid] = dict(
                            remove=True,
                            reason="The edited closure is never selected.",
                            changed=changed,
                            **proof,
                        )
                except DECLINE:
                    continue
    return out
