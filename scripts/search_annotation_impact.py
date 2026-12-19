"""First-parent annotation-only screen and source receipts. No analyzer recommendations."""

import ast
from collections import Counter
from functools import lru_cache
from itertools import pairwise

from codeimpact.discovery import CURRENT_POLICY, is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.evaluate_data_read_ties import pinned
from scripts.search_fixture_receivers import git, inventory, objects, parse

DATA = budget.ROOT / "datasets/annotation-impact-v1/holdout"
CUTOFF = "2025-12-31T23:59:59Z"
LIMIT = 120
FREEZE = "4ac3b4c250d77898ac5a1d8bce06c81220c963e9dadc58532886bda5bc6efc20"


def signatures(tree):
    """Discard exactly the outer definition's annotations, keeping nested syntax intact."""
    counts = Counter(n.name for n in tree.body if isinstance(n, ast.FunctionDef))
    result = {}
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or counts[node.name] != 1 or node.decorator_list:
            continue
        original = ast.dump(node)
        node.returns = None
        args = node.args
        for arg in (*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg):
            if arg:
                arg.annotation = None
        result[node.name] = (original, ast.dump(node), [node.lineno, node.end_lineno])
    return result


@lru_cache(maxsize=256)
def inspect_blob(repo, sha):
    tree = parse(objects(repo, [sha])[0][1])
    return signatures(tree) if tree else {}


def screen(repo, old, new):
    for files in (old, new):
        sizes = [size for _, size in files.values()]
        if (
            len(files) > 300
            or sum(sizes) > MAX_TOTAL_BYTES
            or max(sizes, default=0) > MAX_FILE_BYTES
        ):
            return "snapshot_limit"
    changed = sorted(p for p in old.keys() & new.keys() if old[p] != new[p] and not is_test_file(p))
    if not changed:
        return "no_surviving_production_file_edit"
    leads = {}
    for path in changed:
        before, after = (inspect_blob(repo, files[path][0]) for files in (old, new))
        for name in sorted(before.keys() & after.keys()):
            a, b = before[name], after[name]
            if a[0] != b[0] and a[1] == b[1]:
                leads[f"{path}::{name}"] = {"base": a[2], "head": b[2]}
    return leads or "no_annotation_only_target"


def pairs(repo, tip, count=LIMIT):
    require(git(repo, "rev-parse", "--is-bare-repository").strip() == b"true", "Not bare")
    first = (
        git(repo, "rev-list", "--first-parent", "--before=" + CUTOFF, "-1", tip).decode().strip()
    )
    commits = git(repo, "rev-list", "--first-parent", f"-{count + 1}", first).decode().splitlines()
    new = inventory(repo, first)[0]
    for head, base in pairwise(commits):
        old = inventory(repo, base)[0]
        yield {"head": head, "base": base, "screen": screen(repo, old, new)}
        new = old


def selections(ledger, mirrors=None):
    """Validate this sample's actual stop pattern. All four manual leads qualified."""
    runs = ledger["repositories"]
    require(
        ledger["limit"] == LIMIT
        and ledger["cutoff"] == CUTOFF
        and len(runs) == len({r["repository"] for r in runs}) == 8
        and not ledger["manual_exclusions"]
        and all(r["status"] == "not reached" and "pairs" not in r for r in runs[2:]),
        "Holdout search scope drift",
    )
    found = {}
    for run, cap, stop in [(runs[0], 3, "repository cap"), (runs[1], 1, "case cap")]:
        repo, rows = run["repository"], run["pairs"]
        leads = [r for r in rows if isinstance(r["screen"], dict)]
        require(
            run["status"] == stop
            and 0 < len(rows) <= run["batched_pairs"] <= LIMIT
            and all(a["base"] == b["head"] for a, b in pairwise(rows))
            and len(leads) == cap
            and leads[-1] == rows[-1],
            "Holdout search prefix drift",
        )
        if mirrors:
            history = list(pairs(mirrors / (repo.split("/")[1] + ".git"), run["tip"]))
            require(
                len(history) == run["batched_pairs"] and history[: len(rows)] == rows,
                "Holdout history drift",
            )
        for lead in leads:
            found[ledger["selected"][lead["head"]]] = (repo, lead)
    require(len(found) == len(ledger["selected"]) == 4, "Incomplete holdout")
    return found


