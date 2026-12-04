"""Offline comparison on the independently frozen Pathvalidate source slice."""

import ast
import json
from pathlib import Path

from codeimpact.analyzer import analyze, module_name
from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import file_hash
from codeimpact.models import AnalysisRequest, Report
from codeimpact.real_evaluate import RevisionReceipt, canonical_hash, require, validate_revision

DIRECTORY = Path(__file__).resolve().parents[1] / "datasets/schema-validation"
FREEZE = "76725f82a2199ffe69062103116f8eddf201a90e6973d30eef505dd8a7587999"


def frozen_inputs(directory: Path) -> tuple[AnalysisRequest, dict[str, str]]:
    require(file_hash(directory / "freeze.json") == FREEZE, "Source-label freeze changed")
    freeze = json.loads((directory / "freeze.json").read_bytes())
    for name, sha in freeze["files_sha256"].items():
        require(file_hash(directory / name) == sha, f"Frozen {name} changed")
    capture = json.loads((directory / "snapshot.json").read_bytes())
    labels = json.loads((directory / "labels.json").read_bytes())
    req = AnalysisRequest.model_validate(capture["request"])
    provenance = capture["provenance"]
    base = RevisionReceipt.model_validate(provenance["base"])
    head = RevisionReceipt.model_validate(provenance["head"])
    require(head.commit.parents[0].sha == base.commit.sha, "Unexpected first parent")
    for snapshot, receipt in ((req.base, base), (req.head, head)):
        validate_revision(snapshot, receipt, receipt.commit.sha, "MIT")
    for sid, row in labels["definitions"].items():
        path = sid.split("::", 1)[0]
        for side, snapshot in (("base", req.base), ("head", req.head)):
            start, end = row["spans"][side]
            lines = snapshot.files[path].splitlines()
            require(1 <= start <= end <= len(lines), f"Invalid {side} range for {sid}")
            name = sid.split(".")[-1]
            require(any(f"def {name}(" in s for s in lines[start - 1 : end]), f"Stale span: {sid}")
    return req, {sid: v["label"] for sid, v in labels["definitions"].items()}


def one_hop(request: AnalysisRequest, labels: dict[str, str]) -> set[str]:
    """Select edited files and explicit test-module imports of edited modules."""
    old, new = request.base.files, request.head.files
    edited = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    changed_modules = {module_name(path) for path in edited}
    files = set(edited)
    for path in {sid.split("::")[0] for sid in labels} - edited:
        for stmt in ast.parse(new[path]).body:
            imports: set[str] = set()
            if isinstance(stmt, ast.Import):
                imports = {a.name for a in stmt.names}
            elif isinstance(stmt, ast.ImportFrom) and not stmt.level and stmt.module:
                imports = {stmt.module, *(f"{stmt.module}.{a.name}" for a in stmt.names)}
            if imports & changed_modules:
                files.add(path)
                break
    return {sid for sid in labels if sid.split("::")[0] in files}


def outcomes(labels: dict[str, str], selected: set[str]) -> dict:
    buckets: dict[str, list[str]] = {
        k: [] for k in ("tp", "fp", "fn", "tn", "uncertain_selected", "uncertain_unselected")
    }
    groups = {
        "affected": ("fn", "tp"),
        "unaffected": ("tn", "fp"),
        "uncertain": ("uncertain_unselected", "uncertain_selected"),
    }
    for sid in sorted(labels):
        buckets[groups[labels[sid]][int(sid in selected)]].append(sid)
    return {"ids": buckets, "counts": {k: len(v) for k, v in buckets.items()}}


def stable_digest(report: Report) -> str:
    value = report.model_dump(mode="json")
    del value["stats"]["elapsed_ms"]
    return canonical_hash(value)


def compare(directory: Path = DIRECTORY, *, reverse: bool = False) -> dict:
    req, labels = frozen_inputs(directory)
    if reverse:
        for side in (req.base, req.head):
            side.files = dict(reversed(list(side.files.items())))
    results = {"changed_module": outcomes(labels, one_hop(req, labels))}
    for name, report in (
        ("merged", analyze(req, format_directives="hyphenated-alignment")),
        ("candidate", analyze(req, format_directives="guarded-writes")),
    ):
        validate_report(req, report)
        require(
            labels.keys() <= {n.id for n in report.nodes if n.kind == "test"}, "Discovery drift"
        )
        selected = {r.symbol for r in report.recommendations}
        results[name] = {**outcomes(labels, selected), "report_sha256": stable_digest(report)}
    return {
        "freeze_sha256": FREEZE,
        "results": results,
        "newly_missed": sorted(
            set(results["candidate"]["ids"]["fn"]) - set(results["merged"]["ids"]["fn"])
        ),
    }


def replay(directory: Path = DIRECTORY, *, reverse: bool = False) -> dict:
    measured = compare(directory, reverse=reverse)
    require(
        measured == json.loads((directory / "first-result.json").read_bytes()),
        "Pathvalidate first measurement drift",
    )
    return measured


if __name__ == "__main__":
    for method, result in replay()["results"].items():
        print(method, result["counts"])
