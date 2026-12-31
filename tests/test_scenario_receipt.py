"""The receipt, the page and the report of the scenario campaign say the same."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def modules(monkeypatch):
    """`scripts` is not installed, so the tests take it from the repository root."""
    global model, receipt, run
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import scenario_model as model
    from scripts import scenario_receipt as receipt
    from scripts import scenario_run as run


def kept():
    return json.loads(receipt.RECEIPT.read_text())


def line(family, claims=("confirmed",), said=("accepted",), wrong=(), forged="", **choice):
    """One saved scenario, as a campaign hands it over."""
    status = "claimed" if claims else "rejected"
    row = run.Row(
        status, claims, (), wrong, "", ({},) * len(claims), {} if not forged else {"a": 1}
    )
    outcome = "avoided" if claims == ("avoided",) else "confirmed"
    return family, choice, outcome, "key", row, run.Answers(tuple(said), forged)


def test_the_page_shows_the_receipt():
    page = receipt.DOCUMENT.read_text()
    assert receipt.fill(page, receipt.tables(kept())) == page
    assert all(len(row) <= 120 for row in page.splitlines() if not row.startswith("|"))


def test_the_receipt_adds_up():
    found = kept()
    lines, counts = found["families"].values(), found["counts"]
    for name, total in (
        ("generated", "generated"),
        ("distinct", "unique"),
        ("no claim", "rejected"),
    ):
        assert sum(row[name] for row in lines) == counts[total]
    assert set(found["families"]) == set(receipt.FAMILIES)
    assert sum(row["wrong"] for row in lines) == sum(
        row["refused"] + row.get("accepted", 0) for row in found["wrong claims"].values()
    )
    assert "other" not in found["wrong claims"] and not found["unmet coverage"]
    assert found["pairs"]["open"] == 0
    assert sum(found["pairs"]["excluded by dimensions"].values()) == found["pairs"]["excluded"]


def test_the_receipt_agrees_with_the_report_of_its_campaign():
    if not receipt.REPORT.exists():
        pytest.skip("reports/scenario_campaign.json is not in Git. Run make scenarios-full")
    report = json.loads(receipt.REPORT.read_text())
    if receipt.identity(report) != kept()["campaign"]:
        pytest.skip("the report on this machine belongs to another campaign")
    assert receipt.disagreements(kept(), report) == []


def test_a_changed_total_is_noticed():
    found = kept()
    report = {
        "counts": found["counts"],
        "limits": found["limits"],
        "pairs of the general grammar": {
            k: found["pairs"][k] for k in ("total", "excluded", "open")
        },
        "families": {
            name: {"generated": row["generated"], "unique": row["distinct"]}
            for name, row in found["families"].items()
        },
        "checkers": {
            "answers": {
                "reach": {"refused": sum(r["unverified"] for r in found["families"].values())}
            },
            "false avoidance records": {
                "answers": {"disagrees": found["false avoidance records"]["built"]},
                "accepted": [0] * found["false avoidance records"].get("accepted", 0),
            },
        },
        "violations": [
            {"checker": word}
            for row in found["wrong claims"].values()
            for word, key in (("accepted", "accepted"), ("disagrees: x", "refused"))
            for _ in range(row.get(key, 0))
        ],
    }
    assert receipt.disagreements(found, report) == []
    report["violations"] = [*report["violations"], {"checker": "accepted"}]
    report["counts"] = {**found["counts"], "unique": found["counts"]["unique"] + 1}
    told = receipt.disagreements(found, report)
    assert told == ["counts differ from the report", "wrong claims differ from the report"]


def test_wrong_claims_are_grouped_by_their_choice():
    avoided = ({"kind": "avoidance claimed, expected confirmed", "detail": ""},)
    entry = ({"kind": "the listed assumptions do not carry the claim", "detail": ""},)
    rows = [
        line("loop", ("avoided",), ("disagrees: x",), avoided, uses="run"),
        line("value", ("avoided",), ("undecided: x",), avoided, before="fact late field yes"),
        line("value", ("avoided",), ("accepted",), avoided, before="fact stored partial yes"),
        line(
            "value", ("avoided",), ("accepted",), avoided, before="loop two | fact shared field no"
        ),
        line("guard", ("confirmed",), ("accepted",), entry, asked="new method"),
        line("flow", ("avoided",), ("accepted",), avoided, before="plain"),
    ]
    found = receipt.tally(rows)["wrong claims"]
    assert found == {
        "event loop": {"avoidance": 1, "refused": 1},
        "always fails": {"avoidance": 1, "refused": 1},
        "release": {"avoidance": 1, "accepted": 1},
        "same object": {"avoidance": 1, "accepted": 1},
        "missing entry": {"assumption": 1, "accepted": 1},
        "other": {"avoidance": 1, "accepted": 1},
    }


def test_a_refused_right_claim_a_size_hint_and_a_false_record_are_counted():
    hint = {"use": "spread", "method": "__len__", "form": "body", "company": "needed"}
    rows = [
        line("implicit", said=("disagrees: a script ends without a changed operation",), **hint),
        line("implicit", said=("accepted",), **{**hint, "use": "length"}),
        line("flow", (), (), forged="disagrees: x", before="plain"),
        line("flow", (), (), forged="accepted", before="plain"),
    ]
    found = receipt.tally(rows)
    assert found["reach claims by a size hint"] == {"refused": 1}
    assert [(row["claim"], row["count"]) for row in found["right claims refused"]] == [("reach", 1)]
    assert found["false avoidance records"] == {"built": 2, "refused": 1, "accepted": 1}
    assert found["families"]["implicit"]["unverified"] == 1
    assert found["families"]["flow"]["no claim"] == 2


def test_every_repaired_form_exists_in_the_grammar():
    """A renamed value would silently count nothing."""
    grammar = {"marks": model.MARKS, "layout": model.LAYOUTS, "asked": model.ASKED}
    grammar |= {"use": model.USES, "method": model.METHODS, "access": model.ACCESS}
    grammar |= {"style": model.STYLES, "tool": model.PATCH_TOOLS}
    facts = {f"fact {name} {side}" for name in model.FACTS for side in ("yes", "no")}
    grammar["before"] = {*model.BEFORE, *facts}
    for entries in receipt.REPAIRED.values():
        for _, name, options in entries:
            assert options <= set(grammar[name])


def test_an_unfilled_page_says_so_and_a_broken_one_is_an_error():
    page = "text\n<!-- table wrong -->\nold\n<!-- end wrong -->\nmore\n"
    assert receipt.fill(page, None).splitlines()[3] == receipt.GAP
    assert receipt.fill(page, {"wrong": ["new"]}).splitlines()[1:6] == [
        "<!-- table wrong -->",
        "",
        "new",
        "",
        "<!-- end wrong -->",
    ]
    with pytest.raises(SystemExit, match="has no end"):
        receipt.fill(page.replace("end wrong", "end other"), {"wrong": []})
    with pytest.raises(SystemExit, match="Unknown table"):
        receipt.fill(page, {"families": []})


def test_only_a_complete_run_gets_a_receipt():
    for change in ({"mode": "smoke"}, {"stopped": "time limit"}, {"changed while running": True}):
        whole = {"mode": "full", "stopped": "", "changed while running": False}
        with pytest.raises(SystemExit):
            receipt.receipt({**whole, **change, "counts": {"not run": 0}})
