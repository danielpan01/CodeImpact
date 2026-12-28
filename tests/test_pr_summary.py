"""The opt-in example uses the real worker, with GitHub replaced at the HTTP boundary."""

import copy
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

import httpx
import pytest
from test_github import BASE, HEAD, MERGE, NEW_TREE, OLD_TREE, FakeGitHub

from codeimpact.analyzer import analyze
from codeimpact.demo import demo_request
from codeimpact.models import AnalysisRequest, Snapshot

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def tool(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import pr_summary

    return pr_summary


def server(before=None, after=None, fork=False):
    api = FakeGitHub(before, after, fork)
    # Keep the PR stable for the final identity check unless a test moves it.
    api.pull = f"/repos/{api.repo}/pulls/7"
    api.routes[api.pull] = copy.deepcopy(api.metadata)
    forward = api.routes.pop(api.compare_path)
    left = f"acme:{BASE}" if fork else BASE
    right = f"contributor:{HEAD}" if fork else HEAD
    api.compare_path = f"/repos/{api.repo}/compare/{left}...{right}"
    api.routes[api.compare_path] = forward
    api.reverse = f"/repos/{api.head_repo}/compare/{right}...{left}"
    api.routes[api.reverse] = dict(base_commit=dict(sha=HEAD), merge_base_commit=dict(sha=MERGE))
    api.event = dict(
        action="synchronize",
        number=7,
        repository=api.metadata["base"]["repo"],
        pull_request=api.metadata,
        after=HEAD,
    )
    return api


@pytest.fixture
def action(tool, tmp_path, monkeypatch, capsys):
    event = tmp_path / "event.json"
    output = tmp_path / "summary"
    output.write_text("Previous step text\n")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    monkeypatch.setenv("GITHUB_REPOSITORY", "acme/widget")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(output))
    monkeypatch.setenv("GITHUB_SHA", "9" * 40)
    monkeypatch.setenv("CODEIMPACT_GITHUB_TOKEN", "UNUSED_CREDENTIAL")

    def run(api, expected=0, raw=None, handler=None):
        event.write_bytes(json.dumps(api.event).encode() if raw is None else raw)
        code = tool.main(["--github"], transport=httpx.MockTransport(handler or api))
        out, err = capsys.readouterr()
        assert code == expected, (code, err, output.read_text()[:200])
        assert not out and not err
        prefix = "Previous step text\n"
        text = output.read_text()
        assert text.startswith(prefix)
        assert "full suite" in text and "UNUSED_CREDENTIAL" not in text
        assert "SECRET" not in text and len(text.encode()) <= 32768
        if expected:
            assert "unavailable" in text.lower() and "Rank " not in text
        return text[len(prefix) :]

    return run


@pytest.mark.parametrize("fork", [False, True])
def test_public_event_matches_shipped_cli_for_immutable_inputs(tool, action, fork, monkeypatch):
    from scripts.review_report import normalize

    demo = demo_request()
    api = server(demo.base.files, demo.head.files, fork)
    api.event["pull_request"]["title"] = "SECRET ::error:: [inject](evil)"
    reports = []
    analyze_pair = tool.analyze_pair

    async def capture(pair, trees):
        report = await analyze_pair(pair, trees)
        reports.append(report)
        return report

    monkeypatch.setattr(tool, "analyze_pair", capture)
    summary = action(api)
    cli = json.loads(subprocess.check_output([sys.executable, "-m", "codeimpact.cli", "--demo"]))
    # The demo CLI names this example. The event labels the same files by their SHAs.
    (report,) = reports
    assert report["label"] == f"{MERGE[:8]} → {HEAD[:8]}"
    assert normalize(report | {"label": cli["label"]}) == normalize(cli)
    assert len(cli["recommendations"]) == 3
    for rank, row in enumerate(cli["recommendations"], 1):
        assert f"Rank {rank}" in summary
        assert " → ".join(row["evidence_path"]) in summary
    assert summary.index("Rank 1") < summary.index("Rank 2") < summary.index("Rank 3")
    assert all(sha in summary for sha in [BASE, MERGE, HEAD])
    assert "9" * 40 not in summary
    assert f"https://github.com/{api.head_repo}/blob/{HEAD}/tests/test_api.py#L3" in summary
    assert "return total" not in summary
    assert all("authorization" not in request.headers for request in api.calls)
    assert sum(request.url.path == api.pull for request in api.calls) == 2
    assert all("9" * 40 not in str(request.url) for request in api.calls)
    assert any(request.url.path.endswith("/git/commits/" + MERGE) for request in api.calls)
    assert not any(request.url.path.endswith("/git/commits/" + BASE) for request in api.calls)


def test_deleted_dependency_keeps_merge_base_link_and_head_test(action):
    api = server()
    api = server(api.before, {k: v for k, v in api.before.items() if k != "core.py"}, True)
    summary = action(api)
    assert "merge base only" in summary and "removed" in summary
    assert f"acme/widget/blob/{MERGE}/core.py#L1" in summary
    assert f"{api.head_repo}/blob/{HEAD}/test_cart.py" in summary
    assert f"{HEAD}/core.py" not in summary


