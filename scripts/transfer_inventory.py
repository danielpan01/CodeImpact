"""Read-only error inventory at the frozen policy and archived budget boundaries."""

import hashlib
import json
from collections import Counter

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_retry_policy as policy
from scripts.evaluate_formatter_exports import receipt

DATA = budget.ROOT / "datasets/policy-transfer-v1"
POOLS = ("whole_head", "unchanged")
STAGES = {"backoff_limits": "retry-wrappers-v1", "backoff_giveup": "returned-wrappers-v1"}


def diagnose(cid, case):
    """Classify evidence gaps without treating a module path as a failed binding."""
    stages = {}
    if cid in STAGES:
        labels = budget.read(DATA.parent / STAGES[cid], "labels.json")["fresh"][cid]
        stages = {s: r["stage"] for s, r in labels.items() if r["label"] == "affected"}
    reasons = {}
    for sid, witness in case["witnesses"].items():
        if witness["kind"] in {"resolved", "direct"}:
            reason = "rank_only"
        elif stages.get(sid) == "setup_only":
            reason = "later_bypassed_setup_unproved"
        elif cid == "aioretry_policy" and sid.split("::")[-1] in {
            "test_recursive",
            "test_retry_policy_on_exceptions",
        }:
            reason = "unresolved_receiver"
        else:
            reason = "operation_unproved"
        reasons[sid] = reason
    return reasons


def pool(case, labels, reasons, name, fixed):
    group = labels if name == "whole_head" else {s: v for s, v in labels.items() if s not in fixed}
    rows = {s: w for s, w in case["witnesses"].items() if s in group}
    ordered = sorted(rows, key=lambda sid: (-rows[sid]["score"], sid))
    views = {}
    for limit in budget.BUDGETS:
        k = str(limit)
        picks = ordered[:limit]
        scores = budget.score_picks(group, picks, limit)
        missed = scores["missed_affected"]
        refs = {}
        if "vs_shipped" in case:
            for label, ref in (("shipped", "vs_shipped"), ("async", "vs_previous")):
                view = case[ref][name]
                arm = view.get("candidate", view.get("both"))
                require(arm["budgets"][k] == scores, "Frozen rank or label drift")
                refs[label] = view.get("baseline", arm)["budgets"][k]["picks"]
        else:
            if name == "unchanged":
                require(case["budgets"][k]["combined"] == scores, "Archive drift")
            refs["resolved"] = [s for s in ordered if rows[s]["kind"] in {"resolved", "direct"}][
                :limit
            ]
        row = {
            "missed": {s: reasons.get(s, "unselected") for s in missed},
            "unaffected": scores["unnecessary_picks"],
            "uncertain": scores["uncertain_picks"],
        }
        for ref, prior in refs.items():
            if prior == picks:
                continue
            entered = [s for s in picks if s not in prior and group[s] == "affected"]
            displaced = [s for s in prior if s in missed]
            if displaced or entered:
                row[ref] = {
                    "affected_displaced": displaced,
                    "affected_entered": entered,
                    "slot_change": len(entered) - len(displaced),
                }
        views[k] = row
    return views


def summarize(cases):
    totals = {}
    for name in POOLS:
        totals[name] = {}
        for limit in budget.BUDGETS:
            k = str(limit)
            counts = Counter(missed=0, unaffected=0, uncertain=0)
            for case in cases.values():
                view = case.get(name, case.get("both"))[k]
                for key in ("missed", "unaffected", "uncertain"):
                    counts[key] += len(view[key])
                counts.update(view["missed"].values())
            totals[name][k] = dict(counts)
    return totals


def inventory(raw, digest):
    require(hashlib.sha256(raw).hexdigest() == digest, "Historical inventory input drift")
    cases = {}
    for cid, case in json.loads(raw)["cases"].items():
        if "vs_shipped" in case:
            labels = case["vs_shipped"]["labels"]
            direct = case["direct"]
        else:
            direct = case["direct_edits"]
            labels = case["unchanged_labels"] | {s: r["label"] for s, r in direct.items()}
        reasons = diagnose(cid, case)
        views = {name: pool(case, labels, reasons, name, direct) for name in POOLS}
        cases[cid] = (
            views if views["whole_head"] != views["unchanged"] else {"both": views["unchanged"]}
        )
    return {"cases": cases, "totals": summarize(cases), "receipt_sha256": digest}


def build():
    return {
        "retry_policy": inventory(
            receipt(policy.DATA, policy.FIRST_SIZE, policy.FIRST), policy.FIRST
        ),
        "fixed_budget": inventory(
            budget.safe_file(budget.DIRECTORY, "first-result.json").read_bytes(), budget.FIRST
        ),
    }


def encoded():
    return (json.dumps(build(), sort_keys=True, separators=(",", ":")) + "\n").encode()


def verify():
    result = encoded()
    require(budget.safe_file(DATA, "inventory.json").read_bytes() == result, "Inventory drift")
    return hashlib.sha256(result).hexdigest()


if __name__ == "__main__":
    print(verify())
