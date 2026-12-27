"""Independent structural obligations in addition to fresh reconstruction of each path."""

import ast

from codeimpact.real_evaluate import require
from scripts.atlas_core import SIDES, body, span
from scripts.atlas_framework import CONTRACTS


def chain(old, sid):
    w = old.witnesses[sid]
    nodes = w["evidence_path"]
    require(
        w["path_revision"] == "both"
        and w["kind"] == "conservative"
        and nodes[0] == sid
        and len(nodes) > 1,
        "Unsupported replacement",
    )
    for src, e, dest in zip(nodes[:-1], w["evidence_edges"], nodes[1:], strict=True):
        edge = old.edges[e]
        require(
            edge[0] == src and edge[2] == dest and edge[3] and edge[4],
            "Missing or reversed original path",
        )


def locate(rev, s):
    owner = rev.node(s["symbol"])
    return [n for n in ast.walk(owner) if hasattr(n, "lineno") and span(n) == s["site"]]


def check_framework(rev, kind, path):
    phases = [s["phase"] for s in path]
    terminal = locate(rev, path[-1])
    if kind == "framework":
        require(
            phases
            == [
                "test",
                "setup",
                "setup",
                "setup",
                "definition",
                "constructor",
                "constructor",
                "invocation",
                "receiver",
                "allocation",
                "invocation",
                "guard",
                "operation",
            ],
            "Missing serializer prerequisite",
        )
        call = locate(rev, path[7])
        require(
            any(
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "is_valid"
                for n in call
            ),
            "Missing validation call",
        )
        require(
            any(
                isinstance(n, ast.ListComp)
                or isinstance(n, ast.Call)
                and ast.unparse(n.func) == "list"
                for n in terminal
            ),
            "Wrong field operation",
        )
        require(
            all(
                s["symbol"].rpartition(".")[0] == path[-1]["symbol"].rpartition(".")[0]
                for s in path[8:]
            ),
            "Competing serializer owner",
        )
    elif kind == "registration":
        require(
            phases[:4] == ["test", "import", "constructor", "constructor"]
            and phases[-3:] == ["invocation", "registration", "operation"],
            "Missing eager import or registration",
        )
        require(
            any(
                isinstance(n, ast.Attribute)
                and n.attr in {"before_request", "before_first_request"}
                for n in terminal
            )
            and path[-2]["symbol"] == path[-1]["symbol"],
            "Registration method mismatch",
        )
        initial = rev.node(path[-3]["symbol"])
        require(
            isinstance(initial, ast.Module)
            and any(span(n) == path[-3]["site"] for n in initial.body),
            "Invocation is deferred",
        )
    else:
        require(
            phases.count("iteration") == 1
            and phases[-2] == "guard"
            and phases.index("yield") < phases.index("iteration")
            and "constructor" in phases[: phases.index("yield")],
            "No first consumption",
        )
        leaf = rev.node(path[-1]["symbol"])
        require(
            any(
                isinstance(n, ast.keyword)
                and n.arg == "headers"
                and isinstance(n.value, ast.Dict)
                and [span(v) for v in n.value.values] == [path[-1]["site"]]
                for n in ast.walk(leaf)
            ),
            "Header argument not reached",
        )
        require(
            any(
                ast.unparse(n) == "self._last_request_dt is not None" for n in locate(rev, path[-2])
            ),
            "Wrong delay guard",
        )


def validate(ctx, sid, row, old):
    kind = row["kind"]
    if row["action"] == "add":
        require(sid not in old.order and sid not in old.veto, "Duplicate addition")
    else:
        chain(old, sid)
    for key, field in SIDES:
        rev = getattr(ctx, key)
        path = row[field]["steps"]
        origin = rev.node(sid)
        if isinstance(origin, ast.AsyncFunctionDef):
            require(
                kind == "factory"
                and row["assumptions"] == ["pytest-explicit-v1"]
                and len(origin.decorator_list) == 1
                and ast.unparse(origin.decorator_list[0]) == "pytest.mark.asyncio"
                and len(path) > 3
                and path[1]["phase"] == "activation"
                and any(
                    a["phase"] == "prerequisite"
                    and a["symbol"] == sid
                    and a["site"] == span(origin.decorator_list[0])
                    and b["phase"] == "invocation"
                    and b["symbol"] == sid
                    and b["site"] == span(origin)
                    for a, b in zip(path[2:-1], path[3:], strict=True)
                ),
                "Asynchronous driver missing or detached",
            )
        require(
            isinstance(origin, (ast.FunctionDef, ast.AsyncFunctionDef))
            and origin.name.startswith("test")
            and span(origin) == path[0]["site"],
            "Wrong or asynchronous test identity",
        )
        if kind in {"plugin", "factory"}:
            # Dedicated external verifier also reconstructs every provider and binding.
            require(row["assumptions"] == ["pytest-explicit-v1"], "Missing driver contract")
        elif kind == "isolation":
            require(
                row["action"] == "exclude"
                and not row["assumptions"]
                and path[-2]["phase"] == "bypass",
                "Unsupported exclusion",
            )
            owner = rev.node(path[-2]["symbol"])
            leaf = rev.node(row[field]["target"])
            require(
                leaf in owner.body
                and isinstance(owner, ast.FunctionDef)
                and isinstance(leaf, ast.FunctionDef)
                and not leaf.decorator_list,
                "No nested boundary",
            )
            require(
                any(
                    isinstance(s, (ast.Assign, ast.Return)) and span(s.value) == path[-1]["site"]
                    for s in body(leaf)
                ),
                "Detached bypass operation",
            )
            imports = [locate(rev, s) for s in path if s["phase"] == "import"]
            require(
                imports
                and all(
                    any(
                        isinstance(v, ast.ImportFrom) and all(a.name != owner.name for a in v.names)
                        for v in ns
                    )
                    for ns in imports
                ),
                "Competing explicit import",
            )
        elif kind == "generator" and not row["assumptions"]:
            leaf = rev.node(row[field]["target"])
            require(
                path[1]["phase"] == "iteration"
                and isinstance(body(leaf)[0].value, ast.Yield)
                and span(body(leaf)[0].value.value) == path[-1]["site"],
                "Missing first demand",
            )
        else:
            require(row["assumptions"] == [CONTRACTS[kind][0]], "Missing conditional contract")
            check_framework(rev, kind, path)