def check_source(request, review, leads):
    """Recheck the edited fields and each cited call location against the two source trees."""
    target = review["target"]
    require(
        target == min(leads) and not review["records"][review["caller"]]["direct_edit"],
        "Focal selection drift",
    )
    before, after = [], []
    for side, snapshot in (("base", request.base), ("head", request.head)):
        trees = {path: ast.parse(text) for path, text in snapshot.files.items()}
        functions = {
            path: signatures(tree) for path, tree in trees.items() if not is_test_file(path)
        }
        for sid, spans in sorted(leads.items()):
            path, name = sid.split("::")
            original, stripped, span = functions[path][name]
            require(span == spans[side], "Holdout target range drift")
            (before if side == "base" else after).append((original, stripped))
        for sid, record in review["records"].items():
            path, name = sid.split("::")
            tree = trees[path]
            fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
            calls = {
                (n.lineno, n.end_lineno, ast.unparse(n.func))
                for n in ast.walk(fn)
                if isinstance(n, ast.Call)
            }
            cites = record["calls"][side]
            require(
                cites
                and all(tuple(c) in calls for c in cites)
                and any(
                    isinstance(n, (ast.Import, ast.ImportFrom))
                    and n.lineno == record["imports"][side]
                    for n in tree.body
                ),
                "Holdout caller site drift",
            )
            if sid == review["caller"]:
                require(
                    any(c[2].split(".")[-1] == target.split("::")[1] for c in cites),
                    "Missing focal invocation",
                )
    require(
        all(a != b and x == y for (a, x), (b, y) in zip(before, after, strict=True)),
        "Non-annotation edit in holdout target",
    )


def inputs(directory=DATA, *, reverse=False, mirrors=None):
    freeze = pinned(directory, "freeze.json", FREEZE)
    for name, sha in freeze["inputs"].items():
        require(budget.file_hash(budget.safe_file(directory, name)) == sha, f"Input drift: {name}")
    settings = freeze["settings"]
    reviews = budget.read(directory, "labels.json")
    cases = selections(budget.read(directory, "search.json"), mirrors)
    require(
        reviews["drafted_before_analysis"] is True
        and reviews["independent_review"] == "pending"
        and reviews["cases"].keys() == cases.keys()
        and settings["policy"] == CURRENT_POLICY,
        "Holdout review scope drift",
    )
    for cid, (repo, lead) in cases.items():
        case = budget.read(directory, cid + ".json")
        review = reviews["cases"][cid]
        request, trees = budget.validate_inputs(case, review["records"], settings)
        require(
            case["repository"] == repo
            and case["id"] == cid
            and case["change_url"] == f"https://github.com/{repo}/commit/{lead['head']}"
            and trees == (None, None)
            and not review["unreviewed"]
            and not review["removed"],
            "Holdout identity drift",
        )
        license_text = budget.safe_file(directory, repo.split("/")[1] + ".LICENSE").read_bytes()
        for side, snapshot in (("base", request.base), ("head", request.head)):
            receipt = case["revisions"][side]["receipt"]
            discovery = case["discovery"][side]
            require(
                receipt["commit"]["sha"] == lead[side]
                and receipt["license"]["text"].encode() == license_text
                and set(discovery["discovered_ids"]) == review["records"].keys()
                and 1 <= len(review["records"]) <= 200
                and not discovery["unparseable_files"],
                "Holdout commit, license or discovery drift",
            )
            if reverse:
                snapshot.files = dict(reversed(snapshot.files.items()))
        check_source(request, review, lead["screen"])
        yield request, settings, review["records"]
