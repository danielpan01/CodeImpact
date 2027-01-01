"""Check Relay attribution from original text and the independent reach interpreter.

No imports from the catalog or its aligner. The inherited verifier permits
some nested spans. Here the step must also be an exact independent event.
"""

import ast
import sys
import time

from scripts import reach_check as rc
from scripts.operation_record import digest
from scripts.reach_check_align import boundary
from scripts.reach_check_source import span
from scripts.relay_site import COMPS, DEFS, SIDES, address, signature, token
from scripts.scope_study import serialize


def dispatch(tree, owner, index, in_class):
    """Resolve only supported decorator spellings from top-level imports."""
    imports = {}
    for stmt in tree.body:
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            for a in stmt.names:
                root = stmt.module + "." if isinstance(stmt, ast.ImportFrom) and stmt.module else ""
                imports[a.asname or a.name] = root + a.name
    tags = set()
    for d in owner.decorator_list:
        x = d.func if isinstance(d, ast.Call) else d
        label = ast.unparse(x)
        root, sep, last = label.partition(".")
        if any(
            isinstance(s, ast.arg)
            and s.arg == root
            or isinstance(s, DEFS)
            and s.name == root
            or isinstance(s, ast.Name)
            and s.id == root
            and not isinstance(s.ctx, ast.Load)
            for s in ast.walk(tree)
        ):
            if root == owner.name and last in ("getter", "setter", "deleter"):
                tags.add("property")
            continue
        tags.add(imports.get(root, root) + sep + last)
    if tags.intersection({"pytest.fixture", "pytest.yield_fixture"}):
        for stmt in owner.body[:index]:
            if isinstance(getattr(stmt, "value", None), ast.Yield):
                return "fixture teardown"
        return "fixture setup"
    if in_class:
        if tags.intersection({"property", "functools.cached_property"}):
            return "property"
        if owner.name in {"__new__", "__init__"}:
            return "constructor"
        if owner.name in {"__delete__", "__get__", "__set__"}:
            return "descriptor"
    return "invocation"


def validate_site(files, s, test, test_files, direct, revision):
    path, _, symbol = s["owner"].partition("::")
    text = files[path]
    tree = node = ast.parse(text)
    scope = []
    active = "module initialization"
    route = s["route"]
    if not route or len(route) > 256:
        return False
    for n, (key, index) in enumerate(route):
        if key not in node._fields:
            return False
        if key == "body" and isinstance(node, DEFS):
            active = (
                "class construction"
                if isinstance(node, ast.ClassDef)
                else dispatch(tree, node, index, active == "class construction")
            )
        elif key == "body" and isinstance(node, ast.Lambda):
            active = "invocation"
        elif key == "decorator_list":
            active = "decorator"
        elif key == "finalbody":
            active = "cleanup"
        elif isinstance(node, ast.ExceptHandler):
            active = "exception"
        if isinstance(node, DEFS) and key == "body":
            scope.append(node.name)
        elif isinstance(node, ast.Lambda) and key == "body":
            scope.append("<lambda>")
        elif isinstance(node, COMPS) and route[n : n + 2] != [["generators", 0], ["iter", None]]:
            scope.append("<" + type(node).__name__ + ">")
        field = getattr(node, key)
        if isinstance(field, list):
            if type(index) is not int or not 0 <= index <= len(field):
                return False
            if n + 1 == len(route) and s["kind"] in ("gap", "absent"):
                if not field or not isinstance(field[0], ast.stmt):
                    return False
                where = boundary(field, index, node)
                kind, code, syntax = "Boundary", "", digest(route)
                break
            node = field[index]
        elif index is None:
            node = field
        else:
            return False
    else:
        where = span(node)
        kind, code, syntax = (
            type(node).__name__,
            ast.get_source_segment(text, node),
            signature(node),
        )
    # The older grammar leaves anonymous comprehensions out of the lexical owner.
    if symbol != (".".join(k for k in scope if not k.startswith("<")) or "<module>"):
        return False
    role = "production"
    if path in test_files or path == test.partition("::")[0]:
        role = "test module"
    if s["owner"] in direct:
        role = "direct test"
    expected = dict(
        revision=revision,
        scope=scope,
        route=route,
        file=path,
        owner=s["owner"],
        phase=active,
        role=role,
        span=list(where),
        node=kind,
        expression=code,
        syntax=syntax,
        kind=s["kind"],
    )
    return serialize(expected) == serialize(s)


