"""Versioned, offline decision overlay. No study identifiers or judgments."""

from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    http_dispatch,
    lifecycle_bypass,
    lifecycle_cron,
    lifecycle_driver,
    lifecycle_evidence,
    lifecycle_fields,
    lifecycle_flow,
    lifecycle_headers,
    lifecycle_identity,
    lifecycle_lookup,
    lifecycle_membership,
    lifecycle_stops,
    semantic_engine,
)
from scripts.argument_syntax import DECLINE
from scripts.lifecycle_ir import LIMITS, Revision
from scripts.scope_engine import adjacency, blockers, closure
from scripts.semantic_core import SIDES
from scripts.semantic_engine import FALLBACK, Baseline

SLICES = (
    "fixtures",
    "closures",
    "setup",
    "receiver",
    "inherited",
    "constructor",
    "driver",
    "inputs",
    "sentinel",
    "membership",
    "fields",
    "bypass",
    "strengthening",
)
ARMS = (
    *SLICES,
    "source",
    "dependencies",
    "ranking",
    "priority",
    "evidence",
    "combined",
    *("without_" + k for k in SLICES),
)
INSPECTORS = (
    lifecycle_driver.inspect,
    lifecycle_cron.inspect,
    lifecycle_fields.inspect,
    lifecycle_membership.inspect,
)


def note(kind, message):
    return dict(kind=kind, action="retain", reason=message, contract=None)


def applies(arm, row):
    if arm in ("combined", "dependencies", "priority", "evidence"):
        return True
    if arm == "source":
        return not row.get("contract")
    if arm == "ranking":
        return False
    features = {row["kind"], *row.get("features", ())}
    if row["action"] == "remove":
        features.add("bypass")
    if row["action"] == "upgrade":
        features.add("strengthening")
    if arm.startswith("without_"):
        return arm[8:] not in features
    return arm in features


def proposals(pair, report, extra, tests):
    changes = [c for c in report.changes if c.status == "modified" and not is_test_file(c.path)]
    if not changes or not tests:
        return {}
    if len(changes) > 16 or len(tests) > LIMITS["paths"]:
        return {s: note("dependencies", "Change or path limit reached.") for s in sorted(tests)}
    funcs = {n.id for n in report.nodes if n.kind == "function"}
    targets = sorted(c.symbol for c in changes if c.symbol in funcs)
    if not targets:
        return {}
    rows = {}
    for inspect in INSPECTORS:
        for sid, row in inspect(pair, report, extra).items():
            if sid in tests and (sid not in rows or rows[sid]["action"] == "retain"):
                rows[sid] = row
    try:
        revs = [Revision(pair.base), Revision(pair.head)]
    except DECLINE as exc:
        return {
            s: rows.get(s)
            or lifecycle_stops.caller_stop(pair, s)
            or (note("dependencies", str(exc) or "Revision unavailable"))
            for s in sorted(tests)
        }
    picks = {r.symbol for r in report.recommendations}
    conftest = any(p.endswith("conftest.py") for p in pair.head.files)
    sentinel = len(targets) == 1 and "zip_longest" in pair.head.files[targets[0].partition("::")[0]]
    runner = None
    try:
        for _, key in SIDES:
            # A setup.cfg may be exclusively for packaging or formatting.
            # A pytest table, even an unrecognized spelling, blocks generic entry.
            lifecycle_bypass.policy(
                {
                    p: t
                    for p, t in extra[key].items()
                    if p != "setup.cfg" or "pytest" in t.casefold()
                }
            )
    except DECLINE:
        runner = note("dependencies", "Unverified test runner configuration")
    if len(targets) > 4:
        return {
            s: rows.get(s, note("dependencies", "Target limit reached.")) for s in sorted(tests)
        }
    for sid in sorted(tests):
        if sid in rows and rows[sid]["action"] != "retain":
            continue
        caller = pair.head.files[sid.partition("::")[0]]
        if sentinel and runner is None:
            rows[sid] = lifecycle_identity.prove(pair, sid, targets[0], revisions=revs)
            continue
        if sid not in picks and any(x in caller for x in (".expect(", "setUp", "async def")):
            stop = lifecycle_stops.diagnostic(revs, sid)
            if stop:
                rows.setdefault(sid, stop)
        if runner is not None:
            rows.setdefault(sid, runner)
            continue
        if not (conftest or "fixture" in caller or "TestCase" in caller):
            continue
        if sid in picks and not ("setUp" in caller or "fixture" in caller or conftest):
            continue
        for target in targets:
            if (
                "except ValueError" in pair.head.files[target.split("::")[0]]
                and "." in sid.partition("::")[2]
            ):
                lookup = lifecycle_lookup.prove(pair, sid, target, revisions=revs)
                if lookup["action"] == "add":
                    rows[sid] = lookup
                    break
            decision = lifecycle_flow.prove(pair, sid, target, revisions=revs)
            if decision["action"] == "add":
                rows[sid] = decision
                break
            if sid not in rows:
                rows[sid] = decision
    return rows


def validate_steps(pair, report, sid, row, *, revisions=None):
    lifecycle_evidence.validate_sites(pair, sid, row, revisions=revisions)
    nodes = {n.id for n in report.nodes}
    require(
        any(n.kind == "test" and n.id == sid for n in report.nodes) and sid not in report.changed,
        "Missing unchanged test",
    )
    for side, _ in SIDES:
        require(
            row[side]["target"] in report.changed
            and all(s["symbol"] in nodes for s in row[side]["steps"]),
            "Detached operation",
        )


@dataclass
class Plan:
    report: object
    ledger: dict
    orders: dict
    added: dict
    removed: dict


