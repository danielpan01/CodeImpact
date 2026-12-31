"""Recount public orders and regenerate the decision inventory without either inference pass."""

import argparse
import hashlib
import json
from collections import Counter

from codeimpact.real_evaluate import canonical_hash, require
from scripts import recount_cross_file_state as parent
from scripts.scope_study import ROOT, checked, serialize

VERSION = "proof-obligations-v1"
DATA = ROOT / "datasets" / VERSION
ARMS = ("isolated", "obligations")
POOLS = ("whole_head", "unchanged")
CUTS = ("1", "3", "5", "10", "all")


def changed(test, row, old, source, change):
    """Check the necessary facts exported with each withdrawal, without rescoring the source."""
    require(
        row["reason"] == "reconstructed" and row["evidence"] == "conservative",
        "Not a reconstructed fallback",
    )
    require(test in old["orders"]["isolated"] and test not in old["direct"], "Absent or direct")
    (reason,) = row["protections"]
    require(
        reason[:2] == ["lifecycle", "dependencies"]
        and reason[2] in ("Target limit reached.", "Unmatched executable change"),
        "Not an admitted hold",
    )
    checked_row = old["tests"][test]
    require(
        checked_row["role"] == "protected"
        and checked_row["isolated"] is True
        and checked_row["withdrawn"] is False
        and not checked_row["restored"]
        and not checked_row["crash"],
        "Missing isolation",
    )
    answers = checked_row["answers"]
    proof = canonical_hash(change["proofs"][test])
    require(
        answers["extended"] == answers["sealed"] and answers["sealed"]["proof"] == proof,
        "Missing independent agreement",
    )
    record = row["record"]
    require(
        record["version"] == VERSION
        and record["test"] == test
        and record["proof"] == proof
        and record["isolation"] == canonical_hash(checked_row)
        and row["confirmation"] == canonical_hash(record),
        "Missing confirmation",
    )
    origin = record["origin"]
    require(origin["reason"] == reason[2] and origin["path"][0] == test, "Detached origin")
    targets = origin["targets"]
    require(
        targets and targets == sorted(set(targets)) and len(targets) <= 16, "Malformed target list"
    )
    limit = len(targets) > 4
    require(
        limit == (reason[2] == "Target limit reached.")
        and origin["first"] == (None if limit else targets[0]),
        "Wrong target count or order",
    )
    for side in ("base", "head"):
        supplied = origin[side]
        require(
            supplied["test"] == source[side]["sites"][test]
            and supplied["operations"] == source[side]["operations"]
            and sorted(supplied["definitions"]) == targets,
            "Incomplete locations",
        )
        for owner, area in supplied["definitions"].items():
            within = [
                loc
                for symbol, kind, loc in supplied["operations"]
                if symbol == owner or symbol.startswith(owner + ".")
            ]
            require(
                within and all(area[:2] <= s[:2] <= s[2:] <= area[2:] for s in within),
                "Missing target or invalid operation",
            )
    return dict(
        family=change["family"],
        labels={k: v.get(test, "unclassified") for k, v in change["labels"].items()},
        rank=row["rank"],
        proof=row["confirmation"],
    )


def audit(report, previous, known):
    require(
        report["version"] == VERSION
        and report["cases"].keys() == previous["cases"].keys() == known.keys(),
        "Incomplete population",
    )
    require(
        hashlib.sha256(serialize(report["cases"])).hexdigest() == report["predictions"],
        "Altered predictions",
    )
    reasons = Counter()
    removed = {}
    for cid, case in report["cases"].items():
        old = previous["cases"][cid]
        before = old["orders"]["isolated"]
        change = known[cid]
        asked = change["asked before"]
        require(
            case["population"] == old["population"]
            and case["direct"] == old["direct"]
            and case["tests"].keys() == asked.keys(),
            "Wrong test population",
        )
        source = case["source"]
        require((source is not None) == bool(asked), "Unexpected locations")
        if asked:
            for key in ("base", "head"):
                require(source[key]["sites"].keys() == asked.keys(), "Caller inventory incomplete")
        for test, row in case["tests"].items():
            earlier = asked[test]
            require(
                all(row[k] == earlier[k] for k in ("protections", "evidence", "obligations"))
                and row["earlier_rank"] == earlier["rank"],
                "Another hold",
            )
            require(
                row["rank"] == (before.index(test) + 1 if test in before else None), "Changed rank"
            )
            reasons[row["reason"]] += 1
            if row["withdrawn"] is True:
                removed.setdefault(cid, {})[test] = changed(test, row, old, source, change)
            else:
                require(
                    row["withdrawn"] is False
                    and row["reason"] != "reconstructed"
                    and not {"record", "confirmation"} & row.keys(),
                    "Contradictory decision",
                )
        picks = [t for t in before if t not in removed.get(cid, {})]
        require(case["orders"] == dict(isolated=before, obligations=picks), "Order drift")
        change["orders"] = case["orders"]
    require(removed == report["withdrawn"] and reasons == report["decisions"], "Decision drift")
    totals = {}
    for name, subset in parent.grouped(previous, known).items():
        rows = [known[c] for c in subset]
        for draft in ("first", "second") if name == "vantage" else ("first",):
            key = name if draft == "first" else name + " second"
            totals[key] = {
                pool: {
                    cut: {
                        arm: parent.published(parent.total(rows, arm, pool, cut, draft))
                        for arm in ARMS
                    }
                    for cut in CUTS
                }
                for pool in POOLS
            }
    require(serialize(totals) == serialize(report["totals"]), "Totals differ")
    return totals


