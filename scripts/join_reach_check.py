"""Independent worksheet for the archived pair only. No inference imports."""

import ast
from datetime import datetime

from codeimpact.real_evaluate import canonical_hash, require

# The two complete file maps, independently of the producer's shape limits.
PAIRS = (
    "7d4665b6f459a114831af170ae771e3c14b971da9e38aecabaa8bb28b833f044",
    "18f00632cc31886b68258f65ad0a1d797c0bb4f8c9b9d465237521f02ace103e",
)


def call_at(tree, line, spelling):
    (result,) = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and n.lineno == line and ast.unparse(n.func) == spelling
    ]
    return result


def literals(node):
    return [v.value for v in node.elts]


def inputs(fn, line):
    """Recalculate the archived witnesses from data, using different predicates."""
    assumptions = ["ordinary-imports", "pandas-columns"]
    example = {}
    if line in (356, 404):
        if line == 356:
            assumptions.append("numpy-integers")
            columns = []
            for site in (348, 352):
                names, numbers = call_at(fn, site, "zip").args
                rows = zip(literals(names), literals(numbers.args[0]), strict=False)
                columns.append([value for _, value in rows])
            left, right = columns
        else:
            bounds = {k.arg: [n.value for n in k.value.args] for k in fn.decorator_list[0].keywords}
            a, b, overlap = 1, 1, 0
            example = dict(len_a=a, len_b=b, len_overlap=overlap)
            for name, v in example.items():
                low, high = bounds[name]
                require(low <= v <= high, "Outside strategy")
            require(overlap <= min(a, b), "Rejected overlap")
            left, right = list(range(a)), list(range(a - overlap, a - overlap + b))
        require(
            0 < len(left) <= len(right) and all(x < y for x in left for y in right),
            "Missing Cartesian branch",
        )
        guard = dict(
            shorter="left",
            query=[min(left), max(left)],
            lookup=[min(right), max(right)],
            relation="<",
        )
        facts = dict(guard=guard)
    else:
        assumptions.append("timestamp-intervals")
        if line == 79:
            left, right = [
                [
                    datetime.fromisoformat(v)
                    for v in literals(call_at(fn, i, "pd.to_datetime").args[0])
                ]
                for i in (54, 60)
            ]
            radius, previous = 60, 73
        else:
            for argument in fn.decorator_list[0].keywords:
                limits = {
                    k.arg: datetime(*(n.value for n in k.value.args))
                    for k in argument.value.keywords
                    if k.arg in ("min_value", "max_value")
                }
                start = datetime(2022, 1, 1)
                require(limits["min_value"] <= start <= limits["max_value"], "Outside dates")
                example[argument.arg] = start.isoformat(" ", "minutes")
            left, right = [start], [start]
            radius, previous = 3600, 110
        pairs = [
            [i, j]
            for i, x in enumerate(left)
            for j, y in enumerate(right)
            if abs((x - y).total_seconds()) <= radius
        ]
        require(pairs, "Earlier join lacks sortable results")
        first = call_at(fn, previous, "dance.fuzzy_join")
        facts = dict(matches=pairs, fuzzy=[first.lineno, first.end_lineno])
    if example:
        assumptions.append("generated-example")
    facts.update(rows=[len(left), len(right)], example=example)
    return assumptions, facts


def locate(tree, name):
    (node,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    return node


def check(pair, claims):
    """Reject missing, extra or edited evidence, including mismatched revisions."""
    expected = {}
    for i, side in enumerate(("base", "head")):
        files = pair[side]["files"]
        require(canonical_hash(files) == PAIRS[i], "Unaudited join environment")
        test_path, source = "test/test_ops.py", "pandance/pandance.py"
        suite, production = ast.parse(files[test_path]), ast.parse(files[source])
        bridge, target = "_cartesian_join_with_mem_check", "_estimate_mem_cost_cartesian"
        (end,) = [n for n in locate(production, target).body if n.lineno == 816]
        require(isinstance(end, ast.If if i else ast.Assign), "Wrong changed operation")
        for line in (79, 116, 356, 404):
            (fn,) = [
                n
                for n in suite.body
                if isinstance(n, ast.FunctionDef) and n.lineno <= line <= n.end_lineno
            ]
            sid = f"{test_path}::{fn.name}"
            method = "theta_join" if line < 356 else "ineq_join"
            assumptions, facts = inputs(fn, line)
            claim = expected.setdefault(sid, dict(assumptions=assumptions, inputs=facts))
            require(claim["inputs"] == facts, "Changed inputs")
            sites = (
                (sid, call_at(fn, line, "dance." + method)),
                (
                    f"{source}::{method}",
                    call_at(
                        locate(production, method),
                        485 if method == "theta_join" else 725 + 2 * i,
                        bridge,
                    ),
                ),
                (f"{source}::{bridge}", call_at(locate(production, bridge), 519 + 2 * i, target)),
                (f"{source}::{target}", end),
            )
            claim[side] = [
                dict(symbol=s, site=[n.lineno, n.col_offset, n.end_lineno, n.end_col_offset])
                for s, n in sites
            ]
    require(canonical_hash(expected) == canonical_hash(claims), "Unsupported join evidence")
