"""Rebuild graph keys from path components without using the graph or proposal's resolver."""

from codeimpact.models import Snapshot
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import DECLINE


def _owner(path):
    # For .py itself the leading dot is part of the name. Strip a single suffix
    # before checking the leading src component, as required even for src.py.
    directory, _, leaf = path.rpartition("/")
    stem = leaf[:-3] if leaf != ".py" else leaf
    components = directory.split("/") if directory else []
    components.append(stem)
    if components[0] == "src":
        components = components[1:]
    if components and components[-1] == "__init__":
        components.pop()
    name = ".".join(components)
    root = "src" if path.startswith("src/") else "."
    package = leaf == "__init__.py"
    if not components and package:
        kind = "root"
    elif name and any(not key.isidentifier() for key in name.split(".")):
        kind = "path-only"
    else:
        kind = "package" if package else "module"
    return name, dict(path=path, root=root, kind=kind)


def _rebuild(key, snapshot):
    files = Snapshot.model_validate(dict(files=snapshot.files), strict=True).files
    grouped = {}
    findings = []
    for path in files:
        require("\0" not in path, "Invalid path")
        module, entry = _owner(path)
        grouped.setdefault(module, []).append(entry)
        if entry["kind"] in {"module", "package"}:
            root = "" if entry["root"] == "." else "src/"
            end = "/__init__.py" if entry["kind"] == "package" else ".py"
            if path != root + module.replace(".", "/") + end:
                findings.append((module, "noncanonical", [path]))

    for name, sources in grouped.items():
        sources.sort(key=lambda e: e["path"])
        if len(sources) > 1:
            findings.append((name, "duplicate", [p["path"] for p in sources]))
        ancestor = name.rpartition(".")[0]
        while ancestor and ancestor not in grouped:
            ancestor = ancestor.rpartition(".")[0]
        if not ancestor or len(grouped[ancestor]) != 1:
            continue
        parent = grouped[ancestor][0]
        for child in sources:
            if parent["kind"] == "module":
                kind = "module-parent"
            elif parent["kind"] == "package":
                folder = parent["path"].removesuffix("__init__.py")
                if child["path"].startswith(folder):
                    continue
                kind = "split-package"
            else:
                continue
            findings.append((ancestor, kind, sorted([parent["path"], child["path"]])))
    return dict(
        identity=canonical_hash([key, files]),
        owners=dict(sorted(grouped.items())),
        issues=[dict(module=m, kind=k, paths=p) for m, k, p in sorted(findings)],
    )


def verify(pair, evidence):
    """Missing or detached evidence never authorizes a graph or an empty order."""
    try:
        actual = {k: _rebuild(k, getattr(pair, k)) for k in ("head", "base")}
        require(actual == evidence, "Missing or altered layout inventory")
    except DECLINE:
        return dict(status="unverified")
    issues = {k: actual[k]["issues"] for k in ("base", "head") if actual[k]["issues"]}
    if issues:
        return dict(status="incompatible", issues=issues)
    before, after = (actual[k]["owners"] for k in ("base", "head"))
    # Ownership changes are descriptive only. Matching names do not link symbols.
    changes = []
    for name in sorted(before.keys() | after.keys()):
        left = before[name][0]["path"] if name in before else None
        right = after[name][0]["path"] if name in after else None
        if left != right:
            changes.append(dict(module=name, base=left, head=right))
    return dict(status="eligible", changes=changes)


def review(pair, evidence):
    """Optional offline analysis. Never call the analyzer for an unsupported pair."""
    verdict = verify(pair, evidence)
    if verdict["status"] != "eligible":
        return verdict, None
    from codeimpact.analyzer import analyze

    return verdict, analyze(pair)
