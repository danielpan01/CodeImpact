import json
from pathlib import Path

import pytest


@pytest.fixture
def cli(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import compare_impact, evaluate_policy_transfer, impact_replay, transfer_corpus

    opts, implementation = transfer_corpus.frozen(evaluate_policy_transfer.FREEZE)
    item = next(impact_replay.controls())
    row = impact_replay.measure_case(item, "response examples", item[1], None, opts, implementation)
    return compare_impact, {item[0]: row}


def test_comparison_and_missing(cli, capsys):
    api, cases = cli
    args = ["--case", "response-retry", "--format", "json"]
    api.main(args, cases=cases)
    view = json.loads(capsys.readouterr().out)
    assert view["review"] == "draft"
    test = view["rows"][0]["test"]
    api.main(args + ["--explain", "--engine", "combined", "--test", test], cases=cases)
    report = json.loads(capsys.readouterr().out)
    assert report["detail"]["operations"]["base"]["delay"]
    for extra in (
        ["--case", "bogus"],
        ["--reference", "bad"],
        ["--budget", "none"],
        ["--explain", "--test", "fake"],
    ):
        with pytest.raises(SystemExit) as e:
            api.main(args + extra, cases=cases)
        assert e.value.code == 2


def test_pin_or_shape_failure(cli, tmp_path):
    api, _ = cli
    for raw in (b"{}", b'{"version":1,"version":2}', b'{"oops"'):
        (tmp_path / "report.json").write_bytes(raw)
        with pytest.raises(ValueError):
            api.read_receipt(tmp_path, "report.json", "f" * 64)


def test_group_totals_and_invalid_metadata(cli, capsys):
    api, cases = cli
    api.main(["--group", "response-control", "--format", "json"], cases=cases)
    view = json.loads(capsys.readouterr().out)
    assert view["engines"]["combined"]["cases"] == 1
    assert view["review"] == "draft"
    with pytest.raises(SystemExit):
        api.main(["--group", "unknown"], cases=cases)
    row = cases["response-retry"]
    row["baseline"]["repository"] = "different"
    with pytest.raises(ValueError, match="Conflicting"):
        api.attach(cases)


def test_rejects_bad_shape_even_with_matching_hash(cli, tmp_path):
    from hashlib import sha256

    api, _ = cli
    for raw in [
        b'{"version":true,"cases":{}}',
        b'{"version":1,"cases":[],"cases":{}}',
        b'{"version":1,"cases":{},"review":"approved"}',
    ]:
        (tmp_path / "modified.json").write_bytes(raw)
        with pytest.raises(ValueError):
            api.read_receipt(tmp_path, "modified.json", sha256(raw).hexdigest())


def test_earlier_engines_cannot_claim_combined_proof(cli):
    api, cases = cli
    row = cases["response-retry"]
    sid = next(iter(row["response"]))
    row["operations"] = [dict(test=sid, proof="reached", operation="new delay")]
    row["unsupported"] = {sid: "constructor diagnostics"}
    old = api.explain(row, "case", sid, "shipped", "unchanged")
    assert old["operations"][0]["proof_engine"] == "combined"
    assert old["detail"]["missing_proof"] != "constructor diagnostics"


@pytest.mark.parametrize("field", ["symbol", "revision", "edge"])
def test_bad_witness_identity(cli, field):
    api, cases = cli
    row = cases["response-retry"]
    sid = row["orders"]["combined"][0]
    witness = row["updates"]["combined"]["changed"][sid]
    if field == "edge":
        row["edges"][witness["evidence_edges"][0]]["id"] = "0" * 64
    elif field == "revision":
        witness["path_revision"] = "mixed"
    else:
        witness["symbol"] = "other.py::test_another"
    with pytest.raises(ValueError):
        api.detail(row, sid, "combined", 1)
