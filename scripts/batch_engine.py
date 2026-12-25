"""Bilateral synchronous batch operations above the frozen package order."""

import ast

from codeimpact.partial_bindings import dotted
from codeimpact.real_evaluate import require
from scripts import batch_fixture, batch_loop, batch_paths, http_dispatch, package_engine
from scripts.http_dispatch import budget
from scripts.scope_companion import site

MAX_REQUESTS = 32


def order(prior, proved, excluded):
    eligible = set(proved) - excluded
    return {
        arm: prior[parent] + sorted(eligible - set(prior[parent]))
        for arm, parent in (("batch", "scope"), ("combined", "package"))
    }


def asynchronous(snapshot, sid, binding):
    """A diagnostic only. A started worker does not prove delivery."""
    path, qual = sid.split("::")
    owner, method = qual.split(".")
    tree = ast.parse(snapshot.files[path])
    helpers = {fn.name: fn for fn in tree.body if isinstance(fn, ast.FunctionDef)}
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef) or cls.name != owner:
            continue
        for fn in cls.body:
            if not isinstance(fn, ast.FunctionDef) or fn.name != method:
                continue
            for node in ast.walk(fn):
                if not isinstance(node, ast.Call) or not any(
                    dotted(a) == binding["parameter"] for a in node.args
                ):
                    continue
                helper = helpers.get(dotted(node.func))
                if helper:
                    starts = [
                        site(path, c)
                        for c in ast.walk(helper)
                        if isinstance(c, ast.Call)
                        and isinstance(c.func, ast.Attribute)
                        and c.func.attr == "start"
                    ]
                    if starts:
                        return dict(call=site(path, node), worker=site(path, helper), starts=starts)
    return None


def evidence(pair, sid, row):
    left, right = [row[side]["pipeline"]["calls"] for side in ("before", "after")]
    if [(a["caller"], a["target"]) for a in left] != [(b["caller"], b["target"]) for b in right]:
        return {}
    call = dict(target=left[0]["target"], before=left[0]["site"], after=right[0]["site"])
    hops = [
        [a["caller"], a["target"], a["site"][1:], b["site"][1:]]
        for a, b in zip(left[1:], right[1:], strict=True)
    ]
    proof = package_engine.witness(pair, sid, call, hops)
    for result in proof.values():
        result["outcome"] = "synchronous batch processing"
    return proof


def decide(pair, report, inputs):
    targets = [
        c.symbol
        for c in report.changes
        if c.status == "modified" and c.symbol.partition("::")[2].count(".") == 1
    ]
    if len(targets) != 1:
        return {}, {}
    target = targets[0]
    loop = batch_loop.prove(pair, target)
    if not loop:
        return {}, {}
    ids = sorted(
        {n.id for n in report.nodes if n.kind == "test" and n.id.partition("::")[2].count(".") == 1}
        - set(report.changed)
        - set(report.removed)
    )
    if len(ids) > MAX_REQUESTS:
        return {}, {}
    ledger, proved = {}, {}
    for sid in ids:
        row = {}
        for side, key in (("before", "base"), ("after", "head")):
            snapshot = getattr(pair, key)
            route = batch_fixture.resolve(snapshot, sid)
            if (
                not route
                or route["receiver"] != loop[side]["receiver"]
                or route["config"] != loop[side]["config"]
                or route["logger_source"] != loop[side]["logger_field"]
                or not route["boolean_options"]
            ):
                continue
            trace = batch_paths.trace(snapshot.files, sid, route, target, inputs[key])
            if trace.get("verbose_guard") and "verbose" not in loop[side]["config_fields"]:
                trace = {}
            facts = row[side] = dict(fixture=route, pipeline=trace)
            if trace:
                facts["loop"] = loop[side]
            else:
                facts["worker"] = asynchronous(snapshot, sid, route)
        if not row:
            continue
        if all(row.get(side, {}).get("pipeline") for side in ("before", "after")):
            proof = evidence(pair, sid, row)
            if proof:
                proved[sid] = proof
        if sid in proved:
            reason = "A pinned line reaches the edited loop in both revisions."
        elif any(v.get("worker") for v in row.values()):
            reason = "A worker start does not establish callback delivery or nonempty input."
        else:
            reason = "No bilateral synchronous call with a consumed input line."
        ledger[sid] = dict(**row, reach=sid in proved, reason=reason)
    return ledger, proved


def project(pair, parent, capture):
    prior = dict(scope=parent.parent.orders["combined"], package=parent.orders["combined"])
    ledger, proved = {}, {}
    if capture and parent.parent.parent.enabled:
        inputs = batch_paths.authenticate(pair, capture)
        ledger, proved = decide(pair, parent.report, inputs)
    excluded = (set(parent.parent.parent.order) - set(prior["scope"])) | {
        s for s, v in parent.parent.parent.ledger.items() if v["withheld"]
    }
    orders = order(prior, proved, excluded)
    proposals = {s: proved[s] for s in orders["combined"] if s not in prior["package"]}
    report, added = http_dispatch.changes(parent.report, proposals, {}, {})
    require(added == proposals, "Inherited package membership drift")
    return report, orders, ledger, added


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = package_engine.Experiment(metadata, signatures=signatures, cold=cold)
        self.capture = capture

    def analyze(self, pair, **opts):
        self.pair = pair
        self.parent.analyze(pair, **opts)
        self.report, self.orders, self.ledger, self.added = project(pair, self.parent, self.capture)
        return self.report

    def build_index(self, snapshot, **opts):
        index = self.parent.build_index(snapshot, **opts)
        http_dispatch.extend(index, self.added, "before" if snapshot is self.pair.base else "after")
        return index

    def validate(self):
        self.parent.validate()
        require(
            project(self.pair, self.parent, self.capture)
            == (self.report, self.orders, self.ledger, self.added),
            "Batch proof drift",
        )
        require(
            set(self.orders["combined"]) == {r.symbol for r in self.report.recommendations},
            "Selection drift",
        )
        if self.added:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
