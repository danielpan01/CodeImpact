"""Independent source and order checks. Do not import the Relay arm builder or scorer."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import (
    operation_arms,
    recount_compass,
    relay_delivery_check,
    relay_identity_check,
    relay_receiver_check,
)
from scripts.operation_record import digest
from scripts.scope_study import serialize


def check_orders(row):
    try:
        prior = row["prior"]
        d = prior["orders"]
        before = d["combined"]
        added = row["delivery"]
        blocked = set(before + prior["direct"] + row["withdrawn"]) | set(prior["vetos"])
        if not set(added) <= set(prior["discovered"]) - blocked:
            return False
        if not all(
            p["test"] == s and p["adapter"] in {"django", "pyramid"} and p["conditions"]
            for s, p in added.items()
        ):
            return False
        django = before + sorted(s for s, p in added.items() if p["adapter"] == "django")
        pyramid = before + sorted(s for s, p in added.items() if p["adapter"] == "pyramid")
        expected = {"shipped": d["shipped"], "isolated": d["isolated"]}
        for arm in ("identity", "receiver", "compass", "shared", "optimized", "without_delivery"):
            expected[arm] = before
        for arm in (
            "delivery",
            "combined",
            "without_receiver",
            "without_optimization",
            "without_identity",
        ):
            expected[arm] = before + sorted(added)
        expected.update(
            django=django, pyramid=pyramid, without_django=pyramid, without_pyramid=django
        )
        return serialize(row["orders"]) == serialize(expected)
    except (TypeError, ValueError, KeyError):
        return False


def audit(c, case, prior, extra, target):
    require(
        check_orders(case) and serialize(prior) == serialize(case["prior"]), "Order or parent drift"
    )
    require(sorted(c.inputs["withdrawn"]) == case["withdrawn"], "Withdrawn test drift")
    require(not set(c.inputs["parent"]) & case["delivery"].keys(), "Parent withdrawal reinstated")
    for proof in case["delivery"].values():
        require(
            relay_delivery_check.verify(c.base, c.head, c.inputs["settings"], proof),
            "Invalid request proof",
        )
    require(
        relay_receiver_check.verify(c.base, c.head, prior["discovered"], case["receiver"]),
        "Invalid receiver report",
    )
    require(case["identities"].keys() == prior["reach"].keys(), "Missing attribution")
    claims = c.former | extra
    require(case["sources"] == [digest(c.base), digest(c.head)], "Source drift")
    for sid, item in case["identities"].items():
        previous = claims.get(sid, {})
        proof = previous.get("record")
        require(item["record"]["proof"] == digest(proof), "Detached proof")
        if item["verified"] is True:
            require(
                proof
                and proof["test"] == sid
                and not previous["open"]
                and "refused" not in previous
                and relay_identity_check.verify(
                    c.base,
                    c.head,
                    proof,
                    target,
                    item["record"],
                    test_files={x.partition("::")[0] for x in prior["discovered"]},
                    direct=prior["direct"],
                ),
                "Invalid operation identity",
            )
        else:
            require(
                item["verified"] is False
                and item["record"]["finding"] in {"ambiguous", "insufficient"},
                "Unverified positive",
            )
    for sid, answer in case["avoidance"].items():
        claim = claims[sid]
        proof = claim["record"]
        require(
            answer
            == dict(
                finding="verified avoidance",
                proof=digest(proof),
                guard=digest(prior["vetos"][sid]["record"]),
            )
            and proof["claim"] == "avoid"
            and proof["test"] == sid
            and "refused" not in claim
            and not claim["open"]
            and operation_arms.confirm(c.base, c.head, proof, operation_arms.checkers()) is None,
            "Invalid avoidance proof",
        )
        require(
            prior["vetos"][sid]["accepted"] is True
            and sid not in prior["reach"]
            and sid not in prior["orders"]["combined"],
            "Contradictory avoidance",
        )


def evidence(row, arm, chosen):
    """Count the reasons enabled by this arm independently of the ranking builder."""
    prior = row["prior"]
    precise = set() if arm == "all" else set(prior["direct"])
    kinds = prior["shipped_kinds"] if arm == "shipped" else {}
    requests = set()
    conditional = set()
    indexed = 0
    if arm not in {"all", "edited", "shipped"}:
        kinds = prior["kinds"]
        precise.update(prior["reach"])
        conditional.update(s for s, t in prior["reach"].items() if t == "conditional")
        if arm != "isolated":
            precise.update(prior["proofs"])
            conditional.update(prior["proofs"])
        for sid in chosen.intersection(row["delivery"]):
            adapter = row["delivery"][sid]["adapter"]
            if (
                arm
                in {
                    "combined",
                    "delivery",
                    "without_identity",
                    "without_receiver",
                    "without_optimization",
                }
                or arm == adapter
                or (arm, adapter) in {("without_django", "pyramid"), ("without_pyramid", "django")}
            ):
                requests.add(sid)
        if arm in {"combined", "identity"} or (
            arm.startswith("without_") and arm != "without_identity"
        ):
            indexed = sum(
                row["identities"][s]["verified"] is True
                for s in chosen.intersection(row["identities"])
            )
    return dict(
        request=len(requests),
        conditional=len(chosen.intersection(conditional) | requests),
        certified=len(chosen.intersection(precise) | requests),
        fallback=sum(kinds.get(s) == "conservative" for s in chosen - precise - requests),
        indexed=indexed,
    )


def recount(cases, frames, scores, draft="first"):
    projection = {cid: r["prior"] | dict(orders=r["orders"]) for cid, r in cases.items()}
    labels = {cid: frames[cid]["labels"][draft] for cid in cases}
    require(
        set(scores["tables"]) == {"unchanged", "whole", "edited"}
        and all(set(cuts) == {"1", "3", "5", "10", "all"} for cuts in scores["tables"].values()),
        "Missing pool or budget",
    )
    require(
        all(
            set(values.values()) <= {"affected", "unaffected", "uncertain", "unclassified"}
            for values in labels.values()
        ),
        "Unknown judgment",
    )
    tables = recount_compass.compare(projection, labels, scores["tables"])
    losses = []
    refs = {"shipped", "isolated", "compass"}
    for pool, group in scores["tables"].items():
        for cut, arms in group.items():
            counts = defaultdict(Counter)
            for cid, row in cases.items():
                whole = set(row["prior"]["discovered"])
                direct = set(row["prior"]["direct"])
                valid = {"whole": whole, "unchanged": whole - direct, "edited": direct}[pool]
                eligible = Counter(labels[cid][s] for s in valid)
                orders = row["orders"] | dict(all=sorted(whole), edited=sorted(direct))
                selected = {}
                for arm, ids in orders.items():
                    ranked = [s for s in ids if s in valid]
                    chosen = selected[arm] = set(ranked if cut == "all" else ranked[: int(cut)])
                    counts[arm].update(evidence(row, arm, chosen))
                    counts[arm].update(
                        cases=1, disputed=eligible["uncertain"], unknown=eligible["unclassified"]
                    )
                for ref in refs:
                    missing = defaultdict(list)
                    for arm in sorted(row["orders"].keys() - refs):
                        for sid in selected[ref] - selected[arm]:
                            if labels[cid][sid] != "unaffected":
                                missing[sid].append(arm)
                    for sid, lost in missing.items():
                        losses.append(
                            dict(
                                case=cid,
                                project=frames[cid]["family"],
                                pool=pool,
                                cut=cut,
                                reference=ref,
                                test=sid,
                                label=labels[cid][sid],
                                arms=lost,
                            )
                        )
            for arm, entry in arms.items():
                for key, value in counts[arm].items():
                    require(entry["counts"].get(key) == value, f"{arm} {key} drift")
                c = entry["counts"]
                n, selected_count = c["tests"], c["selected"]
                for key, num, den in (
                    ("specificity", c["tn"], c["tn"] + c["fp"]),
                    ("fpr", c["fp"], c["tn"] + c["fp"]),
                    ("fnr", c["fn"], c["tp"] + c["fn"]),
                    ("selection", selected_count, n),
                    ("reduction", n - selected_count, n),
                    ("utilization", selected_count, c["capacity"]),
                    ("coverage", c["certified"], selected_count),
                    ("fallback_rate", c["fallback"], selected_count),
                ):
                    require(entry["micro"][key] == (num / den if den else None), f"{key} drift")
    require(
        sorted(map(serialize, scores["protected_losses"])) == sorted(map(serialize, losses)),
        "Protected losses drift",
    )
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("reports/relay/report.json"))
    args = parser.parse_args()
    from scripts.relay_inputs import annotations, development, target

    report = json.loads(args.report.read_bytes())
    batch, frames, groups = development(False)
    require(report["cases"].keys() == batch.keys(), "Missing case")
    addresses = annotations()
    for cid, (change, prior, extra) in batch.items():
        audit(change, report["cases"][cid], prior, extra, target(cid, addresses))
    for group, ids in groups.items():
        rows = {k: report["cases"][k] for k in ids}
        print(group, recount(rows, frames, report["scores"][group]))


if __name__ == "__main__":
    main()
