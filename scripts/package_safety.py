"""Offline extension of Prism's forward timeline for imports in ordinary classes."""

import ast
from dataclasses import asdict

from codeimpact.analyzer import module_name
from codeimpact.real_evaluate import require
from scripts.atlas_core import span
from scripts.prism_events import Timeline


class ClassTimeline(Timeline):
    """Class locals are temporary. Publication always writes the package namespace."""

    def __init__(self, files, revision):
        super().__init__(files, revision)
        self.classes = {}
        self.steps = []

    def request(self, mod, path, n, depth):
        self.steps.append(
            dict(
                step=len(self.steps),
                revision=self.rev,
                owner=self.classes.get(path, path),
                site_file=path,
                site=span(n),
                action="request",
                source="." * n.level + (n.module or "") if isinstance(n, ast.ImportFrom) else None,
                members=[[a.name, a.asname] for a in n.names],
            )
        )
        super().request(mod, path, n, depth)

    def write(self, path, where, site, key, value, kind):
        if isinstance(site, ast.ClassDef):
            scope = self.classes[path] = value
            self.env[scope] = {}
            for stmt in site.body:
                if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    self.request(module_name(path), path, stmt, len(self.loading))
            del self.classes[path]
        elif kind in ("import", "from"):
            path = self.classes.get(path, path)
        super().write(path, where, site, key, value, kind)
        event = asdict(self.events[-1])
        event.pop("requires")  # A single total order, including request boundaries.
        event["site"] = list(event["site"])
        event["value"] = event.pop("origin")
        self.steps.append(dict(step=len(self.steps), **event))


def trace(files, entry, side):
    engine = ClassTimeline(files, side)
    require(engine.index.get(module_name(entry)) == entry, "Missing entry")
    engine.load(module_name(entry))
    return engine.steps


def propose(pair, sid, row, *, revisions, extra):
    """Offer facts only. A forward pass never grants a withdrawal or an addition."""
    from codeimpact.real_evaluate import canonical_hash
    from scripts import horizon_package, prism_effects, prism_events
    from scripts.atlas_core import DECLINE, SIDES, Context

    try:
        prism_effects.runner(pair, extra, revisions)
        require(not prism_events.layout(pair), "Ambiguous layout")
        proof = dict(
            test=sid,
            claim=canonical_hash(row),
            commits={k: revisions[k]["receipt"]["commit"]["sha"] for k, _ in SIDES},
        )
        if row["kind"] == "isolation":
            proof["bindings"] = horizon_package.certificate(
                Context(pair), sid, row["before"]["target"]
            )
        else:
            proof["sites"] = prism_effects.premise(pair, sid, row)
            proof["events"] = {}
            for key, site in proof["sites"].items():
                files = getattr(pair, key).files
                if any(
                    isinstance(stmt, (ast.Import, ast.ImportFrom))
                    for text in files.values()
                    for cls in ast.walk(ast.parse(text))
                    if isinstance(cls, ast.ClassDef)
                    for stmt in ast.walk(cls)
                ):
                    proof["events"][key] = trace(files, site["entry"], key)
        return proof
    except DECLINE:
        return None
