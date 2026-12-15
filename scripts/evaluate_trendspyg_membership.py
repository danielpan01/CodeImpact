"""Replay the controlled, head-derived Trendspyg export membership comparison."""

import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.evaluate_branch_ranking import evidence
from scripts.evaluate_real_bound_alias import competition
from scripts.frozen_v8 import export_list_analyzer, export_membership_analyzer

DATA = budget.ROOT / "datasets/trendspyg-membership-v1"
FREEZE = "cd3286fc20713c78b70f359f759eb780b64572a9630b041948518e5dbcbf09e0"
FIRST = "d0240953ddd3e78afe96934d16315c901f7189ce22382b1975a4d7d48160210d"
PARENT = "f28354769f3e15c13b896bb4d69847e9f0bebacf"
HEAD = "a02aef6c9c49448753c150deaf5401f6491f6d20"
ENGINES = {
    "predecessor": ("cfb6880c58ac5ee6c0dc432c5e7b07a97850570b", export_list_analyzer),
    "merged": ("7850aa50a00ae57cb748a199fbc2fa442feea5bc", export_membership_analyzer),
}
INIT = "trendspyg/__init__.py"
NAMES = ("watch_google_trends_rss", "diff_trends", "filter_changes", "post_webhook")
READER = "tests/test_monitor.py::TestExports.test_package_level_exports"
BYPASS = "tests/test_async_mocked.py::TestAsyncImportError.test_async_function_exists"


def check_engines(freeze):
    for key, (revision, engine) in ENGINES.items():
        pin = freeze["engines"][key]
        require(pin["revision"] == revision, "Engine revision drift")
        for name, source in pin["sources"].items():
            relative = source["path"]
            if key == "merged" and relative == "src/codeimpact/analyzer.py":
                relative = "scripts/frozen_v8/export_membership_analyzer.py"
            path = budget.safe_file(budget.ROOT, relative)
            require(budget.file_hash(path) == source["sha256"], f"Engine source drift: {name}")
            if name == "src/codeimpact/analyzer.py":
                require(Path(engine.__file__).resolve() == path, "Analyzer entry drift")


def upstream_head(case, license_text, policy):
    """Validate both unmodified Git captures. Only the head supplies benchmark files."""
    original = AnalysisRequest(label=case["id"], **case["inputs"])
    for side, rev in (("base", PARENT), ("head", HEAD)):
        capture = case["revisions"][side]
        receipt = budget.SampleRevision.model_validate(capture["receipt"])
        raw = base64.b64decode(capture["raw_commit_base64"], validate=True)
        header, message = raw.split(b"\n\n", 1)
        lines = header.splitlines()
        parents = [line[7:].decode() for line in lines if line.startswith(b"parent ")]
        require(
            budget.blob_hash(raw, "commit") == rev
            and lines[0] == f"tree {receipt.tree.sha}".encode()
            and parents == [p.sha for p in receipt.commit.parents]
            and (side == "base" or parents[0] == PARENT)
            and message.decode() == receipt.commit.message
            and receipt.license.text == license_text,
            f"{side} provenance drift",
        )
        snapshot = getattr(original, side)
        budget.validate_revision(snapshot, receipt, rev, "MIT")
        require(budget.import_data_tree(receipt.tree) is None, "Unexpected vendor inputs")
        blobs = {entry.path: entry.sha for entry in receipt.tree.tree}
        for path, text in case["review_data"][side].items():
            require(budget.blob_hash(text.encode()) == blobs[path], "Packaging metadata drift")
        require(
            budget.source_inventory(snapshot, policy=policy) == case["discovery"][side],
            "Upstream discovery drift",
        )
    return original.head


def export_list(source):
    assignment = ast.parse(source).body[-1]
    require(
        isinstance(assignment, ast.Assign)
        and len(assignment.targets) == 1
        and isinstance(assignment.targets[0], ast.Name)
        and assignment.targets[0].id == "__all__"
        and isinstance(assignment.value, ast.List)
        and all(
            isinstance(e, ast.Constant) and isinstance(e.value, str) for e in assignment.value.elts
        ),
        "Expected final literal export list",
    )
    return assignment


def check_pair(base, head):
    """Demand byte equality outside the four complete source lines, including comments."""
    declaration = export_list(head[INIT])
    items = declaration.value.elts
    removed = [e for e in items if e.value in NAMES]
    require(
        tuple(e.value for e in removed) == NAMES
        and [(e.lineno, e.end_lineno) for e in removed] == [(i, i) for i in range(85, 89)],
        "Four export entries drift",
    )
    lines = head[INIT].splitlines(keepends=True)
    require(
        base == head | {INIT: "".join(lines[:84] + lines[88:])},
        "Change outside four export entries",
    )
    require(
        [e.value for e in export_list(base[INIT]).value.elts]
        == [e.value for e in items if e.value not in NAMES],
        "Unexpected export delta",
    )


