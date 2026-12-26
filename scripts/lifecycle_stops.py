"""Explain a missing link without proposing reach or non-reach."""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import dotted
from scripts.argument_syntax import DECLINE, site
from scripts.lifecycle_ir import Status
from scripts.semantic_core import SIDES


def observe(rev, sid):
    path, _, qual = sid.partition("::")
    node = rev.definition(sid)
    for folder in PurePosixPath(path).parents:
        config = str(folder / "conftest.py")
        if config not in rev.files or "autouse" not in rev.files[config]:
            continue
        for fn in rev.tree(config).body:
            if not isinstance(fn, ast.AsyncFunctionDef):
                continue
            for dec in fn.decorator_list:
                if (
                    isinstance(dec, ast.Call)
                    and isinstance(dec.func, ast.Attribute)
                    and dec.func.attr == "fixture"
                    and any(
                        k.arg == "autouse"
                        and isinstance(k.value, ast.Constant)
                        and k.value.value is True
                        for k in dec.keywords
                    )
                ):
                    for child in ast.walk(fn):
                        if isinstance(child, (ast.Await, ast.AsyncWith)):
                            return (
                                "Async autouse fixture needs external setup before delivery.",
                                site(config, child),
                            )
    if "." in qual:
        setup = rev.definition(sid.rpartition(".")[0] + ".setUp")
        for child in ast.walk(setup):
            if isinstance(child, ast.Call) and dotted(child.func) in ("open", "os.makedirs"):
                return (
                    "Unittest setup has an external file prerequisite before construction.",
                    site(path, child),
                )
    args = {a.arg for a in node.args.args}
    calls = {}
    for n in ast.walk(node):
        if (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and dotted(n.func.value) in args
        ):
            calls.setdefault(n.func.value.id, {})[n.func.attr] = n
    for ops in calls.values():
        if {"write", "expect"} <= ops.keys():
            return "Interactive fixture. Terminal event delivery is unverified.", site(
                path, ops["expect"]
            )
    return None


def diagnostic(revs, sid):
    try:
        observations = [observe(rev, sid) for rev in revs]
        if all(observations) and observations[0][0] == observations[1][0]:
            return dict(
                kind="dependencies",
                action="retain",
                reason=observations[0][0],
                contract=None,
                status=Status.UNSUPPORTED.value,
                stops={side: v[1] for (side, _), v in zip(SIDES, observations, strict=True)},
            )
    except DECLINE:
        return None
    return None


def caller_stop(pair, sid):
    """A file-local diagnostic can never authorize an addition or removal."""
    from scripts.lifecycle_ir import Revision

    p = sid.partition("::")[0]
    if ".expect(" not in pair.head.files.get(p, ""):
        return None
    try:
        local = [
            Revision(snapshot.model_copy(update={"files": {p: snapshot.files[p]}}))
            for snapshot in (pair.base, pair.head)
        ]
        row = diagnostic(local, sid)
        if row:
            row["reason"] = "Revision limit. " + row["reason"]
        return row
    except DECLINE:
        return None
