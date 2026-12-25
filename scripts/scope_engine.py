"""Independent read-only exclusion proofs over the HTTP dispatch graph."""

from collections import defaultdict, deque

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import http_dispatch, scope_body, scope_companion
from scripts.guarded_typing import replacement
from scripts.scope_body import MODULE

MAX_EDGES = 256
MAX_DEPTH = 12
MAX_CLAIMS = 80
FALLBACK = "Conservative module/import dependency"


def adjacency(report):
    result = defaultdict(list)
    for e in report.edges:
        result[e.source].append(e)
    return result


def closure(outgoing, sid, changed, side):
    """A visited node closes a cycle. Its other outgoing edges must still be examined."""
    queue = deque([(sid, 0)])
    reached, edges, incomplete = set(), [], False
    while queue:
        current, depth = queue.popleft()
        if current in reached:
            continue
        if depth > MAX_DEPTH:
            incomplete = True
            break
        reached.add(current)
        for edge in outgoing.get(current, ()):
            if getattr(edge, side):
                if len(edges) >= MAX_EDGES:
                    return dict(
                        complete=False, edges=sorted(edges), targets=sorted(reached & changed)
                    )
                edges.append(edge.id)
                queue.append((edge.target, depth + 1))
    return dict(complete=not incomplete, edges=sorted(edges), targets=sorted(reached & changed))


def blockers(graph, covered):
    for side in ("before", "after"):
        trace = graph[side]
        if not trace["complete"]:
            return "The dependency traversal exceeded its work limit."
        for target in trace["targets"]:
            if target not in covered:
                return f"Additional {side} path to {target}."
    if graph["before"]["edges"] != graph["after"]["edges"]:
        return "A dependency exists in only one revision."
    return None


def diagnose(pair, r, changed_paths):
    if r.reason != FALLBACK:
        return r.reason
    if r.path_revision != "both":
        return "The selected witness is not shared across revisions."
    endpoint = r.evidence_path[-1]
    if not endpoint.endswith(MODULE):
        return "A path reaches an edited definition."
    path = endpoint.removesuffix(MODULE)
    if is_test_file(path):
        return "The test module lacks a closed registration and fixture proof."
    if pair.base.files.keys() != pair.head.files.keys():
        return "The module inventory changed."
    if len(pair.head.files) > scope_body.MAX_FILES:
        return "The snapshot exceeds the production file limit."
    if any(is_test_file(p) for p in changed_paths):
        return "Test registration changed alongside production code."
    if len(changed_paths) > 2:
        return "More than two source modules changed."
    return "No closed proof of passive setup and independent execution."


def inspect(pair, report, *, enabled=True, cold=False):
    """Produce both isolated slices without consulting any ranking or labels."""
    production = scope_body.decide(pair, report, cold=cold) if enabled else {}
    companion = scope_companion.decide(pair, report) if enabled else {}
    require(not production.keys() & companion.keys(), "Conflicting slice")
    changed = set(report.changed)
    changed_paths = sorted({s.split("::")[0] for s in changed})
    proposals = production | companion
    ledger, repairs = {}, {}
    edges = {e.id: e for e in report.edges}
    outgoing = adjacency(report) if proposals else {}
    candidates = sum(bool(v["remove"]) for v in proposals.values())
    for r in report.recommendations:
        sid = r.symbol
        row = ledger[sid] = dict(
            remove=False, action="retain", reason=diagnose(pair, r, changed_paths)
        )
        if not enabled or r.reason != FALLBACK or r.path_revision != "both" or sid in changed:
            continue
        # A changed definition can be a proper prefix of a path to its
        # enclosing module. Preserve the independent module route as well.
        if r.distance == 2 and r.evidence_path[1] in changed:
            call, mod = (edges[k] for k in r.evidence_edges)
            if (
                call.kind == "call"
                and mod.kind == "module"
                and mod.target == call.target.split("::")[0] + MODULE
                and call.revision == mod.revision == "both"
            ):
                repaired = replacement(report, r, [call], True)
                repaired.reason = "Resolved call path"
                repairs[sid] = repaired
                row.update(
                    action="repair",
                    reason="Direct call to a changed definition in both revisions.",
                )
                continue
        if sid not in proposals:
            continue
        proof = proposals[sid]
        slice_name = "body" if sid in production else "companion"
        row.update(slice=slice_name, proof=proof, reason=proof["reason"])
        if not proof["remove"]:
            continue
        if candidates > MAX_CLAIMS:
            row.update(reason="Too many candidate exclusions.")
            continue
        covered = (
            proof["covered_modules"]
            if slice_name == "companion"
            else [r.evidence_path[-1].removesuffix(MODULE)]
        )
        graph = row["graph"] = {
            side: closure(outgoing, sid, changed, side) for side in ("before", "after")
        }
        problem = blockers(graph, {p + MODULE for p in covered})
        if problem:
            row.update(reason=problem)
            continue
        require(proof.get("before") and proof.get("after"), "Missing bilateral proof")
        row.update(remove=True, action="remove")
    require(proposals.keys() <= ledger.keys(), "Unknown recommendation")
    return ledger, repairs


def project(parent, ledger, repairs):
    removed = {sid for sid, row in ledger.items() if row["remove"]}
    orders = {"http": list(parent.order)}
    for arm in ("body", "companion", "combined"):
        orders[arm] = [
            sid
            for sid in parent.order
            if sid not in removed or (arm != "combined" and ledger[sid]["slice"] != arm)
        ]
    prior = parent.report
    if not removed and not repairs:
        return prior, orders
    recs = [repairs.get(r.symbol, r) for r in prior.recommendations if r.symbol not in removed]
    impacted = sorted(set(prior.impacted) - removed)
    return prior.model_copy(
        update=dict(
            impacted=impacted,
            recommendations=sorted(recs, key=lambda r: (-r.score, r.symbol)),
            stats=prior.stats | dict(impacted=len(impacted), recommended_tests=len(recs)),
        )
    ), orders


class Experiment:
    def __init__(self, metadata=None, *, cold=False):
        self.cold = cold
        self.metadata = metadata or {}

    def analyze(self, pair, **opts):
        self.parent = http_dispatch.Experiment(self.metadata)
        original = self.parent.analyze(pair, **opts)
        self.ledger, self.repairs = inspect(
            pair, original, enabled=self.parent.enabled, cold=self.cold
        )
        self.report, self.orders = project(self.parent, self.ledger, self.repairs)
        return self.report

    def validate(self):
        # Rebuild all graph edges once via the predecessor. The overlay
        # may only take subsets or shorten a verified call prefix.
        parent = self.parent
        parent.validate()
        ledger, repairs = inspect(parent.pair, parent.report, enabled=parent.enabled, cold=True)
        require(ledger == self.ledger and repairs == self.repairs, "Exclusion or repair drift")
        report, orders = project(parent, ledger, repairs)
        require(report == self.report and orders == self.orders, "Projected recommendation drift")
        require(
            set(orders["combined"]) == {r.symbol for r in report.recommendations}, "Order drift"
        )
        for sid, r in repairs.items():
            old = next(x for x in parent.report.recommendations if x.symbol == sid)
            require(
                r.evidence_path == old.evidence_path[:2]
                and r.evidence_edges == old.evidence_edges[:1]
                and r.evidence_path[-1] in report.changed,
                "Unverified call prefix",
            )
