"""Projection checks use the independent courier illustration. Source remains data."""

import json
from copy import deepcopy
from pathlib import Path

import pytest
from test_atlas_comparison import KNOWN, REMOVED, TEST, example

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def export(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import export_horizon_comparison

    return export_horizon_comparison


def inputs():
    cid, atlas, prior, pair, _, rationale = example()
    order = [s for s in prior["orders"]["combined"] if s != REMOVED]
    atlas["orders"]["combined"] = order
    atlas["reference"] = prior
    case = dict(
        reference=atlas,
        orders=dict(
            atlas=order,
            source=order,
            combined=atlas["orders"]["conditional"],
            ranking=atlas["orders"]["conditional"],
        ),
        diagnostics={TEST: "The declared fixture has no verified delivery."},
        decisions={},
    )
    return cid, case, pair, rationale


def test_complete_reference_and_uncapped_orders(export):
    cid, c, pair, why = inputs()
    value = export.project(cid, c, pair, "combined", why)
    assert value["atlas"]["candidate"] == "combined"
    assert value["order"] == c["orders"]["combined"]
    assert TEST in value["diagnostics"]
    envelope = export.envelope(value, "unchanged", "5")
    assert envelope["version"] == "horizon-comparison-v1"
    assert envelope["study"] == value
    assert len(envelope["checksum"]) == 64
    assert json.loads((ROOT / "web/tests/horizon-example.json").read_bytes()) == export.envelope(
        value, "whole_head", "all"
    )


@pytest.mark.parametrize(
    "fault",
    [
        "unobserved",
        "duplicate",
        "missing",
        "added",
        "wrong arm",
        "wrong source",
        "extra",
        "extra scenario",
        "wrong reference",
    ],
)
def test_cannot_borrow_a_prior_proof_or_invent_an_order(export, fault):
    cid, c, pair, why = inputs()
    order = c["orders"]["combined"] = list(c["orders"]["combined"])
    arm = "combined"
    if fault == "unobserved":
        c["diagnostics"]["stale::name"] = "unrelated"
    elif fault == "duplicate":
        order.append(order[0])
    elif fault == "missing":
        order.pop()
    elif fault == "added":
        order.append(REMOVED)
    elif fault == "wrong arm":
        arm = "invented"
    elif fault == "wrong source":
        pair.head.files["courier/rates.py"] += "# detached\n"
    elif fault == "extra":
        c["decisions"][KNOWN] = deepcopy(c["reference"]["decisions"][TEST])
    elif fault == "extra scenario":
        c["decisions"][TEST] = deepcopy(c["reference"]["decisions"][TEST])
        c["decisions"][TEST].update(kind="driver", assumptions=["forged"])
    else:
        c["orders"]["atlas"] = []
    with pytest.raises(ValueError):
        export.project(cid, c, pair, arm, why)


def test_packaged_counterexample_is_an_actual_replay(export):
    probe = json.loads((ROOT / "web/src/horizon-collision.json").read_bytes())
    assert probe == export.collision()
    assert probe["veto"] and probe["prior"]["accepted_exclusion"]
    assert probe["prior"]["prior"]["kind"] == "conservative"


def test_unresolved_sites_are_never_picks_or_borrowed_from_a_peer(export):
    cid, c, pair, why = inputs()
    c["coverage"] = "Check unresolved delivery."
    c["assistance"] = [dict(test=TEST, symbol=TEST, site=[1, 0, 1, 3], reason="Not promoted")]
    with pytest.raises(ValueError, match="assistance"):
        export.project(cid, c, pair, "combined", why)


def test_head_only_assistance_requires_an_explanation(export):
    _, c, pair, _ = inputs()
    c["orders"]["combined"] = []
    c["assistance"] = [
        dict(test=TEST, symbol=TEST, site=[1, 0, 1, 3], reason=c["diagnostics"][TEST])
    ]
    sites = export.atlas.Sites(export.atlas.Sites.prepare(c["reference"]["reference"], pair))
    with pytest.raises(ValueError, match="coverage"):
        export.assistance(sites, c, "combined")
    c["coverage"] = "No unchanged selection."
    (question,) = export.assistance(sites, c, "combined")
    assert question["symbol"] == TEST and question["phase"] == "prerequisite"


def test_horizon_index_rejects_mismatched_partial_inventory(export, tmp_path, monkeypatch):
    cid, c, pair, why = inputs()
    pins = tmp_path / "horizon-index.json"
    pins.write_text(json.dumps({cid: {"combined": "0" * 64}}))
    monkeypatch.setattr(export, "PINS", pins)
    study = export.project(cid, c, pair, "combined", why)
    monkeypatch.setattr(export, "projections", lambda *_: iter([(cid, "combined", study)]))
    with pytest.raises(ValueError, match="release"):
        export.stream({cid: c}, index=True)
    assert json.loads(pins.read_bytes()) == {cid: {"combined": "0" * 64}}


def test_different_fixture_driver_does_not_authenticate_the_new_engine(export):
    cid, c, pair, why = inputs()
    c["decisions"][TEST] = deepcopy(c["reference"]["decisions"].pop(TEST))
    c["decisions"][TEST].update(kind="driver", assumptions=["pytest-installed-v1"])
    with pytest.raises(ValueError):
        export.project(cid, c, pair, "combined", why)


def test_local_studies_are_pinned_and_attribute_both_revisions(export):
    from scripts import export_atlas_comparison as atlas

    web = ROOT / "web/src"
    licenses = json.loads((web / "horizon-licenses.json").read_bytes())
    pins = json.loads((web / "horizon-index.json").read_bytes())
    earlier = json.loads((web / "atlas-index.json").read_bytes())
    assert sorted(licenses) == sorted(export.EXAMPLES)
    for cid in export.EXAMPLES:
        capture = json.loads((ROOT / "datasets/atlas-v1/screen" / (cid + ".json")).read_bytes())
        assert all(
            capture["revisions"][side]["receipt"]["license"]["text"] == licenses[cid]
            for side in ("base", "head")
        )
        raw = json.loads((web / ("horizon-" + cid.split("_")[1] + ".json")).read_bytes())
        study = raw["study"]
        assert study["atlas"]["case"] == cid
        assert atlas.checksum(study["atlas"]) == earlier[cid]["combined"]
        assert atlas.checksum(study) == pins[cid]["combined"]
        assert raw == export.envelope(study, "unchanged", "all")


def test_empty_study_separates_head_questions_from_bilateral_proofs(export):
    assert "atlas_preprocess" in export.EXAMPLES
    raw = json.loads((ROOT / "web/src/horizon-preprocess.json").read_bytes())
    study = raw["study"]
    assert study["order"] == [] and study["proofs"] == {}
    assert len(study["questions"]) == 2
    for q in study["questions"]:
        assert q["phase"] == "prerequisite"
        assert study["diagnostics"][q["symbol"]] == q["detail"]
        assert list(study["definitions"][q["symbol"]]) == ["head"]
