"""Single offline overlay on the sealed receiver reference. No labels or I/O."""

from collections import defaultdict
from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    http_dispatch,
    receiver_engine,
    scope_safety,
    semantic_document,
    semantic_isolation,
    semantic_parser,
    semantic_prerequisites,
    semantic_receiver,
)
from scripts.http_dispatch import budget
from scripts.semantic_core import LIMITS, SIDES, Context
from scripts.semantic_prerequisites import AUDITED

SLICES = (
    "safety",
    "receiver",
    "parser",
    "exception",
    "prerequisite",
    "isolation",
    "factory",
    "bypass",
)
ARMS = (*SLICES, "dependencies", "ranking", "combined")
FALLBACK = "Conservative module/import dependency"


@dataclass(frozen=True)
class Baseline:
    enabled: bool
    veto: frozenset
    operations: frozenset

    @classmethod
    def read(cls, reference):
        """One boundary to the historical chain. Never modify any inherited object."""
        veto = set()
        operations = set()
        current = reference
        for _ in range(10):
            veto.update(getattr(current, "removed", {}))
            operations.update(getattr(current, "added", {}))
            if isinstance(current, scope_safety.Experiment):
                http = current.parent
                veto.update(set(http.order) - set(current.orders["combined"]))
                veto.update(s for s, r in http.ledger.items() if r["withheld"])
                operations.update(http.added)
                return cls(http.enabled, frozenset(veto), frozenset(operations))
            current = current.parent
        raise ValueError("Unsupported reference layout")


def rank(order, report, verified):
    """Choose one strongest category. Keep the inherited tie order."""
    rows = {r.symbol: r for r in report.recommendations}

    def tier(s):
        r = rows[s]
        if r.reason == "Test itself changed":
            return 0
        if s in verified and r.path_revision == "both" and r.reason != FALLBACK:
            return 1
        return 2

    return sorted(order, key=tier)


def graph_closed(report, sid, record):
    """Do not subtract an unrelated execution path, even if it ranks lower."""
    if len(report.edges) > 512:
        return False
    adjacency = defaultdict(list)
    for e in report.edges:
        adjacency[e.source].append(e)
    visited = set()
    todo = [sid]
    provider = record["after"]["provider"]
    module, qual = provider.split("::")
    owner = module + "::" + qual.split(".")[0]
    allowed = {owner}
    if record["kind"] == "parser":
        allowed.update(
            e.target
            for e in adjacency[sid]
            if e.kind == "call"
            and e.target.startswith(module + "::")
            and "." not in e.target.partition("::")[2]
        )
        if len(allowed) != 2:
            return False
    while todo:
        node = todo.pop()
        if node in visited:
            continue
        visited.add(node)
        if len(visited) > 96:
            return False
        if node in report.changed and not node.endswith("::<module>") and node not in allowed:
            return False
        for edge in adjacency[node]:
            if not edge.before or not edge.after:
                return False
            if edge.kind not in {"module", "import"} and (
                edge.kind != "call" or edge.target not in allowed
            ):
                return False
            todo.append(edge.target)
    return True


def semantic_rules(ctx, report, metadata, capture, scenario, baseline):
    pair = ctx.pair
    if not baseline.enabled:
        return {}
    rows = semantic_isolation.inspect(pair, report, capture, cold=ctx.cold)
    if report.removed:
        return rows
    tests = sorted(
        n.id
        for n in report.nodes
        if n.kind == "test" and n.id not in report.changed and n.id not in baseline.veto
    )
    targets = sorted(
        c.symbol
        for c in report.changes
        if c.status == "modified"
        and c.symbol.partition("::")[2].count(".") == 1
        and not is_test_file(c.path)
    )
    if not targets:
        return rows
    if len(tests) > LIMITS["tests"] or len(targets) > 4 or len(pair.head.files) > LIMITS["files"]:
        return rows
    recs = {r.symbol: r for r in report.recommendations}

    def eligible(sid):
        return sid not in recs or recs[sid].reason == FALLBACK

    def propose(sid, kind, facts, reason):
        if facts and eligible(sid) and sid not in rows:
            rows[sid] = dict(
                kind=kind, action="upgrade" if sid in recs else "add", reason=reason, **facts
            )

    for target in targets:
        src = target.partition("::")[0]
        text = pair.head.files[src]
        if metadata and target.endswith(".__init__") and scenario:
            for sid in tests:
                if sid in recs:
                    continue
                caller = pair.head.files[sid.partition("::")[0]]
                if not ("aiohttp" in caller and ("BasicAuth" in caller or "TraceConfig" in caller)):
                    continue
                facts = semantic_prerequisites.prove(pair, metadata, sid, target, scenario=scenario)
                propose(
                    sid,
                    "prerequisite",
                    facts,
                    "Under the audited aiohttp 3.9.5 driver, setup reaches "
                    "the changed constructor. "
                    "Callback invocation is not inferred.",
                )
        if capture and (
            ("string.digits" in text and "isdigit" in text)
            or ("re.compile" in text and ".split(" in text)
        ):
            for sid in tests:
                if sid in rows or sid not in recs or not eligible(sid):
                    continue
                row = semantic_parser.prove(pair, sid, capture["review_data"], context=ctx)
                if row["action"] == "remove" and (
                    row["after"]["provider"] not in targets or not graph_closed(report, sid, row)
                ):
                    row.update(
                        action="retain", reason="Independent, mixed or unsupported dependency."
                    )
                if (
                    row.get("before")
                    or row["reason"] != "Missing bilateral construction or cursor evidence."
                ):
                    rows[sid] = row
        if len(targets) == 1 and any(
            x in text
            for x in (
                "@classmethod",
                "@staticmethod",
                "return " + target.partition("::")[2].split(".")[0] + "(",
            )
        ):
            for sid in tests:
                if not eligible(sid) or sid in rows:
                    continue
                caller = pair.head.files[sid.partition("::")[0]]
                if target.split(".")[-1] not in caller:
                    continue
                if "." not in sid.partition("::")[2]:
                    facts = semantic_receiver.returned(pair, sid, target, context=ctx)
                    propose(
                        sid,
                        "receiver",
                        facts,
                        "Stable factory return reaches the first edited statement.",
                    )
                elif capture and "TemporaryFile" in caller and "encoding" in caller:
                    record = semantic_document.inspect(pair, sid, target, capture, context=ctx)
                    if record:
                        rows[sid] = record
    return rows


