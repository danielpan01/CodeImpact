"""Offline isolation of test roots from changes admitted by a closed source contract."""

import ast
import warnings
from dataclasses import dataclass, field
from itertools import pairwise

from codeimpact.analyzer import module_name
from codeimpact.discovery import is_test_file
from codeimpact.models import AnalysisRequest, Report
from scripts.argument_syntax import DECLINE, one
from scripts.scope_companion import Blocked, check
from scripts.scope_engine import FALLBACK, MODULE, adjacency, closure

MAX_FILES = 48
MAX_SOURCE = 250_000
MAX_NODES = 32_000
MAX_EDGES = 1024
MAX_TESTS = 128
SIDES = ("before", "after")


@dataclass
class Projection:
    """A short-lived store of source facts. A claim awaits a graph veto."""

    pair: AnalysisRequest
    edits: tuple[str, ...]
    rows: dict[str, dict]
    claims: dict[str, str] = field(default_factory=dict)
    # An admitted import may be new in the head. Its *exact* site must match.
    added_import: tuple[str, str, int, int] | None = None

    def propose(self, sid, reason, before, after):
        check(before.get("sites") and after.get("sites"), "Missing bilateral operation")
        self.rows[sid].update(before=before, after=after)
        self.claims[sid] = reason

    def accept(self, report):
        graph = adjacency(report)
        changed = set(report.changed)
        modules = {path + MODULE for path in self.edits}
        edges = {e.id: e for e in report.edges}
        check(len(edges) == len(report.edges), "Duplicate graph edge")
        check(
            all(
                f.before
                and f.after
                and f.before.text == self.pair.base.files[f.path]
                and f.after.text == self.pair.head.files[f.path]
                for f in report.source_files
            )
            and set(self.edits) == {f.path for f in report.source_files},
            "Missing or stale changed source",
        )
        for rec in report.recommendations:
            sid = rec.symbol
            if sid not in self.claims:
                continue
            row = self.rows[sid]
            try:
                check(
                    rec.reason == FALLBACK
                    and rec.path_revision == "both"
                    and rec.evidence_path[-1] in modules
                    and rec.evidence_path[0] == sid
                    and 0 < len(rec.evidence_edges) == len(rec.evidence_path) - 1
                    and all(
                        (edges[e].source, edges[e].target) == step
                        for e, step in zip(
                            rec.evidence_edges, pairwise(rec.evidence_path), strict=True
                        )
                    )
                    and sid not in changed,
                    "Precise evidence, direct edit or an independent endpoint",
                )
                left, right = (closure(graph, sid, changed, side) for side in SIDES)
                for trace in (left, right):
                    check(trace["complete"], "Independent path traversal limit")
                    check(set(trace["targets"]) <= modules, "Additional changed definition")
                    check(rec.evidence_path[-1] in trace["targets"], "Detached graph witness")
                    check(set(rec.evidence_edges) <= set(trace["edges"]), "Missing witness edges")
                check(not set(left["edges"]) - set(right["edges"]), "Base-only dependency")
                for eid in right["edges"]:
                    edge = edges[eid]
                    check(edge.kind != "fixture", "Independent fixture edge")
                    if edge.before:
                        check(edge.revision == "both", "Ambiguous edge provenance")
                        continue
                    where = one(edge.after).location
                    check(
                        edge.kind == "import"
                        and edge.revision == "after"
                        and self.added_import
                        == (edge.source, edge.target, where.line, where.end_line)
                        and where.path + MODULE == edge.source,
                        "Unproved new dependency",
                    )
                row["before"]["dependencies"] = left["edges"]
                row["after"]["dependencies"] = right["edges"]
                row.update(action="remove", reason=self.claims[sid])
            except Blocked as exc:
                row["reason"] = str(exc)


def parse(pair, *, cold):
    """Parse the complete pair with a bounded revision-local syntax inventory."""
    sides = []
    for files in (pair.base.files, pair.head.files):
        syntax = {}
        left = MAX_NODES
        for path, source in sorted(files.items()):
            if sides and not cold and source == pair.base.files[path]:
                tree, size = sides[0][path]
            else:
                tree = ast.parse(source)
                size = sum(1 for _ in ast.walk(tree))
            left -= size
            check(left >= 0, "Syntax tree limit")
            syntax[path] = (tree, size)
        sides.append(syntax)
    return tuple({k: v for k, (v, _) in side.items()} for side in sides)