def ranking(report, order, priority=()):
    scores = {r.symbol: r.score for r in report.recommendations}
    return sorted(order, key=lambda s: (s not in report.changed, s not in priority, -scores[s], s))


def project(pair, parent, extra):
    prior = parent.report
    previous = parent.orders["combined"]
    baseline = Baseline.read(parent.reference)
    # Restore a typed suppression before any successor inference if a header
    # cannot be justified. Keep the parent ledger unchanged for auditing.
    invalid = set()
    if any("requested" in parent.ledger[s].get("after", {}) for s in parent.removed):
        if not lifecycle_headers.eligible(pair, {c.path for c in prior.changes}):
            invalid = set(parent.removed)
            require(not parent.added and not parent.rejected, "Mixed policy on unsafe headers")
            prior = parent.reference.report
            previous = parent.reference.orders["combined"]
    veto = baseline.veto | parent.rejected | parent.removed.keys()
    current = {r.symbol: r for r in prior.recommendations}
    tests = {
        n.id
        for n in prior.nodes
        if n.kind == "test"
        and n.id not in veto
        and n.id not in prior.changed
        and (n.id not in current or current[n.id].reason == FALLBACK)
    }
    ledger = proposals(pair, prior, extra, tests) if baseline.enabled and not prior.removed else {}
    for sid in sorted(invalid):
        ledger[sid] = note("fields", "Unverified eager annotation. Keep original fallback.")
    graph = None
    added = {}
    removed = {}
    revs = None
    for sid, row in sorted(ledger.items()):
        if row["action"] == "retain":
            continue
        if row["action"] == "remove" and (
            sid not in current or current[sid].path_revision != "both"
        ):
            ledger[sid] = note(row["kind"], "No bilateral conservative recommendation")
            continue
        if row["action"] == "remove" and row["kind"] == "sentinel":
            if graph is None:
                graph = adjacency(prior)
            trace = {s: closure(graph, sid, set(prior.changed), s) for s, _ in SIDES}
            explanation = blockers(trace, {c for c in prior.changed if c.endswith("::<module>")})
            if explanation:
                ledger[sid] = note(row["kind"], explanation)
                continue
            row["closure"] = trace
        if row["action"] == "add" and sid in current:
            row["action"] = "upgrade"
        if revs is None:
            revs = [Revision(pair.base), Revision(pair.head)]
        validate_steps(pair, prior, sid, row, revisions=revs)
        if row["action"] == "remove":
            removed[sid] = dict(withheld=True)
        else:
            added[sid] = lifecycle_evidence.edge(revs, sid, row)
    require(
        set(added).isdisjoint(veto) and all(current[k].reason == FALLBACK for k in removed),
        "Protected recommendation",
    )
    report, applied = http_dispatch.changes(prior, added, {}, removed)
    require(applied == added, "Detached proof")
    orders = {}
    for arm in ARMS:
        orders[arm] = [s for s in previous if s not in removed or not applies(arm, ledger[s])]
        orders[arm].extend(s for s in added if s not in current and applies(arm, ledger[s]))
    # The parent opt-in HTTP scenario can only add absent callers.
    # Remove those additions as well for a literal source-only sensitivity.
    scenario = {
        s for s, r in parent.ledger.items() if r["kind"] == "prerequisite" and r["action"] == "add"
    }
    orders["source"] = [sid for sid in orders["source"] if sid not in scenario]
    orders["ranking"] = ranking(prior, previous)
    orders["priority"] = ranking(report, orders["dependencies"], added)
    orders["evidence"] = ranking(report, orders["dependencies"])
    require(
        set(orders["combined"]) == {r.symbol for r in report.recommendations},
        "Unexplained selection",
    )
    return Plan(report, ledger, orders, added, removed)


class Parent(semantic_engine.Experiment):
    """Recognize the verified unchanged-file fast path inside a cold request.

    Receiver reconstruction remains cold. Reuse only the read-only scan of
    unchanged syntax in the two-edit version contract. The parent's validator
    independently reconstructs both inventories without this optimization.
    """

    def analyze(self, pair, **opts):
        a, b = pair.base.files, pair.head.files
        if self.cold and a.keys() == b.keys():
            edits = tuple(sorted(p for p in b if a[p] != b[p]))
            if semantic_engine.semantic_isolation.contract(pair, edits) == ("isolation", "version"):
                self.pair = pair
                self.reference.analyze(pair, **opts)
                result = semantic_engine.project(
                    pair, self.reference, self.metadata, self.capture, self.scenario, False
                )
                self.report, self.orders, self.ledger = result.report, result.orders, result.ledger
                self.added, self.removed, self.rejected = (
                    result.added,
                    result.removed,
                    result.rejected,
                )
                return self.report
        return super().analyze(pair, **opts)


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = Parent(metadata, capture=capture, signatures=signatures, cold=cold)
        self.extra = (capture or {}).get("review_data", {"base": {}, "head": {}})

    def analyze(self, pair, **opts):
        self.pair = pair
        self.parent.analyze(pair, **opts)
        result = project(pair, self.parent, self.extra)
        self.report = result.report
        self.ledger = result.ledger
        self.orders = result.orders
        self.added = result.added
        self.removed = result.removed
        return self.report

    def build_index(self, snapshot, **opts):
        index = self.parent.build_index(snapshot, **opts)
        http_dispatch.extend(index, self.added, "before" if snapshot is self.pair.base else "after")
        return index

    def validate(self):
        self.parent.validate()
        require(
            project(self.pair, self.parent, self.extra)
            == Plan(self.report, self.ledger, self.orders, self.added, self.removed),
            "Lifecycle reconstruction drift",
        )
        if self.added or self.removed:
            http_dispatch.budget.validate_report(self.pair, self.report, indexer=self.build_index)