@dataclass
class Projection:
    report: object
    orders: dict
    ledger: dict
    added: dict
    removed: dict
    rejected: set


def project(pair, reference, metadata, capture, scenario, cold):
    baseline = Baseline.read(reference)
    prior = reference.orders["combined"]
    rejected = {
        sid
        for sid, facts in reference.added.items()
        if not semantic_receiver.safe(pair, sid, facts["after"]["path"][-1])
    }
    report = reference.report
    if rejected:
        safe = {s: r for s, r in reference.added.items() if s not in rejected}
        report, _ = http_dispatch.changes(reference.parent.report, safe, {}, reference.removed)
    ctx = Context(pair, cold=cold)
    ledger = semantic_rules(ctx, report, metadata, capture, scenario, baseline)
    for sid in sorted(rejected):
        ledger[sid] = dict(
            kind="safety",
            action="remove",
            reason="Stored binding could not be established. Reject the proposed addition.",
        )
    removed = {
        sid: dict(withheld=True)
        for sid, row in ledger.items()
        if row["action"] == "remove" and sid not in rejected
    }
    added = {
        sid: {s: r[s] for s, _ in SIDES}
        for sid, r in sorted(ledger.items())
        if r["action"] in {"upgrade", "add"}
    }
    require(baseline.veto.isdisjoint(added), "Protected exclusion restored")
    current = {r.symbol: r for r in report.recommendations}
    require(
        all(
            current[s].reason == FALLBACK
            and current[s].path_revision == "both"
            and s not in report.changed
            and all(ledger[s].get(side, {}).get("sites") for side, _ in SIDES)
            for s in removed
        ),
        "Unsafe removal",
    )
    final, applied = http_dispatch.changes(report, added, {}, removed)
    if added:
        # A shared setup hop can already have been emitted by the reference.
        # Match Index.add_edge's set union per revision without touching the parent.
        inherited = {e.id: e for e in report.edges}
        for edge in final.edges:
            if edge is inherited.get(edge.id):
                continue
            for side, _ in SIDES:
                entries = getattr(edge, side)
                seen = {}
                for e in entries:
                    key = (e.location.line, e.location.end_line, e.text)
                    require(seen.setdefault(key, e) == e, "Conflicting evidence for a shared site")
                entries[:] = seen.values()
    require(added == applied, "Detached proof")

    def order(arm):
        return [
            s
            for s in prior
            if s not in rejected
            and not (s in removed and arm in ("dependencies", ledger[s]["kind"]))
        ] + [s for s in added if s not in current and arm in ("dependencies", ledger[s]["kind"])]

    orders = {arm: order(arm) for arm in (*SLICES, "dependencies")}
    orders["ranking"] = rank(orders["safety"], report, baseline.operations)
    orders["combined"] = rank(orders["dependencies"], final, baseline.operations | set(added))
    return Projection(final, orders, ledger, added, removed, rejected)


class Experiment:
    def __init__(
        self, metadata=None, *, capture=None, signatures=None, cold=False, scenario=AUDITED
    ):
        self.metadata = metadata
        self.capture = capture
        self.cold = cold
        self.scenario = scenario
        self.reference = receiver_engine.Experiment(
            metadata, capture=capture, signatures=signatures, cold=cold
        )

    def analyze(self, pair, **opts):
        self.pair = pair
        self.reference.analyze(pair, **opts)
        result = project(
            pair, self.reference, self.metadata, self.capture, self.scenario, self.cold
        )
        self.report, self.orders, self.ledger = result.report, result.orders, result.ledger
        self.added, self.removed, self.rejected = result.added, result.removed, result.rejected
        return self.report

    def build_index(self, snapshot, **opts):
        side = "before" if snapshot is self.pair.base else "after"
        index = self.reference.parent.build_index(snapshot, **opts)
        http_dispatch.extend(
            index, {s: r for s, r in self.reference.added.items() if s not in self.rejected}, side
        )
        http_dispatch.extend(index, self.added, side)
        return index

    def validate(self):
        from scripts.semantic_validate import validate

        self.reference.validate()
        require(
            project(self.pair, self.reference, self.metadata, self.capture, self.scenario, True)
            == Projection(
                self.report, self.orders, self.ledger, self.added, self.removed, self.rejected
            ),
            "Semantic proof drift",
        )
        validate(self)
        if self.added or self.removed or self.rejected:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
