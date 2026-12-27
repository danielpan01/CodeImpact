"""Post-freeze Atlas release veto. No prediction, receipt or measured decision is changed.

Run as `python -m scripts.review_atlas` after the pinned Atlas replay.
"""

import argparse
import ast
import json

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import atlas_engine, atlas_inputs, http_dispatch, saferunner_engine, semantic_inputs
from scripts.scope_study import checked, ranges

TEST = "tests/test_volume.py::Parcel.test_many"
TARGET = "market/apps.py::submit.label"


def example():
    """Independent authored source data, never imported or executed."""

    def snapshot(value):
        return dict(
            files={
                "market/__init__.py": "from market.compute import *\nfrom market.apps import *\n",
                "market/compute.py": "def apps(items):\n    return len(items)\n",
                "market/apps.py": (
                    f"def submit(kind):\n    def label(row):\n        return {value}\n"
                    "    return label\n"
                ),
                "tests/__init__.py": "",
                "tests/test_volume.py": (
                    "import unittest\nfrom market import apps as count\n"
                    "class Parcel(unittest.TestCase):\n"
                    "    def test_many(self):\n"
                    "        entry = [count][0]\n"
                    "        self.assertEqual(entry.submit(1)(2), 11)\n"
                ),
            }
        )

    return AnalysisRequest.model_validate(dict(base=snapshot(11), head=snapshot(18)))


def inspect_pair(pair, sid, target):
    """Reject potential overlap, irrespective of load order or a later rename.

    Only for Atlas flat-package isolation records. This independent check does
    not rely on the completeness of the provider list in the certificate.
    """
    package, changed = target.partition("::")[0].split("/")
    test = sid.partition("::")[0]
    result = {}
    for key, snapshot in (("base", pair.base), ("head", pair.head)):
        files = snapshot.files
        paths = [p.split("/") for p in files if p.startswith(package + "/")]
        require(
            all(len(parts) == 2 and parts[1].endswith(".py") for parts in paths)
            and package + "/" + changed in files
            and package + "/__init__.py" in files,
            "Incomplete flat package",
        )
        modules = {p[:-3] for _, p in paths if p != "__init__.py"}
        # Use all directly imported package names, before any local alias.
        imported = set()
        for node in ast.walk(ast.parse(files[test])):
            if isinstance(node, ast.ImportFrom):
                require(node.module == package and not node.level, "Unsupported package import")
                imported.update(a.name for a in node.names)
        require(imported and "*" not in imported, "Missing or wildcard package import")
        result[key] = dict(
            modules=sorted(modules),
            imported=sorted(imported),
            collisions=sorted(imported & modules),
        )
    return result


def reproduce():
    """Replay the authored pair against the real predecessor graph and both Atlas checks."""
    pair = example()
    engine = saferunner_engine.Experiment()
    report = engine.analyze(pair, **semantic_inputs.settings()[0])
    engine.validate()
    witnesses = http_dispatch.witnesses(report)
    require(engine.orders["combined"] == [TEST], "Missing control recommendation")
    old = atlas_engine.Parent(
        tuple(engine.orders["combined"]),
        {TEST: witnesses[TEST]["kind"]},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        engine.ledger,
        (),  # Only one test, retained by the predecessor.
        witnesses,
    )
    result = atlas_engine.infer(pair, old, (TEST,))
    atlas_engine.verify(pair, old, (TEST,), result)
    row = result["decisions"][TEST]
    accepted = row["action"] == "exclude" and TEST not in result["orders"]["combined"]
    require(accepted and row["kind"] == "isolation", "Sealed counterexample changed")
    claims = {}
    for key, side in (("base", "before"), ("head", "after")):
        require(row[side]["target"] == TARGET, "Different operation")
        claims[key] = [s["symbol"] for s in row[side]["steps"] if s["phase"] == "binding"]
    source = inspect_pair(pair, TEST, TARGET)
    require(all(v["collisions"] for v in source.values()), "Review missed the collision")
    return dict(
        test=TEST,
        target=TARGET,
        prior=witnesses[TEST],
        accepted_exclusion=accepted,
        claimed_bindings=claims,
        source=source,
        veto=True,
    )


def pairs_for(ids):
    """Read individually pinned screen sources first. Older cohorts use their own loaders."""
    missing = set(ids)
    for screen in (atlas_inputs.semantic_screen, atlas_inputs.lifecycle_screen):
        hashes = json.loads(checked(screen.DATA, "freeze.json", screen.FREEZE))["files"]
        for cid in sorted(missing):
            name = cid + ".json"
            if name in hashes:
                raw = json.loads(checked(screen.DATA, name, hashes[name]))
                require(raw["id"] == cid, "Wrong screen source")
                missing.remove(cid)
                yield cid, AnalysisRequest.model_validate(dict(label=cid, **raw["inputs"]))
        if not missing:
            return
    for cid, pair in atlas_inputs.iter_pairs():
        if cid in missing:
            missing.remove(cid)
            yield cid, pair
            if not missing:
                return


def recorded(cases):
    """Audit every exclusion in an authenticated Atlas report against pinned pairs."""
    pending = {}
    for cid, case in cases.items():
        for sid, row in case["decisions"].items():
            if row["action"] != "exclude":
                continue
            target = row["before"]["target"]
            require(
                row["kind"] == "isolation" and target == row["after"]["target"],
                "Unreviewed exclusion shape",
            )
            pending.setdefault(cid, {})[sid] = target
    result = []
    if pending:
        for cid, pair in pairs_for(pending):
            require(
                canonical_hash(pair.model_dump(mode="json")) == cases[cid]["inputs_sha256"],
                "Detached reviewed source",
            )
            for sid, target in sorted(pending.pop(cid).items()):
                sides = inspect_pair(pair, sid, target)
                result.append(
                    dict(
                        case=cid,
                        test=sid,
                        target=target,
                        source=sides,
                        veto=any(v["collisions"] for v in sides.values()),
                    )
                )
            if not pending:
                break
    require(not pending, "Missing reviewed source")
    return sorted(result, key=lambda r: (r["case"], r["test"]))


def review(cases):
    """Supplementary risk assessment only. The caller must authenticate the report."""
    rows = recorded(cases)
    authored = reproduce()
    collisions = sum(row["veto"] for row in rows)
    return dict(
        authored=authored,
        observed_exclusions=len(rows),
        observed_collisions=collisions,
        records=rows,
        veto=authored["veto"] or bool(collisions),
    )


def main():
    from scripts import evaluate_atlas

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-safe", action="store_true", help="Exit 1 on a release veto")
    args = parser.parse_args()
    result = review(evaluate_atlas.load()["cases"])
    print(json.dumps(result, sort_keys=True, indent=2))
    if args.require_safe and result["veto"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
