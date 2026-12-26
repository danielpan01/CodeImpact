"""Population-first scoring and frozen release criteria. Never used in prediction."""

from collections import Counter
from itertools import product

from scripts import semantic_metrics as prior
from scripts.lifecycle_engine import ARMS as SUCCESSORS
from scripts.lifecycle_engine import applies
from scripts.transfer_scores import LIMITS, POOLS

REFERENCES = (*prior.REFERENCES, "semantic")
ARMS = (*REFERENCES, *SUCCESSORS)
PRIMARY = ("shipped", "receivers", "semantic", "source", "combined")


def view(case, arm, sid):
    if arm not in SUCCESSORS:
        raise ValueError("Only successor evidence is available in this projection")
    row = case["lifecycle"].get(sid)
    use = row and applies(arm, row)
    note = row if use else None
    if use and row["action"] == "remove":
        return None, case["withheld"][sid], row, case["prior"]["edges"]
    eligible = sid in case["orders"][arm]
    origin = (
        case
        if arm in ("combined", "priority", "evidence", "dependencies")
        or use
        and row["action"] != "retain"
        else case["prior"]
    )
    return (origin["witnesses"].get(sid) if eligible else None, None, note, origin["edges"])


def category(case, arm, sid):
    if arm in REFERENCES:
        return prior.category(case["prior"], "combined" if arm == "semantic" else arm, sid)
    w, _, note, _ = view(case, arm, sid)
    if note and note["action"] in ("upgrade", "add"):
        return "conditional" if note.get("contract") else "lifecycle"
    old = case["prior"]["witnesses"].get(sid)
    if w and old and (w == old or w | {"score": old["score"]} == old):
        return prior.category(case["prior"], "combined", sid)
    return w["kind"] if w else "unavailable"


def score(case, arm, pool, k, *, verify=False):
    # Use the same arithmetic and independent pick check without looking up
    # similarly named historical arms. Evidence identity is computed separately.
    k = str(k)
    base = dict(
        labels=case["labels"], direct=case["direct"], orders={"shipped": case["orders"][arm]}
    )
    result = prior.score(base, "shipped", pool, k, verify=verify)
    result["evidence"] = dict(Counter(category(case, arm, s) for s in result["picks"]))
    result["uncertain_omitted"] = result["uncertain"] - result["uncertain_selected"]
    result["unclassified_omitted"] = result["unclassified"] - result["unclassified_selected"]
    result["reduction"] = prior.ratio(result["eligible"] - result["selected"], result["eligible"])
    return result


def compare(case, ref, arm, pool, k):
    a, b = [score(case, name, pool, k) for name in (ref, arm)]
    old, new = a["picks"], b["picks"]
    ranks = {s: i for i, s in enumerate(old, 1)}
    retained = [s for s in new if s in ranks]
    removed = [s for s in old if s not in case["orders"][arm]]
    lost = sorted(set(a["affected_picks"]) - set(b["affected_picks"]))
    return dict(
        entered=[s for s in new if s not in ranks],
        removed=removed,
        retained=retained,
        displaced=[s for s in old if s not in new and s not in removed],
        moved={s: [ranks[s], i] for i, s in enumerate(new, 1) if s in ranks and i != ranks[s]},
        evidence={
            s: [category(case, ref, s), category(case, arm, s)]
            for s in retained
            if category(case, ref, s) != category(case, arm, s)
        },
        recovered=sorted(set(b["affected_picks"]) - set(a["affected_picks"])),
        affected_lost=lost,
        precision_win=k == "all" and a["fp"] > b["fp"] and not lost,
        affected_delta=b["tp"] - a["tp"],
    )


def decision(cases, resources):
    gains, protected, regressions, weaker, restored, wins = [], [], [], [], [], []
    for cid, c in sorted(cases.items()):
        final = set(c["orders"]["combined"])
        weaker.extend([cid, *item] for item in c["prior"].get("weaker", []))
        for s in sorted(final & c["prior"]["witnesses"].keys()):
            a, b = c["prior"]["witnesses"][s], c["witnesses"][s]
            if a["kind"] not in {"conservative", "mixed"} and any(
                a[k] != b[k] for k in ("kind", "path_revision", "evidence_path", "evidence_edges")
            ):
                weaker.append([cid, "semantic", s])
        restored.extend([cid, s] for _, s in c["prior"].get("prior_exclusions", []) if s in final)
        for ref in REFERENCES:
            before = set(c["orders"][ref])
            lost = sorted(s for s in before - final if c["labels"][s] != "unaffected")
            if lost:
                protected.append([cid, ref, lost])
            for s in sorted(before & final):
                if category(c, ref, s) in {"resolved", "direct", "prior operation"} and category(
                    c, "combined", s
                ) in {"conservative", "unavailable", "mixed"}:
                    weaker.append([cid, ref, s])
        for pool, k in product(POOLS, LIMITS):
            b = score(c, "combined", pool, k)
            changes = {}
            for ref in REFERENCES:
                a = score(c, ref, pool, k)
                changes[ref] = b["tp"] - a["tp"]
                if (
                    k == "all"
                    and b["fp"] < a["fp"]
                    and set(a["affected_picks"]) <= set(b["affected_picks"])
                ):
                    wins.append([cid, pool, ref, a["fp"] - b["fp"]])
            if min(changes.values()) < 0:
                regressions.append([cid, pool, k, changes])
            if c["population"] in prior.FRESH and min(changes.values()) > 0:
                gains.append([cid, pool, k, changes])
    return dict(
        strict_fresh_gains=gains,
        protected_losses=protected,
        affected_count_regressions=regressions,
        precise_regressions=weaker,
        restored=restored,
        resources_pass=resources,
        precision_wins=wins,
        eligible_for_review=bool(
            gains and resources and not (protected or regressions or weaker or restored)
        ),
    )
