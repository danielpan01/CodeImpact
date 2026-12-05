"""Replay the source-labeled cached-descriptor sample without network or upstream imports."""

import argparse
import ast
import base64
import hashlib
import json
from collections import Counter
from pathlib import Path

from codeimpact.corpus import CorpusCase
from codeimpact.discovery import CURRENT_POLICY
from codeimpact.fresh_evaluate import file_hash
from codeimpact.github import import_data_tree
from codeimpact.real_evaluate import Provenance, blob_hash, label_hash, require, validate_revision
from codeimpact.v4_evaluate import inventories
from codeimpact.v7_evaluate import analysis_settings
from scripts.evaluate_real_v8 import ROOT, evidence, metrics, read, safe_file
from scripts.evaluate_schema_validation import one_hop
from scripts.review_real_v4 import draft_labels

DIRECTORY = ROOT / "datasets/real-v9"
OUTPUT = ROOT / "reports/real-v9-evaluation.json"
FREEZE = "e6a0fa0908e30aa02dab7a8874880a12b9a863a69fce8ad30201e8d4bc01d041"
FIRST = "aa5ffb6718bcf3cb8ba7cc0cac77f997a75d4e360ef43d8e43696127ff41cd27"
ARCHIVE = "scripts/frozen_v8/filename_analyzer.py"
DESCRIPTOR_ARCHIVE = "scripts/frozen_v8/descriptor_analyzer.py"
METHODS = ("previous", "merged", "changed_module")


def verify_edit(case, row):
    """Check the measured production edit against the registered descriptor category."""
    for path, qualified in row["targets"]:
        owner, name = qualified.rsplit(".", 1)
        functions = []
        modules = []
        for snapshot in (case.request.base, case.request.head):
            tree = ast.parse(snapshot.files.get(path, ""))
            modules.append(tree)
            functions.append(
                [
                    fn
                    for cls in ast.walk(tree)
                    if isinstance(cls, ast.ClassDef) and cls.name == owner
                    for fn in cls.body
                    if isinstance(fn, ast.FunctionDef) and fn.name == name
                ]
            )
        before, after = functions
        require(len(after) == 1 and len(before) <= 1, f"Ambiguous descriptor: {qualified}")
        new = [ast.unparse(d) for d in after[0].decorator_list]
        require(
            any(d.split(".")[-1] in {"cached_property", "reify", "lazy_property"} for d in new),
            f"Head registration missing: {qualified}",
        )
        old = [ast.unparse(d) for d in before[0].decorator_list] if before else []
        if row["stratum"] == "getter-body":
            require(
                old == new and ast.dump(before[0]) != ast.dump(after[0]),
                f"Getter edit missing: {qualified}",
            )
            after[0].body = before[0].body
            require(
                ast.dump(modules[0]) == ast.dump(modules[1]), f"Edit outside getter: {qualified}"
            )
        else:
            require(old != new, f"Descriptor registration did not change: {qualified}")


def frozen_inputs(directory: Path):
    require(file_hash(safe_file(directory, "freeze.json")) == FREEZE, "V9 freeze changed")
    freeze = read(directory, "freeze.json")
    for path, digest in freeze["inputs_sha256"].items():
        require(file_hash(safe_file(directory, path)) == digest, f"Frozen input changed: {path}")
    for method, record in freeze["engines"].items():
        for path, digest in record["sources_sha256"].items():
            actual = path
            if path == "src/codeimpact/analyzer.py":
                actual = ARCHIVE if method == "previous" else DESCRIPTOR_ARCHIVE
            require(file_hash(safe_file(ROOT, actual)) == digest, f"Engine drift: {method}/{path}")
    require(
        file_hash(ROOT / "scripts/evaluate_schema_validation.py") == freeze["one_hop_sha256"],
        "One-hop implementation changed",
    )
    require(
        freeze["settings"] == analysis_settings(format_directives="guarded-writes"),
        "Settings drift",
    )
    rows = read(directory, "selection.json")["cases"]
    historical = {
        row["repository"].casefold()
        for dataset in (
            "corpus/real",
            "corpus/real-v2",
            "corpus/real-v3",
            "corpus/real-v4",
            "datasets/real-v5",
            "datasets/real-v6",
            "datasets/real-v7",
            "datasets/real-v8",
        )
        for row in read(ROOT / dataset, "selection.json")["cases"]
    }
    historical.add(
        read(ROOT / "datasets/schema-validation", "snapshot.json")["provenance"][
            "repository"
        ].casefold()
    )
    require(
        all(row["repository"].casefold() not in historical for row in rows),
        "Historical repository reused",
    )
    data = {}
    for row in rows:
        cid = row["id"]
        case = CorpusCase.model_validate(read(directory, f"cases/{cid}.json"))
        prov = Provenance.model_validate(read(directory, f"provenance/{cid}.json"))
        meta = read(directory, f"interpreter/{cid}.json")
        require(
            cid == case.id == case.request.label == prov.id
            and prov.repository == row["repository"]
            and prov.change_url == f"https://github.com/{prov.repository}/commit/{row['head']}"
            and prov.head.commit.parents[0].sha == row["base"]
            and prov.label_review.status == "draft"
            and prov.label_review.labels_sha256 == label_hash(case),
            f"Case identity or labels drift: {cid}",
        )
        commits = read(directory, f"commits/{cid}.json")
        for side in ("base", "head"):
            receipt = getattr(prov, side)
            validate_revision(getattr(case.request, side), receipt, row[side], row["license"])
            raw = base64.b64decode(commits[side], validate=True)
            headers = raw.split(b"\n\n", 1)[0].splitlines()
            require(
                blob_hash(raw, "commit") == row[side]
                and headers[0] == f"tree {receipt.tree.sha}".encode()
                and [line.split()[1].decode() for line in headers if line.startswith(b"parent ")]
                == [parent.sha for parent in receipt.commit.parents],
                f"Commit object mismatch: {cid}/{side}",
            )
            tree = {entry.path: entry for entry in receipt.tree.tree}
            require(bool(meta[side]), f"Missing interpreter evidence: {cid}/{side}")
            for path, document in meta[side].items():
                require(
                    blob_hash(document["text"].encode()) == tree[path].sha
                    and hashlib.sha256(document["text"].encode()).hexdigest() == document["sha256"],
                    f"Interpreter source drift: {path}",
                )
        verify_edit(case, row)
        data[cid] = (case, prov, row)
    require(
        len(data) == len(rows) == 4 and len({r["repository"] for r in rows}) >= 2,
        "Sample scope drift",
    )
    require(
        Counter(r["stratum"] for r in rows) == {"getter-body": 2, "registration": 2},
        "Descriptor strata drift",
    )
    inventory = inventories([c for c, _, _ in data.values()], policy=CURRENT_POLICY)
    require(inventory == read(directory, "discovery.json"), "Discovery drift")
    return data, freeze["settings"]


