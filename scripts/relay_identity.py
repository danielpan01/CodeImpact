"""Join a reviewed edit to immutable operation receipts. Never change membership."""

import ast
from collections import defaultdict

from scripts import operation_targets as alignment
from scripts.operation_record import digest
from scripts.relay_site import (
    COMPS,
    DEFS,
    SIDES,
    address,
    coordinates,
    phase,
    signature,
    token,
)
from scripts.relay_site import (
    names as bound_names,
)


def locations(tree, wanted):
    """Index only requested locations, including gaps inside compound bodies."""
    bindings = bound_names(tree)
    found = defaultdict(list)
    todo = [(tree, [], [], "module initialization")]
    while todo:
        node, route, scope, active = todo.pop()
        if isinstance(node, (ast.expr, ast.stmt, ast.ExceptHandler, ast.pattern)):
            if (where := coordinates(node)) in wanted:
                found[where].append((node, route, scope, active))
        for key, value in ast.iter_fields(node):
            many = isinstance(value, list)
            if many and value and isinstance(value[0], ast.stmt):
                for i in range(len(value) + 1):
                    gap = alignment.point(value, i, node)
                    if gap in wanted:
                        names = (
                            scope + [node.name]
                            if isinstance(node, DEFS) and key == "body"
                            else scope
                        )
                        found[gap].append(
                            (None, route + [[key, i]], names, phase(node, key, i, active, bindings))
                        )
            for i, child in enumerate(value if many else [value]):
                if not isinstance(child, ast.AST):
                    continue
                names = scope
                if key == "body" and isinstance(node, DEFS):
                    names = scope + [node.name]
                if key == "body" and isinstance(node, ast.Lambda):
                    names = scope + ["<lambda>"]
                if isinstance(node, COMPS):
                    names = scope + ["<" + type(node).__name__ + ">"]
                if (
                    isinstance(node, ast.comprehension)
                    and key == "iter"
                    and route[-1] == ["generators", 0]
                ):
                    names = scope[:-1]
                slot = i if many else None
                todo.append(
                    (child, route + [[key, slot]], names, phase(node, key, slot, active, bindings))
                )
    return found


def marks(side):
    for table in (
        side.nodes,
        side.after,
        side.gaps,
        side.defaults,
        *side.bindings.values(),
        *side.absent.values(),
    ):
        yield from table.values()


def paired(sides):
    tables = []
    for side in sides:
        index = defaultdict(set)
        for m in marks(side):
            index[m.hunk].add((m.kind, m.symbol, m.span))
        tables.append(index)
    left, right = tables
    return sorted(
        (next(iter(left[k])), next(iter(right[k])))
        for k in left.keys() & right.keys()
        if len(left[k]) == len(right[k]) == 1
    )


class Catalog:
    """One pair of revisions. Hunk numbers never leave the local aligner."""

    def __init__(self, base, head, *, test_files=(), direct=()):
        self.files = base, head
        self.revisions = tuple(map(digest, self.files))
        self.tests = set(test_files)
        self.direct = set(direct)
        self.pairs = paired(alignment.align(base, head))
        self.by_address = defaultdict(list)
        self.index = {}
        self.wanted = defaultdict(set)
        for p in self.pairs:
            for i, a in enumerate(p):
                self.by_address[i, a].append(p)
                self.wanted[i, a[1].partition("::")[0]].add(a[2])

    def identify(self, i, location, test):
        kind, owner, where = location
        path = owner.partition("::")[0]
        text = self.files[i][path]
        if (i, path) not in self.index:
            self.index[i, path] = locations(ast.parse(text), self.wanted[i, path])
        hits = self.index[i, path][where]
        if len(hits) != 1:
            return None
        node, route, scope, active = hits[0]
        return dict(
            revision=self.revisions[i],
            file=path,
            owner=owner,
            kind=kind,
            span=list(where),
            scope=scope,
            phase=active,
            route=route,
            role="direct test"
            if owner in self.direct
            else "test module"
            if path in self.tests or path == test.partition("::")[0]
            else "production",
            node=type(node).__name__ if node else "Boundary",
            syntax=signature(node) if node else digest(route),
            expression=ast.get_source_segment(text, node) if node else "",
        )

    def describe(self, record, target=None):
        """A target is a pair of full addresses chosen separately from the proof."""
        out = dict(
            version="relay-identity-v1",
            proof=digest(record),
            target=token(target, self.revisions),
            finding="insufficient",
            arrivals=[],
        )
        if not record or record.get("claim") != "reach":
            return out
        by_side = []
        for i, name in enumerate(SIDES):
            index = defaultdict(list)
            if record[name]["source"] != self.revisions[i]:
                return out
            for a in record[name]["arrivals"]:
                options = self.by_address[i, address(a)]
                if len(options) != 1:
                    out["finding"] = "ambiguous"
                    return out
                index[options[0]].append(a["chain"])
            by_side.append(index)
        if by_side[0].keys() != by_side[1].keys() or (target and target not in self.pairs):
            out["finding"] = "ambiguous"
            return out
        for pair in sorted(by_side[0]):
            sites = [self.identify(i, a, record["test"]) for i, a in enumerate(pair)]
            if not all(sites):
                out["finding"] = "ambiguous"
                return out
            relation = "unassigned"
            if target:
                if pair == target:
                    relation = "exact"
                elif all(
                    a[1] == b[1] and a[1].partition("::")[2] != "<module>"
                    for a, b in zip(pair, target, strict=True)
                ):
                    relation = "related"
                else:
                    relation = "different"
            out["arrivals"].append(
                dict(
                    key=token(pair, self.revisions),
                    relation=relation,
                    base=sites[0],
                    head=sites[1],
                    chains=[idx[pair] for idx in by_side],
                )
            )
        if target and out["arrivals"]:
            kinds = {a["relation"] for a in out["arrivals"]}
            out["finding"] = (
                "exact"
                if kinds == {"exact"}
                else ("related" if kinds & {"related", "exact"} else "different")
            )
        return out
