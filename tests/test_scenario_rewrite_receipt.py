import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def writer():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import scenario_rewrite_receipt

        yield scenario_rewrite_receipt


@pytest.fixture
def report(writer):
    """A small report with one difference."""
    study = writer.study
    steps = {name: {"same": 3, "refused": 1} for name in study.FAMILIES}
    steps["rename_locals"]["differs"] = 1
    steps["break_lines"]["limit"] = 1
    steps |= {name: {"gone": 2} for name in (*study.BREAKERS, *study.LEAVERS)}
    steps |= {"read_changed_name": {"gone": 1}, "premise: another name": {"gone": 1}}
    steps |= {"final_call": {"reached": 1200}, "fixture_call": {"open": 4}}
    steps |= {"blocked_call": {"assumed": 2, "avoided": 5}}
    steps |= {"baseline": {"avoided": 7}, "another_order": {"same": 40}}
    finding = dict(case="park", step="rename_locals", kind="differs", grade="lost proof")
    return dict(
        mode="full",
        every=1,
        each=False,
        seed="11",
        families=list(study.FAMILIES),
        cases=len(study.SEEDS) + 30,
        reordered=3,
        evidence="e",
        code=study.digests(),
        changed=[],
        steps=steps,
        findings=[finding],
    )


def page(writer, kept):
    markers = "".join(f"<!-- table {n} -->\n<!-- end {n} -->\n" for n in writer.tables(kept))
    return writer.fill(markers, writer.tables(kept))


def test_everything_that_the_study_counts_is_described(writer):
    study = writer.study
    assert list(writer.FAMILIES) == list(study.FAMILIES)
    assert writer.MUTATIONS.keys() == {*study.BREAKERS, *study.LEAVERS, "read_changed_name"}
    assert writer.PROBES.keys() == {f.__name__ for f in study.PROBES}


def test_the_tables_follow_the_report(writer, report):
    kept = writer.receipt(report, b"raw")
    assert kept["changes"] == {"historical": 30, "authored": 15, "in another order": 3}
    assert kept["differences"] == {"rename_locals park": 1}
    text = page(writer, kept)
    assert "78 of 80 answers stay equal. 1 differ and 1 stopped at a limit." in text
    assert "13 of 13 proofs on historical changes and 1 of 1 on authored ones" in text
    assert "1,204 answers, 0 of them *avoided*" in text
    assert "7 answers, 0 of them *reached* without a named assumption" in text
    assert "| `rename_locals` | 1 | `park` | [local names](#proofs-that-stay-lost) |" in text
    assert writer.differences(kept, text) == []
    assert writer.differences(kept, text, kept) == []


def test_a_wrong_answer_is_visible_in_the_tables(writer, report):
    report["steps"]["fixture_call"]["survives"] = 1
    report["steps"]["blocked_call"]["survives"] = 2
    report["steps"]["hidden_call"]["survives"] = 3
    text = page(writer, writer.receipt(report, b"raw"))
    assert "1 of them *avoided*" in text and "2 of them *reached* without" in text
    assert "13 of 16 proofs on historical changes" in text


def test_a_stale_part_is_named(writer, report):
    kept = writer.receipt(report, b"raw")
    text = page(writer, kept)
    [stale] = writer.differences(kept, text.replace("78 of 80", "79 of 80"))
    assert stale == "REWRITES.md does not show the numbers of rewrites.json"
    [other] = writer.differences(kept, text, kept | {"evidence": "f"})
    assert other == "the report belongs to another run"
    assert writer.differences(kept, text, kept | {"not asked": {"reach checker": {}}}) == []
    kept["digests"]["producer"] = {}
    assert writer.differences(kept, text) == ["the producer changed since the run"]


@pytest.mark.parametrize(
    "change, reason",
    [
        ({"mode": "smoke"}, "not from a full run"),
        ({"every": 7}, "not from a full run"),
        ({"changed": ["operation_engine.py"]}, "code has changed"),
        ({"code": {}}, "code has changed"),
        ({"findings": [dict(case="park", step="add_comments", grade="lost proof")]}, "explain"),
        ({"findings": [dict(case="park", step="rename_locals", grade="wrong claim")]}, "explain"),
    ],
)
def test_only_an_explained_full_run_gives_a_receipt(writer, report, change, reason):
    with pytest.raises(SystemExit, match=reason):
        writer.receipt(report | change, b"raw")


def test_the_command_renews_and_compares(writer, report, monkeypatch, tmp_path, capsys):
    paths = {n: tmp_path / f"{n}.txt" for n in ("RECEIPT", "DOCUMENT")}
    for name, path in paths.items():
        monkeypatch.setattr(writer, name, path)
    monkeypatch.setattr(writer.study, "REPORT", tmp_path / "report.json")
    with pytest.raises(SystemExit, match="is missing"):
        writer.main(["--write"])
    names = writer.tables(writer.receipt(report, b"raw"))
    paths["DOCUMENT"].write_text("".join(f"<!-- table {n} -->\n<!-- end {n} -->\n" for n in names))
    (tmp_path / "report.json").write_text(json.dumps(report))
    assert writer.main(["--write"]) is False
    assert "agree with the report" in capsys.readouterr().out
    (tmp_path / "report.json").unlink()
    assert writer.main([]) is False
    paths["DOCUMENT"].write_text(paths["DOCUMENT"].read_text().replace("78 of 80", "80 of 80"))
    assert writer.main([]) is True


def test_the_saved_document_shows_the_saved_receipt(writer):
    kept, text = json.loads(writer.RECEIPT.read_text()), writer.DOCUMENT.read_text()
    assert writer.fill(text, writer.tables(kept)) == text