def test_direct_edits_keep_original_ranks_and_limit(action):
    old = {"a.py": "def price(): return 1"}
    for i in range(5):
        old[f"test_{i}.py"] = f"from a import price\ndef test_{i}(): price()"
    new = old | {"a.py": "def price(): return 2", "test_new.py": "def test_new(): pass"}
    summary = action(server(old, new))
    assert "Direct test edits" in summary and "Rank 1 " not in summary
    assert [f"Rank {i} " in summary for i in range(2, 6)] == [True, True, True, False]
    assert "3 of 5" in summary and "test_4.py" not in summary


@pytest.mark.parametrize(
    "before,after,message",
    [
        ({}, {"a.py": "i=1"}, "No supported tests"),
        ({"test_old.py": "def test_old(): pass"}, {}, "No supported tests"),
        ({}, {"test_new.py": "def test_new(): pass"}, "direct edits"),
        ({"test_t.py": "def test_t(): pass"}, {"test_t.py": "def test_t(): pass"}, "No changed"),
        (
            {"test_t.py": "def test_t(): pass"},
            {"test_t.py": "def test_t(): pass", "a.py": "i=1"},
            "No supported path",
        ),
    ],
)
def test_empty_states(action, before, after, message):
    summary = action(server(before, after))
    assert message in summary and "Rank " not in summary


@pytest.mark.parametrize(
    "failure",
    [
        "number",
        "repo",
        "bad_sha",
        "deleted_fork",
        "private",
        "after",
        "ref",
        "wrong_action",
        "wrong_name",
        "duplicate",
        "deep",
        "oversize",
        "non_string",
        "wrong_host",
    ],
)
def test_reject_invalid_events_before_network(action, monkeypatch, failure):
    api = server()
    pr = api.event["pull_request"]
    raw = None
    if failure == "number":
        api.event["number"] = True
    elif failure == "repo":
        pr["base"]["repo"]["full_name"] = "other/repo"
    elif failure == "bad_sha":
        pr["base"]["sha"] = BASE + "\n"
    elif failure == "deleted_fork":
        pr["head"]["repo"] = None
    elif failure == "private":
        pr["head"]["repo"]["private"] = True
    elif failure == "after":
        api.event["after"] = BASE
    elif failure == "ref":
        pr["head"]["sha"] = "refs/pull/7/merge"
    elif failure == "wrong_action":
        api.event["action"] = "closed"
    elif failure == "wrong_name":
        monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request_target")
    elif failure == "duplicate":
        raw = b'{"number":7,' + json.dumps(api.event).encode()[1:]
    elif failure == "deep":
        raw = b"[" * 40
    elif failure == "oversize":
        raw = b" " * (8 * 1024 * 1024) + json.dumps(api.event).encode()
    elif failure == "non_string":
        pr["head"]["sha"] = 42
    else:
        pr["head"]["repo"]["full_name"] = "evil/../SECRET"
    action(api, 2, raw)
    assert not api.calls


@pytest.mark.parametrize(
    "part", ["before", "after", "merge", "reverse", "base", "commit", "tree", "blob", "repo"]
)
def test_no_stale_or_partial_review(action, part):
    api = server()
    if part == "before":
        api.routes[api.pull]["head"]["sha"] = "8" * 40
    if part == "repo":
        api.routes[api.pull]["head"]["repo"]["full_name"] = "other/fork"
    if part == "merge":
        api.routes[api.reverse]["merge_base_commit"]["sha"] = "e" * 40
    if part == "reverse":
        api.routes[api.reverse]["base_commit"]["sha"] = "a" * 40
    if part == "base":
        api.routes[api.compare_path]["base_commit"]["sha"] = "8" * 40
    if part == "commit":
        api.routes[f"/repos/{api.repo}/git/commits/{MERGE}"]["sha"] = BASE
    if part == "tree":
        api.routes[f"/repos/{api.repo}/git/trees/{NEW_TREE}"]["truncated"] = True
    if part == "blob":
        next(v for k, v in api.routes.items() if "/blobs/" in k)["content"] = "U0VDUkVU"

    def respond(request):
        response = api(request)
        if part == "after":
            api.routes[api.pull]["base"]["sha"] = "8" * 40
        return response

    action(api, 2 if part in {"before", "after", "repo", "tree"} else 3, handler=respond)


@pytest.mark.parametrize(
    "status,reason",
    [
        (401, "access"),
        (403, "access"),
        (429, "rate"),
        (404, "history"),
        (503, "service"),
        (302, "redirect"),
        (0, "timed out"),
    ],
)
def test_unavailable_service(action, status, reason):
    api = server()
    api.overrides[api.pull] = (
        httpx.Response(status, text="SECRET") if status else httpx.ReadTimeout("SECRET")
    )
    assert reason in action(api, 3).lower()
    assert len(api.calls) == 1


def test_over_budget_input_is_not_an_empty_review(action):
    api = server()
    api.routes[f"/repos/{api.repo}/git/trees/{OLD_TREE}"]["tree"][0]["size"] = 200001
    assert "limit" in action(api, 2)


