"""Reconstruct the frozen recommendations without loading any successor."""

import ast
import hashlib
import json
from collections import Counter, defaultdict
from itertools import pairwise

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_policy_transfer as transfer
from scripts import policy_validation, transfer_corpus, transfer_sources
from scripts.evaluate_policy_transfer import first
from scripts.transfer_reference import DATA as PREVIOUS
from scripts.transfer_reference import ROOT, serialize
from scripts.transfer_replay import driver_metadata, result
from scripts.transfer_scores import LIMITS, POOLS, aggregate, delta

DATA = ROOT / "datasets/http-dispatch-v1"
SIDES = ("base", "head")


def history(opts):
    yield from policy_validation.inputs(opts)
    yield from transfer_corpus.examples()
    for group in ("a", "b"):
        for item in transfer_sources.inputs(group, opts):
            data = budget.read(PREVIOUS, f"group-{group}/{item[0]}.json")
            if group == "a":
                metadata = driver_metadata(data)
            else:
                lock = (DATA / "driver/uv.lock.txt").read_text()
                metadata = {}
                for side in SIDES:
                    tree = data["revisions"][side]["receipt"]["tree"]["tree"]
                    require(
                        any(
                            r["path"] == "uv.lock" and r["sha"] == budget.blob_hash(lock.encode())
                            for r in tree
                        ),
                        "Driver drift",
                    )
                    metadata[side] = {"uv.lock": lock}
            yield (*item[:4], metadata)


def validate_layer(layer, cases):
    require(layer["version"] == 1 and layer["review"] == "draft", "Operation review drift")
    for cid, rows in layer["cases"].items():
        require(cid in cases and rows, "Missing operation case")
        group = cases[cid]["population"]
        data = budget.read(PREVIOUS, f"{group}/{cid}.json")
        for row in rows:
            require(
                row["reach"] and row["operation"] and (row["base"] or row["head"]),
                "Missing operation",
            )
            ids = row["reach"] + row["bypass"]
            require(
                len(set(ids)) == len(ids) and set(ids) <= cases[cid]["labels"].keys(),
                "Invalid operation label",
            )
            for side in SIDES:
                if site := row[side]:
                    path, lo, hi = site
                    files = data["inputs"][side]["files"]
                    require(
                        path in files
                        and 1 <= lo <= hi <= len(files[path].splitlines())
                        and any(
                            getattr(n, "lineno", None) == lo and n.end_lineno == hi
                            for n in ast.walk(ast.parse(files[path]))
                        ),
                        "Invalid operation range",
                    )


def verify(case, arm):
    """Compute exact budget lists, classification and edge checks from the retained path."""
    witnesses = arm["witnesses"]
    require(set(witnesses) <= case["labels"].keys(), "Missing label")
    for sid, w in witnesses.items():
        path = w["evidence_path"]
        require(
            path[0] == sid == w["symbol"]
            and len(set(path)) == len(path)
            and len(path) == w["distance"] + 1,
            "Witness origin",
        )
        sides = {"before", "after"}
        for (src, dst), key in zip(pairwise(path), w["evidence_edges"], strict=True):
            e = case["edges"][key]
            require(
                (e["source"], e["target"], e["id"]) == (src, dst, key)
                and key == hashlib.sha256(json.dumps([src, dst, e["kind"]]).encode()).hexdigest(),
                "Witness direction or ID",
            )
            sides &= {s for s in ("before", "after") if e[s]}
            if w["kind"] == "resolved":
                require(e["kind"] in {"call", "fixture"}, "Non-call resolution")
        if len(path) > 1:
            rev = "both" if len(sides) == 2 else next(iter(sides), "mixed")
            require(w["path_revision"] == rev, "Revision intersection")
        else:
            require(w["kind"] == "direct", "Missing direct edit")
    views = {}
    for pool in POOLS:
        group = {
            s: v
            for s, v in case["labels"].items()
            if pool == "whole_head" or s not in case["direct"]
        }
        order = sorted(group.keys() & witnesses.keys(), key=lambda s: (-witnesses[s]["score"], s))
        views[pool] = {}
        for k in LIMITS:
            cap = len(order) if k == "all" else int(k)
            ids = order[:cap]
            row = budget.score_picks(group, ids, cap) | {
                "explanations": dict(Counter(witnesses[s]["kind"] for s in ids)),
                "unclassified_picks": [s for s in ids if group[s] == "unclassified"],
            }
            require(row == arm["pools"][pool][k], "Budget, order or arithmetic drift")
            views[pool][k] = row
    return views