def contract(pair, edits):
    """Cheap abstention. These syntactic prefilters never authorize suppression."""
    a, b = pair.base.files, pair.head.files
    if len(edits) == 1:
        p = edits[0]
        if "annotations" in b[p] and "from typing import" in b[p]:
            return "isolation", "annotation"
        if is_test_file(p) and all(f == p or f.endswith("/__init__.py") for f in b):
            return "isolation", "companion"
        if ".upper(" in b[p] and "datetime" in b[p]:
            return "bypass", "timestamp"
    if len(edits) == 2:
        if any("sys.version_info" in b[p] for p in edits) and any(
            "async def " in b[p] for p in edits
        ):
            return "isolation", "version"
        if any(is_test_file(p) for p in edits):
            if any("isroutine" in a[p] and "isclass" in b[p] for p in edits):
                return "factory", "factory"
            if any("@classmethod" in b[p] and "IndexError" in b[p] for p in edits):
                return "bypass", "decoder"
            if any("logging" in b[p] and "addLevelName" in b[p] for p in edits):
                return "isolation", "logging"
    if any("TypedDict" in b[p] for p in edits) and any(p.endswith("conftest.py") for p in edits):
        return "isolation", "hooks"
    return None


def inspect(pair: AnalysisRequest, report: Report, capture: dict | None, *, cold: bool) -> dict:
    """Project independent evidence from source. Never change a parent report."""
    a, b = pair.base.files, pair.head.files
    if not report.recommendations or not report.changed or a.keys() != b.keys():
        return {}
    if len(b) > MAX_FILES or len(report.recommendations) > MAX_TESTS:
        return {}
    edits = tuple(sorted(p for p in b if a[p] != b[p]))
    selected = contract(pair, edits)
    if not selected:
        return {}
    kind, mode = selected
    rows = {
        sid: dict(kind=kind, action="retain", reason="No bilateral isolation proof")
        for sid in sorted(r.symbol for r in report.recommendations if r.reason == FALLBACK)
    }
    if not rows:
        return {}
    projection = Projection(pair, edits, rows)
    try:
        check(len(report.edges) <= MAX_EDGES, "Dependency edge limit")
        check(mode == "hooks" or not report.removed, "A deleted definition may affect execution")
        check(max(sum(map(len, x.values())) for x in (a, b)) <= MAX_SOURCE, "Source length limit")
        check(len({module_name(p) for p in a}) == len(a), "Ambiguous import roots")
        if capture is not None:
            review = capture["review_data"]
            check(review["base"] == review["head"], "Test configuration or fixture files changed")
            for p, s in review["head"].items():
                if p.endswith((".cfg", ".ini", ".toml")):
                    check(
                        not any(
                            k in s.lower()
                            for k in (
                                "pytest_plugins",
                                "addopts",
                                "usefixtures",
                                "python_classes",
                                "python_functions",
                                "python_files",
                                "[pytest]",
                                "[tool:pytest]",
                            )
                        ),
                        "Unknown test runner options",
                    )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            if mode in ("version", "annotation"):
                from scripts import semantic_isolation_imports as imports

                if mode == "version":
                    imports.version(projection, cold, MAX_NODES)
                else:
                    imports.annotation(projection, *parse(pair, cold=cold))
            elif mode == "timestamp":
                from scripts.semantic_isolation_dates import timestamps

                timestamps(projection, *parse(pair, cold=cold), capture)
            elif mode == "decoder":
                from scripts.semantic_isolation_decoder import decoder

                decoder(projection)
            elif mode == "factory":
                from scripts.semantic_isolation_factory import factory

                factory(projection)
            elif mode == "companion":
                from scripts.semantic_isolation_collection import standalone

                standalone(projection, *parse(pair, cold=cold))
            elif mode == "hooks":
                from scripts.semantic_isolation_typed import hooks

                hooks(projection, *parse(pair, cold=cold))
            elif mode == "logging":
                from scripts.semantic_isolation_collection import registrations

                registrations(projection, *parse(pair, cold=cold))
        if projection.claims:
            projection.accept(report)
    except DECLINE as exc:
        for row in rows.values():
            row.update(
                action="retain",
                reason=str(exc) if isinstance(exc, Blocked) else "Unsupported binding or syntax",
            )
    return rows