def quoted(value):
    return "`" + str(value).replace("`", "′").replace("|", "¦").replace("\n", " ") + "`"


def span(location):
    if not location:
        return "unknown"
    a, b, c, d = location
    return f"{a}.{b}–{c}.{d}"


def inventory(report, previous):
    """Every inherited reason next to each caller. Shared edit spans appear once per change."""
    out = [
        "# Protected decision inventory",
        "",
        "Generated by the separate recount. All labels are unreviewed development drafts.",
        "Base then head. Coordinates use one-based lines and zero-based UTF-8 byte offsets.",
        "The site inventory describes the available source. It does not assign locations to old",
        "reasons that lacked them. Only rows marked reconstructed have a verified earlier stop.",
        "A dash for rank means that milestone 100 already withdrew that recommendation.",
        "Open isolation, runner and proof obligations remain in the machine report.",
        "",
        "## Decisions",
        "",
    ]
    for reason, count in sorted(report["decisions"].items()):
        out.append(f"- {count} {quoted(reason)}")
    for cid, case in sorted(report["cases"].items()):
        if not case["tests"]:
            continue
        old = previous["cases"][cid]
        runner = (old["settings"] or {}).get("status", "not asked by milestone 100")
        source = case["source"]
        out.extend(
            [
                "",
                f"## {cid}",
                "",
                f"Runner {quoted(runner)}. Alignment {quoted(source['alignment'])}.",
                "",
                "Changed files include " + ", ".join(map(quoted, source["changes"])) + ".",
                "",
            ]
        )
        for side in ("base", "head"):
            ops = source[side].get("operations", [])
            if not ops:
                out.append(f"- {side} has no recorded expression or gap.")
                continue
            for owner, k, place in ops:
                out.append(f"- {side} {quoted(owner)} {k} {span(place)}")
        out.extend(
            [
                "",
                "| Caller | Base → head | Rank | Earlier holds | Isolation | Decision |",
                "|---|---|---:|---|---|---|",
            ]
        )
        for sid, row in sorted(case["tests"].items()):
            sites = " → ".join(span(source[s]["sites"][sid]) for s in ("base", "head"))
            holds = "<br>".join(
                quoted(f"{a} / {b} / {e} / {d or 'unspecified'} / {c}")
                for a, b, c, d, e in row["protections"]
            )
            verdict = "withdrawn" if row["withdrawn"] else "kept" if row["rank"] else "outside"
            out.append(
                f"| {quoted(sid)} | {sites} | {row['rank'] or '—'} | {holds} | "
                f"{row['isolation']} | {verdict}, {quoted(row['reason'])} |"
            )
    return "\n".join(out) + "\n"


def reconciled(known):
    """Use both archived drafts. Consult the reconciliation only for disagreements."""
    name = "adjudication.json"
    pin = json.loads((parent.VANTAGE / "receipt.json").read_bytes())["screen"][name]
    decisions = json.loads(checked(parent.VANTAGE / "screen", name, pin))["decisions"]
    for cid, case in known.items():
        if case["population"] != "vantage":
            continue
        labels = case["labels"]
        first, second = labels["first"], labels["second"]
        disputed = {s for s in first if first[s] != second[s]}
        recorded = decisions.get(cid, {})
        require(recorded.keys() == disputed, "Wrong reconciliation")
        labels["adjudicated"] = first | {sid: row["label"] for sid, row in recorded.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--draft", action="store_true")
    choices.add_argument("--write", action="store_true", help="first creation of inventory")
    args = parser.parse_args()
    known, pins = parent.archive()
    seal = json.loads((parent.DATA / "receipt.json").read_bytes())
    previous = json.loads(checked(parent.REPORTS, "cross-file-state.json", seal["sha256"]))
    require(previous["parents"] == pins, "Parent drift")
    parent.rebuild(previous, known)
    reconciled(known)
    if args.draft:
        report = json.loads((parent.REPORTS / "proof-obligations-draft.json").read_bytes())
    else:
        receipt = json.loads((DATA / "receipt.json").read_bytes())
        report = json.loads(checked(parent.REPORTS, "proof-obligations.json", receipt["sha256"]))
        require(
            all(
                receipt[k] == report[k]
                for k in ("version", "parents", "predictions", "decisions", "withdrawn")
            ),
            "Receipt differs",
        )
    require(report["parents"] == pins | dict(isolation=seal["sha256"]), "Detached parent")
    totals = audit(report, previous, known)
    for name, rows in totals.items():
        print(name, rows["unchanged"]["all"]["obligations"])
    if not args.draft:
        require(
            receipt["totals"]
            == {k: {p: r["all"] for p, r in v.items()} for k, v in totals.items()},
            "Receipt totals differ",
        )
        text = inventory(report, previous)
        path = DATA / "INVENTORY.md"
        if args.write:
            with path.open("x") as handle:
                handle.write(text)
        require(path.read_text() == text, "Inventory drift")
    print("Recounted", len(known), "changes and", sum(report["decisions"].values()), "decisions.")


if __name__ == "__main__":
    main()
