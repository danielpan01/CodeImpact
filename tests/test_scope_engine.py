from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

SID = "test_view.py::test_read"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import scope_engine, transfer_reference

    return scope_engine, transfer_reference.settings()[0]


def pair():
    def files(n):
        return dict(
            files={
                "view.py": f"def work(): return {n}\n",
                "test_view.py": "from view import work\n"
                "def test_read(): assert callable(work)\n"
                "def test_enter(): work()\n",
            }
        )

    return AnalysisRequest(base=files(1), head=files(2))


def test_bilateral_selection_and_reconstruction(api):
    module, opts = api
    run = module.Experiment({})
    report = run.analyze(pair(), **opts)
    run.validate()
    assert SID in run.orders["http"] and SID not in run.orders["body"]
    assert run.orders["companion"] == run.orders["http"]
    assert run.orders["combined"] == ["test_view.py::test_enter"]
    assert any(n.id == SID for n in report.nodes)
    assert run.ledger[SID]["graph"]["before"]["edges"]
    run.ledger[SID]["proof"]["after"]["definition"][1] += 1
    with pytest.raises(ValueError, match="drift"):
        run.validate()


def test_different_revision_competing_edge_or_too_much_work(api, monkeypatch):
    module, opts = api
    run = module.Experiment({})
    run.analyze(pair(), **opts)
    report = run.parent.report.model_copy(deep=True)
    source = next(e for e in report.edges if e.kind == "call")
    source.source = SID
    rows = module.inspect(pair(), report)[0]
    assert not rows[SID]["remove"]
    source.before = []
    source.revision = "after"
    assert not module.inspect(pair(), report)[0][SID]["remove"]
    monkeypatch.setattr(module, "MAX_EDGES", 1)
    assert not module.inspect(pair(), run.parent.report)[0][SID]["remove"]


def test_prefix_repair_preserves_review_order(api):
    module, opts = api
    from scripts import impact_replay

    observed = []
    for (cid, _, request, _, meta), *_ in impact_replay.sources("history", opts):
        if cid not in {"humanize_private", "init_companions"}:
            continue
        run = module.Experiment(meta)
        report = run.analyze(request, **opts)
        run.validate()
        sid = "tests/test_time.py::test_date_and_delta"
        r = next(r for r in report.recommendations if r.symbol == sid)
        assert r.score == 83 and r.evidence_path == [sid, "src/humanize/time.py::_date_and_delta"]
        assert run.orders["http"] == run.orders["combined"]
        assert run.ledger[sid]["action"] == "repair"
        observed.append(cid)
    assert sorted(observed) == ["humanize_private", "init_companions"]


@pytest.fixture(scope="module")
def cache_pair():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts import impact_replay, transfer_reference

        return next(
            item[2]
            for item, *_ in impact_replay.sources("history", transfer_reference.settings()[0])
            if item[0] == "cachetools_locked"
        )


@pytest.mark.parametrize("mutation", ["eviction", "alias", "mask"])
def test_closure_cannot_exclude_an_alternate_key_or_eviction(api, cache_pair, mutation):
    module, opts = api
    request = cache_pair.model_copy(deep=True)
    sid = "tests/test_wrapper.py::DecoratorTestMixin.test_decorator"
    extra = (
        "\n    from .decorators import cached\n    import threading\n"
        "    cached({}, lock=threading.Lock())(lambda x: x)(0)\n"
    )
    for snap in (request.base, request.head):
        f = snap.files
        if mutation == "eviction":
            f["tests/test_wrapper.py"] = f["tests/test_wrapper.py"].replace(
                "self.cache(2)", "self.cache(1)"
            )
            f["cachetools/cache.py"] = f["cachetools/cache.py"].replace(
                "        return iter(self.__data)",
                extra.replace("\n    ", "\n        ") + "        return iter(self.__data)",
            )
        elif mutation == "alias":
            f["cachetools/decorators.py"] = f["cachetools/decorators.py"].replace(
                "from .keys import hashkey", "from .keys import realhash as hashkey"
            )
            f["cachetools/keys.py"] = (
                f["cachetools/keys.py"].replace("def hashkey(", "def realhash(")
                + "\ndef hashkey(*args):"
                + extra
                + "    return realhash(*args)\n"
            )
        else:
            f["cachetools/__init__.py"] += (
                "\nclass keys(object):\n    @staticmethod\n    def hashkey(*args):"
                + extra.replace("from .decorators import cached\n    ", "").replace(
                    "\n    ", "\n        "
                )
                + "        return args\n"
            )
    run = module.Experiment()
    run.analyze(request, **opts)
    assert not run.ledger[sid]["remove"]
