"""Reconstruct an inherited hold from source and demand two complete checked avoidances.

The original lifecycle decision procedure is not imported here. This verifier
derives the stop from the graph, declaration pairs and syntax of the first
ordered edit. It also aligns the edits using the avoidance checker's ASTs.
"""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import analyze
from codeimpact.discovery import is_test_file
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import avoid_check_diff, cross_file_check, operation_targets
from scripts import protection_check as guard

SIDES = ("base", "head")


def protection(levels, test):
    require(levels.keys() == set(guard.STUDIES), "Incomplete historical chain")
    found = []
    for key, level in levels.items():
        require(level.keys() <= guard.LEVEL, "Unexpected protection")
        require(test not in level.get("vetoes", ()), "Earlier veto")
        for _, symbol in level.get("prior_exclusions", ()):
            require(symbol != test, "Earlier exclusion")
        for slot in ("decisions", "lifecycle"):
            rows = level.get(slot, {})
            if test in rows:
                # The older 426 histories carried the lifecycle rows in
                # safe-runner. Neither container grants permission to replace
                # a separate safe-runner decision.
                require(
                    slot == "lifecycle" and key in {"safe-runner", "lifecycle"},
                    "Independent decision",
                )
                item = rows[test]
                require(
                    item.keys() == {"action", "kind", "reason"}
                    and item["action"] == "retain"
                    and item["kind"] == "dependencies",
                    "Positive evidence or unrelated hold",
                )
                found.append(item["reason"])
    (reason,) = found
    return reason


def after_docstring(fn):
    return fn.body[1:] if ast.get_docstring(fn, clean=False) is not None else fn.body


def unmatched(first, second):
    a, b = after_docstring(first), after_docstring(second)
    require(
        type(first) is type(second)
        and ast.dump(first.args) == ast.dump(second.args)
        and len(a) == len(b),
        "Different signature or count",
    )
    edits = [(x, y) for x, y in zip(a, b, strict=True) if ast.dump(x) != ast.dump(y)]
    require(edits, "No body edit")
    allowed = (ast.Expr, ast.Return, ast.Assign, ast.Raise)
    if len(edits) == 1:
        # Do not extend the ambiguous annotation-only case.
        require(
            any(not isinstance(n, (*allowed, ast.AnnAssign)) for n in edits[0]),
            "Earlier substitution need not have failed",
        )


def definition(trees, symbol):
    path, qual = symbol.split("::")
    node = trees[path]
    for key in qual.split("."):
        (node,) = [
            x
            for x in node.body
            if type(x) in (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef) and x.name == key
        ]
    require(type(node) in (ast.FunctionDef, ast.AsyncFunctionDef), "No function")
    return node


