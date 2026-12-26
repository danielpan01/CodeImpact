"""The local review export uses only the selected arm's archived evidence."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]
SID = "tests/test_bencode.py::test_decode_simple"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import export_semantic_comparison

    return export_semantic_comparison


def sample(cid):
    release = ROOT / "datasets/receiver-dispatch-v1/first-result.json"
    row = json.loads(release.read_bytes())["cases"][cid]
    data = ROOT / "datasets/argument-dispatch-v1/screen" / f"{cid}.json"
    pair = AnalysisRequest.model_validate(
        dict(label=cid, **json.loads(data.read_bytes())["inputs"])
    )
    assert canonical_hash(pair.model_dump(mode="json")) == row["inputs_sha256"]
    row["revisions"] = {
        side: canonical_hash(getattr(pair, side).files) for side in ("base", "head")
    }
    row["receiver_witnesses"] = row["witnesses"]
    row["receiver_edges"] = row["edges"]
    row["receiver_withheld"] = row["prior_withheld"] | row["withheld"]
    row["orders"]["receivers"] = row["orders"]["combined"]
    row["semantic"] = {}
    return row, pair


def test_two_frozen_receipts_one_case_and_exact_locations(api):
    row, pair = sample("arg_bencode")
    original = canonical_hash(row)
    view = api.compare("arg_bencode", row, pair, "arguments", "receivers", "unchanged", "5")
    assert canonical_hash(row) == original
    assert view["version"] == "semantic-comparison-v1"
    assert view["review"] == "draft"
    assert view["evidence"]["reference"]["source"] == "argument-dispatch-v1"
    assert len(view["rows"]) == 21
    test = next(t for t in view["rows"] if t["test"] == SID)
    assert test["reference"]["rank"] is None
    detail = test["candidate"]
    assert detail["rank"] == 13
    assert detail["witness"]["evidence_path"] == [
        SID,
        "torrentool/bencode.py::Bencode.read_string",
        "torrentool/bencode.py::Bencode.decode",
    ]
    assert detail["decision"]["operations"]["base"]["operation"] == [
        "torrentool/bencode.py",
        163,
        163,
    ]
    assert detail["decision"]["operations"]["head"]["operation"] == [
        "torrentool/bencode.py",
        164,
        164,
    ]
    assert view["budget_scores"]["candidate"]["all"]["picked"] == 13
    assert view["budget_scores"]["candidate"]["5"]["picked"] == 5
    edges = view["evidence"]["candidate"]["edges"]
    assert set(edges) < set(row["edges"])
    assert all(row["edges"][key] == edge for key, edge in edges.items())
    encoded = api.encode(view)
    assert b'"files":' in encoded and b'"cases":' not in encoded
    assert len(encoded) < 100_000
    assert json.loads(encoded) == view
    pair.base.files = dict(reversed(pair.base.files.items()))
    pair.head.files = dict(reversed(pair.head.files.items()))
    assert (
        api.encode(
            api.compare("arg_bencode", row, pair, "arguments", "receivers", "unchanged", "5")
        )
        == encoded
    )


def test_missing_historical_path_is_not_borrowed_even_for_shared_selection(api):
    row, pair = sample("arg_bencode")
    view = api.compare("arg_bencode", row, pair, "shipped", "receivers", "whole_head", "all")
    assert view["evidence"]["reference"] == {"source": None, "edges": {}}
    common = [t for t in view["rows"] if t["status"] == "remains"]
    assert common and all(t["reference"]["rank"] for t in common)
    assert all(t["reference"]["witness"] is None for t in common)
    direct = [t for t in view["rows"] if t["direct"]]
    assert len(direct) == 1 and direct[0]["candidate"]["witness"]["distance"] == 0


def test_withheld_prior_path_is_separate_from_rank(api):
    row, pair = sample("arg_tokens")
    view = api.compare("arg_tokens", row, pair, "arguments", "receivers", "unchanged", "all")
    removed = [t for t in view["rows"] if t["status"] == "exits"]
    assert len(removed) == 12
    for test in removed:
        d = test["candidate"]
        assert d["rank"] is None and d["witness"] is None
        assert d["withheld"] == test["reference"]["witness"] == row["withheld"][test["test"]]
        assert d["decision"]["reason"] == row["receivers"][test["test"]]["reason"]


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "unknown",
        "missing",
        "label",
        "bad-id",
        "empty",
        "reversed",
        "target",
        "operation",
        "overrun",
        "source",
        "revision",
        "drift",
        "controls",
        "provenance",
    ],
)
def test_invalid_rows_cannot_be_exported(api, mutation):
    case, pair = sample("arg_bencode")
    order = case["orders"]["receivers"]
    w = case["receiver_witnesses"][SID]
    key = w["evidence_edges"][0]
    edge = case["receiver_edges"][key]
    if mutation == "duplicate":
        order.append(SID)
    elif mutation == "unknown":
        order.append("unknown.py::test_x")
    elif mutation == "missing":
        del case["receiver_witnesses"][SID]
    elif mutation == "label":
        case["labels"][SID] = "certain"
    elif mutation == "bad-id":
        w["evidence_edges"][0] = "f" * 64
        case["receiver_edges"][w["evidence_edges"][0]] = edge
    elif mutation == "empty":
        edge[3].clear()
    elif mutation == "reversed":
        edge[0], edge[2] = edge[2], edge[0]
    elif mutation == "target":
        case["changes"] = []
    elif mutation == "operation":
        case["receivers"][SID]["before"]["operation"][1] = 0
    elif mutation == "overrun":
        edge[3][0][1] = 199000
    elif mutation == "source":
        pair.head.files["extra.py"] = "pass"
    elif mutation == "revision":
        w["path_revision"] = "after"
    elif mutation == "drift":
        case["orders"]["arguments"].reverse()
    elif mutation == "controls":
        case["repository"] = "test\u202espoof"
    elif mutation == "provenance":
        case["revisions"]["base"] = case["revisions"]["head"]
    with pytest.raises(ValueError):
        api.compare("arg_bencode", case, pair, "arguments", "receivers", "unchanged", "all")


@pytest.mark.parametrize("index", [3, 4], ids=["base", "head"])
def test_each_terminal_site_must_match_the_changed_definition(api, index):
    case, pair = sample("arg_bencode")
    key = case["receiver_witnesses"][SID]["evidence_edges"][-1]
    sites = case["receiver_edges"][key][index]
    # Keep the first site valid and the second in bounds, but point it elsewhere.
    sites.append([*sites[0][:2], 1, 1])
    with pytest.raises(ValueError, match="target range"):
        api.compare("arg_bencode", case, pair, "arguments", "receivers", "unchanged", "all")


def test_sparse_scope_overlay_preserves_withheld_and_repaired_paths(api):
    cases = json.loads((ROOT / "datasets/receiver-dispatch-v1/first-result.json").read_bytes())[
        "cases"
    ]
    _, cache = api.historical("cachetools_locked", cases["cachetools_locked"], "scope")
    assert len(cache["withheld"]) == 3
    assert set(cache["witnesses"]) == set(cases["cachetools_locked"]["orders"]["scope"])
    sid = "tests/test_time.py::test_date_and_delta"
    _, prior = api.historical("humanize_private", cases["humanize_private"], "http")
    _, repaired = api.historical("humanize_private", cases["humanize_private"], "scope")
    assert prior["witnesses"][sid]["kind"] == "conservative"
    assert repaired["witnesses"][sid]["kind"] == "resolved"


@pytest.mark.parametrize("engine", ["shipped", "http"])
def test_scope_first_screen_has_explicit_additional_archives(api, engine):
    cid = "scope_case"
    case = json.loads((ROOT / "datasets/receiver-dispatch-v1/first-result.json").read_bytes())[
        "cases"
    ][cid]
    source, evidence = api.historical(cid, case, engine)
    assert source == "module-scope-v1"
    assert set(evidence["witnesses"]) == set(case["orders"][engine])
    for w in evidence["witnesses"].values():
        for edge in w["evidence_edges"]:
            assert len(evidence["edges"][edge]) == 5


def test_named_bilateral_sites_include_operation_maps(api):
    before = ["src/example.py", 10, 10]
    after = ["src/example.py", 11, 14]
    ops = api.operations(
        {
            "before": {"operations": {"assign": before}, "sites": [before]},
            "after": {"operations": {"normalize": after}, "sites": [after]},
        }
    )
    assert ops == {"base": {"assign": before}, "head": {"normalize": after}}


def test_current_production_receipt_uses_its_own_edges(api):
    c = dict(
        population="general",
        production={},
        production_edges={
            "abcd": {
                "source": "test_view.py::test_bound",
                "kind": "call",
                "target": "view.py::dispatch",
                "before": [],
                "after": [
                    {
                        "location": {"line": 5, "end_line": 6},
                        "target_location": {"line": 10, "end_line": 11},
                    }
                ],
            }
        },
    )
    source, data = api.historical("authored", c, "shipped")
    assert source == "semantic-flow-v1"
    assert data["edges"]["abcd"][-1] == [[5, 6, 10, 11]]
    del c["production_edges"]
    with pytest.raises(ValueError):
        api.historical("authored", c, "shipped")


def test_successor_arm_uses_its_own_additions_and_sites(api):
    # Exercise the overlay contract with an already archived receiver repair.
    row, pair = sample("arg_bencode")
    _, prior = api.historical("arg_bencode", row, "arguments")
    row["receiver_witnesses"] = prior["witnesses"]
    row["receiver_edges"] = prior["edges"]
    row["orders"]["receivers"] = row["orders"]["arguments"]
    row["orders"]["ranking"] = row["orders"]["receivers"]
    row["orders"]["receiver"] = row["orders"]["combined"]
    for sid in row["witnesses"].keys() - prior["witnesses"].keys():
        note = row["receivers"][sid]
        row["semantic"][sid] = dict(
            kind="receiver",
            action="add",
            reason=note["reason"],
            before={"sites": [note["before"]["operation"]]},
            after={"sites": [note["after"]["operation"]]},
        )
    row["receivers"] = {}
    view = api.compare("arg_bencode", row, pair, "ranking", "receiver", "unchanged", "all")
    result = next(r for r in view["rows"] if r["test"] == SID)
    assert result["status"] == "enters"
    assert result["reference"]["decision"] is None
    assert result["reference"]["witness"] is None
    assert result["candidate"]["witness"] == row["witnesses"][SID]
    assert result["candidate"]["decision"]["operations"]["head"] == {
        "site 1": ["torrentool/bencode.py", 164, 164]
    }


def test_cli_emits_only_one_projection_and_refuses_clobber(
    api, monkeypatch, tmp_path, capsysbinary
):
    from scripts import evaluate_semantic_flow, semantic_inputs

    case, pair = sample("arg_bencode")
    report = dict(version=1, review="draft", cases={"arg_bencode": case})
    monkeypatch.setattr(evaluate_semantic_flow, "load", lambda: report)
    monkeypatch.setattr(semantic_inputs, "snapshots", lambda cid: pair)
    for name, value in dict(
        CASE="arg_bencode",
        REFERENCE="receivers",
        CANDIDATE="receivers",
        BUDGET="3",
        POOL="unchanged",
        OUTPUT="-",
    ).items():
        monkeypatch.setenv(name, value)
    api.main([])
    raw = capsysbinary.readouterr().out
    assert json.loads(raw)["budget"] == "3"
    path = tmp_path / "review.json"
    api.main(["--output", str(path)])
    assert path.read_bytes() == raw
    with pytest.raises(SystemExit):
        api.main(["--budget", "all", "--output", str(path)])
    assert path.read_bytes() == raw
    for flag in ("--case", "--candidate", "--budget", "--pool"):
        with pytest.raises(SystemExit):
            api.main([flag, "bogus"])
    report["review"] = "final"
    with pytest.raises(SystemExit):
        api.main([])
    report.update(review="draft", version=2)
    with pytest.raises(SystemExit):
        api.main([])
    assert not capsysbinary.readouterr().out
