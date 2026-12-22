"""Source-visible factory creation, subsequent calls and revision boundaries."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return tuple(
        import_module("scripts." + name)
        for name in (
            "returned_wrappers",
            "wrapper_controls",
            "formatter_exports",
            "formatter_validation",
        )
    )


def picks(report):
    return {r.symbol: r for r in report.recommendations}


@pytest.mark.parametrize(
    "case,expected",
    [
        ("miss", ["miss"]),
        ("named", ["miss"]),
        ("hit", ["miss", "hit"]),
        ("second_key", ["miss", "miss", "hit"]),
    ],
)
def test_later_invocation(study, case, expected):
    candidate, controls, _, _ = study
    q, _ = controls.examples()[case]
    engine = candidate.Experiment()
    report = engine.analyze(q)
    row = picks(report)[controls.TEST]
    assert row.evidence_path == [controls.TEST, controls.FACTORY] and row.path_revision == "both"
    proof = engine.proof[controls.TEST]
    for side, kind in (("before", "assignment"), ("after", "setdefault")):
        record = proof[side]
        assert record["operation"]["kind"] == kind
        events = record["receivers"][0]["events"]
        assert [e["outcome"] for e in events] == expected
        assert [e["call"][0] for e in events] == list(range(15, 15 + len(expected)))
        edge = next(e for e in report.edges if e.id == row.evidence_edges[0])
        assert [v.location.line for v in getattr(edge, side)] == [14] + [
            e["call"][0] for e in events if e["outcome"] == "miss"
        ]
    validate_report(q, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "case",
    (
        "setup skip changed_contents mutated_lock "
        "unlocked disabled created_only reassigned escaped opaque contents prefilled "
        "unsafe_lock input lock callback factory_decorator factory_rebound package_hook "
        "wildcard shadow other_key stdlib_shadow wrong_return wrong_cache base_only "
        "head_only no_invocation_head unrelated independent"
    ).split(),
)
def test_unproven_or_bypassed(study, case):
    candidate, controls, previous, _ = study
    q, _ = controls.examples()[case]
    engine = candidate.Experiment()
    old, new = previous.Experiment().analyze(q), engine.analyze(q)
    assert old.recommendations == new.recommendations and old.edges == new.edges
    assert not engine.proof
    if case == "independent":
        assert picks(new)[controls.TEST].evidence_path[-1] == "test_memo.py::companion"


def regression(source):
    _, _, q, labels, _ = next(source.fresh(source.settings()))
    return q, labels


def test_locked_receivers_and_bypasses(study):
    candidate, c, previous, source = study
    q, labels = regression(source)
    old = picks(previous.Experiment().analyze(q))
    engine = candidate.Experiment()
    report = engine.analyze(q)
    new = picks(report)
    assert list(new)[:2] == c.LOCKS
    assert len(new) == 22 and set(new) == set(old)
    assert all(new[k] == v for k, v in old.items() if k not in c.LOCKS)
    assert [list(old).index(s) + 1 for s in c.BYPASSES] == [17, 19]
    assert len([s for s in new if labels[s]["label"] == "affected"]) == 10
    for sid, misses in zip(c.LOCKS, [[135], [95, 97]], strict=True):
        rec = new[sid]
        assert rec.evidence_path == [sid, "cachetools/decorators.py::cached"]
        assert rec.score == 82 and rec.path_revision == "both"
        edge = next(e for e in report.edges if e.id == rec.evidence_edges[0])
        for side, write in (("before", 39), ("after", 40)):
            assert [e.location.line for e in getattr(edge, side)] == [
                130 if sid == c.LOCKS[0] else 91,
                *misses,
            ]
            record = engine.proof[sid][side]
            assert record["operation"]["site"] == [write, write]
            receivers = record["receivers"]
            if sid == c.LOCKS[0]:
                assert len(receivers) == 1 and receivers[0]["capacity"] == 0
                assert receivers[0]["events"][0]["stored"] is False
            else:
                assert {r["class"] for r in receivers} == {"CacheWrapperTest", "DictWrapperTest"}
                for r in receivers:
                    assert [(e["outcome"], e["entries"]) for e in r["events"]] == [
                        ("miss", 2),
                        ("miss", 4),
                        ("hit", 5),
                    ]
    validate_report(q, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "change", ["provider", "duplicate", "override", "ambiguous", "cache", "key", "hook", "rebound"]
)
def test_no_one_sided_proof(study, side, change):
    candidate, c, _, source = study
    pair, _ = regression(source)
    files = getattr(pair, side).files
    path, old, new = {
        "provider": ("tests/test_wrapper", "return dict()", "return choose()"),
        "duplicate": (
            "tests/test_wrapper",
            "return dict()",
            "return dict()\n    def cache(self, size): return {}",
        ),
        "override": (
            "tests/test_wrapper",
            "return dict()",
            "return dict()\n    def func(self, x): return other()",
        ),
        "ambiguous": (
            "tests/test_wrapper",
            "class DictWrapperTest(unittest.TestCase,",
            "class DictWrapperTest(Unknown, unittest.TestCase,",
        ),
        "cache": ("cachetools/cache", "self.__data = dict()", "self.__data = seed()"),
        "key": ("cachetools/keys", "return _HashedTuple(args)", "return constant()"),
        "hook": ("cachetools/__init__", "from .lfu", "record()\nfrom .lfu"),
        "rebound": ("cachetools/decorators", "return decorator", "return unknown"),
    }[change]
    assert old in files[path + ".py"]
    files[path + ".py"] = files[path + ".py"].replace(old, new)
    engine = candidate.Experiment()
    engine.analyze(pair)
    assert c.LOCKS[1] not in engine.proof


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("hop", ["package", "export", "lock", "key", "mapping"])
def test_missing_graph_evidence(study, side, hop):
    candidate, c, previous, source = study
    q, _ = regression(source)
    prior = previous.Experiment().analyze(q)
    suffix = {
        "package": "__init__.py::<module>",
        "export": "decorators.py::<module>",
        "lock": ".Lock",
        "key": "keys.py::<module>",
        "mapping": "cache.py::<module>",
    }[hop]
    origin = {
        "package": "tests/test_wrapper.py::<module>",
        "lock": c.LOCKS[1],
        "key": "cachetools/decorators.py::<module>",
    }.get(hop, "cachetools/__init__.py::<module>")
    edge = next(e for e in prior.edges if e.source == origin and e.target.endswith(suffix))
    getattr(edge, side).clear()
    assert c.LOCKS[1] not in candidate.bilateral(q, prior)


def test_shifted_locations_and_single_run(study, monkeypatch):
    from codeimpact import analyzer

    candidate, c, _, _ = study
    pair, _ = c.examples()["hit"]
    for path in (c.CLIENT, c.LIB):
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    original = analyzer.analyze
    calls = []

    def counted(*args, **kwargs):
        calls.append(True)
        return original(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", counted)
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    assert calls == [True]
    validate_report(pair, report, indexer=engine.build_index)
    rec = picks(report)[c.TEST]
    edge = next(e for e in report.edges if e.id == rec.evidence_edges[0])
    assert [v.location.line for v in edge.before] == [14, 15]
    assert [v.location.line for v in edge.after] == [16, 17]
    assert edge.before[0].target_location.line + 2 == edge.after[0].target_location.line
    edge.after[-1].location.line += 1
    with pytest.raises(ValueError):
        validate_report(pair, report, indexer=engine.build_index)
