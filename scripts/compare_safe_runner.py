"""Inspect one offline decision. The dashboard import format is unchanged."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import evaluate_safe_runner as reader
from scripts import saferunner_metrics as metrics
from scripts.scope_study import ROOT, checked


def explanation(case, sid, prior, pool, k):
    def view(order, witnesses):
        eligible = [s for s in order if pool == "whole_head" or s not in case["direct"]]
        rank = eligible.index(sid) + 1 if sid in eligible else None
        return dict(
            rank=rank,
            selected=bool(rank and (k == "all" or rank <= int(k))),
            witness=witnesses.get(sid),
        )

    return dict(
        repository=case["repository"],
        symbol=sid,
        pool=pool,
        budget=k,
        review="draft",
        judgment=case["labels"][sid],
        direct=sid in case["direct"],
        reference=view(case["orders"]["lifecycle"], prior["witnesses"]),
        candidate=view(case["orders"]["combined"], case["witnesses"]),
        prior_decision=prior["lifecycle"].get(sid),
        runner=case["policies"].get(sid.partition("::")[0]),
        decision=case["decisions"].get(sid),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", default=os.getenv("CASE", "life_collector"))
    p.add_argument("--test", default=os.getenv("TEST"))
    p.add_argument("--pool", choices=metrics.POOLS, default=os.getenv("POOL", "unchanged"))
    p.add_argument("--budget", choices=metrics.LIMITS, default=os.getenv("BUDGET", "all"))
    a = p.parse_args()
    pins = reader.pins()
    report = json.loads(checked(ROOT / "reports", "safe-runner-v1.json", pins["report"]))
    require(a.case in report["cases"], "Unknown case")
    c = report["cases"][a.case]
    if a.test:
        require(a.test in c["labels"], "Unknown test")
        prior = c.get("reference")
        if prior is None:
            prior = json.loads(
                checked(ROOT / "reports", "lifecycle-flow-v1.json", report["previous"])
            )["cases"][a.case]
        value = explanation(c, a.test, prior, a.pool, a.budget)
    else:
        value = dict(
            case=a.case,
            repository=c["repository"],
            pool=a.pool,
            budget=a.budget,
            review="draft",
            lifecycle=metrics.score(c, "lifecycle", a.pool, a.budget),
            combined=metrics.score(c, "combined", a.pool, a.budget),
            changes=metrics.delta(c, "lifecycle", "combined", a.pool, a.budget),
            stops={s: v["reason"] for s, v in c["decisions"].items() if v["action"] == "retain"},
        )
    print(json.dumps(value, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
