"""Request-local preparation for the offline inherited retry contracts.

No production hooks or global caches. The sealed replay remains the oracle
for every prepared proof, bypass and unsuccessful caller in validate().
"""

from types import MappingProxyType

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    async_dispatch,
    http_dispatch,
    lifecycle_engine,
    package_engine,
    policy_calls,
    policy_library,
    policy_transfer,
    retry_policy,
    scope_engine,
    scope_safety,
    transfer_bindings,
    transfer_calls,
    transfer_dispatch,
)
from scripts.postponed_imports import require as bound
from scripts.retry_policy import DECLINE


def possible_client(text):
    # dispatch_calls.scope accepts exactly three header shapes. Two require
    # AsyncRetrier and the decorated shape imports functools. Non-ASCII
    # identifiers can normalize at parse time, so always run the full check.
    return not text.isascii() or "AsyncRetrier" in text or "functools" in text


def clients(pair, report):
    # Never bring an over-limit request back under the frozen caller cap.
    if len(report.recommendations) > 100 or any(
        len(rev.files) > 64 or sum(map(len, rev.files.values())) > 200000
        for rev in (pair.base, pair.head)
    ):
        return report
    paths = {r.symbol.partition("::")[0] for r in report.recommendations}
    impossible = {
        path
        for path in paths
        if any(
            path in rev.files and not possible_client(rev.files[path])
            for rev in (pair.base, pair.head)
        )
    }
    if not impossible:
        return report
    subset = [r for r in report.recommendations if r.symbol.partition("::")[0] not in impossible]
    return report.model_copy(update={"recommendations": subset})


def plain_scope(snapshot, path, root):
    """The shared subset of policy_calls.scope and transfer_bindings.scope."""
    text = snapshot.files[path]
    bound("import sys" not in text and "functools" not in text)
    names, site = policy_calls.scope(snapshot, path, root)
    bound(not (transfer_bindings.RESERVED & names.keys()))
    extras = (
        {"clock": True} if text.startswith("import pytest\nfrom time import monotonic\n") else {}
    )
    common = MappingProxyType(names), site
    provider = policy_library.provider(snapshot, root)
    return (common, provider), (
        (*common, extras),
        transfer_dispatch.library(snapshot, root, provider),
    )


def prepare(pair, report, version, slices):
    """Prepare exactly one passive caller module. Otherwise leave both routines sealed."""
    roots = [
        s.removesuffix(policy_library.TARGET)
        for s in report.changed
        if s.endswith(policy_library.TARGET)
    ]
    if (
        len(roots) != 1
        or version != (3, 10)
        or not slices
        or report.removed
        or pair.base.files.keys() != pair.head.files.keys()
        or any(
            len(rev.files) > 32 or sum(map(len, rev.files.values())) > 150000
            for rev in (pair.base, pair.head)
        )
    ):
        return None
    ids = sorted(
        r.symbol
        for r in report.recommendations
        if r.reason == scope_engine.FALLBACK
        and r.path_revision == "both"
        and r.symbol not in report.changed
        and "." not in r.symbol.split("::")[1]
    )
    paths = {sid.partition("::")[0] for sid in ids}
    if not 1 <= len(ids) <= 64 or len(paths) != 1:
        return None
    path, root = paths.pop(), roots[0]
    try:
        left = plain_scope(pair.base, path, root)
        right = plain_scope(pair.head, path, root)
    except DECLINE:
        return None
    return root, ids, left, right


def visit(facts, sid, transfer):
    if transfer:
        scope, provider = facts[1]
        return transfer_calls.trace(scope, sid, provider, transfer.slices, transfer.version)
    scope, provider = facts[0]
    return policy_calls.trace(scope, sid.split("::")[1], provider)


def resolve(scopes, report, *, transfer=None):
    """Reuse the immutable namespace. Rebind and verify each actual invocation."""
    root, ids, before, after = scopes
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    proof, bypasses = {}, {}
    check_edges = transfer_dispatch.verify if transfer else retry_policy.verify
    keys = ("path", "binding", "outcome")
    if transfer:
        keys += ("job", "policy_name", "receiver")
    for sid in ids:
        # Policy upgrades have already replaced these fallbacks.
        if transfer and sid in transfer.parent.proof:
            continue
        try:
            a, b = visit(before, sid, transfer), visit(after, sid, transfer)
            bound(a["modern"] != b["modern"] and all(a.get(k) == b.get(k) for k in keys))
            if not transfer:
                bound((sid, a["path"][0], "call") not in edges)
            used = check_edges(edges, root, sid, "before", a)
            bound(used == check_edges(edges, root, sid, "after", b))
            selected = proof if a["operations"] and b["operations"] else bypasses
            selected[sid] = dict(before=a, after=b, verified_edges=used)
        except DECLINE:
            continue
    return proof, bypasses


