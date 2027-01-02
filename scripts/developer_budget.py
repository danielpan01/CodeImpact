"""Descriptive review budgets on the frozen transfer panel, without modeling human behavior."""

import json
import math
from collections import Counter
from fractions import Fraction

from codeimpact.real_evaluate import require
from scripts import evaluate_product_transfer as study
from scripts import transfer_families
from scripts.transfer_panel import DATA, read

RECEIPT = "1087f7d0e47e0b4b88f3d591bbc9faf7215894b1533a03fd14e9b0cc69ae1493"


def one(labels, queue, limit):
    require(
        len(queue) == len(set(queue)) and set(queue) <= labels.keys(),
        "Unknown or duplicate test",
    )
    require(
        labels and set(labels.values()) <= {"affected", "unaffected", "uncertain"},
        "Missing judgments",
    )
    picks = queue[:limit]
    n, k = len(labels), len(picks)
    positive = sum(v == "affected" for v in labels.values())
    chosen = Counter(labels[t] for t in picks)
    return Counter(
        projects=1,
        tests=n,
        affected=positive,
        inspected=k,
        hits=chosen["affected"],
        extras=chosen["unaffected"],
        uncertain=chosen["uncertain"],
        projects_with_hit=int(chosen["affected"] > 0),
        projects_with_miss=int(positive > chosen["affected"]),
        empty=int(not queue),
        expected_hits=Fraction(k * positive, n),
        expected_projects_with_hit=1 - Fraction(math.comb(n - positive, k), math.comb(n, k)),
    )


def fixed_budget(labels, order, spans, limit):
    """Fill remaining places in file order. Compare the same number in every project."""
    source = sorted(labels, key=lambda t: (t.partition("::")[0], spans[t][0], t))
    guided = list(dict.fromkeys(order + source))
    a = one(labels, source, limit)
    b = one(labels, guided, limit)
    require(a["inspected"] == b["inspected"], "Unequal inspection budget")
    delta = b["hits"] - a["hits"]
    return Counter(
        inspected_per_order=a["inspected"],
        source_hits=a["hits"],
        guided_hits=b["hits"],
        source_uncertain=a["uncertain"],
        guided_uncertain=b["uncertain"],
        source_projects_with_hit=a["projects_with_hit"],
        guided_projects_with_hit=b["projects_with_hit"],
        more_hits=int(delta > 0),
        fewer_hits=int(delta < 0),
        same_hits=int(delta == 0),
    )


def aggregate(notes, rows, limit):
    total = Counter()
    fixed = Counter()
    for cid, note in notes.items():
        row = rows[cid]
        require("error" not in row, "Missing prediction")
        labels = {s: v["label"] for s, v in note["labels"].items() if not v["direct_edit"]}
        require(set(row["direct"]) == note["labels"].keys() - labels.keys(), "Direct drift")
        order = [s for s in row["orders"]["shipped"] if s not in row["direct"]]
        total.update(one(labels, order, limit))
        if limit is not None:
            spans = {s: note["labels"][s]["spans"]["head"] for s in labels}
            fixed.update(fixed_budget(labels, order, spans, limit))
    stats = {k: round(float(v), 4) if isinstance(v, Fraction) else v for k, v in total.items()}
    if fixed:
        stats["fixed_budget"] = dict(fixed)
    return stats


def compare():
    require(study.digest(study.RECEIPT) == RECEIPT, "Different panel")
    notes = study.validate()
    result = study.recount(notes)
    require(study.receipt(result) == read(study.RECEIPT), "Inconsistent results")
    matches = transfer_families.overlaps({k: read(DATA / (k + ".json")) for k in notes})
    flagged = transfer_families.flagged(matches)
    groups = {
        "pooled": notes,
        "without_shared": {k: v for k, v in notes.items() if k not in flagged},
    }
    return {
        group: {str(k or "all"): aggregate(sample, result["cases"], k) for k in (1, 3, None)}
        for group, sample in groups.items()
    }


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
