"""Read-only comparison of a decision or omission at one population and review budget."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import atlas_inputs, evaluate_atlas
from scripts import atlas_metrics as metrics
from scripts.scope_study import ROOT, checked


def select(c, arm, s, pool, k):
    v = metrics.parent.score(c, arm, pool, k)
    order = c["orders"][arm]
    return dict(
        full_rank=order.index(s) + 1 if s in order else None,
        budget_rank=v["picks"].index(s) + 1 if s in v["picks"] else None,
        evidence=c["categories"][arm].get(s),
        picks=v["picks"],
        misses=v["missed_affected"],
        precision=v["precision"],
        recall=v["recall"],
        uncertain=v["uncertain_picks"],
        unclassified=v["unclassified_picks"],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key, default, options in (
        ("case", "life_fields", None),
        ("test", "", None),
        ("reference", "safe_runner", metrics.ARMS),
        ("candidate", "conditional", metrics.ARMS),
        ("pool", "unchanged", metrics.POOLS),
        ("budget", "all", metrics.LIMITS),
    ):
        p.add_argument("--" + key, default=os.environ.get(key.upper()) or default, choices=options)
    a = p.parse_args()
    report = evaluate_atlas.load()
    require(a.case in report["cases"], "Unknown case")
    c = report["cases"][a.case]
    s = a.test
    require(not s or s in c["labels"], "Use the complete case-sensitive test ID")
    rows = {arm: select(c, arm, s, a.pool, a.budget) for arm in (a.reference, a.candidate)}
    r = dict(
        repository=c["repository"],
        pool=a.pool,
        budget=a.budget,
        review=report["review"],
        comparison=rows,
        changes=metrics.parent.delta(c, a.reference, a.candidate, a.pool, a.budget),
    )
    if s:
        r.update(
            test=s,
            direct=s in c["direct"],
            judgment=c["labels"][s],
            rationale=atlas_inputs.rationale(a.case, s),
            prior=c["reference"]["witnesses"].get(s),
            obligation=c["decisions"].get(s),
            invalid=c["invalid"].get(s),
        )
        if a.case not in report["fresh"]:
            inv = json.loads(
                checked(
                    ROOT / "reports",
                    evaluate_atlas.OUTPUT["inventory"],
                    evaluate_atlas.pins()["inventory"],
                )
            )
            r["diagnostic"] = inv["cases"][a.case]["rows"].get(s)
        if not r["obligation"]:
            r["limitation"] = "No new supported operation proof recorded for this definition."
    print(json.dumps(r, sort_keys=True, indent=2))


def command():
    try:
        main()
    except (ValueError, OSError, ImportError) as exc:
        argparse.ArgumentParser(prog="compare_atlas").error(
            f"{exc}. Check the case and test IDs. Run make evaluate-atlas to rebuild local reports."
        )


if __name__ == "__main__":
    command()
