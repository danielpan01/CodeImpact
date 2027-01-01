"""Read-only shadow comparison. A replay receipt never grants deployment approval."""

import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.scope_study import checked, serialize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/relay-v1"
PANEL = ROOT / "datasets/relay-fresh-v1"
OUT = ROOT / "reports/relay"
ARMS = ("identity", "shared", "django", "pyramid", "delivery", "receiver", "optimized", "combined")


def review(summary):
    """A mechanism needs evidence on new projects, including individual budget losses."""
    failed = summary["failures"]
    group = summary["groups"]["pooled"]
    result = {}
    for arm in ARMS:
        reasons = ["no qualifying full-stack performance trial", "human adjudication pending"]
        if failed:
            reasons.append("incomplete observations")
        gains = []
        losses = []
        comparisons = defaultdict(list)
        if "first" in group:
            for draft in ("first", "second"):
                for item in group[draft]["protected_losses"]:
                    if arm in item["arms"]:
                        losses.append(
                            {k: v for k, v in item.items() if k != "arms"} | {"draft": draft}
                        )
            for family, case in sorted(summary["groups"].items()):
                if not family.startswith("family/") or "first" not in case:
                    continue
                for pool, by_cut in case["first"]["tables"].items():
                    for cut, arms in by_cut.items():
                        new = arms[arm]["counts"]
                        for ref in ("shipped", "isolated", "compass"):
                            old = arms[ref]["counts"]
                            if pool == "unchanged" and cut == "all":
                                comparisons[ref].append(new["tp"] - old["tp"])
                        if (
                            pool == "unchanged"
                            and cut == "all"
                            and (
                                new["tp"] > arms["compass"]["counts"]["tp"]
                                or new["fp"] < arms["compass"]["counts"]["fp"]
                            )
                        ):
                            gains.append(family.removeprefix("family/"))
        if len(gains) < 2:
            reasons.append("no replicated selection gain")
        if losses:
            reasons.append("affected, uncertain or unclassified losses against references")
        if not comparisons or not all(sum(v) > 0 for v in comparisons.values()):
            reasons.append("no strict uncapped affected gain over all references")
        if arm == "receiver":
            reasons.append("no new independently discharged withdrawal")
        if arm == "optimized":
            reasons.append("isolated worker only")
        result[arm] = dict(
            enabled=False, benefiting_projects=gains, budget_losses=losses, reasons=reasons
        )
    return result


def main():
    receipt = json.loads((DATA / "receipt.json").read_bytes())
    history = json.loads(checked(OUT, "report.json", receipt["sha256"]))
    panel = json.loads((PANEL / "receipt.json").read_bytes())
    fresh = json.loads(checked(OUT, "prospective.json", panel["scores"]))
    require(
        sha256((PANEL / "freeze.json").read_bytes()).hexdigest() == panel["freeze"],
        "New study freeze drift",
    )
    for name, sha in panel["first"].items():
        checked(PANEL / "first", name, sha)
    scores = dict(history["scores"])
    for name, v in fresh["groups"].items():
        if "first" in v and not name.startswith("family/"):
            scores[name] = v["first"]
    report = dict(
        decision=review(fresh),
        failures=fresh["failures"],
        results={
            g: {
                k: row["counts"] | row["micro"]
                for k, row in s["tables"]["unchanged"]["all"].items()
            }
            for g, s in scores.items()
        },
    )
    (OUT / "comparison.json").write_bytes(serialize(report))
    if (DATA / "decision.json").is_file():
        require(
            serialize(report["decision"]) == (DATA / "decision.json").read_bytes(), "Decision drift"
        )
    for name, rows in report["results"].items():
        print(name, "shipped / 100 / Compass / Relay")
        for arm in ("shipped", "isolated", "compass", "combined"):
            print(
                arm,
                *[rows[arm][k] for k in ("tests", "selected", "tp", "fp", "fn", "tn", "uncertain")],
            )
    print(json.dumps(report["decision"], indent=2))


if __name__ == "__main__":
    main()
