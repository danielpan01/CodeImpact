"""Source-level routing through a returned fixture callable, never an upstream run."""

import json
from collections import Counter
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "colorlog/tests/test_colorlog.py"
FIXTURE = "colorlog/tests/conftest.py"
PROVIDER = "colorlog/formatter.py"
EXPLICIT = TEST + "::TestLevelFormatter.test_level_formatter"
DEFAULT = TEST + "::test_colored_formatter"
TTY = TEST + "::test_ttycolorlog"


@pytest.fixture(scope="module")
def source():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import scope_safety, transfer_reference

        capture = ROOT / "datasets/module-scope-v1/screen/scope_color.json"
        pair = AnalysisRequest.model_validate(json.loads(capture.read_bytes())["inputs"])
        engine = scope_safety.Experiment()
        return pair, engine.analyze(pair, **transfer_reference.settings()[0])


@pytest.fixture
def decide(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import package_formatter

    return package_formatter.decide


def test_routes_are_bilateral_and_preserve_the_evidence(source, decide):
    pair, report = source
    original = report.model_dump()
    rows = decide(pair, report)
    assert report.model_dump() == original
    assert set(rows) == {r.symbol for r in report.recommendations if r.distance}
    assert len(report.recommendations) == 16
    assert all(not row["remove"] and row["reason"] for row in rows.values())
    for side, alias in (("before", 239), ("after", 251)):
        assert Counter(row[side]["mode"] for row in rows.values()) == {
            "default": 9,
            "explicit": 1,
            "alias": 2,
            "local": 1,
            "wrapper": 1,
        }
        level = rows[EXPLICIT][side]
        assert level["receiver"] == PROVIDER + "::LevelFormatter"
        assert level["selection"] == [FIXTURE, 68, 68]
        assert level["construction"] == [FIXTURE, 70, 70]
        assert level["attachment"] == [FIXTURE, 74, 74]
        assert level["registry"] == [FIXTURE, 76, 76]
        assert level["emit"] == [FIXTURE, 22, 22]
        assert level["callbacks"]["debug"] == [FIXTURE, 47, 47]
        assert level["callbacks"]["critical"] == [FIXTURE, 51, 51]
        assert level["autouse"] == [[FIXTURE, 31, 34]]
        assert level["dependencies"] == [[FIXTURE, 37, 40]]
        assert level["edited"]
        assert [PROVIDER, alias, alias] in rows[TTY][side]["bindings"]
        for sid, row in rows.items():
            if sid != EXPLICIT:
                assert row[side]["receiver"] == PROVIDER + "::ColoredFormatter"
                assert not row[side]["edited"]
    assert rows[EXPLICIT]["before"]["call"] == [TEST, 92, 101]
    assert rows[EXPLICIT]["after"]["call"] == [TEST, 93, 102]
    assert rows[EXPLICIT]["after"]["eager_default"] == [PROVIDER, 241, 241]
    assert "eager_default" not in rows[EXPLICIT]["before"]


@pytest.mark.parametrize(
    "path, old, new, sid",
    [
        (TEST, "create_and_test_logger()", "create_and_test_logger(**options)", DEFAULT),
        (TEST, "colorlog.LevelFormatter,", "choose(),", EXPLICIT),
        (TEST, "self, create_and_test_logger", "self, create_and_test_logger, colorlog", EXPLICIT),
        (FIXTURE, "return function", "return alternative", DEFAULT),
        (FIXTURE, "formatter_cls(*args, **kwargs)", "other(*args, **kwargs)", EXPLICIT),
        (FIXTURE, "stream.setLevel(logging.DEBUG)", "formatter = other()", DEFAULT),
        (FIXTURE, "log_function(message, *args)", "unexpected()", EXPLICIT),
        (PROVIDER, "TTYColoredFormatter = ColoredFormatter", "TTYColoredFormatter = pick()", TTY),
    ],
)
def test_incomplete_choice_keeps_the_known_side(source, decide, path, old, new, sid):
    source_pair, report = source
    pair = source_pair.model_copy(deep=True)
    assert old in pair.head.files[path]
    pair.head.files[path] = pair.head.files[path].replace(old, new)
    row = decide(pair, report)[sid]
    assert not row["remove"] and row["before"]["receiver"]
    assert row["after"]["mode"] == "unknown" and row["after"]["blocker"]


def test_alias_to_changed_class_and_order_independence(source, decide):
    initial, report = source
    pair = initial.model_copy(deep=True)
    pair.head.files[PROVIDER] = pair.head.files[PROVIDER].replace(
        "TTYColoredFormatter = ColoredFormatter", "TTYColoredFormatter = LevelFormatter"
    )
    rows = decide(pair, report)
    assert not rows[TTY]["before"]["edited"] and rows[TTY]["after"]["edited"]
    assert not rows[TTY]["remove"]
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(reversed(snapshot.files.items()))
    assert decide(pair, report) == rows


def test_renaming_package_and_receiver_keeps_structure(source, decide):
    initial, _ = source
    pair = initial.model_copy(deep=True)
    from scripts import scope_safety, transfer_reference

    for snapshot in (pair.base, pair.head):
        snapshot.files = {
            path.replace("colorlog", "palette"): text.replace("colorlog", "palette")
            .replace("LevelFormatter", "PerLevel")
            .replace("create_and_test_logger", "make_sink")
            .replace("formatter_class", "builder")
            for path, text in snapshot.files.items()
        }
    report = scope_safety.Experiment().analyze(pair, **transfer_reference.settings()[0])
    rows = decide(pair, report)
    renamed = EXPLICIT.replace("colorlog", "palette").replace("LevelFormatter", "PerLevel")
    assert rows[renamed]["before"]["receiver"] == "palette/formatter.py::PerLevel"
    assert rows[renamed]["after"]["edited"]


def test_budget_and_malformed_input_fail_closed(source, decide, monkeypatch):
    from scripts import package_formatter

    initial, report = source
    pair = initial.model_copy(deep=True)
    pair.head.files[PROVIDER] = "("
    row = decide(pair, report)[DEFAULT]
    assert row["before"]["mode"] == "default"
    assert row["after"]["mode"] == "unknown" and not row["remove"]
    monkeypatch.setattr(package_formatter, "MAX_FILES", 1)
    assert decide(initial, report) == {}
