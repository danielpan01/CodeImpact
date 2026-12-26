"""Export two offline orders and bounded, revision-specific lifecycle evidence."""

import argparse
import hashlib
import json
import os
import re
import sys
import warnings
from pathlib import Path

from codeimpact.analyzer import build_index
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import export_semantic_comparison as archive
from scripts import impact_metrics
from scripts.argument_syntax import DECLINE
from scripts.lifecycle_driver import CONTRACT, SHA256
from scripts.lifecycle_engine import ARMS as NEW
from scripts.lifecycle_engine import SLICES
from scripts.lifecycle_evidence import KINDS, validate_sites
from scripts.lifecycle_ir import LIMITS as BOUNDS
from scripts.lifecycle_ir import Revision
from scripts.review_lifecycle_flow import review_view as engine_view
from scripts.transfer_scores import LIMITS, POOLS

RULES = (set(SLICES) - {"bypass", "strengthening"}) | {"dependencies"}
FEATURES = {"calls", "closures", "fixtures", "constructor", "setup", "receiver", "inherited"}
MAX_REPORT = 96 * 1024 * 1024
VERSION = "lifecycle-comparison-v1"
OLD = (
    *archive.HISTORY,
    "scope",
    "package",
    "batch",
    "exported",
    "arguments",
    "receivers",
    "semantic",
)
REVISIONS = (("base", "before"), ("head", "after"))
DRIVER = dict(
    id=CONTRACT, sha256=SHA256, pytest="7.4.4", pluggy="1.3.0", xdist="3.5.0", metadata="3.1.1"
)


def validated(case, pair):
    """Require the checked historical data and original pool, even on ranking-only exports."""
    prior = case["prior"]
    require(
        all(
            prior[key] == case[key]
            for key in ("labels", "changes", "repository", "direct", "inputs_sha256", "revisions")
        ),
        "Detached historical review",
    )
    require(len(case["labels"]) <= archive.MAX_ROWS, "Too many tests")
    files = archive.source_bounds(pair, case)
    for sid, label in case["labels"].items():
        require(
            "head" in files[archive.symbol(sid, files)]
            and label in {"affected", "unaffected", "uncertain", "unclassified"},
            "Bad head test",
        )
    require(
        len(set(case["direct"])) == len(case["direct"])
        and set(case["direct"]) <= case["labels"].keys(),
        "Bad direct edits",
    )
    return files


