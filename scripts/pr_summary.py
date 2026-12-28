"""Render a public pull request as advisory Markdown. Only --github uses the network."""

import argparse
import asyncio
import os
import re
import stat
import sys
from dataclasses import dataclass
from typing import Literal
from urllib.parse import quote

import httpx
from pydantic import Field

from codeimpact.demo import demo_request
from codeimpact.execution import WorkerError, WorkerRunner
from codeimpact.github import (
    MAX_SECONDS,
    SHA,
    Comparison,
    GitHubError,
    GitHubReader,
    GitObject,
    PullRequest,
    Repository,
    public_repository,
)
from codeimpact.models import AnalysisRequest, Snapshot
from scripts.review_report import NOTICE, read, review

TITLE = "## CodeImpact · Python change review"
LIMIT = 32 * 1024

# Constant messages only. Neither upstream errors nor analyzer diagnostics are safe to print.
UNAVAILABLE = {
    "invalid_event": "Invalid pull request event or repository identity.",
    "moved": "PR identity or revisions changed. Review the latest event.",
    "unavailable_repository": "The source repository is missing or inaccessible.",
    "private_repository": "Only public repositories are supported.",
    "incomplete_tree": "Incomplete repository tree. No partial review was generated.",
    "unsupported_encoding": "Only UTF-8 Python source is supported.",
    "unsupported_source": "Unsupported or overly complex Python input.",
    "invalid_path": "Unsupported repository path.",
    "too_large": "The input exceeds the analysis or download limits.",
    "parse": "Could not parse all supported files. Inspect the change manually.",
    "no_python": "Neither revision contains supported Python files.",
}
ERRORS = {
    "github_auth": "GitHub denied anonymous access.",
    "github_forbidden": "GitHub denied access to the requested data.",
    "rate_limited": "GitHub rate limit reached. Retry after the limit resets.",
    "not_found": "PR or immutable history unavailable. Check public access and revisions.",
    "redirect": "GitHub returned a redirect. Check the repository identity.",
    "invalid_response": "Inconsistent or incomplete GitHub revision data.",
    "github_unavailable": "GitHub service unavailable. Retry later.",
    "network": "GitHub connection failed. Retry later.",
    "timeout": "GitHub access timed out. Retry later.",
    "analysis_timeout": "Analysis timed out.",
    "memory_limit": "The analysis worker exceeded its memory limit.",
    "resource_limit": "The analysis worker reached a resource limit or stopped.",
    "report_too_large": "The report exceeded the worker output limit.",
    "evidence": "The analysis returned inconsistent evidence.",
}


class Event(GitObject):
    action: Literal["opened", "reopened", "synchronize"]
    repository: Repository
    number: int = Field(ge=1, le=9_999_999_999)
    pull_request: PullRequest
    after: SHA | None = None


@dataclass(frozen=True)
class Revisions:
    repo: str
    number: int
    base: str
    fork: str
    head: str
    merge: str


def check(condition, code):
    if not condition:
        raise GitHubError(code, "")


def event_from_runner(env):
    check(env.get("GITHUB_EVENT_NAME") == "pull_request", "invalid_event")
    try:
        event = Event.model_validate(read(env["GITHUB_EVENT_PATH"]))
        pr = event.pull_request
        repo = public_repository(event.repository)
        public_repository(pr.head.repo)
        base_repo = public_repository(pr.base.repo)
    except ValueError as exc:
        raise GitHubError("invalid_event", "") from exc
    except GitHubError as exc:
        if exc.code == "invalid_response":
            raise GitHubError("invalid_event", "") from exc
        raise
    check(
        event.number == pr.number
        and repo == env.get("GITHUB_REPOSITORY") == base_repo
        and ("after" not in event.model_fields_set or event.after == pr.head.sha)
        and "0" * 40 not in (pr.base.sha, pr.head.sha),
        "invalid_event",
    )
    return event


async def pinned_inputs(event, reader):
    pr = event.pull_request
    repo = public_repository(pr.base.repo)
    fork = public_repository(pr.head.repo)
    base, head = pr.base.sha, pr.head.sha

    async def verify_current():
        current = await reader.get(f"/repos/{repo}/pulls/{event.number}", PullRequest)
        check(
            (current.number, current.base, current.head) == (event.number, pr.base, pr.head),
            "moved",
        )

    async def compare(origin, left, other, right):
        pair = f"{left}...{right}"
        if origin != other:
            pair = f"{origin.split('/')[0]}:{left}...{other.split('/')[0]}:{right}"
        result = await reader.get(f"/repos/{origin}/compare/{pair}?per_page=1", Comparison)
        check(result.base_commit.sha == left, "invalid_response")
        return result.merge_base_commit.sha

    # The comparison names its base, but has no required head field. Check both
    # directions and require agreement. Never use a paginated commit/file list.
    await verify_current()
    merge = await compare(repo, base, fork, head)
    check(merge != "0" * 40 and merge == await compare(fork, head, repo, base), "invalid_response")
    skipped = []
    before = await reader.snapshot(repo, merge, "base", skipped)
    after = await reader.snapshot(fork, head, "head", skipped)
    await verify_current()
    check(before.files or after.files, "no_python")
    pair = AnalysisRequest(base=before, head=after, label=f"{merge[:8]} → {head[:8]}")
    return pair, Revisions(repo, event.number, base, fork, head, merge), bool(skipped)


