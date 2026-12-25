from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def api():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts import compare_scope as cli

        return cli, cli.load()


def test_backoff_kept_and_removed(api):
    cli, report = api
    options = dict(case="backoff_giveup", pool="unchanged", budget="all")
    row = cli.compare(report, **options)
    assert len(row["removed"]) == 13
    sid = "tests/test_backoff.py::test_on_predicate"
    decision = cli.explain(report, **options, test=sid)
    assert decision["decision"]["remove"]
    assert decision["decision"]["proof"]["before"]["test"][0] == "tests/test_backoff.py"
    assert decision["paths"]["before"] and decision["paths"]["after"]
    retained = cli.explain(
        report, **options, test="tests/test_backoff.py::test_on_predicate_max_time"
    )
    assert not retained["decision"]["remove"] and "class" in retained["decision"]["reason"]


def test_slice_membership(api):
    cli, report = api
    for name, count in (("companion", 0), ("combined", 3), ("body", 3)):
        row = cli.compare(report, case="cachetools_locked", candidate=name)
        assert len(row["removed"]) == count


@pytest.mark.parametrize(
    "bad",
    [
        dict(case="missing"),
        dict(case="backoff_giveup", candidate="missing"),
        dict(case="backoff_giveup", budget="0"),
        dict(case="backoff_giveup", pool="missing"),
    ],
)
def test_invalid_queries(api, bad):
    with pytest.raises(ValueError):
        api[0].compare(api[1], **bad)


def test_outside_budget_and_unknown_ids(api):
    cli, report = api
    case = "aiohttp_methods"
    unknown = cli.explain(report, case=case, test="tests/test_client.py::test_additional_params")
    assert unknown["decision"]["action"] == "unselected"
    with pytest.raises(ValueError):
        cli.explain(report, case=case, test="tests/test_bad.py::missing")


def test_pin_invalidation(api, monkeypatch):
    cli, _ = api
    monkeypatch.setattr(cli.evaluator, "FIRST", "0" * 64)
    with pytest.raises(ValueError):
        cli.load()


def test_shipped_exclusion_is_distinct_from_new_proof(api):
    cli, report = api
    sid = "tests/test_i18n.py::TestActivate.test_none_locale"
    detail = cli.explain(report, case="init_guard", test=sid, reference="shipped")
    assert detail["action"] == "inherited" and detail["shipped_path"]
    assert detail["original"] is None and not detail["decision"]["remove"]


def test_uncapped_membership_and_budget_displacement(api):
    cli, report = api
    row = cli.compare(report, case="backoff_giveup", budget="1", filter_="removed")
    assert len(row["rows"]) == len(row["removed"]) == 13
    assert row["removed_at_budget"] == row["displaced"] == []
    assert all(not any(r["selected"]) for r in row["rows"])
    assert not row["precision_win"] and row["uncapped_precision_win"]


def test_evidence_display_and_direct_scope(api, capsys):
    cli, report = api
    case = "backoff_giveup"
    detail = cli.explain(report, case=case, test="tests/test_backoff.py::test_on_predicate")
    cli.display_explanation(detail)
    text = capsys.readouterr().out
    assert "tests/test_backoff.py:263-292" in text and "tests/test_backoff.py:263-297" in text
    direct = cli.explain(report, case=case, test=report["cases"][case]["direct"][0])
    assert direct["requested_pool"] == "unchanged" and direct["pool"] == "whole_head"


def test_missing_diagnostic_does_not_hide_repair(api):
    cli, report = api
    row = report["cases"]["humanize_private"].copy()
    del row["repair_diagnostic"]
    detail = cli.explain(
        {"review": "draft", "cases": {"x": row}}, case="x", test=next(iter(row["repairs"]))
    )
    assert detail["repaired"]["kind"] == "resolved" and "diagnostic" not in detail


def test_pinned_matrix_and_protected_selection(api):
    cli, report = api
    import hashlib

    from scripts import scope_views

    data = scope_views.views(report, cli.evaluator.FIRST)
    assert hashlib.sha256(cli.evaluator.serialize(data)).hexdigest() == cli.evaluator.VIEWS
    assert len(data["cases"]) == 392
    for case, pools in data["cases"].items():
        row = report["cases"][case]
        for views in pools.values():
            for view in views.values():
                http = view["scores"]["http"]
                for name in scope_views.SLICES:
                    selected = view["scores"][name]
                    assert not view["comparisons"]["http-" + name]["affected_lost"]
                    for protected in ("uncertain_picks", "unclassified_picks"):
                        assert set(http[protected]) <= set(selected[protected])
                if row["population"] == "fresh":
                    assert all(score == http for score in view["scores"].values())
    assert report["decision"]["eligible"] is False


def test_additional_review_detects_membership_drift(api):
    cli, report = api
    from scripts import scope_views

    row = report["cases"]["backoff_giveup"]
    changed = row | dict(orders=row["orders"] | {"combined": row["orders"]["http"]})
    with pytest.raises(ValueError, match="Membership drift"):
        scope_views.check_exclusions({"sample": changed})
