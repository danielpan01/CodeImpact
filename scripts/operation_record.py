"""Turn finished proofs into plain records that a second implementation can check."""

import hashlib
import json

from scripts.operation_contract import TIERS, VERSION
from scripts.operation_engine import symbol
from scripts.operation_targets import span

SIDES = ("base", "head")
RUNNER = [0, 0, 0, 0]


def digest(snapshot):
    text = json.dumps(snapshot, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def chain(trace):
    """Active project functions from the runner's call to the arrival."""
    out = []
    for fn, node, origin in trace.chain:
        known = origin and hasattr(node, "lineno")
        out.append([origin if known else "", list(span(node)) if known else RUNNER, symbol(fn)])
    return out


def arrivals(scripts):
    out = []
    for trace in scripts.values():
        if trace.outcome == "reached":
            mark = trace.mark
            entry = dict(
                kind=mark.kind, symbol=mark.symbol, span=list(mark.span), chain=chain(trace)
            )
            if entry not in out:
                out.append(entry)
    return out


def reach(sources, test, proof):
    """Record of a proof that `prove` returned. `sources` are the digests of both snapshots."""
    assumed, sides = set(), {}
    for name, source in zip(SIDES, sources, strict=True):
        scripts = proof[name]
        aside = [t for t in scripts.values() if t.outcome == "raised"]
        assumed |= {tuple(k) for t in scripts.values() for k in t.assumed}
        assumed |= {("baseline", t.reason) for t in aside}
        sides[name] = dict(
            source=source, arrivals=arrivals(scripts), scripts=len(scripts), aside=len(aside)
        )
    rows = max(t.rows for t in proof[SIDES[0]].values())
    loose = any(kind == "baseline" for kind, _ in assumed)
    return dict(
        version=VERSION,
        claim="reach",
        test=test,
        tier="conditional" if loose else "confirmed",
        row=proof["row"],
        rows=rows,
        **sides,
        assumptions=sorted(map(list, assumed)),
    )


def tier(assumed):
    kinds = {kind for kind, _ in assumed}
    if kinds & {"external", "opaque", "plugin", "decorator"}:
        return TIERS[2]
    return TIERS[1] if "dependency" in kinds else TIERS[0]


def avoid(sources, test, verdict):
    """Record of a verdict without open obligations."""
    assert not verdict.failed
    level, sides = tier(verdict.assumed), {}
    for i, (name, source) in enumerate(zip(SIDES, sources, strict=True)):
        sides[name] = dict(
            source=source,
            rows=verdict.rows[i],
            scripts=verdict.scripts[i],
            entered=sorted(f"{path}::{qual}" for path, qual in verdict.entered[i]),
            loaded=sorted(verdict.loaded[i]),
            inert=[dict(symbol=s, span=list(where)) for s, where in sorted(verdict.inert[i])],
            exposed=sorted(
                f"{path}::{qual or '<module>'}" for kind, path, qual in verdict.exposed[i]
            ),
        )
    assumed = [list(k) for k in verdict.assumed]
    if level == TIERS[2]:
        assumed.append(["isolation", "outside operations"])
    return dict(
        version=VERSION, claim="avoid", test=test, tier=level, **sides, assumptions=sorted(assumed)
    )


def mechanism(proof):
    """Which part of the engine a reach proof needs, for the study tables only."""
    called = [e[0] for t in proof["head"].values() if t.outcome == "reached" for e in t.chain[1:]]
    applied = any(f.outer.kind != "module" or f.qual.endswith("__call__") for f in called)
    return "application" if applied else "entry"
