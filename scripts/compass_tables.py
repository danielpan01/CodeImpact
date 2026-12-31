"""Read-only tabulation from authenticated predictions, after the scored replay."""

import argparse
import json
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.scope_study import checked

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "compass"
ORDER = (
    "all",
    "edited",
    "shipped",
    "metaclass",
    "isolated",
    "obligations",
    "guard",
    "fixture",
    "factory",
    "entry",
    "source",
    "combined",
    "priority",
    "ranked",
)
RATES = ("precision", "recall", "f1")


def display(value):
    return "—" if value is None else f"{100 * value:.2f}"


def line(*cells):
    return "| " + " | ".join(str(s).replace("|", "\\|") for s in cells) + " |"


def render(title, section):
    text = [
        f"## {title}",
        "",
        "### Unchanged definitions, uncapped",
        "",
        line(
            "Order",
            "Picks",
            "TP",
            "FP",
            "FN",
            "TN",
            "?",
            "U",
            "P %",
            "R %",
            "F1 %",
            "Reduction %",
            "Fallback",
            "Conditional",
        ),
        line("---", *(["---:"] * 13)),
    ]
    rows = section["tables"]["unchanged"]
    require(set(rows["all"]) == set(ORDER), "Missing order")
    for arm in ORDER:
        score = rows["all"][arm]
        c = score["counts"]
        text.append(
            line(
                arm,
                *[c[k] for k in ("selected", "tp", "fp", "fn", "tn", "uncertain", "unclassified")],
                *[display(score["micro"][k]) for k in (*RATES, "reduction")],
                c["fallback"],
                c["conditional"],
            )
        )
    text += [
        "",
        "### Project means, uncapped",
        "",
        "A denominator counts projects with a defined rate.",
        "",
        line("Order", "Precision %", "n", "Recall %", "n", "F1 %", "n", "Specificity %", "n"),
        line("---", *(["---:"] * 8)),
    ]
    for arm in ("shipped", "metaclass", "isolated", "source", "combined"):
        macro = rows["all"][arm]["macro"]
        text.append(
            line(
                arm,
                *[
                    v
                    for k in (*RATES, "specificity")
                    for v in (display(macro[k]["mean"]), macro[k]["n"])
                ],
            )
        )
    text += [
        "",
        "### Affected picks at each per-change budget",
        "",
        "Whole and unchanged counts include one slot per selected unknown. "
        "The numbers shown count affected picks only.",
        "",
        line("Order", "Whole 1", "3", "5", "10", "All", "Unchanged 1", "3", "5", "10", "All"),
        line("---", *(["---:"] * 10)),
    ]
    for arm in ORDER:
        text.append(
            line(
                arm,
                *[
                    section["tables"][pool][cut][arm]["counts"]["tp"]
                    for pool in ("whole", "unchanged")
                    for cut in ("1", "3", "5", "10", "all")
                ],
            )
        )
    text += [
        "",
        "### Project sensitivity",
        "",
        "Unchanged, uncapped. Drop one project cluster at a time and subtract the "
        "milestone 100 rate from the combined rate. "
        "Ranges are in percentage points.",
        "",
    ]
    pairs = section["sensitivity"]["leave_one_out"]
    for rate in RATES:
        values = [d[rate] for _, d in pairs if d[rate] is not None]
        if values:
            text.append(
                f"* {rate.capitalize()} ranges from {100 * min(values):+.4f} to "
                f"{100 * max(values):+.4f} across {len(values)} exclusions."
            )
    return text + [""]


def page(fresh):
    directory = ROOT / "datasets" / ("compass-fresh-v1" if fresh else "compass-v1")
    signed = json.loads((directory / "receipt.json").read_bytes())
    scores = json.loads(
        checked(
            REPORTS,
            "fresh.json" if fresh else "report.json",
            signed["scores" if fresh else "sha256"],
        )
    )["scores"]
    text = [
        "# " + ("Prospective" if fresh else "Development") + " comparison tables",
        "",
        "Both the numerator and denominator of each classified rate exclude "
        "uncertain (?) and unclassified (U) tests. These tests still consume the budget. "
        "Undefined ratios display as —. Human adjudication is pending. "
        "The final two ranking arms are diagnostics. See "
        "[metric definitions](../compass-v1/ENGINEERING.md).",
        "",
    ]
    if fresh:
        for key in ("both", "compass-general", "compass-enriched"):
            if key in scores:
                for draft in ("first", "second"):
                    text.extend(render(key + " · " + draft + " draft", scores[key][draft]))
        for draft in ("first", "second"):
            text.extend(
                [
                    "## Project detail · " + draft + " draft",
                    "",
                    "Unchanged definitions. Each entry gives TP / FP / FN.",
                    "",
                    line("Repository", "Shipped", "98", "100", "Combined"),
                    line("---", "---", "---", "---", "---"),
                ]
            )
            for project, r in sorted(
                scores.get("both", {})
                .get(draft, {})
                .get("sensitivity", {})
                .get("projects", {})
                .items()
            ):
                text.append(
                    line(
                        project,
                        *[
                            " / ".join(str(r[arm][k]) for k in ("tp", "fp", "fn"))
                            for arm in ("shipped", "metaclass", "isolated", "combined")
                        ],
                    )
                )
            text.append("")
    else:
        text += [
            "Meridian is a subset of history. The second Vantage draft "
            "measures label sensitivity on the same orders. "
            "No project is fresh in these tables.",
            "",
        ]
        for name in ("history", "panel", "vantage", "vantage-second"):
            text.extend(render(name, scores[name]))
    return directory / "MEASUREMENTS.md", "\n".join(text).rstrip() + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    target, body = page(args.fresh)
    if args.write:
        with target.open("x") as stream:
            stream.write(body)
    require(target.read_text() == body, "Tables have changed")
    print("Checked", target.name)