class Dispatch(transfer_dispatch.Experiment):
    """Keep the original finite grammar, graph upgrade and build_index verifier."""

    def analyze(self, request, **settings):
        policy, driver = self.parent, self.parent.parent
        self.request = policy.request = driver.request = request
        report = driver.parent.analyze(request, **settings)
        self.optimized = False
        self.checks = []
        if not settings.get("reexports", True):
            for run in (driver, policy, self):
                run.proof, run.bypasses = {}, {}
            return report
        filtered = (
            clients(request, report)
            if any(k.endswith(async_dispatch.TARGET) for k in report.changed)
            else report
        )
        if filtered is not report:
            self.optimized = True
            self.checks.append((async_dispatch, report.model_copy(), (driver.version,)))
        driver.proof, driver.bypasses = async_dispatch.bilateral(request, filtered, driver.version)
        if driver.proof:
            async_dispatch.upgrade(report, driver.proof)
        scopes = prepare(request, report, self.version, self.slices)
        for engine, module, args in (
            (policy, retry_policy, ()),
            (self, transfer_dispatch, (self.slices, self.version)),
        ):
            if scopes:
                self.optimized = True
                self.checks.append((module, report.model_copy(), args))
                answers = resolve(scopes, report, transfer=self if engine is self else None)
            elif engine is self:
                answers = module.bilateral(request, report, *args, policy)
            else:
                answers = (
                    module.bilateral(request, report) if policy.version == (3, 10) else ({}, {})
                )
            engine.proof, engine.bypasses = answers
            if engine.proof:
                module.upgrade(report, engine.proof)
        return report

    def validate(self):
        engines = {
            async_dispatch: self.parent.parent,
            retry_policy: self.parent,
            transfer_dispatch: self,
        }
        for module, prior, args in self.checks:
            engine = engines[module]
            expected = module.bilateral(self.request, prior, *args)
            require(
                canonical_hash(expected) == canonical_hash((engine.proof, engine.bypasses)),
                "Retry preparation drift",
            )


class HTTP(http_dispatch.Experiment):
    """The frozen HTTP layer creates its policy parent in analyze. Supply it locally."""

    def analyze(self, request, **settings):
        if not all(
            settings.get(name, True)
            for name in (
                "reexports",
                "fixtures",
                "variadic",
                "parameter_rows",
                "runtime_imports",
                "pytest_registration",
            )
        ):
            return super().analyze(request, **settings)
        self.enabled = True
        self.pair = request
        self.parent = policy_transfer.Experiment(self.metadata)
        self.parent.parent = Dispatch(self.metadata)
        self.parent.frozen = self.parent.parent.parent
        old = self.previous = self.parent.analyze(request, **settings)
        self.unsupported = {}
        self.setup = http_dispatch.http_setup.prove(request, old, self.metadata, self.unsupported)
        self.response = http_dispatch.http_response.prove(request, old, self.metadata)
        notes = http_dispatch.http_exits.diagnose(request, old)
        self.ledger = http_dispatch.http_exits.decide(request, old, notes, self.metadata)
        self.report, self.added = http_dispatch.changes(old, self.setup, self.response, self.ledger)
        self.order = http_dispatch.impact_metrics.order(
            http_dispatch.witnesses(self.report), self.parent.proof | self.setup, self.response
        )
        return self.report

    def validate(self):
        if self.enabled:
            self.parent.parent.validate()
        super().validate()


class Scope(scope_safety.Experiment):
    def analyze(self, pair, **opts):
        # Keep the unmodified historical path for every other source shape.
        suffixes = tuple(
            target.partition("::")[0] for target in (policy_library.TARGET, async_dispatch.TARGET)
        )
        if len(pair.head.files) > 64 or not any(
            path.endswith(suffixes) and pair.base.files.get(path) != source
            for path, source in pair.head.files.items()
        ):
            return super().analyze(pair, **opts)
        self.parent = HTTP(self.metadata)
        original = self.parent.analyze(pair, **opts)
        ledger, self.repairs = scope_engine.inspect(
            pair, original, enabled=self.parent.enabled, cold=self.cold
        )
        self.ledger = scope_safety.review(pair, ledger)
        self.report, self.orders = scope_engine.project(self.parent, self.ledger, self.repairs)
        return self.report


def scope(parent):
    return package_layer(parent).parent


def package_layer(parent):
    layer = parent.reference
    for _ in range(8):
        if isinstance(layer, package_engine.Experiment):
            return layer
        layer = layer.parent
    raise ValueError("Unsupported historical engine topology")


class Parent(lifecycle_engine.Parent):
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        super().__init__(metadata, capture=capture, signatures=signatures, cold=cold)
        package = package_layer(self)
        require(type(package.parent) is scope_safety.Experiment, "Changed scope contract")
        package.parent = Scope(metadata, cold=cold)


class Experiment(lifecycle_engine.Experiment):
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        self.parent = Parent(metadata, capture=capture, signatures=signatures, cold=cold)
        self.extra = (capture or {}).get("review_data", {"base": {}, "head": {}})
