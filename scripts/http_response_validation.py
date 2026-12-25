"""Replay the independent source locations exposed by response proofs."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts.postponed_imports import span
from scripts.transfer_validation import definition


def check_paths(pair, report, proofs):
    if not proofs:
        return
    known = {n.id for n in report.nodes}
    for revision, snapshot in (("before", pair.base), ("after", pair.head)):
        trees = {p: ast.parse(source) for p, source in snapshot.files.items()}
        sites = {
            p: {(n.lineno, n.end_lineno) for n in ast.walk(tree) if hasattr(n, "lineno")}
            for p, tree in trees.items()
        }

        def function(sid, trees=trees):
            return definition(trees[sid.split("::")[0]], sid)

        def path(sid, witness, target):
            ids, hops = witness["path"], witness["hops"]
            require(
                ids[0] == sid and ids[-1] in report.changed and set(ids) <= known,
                "Foreign or unchanged dispatch target",
            )
            for (source, dest), hop in zip(pairwise(ids), hops, strict=True):
                require(
                    hop["target"] == [dest.split("::")[0], *span(function(dest))]
                    and hop["call"][0] == source.split("::")[0]
                    and any(
                        isinstance(n, ast.Call) and span(n) == hop["call"][1:]
                        for n in ast.walk(function(source))
                    ),
                    "Missing or misdirected source call",
                )
            file, lo, hi = target
            require(file == ids[-1].split("::")[0], "Wrong operation module")
            require(
                any(
                    isinstance(n, (ast.Assign, ast.AnnAssign, ast.Call, ast.If))
                    and span(n.test if isinstance(n, ast.If) else n) == [lo, hi]
                    for n in ast.walk(function(ids[-1]))
                ),
                "Operation outside the target",
            )

        for sid, proof in proofs.items():
            row = proof[revision]
            ops = row["operations"]
            for file, lo, hi in ops.values():
                require((lo, hi) in sites[file], "Unknown response operation site")
            target = "setup" if row["outcome"] == "bypass" else row["outcome"]
            path(sid, row, ops[target])
            if "setup" in row:
                path(sid, row["setup"], ops["setup"])
            if target == "delay":
                require(
                    {"send", "decision", "status", "delay"} <= ops.keys()
                    and type(row["status"]) is int,
                    "Missing response evidence",
                )
            if row["outcome"] == "bypass":
                require("delay" not in ops and "return" in ops, "Unverified return")
