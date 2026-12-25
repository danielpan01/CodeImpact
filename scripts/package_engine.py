"""Test-local operation proofs over the vetoed scope experiment. Offline only."""

import ast
from itertools import pairwise

from codeimpact.real_evaluate import require
from scripts import (
    http_dispatch,
    package_exports,
    package_formatter,
    package_registry,
    scope_safety,
)
from scripts.http_dispatch import budget
from scripts.scope_companion import site


def functions(snapshot, paths):
    definitions = {}
    for path in sorted(paths):
        for name, fn in package_exports.declarations(ast.parse(snapshot.files[path])):
            definitions[path + "::" + name] = fn
    return definitions


def witness(pair, sid, call, hops):
    chain = [sid, call["target"]]
    for src, dst, _, _ in hops:
        require(src == chain[-1] and dst not in chain, "Discontinuous or cyclic proof")
        chain.append(dst)
    proof = {}
    for i, (side, revision) in enumerate([("before", pair.base), ("after", pair.head)]):
        definitions = functions(revision, {s.partition("::")[0] for s in chain})
        locations = [
            call[side],
            *[[hop[0].partition("::")[0], *hop[i + 2]] for hop in hops],
        ]
        evidence = []
        for (src, dst), loc in zip(pairwise(chain), locations, strict=True):
            require(
                any(
                    isinstance(n, ast.Call) and site(src.partition("::")[0], n) == loc
                    for n in ast.walk(definitions[src])
                ),
                "Missing invocation",
            )
            evidence.append(dict(call=loc, target=site(dst.partition("::")[0], definitions[dst])))
        proof[side] = dict(
            path=list(chain),
            hops=evidence,
            outcome="ordered registry dispatch" if hops else "package export resolution",
        )
    return proof


def project(pair, parent, signatures):
    prior = parent.report
    original = parent.orders["combined"]
    public, formatter, registry = {}, {}, {}
    exports, ordered = {}, {}
    if parent.parent.enabled:
        formatter = package_formatter.decide(pair, prior)
        # Append to the approved order only. No reinstatement of exclusions,
        # promotion of an existing fallback or implicit ranking experiment.
        ineligible = (
            set(original)
            | set(parent.parent.order)
            | {s for s, r in parent.parent.ledger.items() if r["withheld"]}
        )
        if any(n.kind == "test" and n.id not in ineligible for n in prior.nodes):
            public = package_exports.resolve(pair, prior)
            registry = package_registry.decide(pair, prior, public, signatures)
            for sid, calls in public.items():
                if sid in ineligible:
                    continue
                hit = next((c for c in calls if c["target"] in prior.changed), None)
                if hit:
                    exports[sid] = witness(pair, sid, hit, [])
                if registry[sid]["reach"]:
                    ordered[sid] = witness(pair, sid, calls[0], registry[sid]["hops"])
    additions = exports | ordered
    report, added = http_dispatch.changes(prior, additions, {}, {})
    require(added == additions, "Overwriting inherited evidence")
    orders = {
        name: [*original, *sorted(rows)]
        for name, rows in (
            ("exports", exports),
            ("registry", ordered),
            ("formatter", {}),
            ("combined", added),
        )
    }
    return report, orders, public, registry, formatter, added


class Experiment:
    def __init__(self, metadata=None, *, signatures=None, cold=False):
        self.signatures = signatures or {}
        self.parent = scope_safety.Experiment(metadata, cold=cold)

    def analyze(self, pair, **settings):
        self.pair = pair
        self.parent.analyze(pair, **settings)
        self.report, self.orders, self.public, self.registry, self.formatter, self.added = project(
            pair, self.parent, self.signatures
        )
        return self.report

    def build_index(self, snapshot, **settings):
        index = self.parent.parent.build_index(snapshot, **settings)
        http_dispatch.extend(index, self.added, "before" if snapshot is self.pair.base else "after")
        return index

    def validate(self):
        self.parent.validate()
        require(
            project(self.pair, self.parent, self.signatures)
            == (self.report, self.orders, self.public, self.registry, self.formatter, self.added),
            "Package inference drift",
        )
        require(
            set(self.orders["combined"]) == {r.symbol for r in self.report.recommendations},
            "Membership drift",
        )
        if self.added:
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
