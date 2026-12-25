"""Offline-only, bilateral argument-sensitive additions and exclusions."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts import argument_bypass as bypass
from scripts import argument_literal as literal
from scripts import argument_parser as parser
from scripts import helper_engine, http_dispatch, package_engine
from scripts.argument_syntax import DECLINE, guard, site
from scripts.http_dispatch import budget

SIDES = helper_engine.SIDES
proposals = helper_engine.proposals
SLICES = ("parser", "readsql", "poyo", "combined")


def path_proof(pair, sid, row, prepared):
    before, after = (row[side] for side, _ in SIDES)
    guard(
        before["path"] == after["path"]
        and (
            before.get("mode") != after.get("mode")
            or ("condition" in before and "condition" in after)
        )
    )
    chain = before["path"]
    guard(chain[0] == sid and len(set(chain)) == len(chain) <= 8)
    proof = {}
    for side, key in SIDES:
        facts = row[side]
        modules = {s.partition("::")[0] for s in chain}
        defs = prepared.setdefault(key, {})
        for path in sorted(modules):
            if path not in defs:
                defs[path] = package_engine.functions(getattr(pair, key), {path})
        hops = []
        for (src, dst), call in zip(pairwise(chain), facts["calls"], strict=True):
            path = src.split("::")[0]
            target = dst.split("::")[0]
            guard(
                call[0] == path
                and any(
                    isinstance(n, ast.Call) and site(path, n) == call
                    for n in ast.walk(defs[path][src])
                )
            )
            hops.append(dict(call=call, target=site(target, defs[target][dst])))
        proof[side] = dict(path=chain, hops=hops, outcome="argument-dependent scan")
    return proof


def add(pair, target, ids, cold):
    special = target.endswith("::skip_blank")
    resolver = parser if special else literal
    traces = {side: resolver.trace(getattr(pair, key), target) for side, key in SIDES}
    records, proved, prepared = {}, {}, {}
    for sid in sorted((traces["before"].keys() | traces["after"].keys()) & ids):
        row = records[sid] = dict(slice="parser", reason="No matching bilateral argument path.")
        for side, _ in SIDES:
            if sid in traces[side]:
                row[side] = traces[side][sid]
        if all(side in row for side, _ in SIDES):
            if all(row[s]["reach"] for s, _ in SIDES):
                try:
                    proved[sid] = path_proof(pair, sid, row, {} if cold else prepared)
                    row["reason"] = "Both argument paths enter the edited operation."
                except DECLINE:
                    continue
            elif all(not row[s]["reach"] for s, _ in SIDES):
                row["reason"] = (
                    "Every supplied string truncates before delegation."
                    if special
                    else "The literal guard returns before the helper."
                )
    return records, proved


def independent(report, sid, kind, row):
    """Veto on an alternate path, including a path through an unchanged helper."""
    if len(report.edges) > 512:
        return False
    command = "readsql/__main__.py::command_line_file"
    changed = set(report.changed) | set(report.removed)
    active = set()
    pending = [sid]
    while pending:
        source = pending.pop()
        if source in active:
            continue
        active.add(source)
        if len(active) > 96:
            return False
        if (
            source in changed
            and not source.endswith("::<module>")
            and not (kind == "readsql" and source == command)
        ):
            return False
        for edge in report.edges:
            if edge.source != source:
                continue
            if edge.kind == "fixture":
                return False
            if edge.kind == "call":
                if kind == "poyo":
                    return False
                if edge.target == command:
                    for side, _ in SIDES:
                        if source != row[side]["siblings"][1]:
                            return False
                        for fact in getattr(edge, side):
                            loc = fact.location
                            if [loc.path, loc.line, loc.end_line] != row[side]["call"]:
                                return False
                if source == command and edge.target in {
                    "readsql/__main__.py::read_file",
                    "readsql/__main__.py::write_file",
                }:
                    # Only the specific excluded call sites are infeasible.
                    for side, _ in SIDES:
                        for fact in getattr(edge, side):
                            loc = fact.location
                            if not any(
                                loc.path == p and lo <= loc.line <= loc.end_line <= hi
                                for p, lo, hi in row[side]["avoided"]
                            ):
                                return False
                    continue
            if not edge.before or not edge.after:
                return False
            pending.append(edge.target)
    return kind == "poyo" or command in active


def negatives(pair, report, capture, kind, prior):
    info = {}
    for side, key in SIDES:
        receipt = capture["revisions"][key]["receipt"]
        info[side] = bypass.inspect(getattr(pair, key), kind, receipt, capture["review_data"][key])
        for facts in info[side].values():
            facts.update(commit=receipt["commit"]["sha"], tree=receipt["tree"]["sha"])
    records, withheld = {}, {}
    for sid in prior:
        row = records[sid] = dict(slice=kind, reason="Missing independent source or setup proof.")
        for side, _ in SIDES:
            if sid in info[side]:
                row[side] = info[side][sid]
        if not all(s in row for s, _ in SIDES):
            continue
        if not all(row[s]["bypass"] for s, _ in SIDES):
            row["reason"] = "A block marker can select the registered multiline callback."
        elif independent(report, sid, kind, row):
            row["reason"] = (
                "All files select Python and preview skips writing."
                if kind == "readsql"
                else "Both authenticated inputs lack the required block-style character."
            )
            withheld[sid] = dict(withheld=True)
        else:
            row["reason"] = "An independent dependency or call site remains open."
    return records, withheld


def project(pair, parent, capture, cold):
    report = parent.report
    prior = parent.orders["combined"]
    records, proof, removed = {}, {}, {}
    scope = parent.parent.parent.parent
    http = scope.parent
    if http.enabled:
        targets = {
            c.symbol
            for c in report.changes
            if c.status == "modified" and not c.symbol.endswith("::<module>")
        }
        ids = (
            {n.id for n in report.nodes if n.kind == "test"}
            - set(report.changed)
            - set(report.removed)
        )
        if (
            len(targets) == 1
            and "." not in next(iter(targets)).partition("::")[2]
            and not report.removed
            and len(ids) <= 64
        ):
            records, proof = add(pair, next(iter(targets)), ids, cold)
        elif capture and set(prior) <= ids and not report.removed and len(prior) <= 64:
            kind = bypass.kind(pair, targets)
            if kind:
                records, removed = negatives(pair, report, capture, kind, prior)
    excluded = (set(http.order) - set(scope.orders["combined"])) | {
        s for s, r in http.ledger.items() if r["withheld"]
    }
    added = proposals(proof, excluded, prior)
    result, applied = http_dispatch.changes(report, added, {}, removed)
    require(applied == added, "Detached argument candidate")
    orders = {}
    for name in SLICES:
        orders[name] = [
            s for s in prior if s not in removed or name not in ("combined", records[s]["slice"])
        ]
        if name in ("parser", "combined"):
            orders[name].extend(added)
    return result, orders, records, added, removed


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = helper_engine.Experiment(
            metadata, capture=capture, signatures=signatures, cold=cold
        )
        self.capture = capture
        self.cold = cold

    def analyze(self, pair, **opts):
        self.pair = pair
        self.parent.analyze(pair, **opts)
        self.report, self.orders, self.ledger, self.added, self.removed = project(
            pair, self.parent, self.capture, self.cold
        )
        return self.report

    def build_index(self, snapshot, **opts):
        index = self.parent.build_index(snapshot, **opts)
        http_dispatch.extend(index, self.added, "before" if snapshot is self.pair.base else "after")
        return index

    def validate(self):
        self.parent.validate()
        require(self.capture is self.parent.capture, "Detached capture")
        require(
            project(self.pair, self.parent, self.capture, True)
            == (self.report, self.orders, self.ledger, self.added, self.removed),
            "Argument proof drift",
        )
        require(
            set(self.orders["combined"]) == {r.symbol for r in self.report.recommendations},
            "Argument membership drift",
        )
        if self.added or self.removed:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
