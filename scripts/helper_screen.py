"""Verify the locked, source-only exported helper and batch holdout. No target code runs."""

import argparse
import ast
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path, PurePosixPath

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import http_screen as source_data
from scripts import package_screen as package
from scripts import transfer_sources
from scripts.scope_screen import check_operation, target
from scripts.search_fixture_receivers import digest, git, objects, parse

DATA = budget.ROOT / "datasets/exported-helper-v1/screen"
FREEZE = "a867022cbf5b36dac105c810ae648e872ef5d694433f22defdc84355a3345bea"
PLAN = {
    "PROTOCOL.md": "b6da58ddc1c3dcaa8e41badd6be7e1165b9514e5f200c70940f687cd7896a915",
    "frame.json": "6661cb287887a17dcd0daa75a2c6395d61409d1d2f23a80b937dcfcfa442083c",
}
HISTORY = 50
LEADS = 4
CAP = {"batch": 2, "helper": 2}


def projects():
    for path, sha in PLAN.items():
        require(budget.file_hash(budget.safe_file(DATA, path)) == sha, "Plan drift")
    pins = budget.read(DATA, "frame.json")
    require(len(pins) == 80, "Incomplete frame")
    require([pin["focus"] for pin in pins] == ["batch"] * 40 + ["helper"] * 40, "Focus drift")
    for field in ("repository", "tip", "github_id"):
        require(len({str(p[field]).casefold() for p in pins}) == len(pins), "Repeated pin")
    for pin in pins:
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+", pin["repository"])
            and re.fullmatch("[a-f0-9]{40}", pin["tip"])
            and pin["license"] in {"MIT", "Apache-2.0", "BSD-3-Clause"},
            "Invalid pin",
        )
    return pins


READS = re.compile(rb"\b(?:open|read|readlines?|read_text|read_csv|read_bytes|load)\s*\(")
LOOP = re.compile(rb"\bfor\s+[^\n]+?\s+in\s")
IMPORT = re.compile(rb"\bimport\s")


def functions(raw):
    return (
        node
        for node in parse(raw).body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    )


def calls_edited(files, names):
    for path, raw in files.items():
        if not target(path) or not any(name.encode() in raw for name in names):
            continue
        for node in functions(raw):
            for call in ast.walk(node):
                if not isinstance(call, ast.Call):
                    continue
                func = call.func
                name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)
                if name in names and name != node.name:
                    return True
    return False


def markers(files, edited):
    production = {p: text for p, text in files.items() if target(p)}
    kinds = set()
    if any(READS.search(text) for text in files.values()) and any(
        LOOP.search(text) for text in production.values()
    ):
        kinds.add("batch")
    if (
        edited
        and any(
            PurePosixPath(p).name == "__init__.py" and IMPORT.search(text)
            for p, text in production.items()
        )
        and calls_edited(production, edited)
    ):
        kinds.add("helper")
    return kinds


def screen(base, head):
    result = package.screen(base, head)
    if isinstance(result, str):
        return result
    path = result["path"]
    before, after = ({fn.name: ast.dump(fn) for fn in functions(rev[path])} for rev in (base, head))
    edited = {name for name in before.keys() & after.keys() if before[name] != after[name]}
    kinds = markers(base, edited) & markers(head, edited)
    if not kinds:
        return "no_marker"
    return dict(path=path, groups=[kind for kind in CAP if kind in kinds])


