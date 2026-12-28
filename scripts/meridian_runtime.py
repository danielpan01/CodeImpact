"""Cold worker adapter for the inherited asynchronous call contract.

Only immutable, byte-identical client syntax facts survive a single use.
The two provider checks, version guards and edge resolutions remain separate.
No result of this adapter is used as a validation oracle.
"""

import json

from scripts import (
    async_dispatch as dispatch,
)
from scripts import (
    dispatch_calls,
    http_dispatch,
    policy_transfer,
    retry_policy,
    saferunner_engine,
    scope_engine,
    scope_safety,
    transfer_dispatch,
)
from scripts import (
    safeperf_engine as prior,
)
from scripts.postponed_imports import require


def common(pair, root):
    left, right = pair.base.files, pair.head.files
    if left.keys() != right.keys() or len(left) > 64 or not root.isidentifier() or root == "tests":
        return False
    varying = {root + "/constants.py", root + dispatch.TARGET.partition("::")[0]}
    return all(left[p] == right[p] for p in left if p not in varying)


def paths(pair, report, version):
    """The client scanner reads only tests, their conftest and a local helper."""
    roots = [s.removesuffix(dispatch.TARGET) for s in report.changed if s.endswith(dispatch.TARGET)]
    if (
        len(roots) != 1
        or report.removed
        or version not in dispatch.VERSIONS
        or not common(pair, roots[0])
        or len(report.recommendations) > 100
        or any(sum(map(len, s.files.values())) > 200000 for s in (pair.base, pair.head))
    ):
        return None
    root = roots[0]
    callers = [
        r.symbol
        for r in prior.clients(pair, report).recommendations
        if r.reason == scope_engine.FALLBACK
        and r.path_revision == "both"
        and r.symbol not in report.changed
        and "." not in r.symbol.split("::")[1]
    ]
    if not callers or any(not s.startswith("tests/") for s in callers):
        return None
    try:
        # The original loader checks each revision independently, even for
        # unchanged modules. No shared proof that the provider is usable.
        left, right = (dispatch.library(s, root, version) for s in (pair.base, pair.head))
    except dispatch.DECLINE:
        return None
    index = {}
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    added, skipped = {}, {}
    for sid in sorted(callers):
        path, fn = sid.split("::")
        if path not in index:
            try:
                index[path] = dispatch_calls.scope(pair.base, root, path)
            except dispatch.DECLINE:
                index[path] = None
        if not index[path]:
            continue
        try:
            # This grammar uses only the provider path to construct the syntactic
            # client chain. Rehydrate distinct argument maps for the two checks.
            require(left["provider"] == right["provider"])
            parsed = dispatch_calls.trace(
                pair.base, root, index[path], fn, dict(provider=left["provider"])
            )
            wire = json.dumps(parsed, allow_nan=False)
            a = left | json.loads(wire)
            b = right | json.loads(wire)
            require(
                bool(a["guard"]) != bool(b["guard"]) and a["path"][-1] == root + dispatch.TARGET
            )
            require(not set(a["path"][:-1]).intersection(report.changed))
            start = ([sid] + a["path"])[-2]
            require((start, root + dispatch.TARGET, "call") not in edges)
            first = dispatch.verify(edges, root, sid, "before", a)
            second = dispatch.verify(edges, root, sid, "after", b)
            out = added if a["loop_keyword"] != b["loop_keyword"] else skipped
            out[sid] = dict(
                before=a,
                after=b,
                binding_edges=dict(before=first, after=second),
                verified_edges=sorted(set(first + second)),
            )
        except dispatch.DECLINE:
            continue
    return added, skipped


class Dispatch(prior.Dispatch):
    def analyze(self, request, **settings):
        policy, driver = self.parent, self.parent.parent
        self.request = policy.request = driver.request = request
        report = driver.parent.analyze(request, **settings)
        self.checks = [(dispatch, report.model_copy(), (driver.version,))]
        result = paths(request, report, driver.version)
        self.optimized = result is not None
        driver.proof, driver.bypasses = result or dispatch.bilateral(
            request, report, driver.version
        )
        if driver.proof:
            dispatch.upgrade(report, driver.proof)
        policy.proof, policy.bypasses = (
            retry_policy.bilateral(request, report) if policy.version == (3, 10) else ({}, {})
        )
        if policy.proof:
            retry_policy.upgrade(report, policy.proof)
        self.proof, self.bypasses = transfer_dispatch.bilateral(
            request, report, self.slices, self.version, policy
        )
        if self.proof:
            transfer_dispatch.upgrade(report, self.proof)
        return report


class Scope(prior.Scope):
    """Use a private parent, since the frozen HTTP adapter constructs its own."""

    def analyze(self, pair, **opts):
        provider = dispatch.TARGET.partition("::")[0]
        if not all(
            opts.get(k, True)
            for k in (
                "reexports",
                "fixtures",
                "variadic",
                "parameter_rows",
                "runtime_imports",
                "pytest_registration",
            )
        ) or not any(
            p.endswith(provider)
            and pair.base.files.get(p) != source
            and common(pair, p.removesuffix(provider))
            for p, source in pair.head.files.items()
        ):
            return super().analyze(pair, **opts)
        http = self.parent = prior.HTTP(self.metadata)
        http.pair = pair
        http.enabled = True
        http.parent = policy_transfer.Experiment(self.metadata)
        http.parent.parent = Dispatch(self.metadata)
        http.parent.frozen = http.parent.parent.parent
        old = http.previous = http.parent.analyze(pair, **opts)
        http.unsupported = {}
        http.setup = http_dispatch.http_setup.prove(pair, old, self.metadata, http.unsupported)
        http.response = http_dispatch.http_response.prove(pair, old, self.metadata)
        notes = http_dispatch.http_exits.diagnose(pair, old)
        http.ledger = http_dispatch.http_exits.decide(pair, old, notes, self.metadata)
        http.report, http.added = http_dispatch.changes(old, http.setup, http.response, http.ledger)
        http.order = http_dispatch.impact_metrics.order(
            http_dispatch.witnesses(http.report), http.parent.proof | http.setup, http.response
        )
        ledger, self.repairs = scope_engine.inspect(
            pair, http.report, enabled=http.enabled, cold=self.cold
        )
        self.ledger = scope_safety.review(pair, ledger)
        self.report, self.orders = scope_engine.project(http, self.ledger, self.repairs)
        return self.report


class Experiment(saferunner_engine.Experiment):
    def __init__(self, metadata=None, *, capture=None, signatures=None, cold=False):
        super().__init__(metadata, capture=capture, signatures=signatures, cold=cold)
        prior.package_layer(self.parent.parent).parent = Scope(metadata, cold=cold)
