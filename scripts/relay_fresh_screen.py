"""Authenticate the Relay source panel and draft judgments without prediction code."""

import argparse
import ast
import hashlib
import json
import warnings
from collections import Counter

from codeimpact.real_evaluate import require
from scripts import (
    compass_capture_screen,
    horizon_capture,
    horizon_screen,
    lifecycle_screen,
    relay_fresh_capture,
)
from scripts.evaluate_fixed_budget import file_hash, read, safe_file
from scripts.relay_fresh_capture import DATA, PLAN

BLIND = "1dfd7e5eb72ba3c9c6c3c0a3dbb03f3da7b0869df9f7ac7806a703a89cd30038"
SEAL = "495905b21c70b715c5e967c953483df3054875837edba1072d56ab1a5b74c0bb"
DRAFT = "GPT-6, Relay admitting agent"
LIMIT = 6
SIDES = ("base", "head")


def identity(case, operation):
    """Identify a unique outer operation at the review span, including UTF-8 columns."""
    sides = {}
    for side in SIDES:
        path, lo, hi = operation[side]
        text = case["inputs"][side]["files"][path]
        tree = ast.parse(text)
        parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
        candidates = [
            n
            for n in ast.walk(tree)
            if isinstance(n, (ast.stmt, ast.expr)) and (n.lineno, n.end_lineno) == (lo, hi)
        ]
        require(
            candidates and set(candidates) <= set(ast.walk(candidates[0])),
            "Missing or ambiguous line nomination",
        )
        node = current = candidates[0]
        scope = []
        while current in parents:
            parent = parents[current]
            if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                require(current in parent.body, "Operation outside named body")
                require(
                    sum(
                        isinstance(other, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                        and other.name == parent.name
                        for other in ast.iter_child_nodes(parents[parent])
                    )
                    == 1,
                    "Ambiguous operation owner",
                )
                scope.append(parent.name)
            current = parent
        require(scope, "Missing operation owner")
        sides[side] = dict(
            path=path,
            coordinates=[lo, node.col_offset, hi, node.end_col_offset],
            owner=".".join(reversed(scope)),
            kind=type(node).__name__,
            syntax=hashlib.sha256(ast.dump(node).encode()).hexdigest(),
        )
    a, b = sides.values()
    require(a["path"] == b["path"] and a["owner"] == b["owner"], "Wrong operation owner")
    require(a["syntax"] != b["syntax"], "Unchanged operation")
    return sides


def blind_cases():
    """This lookup deliberately does not open the search decisions or labels."""
    require(BLIND and file_hash(safe_file(DATA, "blind.json")) == BLIND, "Blind pack drift")
    manifest = read(DATA, "blind.json")
    require(
        manifest["protocol"] == PLAN and manifest["version"] == 1,
        "Detached protocol",
    )
    return manifest["cases"]


def blind_pack(cid):
    details = blind_cases()[cid]
    require(file_hash(safe_file(DATA, cid + ".json")) == details["sha256"], "Changed source")
    case = read(DATA, cid + ".json")
    require(identity(case, details["operation"]) == details["identity"], "Operation drift")
    return dict(
        case=case,
        operation=details["operation"],
        identity=details["identity"],
        tests=horizon_screen.test_spans(case),
        blind_sha256=BLIND,
    )


def verified_ledger(pins, records, prior=None):
    require(len(records) == len(pins), "Incomplete search history")
    legacy = horizon_capture.older_receipts()
    prior = relay_fresh_capture.earlier() if prior is None else prior
    seen = {k[4:] for k in prior if k.startswith("tip:")}
    totals = Counter()
    selected = {}
    for i, (pin, record) in enumerate(zip(pins, records, strict=True), 1):
        require({k: record[k] for k in pin} == pin, "Detached pin")
        if rejection := horizon_capture.prior_rejection(pin, legacy):
            require(record == rejection, "Earlier project reached transport")
            continue
        horizon_screen.check_attempts(record)
        if record["stop"] == "unavailable":
            require(not record.get("pairs"), "Pairs without objects")
            continue
        history = lifecycle_screen.history(record)
        overlap = not seen.isdisjoint(history)
        require(overlap is record["overlap"], "Ancestry overlap drift")
        seen.update(history)
        group = pin["focus"]
        cid = f"relay_{i:03}"
        for row in record["pairs"]:
            if isinstance(row["screen"], str):
                continue
            review = row["review"]
            require(review["reason"].strip(), "Missing source judgment")
            skip = cid in selected or totals[group] >= LIMIT
            if review["decision"] == "eligible":
                require(
                    not overlap
                    and not skip
                    and max(row["discoveries"]) <= horizon_capture.REVIEW_LIMIT
                    and review["id"] == cid
                    and review["mechanisms"][0] == review["kind"],
                    "Invalid admission",
                )
                selected[cid] = (record, row)
                totals[group] += 1
            else:
                require(
                    review["decision"] == ("skipped" if skip else "excluded")
                    and "id" not in review,
                    "Wrong review disposition",
                )
    return selected


def check_case(cid, record, row, case, note):
    """Keep the prior capture, config, discovery, label and ancestry checks intact."""
    group = record["focus"]
    require(note["population"] == "relay-" + group, "Stratum mismatch")
    focus = "general" if group == "general" else "enriched"
    return compass_capture_screen.check_case(
        cid,
        dict(record, focus=focus),
        row,
        case,
        dict(note, population="compass-" + focus),
    )


def checked():
    require(SEAL and file_hash(safe_file(DATA, "freeze.json")) == SEAL, "Relay source drift")
    files = read(DATA, "freeze.json")
    require(
        {p.name for p in DATA.iterdir()} == files.keys() | {"freeze.json"},
        "Unexpected source inventory",
    )
    for name, digest in files.items():
        require(file_hash(safe_file(DATA, name)) == digest, "Source manifest drift")
    panel = read(DATA, "frame.json")
    prior = relay_fresh_capture.earlier()
    metadata = read(DATA, "metadata.json")
    require(panel == relay_fresh_capture.frame(metadata, prior), "Frame drift")
    require(
        relay_fresh_capture.panel_seals(metadata, prior) == read(DATA, "panels.json"),
        "Pre-acquisition seal drift",
    )
    records = read(DATA, "search.json")
    selected = verified_ledger(panel["pins"], records, prior)
    draft = read(DATA, "annotations.json")
    notes = draft["cases"]
    require(
        draft == dict(**horizon_screen.STATUS, author=DRAFT, blind_sha256=BLIND, cases=notes),
        "Draft status drift",
    )
    require(notes.keys() == selected.keys() == blind_cases().keys(), "Incomplete admission list")
    seen = compass_capture_screen.seen_operations()
    for cid, case in read(compass_capture_screen.DATA, "annotations.json")["cases"].items():
        seen.add(
            horizon_screen.operation_key(
                read(compass_capture_screen.DATA, cid + ".json"), case["operation"]
            )
        )
    captures = []
    reviews = {}
    labels = Counter()
    direct = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for cid, (record, row) in selected.items():
            case, note = blind_pack(cid)["case"], notes[cid]
            require(
                blind_cases()[cid]["operation"] == {s: note["operation"][s] for s in SIDES},
                "Detached nomination",
            )
            pair, key = check_case(cid, record, row, case, note)
            require(key not in seen, "Repeated operation")
            seen.add(key)
            values = {sid: r["label"] for sid, r in note["labels"].items()}
            labels.update(values.values())
            direct += sum(r["direct_edit"] for r in note["labels"].values())
            captures.append((cid, pair, values))
            reviews[cid] = case["review_data"]
    summary = dict(
        selected=list(selected),
        projects=len(records),
        panels=dict(Counter(r["population"] for r in notes.values())),
        pairs=sum(len(r.get("pairs", [])) for r in records),
        labels=dict(labels),
        direct=direct,
        human_review="pending",
    )
    return captures, notes, summary, reviews


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", metavar="CASE")
    args = parser.parse_args()
    print(json.dumps(blind_pack(args.blind) if args.blind else checked()[2], sort_keys=True))
