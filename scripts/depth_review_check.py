"""Independent, source-bound review of the two recursive helper families.

Reconstruct the audited region from complete files, including every class member.
Walk dependencies BACKWARDS from edits, even when the displayed witness ends
at a different module. A new source pair needs a new independent review.
"""

import ast

from codeimpact.real_evaluate import canonical_hash, require

DICTIONARY = "olutils/tests/test_collection/test_deepdefaultdict.py"
PATHS = "tests/memori_test.py"
# These pin all initialization, export, binding, fixture and implicit dispatch
# assumptions described in docs/FALSE_POSITIVES.md, not just the test bodies.
AUDITS = {
    DICTIONARY: {
        "pair": (
            "d3eb559443d1f86f077033c40665548ff3fabea28cf841a970956f03921c9f48",
            "d37fd904d3eb5c750233556a06f8871a47c3a3bb2cdabc84e3eb197eb2b4427d",
        ),
        "tests": {"test_deepdefaultdict"},
        "region": ["olutils/collection/deepdefaultdict.py", "olutils/conversion/dictionary.py"],
        "edits": {"olutils/conversion/temporality.py::float2dt"},
    },
    PATHS: {
        "pair": (
            "5b54dc4573d8305457e50b3e337a64e1968724571ae06f2d284c96ccce4a11c4",
            "0022db7c9bc1a7b18a936e9e56710ebe396de536db2e97c4b68ad9ee49c1aec7",
        ),
        "tests": {
            "test_get_prefix",
            "test_get_path_and_prefix",
            "test_append_suffix",
            "test_replace_suffix",
        },
        "region": ["memori/pathman.py"],
        "edits": {
            "memori/stage.py::Stage.run",
            "memori/stage.py::Stage._check_io_hash",
            "tests/memori_test.py::test_stage",
        },
    },
}


def definitions(files, paths):
    for path in sorted(paths):
        for node in ast.parse(files[path]).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                key = path + "::" + node.name
                yield [key, node.lineno, node.end_lineno]
                if isinstance(node, ast.ClassDef):
                    for member in node.body:
                        if isinstance(member, ast.FunctionDef):
                            yield [key + "." + member.name, member.lineno, member.end_lineno]


def callers(edges, targets):
    # Independent fixed point, including imports and edges outside the shortest path.
    seen = set(targets)
    while True:
        new = {e.source for e in edges if e.target in seen} - seen
        if not new:
            return seen
        seen.update(new)


def check(pair, report, test, proof):
    path, name = test.split("::")
    audit = AUDITS.get(path)
    require(audit is not None and name in audit["tests"], "Unaudited root")
    sides = ("base", "head")
    fingerprints = tuple(canonical_hash(pair[s]["files"]) for s in sides)
    require(fingerprints == audit["pair"], "Unaudited initialization or dispatch")
    picks = [r for r in report.recommendations if r.symbol == test]
    require(len(picks) == 1, "Missing or ambiguous recommendation")
    pick = picks[0]
    require(
        pick.reason == "Conservative module/import dependency"
        and pick.path_revision == "both"
        and len(pick.evidence_edges) + 1 == len(pick.evidence_path)
        and pick.evidence_path[0] == test
        and pick.evidence_path[-1].endswith("::<module>")
        and pick.evidence_path[-1] in report.changed,
        "Expected bilateral import evidence",
    )
    expected = {
        "fallback": pick.model_dump(mode="json"),
        "imports": {
            "base": [],
            "head": [[PATHS, 1, "from ast import Break"]] if path == PATHS else [],
        },
    }
    edits = audit["edits"]
    modules = {k.split("::")[0] for k in edits}
    envelopes = {m + "::<module>" for m in modules}
    if path == PATHS:
        envelopes.add("memori/stage.py::Stage")
    require(set(report.changed) == edits | envelopes and not report.removed, "Unaccounted changes")
    for edge in report.edges:
        require(
            bool(edge.before) == (edge.revision in ("before", "both"))
            and bool(edge.after) == (edge.revision in ("after", "both")),
            "Inconsistent edge revision",
        )
    for side in sides:
        files = pair[side]["files"]
        region = list(definitions(files, audit["region"]))
        region.extend(row for row in definitions(files, [path]) if row[0] == test)
        roots = {row[0] for row in region}
        require(test in roots, "Missing root")
        revision = "before" if side == "base" else "after"
        edges = [e for e in report.edges if e.revision in (revision, "both")]
        for src, dst, key in zip(
            pick.evidence_path[:-1], pick.evidence_path[1:], pick.evidence_edges, strict=True
        ):
            require(
                any(e.id == key and e.source == src and e.target == dst for e in edges),
                "Broken fallback path",
            )
        changes = set(report.changed)
        touched = {s for s in changes if s.endswith("::<module>")}
        require(roots.isdisjoint(callers(edges, changes - touched)), "Alternative dependency")
        expected[side] = {
            "definitions": sorted(region),
            "edits": sorted(row for row in definitions(files, modules) if row[0] in edits),
            "changed_modules": sorted(m for m in touched if roots & callers(edges, {m})),
        }
    require(canonical_hash(proof) == canonical_hash(expected), "Incomplete or altered review")