def test_unparseable(action):
    assert "parse" in action(server({}, {"a.py": "def SECRET("}), 2)


def test_no_supported_sources(action):
    assert "Python" in action(server({}, {}), 2)


def test_ambiguous_revision_and_conservative_evidence_are_explicit(action, tool):
    mixed = AnalysisRequest.model_validate_json(
        (ROOT / "tests/fixtures/mixed-revisions.json").read_text()
    )
    report = analyze(mixed).model_dump(mode="json")
    assert "mixed revisions" in tool.render(report, preview="mixed")
    report["recommendations"][0]["path_revision"] = "both"
    with pytest.raises(tool.GitHubError):
        tool.render(report, preview="mixed")
    report["recommendations"][0]["path_revision"] = "mixed"
    report["recommendations"][0]["evidence_edges"].reverse()
    with pytest.raises(tool.GitHubError) as error:
        tool.render(report, preview="mixed")
    assert error.value.code == "evidence"

    old = {"a.py": "VALUE = 1", "test_a.py": "import a\ndef test_a(): return a.VALUE"}
    summary = action(server(old, old | {"a.py": "VALUE = 2"}))
    assert "Conservative module/import dependency" in summary


def test_fixture_and_limit_on_long_paths(tool):
    tests = {
        "tests/conftest.py": (
            "import pytest\nfrom rates import price\n@pytest.fixture\ndef rate(): return price()"
        ),
        "tests/test_a.py": "def test_rate(rate): assert rate == 1",
    }
    pair = AnalysisRequest(
        base=Snapshot(files=tests | {"rates.py": "def price(): return 1"}),
        head=Snapshot(files=tests | {"rates.py": "def price(): return 2"}),
    )
    text = tool.render(analyze(pair).model_dump(mode="json"), preview="fixture")
    assert "Resolved fixture dependency" in text
    assert "path too long" in tool.link("Head test", "a/b", HEAD, "界" * 490 + ".py", 1)


@pytest.mark.parametrize("code", ["analysis_timeout", "worker_failed", "report_too_large"])
def test_worker_errors_are_explicit_and_redacted(action, tool, monkeypatch, code):
    async def fail(*args, **kwargs):
        raise tool.WorkerError(code, "SECRET")

    monkeypatch.setattr(tool.WorkerRunner, "run", fail)
    action(server(), 3)


def test_hostile_paths_are_literal_and_links_stay_pinned(action):
    name = "test_\n::notice::@me.py".replace(":", "") + "\x60](![<a>|%2F#?\u202e).py"
    old = {name: "from a import price\ndef test_x(): price()", "a.py": "def price(): return 1"}
    summary = action(server(old, old | {"a.py": "def price(): return 2"}))
    assert quote(name, safe="/") in summary
    assert all(
        bad not in summary for bad in ("\nnotice", "@me", "<a>", "\u202e", "![", "](http://")
    )
    assert "Rank 1" in summary


def test_failure_to_write_is_an_error(tool, tmp_path, monkeypatch, capsys):
    target = tmp_path / "do-not-write"
    target.write_text("safe")
    link = tmp_path / "link"
    link.symlink_to(target)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(link))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "invalid")
    assert tool.main(["--github"]) == 3
    assert target.read_text() == "safe"
    assert "summary" in capsys.readouterr().err.lower()


@pytest.mark.parametrize("case", ["normal", "empty", "adversarial"])
def test_reproducible_local_previews(tool, monkeypatch, tmp_path, capsys, case):
    output = tmp_path / "unused"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(output))
    assert tool.main(["--preview", case]) == 0
    text = capsys.readouterr().out
    assert not output.exists()
    assert text == (ROOT / "docs/examples/pr-summary" / f"{case}.md").read_text()
    assert "github.com/" not in text and "full suite" in text and case in text
    if case == "adversarial":
        assert (
            "Rank 1" in text and "@team" not in text and "<img" not in text and "\u202e" not in text
        )


def test_example_is_an_unprivileged_template_with_hash_locked_runtime():
    directory = ROOT / "docs/examples/pr-summary"
    example = (directory / "advisory.yml").read_text()
    assert "permissions: {}" in example and "pull_request:" in example
    assert "REPLACE_WITH_REVIEWED_CODEIMPACT_COMMIT" in example
    assert "git rev-parse --verify 'FETCH_HEAD^{commit}'" in example
    assert "--require-hashes" in example and "-I -B -m scripts.pr_summary --github" in example
    for unsafe in (
        "pull_request_target",
        "uses:",
        "${{",
        "GITHUB_TOKEN",
        "GITHUB_SHA",
        "continue-on-error",
        "upload-artifact",
        "github.event",
        "secrets.",
    ):
        assert unsafe not in example
    locked = (ROOT / "requirements-dev.lock").read_text().splitlines()
    for line in (directory / "linux.lock").read_text().splitlines():
        if line.startswith("#"):
            continue
        pin, digest = line.split(" --hash=sha256:")
        assert pin in locked and len(digest) == 64 and bytes.fromhex(digest)
