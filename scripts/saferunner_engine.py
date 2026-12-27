"""Source-only offline overlay. No study or label dependency."""

from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    http_dispatch,
    lifecycle_evidence,
    lifecycle_flow,
    safeconfig_policy,
    safeperf_engine,
    safeproof_flow,
    saferunner_setup,
)
from scripts import (
    lifecycle_engine as prior,
)
from scripts.argument_syntax import DECLINE
from scripts.lifecycle_ir import Revision

BARRIER = "Unverified test runner configuration"
GENERIC = {"fixtures", "closures", "setup", "receiver", "dependencies"}


@dataclass
class Plan:
    report: object
    ledger: dict
    orders: dict
    added: dict
    withdrawn: dict
    policies: dict


def after_config(pair, sid, targets, setup, revs):
    attempts = {}
    for target in targets:
        row = safeproof_flow.prove(pair, sid, target, revisions=revs)
        if row["action"] == "add":
            # The configuration ablation cannot issue a v1 statement-only
            # claim. Require both engines to agree before counting it there.
            legacy = lifecycle_flow.prove(pair, sid, target, revisions=revs)
            return dict(row, configuration_only=legacy["action"] == "add", attempts=attempts)
        attempts[target] = row["reason"]
    if setup:
        row = saferunner_setup.prove(pair, sid, setup, revisions=revs)
        if row["action"] == "add":
            return dict(row, configuration_only=False, attempts=attempts)
        attempts[setup] = row["reason"]
    return dict(
        prior.note("dependencies", next(iter(attempts.values()), "No bounded target")),
        attempts=attempts,
    )


def project(pair, parent, revisions, *, independent=False):
    ledger, added, withdrawn, policies = {}, {}, {}, {}
    fresh, isolated = [], []
    runner = {
        s for s, r in parent.ledger.items() if r["action"] == "retain" and r["reason"] == BARRIER
    }
    generic = {s for s in parent.added if parent.ledger[s]["kind"] in GENERIC}
    report = parent.report
    previous = parent.orders["combined"]
    if runner or generic:
        functions = {n.id for n in report.nodes if n.kind == "function"}
        targets = sorted(
            c.symbol
            for c in report.changes
            if c.status == "modified" and c.symbol in functions and not is_test_file(c.path)
        )
        setups = {
            c.symbol
            for c in report.changes
            if c.status == "modified" and c.symbol in functions and c.symbol.endswith(".setUp")
        }
        require(not runner or 1 <= len(targets) <= 4, "Lifecycle target boundary drift")
        try:
            revs = None if independent else [Revision(pair.base), Revision(pair.head)]
        except DECLINE:
            revs = None
        for sid in sorted(runner | generic):
            existing = sid in generic
            if existing:
                inherited = parent.ledger[sid]
                target = inherited["after"]["target"]
                row = safeproof_flow.prove(pair, sid, target, revisions=revs)
                if row["action"] != "add":
                    withdrawn[sid] = dict(original=inherited, reason=row["reason"])
                    for other in targets:
                        if other == target:
                            continue
                        replacement = safeproof_flow.prove(pair, sid, other, revisions=revs)
                        if replacement["action"] == "add":
                            row = replacement
                            break
            else:
                path = sid.partition("::")[0]
                if path not in policies or independent:
                    policy = safeconfig_policy.check(pair, parent.extra, sid, revisions=revisions)
                    require(
                        policies.setdefault(path, policy) == policy, "Inconsistent path eligibility"
                    )
                if not policies[path]["allowed"]:
                    ledger[sid] = prior.note("configuration", policies[path]["reason"])
                    continue
                setup = sid.rpartition(".")[0] + ".setUp"
                row = after_config(pair, sid, targets, setup if setup in setups else None, revs)
            if row["action"] == "add":
                if existing:
                    row["action"] = inherited["action"]
                elif sid in previous:
                    row["action"] = "upgrade"
                else:
                    fresh.append(sid)
                    if row["configuration_only"]:
                        isolated.append(sid)
                sides = revs or [Revision(pair.base), Revision(pair.head)]
                prior.validate_steps(pair, report, sid, row, revisions=sides)
                added[sid] = lifecycle_evidence.edge(sides, sid, row)
                if existing and sid not in withdrawn:
                    require(parent.added[sid] == added[sid], "Changed inherited edge")
            ledger[sid] = row

    # Rebuild from the underlying report to restore any conservative original
    # on a failed upgrade. A failed new addition has no inherited witness.
    if withdrawn:
        inherited = {s: v for s, v in parent.added.items() if s not in withdrawn}
        report, ok = http_dispatch.changes(parent.parent.report, inherited, {}, parent.removed)
        require(ok == inherited, "Detached inherited path")
    new = {s: value for s, value in added.items() if s not in generic or s in withdrawn}
    report, ok = http_dispatch.changes(report, new, {}, {})
    require(ok == new, "Detached runner proof")
    safe = [
        s
        for s in previous
        if s not in withdrawn or s in added or parent.ledger[s]["action"] == "upgrade"
    ]
    orders = dict(safety=safe, configuration=safe + isolated, combined=safe + fresh)
    require(
        set(orders["combined"]) == {r.symbol for r in report.recommendations}, "Selection drift"
    )
    return Plan(report, ledger, orders, added, withdrawn, policies)


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = safeperf_engine.Experiment(
            metadata, capture=capture, signatures=signatures, cold=cold
        )
        self.revisions = capture["revisions"] if capture is not None else None
        self.cold = cold

    def analyze(self, pair, **opts):
        self.pair = pair
        self.parent.analyze(pair, **opts)
        self.plan = project(pair, self.parent, self.revisions, independent=self.cold)
        self.report = self.plan.report
        self.ledger = self.plan.ledger
        self.policies = self.plan.policies
        self.added = self.plan.added
        self.withdrawn = self.plan.withdrawn
        self.orders = self.plan.orders
        return self.report

    def build_index(self, snapshot, **opts):
        index = self.parent.parent.build_index(snapshot, **opts)
        valid = {s: v for s, v in self.parent.added.items() if s not in self.withdrawn}
        http_dispatch.extend(
            index, valid | self.added, "before" if snapshot is self.pair.base else "after"
        )
        return index

    def validate(self):
        self.parent.validate()
        replay = project(self.pair, self.parent, self.revisions, independent=True)
        require(
            replay
            == Plan(
                self.report, self.ledger, self.orders, self.added, self.withdrawn, self.policies
            ),
            "Runner reconstruction drift",
        )
        require(
            canonical_hash([self.ledger, self.policies, self.withdrawn, self.added])
            == canonical_hash([replay.ledger, replay.policies, replay.withdrawn, replay.added]),
            "Noncanonical proof facts",
        )
        if self.added or self.withdrawn:
            http_dispatch.budget.validate_report(self.pair, self.report, indexer=self.build_index)
