"""Write one local, two-engine draft comparison without snapshots or the study matrix."""

import argparse
import hashlib
import json
import os
import re
import sys
import warnings
from pathlib import Path

from codeimpact.models import Recommendation
from codeimpact.real_evaluate import canonical_hash, require
from scripts import compare_impact, impact_metrics
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "semantic-comparison-v1"
SIDES = ("reference", "candidate")
HISTORY = ("shipped", "async", "policy", "transfer", "http")
SUCCESSORS = (
    "safety",
    "receiver",
    "parser",
    "exception",
    "prerequisite",
    "isolation",
    "factory",
    "bypass",
    "dependencies",
    "ranking",
    "combined",
)
MAX_SIZE = 8 * 1024 * 1024
MAX_ROWS = 10_000


def text(value):
    require(
        isinstance(value, str)
        and value.strip()
        and len(value.encode("utf-16-le")) <= 4096
        and not re.search(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", value),
        "Invalid or oversized comparison text",
    )
    return value


def source_bounds(pair, case):
    require(
        canonical_hash(pair.model_dump(mode="json")) == case["inputs_sha256"], "Source pair drift"
    )
    files = {}
    for side in ("base", "head"):
        snapshot = getattr(pair, side).files
        require(canonical_hash(snapshot) == case["revisions"][side], "Revision drift")
        require(len(snapshot) <= 300, "Source file limit exceeded")
        for path, content in snapshot.items():
            require(
                path.endswith(".py")
                and not re.search(r"[\\:]", path)
                and not set(path.split("/")) & {"", ".", ".."},
                "Invalid source path",
            )
            normalized = content.replace("\r\n", "\n").replace("\r", "\n")
            lines = max(1, normalized.count("\n") + int(not normalized.endswith("\n")))
            require(lines <= 200_001, "Source length limit exceeded")
            files.setdefault(text(path), {})[side] = lines
    return files


def span(files, side, path, start, end):
    require(
        type(start) is type(end) is int and 1 <= start <= end <= files.get(path, {}).get(side, 0),
        f"Invalid {side} source range in {path!r}",
    )


def symbol(value, files):
    path, sep, qual = text(value).partition("::")
    require(sep and path in files and "::" not in qual and qual.strip(), "Bad symbol ID")
    return path


def compact_edge(edge):
    ranges = [
        [
            [r[k][coord] for k in ("location", "target_location") for coord in ("line", "end_line")]
            for r in edge[revision]
        ]
        for revision in ("before", "after")
    ]
    return [edge["source"], edge["kind"], edge["target"], *ranges]


def http_evidence(data, name):
    records, withheld, edges, notes = {}, {}, {}, {}
    ranks = {sid: i for i, sid in enumerate(data["orders"][name], 1)}
    for sid in data["labels"]:
        detail = compare_impact.detail(data, sid, name, ranks.get(sid))
        path = detail["edges"]
        if sid in ranks:
            records[sid] = detail["witness"]
        elif prior := detail["prior_witness"]:
            withheld[sid] = prior
            path = [data["baseline"]["edges"][k] for k in prior["evidence_edges"]]
        for edge in path:
            entry = compact_edge(edge)
            require(edges.setdefault(edge["id"], entry) == entry, "Conflicting archived edge")
        reason = detail["exit_reason"] or detail["missing_proof"]
        if reason or any(detail["operations"].values()):
            notes[sid] = dict(
                action="remove" if sid in withheld else "diagnostic",
                kind="Archived operations",
                reason=reason or "Source locations recorded by this engine.",
                operations=detail["operations"],
            )
    return dict(witnesses=records, withheld=withheld, edges=edges, notes=notes)


def scope_evidence(data):
    # Scope stores the HTTP witnesses plus a sparse overlay, not a final table.
    prior = data["witnesses"]
    removed = {s for s, d in data["ledger"].items() if d["remove"]}
    repairs = data["repairs"]
    require(removed == prior.keys() - set(data["orders"]["combined"]), "Scope exclusion drift")
    require(repairs.keys() <= prior.keys() - removed, "Detached scope repair")
    return data | dict(
        witnesses={s: w for s, w in prior.items() if s not in removed} | repairs,
        withheld={s: prior[s] for s in removed},
    )


def historical(cid, case, arm):
    """Require a pinned receipt for this exact arm, case, source and order."""
    if arm == "shipped" and case["population"] in {"general", "enriched"}:
        require({"production", "production_edges"} <= case.keys(), "Missing shipped receipt")
        return "semantic-flow-v1", dict(
            witnesses=case["production"],
            edges={k: compact_edge(e) for k, e in case["production_edges"].items()},
        )

    from scripts import (
        evaluate_argument_dispatch,
        evaluate_batch_pipeline,
        evaluate_exported_helper,
        evaluate_module_scope,
        evaluate_package_dispatch,
    )

    if arm in HISTORY:
        data = compare_impact.load().get(cid)
        name = "combined" if arm == "http" else arm
        source = "http-dispatch-v1"
        if data is None and arm in {"shipped", "http"}:
            # The next screen also retained these two reference records.
            data = compare_impact.read_receipt(
                evaluate_module_scope.DATA, "first-result.json", evaluate_module_scope.FIRST
            )["cases"].get(cid)
            source, name = "module-scope-v1", arm
    else:
        stage = {
            "scope": evaluate_module_scope,
            "package": evaluate_package_dispatch,
            "batch": evaluate_batch_pipeline,
            "exported": evaluate_exported_helper,
            "arguments": evaluate_argument_dispatch,
        }[arm]
        data = compare_impact.read_receipt(stage.DATA, "first-result.json", stage.FIRST)[
            "cases"
        ].get(cid)
        name, source = "combined", stage.DATA.name
    if data is None:
        # A case first captured in a later study has ranks but may lack any
        # archived witness for an older engine. Never copy a newer graph into it.
        return None, None
    require(
        all(data[key] == case[key] for key in ("inputs_sha256", "direct", "labels"))
        and data["orders"][name] == case["orders"][arm],
        "Historical order or source drift",
    )
    if source == "http-dispatch-v1":
        data = http_evidence(data, name)
    elif arm == "scope":
        data = scope_evidence(data)
    elif arm == "shipped":
        data = dict(
            witnesses=data["shipped"],
            edges={k: compact_edge(e) for k, e in data["shipped_edges"].items()},
        )
    elif arm == "http":
        data = dict(witnesses=data["witnesses"], edges=data["edges"])
    return source, data


def operations(record):
    """Use named operation sites only. Do not treat arbitrary proof arrays as ranges."""
    result = {}
    for side, key in (("base", "before"), ("head", "after")):
        facts = record.get(key) or {}
        locations = result[side] = {}
        for name in (
            "operation",
            "failure",
            "handler",
            "edit",
            "edited",
            "guard",
            "call",
            "dispatch",
            "construction",
            "assignment",
            "constructor_guard",
            "acceptance",
            "parse_call",
            "binding",
            "fixture",
            "loop",
            "application",
            "excluded",
            "selected",
            "registration",
        ):
            item = facts.get(name)
            if (
                isinstance(item, list)
                and len(item) == 3
                and isinstance(item[0], str)
                and item[0].endswith(".py")
            ):
                locations[name] = item
        if isinstance(facts.get("operations"), dict):
            for name, site in facts["operations"].items():
                if isinstance(site, list) and len(site) == 3 and isinstance(site[0], str):
                    locations.setdefault(name, site)
        for name in ("sites", "calls", "bindings"):
            group = facts.get(name)
            if isinstance(group, list):
                for i, site in enumerate(group, 1):
                    if name == "sites" or (isinstance(site, list) and len(site) == 3):
                        if site not in locations.values():
                            locations[f"{name.removesuffix('s')} {i}"] = site
    return result


def decision(data, sid, current):
    if current:
        return dict(
            action=current["action"],
            kind=current["kind"],
            reason=current["reason"],
            operations=operations(current),
        )
    if note := data.get("notes", {}).get(sid):
        return note
    for key in (
        "receivers",
        "arguments",
        "factory",
        "ledger",
        "batch_ledger",
        "formatter",
        "registry",
    ):
        note = data.get(key, {}).get(sid)
        if isinstance(note, dict) and note.get("reason"):
            return dict(
                action="diagnostic",
                kind=note.get("slice", key),
                reason=note["reason"],
                operations=operations(note.get("proof") or note),
            )
    return None


def validate_decision(note, files, rank, withheld):
    if note is None:
        return
    text(note["kind"])
    text(note["reason"])
    action = note["action"]
    require(action in {"add", "upgrade", "remove", "retain", "diagnostic"}, "Unknown decision")
    if action in {"add", "upgrade"}:
        require(rank is not None, "Detached positive decision")
    if action == "remove":
        require(rank is None and withheld, "Missing withheld path")
    for side in ("base", "head"):
        ops = note["operations"][side]
        require(len(ops) <= 64, "Operation limit exceeded")
        for key, site in ops.items():
            text(key)
            require(isinstance(site, list) and len(site) == 3, "Invalid operation")
            span(files, side, *site)


def record_edges(files, targets, changes, direct, sid, witness, edges, exported):
    rec = Recommendation.model_validate(witness, strict=True)
    path = rec.evidence_path
    require(
        path
        and path[0] == sid == rec.symbol
        and 1 <= rec.score <= 100
        and len(path) == rec.distance + 1 == len(set(path)) <= 128
        and len(rec.evidence_edges) == rec.distance
        and (rec.distance or direct),
        "Invalid witness",
    )
    for item in path:
        symbol(item, files)
    endpoint = path[-1]
    require(endpoint in changes, "Missing changed target")
    target = changes[endpoint]
    revisions = {}
    for side, key in (("base", "before"), ("head", "after")):
        if location := target[key]:
            span(files, side, target["path"], location["line"], location["end_line"])
            revisions[side] = [location["line"], location["end_line"]]
    require(revisions and target["path"] == symbol(endpoint, files), "Invalid target")
    targets[endpoint] = revisions
    present = set(revisions)
    kinds = []
    for i, edge_id in enumerate(rec.evidence_edges):
        require(edge_id in edges, "Missing edge")
        edge = edges[edge_id]
        source, kind, target_id, before, after = edge
        kinds.append(kind)
        require(
            (source, target_id) == (path[i], path[i + 1])
            and kind in {"module", "import", "fixture", "call"}
            and (before or after)
            and edge_id
            == hashlib.sha256(json.dumps([source, target_id, kind]).encode()).hexdigest(),
            "Broken evidence edge",
        )
        for side, locations in (("base", before), ("head", after)):
            require(isinstance(locations, list) and len(locations) <= 256, "Edge location limit")
            if not locations:
                present.discard(side)
            if locations and i + 1 == rec.distance:
                require(side in revisions, "Target absent from revision")
            for start, end, lo, hi in locations:
                span(files, side, symbol(source, files), start, end)
                span(files, side, symbol(target_id, files), lo, hi)
                if i + 1 == rec.distance:
                    require([lo, hi] == revisions[side], "Inconsistent target range")
        require(exported.setdefault(edge_id, edge) == edge, "Conflicting edge ranges")
    revision = (
        "both"
        if len(present) == 2
        else {"base": "before", "head": "after"}.get(next(iter(present), ""), "mixed")
    )
    category, reason = "conservative", "Conservative module/import dependency"
    if not kinds:
        category, reason = "direct", "Test itself changed"
    elif kinds[0] == "fixture":
        require(revision != "mixed" and set(kinds[1:]) <= {"call"}, "Invalid fixture path")
        category, reason = "resolved", "Resolved fixture dependency"
    elif set(kinds) == {"call"} and not endpoint.endswith("::<module>"):
        category, reason = "resolved", "Resolved call path"
    require(
        rec.reason == reason
        and revision == rec.path_revision
        and witness["kind"] == ("mixed" if revision == "mixed" else category),
        "Witness category or revision drift",
    )


def arm_rows(cid, case, arm, pool, files, changes, targets):
    source, data = "semantic-flow-v1", case
    if arm not in (*SUCCESSORS, "receivers"):
        source, data = historical(cid, case, arm)
    order = impact_metrics.score(case, arm, pool, "all")["picks"]
    ranks = {s: i for i, s in enumerate(order, 1)}
    exported, details = {}, {}
    direct = set(case["direct"])
    for sid in case["labels"]:
        if pool == "unchanged" and sid in direct:
            continue
        rank = ranks.get(sid)
        active, withheld, note = None, None, None
        if data is not None:
            current = None
            if arm == "receivers":
                active, edges = case["receiver_witnesses"].get(sid), case["receiver_edges"]
            elif arm in SUCCESSORS:
                from scripts.semantic_metrics import witness

                active = witness(case, arm, sid)
                current = case["semantic"].get(sid)
                if current and arm not in {"combined", "dependencies", current["kind"]}:
                    current = None
                edges = case["edges"] if current else case["receiver_edges"]
            else:
                active, edges = data["witnesses"].get(sid), data["edges"]
            require((rank is None) == (active is None), "Missing or detached recommendation")
            if rank is None:
                if current and current["action"] == "remove":
                    withheld = case["withheld"].get(sid)
                    require(withheld == case["receiver_witnesses"].get(sid), "Prior witness drift")
                    edges = case["receiver_edges"]
                elif data is not case:
                    withheld = data.get("withheld", {}).get(sid)
                else:
                    withheld = case["receiver_withheld"].get(sid)
                    edges = case["receiver_edges"]
            note = decision(data, sid, current)
            validate_decision(note, files, rank, withheld)
            if active or withheld:
                record_edges(
                    files, targets, changes, sid in direct, sid, active or withheld, edges, exported
                )
        details[sid] = dict(rank=rank, witness=active, withheld=withheld, decision=note)
    scores = {}
    for k in LIMITS:
        metrics = impact_metrics.score(case, arm, pool, k)
        scores[k] = dict(
            picked=len(metrics["picks"]),
            affected=len(metrics["affected_picks"]),
            unaffected=len(metrics["unnecessary_picks"]),
            uncertain=len(metrics["uncertain_picks"]),
            unclassified=len(metrics["unclassified_picks"]),
            missed=len(metrics["missed_affected"]),
            unused=metrics["unused_slots"],
        )
    return details, dict(source=source, edges=exported), scores, order


def compare(cid, case, pair, reference, candidate, pool, budget):
    require(pool in POOLS and budget in LIMITS, "Unknown budget or pool")
    require(all(arm in case["orders"] for arm in (reference, candidate)), "Unknown engine")
    require(len(case["labels"]) <= MAX_ROWS, "Too many tests")
    files = source_bounds(pair, case)
    for sid, label in case["labels"].items():
        require(
            "head" in files[symbol(sid, files)]
            and label
            in {
                "affected",
                "unaffected",
                "uncertain",
                "unclassified",
            },
            "Missing head test or unknown label",
        )
    direct = set(case["direct"])
    require(direct <= case["labels"].keys() and len(direct) == len(case["direct"]), "Invalid edits")
    targets, evidence, scores, details, picks = {}, {}, {}, {}, {}
    changes = {item["symbol"]: item for item in case["changes"]}
    require(len(changes) == len(case["changes"]), "Conflicting changed target")
    for side, arm in zip(SIDES, (reference, candidate), strict=True):
        details[side], evidence[side], scores[side], order = arm_rows(
            cid, case, arm, pool, files, changes, targets
        )
        picks[side] = dict.fromkeys(order[: scores[side][budget]["picked"]])
    rows = []
    for sid in dict.fromkeys(
        [*picks["candidate"], *picks["reference"], *sorted(details["candidate"])]
    ):
        a, b = sid in picks["reference"], sid in picks["candidate"]
        status = ("remains" if a else "enters") if b else ("exits" if a else "outside")
        rows.append(
            dict(
                test=sid,
                label=case["labels"][sid],
                direct=sid in direct,
                status=status,
                **{s: details[s][sid] for s in SIDES},
            )
        )
    return dict(
        version=VERSION,
        review="draft",
        case=text(cid),
        repository=text(case["repository"]),
        population=text(case["population"]),
        pool=pool,
        budget=budget,
        reference=reference,
        candidate=candidate,
        evidence=evidence,
        targets=targets,
        provenance=dict(inputs_sha256=case["inputs_sha256"], files=files, **case["revisions"]),
        rows=rows,
        budget_scores=scores,
    )


def encode(view):
    raw = (json.dumps(view, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    require(len(raw) <= MAX_SIZE, "Comparison exceeds 8 MiB")
    return raw


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in dict(
        case="recv_document",
        reference="receivers",
        candidate="combined",
        pool="unchanged",
        budget="all",
        output="-",
    ).items():
        parser.add_argument("--" + name, default=os.environ.get(name.upper()) or default)
    args = parser.parse_args(argv)
    try:
        from scripts.evaluate_semantic_flow import load
        from scripts.semantic_inputs import snapshots

        report = load()
        require(
            type(report["version"]) is int and report["version"] == 1, "Unknown receipt version"
        )
        require(report["review"] == "draft" and args.case in report["cases"], "Unknown draft case")
        row = report["cases"][args.case]
        # Loading a historical snapshot also parses unrelated Python files
        # from earlier screens. Invalid escape warnings there concern that
        # upstream data. Source identity and range failures still propagate.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            pair = snapshots(args.case)
        raw = encode(
            compare(
                args.case,
                row,
                pair,
                args.reference,
                args.candidate,
                args.pool,
                args.budget,
            )
        )
        if args.output == "-":
            sys.stdout.buffer.write(raw)
        else:
            with Path(args.output).open("xb") as stream:
                stream.write(raw)
    except (OSError, KeyError, TypeError, ValueError, AttributeError, IndexError) as exc:
        parser.error(f"Cannot export comparison — {exc}")


if __name__ == "__main__":
    main()