def matches(op, loc, snapshot):
    if loc in op.forms:
        return True
    kind, owner, where = loc
    if kind != "binding":
        return False
    # One grammar names an assignment and the other names its value. Require a
    # single-name target and that very RHS, never an arbitrary nested expression.
    source = snapshot.sources[owner.partition("::")[0]]
    return any(
        isinstance(n, ast.Assign)
        and span(n) == where
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and ("binding", owner, span(n.value)) in op.forms
        for n in ast.walk(source.tree)
    )


def links(alignment, pair):
    groups = []
    for i, loc in enumerate(pair):
        groups.append(
            {op.hunk for op in alignment.created[i] if matches(op, loc, alignment.revisions[i])}
        )
    return groups[0] & groups[1]


def witnessed(alignment, record, sites, deadline):
    """Every non-excepted script must support a listed event with the same call sites."""
    for i, _name in enumerate(SIDES):
        snapshot = alignment.revisions[i]
        review = rc.explore(
            snapshot,
            alignment.sides[i],
            record["test"],
            record["row"],
            deadline,
            rc.Mode(True, False, set()),
        )
        needed = set()
        for pair, chains in sites:
            for chain in chains[i]:
                needed.add((pair[i], digest(chain)))
        found = set()
        for script in review.scripts:
            if script.end == "aside":
                continue
            possible = set()
            for event in script.events:
                chain = [[a, list(span(n)) if n else [0, 0, 0, 0], b] for a, n, b in event.calls]
                for pair, _ in sites:
                    item = (pair[i], digest(chain))
                    if item in needed and matches(event.op, pair[i], snapshot):
                        possible.add(item)
            if not possible:
                return False
            found.update(possible)
        if needed != found:
            return False
    return True


def verify(base, head, record, target, answer, *, test_files=(), direct=()):
    previous = sys.getrecursionlimit()
    try:
        if not record or record["claim"] != "reach" or not answer["arrivals"]:
            return False
        if rc.check(base, head, record) is not None:
            return False
        sys.setrecursionlimit(max(previous, rc.FRAMES))
        revisions = record["base"]["source"], record["head"]["source"]
        args = rc.frozen(base), rc.frozen(head)
        alignments = [rc.aligned(*args, late) for late in (False, True)]
        if target and any(len(links(a, target)) != 1 for a in alignments):
            return False
        sites = []
        relations = set()
        for row in answer["arrivals"]:
            if set(row) != {"base", "head", "chains", "key", "relation"}:
                return False
            pair = tuple((row[k]["kind"], row[k]["owner"], tuple(row[k]["span"])) for k in SIDES)
            if row["key"] != token(pair, revisions) or any(
                len(links(a, pair)) != 1 for a in alignments
            ):
                return False
            for i, files in enumerate((base, head)):
                name = SIDES[i]
                if not validate_site(
                    files, row[name], record["test"], test_files, direct, record[name]["source"]
                ):
                    return False
                paths = [e["chain"] for e in record[name]["arrivals"] if address(e) == pair[i]]
                if not paths or serialize(paths) != serialize(row["chains"][i]):
                    return False
            relation = "unassigned"
            if target:
                relation = "different"
                if all(
                    x[1] == target[i][1] and not x[1].endswith("::<module>")
                    for i, x in enumerate(pair)
                ):
                    relation = "related"
                if target == pair:
                    relation = "exact"
            if row["relation"] != relation:
                return False
            relations.add(relation)
            sites.append((pair, row["chains"]))
        for i, name in enumerate(SIDES):
            if sorted(p[i] for p, _ in sites) != sorted(
                {address(e) for e in record[name]["arrivals"]}
            ):
                return False
        if [p for p, _ in sites] != sorted(p for p, _ in sites):
            return False
        result = (
            "insufficient"
            if not target
            else (
                "different"
                if relations == {"different"}
                else "exact"
                if relations == {"exact"}
                else "related"
            )
        )
        expected = dict(
            version="relay-identity-v1",
            proof=digest(record),
            target=token(target, revisions),
            finding=result,
            arrivals=answer["arrivals"],
        )
        if serialize(answer) != serialize(expected):
            return False
        return witnessed(alignments[0], record, sites, time.monotonic() + rc.LIMITS["seconds"])
    except (
        ArithmeticError,
        AttributeError,
        LookupError,
        TypeError,
        ValueError,
        rc.Refusal,
        rc.Unreadable,
        RecursionError,
        SyntaxError,
    ):
        return False
    finally:
        sys.setrecursionlimit(previous)
