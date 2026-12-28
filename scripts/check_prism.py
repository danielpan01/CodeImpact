"""Post-Horizon safety controls using only inert source and normal static graphs."""

import json
from unittest.mock import patch

from codeimpact.models import AnalysisRequest
from scripts import (
    atlas_engine,
    http_dispatch,
    review_atlas,
    review_horizon,
    saferunner_engine,
    semantic_inputs,
)
from scripts.scope_study import ranges


class Captured(Exception):
    pass


def original(name):
    if name == "atlas":
        return review_atlas.TEST, review_atlas.example()

    def capture(sid, snapshots, **kwargs):
        raise Captured(sid, snapshots)

    try:
        with patch.object(review_horizon, "probe", capture):
            getattr(review_horizon, name)()
    except Captured as record:
        sid, snapshots = record.args
        return sid, AnalysisRequest.model_validate(snapshots)
    raise ValueError("No authored example")


def authored_runner(pair):
    """Build a complete, internally consistent synthetic Git receipt for controls only."""
    import base64
    import hashlib
    from pathlib import PurePosixPath

    from codeimpact.real_evaluate import blob_hash

    def sha(t):
        return hashlib.sha256(t.encode()).hexdigest()

    captures = {}
    parents = []
    license_text = "MIT License\nAuthored control.\n"
    for key in ("base", "head"):
        files = getattr(pair, key).files
        entries = {}
        for p, text in (files | {"LICENSE": license_text}).items():
            entries[p] = dict(
                path=p,
                sha=blob_hash(text.encode()),
                size=len(text.encode()),
                mode="100644",
                type="blob",
            )
        directories = {p for path in entries for p in PurePosixPath(path).parents}
        for folder in sorted(directories, key=lambda p: (-len(p.parts), str(p))):
            rows = [
                (PurePosixPath(p).name + ("/" if e["type"] == "tree" else ""), e)
                for p, e in entries.items()
                if PurePosixPath(p).parent == folder
            ]
            raw = b"".join(
                r["mode"].lstrip("0").encode()
                + b" "
                + name.rstrip("/").encode()
                + b"\0"
                + bytes.fromhex(r["sha"])
                for name, r in sorted(rows)
            )
            root = blob_hash(raw, "tree")
            if folder.parts:
                entries[str(folder)] = dict(path=str(folder), sha=root, type="tree", mode="040000")
        header = f"tree {root}\n" + "".join("parent " + x["sha"] + "\n" for x in parents)
        commit = (
            header + "author Example <demo@example.org> 1 +0000\n"
            "committer Example <demo@example.org> 1 +0000\n\n" + key
        ).encode()
        oid = blob_hash(commit, "commit")
        receipt = dict(
            commit=dict(message=key, parents=parents, sha=oid, tree=dict(sha=root)),
            tree=dict(sha=root, truncated=False, tree=[entries[p] for p in sorted(entries)]),
            license=dict(path="LICENSE", spdx="MIT", text=license_text, sha256=sha(license_text)),
            source_sha256={p: sha(t) for p, t in files.items()},
        )
        captures[key] = dict(receipt=receipt, raw_commit_base64=base64.b64encode(commit).decode())
        parents = [dict(sha=oid)]
    return dict(extra={"base": {}, "head": {}}, revisions=captures)


def control(pair, sid):
    engine = saferunner_engine.Experiment()
    report = engine.analyze(pair, **semantic_inputs.settings()[0])
    engine.validate()
    witnesses = http_dispatch.witnesses(report)
    order = tuple(engine.orders["combined"])
    old = atlas_engine.Parent(
        order,
        {s: witnesses[s]["kind"] for s in order},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        engine.ledger,
        (),
        witnesses,
    )
    atlas = atlas_engine.infer(pair, old, (sid,))
    atlas_engine.verify(pair, old, (sid,), atlas)
    return old, atlas


def fromlist():
    return {
        "shop/__init__.py": "from .impl import calculate\n",
        "shop/impl.py": "def calculate(): pass\n",
        "shop/calculate.py": "other = 2\n",
        "shop/handler.py": "import shop.calculate\n",
        "test_sale.py": "from shop import calculate as cost, handler\n",
    }


def run(name, *, reverse=False):
    from scripts import prism_engine

    sid, pair = original("observer" if name == "receipts" else name)
    if reverse:
        for s in (pair.base, pair.head):
            s.files = dict(reversed(s.files.items()))
    old, atlas = control(pair, sid)
    args = authored_runner(pair)
    if name == "receipts":
        args["revisions"] = {"base": None, "head": None}
    result = prism_engine.infer(pair, old, (sid,), atlas, **args)
    prism_engine.verify(pair, old, (sid,), atlas, result, **args)
    return sid in result["orders"]["combined"]


def main():
    from codeimpact.real_evaluate import require
    from scripts import prism_events, prism_guard

    outcomes = {}
    for name, wanted in (
        ("atlas", True),
        ("reproduce", True),
        ("observer", True),
        ("receipts", True),
        ("child", False),
        ("starred", True),
    ):
        for rev in (False, True):
            require(run(name, reverse=rev) == wanted, "Unsafe decision " + name)
        outcomes[name] = wanted
    f = fromlist()
    expected = "shop/calculate.py::<module>"
    require(
        prism_events.resolve(f, "test_sale.py").names["cost"] == expected, "Premature member load"
    )
    prism_guard.check_import(f, "test_sale.py", "cost", expected)
    print(json.dumps(dict(selected=outcomes, fromlist=expected), sort_keys=True))


if __name__ == "__main__":
    main()
