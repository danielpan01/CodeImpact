"""Cross-check added paths against raw AST sites and the independent frozen graph."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts import policy_transfer, transfer_exits
from scripts.evaluate_fixture_instances import capture
from scripts.postponed_imports import span

SLICES = {"a": "a", "b": "b", "c-record": "c", "c-withhold": "c", "successor": "abc"}
ENGINES = tuple(SLICES)


def site(tree, cls, extent, predicate=lambda node: True):
    nodes = [n for n in ast.walk(tree) if isinstance(n, cls) and span(n) == extent and predicate(n)]
    require(len(nodes) == 1, "Ambiguous or invalid operation range")
    return nodes[0]


def definition(tree, sid):
    for name in sid.split("::")[1].split("."):
        choices = [
            n
            for n in tree.body
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and n.name == name
        ]
        require(len(choices) == 1, "Unresolved lexical path")
        tree = choices[0]
    return tree


def operations(snapshot, sid, row):
    """Look up expressions, including the old single-line invocation and unpack."""
    client = ast.parse(snapshot.files[row["client"]])
    source = definition(client, row.get("source_id", sid))
    provider = ast.parse(snapshot.files[row["provider"]])
    target = definition(provider, row["path"][-1])
    wrapper = definition(provider, row["path"][-2])
    require(
        span(target) == row["target"] and span(wrapper) == row["definition"],
        "Definition range drift",
    )
    ops = row["operations"]
    if row["outcome"] == "setup":
        site(source, ast.Call, row["call"], lambda n: isinstance(n.func, ast.Name))
        site(wrapper, ast.Call, row["forward"], lambda n: ast.unparse(n.func) == "super().__init__")
        name = "normalize" if row["modern"] else "assign"
        require(list(ops) == [name], "Missing setup operation")
        expr = site(target, ast.AnnAssign, ops[name])
        require(
            ast.unparse(expr.target) == "self." + row["field"]
            and isinstance(expr.value, ast.SetComp if row["modern"] else ast.Name),
            "Unverified option write",
        )
        return
    site(
        source,
        ast.Await,
        row["call"],
        lambda n: (
            isinstance(n.value, ast.Call)
            and ast.unparse(n.value.func).split(".")[-1] == row["job"].split(".")[-1]
        ),
    )
    if "outer" in row:
        site(definition(client, sid), ast.Await, row["outer"])
    if row["outcome"] == "success":
        site(definition(client, row["job"]), ast.Return, row["success"])
        require(not ops, "Success reached policy")
        return
    site(definition(client, row["job"]), ast.Raise, row["failure"])
    site(target, ast.Await, row["attempt"])
    expected = {"invoke": (ast.Call, "retry_policy(info)")}
    if row["outcome"] not in ("arity", "raises"):
        if row["modern"]:
            expected["inspect"] = ast.Call, "inspect.isawaitable(retry_policy_rt)"
            if row["outcome"] != "tuple":
                expected["await"] = ast.Await, "await retry_policy_rt"
        expected["unpack"] = ast.Assign, "(abandon, delay)"
        if row["pair"] and not row["pair"][0] and "hook_definition" in row:
            expected["hook"] = ast.Call, "before_retry(info)"
    require(
        list(ops) == list(expected) and row["unpacked"] is (row["pair"] is not None),
        "Unreached policy operation",
    )
    for key, (cls, expr) in expected.items():
        site(
            target,
            cls,
            ops[key],
            lambda n, key=key, expr=expr: (
                ast.unparse(n.targets[0] if key == "unpack" else n) == expr
            ),
        )


def verify(pair, prior, current, engine):
    transfer_exits.validate(pair, prior, current, engine.exits)
    old = {e.id: e for e in prior.edges}
    new = {e.id: e for e in current.edges}
    ignored = {"stats", "recommendations", "edges", "impacted"}
    require(
        prior.model_dump(exclude=ignored) == current.model_dump(exclude=ignored)
        and all(new.get(k) == v for k, v in old.items()),
        "Graph drift",
    )
    previous = {r.symbol: r for r in prior.recommendations}
    retained = {r.symbol: r for r in current.recommendations}
    proof, bypasses = engine.proof, engine.bypasses
    additions = {k: new[k] for k in new.keys() - old.keys()}
    require(
        {s for s, r in retained.items() if previous.get(s) != r} == proof.keys()
        and proof.keys().isdisjoint(bypasses)
        and retained.keys() - previous.keys() == engine.setup.keys(),
        "Unverified recommendation",
    )
    expected = set()
    for sid, record in (proof | bypasses).items():
        for side, snapshot in (("before", pair.base), ("after", pair.head)):
            row = record[side]
            operations(snapshot, sid, row)
            require(all(getattr(old[k], side) for k in record["verified_edges"]), "Binding drift")
            if sid in bypasses:
                require(not row["operations"], "False bypass")
                continue
            rec = retained[sid]
            path = [sid, *row["path"]]
            fan = {e.source for e in current.edges if e.target == path[-1]}
            require(
                rec.evidence_path == path
                and rec.path_revision == "both"
                and rec.score == 90 - 10 * (len(path) - 1) + min(10, len(fan))
                and rec.reason == "Resolved call path"
                and path[-1] in current.changed,
                "Path or score drift",
            )
            for (src, dst), eid in zip(pairwise(path), rec.evidence_edges, strict=True):
                edge = new[eid]
                require(
                    (edge.source, edge.target, edge.kind, edge.revision)
                    == (src, dst, "call", "both"),
                    "Edge direction or revision",
                )
                if eid in old:
                    require(eid in record["verified_edges"], "Unproved inherited edge")
                    continue
                expected.add(eid)
                (item,) = getattr(edge, side)
                loc, end = item.location, item.target_location
                last = dst == path[-1]
                require(
                    loc.path == src.split("::")[0]
                    and end.path == dst.split("::")[0]
                    and [loc.line, loc.end_line] == row["forward" if last else "call"]
                    and [end.line, end.end_line] == row["target" if last else "definition"],
                    "Misplaced call evidence",
                )
    require(expected == additions.keys(), "Unproved additional edges")


def candidate(name, pair, opts, metadata, prior):
    engine = policy_transfer.Experiment(metadata, slices=SLICES[name], withhold=name != "c-record")
    report, row = capture(engine, pair, opts)
    verify(pair, prior, report, engine)
    return engine, report, row
