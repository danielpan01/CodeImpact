"""Independently inspect source ranges and graph attachment outside inference."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts.argument_syntax import site
from scripts.evaluate_receiver_dispatch import check_binding
from scripts.semantic_core import SIDES
from scripts.transfer_validation import definition


def validate(engine):
    report = engine.report
    pair = engine.pair
    nodes = {n.id for n in report.nodes}
    discovered = {n.id for n in report.nodes if n.kind == "test"}
    picks = {r.symbol for r in report.recommendations}
    require(set(engine.orders["combined"]) == picks, "Detached order")
    for order in engine.orders.values():
        require(len(order) == len(set(order)) and set(order) <= discovered, "Undiscovered pick")
    for sid, proof in engine.reference.added.items():
        if sid not in engine.rejected:
            check_binding(pair, proof)
    for side, key in SIDES:
        files = getattr(pair, key).files
        cache = {}
        known = {}

        def tree(p, cache=cache, files=files):
            if p not in cache:
                cache[p] = ast.parse(files[p])
            return cache[p]

        for sid, row in engine.ledger.items():
            require(sid in discovered, "Unknown caller")
            if row["action"] == "retain":
                continue
            if sid in engine.rejected:
                require(
                    sid not in picks and sid in engine.reference.added, "Invalid rejected binding"
                )
                continue
            require(row.get(side, {}).get("sites"), "Missing bilateral sites")
            for path, lo, hi in row[side]["sites"]:
                if path in files and path not in known:
                    known[path] = set()
                    for node in ast.walk(tree(path)):
                        if hasattr(node, "lineno"):
                            known[path].update(
                                {tuple(site(path, node)), (path, node.lineno, node.end_lineno)}
                            )
                require(
                    path in files
                    and (path, lo, hi) in known[path]
                    and type(lo) is type(hi) is int
                    and 1 <= lo <= hi <= len(files[path].splitlines()),
                    "Unverified operation range",
                )
            if row["action"] == "remove":
                require(sid not in picks and sid in engine.removed, "Missing withheld evidence")
                # A second, direct check of the source-localized stop and catch.
                facts = row[side]
                if row["kind"] == "exception":
                    origin = facts["provider"].partition("::")[0]
                    require(
                        facts["check"] != facts["length"]
                        and any(
                            isinstance(n, ast.Raise) and site(origin, n) == facts["failure"]
                            for n in ast.walk(tree(origin))
                        )
                        and any(
                            isinstance(n, ast.ExceptHandler) and site(origin, n) == facts["handler"]
                            for n in ast.walk(tree(origin))
                        ),
                        "Unverified exceptional exit",
                    )
                if row["kind"] == "parser":
                    require(
                        facts["signed"] == (side == "after")
                        and facts["rows"]
                        and all(
                            r["result"] == "bypass"
                            and set(r["values"]) <= {"string", "null", "true", "false"}
                            for r in facts["rows"]
                        ),
                        "Unverified input row",
                    )
                continue
            proof = engine.added[sid][side]
            chain = proof["path"]
            require(
                sid in picks
                and chain[0] == sid
                and set(chain) <= nodes
                and len(set(chain)) == len(chain)
                and chain[-1] in report.changed,
                "Broken caller path",
            )
            for (src, dst), hop in zip(pairwise(chain), proof["hops"], strict=True):
                a, b = src.partition("::")[0], dst.partition("::")[0]
                fn = definition(tree(a), src)
                end = definition(tree(b), dst)
                require(
                    site(b, end) == hop["target"]
                    and any(
                        isinstance(n, ast.Call) and site(a, n) == hop["call"] for n in ast.walk(fn)
                    ),
                    "Detached call evidence",
                )
            if row["kind"] == "receiver":
                require(proof["operation"] == site(b, end.body[-1]), "Detached receiver operation")
            else:
                op = proof["operations"]["normalize" if key == "head" else "assign"]
                require(
                    any(
                        isinstance(n, ast.AnnAssign)
                        and site(b, n) == op
                        and n.target.attr == proof["field"]
                        and isinstance(n.value, ast.SetComp if key == "head" else ast.Name)
                        for n in end.body
                    ),
                    "Detached normalization",
                )