async def analyze_pair(pair, trees=(None, None)):
    worker = WorkerRunner()
    try:
        result = await worker.run(pair, vendor_trees=trees)
        return result.report.model_dump(mode="json")
    finally:
        await worker.close()


def literal(text):
    # Single-line code spans. Escape delimiters, invisible controls and bidi
    # characters even when a renderer ignores Markdown quoting.
    if text.endswith("::<module>"):
        return literal(text.removesuffix("::<module>")) + "::<module>"
    value = re.sub(
        r"[^a-zA-Z0-9_./: -]",
        lambda m: ascii(m[0])[1:-1] if ord(m[0]) > 126 else f"\\x{ord(m[0]):02x}",
        text[:160],
    )
    return value[:180] + ("…" if len(value) > 180 or len(text) > 160 else "")


def link(label, repo, sha, path, line):
    url = f"https://github.com/{repo}/blob/{sha}/{quote(path, safe='/')}#L{line}"
    return f"[{label}]({url})" if len(url) <= 2048 else f"{label} (path too long for link)"


def describe(row):
    revision = row["revision"]
    edges = row["links"]
    evidence = {side for side in ("before", "after") if all(edge[side] for edge in edges)}
    expected = "both" if len(evidence) == 2 else next(iter(evidence), "mixed")
    check(revision == expected, "evidence")
    kinds = {edge["kind"] for edge in edges}
    if kinds & {"module", "import"}:
        strength = "Conservative module/import dependency"
        why = "Check whether importing the module can exercise the edit."
    elif "fixture" in kinds:
        strength = "Resolved fixture dependency"
        why = "Check the fixture setup that supplies this test."
    else:
        strength = "Resolved call path"
        why = "Check the expected result of this direct call."
        if len(edges) > 1:
            caller = literal(row["path"][-2])
            why = f"Check which inputs `{caller}` passes to the changed code."
    if revision == "before":
        why = "Check how the test handles the previous dependency disappearing."
    elif revision == "mixed":
        why = "Verify each hop separately before drawing a conclusion."
    scope = {
        "both": "both revisions",
        "after": "head only",
        "before": "merge base only",
        "mixed": "mixed revisions, no single revision contains this path",
    }
    return f"{strength} · {scope[revision]}", why


def render(report, *, revisions=None, preview=None, skipped=False):
    check(not any(w.startswith("Cannot parse ") for w in report["warnings"]), "parse")
    changes = {item["symbol"]: item for item in report["changes"]}
    removed = set(report["removed"])
    tests = {n["id"]: n for n in report["nodes"] if n["kind"] == "test" and n["id"] not in removed}
    data = review(report)
    rows = [row for row in data["queue"] if row["id"] not in changes]
    lines = [TITLE, "", f"**Advisory only.** {NOTICE}", ""]
    if revisions:
        r = revisions
        lines += [
            f"[PR #{r.number}](https://github.com/{r.repo}/pull/{r.number}) · "
            f"`{r.repo}` ← `{r.fork}`",
            "",
            f"- Target `{r.base}`",
            f"- Merge base `{r.merge}`",
            f"- Head `{r.head}`",
        ]
    else:
        lines += [f"Local preview · {preview} · illustrative inputs without GitHub links"]
    lines += [
        "",
        f"Head tests **{len(tests)}** · Direct test edits **{data['total'] - len(rows)}** · "
        f"Changed symbols **{len(changes)}**",
        "",
    ]
    for sid, change in list(changes.items())[:3]:
        lines.append(f"- {change['status']} `{literal(sid)}`")
    if len(changes) > 3:
        lines.append(f"- … and {len(changes) - 3} more")
    count = f" · {min(3, len(rows))} of {len(rows)}" if rows else ""
    lines += ["", f"### Unchanged tests to inspect{count}", ""]
    if not tests:
        lines.append("No supported tests were discovered at head.")
    elif not changes:
        lines.append("No changed symbols were detected in the supported scope.")
    elif not rows:
        if data["total"]:
            lines.append("Only direct edits to tests were recommended.")
        lines.append("No supported path from an unchanged test was found.")
    for row in rows[:3]:
        sid, path, edges = row["id"], row["path"], row["links"]
        check(
            sid in tests
            and len(path) > 1
            and path[0] == sid
            and path[-1] in changes
            and len(edges) == len(path) - 1
            and all(
                (e["source"], e["target"]) == (path[i], path[i + 1]) for i, e in enumerate(edges)
            ),
            "evidence",
        )
        change = changes[path[-1]]
        strength, why = describe(row)
        route = (
            " → ".join(map(literal, path))
            if len(path) <= 6
            else (f"{literal(sid)} … ({len(edges)} edges) … {literal(path[-1])}")
        )
        lines += [
            f"**Rank {row['rank']} · `{literal(sid)}`**",
            "",
            f"{strength} · {change['status']} target",
            "",
            f"`{route}`",
            "",
            why,
            "",
        ]
        if revisions:
            test = tests[sid]
            before = row["revision"] == "before" or not change["after"]
            side = "before" if before else "after"
            check(change[side] is not None, "evidence")
            lines += [
                link("Head test", r.fork, r.head, test["path"], test["line"])
                + " · "
                + link(
                    "Merge-base target" if before else "Head target",
                    r.repo if before else r.fork,
                    r.merge if before else r.head,
                    change["path"],
                    change[side]["line"],
                ),
                "",
            ]
    if skipped:
        lines += ["", "Scope excludes symlinks, submodules or ignored Python directories."]
    if any(w.startswith(("Unresolved", "Dynamic", "Wildcard")) for w in report["warnings"]):
        lines += ["", "Some dependencies could not be resolved. Inspect dynamic calls and imports."]
    if lines[-1]:
        lines.append("")
    lines += ["Ranks are heuristic. A path does not prove that the edited line runs.", ""]
    if revisions:
        lines += [
            "Reproduce in a trusted CodeImpact environment with both commits and full history",
            "",
            f"    codeimpact --repo /path/to/repo --base {r.base} --head {r.head}",
        ]
    else:
        lines += [f"    .venv/bin/python -m scripts.pr_summary --preview {preview}"]
    text = "\n".join(lines) + "\n"
    check(len(text.encode()) <= LIMIT, "report_too_large")
    return text


