"""Release controls. Build real predecessor paths from inert authored data."""

import json

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    check_prism,
    horizon_engine,
    prism_engine,
    prism_events,
    prism_guard,
    review_prism,
    semantic_inputs,
)


def authored():
    cli = "checks/test_lamp.py::Lantern.test_lamp"
    for name, sid, keep in (
        ("cached_path", "tests/test_work.py::test_case", True),
        ("companion", "tests/test_values.py::test_preview", True),
        ("metaclass", "test_apple.py::test_red", False),
        ("instance", cli, False),
        ("script_import", cli, False),
    ):

        def source(head, name=name):
            if name in ("instance", "script_import"):
                return review_prism.launcher(head, shadow=name == "script_import")
            return getattr(review_prism, name)(head)

        yield (
            name,
            sid,
            keep,
            AnalysisRequest(base={"files": source(False)}, head={"files": source(True)}),
        )


def evaluate(pair, sid, keep, *, cold):
    from scripts import meridian_engine as engine

    old, tests, atlas = review_prism.prior(pair, semantic_inputs.settings()[0])
    args = check_prism.authored_runner(pair)
    previous = horizon_engine.infer(pair, old, tests, atlas, **args)
    horizon_engine.verify(pair, old, tests, atlas, previous, **args)
    prior = prism_engine.infer(pair, old, tests, atlas, previous=previous, **args)
    prism_engine.verify(pair, old, tests, atlas, prior, previous=previous, **args)
    require((sid in prior["orders"]["combined"]) is not keep, "Missing predecessor contradiction")
    options = dict(**args, previous=previous, prism=prior, cold=cold)
    result = engine.infer(pair, old, tests, atlas, **options)
    engine.verify(pair, old, tests, atlas, result, **options)
    for key in ("source", "combined"):
        require((sid in result["orders"][key]) is keep, "Unsafe projection")
        if keep:
            require(result["categories"][key][sid] == old.evidence[sid], "Lost fallback")
    require(result["vetoes"][sid]["action"] == ("restore" if keep else "decline"), "Missing veto")
    return dict(
        test=sid,
        previous=not keep,
        selected=keep,
        reason=result["vetoes"][sid],
        prior_witness=old.witnesses.get(sid),
        review=result["safety"][sid],
        rejected=prior["decisions"].get(sid) or previous["decisions"][sid],
    )


def review():
    from scripts import meridian_engine as engine

    cases = {}
    earlier = {}
    for reverse in (False, True):
        for name, sid, keep, pair in authored():
            if reverse:
                for rev in (pair.base, pair.head):
                    rev.files = dict(reversed(rev.files.items()))
            entry = evaluate(pair, sid, keep, cold=reverse)
            require(cases.setdefault(name, entry) == entry, "File order affected a decision")
        for name, expected in (
            ("atlas", True),
            ("reproduce", True),
            ("observer", True),
            ("receipts", True),
            ("child", False),
            ("starred", True),
        ):
            sid, pair = check_prism.original("observer" if name == "receipts" else name)
            if reverse:
                for side in (pair.base, pair.head):
                    side.files = dict(reversed(side.files.items()))
            old, atlas = check_prism.control(pair, sid)
            args = check_prism.authored_runner(pair)
            if name == "receipts":
                args["revisions"] = {"base": None, "head": None}
            result = engine.infer(pair, old, (sid,), atlas, **args)
            engine.verify(pair, old, (sid,), atlas, result, **args)
            require((sid in result["orders"]["combined"]) is expected, "Inherited veto " + name)
            earlier[name] = expected
        files = check_prism.fromlist()
        if reverse:
            files = dict(reversed(files.items()))
        expected = "shop/calculate.py::<module>"
        require(
            prism_events.resolve(files, "test_sale.py").names["cost"] == expected, "From-list order"
        )
        prism_guard.check_import(files, "test_sale.py", "cost", expected)
        earlier["fromlist"] = expected
    return dict(controls=cases, inherited=earlier)


if __name__ == "__main__":
    print(json.dumps(review(), sort_keys=True))