def pairs(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    chain = (
        git(directory, "log", "--format=%H %T", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )
    head = source_data.source(directory, tip)
    leads = 0
    for newer, older in pairwise(chain):
        head_id, head_tree = newer.split()
        base_id, base_tree = older.split()
        base = source_data.source(directory, base_id)
        if isinstance(head, str) or isinstance(base, str):
            result = head if isinstance(head, str) else base
        else:
            result = screen(base, head)
        if isinstance(result, dict):
            leads += 1
        yield dict(
            head=head_id, head_tree=head_tree, base=base_id, base_tree=base_tree, screen=result
        )
        if leads == LEADS:
            return
        head = base


TEXT_SUFFIXES = {
    "",
    ".txt",
    ".csv",
    ".tsv",
    ".json",
    ".jsonl",
    ".dat",
    ".log",
    ".md",
    ".srt",
    ".ass",
    ".ssa",
    ".vtt",
    ".sql",
    ".conf",
    ".cfg",
    ".ini",
    ".yaml",
    ".yml",
    ".toml",
    ".rst",
    ".xml",
    ".html",
    ".htm",
}
MAX_FIXTURES = 16
MAX_FIXTURE_BYTES = 32 * 1024
MAX_TOTAL_FIXTURE_BYTES = 128 * 1024


def fixture_entries(receipt, paths):
    """Resolve explicit, bounded paths against the pinned Git tree only."""
    require(isinstance(paths, list) and len(paths) <= MAX_FIXTURES, "Fixture count")
    entries = {e["path"]: e for e in receipt["tree"]["tree"]}
    selected = {}
    total = 0
    for path in paths:
        require(isinstance(path, str) and path and path.isprintable(), "Bad fixture path")
        key = PurePosixPath(path)
        require(
            path not in selected
            and path in entries
            and path not in source_data.CONFIG
            and key.parts
            and not key.is_absolute()
            and "\\" not in path
            and ":" not in path
            and ".." not in key.parts
            and str(key) == path
            and key.suffix.lower() in TEXT_SUFFIXES,
            "Bad fixture path",
        )
        entry = entries[path]
        require(
            entry["type"] == "blob"
            and entry["mode"] in {"100644", "100755"}
            and type(entry["size"]) is int
            and 0 <= entry["size"] <= MAX_FIXTURE_BYTES,
            "Bad fixture entry",
        )
        total += entry["size"]
        require(total <= MAX_TOTAL_FIXTURE_BYTES, "Fixture total")
        selected[path] = entry
    combined = [*selected.values(), *source_data.config_files(receipt).values()]
    require(
        len(combined) <= MAX_FIXTURES
        and all(
            e["type"] == "blob" and type(e["size"]) is int and 0 <= e["size"] <= MAX_FIXTURE_BYTES
            for e in combined
        )
        and sum(e["size"] for e in combined) <= MAX_TOTAL_FIXTURE_BYTES,
        "Combined review limits",
    )
    return selected


def fixture_record(entry, text):
    require(isinstance(text, str) and "\x00" not in text, "Invalid fixture text")
    raw = text.encode("utf-8")
    require(
        entry["size"] == len(raw) and entry["sha"] == budget.blob_hash(raw),
        "Fixture git mismatch",
    )
    return {"sha256": digest(raw), "blob": entry["sha"], "bytes": len(raw)}


def check_fixtures(case, review):
    require(case["supplemental"].keys() == {"base", "head"}, "Bad supplemental revisions")
    paths = review["fixtures"]
    if review["kind"] == "batch":
        require(paths, "Batch needs data")
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        entries = fixture_entries(receipt, paths)
        config = source_data.config_files(receipt)
        files = case["review_data"][side]
        require(
            all(isinstance(text, str) and "\x00" not in text for text in files.values()),
            "Invalid review text",
        )
        require(
            files.keys() == config.keys() | entries.keys(),
            "Bad review data",
        )
        for path, item in config.items():
            fixture_record(item, files[path])
        actual = {p: fixture_record(e, files[p]) for p, e in entries.items()}
        require(actual == case["supplemental"][side], "Supplemental metadata drift")
        if review["kind"] == "batch":
            require(any(item["bytes"] for item in actual.values()), "Empty batch")


def capture(directory, pin, row, cid):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    case = transfer_sources.capture(directory, pin, row, cid)
    case["repository_url"] = "https://github.com/" + pin["repository"]
    case["supplemental"] = {}
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        supplementary = case["supplemental"][side] = {}
        entries = fixture_entries(receipt, row["review"]["fixtures"])
        for path, item in (entries | source_data.config_files(receipt)).items():
            _, raw = objects(directory, [item["sha"]])[0]
            require(raw is not None, "Missing fixture blob")
            text = raw.decode("utf-8")
            if path in entries:
                supplementary[path] = fixture_record(item, text)
            case["review_data"][side][path] = text
    check_fixtures(case, row["review"])
    return case


EXCLUSIONS = {
    "no_marker",
    "limits",
    "no_license",
    "layout",
    "multiple_modules",
    "no_module_edit",
    "parse_error",
    "review_size",
    "other_edit",
    "ambiguous",
    "insufficient_unchanged",
}


EARLIER = (
    "http-dispatch-v1/screen/group-a",
    "http-dispatch-v1/screen/group-b",
    "module-scope-v1/screen",
    "package-dispatch-v1/screen",
    "batch-pipeline-v1/screen",
)


def previous():
    """Index earlier screen revisions, including unselected pairs."""
    index = {}
    for study in EARLIER:
        for pin in budget.read(budget.ROOT / "datasets" / study, "search.json")["repositories"]:
            index[pin["tip"]] = pin["repository"]
            for row in pin["pairs"]:
                for side in ("head", "base"):
                    index[row[side]] = pin["repository"]
    return index


def first_parents(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Bare only")
    return (
        git(directory, "rev-list", "--first-parent", f"--max-count={HISTORY + 1}", tip)
        .decode()
        .splitlines()
    )


def history(record):
    # Source screening can stop before the ancestry check.
    return [record["tip"], *(row["base"] for row in record["pairs"]), *record["ancestry_tail"]]


def check_search(ledger):
    pins = projects()
    records = ledger["repositories"]
    require(len(records) == len(pins), "Incomplete search frame")
    chosen = {}
    accepted = Counter()
    excluded = Counter()
    seen = set()
    reviewed = 0
    prior = previous()
    histories = set()
    overlaps = 0
    for pin, record in zip(pins, records, strict=True):
        require({k: record[k] for k in pin} == pin, "Repository or order drift")
        rows = record["pairs"]
        require(len(rows) <= HISTORY, "History overflow")
        chain = history(record)
        require(
            len(chain) == len(set(chain)) <= HISTORY + 1
            and histories.isdisjoint(chain)
            and all(re.fullmatch("[a-f0-9]{40}", rev) for rev in chain),
            "Invalid ancestry",
        )
        histories.update(chain)
        shared = {rev: prior[rev] for rev in chain if rev in prior}
        require(record["shared"] == shared, "Ancestry overlap drift")
        overlaps += bool(shared)
        leads = 0
        represented = False
        head, tree = pin["tip"], None
        ancestry = {head}
        for row in rows:
            require(leads < LEADS, "Lead overflow")
            require(
                all(
                    re.fullmatch("[a-f0-9]{40}", row[k])
                    for k in ("base", "head", "base_tree", "head_tree")
                )
                and row["head"] == head
                and (tree is None or row["head_tree"] == tree)
                and row["base"] not in ancestry
                and head not in seen,
                "Discontinuous or repeated revision",
            )
            seen.add(head)
            head, tree = row["base"], row["base_tree"]
            ancestry.add(head)
            result = row["screen"]
            if isinstance(result, str):
                require(result in EXCLUSIONS and "review" not in row, "Bad screen exclusion")
                excluded[result] += 1
                continue
            groups = result["groups"]
            require(groups and groups == [kind for kind in CAP if kind in groups], "Invalid groups")
            require(result["path"].endswith(".py") and target(result["path"]), "Bad lead")
            leads += 1
            review = row["review"]
            require(review["reason"].strip(), "Missing reason")
            decision = review["decision"]
            if shared:
                require(decision == "excluded" and "id" not in review, "Previously used history")
                continue
            if represented or all(accepted[g] == CAP[g] for g in groups):
                require(decision == "skipped" and "id" not in review, "Stop drift")
                continue
            reviewed += 1
            if decision == "excluded":
                require("id" not in review, "Excluded case")
                continue
            kind = review["kind"]
            require(kind in groups and accepted[kind] < CAP[kind], "Bad group")
            require(decision == "eligible", "Premature cutoff")
            cid = review["id"]
            require(re.fullmatch("helper_[a-z0-9_]+", cid) and cid not in chosen, "Bad case ID")
            chosen[cid] = (pin, row)
            accepted[kind] += 1
            represented = True
        stop = (
            "lead_limit" if leads == LEADS else "history_limit" if len(rows) == HISTORY else "root"
        )
        require(
            record["stop"] == stop and (not record["ancestry_tail"] or stop == "lead_limit"),
            "History stop drift",
        )
    require(ledger["selected"] == list(chosen), "Selection drift")
    summary = dict(
        projects=len(pins),
        overlapping_projects=overlaps,
        first_parent_revisions=len(histories),
        pairs=len(seen),
        leads=len(seen) - excluded.total(),
        reviewed=reviewed,
        eligible=len(chosen),
        kinds={kind: accepted[kind] for kind in CAP},
        excluded=dict(excluded),
        selected=list(chosen),
    )
    return chosen, summary


def check_case(cid, pin, row, case, annotation):
    mechanisms = annotation["mechanisms"]
    require(
        isinstance(mechanisms, list)
        and mechanisms
        and mechanisms[0] == row["review"]["kind"]
        and len(mechanisms) == len(set(mechanisms))
        and set(mechanisms).issubset(row["screen"]["groups"]),
        "Bad mechanism coverage",
    )
    delivery = annotation["delivery"]
    require(
        delivery in {"none", "direct_path", "test_helper", "pytest_fixture", "setup", "stream"}
        and (delivery != "none") == bool(row["review"]["fixtures"]),
        "Bad fixture delivery",
    )
    check_fixtures(case, row["review"])
    request, _ = budget.validate_inputs(
        case, annotation["labels"], {"policy": budget.CURRENT_POLICY}
    )
    url = "https://github.com/" + pin["repository"]
    require(
        request.label == cid
        and case["repository"] == pin["repository"]
        and case["license"] == pin["license"]
        and case["repository_url"] == url
        and case["change_url"] == url + "/commit/" + row["head"],
        "Case provenance drift",
    )
    for side in ("base", "head"):
        receipt = case["revisions"][side]["receipt"]
        require(
            receipt["commit"]["sha"] == row[side]
            and receipt["tree"]["sha"] == row[side + "_tree"]
            and not case["discovery"][side]["unparseable_files"],
            "Incomplete receipt",
        )
    require(
        all(
            not r["direct_edit"] or r["label"] == "affected" for r in annotation["labels"].values()
        ),
        "Direct edit drift",
    )
    raw = [
        {p: text.encode() for p, text in rev.files.items()} for rev in (request.base, request.head)
    ]
    require(screen(*raw) == row["screen"], "Mechanical screen drift")
    require(annotation["operation"]["bypasses"] is not None, "Missing bypass")
    return request, check_operation(
        case, annotation, dict(row["screen"], kind=row["review"]["kind"])
    )


def checked():
    require(budget.file_hash(budget.safe_file(DATA, "freeze.json")) == FREEZE, "Freeze drift")
    files = budget.read(DATA, "freeze.json")["files"]
    for name, sha in files.items():
        require(budget.file_hash(budget.safe_file(DATA, name)) == sha, "Frozen input drift")
    chosen, summary = check_search(budget.read(DATA, "search.json"))
    require(
        set(files)
        == set(PLAN)
        | {"TRACE.md", "search.json", "annotations.json"}
        | {cid + ".json" for cid in chosen}
        and {p.name for p in DATA.iterdir()} == set(files) | {"freeze.json"},
        "Unexpected input inventory",
    )
    data = budget.read(DATA, "annotations.json")
    require(
        data["version"] == 1
        and data["status"] == "draft"
        and data["independent_review"] == "pending"
        and data["unclassified"] == []
        and data["cases"].keys() == chosen.keys(),
        "Annotation drift",
    )
    cases = []
    reviews = {}
    operations = set()
    counts = Counter()
    edits = 0
    for cid, (pin, row) in chosen.items():
        case = budget.read(DATA, cid + ".json")
        annotation = data["cases"][cid]
        request, keys = check_case(cid, pin, row, case, annotation)
        require(operations.isdisjoint(keys), "Repeated operation")
        operations.update(keys)
        labels = {sid: item["label"] for sid, item in annotation["labels"].items()}
        counts.update(labels.values())
        edits += sum(item["direct_edit"] for item in annotation["labels"].values())
        cases.append((cid, request, labels))
        reviews[cid] = case["review_data"]
    summary.update(
        labels=dict(counts),
        coverage={
            kind: sum(kind in a["mechanisms"] for a in data["cases"].values()) for kind in CAP
        },
        direct_edits=edits,
        independent_review=data["independent_review"],
        unclassified=data["unclassified"],
        freeze_sha256=FREEZE,
    )
    return cases, data["cases"], summary, reviews


def load():
    """Return (case ID, AnalysisRequest, labels keyed by stable test ID) in selection order."""
    return checked()[0]


def annotations(case_id):
    return checked()[1][case_id]


def review_data(case_id):
    """Verified text by revision and path, kept outside the Python snapshots."""
    return checked()[3][case_id]


def verify():
    return checked()[2]


def replay_project(directory, record):
    require(history(record) == first_parents(directory, record["tip"]), "Mirror history drift")
    for row, observed in zip(record["pairs"], pairs(directory, record["tip"]), strict=True):
        require(observed == {k: v for k, v in row.items() if k != "review"}, "Mirror ledger drift")
        if cid := row.get("review", {}).get("id"):
            stored = budget.read(DATA, cid + ".json")
            require(capture(directory, record, row, cid) == stored, "Mirror capture drift")
    if record["stop"] == "root":
        last = record["pairs"][-1]["base"] if record["pairs"] else record["tip"]
        headers = git(directory, "cat-file", "commit", last).split(b"\n\n", 1)[0]
        require(
            not any(line.startswith(b"parent ") for line in headers.splitlines()),
            "Incomplete first-parent chain",
        )


def replay(mirrors):
    records = budget.read(DATA, "search.json")["repositories"]
    for i, record in enumerate(records, 1):
        directory = mirrors / f"b{i:02}.git"
        replay_project(directory, record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path)
    args = parser.parse_args()
    result = verify()
    if args.mirrors:
        replay(args.mirrors)
    print(json.dumps(result, indent=2, sort_keys=True))
