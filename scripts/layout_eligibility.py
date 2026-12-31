"""Propose a physical owner inventory before graph construction, independently per revision."""

from collections import defaultdict
from pathlib import PurePosixPath

from codeimpact.analyzer import module_name
from codeimpact.models import Snapshot
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import DECLINE


def _inventory(side, files):
    Snapshot.model_validate({"files": files}, strict=True)
    owners = defaultdict(list)
    issues = []
    for path in sorted(files):
        require("\0" not in path, "Invalid path")
        name = module_name(path)
        parts = PurePosixPath(path).parts
        root = "src" if parts[0] == "src" else "."
        package = parts[-1] == "__init__.py"
        kind = "package" if package else "module"
        if not name and package:
            kind = "root"
        elif name and not all(part.isidentifier() for part in name.split(".")):
            # A graph key for a script can still collide, but cannot certify an ordinary import.
            kind = "path-only"
        elif not name or any("." in s for s in (*parts[:-1], parts[-1][:-3])):
            issues.append(dict(kind="noncanonical", module=name, paths=[path]))
        owners[name].append(dict(path=path, root=root, kind=kind))

    # Traverse the dotted keys in prefix order. A missing directory marker does not
    # authorize skipping the nearest declared ancestor, even across a namespace gap.
    stack = []
    for name in sorted(owners, key=lambda n: n.split(".")):
        group = owners[name]
        if len(group) > 1:
            issues.append(dict(kind="duplicate", module=name, paths=[e["path"] for e in group]))
        if not name:
            continue
        while stack and not name.startswith(stack[-1] + "."):
            stack.pop()
        if stack and len(owners[stack[-1]]) == 1:
            parent = stack[-1]
            owner = owners[parent][0]
            for child in group:
                if owner["kind"] == "module":
                    reason = "module-parent"
                elif owner["kind"] == "package" and not PurePosixPath(child["path"]).is_relative_to(
                    PurePosixPath(owner["path"]).parent
                ):
                    reason = "split-package"
                else:
                    continue
                paths = sorted([owner["path"], child["path"]])
                issues.append(dict(kind=reason, module=parent, paths=paths))
        stack.append(name)
    return dict(
        identity=canonical_hash([side, files]),
        owners=dict(sorted(owners.items())),
        issues=sorted(issues, key=lambda r: (r["module"], r["kind"], r["paths"])),
    )


def propose(pair):
    try:
        return {k: _inventory(k, getattr(pair, k).files) for k in ("base", "head")}
    except DECLINE:
        return None