def within(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def overlapping(first, other):
    if first == other:
        return True
    return max(first[:2], other[:2]) < min(first[2:], other[2:])


def follows(fn, offset, alternate):
    """A gap can follow an insertion charged to the preceding sibling."""
    if offset[:2] != offset[2:]:
        return False
    for node in ast.walk(fn):
        for _, block in ast.iter_fields(node):
            if not isinstance(block, list):
                continue
            for index, stmt in enumerate(block):
                if (
                    not index
                    or not isinstance(stmt, ast.stmt)
                    or not isinstance(block[index - 1], ast.stmt)
                ):
                    continue
                if offset[:2] == (stmt.lineno, stmt.col_offset):
                    previous = tuple(within(block[index - 1]))
                    return previous[:2] == alternate[:2] < alternate[2:] <= previous[2:]
    return False


def coordinates(trees, test, targets, aligned, independent):
    """Require every production target to have a witness in both alignments."""
    marked = set()
    for group in (aligned.gaps, aligned.after, aligned.nodes):
        for entry in group.values():
            if isinstance(entry, operation_targets.Mark) and entry.kind in {"gap", "operation"}:
                marked.add((entry.symbol, entry.kind, entry.span))
    alternate = []
    for table in (
        independent.before,
        independent.after,
        independent.ended,
        independent.gaps,
        independent.ends,
    ):
        for mark in table.values():
            if isinstance(mark, avoid_check_diff.Mark):
                alternate.append((mark.symbol, mark.span))
    definitions = {}
    for name in targets:
        place = within(definition(trees, name))
        definitions[name] = place
        witnesses = [
            (owner, kind, span)
            for owner, kind, span in marked
            if owner == name or owner.startswith(name + ".")
        ]
        require(witnesses, "Missing operation in original scope")
        for owner, kind, span in witnesses:
            require(
                place[:2] <= list(span[:2]) <= list(span[2:]) <= place[2:],
                "Operation outside changed definition",
            )
            require(
                any(
                    owner == second
                    and (
                        overlapping(span, location)
                        or (kind == "gap" and follows(definition(trees, name), span, location))
                    )
                    for second, location in alternate
                ),
                "Different operation in checker",
            )
    return dict(
        test=within(definition(trees, test)),
        definitions=definitions,
        operations=[[n, k, list(x)] for n, k, x in sorted(marked)],
    )


def historical(sources, test, reason, trees):
    request = AnalysisRequest(**{k: dict(files=v) for k, v in sources.items()})
    result = analyze(request)
    (caller,) = [r for r in result.recommendations if r.symbol == test]
    require(
        not result.removed
        and test not in result.changed
        and caller.path_revision == "both"
        and caller.reason == "Conservative module/import dependency",
        "No unchanged bilateral module fallback",
    )
    modified = {
        row.symbol
        for row in result.changes
        if row.status == "modified" and not is_test_file(row.path)
    }
    require(0 < len(modified) <= 16, "Earlier change ceiling")
    targets = sorted(n.id for n in result.nodes if n.id in modified and n.kind == "function")
    exhausted = len(targets) > 4
    if exhausted:
        require(reason == "Target limit reached.", "Wrong limit")
    else:
        require(reason == "Unmatched executable change", "Unrelated lifecycle reason")
        path = test.partition("::")[0]
        body = sources["head"][path]
        require(
            "fixture" in body
            or "setUp" in body
            or any(p.endswith("conftest.py") for p in sources["head"]),
            "No lifecycle attempt",
        )
        unmatched(*(definition(trees[s], targets[0]) for s in SIDES))
    collision = avoid_check_diff.align(*(avoid_check_diff.parse(sources[s]) for s in SIDES))
    primary = operation_targets.align(sources["base"], sources["head"])
    return dict(
        targets=targets,
        first=None if exhausted else targets[0],
        reason=reason,
        path=caller.evidence_path,
        edges=caller.evidence_edges,
        **{
            s: coordinates(trees[s], test, targets, a, b)
            for s, a, b in zip(SIDES, primary, collision, strict=True)
        },
    )


def validate(sources, capture, claims, isolation, test, runner):
    records = guard.proofs(sources, test, claims)
    require(records[0] == records[1], "Proof disagreement")
    inventories = {s: guard.inventory(sources[s], capture[s], s) for s in SIDES}
    trees = {s: guard.parse(sources[s]) for s in SIDES}
    path, qual = test.split("::")
    guard.stops(sources, trees, capture, path, records, runner)
    settings = [guard.read(capture[s]["texts"], *inventories[s]) for s in SIDES]
    require(
        not any(guard.differs(settings, k) for k in settings[0].facts | settings[1].facts),
        "Runner change",
    )
    for side, config in zip(SIDES, settings, strict=True):
        require(
            not any(
                PurePosixPath(r["path"]).name == "tox.ini" for r in capture[side]["tree"]["tree"]
            ),
            "Separate tox environment",
        )
        guard.collected(trees[side][path], path, qual.split("."), config)
        loaded = records[0][side]["loaded"]
        guard.hidden(trees[side], path, loaded)
        for other in sources[side]:
            entry = PurePosixPath(other)
            if entry.name == "conftest.py" or (
                entry.name == "__init__.py" and entry.parent in PurePosixPath(path).parents
            ):
                require(other in loaded, "Unverified startup")
        guard.outside(records, config.names)
    guard.again(sources, records)
    require(
        isolation["role"] == "protected"
        and isolation["isolated"] is True
        and isolation["restored"] is isolation["withdrawn"] is False
        and isolation["crash"] == "",
        "Missing isolation",
    )
    answers = isolation["answers"]
    require(
        answers.keys() == {"sealed", "extended"} and answers["sealed"] == answers["extended"],
        "Different isolation records",
    )
    isolated = answers["sealed"]
    require(
        isolated["proof"] == canonical_hash(records[0])
        and isolated["open"] == []
        and isolated["check"] == "confirmed"
        and isolated["claim"] == "avoid"
        and isolated["isolated"] is True,
        "Unconfirmed isolation",
    )
    answer = cross_file_check.check(
        sources["base"], sources["head"], capture, records[0], isolated["record"]
    )
    require(answer is None, "Cross-file disagreement")
    return trees


def verify(base, head, inputs, test, levels, claims, isolation, record):
    require(
        test in inputs["parent"]
        and test in inputs["protected"]
        and test not in inputs["direct"]
        and inputs["evidence"][test] == "conservative",
        "Unprotected or precise test",
    )
    reason = protection(levels, test)
    sources = dict(base=base, head=head)
    capture = inputs["settings"]
    trees = validate(sources, capture, claims, isolation, test, record["runner"])
    expected = dict(
        version="proof-obligations-v1",
        test=test,
        source=canonical_hash([base, head, capture]),
        protections=canonical_hash(levels),
        proof=canonical_hash(claims["sealed"]["record"]),
        isolation=canonical_hash(isolation),
        origin=historical(sources, test, reason, trees),
        runner=record["runner"],
    )
    require(
        record == expected and canonical_hash(record) == canonical_hash(expected),
        "Source reconstruction mismatch",
    )
    return canonical_hash(expected)
