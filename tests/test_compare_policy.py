"""Pinned comparison views can be inspected without starting the full replay."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def cli(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    for key in ("CASE", "CANDIDATE", "REFERENCE", "POOL", "BUDGET", "FORMAT"):
        monkeypatch.delenv(key, raising=False)
    return import_module("scripts.compare_policy")


@pytest.fixture
def regression(cli):
    dispatch = import_module("scripts.dispatch_validation")
    reference = import_module("scripts.transfer_reference")
    replay = import_module("scripts.transfer_replay")
    opts, implementation = reference.settings()
    item = next(dispatch.fresh(opts))
    return {item[0]: replay.run_case(item, opts, implementation, "kaelzhang/python-aioretry")}


def test_compare_policy_evidence(cli, regression, capsys):
    args = ["--reference", "async", "--candidate", "policy"]
    cli.main(args, cases=regression)
    summary = capsys.readouterr().out
    assert "enters  8 -> 2" in summary and "exits  5 -> 6" in summary
    assert "remains  1 -> 1" in summary and "Conservative module/import" in summary
    assert "invoke  base aioretry/retry.py:120  head aioretry/retry.py:122" in summary
    assert "Operation range unknown" in summary
    cli.main([*args, "--format", "json"], cases=regression)
    first = capsys.readouterr().out
    cli.main([*args, "--format", "json"], cases=regression)
    assert capsys.readouterr().out == first
    rows = json.loads(first)["rows"]
    assert [r["test"].split("::")[-1] for r in rows if r["status"] == "exits"] == [
        "test_error_usage"
    ]
    entered = next(r for r in rows if r["status"] == "enters")
    assert entered["test"].endswith("::test_retry_policy_raises")
    assert set(entered["candidate"]["operations"]["head"]) == {"invoke"}


def test_env_whole_head(cli, regression, capsys, monkeypatch):
    for key, value in dict(
        CASE="aioretry_policy",
        POOL="whole_head",
        BUDGET="1",
        REFERENCE="async",
        CANDIDATE="policy",
        FORMAT="json",
    ).items():
        monkeypatch.setenv(key, value)
    cli.main([], cases=regression)
    (item,) = json.loads(capsys.readouterr().out)["rows"]
    assert item["test"].endswith("::test_simple")
    assert item["candidate"]["operations"]["head"]["direct_edit"] == [
        "test/test_aioretry.py",
        30,
        61,
    ]


def test_empty_pool_and_source_review(cli, capsys):
    path = Path(__file__).resolve().parents[1] / "datasets/policy-transfer-v1/group-a-first.json"
    cases = json.loads(path.read_bytes())["cases"]
    args = ["--case", "aiohttp_methods", "--candidate", "async", "--budget", "all"]
    cli.main(args, cases=cases)
    text = capsys.readouterr().out
    assert "No recommendations" in text and "Separate source review" in text
    assert "aiohttp_retry/client.py:92" in text
    cli.main([*args, "--pool", "whole_head"], cases=cases)
    assert "direct_edit" in capsys.readouterr().out


def test_missing_label_and_invalid_arguments(cli, regression, capsys):
    del regression["aioretry_policy"]["labels"]["test/test_aioretry.py::test_abandon"]
    cli.main(["--candidate", "async"], cases=regression)
    assert "[unclassified]" in capsys.readouterr().out
    for option in ("case", "candidate", "budget", "pool", "format"):
        with pytest.raises(SystemExit, match="2"):
            cli.main(["--" + option, "invalid"], cases=regression)


def test_ranges_distinguish_provider_and_client(cli):
    sid = "test.py::test_retry"
    case = {"changes": {}}
    target = "pkg/driver.py"
    row = {"path": [target + "::Retrier.run"], "operation": [12, 15]}
    arm = {
        "proof": {sid: {"before": row, "after": row | {"operation": [13, 16]}}},
        "exits": {},
        "bypasses": {},
    }
    assert cli.ranges(case, sid, arm) == dict(
        base={"wait_for": [target, 12, 15]}, head={"wait_for": [target, 13, 16]}
    )
    arm["exits"][sid] = {k: dict(close=[34, 34], provider=target) for k in ("before", "after")}
    assert cli.ranges(case, sid, arm)["base"] == {"close": ["test.py", 34, 34]}