class Source:
    """Indexes live only for the requested pair. Export reachable metadata, never snapshots."""

    def __init__(self, case, pair):
        self.pair = pair
        self.case = case
        self.files = validated(case, pair)
        self.identity = (case["inputs_sha256"], canonical_hash(case["changes"]))
        self.revisions = None
        self.changes = {change["symbol"]: change for change in case["changes"]}
        require(len(self.changes) == len(case["changes"]), "Duplicate change")
        self.ranges = {}
        self.lines = {}

    def definition(self, definitions, rev, sid):
        path = archive.symbol(sid, self.files)
        if rev not in self.ranges:
            self.ranges[rev] = build_index(getattr(self.pair, rev)).ranges
        location = self.ranges[rev].get(sid)
        require(location is not None, f"Missing {rev} definition {sid}")
        bounds = [location.line, location.end_line]
        archive.span(self.files, rev, path, *bounds)
        definitions.setdefault(sid, {})[rev] = bounds
        return bounds

    def evidence(self, definitions, edges, targets):
        for source, _, target, base, head in edges.values():
            for rev, locations in (("base", base), ("head", head)):
                if not locations:
                    continue
                start, end = self.definition(definitions, rev, source)
                expected = self.definition(definitions, rev, target)
                for a, b, c, d in locations:
                    require(
                        start <= a <= b <= end and [c, d] == expected,
                        f"Detached {rev} edge {source} → {target}",
                    )
        for sid, sites in targets.items():
            for rev, expected in sites.items():
                require(
                    self.definition(definitions, rev, sid) == expected,
                    f"Invalid changed definition {sid}",
                )

    def step(self, definitions, rev, item):
        require(
            set(item) == {"symbol", "kind", "detail", "site"} and item["kind"] in KINDS,
            "Bad lifecycle transition",
        )
        archive.text(item["detail"])
        site = item["site"]
        require(isinstance(site, list) and len(site) == 3, "Bad step range")
        path, a, b = site
        archive.span(self.files, rev, *site)
        start, end = self.definition(definitions, rev, item["symbol"])
        require(
            archive.symbol(item["symbol"], self.files) == path and start <= a <= b <= end,
            "Lifecycle site outside definition",
        )
        if (rev, path) not in self.lines:
            raw = getattr(self.pair, rev).files[path]
            self.lines[rev, path] = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        line = self.lines[rev, path][a - 1].strip()
        # Excerpts are displayed literally. Omit long or control-bearing lines.
        excerpt = (
            line
            if (
                0 < len(line) <= 240
                and not re.search(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", line)
            )
            else None
        )
        return item | dict(excerpt=excerpt)

    def trace(self, definitions, sid, record, witness):
        contract = record.get("contract")
        require(contract in (None, DRIVER["id"]), "Unknown driver contract")
        action = record["action"]
        features = record.get("features", [])
        require(
            record["kind"] in RULES
            and isinstance(features, list)
            and all(isinstance(f, str) and f in FEATURES for f in features)
            and features == sorted(set(features))
            and (not features or (record["kind"] != "driver" and action != "retain")),
            "Unknown or conflicting mechanism",
        )
        if action == "retain" and not record.get("before") and not record.get("after"):
            require(contract is None, "Missing driver trace")
            return None
        old = self.case["prior"]["witnesses"].get(sid)
        if action == "remove":
            require(
                old
                and witness == old
                and old["kind"] == "conservative"
                and old["path_revision"] == "both",
                "Only an unchanged bilateral fallback can be withheld",
            )
        if action in ("add", "upgrade"):
            require(
                (
                    not old
                    if action == "add"
                    else old and old["reason"] == "Conservative module/import dependency"
                ),
                "Lifecycle decision contradicts semantic predecessor",
            )
        require(
            (record["kind"] == "driver") == bool(contract) and (not contract or action == "add"),
            "Driver delivery cannot suppress or strengthen an existing path",
        )
        trace = dict(contract=DRIVER if contract else None, features=features)
        require(witness and action in {"add", "remove", "upgrade", "retain"}, "No evidence")
        for rev, key in REVISIONS:
            facts = record.get(key)
            require(
                isinstance(facts, dict)
                and isinstance(facts.get("steps"), list)
                and 3 <= len(facts["steps"]) <= BOUNDS["steps"],
                "Missing lifecycle proof",
            )
            steps = trace[rev] = [self.step(definitions, rev, step) for step in facts["steps"]]
            kinds = [step["kind"] for step in steps]
            target = facts["target"]
            require(
                steps[0]["symbol"] == sid
                and steps[-1]["symbol"] == target
                and kinds[0] == "test"
                and kinds[-1] == "operation"
                and not set(kinds[1:-1]) & {"operation", "test"}
                and ("driver" in kinds) == bool(contract),
                "Invalid lifecycle sequence",
            )
            require(
                target in self.changes
                and self.changes[target][key]
                and self.changes[target][key]
                == dict(zip(("line", "end_line"), definitions[target][rev], strict=True)),
                "Unchanged operation",
            )
            if action in ("add", "upgrade"):
                path = witness["evidence_path"]
                require(
                    witness["path_revision"] == "both"
                    and path[-1] == target
                    and set(path) <= {s["symbol"] for s in steps},
                    "Lifecycle witness mismatch",
                )
                if witness["reason"] == "Resolved fixture dependency":
                    require(
                        any(s["symbol"] == path[1] and s["kind"] == "fixture" for s in steps),
                        "Fixture binding drift",
                    )
        require(trace["base"][-1]["symbol"] == trace["head"][-1]["symbol"], "Different targets")
        # The inference validator shares one bounded syntax budget per side as
        # well. Re-check the complete record every time, including self-pairs.
        if self.revisions is None:
            try:
                self.revisions = (Revision(self.pair.base), Revision(self.pair.head))
            except DECLINE as exc:
                raise ValueError("Invalid proof source") from exc
        validate_sites(self.pair, sid, record, revisions=self.revisions)
        return trace


def project(cid, case, arm, pool, source, definitions, targets, traces):
    if arm in OLD:
        prior = case["prior"]
        name = "combined" if arm == "semantic" else arm
        require(prior["orders"][name] == case["orders"][arm], "Historical order drift")
        return archive.arm_rows(cid, prior, name, pool, source.files, source.changes, targets)
    scores = {}
    for k in LIMITS:
        m = impact_metrics.score(case, arm, pool, k)
        scores[k] = dict(
            picked=len(m["picks"]),
            affected=len(m["affected_picks"]),
            unaffected=len(m["unnecessary_picks"]),
            uncertain=len(m["uncertain_picks"]),
            unclassified=len(m["unclassified_picks"]),
            missed=len(m["missed_affected"]),
            unused=m["unused_slots"],
        )
    order = impact_metrics.score(case, arm, pool, "all")["picks"]
    ranks = {s: i for i, s in enumerate(order, 1)}
    details, exported = {}, {}
    direct = set(case["direct"])
    for sid in case["labels"]:
        if pool == "unchanged" and sid in direct:
            continue
        rank = ranks.get(sid)
        try:
            active, withheld, note, edges = engine_view(case, arm, sid)
        except KeyError as exc:
            raise ValueError("Missing experiment archive") from exc
        require(
            (rank is None) == (active is None) and not (withheld and (active or sid in direct)),
            "Detached recommendation",
        )
        witness = active or withheld
        if witness:
            archive.record_edges(
                source.files, targets, source.changes, sid in direct, sid, witness, edges, exported
            )
        decision = None
        if note:
            decision = archive.decision({}, sid, note)
            if "stops" in note:
                stops = note["stops"]
                require(
                    note["action"] == "retain"
                    and isinstance(stops, dict)
                    and set(stops) == {"before", "after"},
                    "Detached unsupported step",
                )
                decision["operations"] = {
                    rev: dict(unsupported_step=stops[key]) for rev, key in REVISIONS
                }
            archive.validate_decision(decision, source.files, rank, withheld)
            require(note == case["lifecycle"].get(sid), "Detached explanation")
            if trace := source.trace(definitions, sid, note, witness):
                traces[sid] = trace
                decision["operations"] = {
                    rev: {
                        "operation": trace[rev][-1]["site"],
                        "definition": [
                            trace[rev][-1]["site"][0],
                            *definitions[trace[rev][-1]["symbol"]][rev],
                        ],
                    }
                    for rev, _ in REVISIONS
                }
            elif active and sid not in case["prior"]["witnesses"]:
                # review_view verifies the exact, previously withheld fallback
                # against both archives. This veto precedes every new slice.
                prior = case["prior"]["semantic"].get(sid, {})
                require(
                    note["action"] == "retain"
                    and note["kind"] == "fields"
                    and prior.get("action") == "remove"
                    and prior.get("kind") == "isolation",
                    "Missing fallback restoration history",
                )
                decision["kind"] = "restored"
        else:
            # The historical HTTP contract is external as well. Keep its decision
            # only for the same archived bilateral witness and the same edge sites.
            prior = case["prior"]
            original = prior["semantic"].get(sid)
            if (
                active
                and original
                and original["kind"] == "prerequisite"
                and original["action"] == "add"
                and active == prior["witnesses"].get(sid)
            ):
                require(
                    arm != "source"
                    and active["path_revision"] == "both"
                    and all(edges[e] == prior["edges"][e] for e in active["evidence_edges"]),
                    "Unverified inherited prerequisite",
                )
                decision = archive.decision(prior, sid, original)
                archive.validate_decision(decision, source.files, rank, withheld)
        details[sid] = dict(rank=rank, witness=active, withheld=withheld, decision=decision)
    return details, dict(source="lifecycle-flow-v1", edges=exported), scores, order


def compare(cid, case, pair, reference, candidate, pool, budget, *, source=None):
    require(pool in POOLS and budget in LIMITS, "Bad budget or pool")
    require(
        all(a in (*OLD, *NEW) and a in case["orders"] for a in (reference, candidate)),
        "Unknown engine",
    )
    source = source or Source(case, pair)
    require(
        source.pair is pair
        and source.case is case
        and source.identity == (case["inputs_sha256"], canonical_hash(case["changes"]))
        and source.files == validated(case, pair),
        "Wrong source pair",
    )
    targets, evidence, scores, details, picks = {}, {}, {}, {}, {}
    definitions = {}
    lifecycle = dict(definitions=definitions)
    for side, arm in zip(archive.SIDES, (reference, candidate), strict=True):
        traces = lifecycle[side] = {}
        details[side], evidence[side], scores[side], order = project(
            cid, case, arm, pool, source, definitions, targets, traces
        )
        picks[side] = set(order[: scores[side][budget]["picked"]])
        source.evidence(definitions, evidence[side]["edges"], targets)
    direct = set(case["direct"])
    rows = []
    for sid in sorted(details["candidate"]):
        source.definition(definitions, "head", sid)
        a, b = sid in picks["reference"], sid in picks["candidate"]
        status = ("remains" if a else "enters") if b else ("exits" if a else "outside")
        rows.append(
            dict(
                test=sid,
                label=case["labels"][sid],
                direct=sid in direct,
                status=status,
                **{s: details[s][sid] for s in archive.SIDES},
            )
        )
    rows.sort(
        key=lambda r: (
            (0, r["candidate"]["rank"])
            if r["test"] in picks["candidate"]
            else (1, r["reference"]["rank"])
            if r["test"] in picks["reference"]
            else (2, r["test"])
        )
    )
    view = dict(
        version=VERSION,
        review="draft",
        case=archive.text(cid),
        repository=archive.text(case["repository"]),
        population=archive.text(case["population"]),
        pool=pool,
        budget=budget,
        reference=reference,
        candidate=candidate,
        evidence=evidence,
        targets=targets,
        provenance=dict(
            inputs_sha256=case["inputs_sha256"], files=source.files, **case["revisions"]
        ),
        rows=rows,
        budget_scores=scores,
        lifecycle=lifecycle,
    )
    require(len(definitions) <= 2 * archive.MAX_ROWS, "Definition limit")
    view["checksum"] = hashlib.sha256(archive.encode(view)).hexdigest()
    return view


def materialized(root, digest):
    """Opt-in shortcut. An existing file is never a trust anchor."""
    path = safe_file(root, "reports/lifecycle-flow-v1.json")
    with path.open("rb") as reader:
        raw = reader.read(MAX_REPORT + 1)
    require(
        len(raw) <= MAX_REPORT and hashlib.sha256(raw).hexdigest() == digest,
        "Unverified materialization. Run make evaluate-lifecycle-flow",
    )
    report = json.loads(raw)
    require(
        report["review"] == "draft" and report["independent_review"] == "pending",
        "Invalid draft metadata",
    )
    return report


def load_case(cid, fast):
    from scripts import evaluate_lifecycle_flow as study
    from scripts import lifecycle_receipt
    from scripts.scope_study import ROOT

    if fast:
        pins = study.pins()
        lifecycle_receipt.seals(pins["freeze"], pins["source"])
        report = materialized(ROOT, pins["report"])
    else:
        report = study.load()
    require(report["review"] == "draft" and cid in report["cases"], "Unknown draft case")
    case = report["cases"][cid]
    lifecycle_receipt.validate_case(case)
    return case


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--materialized",
        action="store_true",
        default=os.environ.get("MATERIALIZED") == "1",
        help="Require a verified local report created with make evaluate-lifecycle-flow",
    )
    for name, default in dict(
        case="sem_collection",
        reference="semantic",
        candidate="combined",
        pool="unchanged",
        budget="all",
        output="-",
    ).items():
        parser.add_argument("--" + name, default=os.environ.get(name.upper()) or default)
    args = parser.parse_args(argv)
    try:
        from scripts import lifecycle_inputs

        case = load_case(args.case, args.materialized)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            pair = lifecycle_inputs.snapshots(args.case)
            raw = archive.encode(
                compare(
                    args.case, case, pair, args.reference, args.candidate, args.pool, args.budget
                )
            )
        if args.output == "-":
            sys.stdout.buffer.write(raw)
        else:
            with Path(args.output).open("xb") as stream:
                stream.write(raw)
    except (ValueError, OSError, TypeError, AttributeError, KeyError, IndexError) as exc:
        parser.error(f"Cannot export comparison — {exc}")


if __name__ == "__main__":
    main()
