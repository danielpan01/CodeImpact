"""Offline v8 comparison on the frozen sources and definition-level draft labels."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from codeimpact.corpus import CorpusCase
from codeimpact.discovery import CURRENT_POLICY
from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import file_hash
from codeimpact.holdout_evaluate import safe_file
from codeimpact.models import Report
from codeimpact.real_evaluate import (
    Provenance,
    Selected,
    label_hash,
    read_metadata,
    require,
    validate_revision,
)
from codeimpact.v4_evaluate import inventories
from codeimpact.v7_evaluate import analysis_settings
from scripts.evaluate_schema_validation import one_hop, outcomes, stable_digest
from scripts.review_real_v4 import draft_labels

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "datasets/real-v8"
OUTPUT = ROOT / "reports/real-v8-evaluation.json"
FREEZE = "d32bab89644ccfd448299d9cf11552a152ef6ca02151351e620145b1f8a0d6ab"
FIRST = "306ac039229e9fe848294cf21345badb852d0742dbe2695d84e346c4e9a42165"
PROFILES = {"previous": "hyphenated-alignment", "merged": "guarded-writes"}
METHODS = (*PROFILES, "changed_module")


def read(directory, name):
    return read_metadata(safe_file(directory, name))[0]


def load_inputs(directory):
    require(file_hash(safe_file(directory, "freeze.json")) == FREEZE, "V8 freeze changed")
    frozen = read(directory, "freeze.json")
    for name, digest in frozen["files_sha256"].items():
        require(file_hash(safe_file(directory, name)) == digest, f"Frozen input changed: {name}")
    require(
        file_hash(ROOT / "scripts/evaluate_schema_validation.py")
        == frozen["one_hop_source_sha256"],
        "Changed-module baseline source drift",
    )
    engines = read(directory, "engines.json")
    for method, mode in PROFILES.items():
        require(
            analysis_settings(format_directives=mode) == engines[method]["settings"],
            f"{method} settings drift",
        )
    for path, sha in engines["merged"]["sources_sha256"].items():
        # Execute the archived CodeImpact entry point. Every unchanged engine
        # dependency still has to match its original working-tree hash.
        source = "scripts/frozen_v8/analyzer.py" if path == "src/codeimpact/analyzer.py" else path
        require(file_hash(safe_file(ROOT, source)) == sha, f"Frozen engine drift: {path}")
    selection = read(directory, "selection.json")
    rows = selection["cases"]
    require(len(rows) == 4 and len({r["id"] for r in rows}) == 4, "Expected four distinct cases")
    require(
        Counter(r["stratum"] for r in rows) == {"production-only": 2, "paired": 2},
        "Expected balanced change strata",
    )
    require(len({r["repository"] for r in rows}) >= 2, "Expected multiple repositories")
    historical = {
        case["repository"].casefold()
        for dataset in (
            "corpus/real",
            "corpus/real-v2",
            "corpus/real-v3",
            "corpus/real-v4",
            "datasets/real-v5",
            "datasets/real-v6",
            "datasets/real-v7",
        )
        for case in read(ROOT / dataset, "selection.json")["cases"]
    }
    historical.add(
        read(ROOT / "datasets/schema-validation", "snapshot.json")["provenance"][
            "repository"
        ].casefold()
    )
    require(
        not historical.intersection(r["repository"].casefold() for r in rows),
        "V8 repository reused from development",
    )
    require(
        len({(r["repository"], r["stratum"]) for r in rows}) == len(rows),
        "Repeated repository/stratum slot",
    )
    ledger = {
        r["case"]: (repo["repository"], r["revision"], r["parents"], r["reason"])
        for repo in selection["repositories"]
        for r in repo["inspected"]
        if r["case"]
    }
    data = {}
    for row in rows:
        stratum = row["stratum"]
        ref = Selected.model_validate({k: v for k, v in row.items() if k != "stratum"})
        cid = ref.id
        require(
            ledger[cid] == (ref.repository, ref.head, [ref.base], ref.reason),
            f"Candidate ledger mismatch: {cid}",
        )
        case = CorpusCase.model_validate(read(directory, f"cases/{cid}.json"))
        prov = Provenance.model_validate(read(directory, f"provenance/{cid}.json"))
        require(
            case.id == prov.id == case.request.label == cid
            and prov.repository == ref.repository
            and prov.selection_reason == ref.reason
            and prov.change_url == f"https://github.com/{ref.repository}/commit/{ref.head}"
            and [p.sha for p in prov.head.commit.parents] == [ref.base],
            f"Case provenance mismatch: {cid}",
        )
        require(
            prov.label_review.status == "draft"
            and prov.label_review.labels_sha256 == label_hash(case),
            f"Label receipt mismatch: {cid}",
        )
        for snap, receipt, sha in (
            (case.request.base, prov.base, ref.base),
            (case.request.head, prov.head, ref.head),
        ):
            validate_revision(snap, receipt, sha, ref.license)

        # Include non-Python fixtures and mode changes when proving an untouched test tree.
        def test_tree(receipt):
            return {
                e.path: (e.mode, e.sha)
                for e in receipt.tree.tree
                if e.path.split("/")[0] in {"tests", "testing"}
            }

        changed_test_tree = test_tree(prov.base) != test_tree(prov.head)
        require(changed_test_tree == (stratum == "paired"), f"Test tree stratum mismatch: {cid}")
        data[cid] = (case, ref.repository, stratum)
    discovery = inventories([case for case, _, _ in data.values()], policy=CURRENT_POLICY)
    require(discovery == read(directory, "discovery.json"), "Discovery drift")
    return data, discovery, engines


def ratio(numerator, denominator):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": numerator / denominator if denominator else None,
    }


def metrics(labels, selected):
    require(selected <= labels.keys(), "Selected ID outside labeled head inventory")
    result = outcomes(labels, selected)
    counts = result["counts"]
    tp = counts["tp"]
    return {
        **result,
        "selected_ids": sorted(selected),
        "discovered": len(labels),
        "precision": ratio(tp, tp + counts["fp"]),
        "recall": ratio(tp, tp + counts["fn"]),
    }


def evidence(case: CorpusCase, report: Report) -> dict:
    validate_report(case.request, report)
    edges = {eid for row in report.recommendations for eid in row.evidence_edges}
    return {
        "report_sha256": stable_digest(report),
        "recommendations": [r.model_dump(mode="json") for r in report.recommendations],
        "edges": [e.model_dump(mode="json") for e in report.edges if e.id in edges],
    }


def collect(directory=DIRECTORY, *, reverse=False):
    # Verify the read-only archive and shared dependencies before starting it.
    load_inputs(directory)
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.frozen_v8.measure",
            str(directory.resolve()),
            "reverse" if reverse else "forward",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    require(process.returncode == 0, f"Frozen engine failed: {process.stderr.strip()}")
    return json.loads(process.stdout)


def collect_in_frozen_engine(directory, *, reverse):
    data, discovery, engines = load_inputs(directory)
    from codeimpact import analyzer

    require(
        Path(analyzer.__file__).resolve() == ROOT / "scripts/frozen_v8/analyzer.py",
        "Historical replay requires the archived analyzer",
    )

    cases, evidence_by_case = {}, {}
    groups = {}
    for cid in sorted(data, reverse=reverse):
        case, repo, stratum = data[cid]
        if reverse:
            for snapshot in (case.request.base, case.request.head):
                snapshot.files = dict(reversed(list(snapshot.files.items())))
        labels = {sid: label for sid, (label, _) in draft_labels(case).items()}
        selected = {"changed_module": one_hop(case.request, labels)}
        evidence_by_case[cid] = {}
        for method in PROFILES:
            report = analyzer.analyze(case.request, **engines[method]["settings"])
            evidence_by_case[cid][method] = evidence(case, report)
            selected[method] = {r.symbol for r in report.recommendations}
        cases[cid] = {method: metrics(labels, selected[method]) for method in METHODS}
        for scope in ("overall", repo, stratum):
            all_labels, all_selected = groups.setdefault(scope, ({}, {m: set() for m in METHODS}))
            all_labels.update({f"{cid}/{sid}": label for sid, label in labels.items()})
            for method in METHODS:
                all_selected[method].update(f"{cid}/{sid}" for sid in selected[method])
    summary = {
        scope: {m: metrics(labels, selected[m]) for m in METHODS}
        for scope, (labels, selected) in groups.items()
    }
    return {
        "schema_version": "1.0",
        "freeze_sha256": FREEZE,
        "engines": {name: engine["commit"] for name, engine in engines.items()},
        "label_status": "source drafts, no independent review",
        "cases": cases,
        "groups": summary,
        "discovery": discovery,
        "evidence": evidence_by_case,
    }


def replay(directory=DIRECTORY, *, reverse=False):
    first = safe_file(directory, "first-result.json")
    require(file_hash(first) == FIRST, "V8 first measurement changed")
    result = collect(directory, reverse=reverse)
    require(
        result == read(directory, "first-result.json"), "V8 replay drift from first measurement"
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reverse", action="store_true", help="Reverse case and snapshot file order"
    )
    args = parser.parse_args()
    try:
        result = replay(reverse=args.reverse)
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", dir=OUTPUT.parent, delete=False, encoding="utf-8") as stream:
            temp = Path(stream.name)
        try:
            temp.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            temp.replace(OUTPUT)
        finally:
            temp.unlink(missing_ok=True)
    except (ValueError, OSError) as exc:
        print(f"V8 validation failed: {exc}", file=sys.stderr)
        return 1
    for scope, methods in {**result["cases"], **result["groups"]}.items():
        for name, row in methods.items():
            print(scope, name, f"{len(row['selected_ids'])}/{row['discovered']}", row["counts"])
    print(f"First result reproduced. Exact selections, metrics and paths: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