def verify_trace(files, trace):
    """Cross-check attribute bindings, then follow the loop until the first false assert."""
    tree = ast.parse(files[INIT])
    table = export_list(files[INIT])
    listed = {n.value for n in table.value.elts}
    require([table.lineno, table.end_lineno] == trace["list_span"], "List range drift")
    bindings = {
        a.name: (a.lineno, stmt.module)
        for stmt in tree.body
        if isinstance(stmt, ast.ImportFrom) and stmt.level == 1
        for a in stmt.names
        if not a.asname
    }
    for name, row in zip(
        (*NAMES, "download_google_trends_rss_async"), trace["binding_rows"], strict=True
    ):
        line, module = bindings[name]
        path = f"trendspyg/{module}.py"
        (definition,) = [
            node
            for node in ast.parse(files[path]).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
        ]
        require(
            not definition.decorator_list
            and row
            == {
                "name": name,
                "binding_line": line,
                "implementation": path,
                "definition": [definition.lineno, definition.end_lineno],
                "listed": name in listed,
            },
            "Named binding drift",
        )
    require(trace["bypass_callable_if_reached"] is True, "Bypass drift")
    active = True
    for name, row in zip(NAMES, trace["loop"], strict=True):
        answer = name in listed
        require(
            row
            == {
                "name": name,
                "hasattr_if_reached": True,
                "membership_if_reached": answer,
                "assertion_if_reached": answer,
                "reached_on_normal_assertion_path": active,
            },
            "Loop trace drift",
        )
        active = active and answer


def inputs(directory=DATA, *, reverse=False):
    require(budget.file_hash(budget.safe_file(directory, "freeze.json")) == FREEZE, "Freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for path, sha in freeze["inputs"].items():
        require(
            budget.file_hash(budget.safe_file(directory, path)) == sha,
            f"Frozen input drift: {path}",
        )
    check_engines(freeze)
    settings = freeze["settings"]
    case = budget.read(directory, "case.json")
    head = upstream_head(case, (directory / "LICENSE").read_text(), settings["policy"])
    projection = budget.read(directory, "projection.json")
    require(
        projection["source_revision"] == HEAD and projection["removed_head_lines"] == [85, 88],
        "Projection origin drift",
    )
    request = AnalysisRequest(
        label="trendspyg_controlled_membership",
        head=head,
        base={"files": head.files | {INIT: projection["controlled_base_init"]}},
    )
    check_pair(request.base.files, request.head.files)
    review = budget.read(directory, "labels.json")
    records = review["records"]
    require(
        review["status"] == "source drafts"
        and review["independent_review"] == "pending"
        and review["runtime_outcomes"] is None
        and review["unreviewed"] == [],
        "Review status drift",
    )
    for side in ("base", "head"):
        snapshot = getattr(request, side)
        if reverse:
            snapshot.files = dict(reversed(snapshot.files.items()))
        files = snapshot.files
        require(
            {p: hashlib.sha256(s.encode()).hexdigest() for p, s in files.items()}
            == projection[side + "_sha256"],
            "Controlled source drift",
        )
        require(
            budget.source_inventory(snapshot, policy=settings["policy"])
            == case["discovery"]["head"],
            "Controlled discovery drift",
        )
        verify_trace(files, review["trace"][side])
    require(records.keys() == set(case["discovery"]["head"]["discovered_ids"]), "Incomplete review")
    tests = {p: ast.parse(head.files[p]) for p in {sid.split("::")[0] for sid in records}}
    for sid, row in records.items():
        path, name = sid.split("::")
        require(
            budget.definition_lines(tests[path], name) == tuple(row["span"])
            and row["label"] in {"affected", "unaffected", "uncertain"}
            and row["rationale"].strip(),
            f"Invalid label: {sid}",
        )
    labels = {sid: r["label"] for sid, r in records.items()}
    require(labels[READER] == "affected" and labels[BYPASS] == "unaffected", "Control label drift")
    return request, settings, labels


def measure(directory=DATA, *, reverse=False):
    request, settings, labels = inputs(directory, reverse=reverse)
    engines = {}
    reports = {}
    for key, (revision, engine) in ENGINES.items():
        graph = evidence(
            request, engine.analyze, settings, (None, None), indexer=engine.build_index
        )
        rows = graph["witnesses"]
        require(
            rows.keys() <= labels.keys() and all(r["kind"] != "direct" for r in rows.values()),
            "Unexpected test or directly edited witness",
        )
        ranking = competition(labels, rows)
        ids = ranking["ranked_ids"]
        ranks = {sid: ids.index(sid) + 1 if sid in ids else None for sid in (READER, BYPASS)}
        report = graph | {"ranking": ranking, "ranks": ranks}
        digest = graph["report_sha256"]
        require(reports.setdefault(digest, report) == report, "Inconsistent report")
        engines[key] = {"revision": revision, "report": digest}
    old, new = [reports[e["report"]]["ranking"]["budgets"] for e in engines.values()]
    changes = {
        k: {
            "entered": [i for i in new[k]["picks"] if i not in old[k]["picks"]],
            "displaced": [i for i in old[k]["picks"] if i not in new[k]["picks"]],
        }
        for k in old
    }
    return {
        "freeze_sha256": FREEZE,
        "scope": "controlled_head_only",
        "unchanged_equals_whole_head": True,
        "runtime_outcomes": None,
        "engines": engines,
        "reports": reports,
        "budget_changes": changes,
    }


def replay(directory=DATA, *, reverse=False):
    require(
        budget.file_hash(budget.safe_file(directory, "first-result.json")) == FIRST,
        "First measurement drift",
    )
    result = measure(directory, reverse=reverse)
    require(result == budget.read(directory, "first-result.json"), "Ranking or evidence drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/trendspyg-membership-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for name, engine in result["engines"].items():
        report = result["reports"][engine["report"]]
        print(name, report["ranks"], report["ranking"]["uncapped"]["counts"])
        for k, row in report["ranking"]["budgets"].items():
            print(f"K={k}", row, result["budget_changes"][k])
    print(output)
