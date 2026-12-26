"""Shared prerequisites for bilateral, operation-specific module bypasses."""

import ast
import tomllib
from collections import defaultdict
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets
from scripts.argument_syntax import DECLINE
from scripts.lifecycle_ir import LIMITS, Revision
from scripts.scope_companion import Blocked, check
from scripts.semantic_engine import FALLBACK


def policy(files):
    check(
        not any(
            PurePosixPath(p).name in {"pytest.ini", "setup.cfg", "tox.ini", ".pytest.ini"}
            for p in files
        ),
        "Additional test configuration",
    )
    raw = files.get("pyproject.toml", "")
    check(isinstance(raw, str) and len(raw) <= 16384, "Configuration size")
    data = tomllib.loads(raw)
    tool = data.get("tool", {})
    check(
        tool.get("pytest", {})
        in ({}, {"ini_options": {"addopts": ["--import-mode=importlib"], "pythonpath": "src"}})
        and not data.get("project", {}).get("entry-points")
        and not tool.get("poetry", {}).get("plugins"),
        "Additional plugin or pytest settings",
    )


def surface(rev, start, libraries):
    """Trace imports and implicit package initializers, stopping at named external protocols."""
    check(
        not any(PurePosixPath(p).name == "conftest.py" for p in rev.files),
        "Competing fixture setup",
    )
    todo = [start]
    seen = set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        check(len(seen) <= 20, "Import closure limit")
        for directory in PurePosixPath(path).parents:
            init = str(directory / "__init__.py")
            if init in rev.files:
                todo.append(init)
        scope = rev.names(path)
        check(
            max(scope.counts.values(), default=0) <= 1
            and not (
                scope.counts.keys()
                & {
                    "__getattr__",
                    "pytest_plugins",
                    "pytestmark",
                    "setup_module",
                    "setup_function",
                    "teardown_module",
                    "teardown_function",
                }
            ),
            "Shadowed binding or collection hook",
        )
        for stmt in rev.tree(path).body:
            if not isinstance(stmt, (ast.Import, ast.ImportFrom)):
                continue
            if isinstance(stmt, ast.ImportFrom) and stmt.level:
                check(stmt.level <= len(PurePosixPath(path).parents) - 1, "Above-root import")
            for key in import_targets(stmt, path, rev.modules)[1]:
                if key in libraries:
                    root = key.partition(".")[0]
                    check(all(k.partition(".")[0] != root for k in rev.modules), "Shadowed library")
                else:
                    check(key in rev.modules, "Unresolved import prerequisite")
                    todo.append(rev.modules[key])
    return sorted(seen)


def closed(sid, adjacency):
    seen = set()
    todo = [sid]
    while todo:
        source = todo.pop()
        if source in seen:
            continue
        seen.add(source)
        check(len(seen) <= 96, "Graph closure limit")
        for e in adjacency[source]:
            check(
                e.before
                and e.after
                and e.kind in {"module", "import"}
                and e.target.endswith("::<module>"),
                "Independent or one-sided dependency",
            )
            todo.append(e.target)


def signature(rev, target):
    """Ignore only the target body. Keep its signature, siblings, headers and class body."""
    path, _, qual = target.partition("::")
    fn = rev.definition(target)
    check(
        isinstance(fn, ast.FunctionDef) and not fn.decorator_list and not fn.type_params,
        "Wrapped or dynamic edit",
    )
    owner = rev.definition(target.rpartition(".")[0]) if "." in qual else fn
    tree = rev.tree(path)
    outside = [ast.dump(s) for s in tree.body if s is not owner]
    if owner is not fn:
        outside.extend(ast.dump(s) for s in owner.body if s is not fn)
        outside.extend(
            ast.dump(x)
            for x in [*owner.decorator_list, *owner.keywords, *owner.bases, *owner.type_params]
        )
    return outside, ast.dump(fn.args), fn.returns and ast.dump(fn.returns)


def bypass(pair, report, supplemental, kind, target, setup, inspect, reason):
    path = target.partition("::")[0]
    if report.removed or len(report.edges) > 1024 or len(report.recommendations) > 128:
        return {}
    candidates = sorted(
        r.symbol
        for r in report.recommendations
        if r.reason == FALLBACK and r.path_revision == "both" and r.symbol not in report.changed
    )
    if not candidates or len(candidates) > LIMITS["paths"]:
        return {}

    def note(exc):
        return dict(
            kind=kind,
            action="retain",
            contract=None,
            reason=str(exc) if isinstance(exc, Blocked) else "Unverified syntax or binding",
        )

    try:
        check(
            pair.base.files.keys() == pair.head.files.keys()
            and all(v == pair.head.files[k] for k, v in pair.base.files.items() if k != path),
            "Independent change outside provider",
        )
        check(
            set(report.changed) <= {path + "::<module>", target, target.rpartition(".")[0]}
            and any(c.symbol == target and c.status == "modified" for c in report.changes),
            "Additional changed operation",
        )
        for key in ("base", "head"):
            policy(supplemental[key])
        revs = [Revision(pair.base), Revision(pair.head)]
        check(
            signature(revs[0], target) == signature(revs[1], target),
            "Competing change outside body",
        )
        facts = setup(revs, target)
        graph = defaultdict(list)
        for edge in report.edges:
            graph[edge.source].append(edge)
    except DECLINE as exc:
        return {sid: note(exc) for sid in candidates}
    result = {}
    for sid in candidates:
        try:
            closed(sid, graph)
            before, after = (
                inspect(rev, sid, target, fact) for rev, fact in zip(revs, facts, strict=True)
            )
            for record in [before, after]:
                check(
                    len(record["steps"]) <= LIMITS["steps"]
                    and all(0 < len(s["detail"]) <= 240 for s in record["steps"]),
                    "Proof size limit",
                )
            result[sid] = dict(
                action="remove", kind=kind, contract=None, reason=reason, before=before, after=after
            )
        except DECLINE as exc:
            result[sid] = note(exc)
    return result
