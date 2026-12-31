"""Replay the isolated and combined successors over 560+24 development changes."""

import argparse
import hashlib
import json
import os
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import compass_decisions as decisions
from scripts import compass_metrics as metrics
from scripts import evaluate_metaclass_flow as meta
from scripts import evaluate_proof_obligations as provenance
from scripts.scope_study import checked, serialize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "compass"
DATA = ROOT / "datasets" / "compass-v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def code():
    paths = [
        ROOT / "scripts" / n
        for n in (
            "evaluate_compass.py",
            "evaluate_proof_obligations.py",
            "proof_obligations.py",
            "proof_obligations_check.py",
            "isolation_guard.py",
            "isolation_guard_check.py",
            "compass_entry.py",
            "compass_entry_check.py",
            "compass_metrics.py",
            "compass_decisions.py",
            "compass_runtime.py",
        )
    ]
    return {
        str(path.relative_to(ROOT)): sha(path.read_bytes())
        for path in paths + [DATA / "CONTRACT.md"]
    }


def cause(pick, sid, prior, parent, change):
    """First recorded obstacle, never a ground-truth diagnosis."""
    if sid in prior["reach"]:
        return "operation reached", "source disagreement", prior["reach"][sid]
    if pick and sid in parent["tests"]:
        decision = parent["tests"][sid]
        return (
            "isolation" if not decision["isolated"] else "prior obligation",
            "avoidance held",
            decision["reason"],
        )
    claim = change.former.get(sid, {})
    refused = claim.get("refused")
    if refused:
        return "independent check", "refused", refused
    messages = claim.get("open") or []
    kinds = [(phase, why) for phase, why in messages if (phase != "reach") == pick]
    phase, reason = (
        kinds
        or messages
        or [
            (
                "withdrawal" if sid in change.inputs["withdrawn"] else "upstream",
                "no stronger surviving trace",
            )
        ]
    )[0]
    rules = [
        ("resource ceiling", ("limit", "exhausted", "too many")),
        ("editing or judgment", ("reached ", "revisions reach different")),
        ("dynamic namespace", ("dynamic", "namespace", "getattr")),
        ("receiver", ("descriptor", "class", "bound method", "instance", "attribute")),
        ("fixture or runner", ("fixture", "plugin", "coroutine", "runner", "setup", "mark")),
        ("shared state", ("another", "changed", "mutat", "carried", "global", "register")),
        ("callback or escape", ("callback", "untracked", "escape", "via forgotten")),
        ("import or startup", ("import", "module", "initializ", "loader")),
        ("exception", ("unexplained", "error", "exception", "raised")),
        ("terminal without arrival", ("finished", "no arrival")),
        ("argument or guard", ("argument", "condition", "constant", "parameter", "branch")),
    ]
    group = next((g for g, keys in rules if any(w in reason.lower() for w in keys)), phase)
    return phase, group, reason


def infer(job):
    change, prior, parent, proposal = job
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        row = decisions.compose(change, prior, parent, proposal)
        selected = set(parent["orders"]["isolated"])
        ids = parent["discovered"]
        require(set(ids) == set(change.source["tests"]), "Wrong discovery population")
        row.update(
            discovered=ids,
            obstacles={
                s: cause(s in selected, s, prior, parent, change)
                for s in ids
                if s not in row["direct"]
            },
            sites=provenance.inspect(change.base, change.head, ids),
        )
    return row


def risks(phase, group):
    if group == "avoidance held":
        return "high", "prior obligation or runner and independent cross-file proof"
    if group == "source disagreement" or group == "editing or judgment":
        return "high", "adjudicate operation versus behavioral scope"
    if group == "resource ceiling":
        return "medium", "bounded equivalent prefix or refusal summary"
    if group == "fixture or runner":
        return "medium", "authenticate provider and delivery"
    if group == "terminal without arrival":
        return "high", "establish the first absent dependency or external callback"
    return "high", "trace " + phase + " on both sides and rule out competing paths"


