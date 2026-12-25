"""Offline caller-local proofs for a guarded helper and ordered factory diagnostics."""

from codeimpact.real_evaluate import require
from scripts import (
    batch_engine,
    helper_calls,
    helper_factory,
    helper_guard,
    http_dispatch,
    package_engine,
)
from scripts.http_dispatch import budget
from scripts.scope_study import ranges

SIDES = (("before", "base"), ("after", "head"))


def proposals(proof, excluded, prior):
    return {s: proof[s] for s in sorted(proof.keys() - set(excluded) - set(prior))}


def inspect(pair, report, capture, *, cold=False):
    """Use the tree already authenticated by the batch parent for this pair."""
    targets = [
        c.symbol
        for c in report.changes
        if c.status == "modified"
        and c.symbol.partition("::")[2] != "<module>"
        and "." not in c.symbol.partition("::")[2]
    ]
    if len(targets) != 1:
        return {}, {}
    target = targets[0]
    ids = (
        {n.id for n in report.nodes if n.kind == "test" and "." not in n.id.partition("::")[2]}
        - set(report.changed)
        - set(report.removed)
    )
    if not 0 < len(ids) <= helper_calls.MAX_TESTS:
        return {}, {}
    bindings = {side: helper_calls.bindings(getattr(pair, key), target, ids) for side, key in SIDES}
    calls = {
        (a, b): (old, new) for a, k, b, old, new in ranges(report.edges).values() if k == "call"
    }
    ledger, proved = {}, {}
    prepared = {}
    for sid in sorted(bindings["before"].keys() | bindings["after"].keys()):
        row = ledger[sid] = dict(
            reach=False, reason="Missing or different public binding across revisions."
        )
        for side, _ in SIDES:
            if sid in bindings[side]:
                row[side] = bindings[side][sid]
        if not all(side in row for side, _ in SIDES):
            continue
        provider = row["before"]["target"]
        if provider != row["after"]["target"]:
            continue
        if (provider, target) not in calls:
            row["reason"] = "The exported function has no call edge to the edited helper."
            continue
        if (sid, provider) in calls:
            row["reason"] = "Existing caller evidence is outside the missing-edge slice."
            continue
        invoke = dict(target=provider)
        for side, key in SIDES:
            facts = row[side]
            invoke[side] = facts["call"]
            revision = capture["revisions"][key]["receipt"]
            tree = revision["tree"]
            if cold:
                data = helper_guard.prove(pair, target, provider, facts["args"], tree["tree"], key)
            else:
                # This map is private to a single immutable pair and target.
                # Argument values, directory enumeration and counts stay per caller.
                if (key, provider) not in prepared:
                    prepared[key, provider] = helper_guard.prepare(pair, target, provider, key)
                data = prepared[key, provider](facts["args"], tree["tree"])
            facts["commit"] = revision["commit"]["sha"]
            facts["tree"] = tree["sha"]
            if data:
                facts.update(invocation=invoke[side], **data)
            else:
                requested = next(iter(facts["args"].values()), None)
                row["reason"] = (
                    "Input directory absent from the verified tree."
                    if type(requested) is str
                    and not any(
                        e["path"] == requested and e["mode"] == "040000" for e in tree["tree"]
                    )
                    else "Unproved validation, iteration or pre-comparison setup."
                )
        if not all(row[side].get("guard") for side, _ in SIDES):
            continue
        proof = package_engine.witness(
            pair, sid, invoke, [(provider, target, *(row[side]["call"][1:] for side, _ in SIDES))]
        )
        for (side, _), sites in zip(SIDES, calls[provider, target], strict=True):
            hop = proof[side]["hops"][1]
            if hop["call"][1:] + hop["target"][1:] not in sites:
                row["reason"] = "Helper call and target spans lack matching graph evidence."
                break
            proof[side]["outcome"] = "guarded helper comparison"
        else:
            proved[sid] = proof
            row.update(
                reach=True,
                reason="Every possible first directory reaches the comparison on each side.",
            )
    return ledger, proved


def project(pair, parent, capture, *, cold=False):
    prior = parent.orders["combined"]
    orders = {arm: list(prior) for arm in ("helper", "factory", "combined")}
    scope = parent.parent.parent
    http = scope.parent
    report = parent.report
    if not http.enabled:
        return report, orders, {}, {}, {}
    factory = helper_factory.inspect(
        pair,
        {n.id for n in report.nodes if n.kind == "test"}
        - set(report.changed)
        - set(report.removed),
    )
    ledger, proof = inspect(pair, report, capture, cold=cold) if capture else ({}, {})
    excluded = (set(http.order) - set(scope.orders["combined"])) | {
        s for s, r in http.ledger.items() if r["withheld"]
    }
    added = proposals(proof, excluded, prior)
    if not added:
        return report, orders, ledger, factory, {}
    for arm in ("helper", "combined"):
        orders[arm].extend(added)
    result, applied = http_dispatch.changes(report, added, {}, {})
    require(applied == added, "Lost caller proposal")
    # The second edge is pre-existing. Keep that exact evidence and add only
    # the missing first edge. Never upgrade a sibling caller by propagation.
    old = {e.id: e for e in report.edges}
    result.edges = [old.get(e.id, e) for e in result.edges]
    return result, orders, ledger, factory, added


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = batch_engine.Experiment(
            metadata, capture=capture, signatures=signatures, cold=cold
        )
        self.capture = capture
        self.cold = cold

    def analyze(self, pair, **opts):
        self.pair = pair
        self.parent.analyze(pair, **opts)
        self.report, self.orders, self.ledger, self.factory, self.added = project(
            pair, self.parent, self.capture, cold=self.cold
        )
        return self.report

    def build_index(self, snapshot, **opts):
        index = self.parent.build_index(snapshot, **opts)
        side = "before" if snapshot is self.pair.base else "after"
        for sid, proof in self.added.items():
            step = proof[side]
            first = step | dict(path=step["path"][:2], hops=step["hops"][:1])
            http_dispatch.extend(index, {sid: {side: first}}, side)
        return index

    def validate(self):
        self.parent.validate()
        require(self.capture is self.parent.capture, "Detached Git tree")
        require(
            project(self.pair, self.parent, self.capture, cold=True)
            == (self.report, self.orders, self.ledger, self.factory, self.added),
            "Helper proof drift",
        )
        require(
            set(self.orders["combined"]) == {r.symbol for r in self.report.recommendations},
            "Membership drift",
        )
        if self.added:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