def measure(directory=DIRECTORY, *, reverse=False):
    data, settings = frozen_inputs(directory)
    from scripts.frozen_v8.descriptor_analyzer import analyze as merged
    from scripts.frozen_v8.filename_analyzer import analyze as previous

    result = {
        "freeze_sha256": FREEZE,
        "cases": {},
        "summary": {},
        "review_status": "Single-author source drafts; independent review pending",
    }
    groups = {}
    for cid in sorted(data, reverse=reverse):
        case, prov, row = data[cid]
        if reverse:
            for snapshot in (case.request.base, case.request.head):
                snapshot.files = dict(reversed(list(snapshot.files.items())))
        labels = {sid: label for sid, (label, _) in draft_labels(case).items()}
        trees = (import_data_tree(prov.base.tree), import_data_tree(prov.head.tree))
        reports = {}
        selected = {"changed_module": one_hop(case.request, labels)}
        for method, analyze in (("previous", previous), ("merged", merged)):
            report = analyze(case.request, **settings, vendor_trees=trees)
            reports[method] = evidence(case, report)
            selected[method] = {r.symbol for r in report.recommendations}
        old, new = selected["previous"], selected["merged"]
        added, removed = new - old, old - new
        by_id = {
            method: {r["symbol"]: r for r in reports[method]["recommendations"]}
            for method in ("previous", "merged")
        }
        result["cases"][cid] = {
            "repository": row["repository"],
            "stratum": row["stratum"],
            "evidence": reports,
            "methods": {m: metrics(labels, selected[m]) for m in METHODS},
            "delta": {
                "added": sorted(added),
                "removed": sorted(removed),
                "retained_with_changed_recommendation": sorted(
                    s for s in old & new if by_id["previous"][s] != by_id["merged"][s]
                ),
                "recovered_affected": sorted(s for s in added if labels[s] == "affected"),
                "new_unnecessary": sorted(s for s in added if labels[s] == "unaffected"),
                "newly_missed": sorted(s for s in removed if labels[s] == "affected"),
            },
        }
        for group in ("overall", row["repository"], row["stratum"]):
            all_labels, all_ids = groups.setdefault(group, ({}, {m: set() for m in METHODS}))
            all_labels.update({f"{cid}/{sid}": label for sid, label in labels.items()})
            for m in METHODS:
                all_ids[m].update(f"{cid}/{sid}" for sid in selected[m])
    result["summary"] = {
        g: {m: metrics(labels, ids[m]) for m in METHODS} for g, (labels, ids) in groups.items()
    }
    return result


def replay(directory=DIRECTORY, *, reverse=False):
    require(
        file_hash(safe_file(directory, "first-result.json")) == FIRST, "Original v9 result changed"
    )
    result = measure(directory, reverse=reverse)
    require(result == read(directory, "first-result.json"), "V9 outcome or evidence drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for method, row in result["summary"]["overall"].items():
        print(method, row["counts"])


if __name__ == "__main__":
    main()
