"""Recount four formerly empty queues without modifying the frozen engines."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import join_reach, join_reach_check

DATA = Path(__file__).resolve().parents[1] / "datasets"
HORIZON = DATA / "horizon-v1"
SCREEN = HORIZON / "screen"
REFERENCE = "36bf82aceade8ecadd2e0011d9e2ca105996ea2dd3758fc26856fa2bb0bf5665"
FIRST = "db2597d8828c7048acc109cb7f43c7502e2e3121d7eab3d7c3da7ef4265396c4"
SECOND = "3a64d0d507309996352c6ee34581211d73990991c1d6e466b3cb7113f781c46a"
PARENTS = {
    "prism": "a507a196e5c0de50f0b5c8fc75c07a9c56fef499837cb760ea401b965bb0e8c5",
    "compass": "287c5427210299489b5428d02e8d240590545621b67834b6ffd925940fef0d42",
}
ARMS = ("shipped", "prism", "compass", "literal", "conditional")
BUDGETS = (1, 3, 5, 10, None)


def read(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"Different input: {path.name}")
    return json.loads(raw)


def check_parent(path, name, reference, first):
    rows = read(path, PARENTS[name])["cases"]
    for cid, saved in reference.items():
        case, original = rows[cid], first[cid]
        require(case["orders"]["combined"] == saved[name], "Changed queue")
        require(case["direct"] == original["direct"], "Different direct edits")
        require(case["orders"]["shipped"] == original["orders"]["shipped"], "Different baseline")
        if name == "prism":
            require(
                case["labels"] == original["labels"]
                and case["inputs_sha256"] == original["inputs_sha256"],
                "Different comparison",
            )
            require(
                not case["vetoes"] and case["orders"]["source"] == case["direct"],
                "Review source-only outcomes",
            )
        else:
            require(
                case["discovered"] == sorted(original["labels"]) and not case["vetos"],
                "Review discovery or vetoes",
            )


def project(original, saved, claims):
    direct = original["direct"]
    orders = {
        "shipped": original["orders"]["shipped"],
        "prism": saved["prism"],
        "compass": saved["compass"],
    }
    require(
        orders["shipped"] == original["orders"]["combined"] == direct,
        "Expected a formerly empty unchanged queue",
    )
    before = orders["compass"]
    previous = original["reference"]
    protected = previous["reference"]
    blocked = set(before).union(
        original["decisions"],
        previous["invalid"],
        previous["decisions"],
        protected["withdrawn"],
        protected["prior_exclusions"],
        protected["decisions"],
    )
    require(blocked.isdisjoint(claims), "Existing decision")
    # Never displace a literal witness with a generated example.
    orders["literal"] = before + sorted(
        s for s, row in claims.items() if not row["inputs"]["example"]
    )
    orders["conditional"] = orders["literal"] + sorted(
        s for s, row in claims.items() if row["inputs"]["example"]
    )
    prior = []
    for arm in ARMS:
        order = orders[arm]
        require(
            len(order) == len(set(order)) and set(order) <= original["labels"].keys(),
            "Duplicate or undiscovered test",
        )
        require(order[: len(prior)] == prior, "Lost parent rank")
        prior = order
    return orders


def measure(rows, labels):
    totals = {}
    for arm in ARMS:
        scores = {}
        for limit in BUDGETS:
            counts = Counter()
            for cid, row in rows.items():
                pool = {s: v for s, v in labels[cid].items() if s not in row["direct"]}
                queue = [s for s in row["orders"][arm] if s in pool][:limit]
                for sid, label in pool.items():
                    counts[label + ("_picked" if sid in queue else "_omitted")] += 1
            scores[str(limit) if limit else "all"] = dict(
                tp=counts["affected_picked"],
                fp=counts["unaffected_picked"],
                fn=counts["affected_omitted"],
                tn=counts["unaffected_omitted"],
                uncertain=counts["uncertain_picked"],
                uncertain_omitted=counts["uncertain_omitted"],
            )
        totals[arm] = scores
    return totals


def replay(*, prism=None, compass=None, reverse=False):
    reference = read(DATA / "missed-tests-v1" / "orders.json", REFERENCE)
    first = read(HORIZON / "fresh-first.json", FIRST)["cases"]
    for name, path in (("prism", prism), ("compass", compass)):
        if path is not None:
            check_parent(path, name, reference, first)
    rows = {}
    for cid in sorted(reference, reverse=reverse):
        saved, original = reference[cid], first[cid]
        archive = read(SCREEN / (cid + ".json"), saved["sha256"])
        require(
            archive["id"] == cid and archive["repository"] == original["repository"],
            "Different source",
        )
        pair = archive["inputs"]
        if reverse:
            for snapshot in pair.values():
                snapshot["files"] = dict(reversed(snapshot["files"].items()))
        claims = join_reach.propose(pair)
        if cid == "horizon_005":
            join_reach_check.check(pair, claims)
        else:
            require(not claims, "Unreviewed evidence")
        rows[cid] = dict(
            repository=archive["repository"],
            direct=original["direct"],
            orders=project(original, saved, claims),
            claims=claims,
        )
    primary = {cid: first[cid]["labels"] for cid in rows}
    second = read(SCREEN / "second.json", SECOND)["cases"]
    alternate = {cid: {s: item["label"] for s, item in second[cid].items()} for cid in rows}
    require(all(primary[cid].keys() == alternate[cid].keys() for cid in rows), "Label inventory")
    for cid, row in rows.items():
        row["disagreements"] = {
            s: [v, alternate[cid][s]] for s, v in primary[cid].items() if v != alternate[cid][s]
        }
    return dict(
        version="missed-tests-v1",
        review="development drafts",
        parents=PARENTS,
        cases=rows,
        primary=measure(rows, primary),
        second=measure(rows, alternate),
    )


def demo(report):
    print("Four development changes • unchanged tests • source judgments only")
    print("Order          Draft A (hits, extras, misses)    Draft B")
    for arm in ARMS:
        result = []
        for key in ("primary", "second"):
            score = report[key][arm]["all"]
            result.append(f"{score['tp']:2}  {score['fp']:2}  {score['fn']:2}")
        print(f"{arm:14} {result[0]:34}{result[1]}")
    print("\nAdditional paths under library assumptions")
    for row in report["cases"].values():
        for sid, claim in sorted(row["claims"].items()):
            print(sid, "•", ", ".join(claim["assumptions"]))
            print(" ", json.dumps(claim["inputs"], sort_keys=True))
            for side in ("base", "head"):
                print(
                    " ",
                    side,
                    " → ".join(
                        f"{hop['symbol'].split('::')[-1]}:{hop['site'][0]}" for hop in claim[side]
                    ),
                )
    print("Generated examples require explicit delivery. Keep the full suite.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true", help="Include sites, decisions and budgets")
    cli.add_argument("--reverse", action="store_true")
    for name in PARENTS:
        cli.add_argument("--" + name, type=Path, help=f"Check full recorded {name} report")
    args = cli.parse_args()
    result = replay(prism=args.prism, compass=args.compass, reverse=args.reverse)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        demo(result)


if __name__ == "__main__":
    main()
