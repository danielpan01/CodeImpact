"""An explanation or a trade between two affected picks cannot pass the gain gate."""

from scripts.transfer_reference import REFERENCES
from scripts.transfer_replay import result
from scripts.transfer_scores import LIMITS, POOLS


def decision(cases, groups, resources):
    losses, dropped, gains = [], [], []
    applicability = {}
    for group, ids in groups.items():
        applicability[group] = {}
        for arm in (*REFERENCES, "successor"):
            proved, setup, exits = [], [], []
            for key in ids:
                case = cases[key]
                view = result(case, arm)
                affected = case["trace"]["affected"]["test"]
                if affected in view["proof"]:
                    proved.append(key)
                if any(p["before"]["outcome"] == "setup" for p in view["proof"].values()):
                    setup.append(key)
                if view["exits"] or view["bypasses"]:
                    exits.append(key)
            applicability[group][arm] = dict(
                eligible=len(ids),
                traced_positive=proved,
                independent_setup=setup,
                exit_recorded=exits,
            )
    for cid, case in cases.items():
        for pool in POOLS:
            for k in LIMITS:
                new = result(case, "successor")["pools"][pool][k]
                delta = {}
                for name in REFERENCES:
                    old = result(case, name)["pools"][pool][k]
                    delta[name] = len(new["affected_picks"]) - len(old["affected_picks"])
                    if delta[name] < 0:
                        losses.append([cid, pool, k, name, delta[name]])
                    if k == "all":
                        missing = [
                            s
                            for s in old["picks"]
                            if s not in new["picks"] and case["labels"][s] != "unaffected"
                        ]
                        if missing:
                            dropped.append([cid, pool, name, missing])
                if all(n > 0 for n in delta.values()):
                    gains.append(dict(case=cid, pool=pool, budget=k, delta=delta))
    fresh = [g for g in gains if g["case"] in groups["b"]]
    blockers = []
    if not groups["b"]:
        blockers.append("No eligible Group B pair")
    elif not fresh:
        blockers.append("No Group B affected gain over all three references")
    if dropped:
        blockers.append("Lost protected selection")
    if losses:
        blockers.append("Affected coverage loss")
    if not all(r["passed"] for r in resources.values()):
        blockers.append("Resource budget exceeded")
    return dict(
        applicability=applicability,
        protected_losses=dropped,
        affected_losses=losses,
        gains=gains,
        fresh_gains=fresh,
        blockers=blockers,
        promote=not blockers,
    )