def failure(w, head):
    if not w:
        return "unresolved construction"
    if w["kind"] == "resolved":
        provider, target = w["evidence_path"][-1].split("::")
        if any(
            isinstance(n, ast.ClassDef)
            and n.name == target
            and any(
                isinstance(m, ast.FunctionDef)
                and m.name == "__init__"
                and any(isinstance(child, ast.Raise) for child in ast.walk(m))
                for m in n.body
            )
            for n in ast.parse(head.files[provider]).body
        ):
            return "unproved early exit"
        return "enclosing symbol scope"
    if w["evidence_path"][-1] == w["symbol"].split("::")[0] + "::<module>":
        return "test-file companion edit"
    return "conservative module evidence"


def inspect_case(item, case):
    cid, _, pair, records, _ = item
    tests = {}
    for side in SIDES:
        snap = getattr(pair, side)
        ids = budget.source_inventory(snap, policy=budget.CURRENT_POLICY)["discovered_ids"]
        trees = {}
        for sid in ids:
            path, name = sid.split("::")
            if path not in trees:
                trees[path] = ast.parse(snap.files[path])
            lo, hi = budget.definition_lines(trees[path], name)
            tests.setdefault(sid, {})[side] = [path, lo, hi]

    def lines(sid, side):
        if side not in tests[sid]:
            return None
        path, lo, hi = tests[sid][side]
        return getattr(pair, side).files[path].splitlines()[lo - 1 : hi]

    head = {s for s, r in tests.items() if "head" in r}
    edited = sorted(s for s in head if lines(s, "base") != lines(s, "head"))
    require(
        head == case["labels"].keys() == records.keys()
        and case["inputs_sha256"] == canonical_hash(pair.model_dump(mode="json"))
        and edited == case["direct"]
        and all(
            (r.get("label") or "unclassified") == case["labels"][s] for s, r in records.items()
        ),
        f"Source, edit or label drift {cid}",
    )
    for arm in case["results"].values():
        verify(case, arm)
    new = result(case, "successor")
    for name, comparisons in case["comparisons"].items():
        for ref, row in comparisons.items():
            for pool in POOLS:
                a, b = (result(case, key)["pools"][pool] for key in (ref, name))
                require(
                    row[pool]
                    == {k: delta(a[k], b[k]) for k in LIMITS if a[k]["picks"] != b[k]["picks"]},
                    "Displacement drift",
                )
    issues = {}
    counts = Counter()
    for sid in sorted(head):
        label = case["labels"][sid]
        w = new["witnesses"].get(sid)
        key = {"affected": ("FN", "TP"), "unaffected": ("TN", "FP")}.get(
            label, (label + "_unselected", label + "_selected")
        )[int(bool(w))]
        counts[key] += 1
        if key in {"FN", "FP"}:
            issues[sid] = dict(error=key, category=failure(w, pair.head), witness=w)
    return dict(
        population=case["population"],
        repository=case["repository"],
        tests=tests,
        direct=edited,
        counts=dict(counts),
        issues=issues,
        order=new["pools"]["whole_head"]["all"]["picks"],
    )


def inventory():
    opts, _ = transfer_corpus.frozen(transfer.FREEZE)
    original = first()
    cases = original["cases"]
    validate_layer(budget.read(DATA, "operations.json"), cases)
    checked = {}
    groups = defaultdict(Counter)
    for item in history(opts):
        cid = item[0]
        require(cid not in checked, "Duplicate case")
        entry = checked[cid] = inspect_case(item, cases[cid])
        group = groups[entry["population"]]
        group.update(entry["counts"])
        group.update(r["category"] for r in entry["issues"].values())
    require(
        checked.keys() == cases.keys()
        and len(cases) == 353
        and aggregate(cases) == original["totals"],
        "Population or aggregate mismatch",
    )
    require(transfer.costs(cases) == original["resources"], "Resource drift")
    return dict(
        version=1,
        reference=transfer.FIRST,
        cases=checked,
        populations=dict(groups),
        resources=original["resources"],
    )


if __name__ == "__main__":
    data = inventory()
    payload = serialize(data)
    require(payload == (DATA / "inventory.json").read_bytes(), "Diagnostic receipt drift")
    print(json.dumps(data["populations"], indent=2, sort_keys=True))
    print("Inventory SHA-256", hashlib.sha256(payload).hexdigest())