def audit(joined, frames):
    inventory = []
    for cid, r in sorted(joined.items()):
        first = r["orders"]["isolated"]
        after = r["orders"]["combined"]
        direct = set(r["direct"])
        ranks = {
            arm: {s: i + 1 for i, s in enumerate(x for x in order if x not in direct)}
            for arm, order in r["orders"].items()
        }
        for sid in sorted(r["labels"].keys() - direct):
            label = r["labels"][sid]
            problem = (
                "FP"
                if sid in first and label == "unaffected"
                else "FN"
                if sid not in first and label == "affected"
                else ""
            )
            if not problem:
                continue
            phase, group, reason = r["obstacles"][sid]
            risk, proof = risks(phase, group)
            second = frames[cid]["labels"].get("second", {}).get(sid)
            inventory.append(
                dict(
                    case=cid,
                    project=r["family"],
                    problem=problem,
                    test=sid,
                    phase=phase,
                    cause=group,
                    reason=reason,
                    proof=proof,
                    risk=risk,
                    review="agent drafts disagree" if second and second != label else "agent only",
                    ranks={arm: values.get(sid) for arm, values in ranks.items()},
                    evidence=r["reach"].get(sid, r["kinds"].get(sid, "none")),
                    locations={
                        side: r["sites"][side]["sites"].get(sid) for side in ("base", "head")
                    },
                    selected=sid in after,
                )
            )
    return inventory


