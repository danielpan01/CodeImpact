"""Review free functions stopped at the call depth limit in the saved Compass order."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import depth_review, depth_review_check

DATA = Path(__file__).resolve().parents[1] / "datasets"
REFERENCE = DATA / "depth-review-v1" / "orders.json"
PIN = "a33d4f1707b74d51a16913a8c1f3b1eb71417ade7497fe2681a392ca59eaa2f1"
PARENTS = {
    "compass": "287c5427210299489b5428d02e8d240590545621b67834b6ffd925940fef0d42",
    "operations": "55e3c64ec9aaa623c83a58baefe364d34f31d25958683da4b2024da5c256f463",
    "meridian": "51b48352877d9e27f31e759970f4d071193ddd782e4e5a03429a65c88f2a5bb0",
}
BUDGETS = (1, 3, 5, 10, None)
MERIDIAN = DATA.parent / "reports/meridian-v1/report.json"
POOLS = ("whole", "unchanged", "edited")


def read(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"Different input: {path.name}")
    return json.loads(raw)


def stops(case):
    return [
        key
        for key in case["orders"]["combined"]
        if "." not in key.split("::")[1]
        and case["kinds"].get(key) == "conservative"
        and case["obstacles"].get(key) == ["paths", "resource ceiling", "call depth limit"]
    ]


def extract(case, previous):
    require(case["sites"]["alignment"] == "recorded", "Unaligned sites")
    base, head = ({item[0] for item in case["sites"][s]["operations"]} for s in ("base", "head"))
    require(base == head and base, "Different operation owners")
    order = case["orders"]["combined"]
    require(order == case["orders"]["shipped"] == previous["retained"], "Orders diverged")
    protected = set(case["proofs"]).union(case["reach"], case["vetos"], case["stops"])
    for key in ("ineligible", "claims", "added", "proposed", "withdrawn", "rejected"):
        protected.update(previous[key])
    protected.update(t for t in order if case["kinds"][t] != "conservative")
    return dict(
        order=order,
        direct=case["direct"],
        protected=sorted(protected),
        edits=sorted(base),
        stops=stops(case),
        sources=previous["sources"],
    )


def project(pair, report, frame):
    claims, retained = depth_review.review(pair, report, frame)
    possible = set(frame["stops"])
    require(
        claims.keys().isdisjoint(retained) and possible == claims.keys() | retained.keys(),
        "Unaccounted decision",
    )
    require(
        claims.keys().isdisjoint(set(frame["protected"]) | set(frame["direct"])), "Prior decision"
    )
    for test, evidence in claims.items():
        depth_review_check.check(pair, report, test, evidence)
    order = frame["order"]
    return dict(
        direct=frame["direct"],
        before=order,
        after=[t for t in order if t not in claims],
        withdrawals=claims,
        retained=retained,
    )


def measure(rows, judgments):
    results = {}
    for cid, row in rows.items():
        labels = judgments[cid]
        direct = set(row["direct"])
        for arm in ("before", "after"):
            order = row[arm]
            require(len(set(order)) == len(order) and set(order) <= labels.keys(), "Bad order")
        require(
            set(row["before"]) - set(row["after"]) == row["withdrawals"].keys()
            and row["after"] == [t for t in row["before"] if t not in row["withdrawals"]],
            "Unexpected removal or reorder",
        )
        require(direct.isdisjoint(row["withdrawals"]), "Lost direct edit")
        for pool in POOLS:
            universe = {t for t in labels if pool == "whole" or (t in direct) == (pool == "edited")}
            total = Counter(labels[t] for t in universe)
            require(total.keys() <= {"affected", "unaffected", "uncertain"}, "Unknown label")
            for cut in BUDGETS:
                slot = results.setdefault(pool, {}).setdefault(str(cut or "all"), {})
                for arm in ("before", "after"):
                    picks = [t for t in row[arm] if t in universe][:cut]
                    count = Counter(labels[t] for t in picks)
                    slot.setdefault(arm, Counter()).update(
                        tp=count["affected"],
                        fp=count["unaffected"],
                        uncertain=count["uncertain"],
                        fn=total["affected"] - count["affected"],
                        tn=total["unaffected"] - count["unaffected"],
                        uncertain_out=total["uncertain"] - count["uncertain"],
                    )
                    if arm == "before":
                        preserve = {t for t in picks if labels[t] != "unaffected"}
                    else:
                        require(
                            preserve.issubset(picks), f"Lost protected pick at {cid}/{pool}/{cut}"
                        )
    return results


def history(rows, reference, directory, meridian):
    compass = read(directory / "compass/report.json", PARENTS["compass"])["cases"]
    operations = read(directory / "operation-reach.json", PARENTS["operations"])["cases"]
    require({k for k, c in compass.items() if stops(c)} == rows.keys(), "Different scope")
    for cid, item in reference.items():
        require(extract(compass[cid], operations[cid]) == item["frame"], "Different parent")
    historic = read(meridian, PARENTS["meridian"])["cases"]
    require(rows.keys() <= historic.keys(), "Missing historical case")
    panel, judgments = {}, {}
    for cid, case in historic.items():
        old = compass[cid]
        labels = case["labels"]
        require(
            old["discovered"] == sorted(labels) and old["direct"] == case["direct"],
            "Historical discovery drift",
        )
        order = old["orders"]["combined"]
        panel[cid] = rows.get(
            cid, dict(before=order, after=order, direct=old["direct"], withdrawals={})
        )
        judgments[cid] = labels
    omissions = {cid: sorted(set(row["direct"]) - set(row["before"])) for cid, row in panel.items()}
    return dict(
        cases=len(panel),
        scores=measure(panel, judgments),
        prior_direct_omissions={k: v for k, v in omissions.items() if v},
    )


def replay(*, reverse=False, parents=None, meridian=MERIDIAN):
    reference = read(REFERENCE, PIN)
    rows = {}
    for cid in sorted(reference, reverse=reverse):
        saved = reference[cid]
        frame = saved["frame"]
        screen = DATA / saved["study"] / "screen"
        archive = read(screen / (cid + ".json"), saved["sha256"])
        pair = archive["inputs"]
        require(
            archive["id"] == cid
            and {s: canonical_hash(v["files"]) for s, v in pair.items()} == frame["sources"],
            "Different source pair",
        )
        if reverse:
            for snapshot in pair.values():
                snapshot["files"] = dict(reversed(snapshot["files"].items()))
        report = analyze(AnalysisRequest.model_validate(pair))
        rows[cid] = {"repository": archive["repository"], **project(pair, report, frame)}

    # No labels enter either the candidate search or the independent audit.
    labels, alternate = {}, {}
    for cid, saved in reference.items():
        screen = DATA / saved["study"] / "screen"
        original = read(screen / "annotations.json", saved["annotations"])["cases"][cid]["labels"]
        require(
            sorted(t for t, r in original.items() if r["direct_edit"]) == rows[cid]["direct"],
            "Different direct edits",
        )
        labels[cid] = {t: r["label"] for t, r in original.items()}
        if "second" in saved:
            second = read(screen / "second.json", saved["second"])["cases"][cid]
            require(original.keys() == second.keys(), "Different second inventory")
            alternate[cid] = {t: r["label"] for t, r in second.items()}
    result = dict(
        version="depth-review-v1",
        parents=PARENTS,
        cases=rows,
        scores=measure(rows, labels),
        second={cid: measure({cid: rows[cid]}, alternate) for cid in alternate},
    )
    if parents:
        result["history"] = history(rows, reference, parents, meridian)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--parents", type=Path, help="Parallel reports directory for full recount")
    parser.add_argument("--meridian", type=Path, default=MERIDIAN)
    args = parser.parse_args()
    result = replay(reverse=args.reverse, parents=args.parents, meridian=args.meridian)
    print(json.dumps(result, sort_keys=True, indent=2) if args.json else demo(result))


def demo(result):
    lines = ["Offline review • four historical changes • unchanged tests"]
    for row in result["cases"].values():
        lines.append(row["repository"])
        for t, reason in row["retained"].items():
            lines.append(f"  Keep {t.split('::')[1]} • {reason}")
        for t, proof in row["withdrawals"].items():
            lines.append(
                f"  Set aside {t.split('::')[1]} • "
                + " → ".join(proof["fallback"]["evidence_path"][1:])
            )
    for label, study in [("Reviewed", result), ("Historical", result.get("history"))]:
        if study:
            for arm, score in study["scores"]["unchanged"]["all"].items():
                lines.append(
                    f"{label} {arm}: {score['tp']} affected, {score['fp']} extras, "
                    f"{score['fn']} missed, {score['uncertain']} uncertain picks"
                )
    lines.append("Draft judgments under isolated execution assumptions. Keep required tests.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
