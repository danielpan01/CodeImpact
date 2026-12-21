from importlib import import_module
from pathlib import Path

import pytest

DIRECT, YEARS, SHORT = ["test_render.py::test_" + key for key in ("group", "years", "seconds")]
GROUP = "display/digits.py::group"
DURATION = "display/clock.py::duration"
TEST = "tests/test_i18n.py::"
FORMATTERS = [TEST + "test_intcomma", TEST + "test_naturaldelta"]


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return tuple(
        import_module("scripts." + name)
        for name in (
            "formatter_exports",
            "initialization_impact",
            "formatter_controls",
            "search_package_alias",
        )
    )


def picks(report):
    return {r.symbol: r for r in report.recommendations}


@pytest.mark.parametrize("name", ["public", "package_alias", "named_alias", "literal_return"])
def test_reached_export(study, name):
    candidate, previous, controls, search_package_alias = study
    pair, _ = controls.examples()[name]
    rec = picks(candidate.analyze(pair))[DIRECT]
    assert rec.evidence_path == [DIRECT, GROUP]
    assert rec.path_revision == "both" and rec.reason == "Resolved call path"


def test_forwarded_and_short(study):
    candidate, previous, controls, search_package_alias = study
    pair, _ = controls.examples()["intervals"]
    result = picks(candidate.analyze(pair))
    assert result[YEARS].evidence_path == [YEARS, DURATION, GROUP]
    assert result[SHORT] == picks(previous.analyze(pair))[SHORT]
    assert GROUP not in result[SHORT].evidence_path


@pytest.mark.parametrize(
    "name",
    [
        "input",
        "shadow",
        "local",
        "wildcard",
        "rebound",
        "ambiguous",
        "hook",
        "mutation",
        "missing_import",
        "shadow_stdlib",
        "sibling_effect",
        "only_before",
        "only_after",
        "late_binding",
    ],
)
def test_decline(study, name):
    candidate, previous, controls, search_package_alias = study
    pair, _ = controls.examples()[name]
    a, b = previous.analyze(pair), candidate.analyze(pair)
    assert a.edges == b.edges and a.recommendations == b.recommendations


def test_no_borrowing_from_old_years_branch(study):
    candidate, previous, controls, search_package_alias = study
    pair, _ = controls.examples()["branch_change"]
    a, b = previous.analyze(pair), candidate.analyze(pair)
    assert picks(a)[YEARS] == picks(b)[YEARS]
    assert picks(b)[DIRECT].evidence_path == [DIRECT, GROUP]


def test_independent_edit(study):
    candidate, previous, controls, search_package_alias = study
    pair, _ = controls.examples()["companion"]
    result = picks(candidate.analyze(pair))
    assert result[DIRECT].evidence_path == [DIRECT, GROUP]
    assert result[SHORT].evidence_path == [SHORT, DURATION]
    assert result[YEARS].evidence_path == [YEARS, DURATION, GROUP]


def test_full_change(study):
    candidate, previous, controls, search_package_alias = study
    pair, labels = search_package_alias.boundary(search_package_alias.settings())
    metadata = search_package_alias.budget.read(search_package_alias.DATA, "humanize_private.json")[
        "review_data"
    ]
    engine = candidate.Experiment(metadata)
    report = engine.analyze(pair)
    search_package_alias.budget.validate_report(pair, report, indexer=engine.build_index)
    ids = picks(report)
    leaf = "src/humanize/number.py::intcomma"
    wrapper = "src/humanize/time.py::naturaldelta"
    assert list(ids)[:3] == [*FORMATTERS, TEST + "test_i18n"]
    assert ids[FORMATTERS[0]].evidence_path == [FORMATTERS[0], leaf]
    assert ids[FORMATTERS[1]].evidence_path == [FORMATTERS[1], wrapper, leaf]
    assert ids[TEST + "test_i18n"].score == 40
    assert [ids[k].score for k in FORMATTERS] == [83, 73]
    pos = {k for k, v in labels.items() if v["label"] == "affected"}
    assert len(pos) == 12 and pos <= ids.keys()


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("edge_type", ["call", "import"])
def test_refuse_partial_witness(study, side, edge_type):
    candidate, previous, controls, _ = study
    pair, _ = controls.examples()["intervals"]
    prior = previous.analyze(pair)
    edge = next(
        e
        for e in prior.edges
        if e.kind == edge_type
        and e.source.startswith(controls.CLOCK)
        and e.target.startswith(controls.LIB)
    )
    getattr(edge, side).clear()
    assert set(candidate.bilateral(pair, prior, {})) == {DIRECT}


def test_single_analysis_and_source_validation(study, monkeypatch):
    from codeimpact import analyzer
    from codeimpact.evaluate import validate_report

    candidate, _, controls, _ = study
    pair, _ = controls.examples()["companion"]
    run = analyzer.analyze
    calls = []

    def count(*args, **kwargs):
        calls.append(1)
        return run(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", count)
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    assert len(calls) == 1
    validate_report(pair, report, indexer=engine.build_index)
    assert engine.proof[SHORT]["before"]["operation"]["expression"] == "return 'short'"
    assert engine.proof[SHORT]["after"]["operation"]["expression"] == "return 'brief'"
    assert engine.proof[YEARS]["after"]["argument"] == 1000


def test_single_side_generation_receipt_and_disabled_resolution(study):
    candidate, previous, _, source = study
    pair, _ = source.boundary(source.settings())
    metadata = source.budget.read(source.DATA, "humanize_private.json")["review_data"]
    report = previous.analyze(pair)
    for side in ("base", "head"):
        assert not candidate.bilateral(pair, report, {side: metadata[side]})
    assert not candidate.bilateral(pair, report, {})
    engine = candidate.Experiment(metadata)
    engine.analyze(pair, reexports=False)
    assert not engine.proof


@pytest.mark.parametrize(
    "change", ["short", "shadow", "separator", "eager", "plural", "opaque", "sibling"]
)
def test_actual_source_boundary(study, change):
    candidate, _, _, source = study
    pair, _ = source.boundary(source.settings())
    metadata = source.budget.read(source.DATA, "humanize_private.json")["review_data"]
    path, old, new, remaining = {
        "short": ("tests/test_i18n", "1234 * 365 * 24 * 60 * 60", "67", FORMATTERS[:1]),
        "shadow": ("src/humanize/number", "import math", "import math\nstr = int", []),
        "separator": ("src/humanize/i18n", "return sep", "return other()", []),
        "eager": ("src/humanize/number", "import math", "import math\nstart()", []),
        "plural": (
            "src/humanize/i18n",
            "return get_translation().ngettext",
            "return callback",
            FORMATTERS[:1],
        ),
        "opaque": ("tests/test_i18n", "import humanize", "import humanize\nsetup()", []),
        "sibling": (
            "src/humanize/time",
            "from .number import intcomma",
            "from .number import ordinal as intcomma",
            FORMATTERS[:1],
        ),
    }[change]
    for snap in (pair.base, pair.head):
        key = path + ".py"
        assert old in snap.files[key]
        snap.files[key] = snap.files[key].replace(old, new)
    engine = candidate.Experiment(metadata)
    engine.analyze(pair)
    assert sorted(engine.proof) == remaining


def test_existing_independent_call_wins(study):
    candidate, previous, controls, _ = study
    pair, _ = controls.examples()["other_call"]
    old = picks(previous.analyze(pair))[DIRECT]
    assert old.evidence_path == [DIRECT, "test_render.py::marker"]
    assert old == picks(candidate.analyze(pair))[DIRECT]