def readable(rows):
    text = [
        "# First open obligation on unchanged development errors",
        "",
        "Historical cases include Meridian. Counts are draft comparisons with milestone 100. "
        "A stop is an investigation lead. It cannot justify changing a selection. "
        "See inventory.jsonl for exact IDs, ranks, sites and obligations.",
        "",
        "| Error | Phase | First barrier | Tests | Changes | Projects | Disputes | Corrected |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    groups = defaultdict(list)
    for r in rows:
        groups[r["problem"], r["phase"], r["cause"]].append(r)
    for key, items in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        n = sum((r["problem"] == "FN") == r["selected"] for r in items)
        disagree = sum(r["review"] != "agent only" for r in items)
        text.append(
            "| "
            + " | ".join(
                map(
                    str,
                    (
                        *key,
                        len(items),
                        len({r["case"] for r in items}),
                        len({r["project"] for r in items}),
                        disagree,
                        n,
                    ),
                )
            )
            + " |"
        )
    text += [
        "",
        "## Project totals",
        "",
        "| Repository or family | FP | FN | First frequent barrier |",
        "|---|---:|---:|---|",
    ]
    for project, count in Counter(r["project"] for r in rows).most_common():
        items = [r for r in rows if r["project"] == project]
        fp = sum(r["problem"] == "FP" for r in items)
        barrier = Counter(r["cause"] for r in items).most_common(1)[0][0]
        text.append(f"| {project} | {fp} | {count - fp} | {barrier} |")
    return ("\n".join(text) + "\n").encode()


def summarize(cases, frames, draft):
    joined = metrics.join(cases, frames, draft)
    tables = metrics.tables(joined)
    changed = {
        arm: metrics.paired(joined, arm)
        for arm in (
            "obligations",
            "guard",
            "source",
            "fixture",
            "factory",
            "entry",
            "combined",
            "priority",
            "ranked",
        )
    }
    return dict(tables=tables, changes=changed, sensitivity=metrics.clusters(joined))


def archive(reverse):
    past, old, one = meta.history(None, reverse)
    fresh, settings, two = meta.vantage(None, reverse)
    frames = meta.frames(old) | meta.vantage_run.reviews(settings, ROOT)
    return past | fresh, frames, one | two


def replay(workers, reverse, draft=False):
    changes, frames, parents = archive(reverse)
    _, cross, pins = provenance.parents()
    require(
        parents.items() <= pins.items() and len(changes) == 584 and cross.keys() == changes.keys(),
        "Detached history",
    )
    prior = json.loads(checked(ROOT / "reports", "metaclass-flow.json", pins["metaclass"]))["cases"]
    if draft:
        proposals = {k: list(p["orders"]["isolated"]) for k, p in cross.items()}
    else:
        signed = json.loads((provenance.DATA / "receipt.json").read_bytes())
        report = json.loads(checked(ROOT / "reports", provenance.REPORT.name, signed["sha256"]))
        require(
            signed == provenance.receipt(report, provenance.program())
            and report["parents"] == pins,
            "Detached M101",
        )
        pins["provenance"] = signed["sha256"]
        proposals = {k: v["orders"]["obligations"] for k, v in report["cases"].items()}
        for k, order in proposals.items():
            row = report["cases"][k]
            require(
                order
                == [
                    s
                    for s in cross[k]["orders"]["isolated"]
                    if not row["tests"].get(s, {}).get("withdrawn")
                ],
                "Unexplained M101 movement",
            )
    names = sorted(changes)
    jobs = ((changes[c], prior[c], cross[c], proposals[c]) for c in names)
    with ProcessPoolExecutor(workers) if workers > 1 else nullcontext() as pool:
        predictions = dict(zip(names, (pool.map if pool else map)(infer, jobs), strict=True))
    originals = meta.evaluate_meridian.load()["cases"]
    recent = meta.phase_manifest.verify(ROOT / meta.vantage_run.PHASE, ROOT)["cases"]
    for cid, row in predictions.items():
        row["shipped_kinds"] = (
            originals[cid]["categories"]["shipped"]
            if cid in originals
            else recent[cid]["evidence"]["shipped"]
        )
    populations = {
        name: {k: p for k, p in predictions.items() if changes[k].population == name}
        for name in ("history", "vantage")
    }
    populations["panel"] = {
        k: p for k, p in populations["history"].items() if k.startswith("meridian_")
    }
    scores = {key: summarize(rows, frames, "first") for key, rows in populations.items()}
    scores["vantage-second"] = summarize(populations["vantage"], frames, "second")
    report = dict(version="compass-v1", parents=pins, cases=predictions, scores=scores)
    inventory = audit(metrics.join(predictions, frames, "first"), frames)
    require(Counter(r["problem"] for r in inventory) == {"FP": 814, "FN": 64}, "Different baseline")
    return report, inventory


def brief(report):
    for key, value in report["scores"].items():
        print(key)
        for arm, row in value["tables"]["unchanged"]["all"].items():
            print(
                arm, *[row["counts"][k] for k in ("selected", "tp", "fp", "fn", "tn", "uncertain")]
            )
        for arm in ("combined", "ranked", "priority"):
            print(
                arm,
                "budget drops",
                len([r for r in value["changes"][arm] if r["delta"].get("affected", 0) < 0]),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 7))
    parser.add_argument("--reverse", action="store_true")
    group = parser.add_mutually_exclusive_group()
    for opt in ("verify", "seal", "draft"):
        group.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    method = code()
    report, inventory = replay(args.workers, args.reverse, args.draft)
    raw = serialize(report)
    files = {
        "inventory.jsonl": b"".join(serialize(r) for r in inventory),
        "INVENTORY.md": readable(inventory),
    }
    brief(report)
    OUT.mkdir(parents=True, exist_ok=True)
    print("seed", os.getenv("PYTHONHASHSEED"), "reverse", args.reverse, "sha256", sha(raw))
    if args.draft:
        (OUT / "draft.json").write_bytes(raw)
        return
    require(code() == method, "Code changed during replay")
    receipt = dict(
        code=method,
        sha256=sha(raw),
        parents=report["parents"],
        files={p: sha(v) for p, v in files.items()},
    )
    if args.seal:
        for name, value in files.items():
            with (DATA / name).open("xb") as dst:
                dst.write(value)
        with (DATA / "receipt.json").open("x") as dst:
            json.dump(receipt, dst, indent=2, sort_keys=True)
            dst.write("\n")
    require(receipt == json.loads((DATA / "receipt.json").read_bytes()), "Changed receipt")
    for name, value in files.items():
        require((DATA / name).read_bytes() == value, "Inventory drift")
    if not args.verify:
        (OUT / "report.json").write_bytes(raw)


if __name__ == "__main__":
    main()
