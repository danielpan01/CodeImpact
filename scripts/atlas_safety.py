"""Mandatory delivery gates applied during inference, before any precision upgrade."""

import ast

from scripts import safeproof_flow as base
from scripts import saferunner_setup
from scripts.argument_syntax import DECLINE
from scripts.atlas_core import headers
from scripts.lifecycle_ir import SPECIAL, Revision
from scripts.scope_companion import check


class DirectTrace(base.SafeTrace):
    """No asynchronous execution contract. Reaching setup is independent of test delivery."""

    def run(self, f, kind):
        check(not isinstance(f.fn, ast.AsyncFunctionDef), "Unestablished coroutine driver")
        return super().run(f, kind)


def generic(pair, sid, target):
    row = base.prove(pair, sid, target)
    if row["action"] != "add":
        return row
    try:
        revs = [Revision(pair.base), Revision(pair.head)]
        ops = base.operation(*(rev.definition(target) for rev in revs))
        for rev, op, edited in zip(revs, ops, base.edited_expressions(*ops), strict=True):
            for path in sorted(rev.files):
                generic_construction(rev, path)
            DirectTrace(rev, sid, target, op, edited).proof()
        return row
    except DECLINE as exc:
        return dict(action="retain", kind="delivery", reason=str(exc) or "Unresolved delivery")


def construction(revision, path):
    """Refine the frozen surface check, which already rejects active class bodies and bases."""
    headers(revision.tree(path))
    names = revision.names(path)
    for cls in revision.tree(path).body:
        if not isinstance(cls, ast.ClassDef):
            continue
        check(names.counts[cls.name] == 1 and cls.name not in names.blocked, "Rebound class")
        members = set()
        check(
            not (cls.keywords or cls.decorator_list or cls.type_params), "Class construction hook"
        )
        for stmt in cls.body:
            if isinstance(stmt, ast.Pass) or (
                isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Constant)
                and isinstance(stmt.value.value, str)
            ):
                continue
            key = stmt.name if isinstance(stmt, ast.FunctionDef) else base.one(stmt.targets).id
            check(
                not key.startswith("__")
                or (
                    key == "__init__"
                    and isinstance(stmt, ast.FunctionDef)
                    and not stmt.decorator_list
                ),
                "Unsupported class protocol",
            )
            key = base.mangled(cls, key)
            check(key not in members, "Competing member")
            members.add(key)


def setup(pair, sid, target):
    row = saferunner_setup.prove(pair, sid, target)
    if row["action"] == "add":
        try:
            for side, snapshot in (("before", pair.base), ("after", pair.head)):
                revision = Revision(snapshot)
                for path in row[side]["imports"]:
                    construction(revision, path)
        except DECLINE as exc:
            return dict(
                action="retain",
                kind="construction",
                reason=str(exc) or "Unsupported class construction",
            )
    return row


def recheck(pair, sid, row):
    rule = setup if "assumptions" in row else generic
    from codeimpact.real_evaluate import canonical_hash

    replay = rule(pair, sid, row["before"]["target"])
    if replay["action"] == "add":
        for k, value in replay.items():
            if k != "action" and canonical_hash(row.get(k)) != canonical_hash(value):
                return dict(
                    action="retain",
                    kind="evidence",
                    reason="Prior proof differs from reconstructed " + k,
                )
    return replay


def generic_construction(revision, path):
    tree = revision.tree(path)
    headers(tree)
    imports = {
        a.name: n.module
        for n in tree.body
        if isinstance(n, ast.ImportFrom) and not n.level
        for a in n.names
        if not a.asname
    }
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        names = revision.names(path)
        check(
            not (cls.keywords or cls.type_params)
            and len(cls.bases) <= 1
            and all(isinstance(b, ast.Name) for b in cls.bases)
            and names.counts[cls.name] == 1
            and cls.name not in names.blocked,
            "Unsupported class binding",
        )
        if cls.decorator_list:
            check(
                ast.unparse(base.one(cls.decorator_list)) == "dataclass"
                and imports.get("dataclass") == "dataclasses"
                and names.counts["dataclass"] == 1,
                "Unknown class decorator",
            )
        keys = set()
        for s in base.body(cls):
            if isinstance(s, ast.Pass):
                continue
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                key = s.name
                check(
                    not s.decorator_list
                    or ast.unparse(base.one(s.decorator_list)) == "property"
                    and not names.counts["property"],
                    "Custom descriptor",
                )
            else:
                check(
                    isinstance(s, (ast.Assign, ast.AnnAssign))
                    and (s.value is None or isinstance(s.value, ast.Constant)),
                    "Executable class body",
                )
                key = (s.target if isinstance(s, ast.AnnAssign) else base.one(s.targets)).id
            key = base.mangled(cls, key)
            check(
                key
                not in keys
                | SPECIAL
                | {"__class_getitem__", "__set_name__", "__test__", "__classcell__"},
                "Conflicting class protocol",
            )
            keys.add(key)