def sample(name):
    if name == "normal":
        return demo_request()
    if name == "empty":
        common = {
            "test_rates.py": (
                "from importlib import import_module\n"
                "def test_rate():\n"
                "    rate = getattr(import_module('rates'), 'rate')\n"
                "    assert rate(100) == 5\n"
            )
        }
    else:
        path = "test_\x60](@team)\n<img src=x>\u202e.py"
        common = {path: "from rates import rate\ndef test_rate():\n    assert rate(100) == 5\n"}
    return AnalysisRequest(
        base=Snapshot(files=common | {"rates.py": "def rate(x): return x * 0.05"}),
        head=Snapshot(files=common | {"rates.py": "def rate(x): return x * 0.08"}),
    )


async def github_summary(transport):
    event = event_from_runner(os.environ)
    async with (
        asyncio.timeout(MAX_SECONDS),
        httpx.AsyncClient(
            trust_env=False, transport=transport, headers={"Accept-Encoding": "identity"}
        ) as client,
    ):
        reader = GitHubReader(client)
        pair, revisions, skipped = await pinned_inputs(event, reader)
        trees = reader.vendor_trees
    report = await analyze_pair(pair, (trees.get("base"), trees.get("head")))
    return render(report, revisions=revisions, skipped=skipped)


def append_summary(path, text):
    flags = os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "ab") as file:
        if not stat.S_ISREG(os.fstat(file.fileno()).st_mode):
            raise OSError
        file.write(text.encode())


def main(argv=None, *, transport=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preview", choices=("normal", "empty", "adversarial"))
    mode.add_argument(
        "--github", action="store_true", help="Read the runner event and write its summary"
    )
    args = parser.parse_args(argv)
    status = 0
    try:
        if args.preview:
            text = render(asyncio.run(analyze_pair(sample(args.preview))), preview=args.preview)
        else:
            text = asyncio.run(github_summary(transport))
    except Exception as exc:
        # Keep even unexpected failures explicit without emitting a source-bearing traceback.
        code = "internal"
        if isinstance(exc, (GitHubError, WorkerError)):
            code = exc.code
        elif isinstance(exc, (TimeoutError, httpx.TimeoutException)):
            code = "timeout"
        elif isinstance(exc, httpx.HTTPError):
            code = "network"
        status = 2 if code in UNAVAILABLE else 3
        reason = UNAVAILABLE.get(code) or ERRORS.get(code, "The review tool or runner failed.")
        text = f"{TITLE}\n\n**Review unavailable.** {reason}\n\n{NOTICE}\n"
    if args.github:
        try:
            append_summary(os.environ["GITHUB_STEP_SUMMARY"], text)
        except (OSError, KeyError, ValueError):
            print("Unable to append the CodeImpact step summary.", file=sys.stderr)
            return 3
    else:
        sys.stdout.write(text)
    return status


if __name__ == "__main__":
    sys.exit(main())
