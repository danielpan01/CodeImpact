"""Export local Atlas investigations with a frozen Safe Runner reference.

The study projection contains both complete orders. A cut is a viewing
preference, independent of the projection pinned by the browser build.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import warnings
from functools import partial
from pathlib import Path

from codeimpact.real_evaluate import canonical_hash, require
from scripts import export_lifecycle_comparison as lifecycle
from scripts import export_semantic_comparison as archive
from scripts.saferunner_setup import CONTRACT
from scripts.scope_study import ROOT
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "atlas-comparison-v1"
ARMS = ("combined", "conditional", "ranking")
PHASES = set(
    "test import setup fixture activation factory binding registration invocation guard "
    "yield iteration argument operation bypass teardown return constructor receiver plugin "
    "request prerequisite definition allocation exception storage".split()
)
TRANSLATE = {
    "branch": "guard",
    "invoke": "invocation",
    "method": "invocation",
    "field": "storage",
    "alias": "binding",
}
SCENARIOS = {
    "plugin": "pytest-explicit-v1",
    "factory": "pytest-explicit-v1",
    "fixture": "pytest-explicit-v1",
    "registration": "flask-registration-v1",
    "framework": "drf-fields-v1",
    "generator": "session-first-v1",
}
PINS = ROOT / "web/src/atlas-index.json"
READER = ROOT / "web/scripts/check-comparisons.mjs"


def checksum(value):
    return hashlib.sha256(archive.encode(value)).hexdigest()


def point(lines, coord):
    line, col, end, stop = coord
    require(
        type(col) is type(stop) is int
        and 0 <= col <= 200_000
        and 0 <= stop <= 200_000
        and (line < end or col < stop),
        "Invalid UTF-8 coordinates",
    )
    for row, offset in ((line, col), (end, stop)):
        raw = lines[row - 1].encode()
        require(offset <= len(raw), "Column outside source")
        raw[:offset].decode("utf-8", errors="strict")


class Sites:
    """Per-case source metadata. Never share line tables between revisions."""

    @staticmethod
    def prepare(prior, pair):
        row = prior | dict(
            revisions={k: canonical_hash(getattr(pair, k).files) for k in ("base", "head")}
        )
        return lifecycle.Source(row | dict(prior=row), pair)

    def __init__(self, source):
        self.source = source
        self.definitions = {}
        self.targets = {}

    def step(self, rev, step, terminal, *, previous):
        symbol = step["symbol"]
        path = archive.symbol(symbol, self.source.files)
        raw = step["site"]
        require(isinstance(raw, list), "Invalid site")
        if previous:
            phase = TRANSLATE.get(step["kind"], step["kind"])
            require(len(raw) == 3 and raw[0] == path, "Detached previous site")
            coord = terminal if terminal else [raw[1], None, raw[2], None]
            require(coord[::2] == raw[1:], "Conflicting previous expression")
        else:
            phase = step["phase"]
            coord = raw
        require(
            phase in PHASES and len(coord) == 4 and (not terminal or coord == terminal),
            "Invalid phase or terminal",
        )
        a, _, b, _ = coord
        archive.span(self.source.files, rev, path, a, b)
        start, end = self.source.definition(self.definitions, rev, symbol)
        require(start <= a <= b <= end, "Step outside definition")
        key = rev, path
        if key not in self.source.lines:
            text = getattr(self.source.pair, rev).files[path]
            self.source.lines[key] = re.split(r"\r\n?|\n", text)
        lines = self.source.lines[key]
        if not previous or terminal:
            point(lines, coord)
        snippet = lines[a - 1]
        if (
            len(snippet) > 240
            or not snippet.strip()
            or re.search(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", snippet)
        ):
            snippet = None
        return dict(
            phase=phase,
            symbol=symbol,
            site=coord,
            snippet=snippet,
            detail=archive.text(step["detail"]),
        )

    def proof(self, sid, row, *, previous=False):
        if row is None:
            return None
        require(isinstance(row, dict) and row, "Invalid proof")
        action = row["action"]
        assumptions = row.get("assumptions", [])
        if previous and assumptions == CONTRACT:
            assumptions = ["testcase-setup-v1"]
        drivers = {"setup": "testcase-setup-v1"} if previous else SCENARIOS
        require(
            action in ("add", "upgrade", "exclude", "retain")
            and isinstance(assumptions, list)
            and len(assumptions) <= 1
            and (not assumptions or action in {"add", "upgrade"})
            and (
                not assumptions
                or (row["kind"] in drivers and assumptions == [drivers[row["kind"]]])
            ),
            "Unsupported scenario",
        )
        result = dict(
            kind=archive.text(row["kind"]),
            reason=archive.text(row["reason"]),
            action=action,
            assumptions=assumptions,
        )
        if action == "retain":
            require("before" not in row and "after" not in row, "Unexpected retain trace")
            return result
        target = row["before"]["target"]
        require(
            target == row["after"]["target"] != sid
            and target in self.source.changes
            and self.source.changes[target]["status"] == "modified",
            "Unmatched changed operation",
        )
        for rev, field in lifecycle.REVISIONS:
            facts = row[field]
            expression = facts["expression"]
            raw = facts["steps"]
            require(
                isinstance(expression, list)
                and len(expression) == 4
                and isinstance(raw, list)
                and 2 <= len(raw) <= 32,
                "Invalid operation proof",
            )
            steps = result[rev] = [
                self.step(rev, s, expression if i == len(raw) - 1 else None, previous=previous)
                for i, s in enumerate(raw)
            ]
            require(
                steps[0]["symbol"] == sid
                and steps[0]["phase"] == "test"
                and steps[-1]["symbol"] == target
                and steps[-1]["phase"] == "operation"
                and all(s["phase"] not in {"test", "operation"} for s in steps[1:-1])
                and (action == "exclude") == any(s["phase"] == "bypass" for s in steps),
                "Unconnected execution proof",
            )
            change = self.source.changes[target]
            bounds = self.definitions[target][rev]
            require(
                change[field] == dict(zip(("line", "end_line"), bounds, strict=True))
                and change["path"] == target.partition("::")[0],
                "Detached change range",
            )
            require(
                self.targets.setdefault(target, {}).setdefault(rev, bounds) == bounds,
                "Conflicting change",
            )
        return result


def project(cid, case, prior, pair, candidate, rationale):
    return _project(cid, case, prior, Sites.prepare(prior, pair), candidate, rationale)


def _project(cid, case, prior, source, candidate, rationale):
    """Project two authenticated orders without synthetic graph edges."""
    require(candidate in ARMS, "Unknown candidate")
    # A revoked predecessor proof needs a separately authenticated replacement.
    # It is never itself a bypass or valid evidence for a restored fallback.
    require(not case.get("invalid"), "Unprojectable safety withdrawal")
    labels = prior["labels"]
    before, after = prior["orders"]["combined"], case["orders"][candidate]
    require(
        all(
            case[k] == prior[k]
            for k in ("inputs_sha256", "labels", "direct", "changes", "population")
        )
        # Earlier screens archived the case ID in place of the project slug.
        and prior["repository"] in {cid, case["repository"]}
        and case["orders"]["safe_runner"] == before
        and set(before) == prior["witnesses"].keys()
        and all(len(set(a)) == len(a) and set(a) <= labels.keys() for a in (before, after))
        and case["decisions"].keys() <= labels.keys()
        and prior["decisions"].keys() <= labels.keys()
        and all(
            isinstance(note, dict) and note
            for table in (case["decisions"], prior["decisions"])
            for note in table.values()
        ),
        "Detached reference, decision or order",
    )
    sites = Sites(source)
    ranks = {sid: i for i, sid in enumerate(before, 1)}
    current = {sid: i for i, sid in enumerate(after, 1)}
    direct = set(prior["direct"])
    rows, edges = [], {}
    for sid, label in sorted(labels.items()):
        sites.source.definition(sites.definitions, "head", sid)
        witness = prior["witnesses"].get(sid)
        if witness:
            archive.record_edges(
                sites.source.files,
                sites.targets,
                sites.source.changes,
                sid in direct,
                sid,
                witness,
                prior["edges"],
                edges,
            )
        basis = prior["categories"]["combined"].get(sid)
        inherited = {"conditional": "pytest-json-v1", "prerequisite": "aiohttp-signal-v1"}.get(
            basis
        )
        require(
            (basis is not None) == (witness is not None)
            and (
                not inherited
                or (witness["kind"] == "resolved" and witness["path_revision"] == "both")
            ),
            "Detached historical framework path",
        )
        previous = sites.proof(sid, prior["decisions"].get(sid), previous=True)
        if previous and previous["action"] != "retain":
            require(
                witness
                and witness["path_revision"] == "both"
                and witness["evidence_path"][-1] == previous["head"][-1]["symbol"],
                "Detached Safe Runner proof",
            )
        note = case["decisions"].get(sid)
        if note and note.get("assumptions") and candidate != "conditional":
            assumptions = note["assumptions"]
            require(
                note["action"] in {"add", "upgrade"}
                and isinstance(assumptions, list)
                and len(assumptions) == 1
                and note["kind"] in SCENARIOS
                and assumptions[0] == SCENARIOS[note["kind"]],
                "Unknown omitted scenario",
            )
            note = dict(
                action="retain",
                kind="scenario",
                reason=(
                    f"This arm omits {assumptions[0]}. "
                    "Open the conditional arm to inspect its prerequisites."
                ),
            )
        proof = sites.proof(sid, note)
        action = proof["action"] if proof else "retain"
        require(
            (sid not in ranks and sid in current and action == "add" and sid not in direct)
            or (
                action in {"exclude", "upgrade"}
                and sid not in direct
                and (sid in current) == (action == "upgrade")
                and witness
                and witness["kind"] == "conservative"
                and witness["path_revision"] == "both"
            )
            or (action == "retain" and (sid in current) == (sid in ranks)),
            "Unsupported rank change or unverified operation",
        )
        require(not inherited or action == "retain", "Historical driver replaced")
        reason = rationale(sid)
        rows.append(
            dict(
                test=sid,
                direct=sid in direct,
                label=label,
                rationale=archive.text(reason) if reason is not None else None,
                reference=dict(rank=ranks.get(sid), witness=witness, withheld=None, decision=None),
                rank=current.get(sid),
                previous=previous,
                inherited=inherited,
                proof=proof,
            )
        )
    sites.source.evidence(sites.definitions, edges, sites.targets)
    require(len(sites.definitions) <= 2 * archive.MAX_ROWS, "Too many definitions")
    return dict(
        case=archive.text(cid),
        repository=archive.text(case["repository"]),
        population=archive.text(case["population"]),
        review="draft",
        reference="safe_runner",
        candidate=candidate,
        provenance=dict(
            inputs_sha256=prior["inputs_sha256"],
            files=sites.source.files,
            **sites.source.case["revisions"],
        ),
        targets=sites.targets,
        definitions=sites.definitions,
        graph=dict(source="safe-runner-v1", edges=edges),
        rows=rows,
        counts=[len(labels), len(before), len(after)],
    )


def envelope(study, pool, budget):
    require(pool in POOLS and budget in LIMITS, "Invalid review pool or budget")
    value = dict(version=VERSION, study=study, pool=pool, budget=budget)
    return value | dict(checksum=checksum(value))


def projections(cases, arms, *, stream=False):
    from scripts import atlas_inputs

    pairs = (
        atlas_inputs.iter_pairs()
        if stream
        else ((cid, atlas_inputs.snapshots(cid)) for cid in sorted(cases))
    )
    visited = set()
    for cid, pair in pairs:
        require(cid in cases and cid not in visited, "Detached source inventory")
        visited.add(cid)
        case = cases[cid]
        prior = atlas_inputs.reference(cid, case)
        # One request, two separately indexed snapshots. Projection dictionaries
        # and decisions are rebuilt for every arm, including on ranking-only cuts.
        source = Sites.prepare(prior, pair)
        for arm in arms:
            try:
                yield _project(cid, case, prior, source, arm, partial(atlas_inputs.rationale, cid))
            except (ValueError, KeyError, TypeError) as e:
                raise ValueError(f"Could not project {cid} {arm} — {e}") from e
    require(visited == cases.keys(), "Missing source pair")


def stream(cases, *, index=False):
    """Only the checked local report can generate release pins. Never trust an upload."""
    iterator = projections(cases, ARMS, stream=True)
    if index:
        digests = json.loads(PINS.read_bytes())
        require(
            set(digests) == {"parcel_rates"} and not cases.keys() & digests.keys(),
            "Release pins already exist",
        )
        for study in iterator:
            digests.setdefault(study["case"], {})[study["candidate"]] = checksum(study)
        with PINS.open("w") as stream:
            json.dump(digests, stream, sort_keys=True, indent=2)
            stream.write("\n")
        print("Case digests", len(digests))
        return
    with subprocess.Popen(
        ["node", str(READER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:
        try:
            for study in iterator:
                for pool, k in (("whole_head", "all"), ("unchanged", "5")):
                    child.stdin.write(archive.encode(envelope(study, pool, k)))
            child.stdin.close()
            reply = child.stdout.read(4096)
            require(child.wait(timeout=90) == 0, "TypeScript validation failed")
        except BaseException:
            child.kill()
            raise
    stats = json.loads(reply)
    require(stats["files"] == len(cases) * len(ARMS) * 2, "Incomplete Atlas comparison stream")
    print(json.dumps(stats, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--index", action="store_true", help="Create browser study pins once")
    group.add_argument("--check", action="store_true", help="Stream every projection to TypeScript")
    for name, default in dict(
        case="life_collector", candidate="combined", budget="all", pool="unchanged", output="-"
    ).items():
        parser.add_argument("--" + name, default=os.environ.get(name.upper()) or default)
    args = parser.parse_args()
    try:
        from scripts import evaluate_atlas

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            cases = evaluate_atlas.load()["cases"]
            if args.index or args.check:
                return stream(cases, index=args.index)
            require(args.case in cases, "Unknown case")
            study = next(projections({args.case: cases[args.case]}, [args.candidate]))
            require(
                json.loads(PINS.read_bytes())[args.case][args.candidate] == checksum(study),
                "Browser release differs",
            )
            raw = archive.encode(envelope(study, args.pool, args.budget))
            if args.output == "-":
                sys.stdout.buffer.write(raw)
            else:
                with Path(args.output).open("xb") as output:
                    output.write(raw)
    except (
        ValueError,
        OSError,
        TypeError,
        AttributeError,
        KeyError,
        IndexError,
        ImportError,
    ) as exc:
        parser.error(f"Cannot export Atlas comparison — {exc}")


if __name__ == "__main__":
    main()
