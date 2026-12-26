"""Source and identity checks for the v1 operation certificate.

A projected edge compresses a lifecycle dependency. Its text distinguishes
it from a direct Python call. The independent inference replay is mandatory
in addition to these structural checks.
"""

import ast

from codeimpact.real_evaluate import require
from scripts.argument_syntax import DECLINE, site
from scripts.lifecycle_ir import LIMITS, Revision
from scripts.semantic_core import SIDES

KINDS = {
    "test",
    "fixture",
    "setup",
    "return",
    "invoke",
    "constructor",
    "method",
    "argument",
    "branch",
    "registration",
    "driver",
    "operation",
    "teardown",
    "bypass",
    "alias",
    "field",
    "exception",
}


def verify(rev, symbol, step):
    p, _, qual = symbol.partition("::")
    if qual == "<module>":
        root = rev.tree(p)
    else:
        root = rev.definition(symbol)
    loc = step["site"]
    require(
        len(loc) == 3
        and loc[0] == p
        and type(loc[1]) is type(loc[2]) is int
        and 1 <= loc[1] <= loc[2] <= len(rev.files[p].splitlines())
        and any(
            loc in (site(p, n), [p, n.lineno, n.end_lineno])
            for n in ast.walk(root)
            if hasattr(n, "lineno")
        ),
        "Detached lifecycle statement",
    )
    return root


def validate_sites(pair, sid, record, *, revisions=None):
    try:
        require(record["action"] in ("add", "remove", "upgrade"), "Unknown change")
        is_driver = record["kind"] == "driver"
        require(
            record.get("contract") == ("pytest-json-v1" if is_driver else None),
            "Unsupported contract",
        )
        if is_driver:
            from scripts.lifecycle_driver import authenticated

            require(authenticated(record["contract"]) is None, "Unauthenticated version")
        require(record["before"]["target"] == record["after"]["target"], "Mixed provider")
        for i, (side, key) in enumerate(SIDES):
            rev = revisions[i] if revisions else Revision(getattr(pair, key))
            row = record[side]
            steps = row["steps"]
            require(
                3 <= len(steps) <= LIMITS["steps"]
                and steps[0]["kind"] == "test"
                and steps[0]["symbol"] == sid
                and steps[-1]["kind"] == "operation"
                and steps[-1]["symbol"] == row["target"]
                and sid != row["target"]
                and not row["target"].endswith("::<module>"),
                "Detached certificate",
            )
            for j, s in enumerate(steps):
                require(
                    s["kind"] in KINDS
                    and (s["kind"] != "test" or j == 0)
                    and (s["kind"] != "operation" or j == len(steps) - 1)
                    and (s["kind"] != "driver" or is_driver)
                    and isinstance(s["detail"], str)
                    and 0 < len(s["detail"]) <= 240,
                    "Unsupported transition",
                )
                verify(rev, s["symbol"], s)
    except DECLINE as e:
        raise ValueError("Invalid lifecycle evidence") from e


def edge(revs, sid, row):
    def link(rev, facts):
        target = facts["target"]
        dest = rev.definition(target)
        start = facts["steps"][0]["site"]
        return dict(
            path=[sid, target],
            outcome="verified lifecycle dependency",
            hops=[dict(call=start, target=site(target.partition("::")[0], dest))],
        )

    return {s: link(r, row[s]) for r, (s, _) in zip(revs, SIDES, strict=True)}
