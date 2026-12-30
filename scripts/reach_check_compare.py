"""Compare the arrivals of the checker with the listed ones."""

import ast
import functools

from scripts.reach_check_align import boundary
from scripts.reach_check_source import span

RUNNER = (0, 0, 0, 0)
# Assumptions whose details both sides word in the same way.
EXACT = ("dependency", "plugin", "collection")


class Refusal(Exception):
    """The answer of the checker when it does not accept."""


def compare(name, snapshot, side, listed):
    """Match every script with a listed arrival. Return {hunk: index} for each of them.

    A script has its own arrival and those that it would have if statements were paired in
    another way.
    """
    for item in listed["arrivals"]:
        if not exists(snapshot, item):
            raise Refusal(f"malformed: {name} has nothing at {item['symbol']} {item['span']}")
    rows, aside = [], 0
    for script in side.scripts:
        row = {}
        for event in script.events:
            for index, item in enumerate(listed["arrivals"]):
                if fits(snapshot, event, item):
                    row.setdefault(event.op.hunk, (index, event.assumptions))
        if row:
            rows.append(row)
        elif script.end == "aside":
            aside += 1
        elif script.end is not None:
            raise Refusal(script.end)
        else:
            raise Refusal(f"disagrees: {name} arrives at {shown(script.events[0])}")
    return rows, aside


def agree(found, record, sizes):
    """Both revisions arrive at the same changes, and the listed arrivals are complete.

    The order of the arrivals is the order of a search. Another search with more or fewer scripts
    can meet them in another order.
    """
    while True:
        shared = set.intersection(*({h for row in rows for h in row} for rows in found))
        kept = [[{h: i for h, i in row.items() if h in shared} for row in rows] for rows in found]
        if any(not row for rows in kept for row in rows):
            raise Refusal("disagrees: the revisions arrive at different changes")
        if kept == found:
            break
        found = kept
    for name, rows, size in zip(("base", "head"), found, sizes, strict=True):
        order, listed = [], record[name]["arrivals"]
        for row in rows:
            order.extend(i for i, _ in row.values() if i not in order)
            leans([assumptions for _, assumptions in row.values()], record["assumptions"])
        if len(order) < len(listed):
            item = next(x for i, x in enumerate(listed) if i not in order)
            place = f"{item['symbol']} {item['span']}"
            raise Refusal(f"disagrees: {name} does not arrive at {place}")
        if order != sorted(order) and size == record[name]["scripts"]:
            raise Refusal(f"malformed: the arrivals of {name} are not in the order of the scripts")


def fits(snapshot, event, item):
    """Whether a listed arrival names the place and the calls of one of ours."""
    kind, symbol, place = item["kind"], item["symbol"], tuple(item["span"])
    if not any(kind == k and symbol == s and nested(place, p) for k, s, p in event.op.forms):
        return False
    ours = event.calls
    return len(ours) == len(item["chain"]) and all(
        (caller, callee) == (a, c) and causes(snapshot, caller, site, tuple(b))
        for (caller, site, callee), (a, b, c) in zip(ours, item["chain"], strict=True)
    )


def causes(snapshot, caller, site, listed):
    """Whether a listed span names the operation of a call.

    It can be a larger or smaller part of the same statement than ours, because an operator, a
    loop or a `with` statement calls a method without a call expression of its own.
    """
    if site is None:
        return listed == RUNNER
    ours = span(site)
    if listed == ours:
        return True
    homes = statements(snapshot.sources[caller.partition("::")[0]].tree)
    return nested(listed, ours) and bool(homes.get(listed, set()) & homes.get(ours, set()))


@functools.lru_cache(maxsize=256)
def statements(tree):
    """The innermost statements of every span. A statement belongs to itself."""
    homes, stack = {}, [(tree, None)]
    while stack:
        node, home = stack.pop()
        home = id(node) if isinstance(node, (ast.stmt, ast.ExceptHandler)) else home
        if hasattr(node, "end_lineno") and home is not None:
            homes.setdefault(span(node), set()).add(home)
        stack.extend((part, home) for part in ast.iter_child_nodes(node))
    return homes


def nested(one, other):
    """Whether one span contains the other."""

    def inside(a, b):
        return b[:2] <= a[:2] and a[2:] <= b[2:]

    return inside(one, other) or inside(other, one)


def shown(event):
    kind, symbol, place = event.op.forms[0]
    return f"{kind} {symbol} {list(place)}"


def exists(snapshot, item):
    """Whether the source has an expression, a statement or a gap with this span."""
    source = snapshot.sources.get(item["symbol"].partition("::")[0])
    if source is None:
        return False
    nodes, gaps = spots(source.tree)
    place = tuple(item["span"])
    if item["kind"] in ("gap", "absent"):
        return place in gaps
    return place in nodes or (item["kind"] == "binding" and place in gaps)


@functools.lru_cache(maxsize=256)
def spots(tree):
    """The spans of all nodes and the empty spans before and behind statements."""
    nodes, gaps = set(), set()
    for node in ast.walk(tree):
        if hasattr(node, "end_lineno"):
            nodes.add(span(node))
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list):
                outer = node if hasattr(node, "end_lineno") else None
                gaps.update(boundary(stmts, i, outer) for i in range(len(stmts) + 1))
    return nodes, gaps


def leans(choices, listed):
    """At least one of these sets of assumptions has to be listed completely."""
    rows, problem = {}, None
    for kind, detail in listed:
        rows.setdefault(kind, set()).add(detail)
    for assumptions in choices:
        missing = [
            f"{kind} {detail}"
            for kind, detail in assumptions
            if kind not in rows or (kind in EXACT and not covered(detail, rows[kind]))
        ]
        if not missing:
            return
        problem = problem or missing[0]
    raise Refusal(f"disagrees: the assumption {problem} is missing")


def covered(detail, listed):
    """A distribution covers the modules in it, and a module the names in it."""
    return detail in listed or any(
        detail.startswith(f"{one}.") or one.startswith(f"{detail}.") for one in listed
    )
