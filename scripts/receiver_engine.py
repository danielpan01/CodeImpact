"""Offline projection for stored class methods and two independent receiver controls."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts import argument_engine, http_dispatch, package_engine
from scripts import receiver_controls as controls
from scripts import receiver_methods as methods
from scripts import receiver_validators as validators
from scripts.argument_syntax import DECLINE, guard, site
from scripts.http_dispatch import budget

SIDES = argument_engine.SIDES
SLICES = ("stored", "validators", "superclass", "combined")


def independent(report, sid, row):
    if len(report.edges) > 512:
        return False
    allowed = set()
    if row["slice"] == "superclass":
        allowed.update({row["before"]["receiver"], sid + ".Namespace"})
    else:
        for item in row["before"]["checks"]:
            if item["receiver"] == row["before"]["receiver"]:
                allowed.add(validators.PREFIX + item["key"] + ".py::" + item["receiver"])
    active = set()
    pending = [sid]
    while pending:
        name = pending.pop()
        if name in active:
            continue
        active.add(name)
        if len(active) > 96:
            return False
        if name in report.changed and not name.endswith("::<module>") and name not in allowed:
            return False
        for edge in report.edges:
            if edge.source != name:
                continue
            if not edge.before or not edge.after or edge.kind == "fixture":
                return False
            if edge.kind == "call" and (name != sid or edge.target not in allowed):
                return False
            pending.append(edge.target)
    return True


def negative(pair, report, capture, kind, prior):
    edits = (
        {controls.CONFIG: ("ArgumentParser", "load_toml")}
        if kind == "superclass"
        else {
            controls.TOKENS: ("InvalidTokens", "run_test"),
            "tests/test_invalid_tokens.py": (None, "test_invalid_tokens"),
        }
    )
    if not controls.body_edits(pair, edits, capture):
        return {}, {}
    facts = {}
    for side, key in SIDES:
        values = controls.inspect(getattr(pair, key), capture["review_data"][key])
        receipt = capture["revisions"][key]["receipt"]
        for v in values.values():
            v.update(commit=receipt["commit"]["sha"], tree=receipt["tree"]["sha"])
        facts[side] = values
    removed = {}
    records = {}
    prior_witness = http_dispatch.witnesses(report)
    for sid in prior:
        row = records[sid] = dict(
            slice=kind, reason="No closed receiver or fixture proof in both revisions."
        )
        for side, _ in SIDES:
            if sid in facts[side]:
                row[side] = facts[side][sid]
        if sid in report.changed:
            row["reason"] = "Directly edited test."
            continue
        if not all(side in row for side, _ in SIDES):
            continue
        a, b = row["before"], row["after"]
        if a["receiver"] != b["receiver"]:
            row["reason"] = "Receiver changed."
        elif not a["bypass"] or not b["bypass"]:
            if kind == "validators":
                row["reason"] = (
                    "Registry selects InvalidTokens.execute through its base class."
                    if all("InvalidTokens" in f["selected"] for f in (a, b))
                    else "Registry membership is not a bilateral bypass proof."
                )
            else:
                row["reason"] = "Nonempty configuration reaches the load attempt."
        elif prior_witness[sid]["kind"] != "conservative":
            row["reason"] = "Existing precise evidence."
        elif not independent(report, sid, row):
            row["reason"] = "Independent dependency, fixture or unsupported path."
        else:
            row["reason"] = (
                "Superclass argument extraction bypasses the loading override."
                if kind == "superclass"
                else "Dedicated validator dispatch bypasses InvalidTokens."
            )
            removed[sid] = dict(withheld=True)
    return records, removed


def positive(pair, ids, target, cold):
    records = {}
    proofs = {}
    prepared = {side: {} for side, _ in SIDES}
    definitions = {}
    for sid in sorted(ids):
        row = dict(slice="stored", reason="No bilateral stored invocation.")
        for side, key in SIDES:
            snapshot = getattr(pair, key)
            if "=" not in snapshot.files.get(sid.partition("::")[0], ""):
                continue
            facts = methods.trace(snapshot, sid, target, None if cold else prepared[side])
            if facts:
                row[side] = facts
        if not any(side in row for side, _ in SIDES):
            continue
        records[sid] = row
        try:
            guard(all(side in row for side, _ in SIDES))
            a, b = row["before"], row["after"]
            guard(a["receiver"] == b["receiver"] and a["shape"] != b["shape"])
            guard(a["input"] == b["input"] and a["kind"] == b["kind"])
            path = a["path"]
            guard(
                b["path"] == path and len(set(path)) == 3 and path[0] == sid and path[-1] == target
            )
            # Reuse the checked call and target ranges in the parent validator.
            proof = {}
            for side, key in SIDES:
                full = row[side]
                modules = {s.partition("::")[0] for s in path}
                if cold or key not in definitions:
                    defs = package_engine.functions(getattr(pair, key), modules)
                    if not cold:
                        definitions[key] = defs
                else:
                    defs = definitions[key]
                    missing = {m for m in modules if not any(k.startswith(m + "::") for k in defs)}
                    if missing:
                        defs.update(package_engine.functions(getattr(pair, key), missing))
                proof[side] = hops(path, full, defs)
            proofs[sid] = proof
            row["reason"] = "The stored class receiver reaches the changed operation on both sides."
        except DECLINE:
            continue
    return records, proofs


def hops(chain, facts, defs):
    items = []
    for (src, dst), location in zip(pairwise(chain), facts["calls"], strict=True):
        path = src.partition("::")[0]
        guard(
            any(isinstance(n, ast.Call) and site(path, n) == location for n in ast.walk(defs[src]))
        )
        items.append(dict(call=location, target=site(dst.partition("::")[0], defs[dst])))
    return dict(path=chain, hops=items, outcome="stored class method dispatch")


def project(pair, parent, capture, cold):
    report = parent.report
    prior = parent.orders["combined"]
    records, proof, removed = {}, {}, {}
    scope = parent.parent.parent.parent.parent
    http = scope.parent
    if http.enabled and not report.removed and len(prior) <= 64:
        targets = {
            c.symbol
            for c in report.changes
            if c.status == "modified" and not c.symbol.endswith("::<module>")
        }
        changed = {
            p
            for p in pair.base.files.keys() | pair.head.files.keys()
            if pair.base.files.get(p) != pair.head.files.get(p)
        }
        if (
            capture
            and changed == {controls.CONFIG}
            and targets
            == {
                controls.CONFIG + "::ArgumentParser",
                controls.CONFIG + "::ArgumentParser.load_toml",
            }
        ):
            records, removed = negative(pair, report, capture, "superclass", prior)
        elif (
            capture
            and controls.TOKENS in changed
            and changed <= {controls.TOKENS, "tests/test_invalid_tokens.py"}
            and {controls.TOKENS + "::InvalidTokens", controls.TOKENS + "::InvalidTokens.run_test"}
            <= targets
        ):
            records, removed = negative(pair, report, capture, "validators", prior)
        else:
            candidates = [
                s
                for s in targets
                if s.partition("::")[2].count(".") == 1
                and "@classmethod" in pair.head.files.get(s.partition("::")[0], "")
            ]
            ids = (
                {n.id for n in report.nodes if n.kind == "test"} - set(report.changed) - set(prior)
            )
            if len(candidates) == 1 and len(ids) <= 32:
                records, proof = positive(pair, ids, candidates[0], cold)
    excluded = (
        (set(http.order) - set(scope.orders["combined"]))
        | {s for s, r in http.ledger.items() if r["withheld"]}
        | set(parent.removed)
    )
    added = argument_engine.proposals(proof, excluded, prior)
    result, applied = http_dispatch.changes(report, added, {}, removed)
    require(added == applied, "Detached stored call")
    orders = {}
    for arm in SLICES:
        orders[arm] = [
            sid
            for sid in prior
            if sid not in removed or arm not in ("combined", records[sid]["slice"])
        ]
        if arm in ("stored", "combined"):
            orders[arm].extend(added)
    return result, orders, records, added, removed


class Experiment:
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = argument_engine.Experiment(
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
            "Receiver proof drift",
        )
        require(
            set(self.orders["combined"]) == {r.symbol for r in self.report.recommendations},
            "Receiver membership drift",
        )
        if self.added or self.removed:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
