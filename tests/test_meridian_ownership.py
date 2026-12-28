"""A plausible call or disjoint file spelling alone cannot justify a decision."""

from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


PROCESS = "checks/test_lamp.py::Lantern.test_lamp"
CASES = {
    "cached_path": ("tests/test_work.py::test_case", True),
    "companion": ("tests/test_values.py::test_preview", True),
    "metaclass": ("test_apple.py::test_red", False),
    "instance": (PROCESS, False),
    "script_import": (PROCESS, False),
}


def sample(kind, head, unsafe, rename=False):
    from scripts import review_prism

    if kind in {"script_import", "instance"}:
        f = review_prism.launcher(head, shadow=True)
        if not unsafe or kind == "instance":
            del f["shop/argparse.py"]
        if kind == "instance" and unsafe:
            f = review_prism.launcher(head, shadow=False)
    else:
        f = getattr(review_prism, kind)(head)
    if not unsafe:
        f = {
            p: s.replace("    p._str = ", "    diagnostic = ")
            .replace("test_sizes.index = 1", "raise ValueError()")
            .replace("__class__", "sprout")
            for p, s in f.items()
        }
    if rename:
        f = {
            p: s.replace("p._str =", "alias = p\n    alias._str =")
            .replace("test_sizes", "test_coupon")
            .replace("Plant", "Branch")
            .replace("light", "run_commands")
            for p, s in f.items()
        }
    return f


def check(pair):
    from scripts import check_prism, horizon_engine, prism_engine, review_prism, semantic_inputs
    from scripts import meridian_engine as successor

    old, tests, atlas = review_prism.prior(pair, semantic_inputs.settings()[0])
    args = check_prism.authored_runner(pair)
    h = horizon_engine.infer(pair, old, tests, atlas, **args)
    horizon_engine.verify(pair, old, tests, atlas, h, **args)
    p = prism_engine.infer(pair, old, tests, atlas, previous=h, **args)
    prism_engine.verify(pair, old, tests, atlas, p, previous=h, **args)
    inputs = pair, old, tests, atlas
    kwargs = dict(previous=h, prism=p, **args)
    result = successor.infer(*inputs, **kwargs)
    successor.verify(*inputs, result, **kwargs)
    return inputs, kwargs, p, result


@pytest.mark.parametrize("kind", CASES)
@pytest.mark.parametrize("reverse", [False, True])
def test_counterexample(kind, reverse):
    sid, keep = CASES[kind]

    def files(head):
        f = sample(kind, head, True)
        return {"files": dict(reversed(f.items())) if reverse else f}

    inputs, _, prism, result = check(AnalysisRequest(base=files(False), head=files(True)))
    assert (sid in prism["orders"]["combined"]) is not keep
    assert (sid in result["orders"]["combined"]) is keep
    assert (sid in result["orders"]["source"]) is keep
    if keep:
        assert result["categories"]["combined"][sid] == inputs[1].evidence[sid]
    assert result["vetoes"][sid]["action"] == ("restore" if keep else "decline")


@pytest.mark.parametrize("kind", CASES)
@pytest.mark.parametrize("bad", [(), (False,), (True,), (False, True)])
def test_nearby(kind, bad):
    sid, keep = CASES[kind]
    pair = AnalysisRequest(
        **{
            key: {"files": sample(kind, head, head in bad, True)}
            for key, head in (("base", False), ("head", True))
        }
    )
    inputs, kwargs, prism, result = check(pair)
    if not bad:
        assert (sid in prism["orders"]["combined"]) is not keep
        assert (sid in result["orders"]["combined"]) is not keep
    elif keep or sid not in inputs[1].order:
        assert (sid in result["orders"]["combined"]) is keep
    from scripts import meridian_engine as successor

    forged = deepcopy(result)
    forged["orders"]["combined"].append(sid)
    with pytest.raises(ValueError):
        successor.verify(*inputs, forged, **kwargs)


@pytest.mark.parametrize("head", [False, True])
@pytest.mark.parametrize(
    "replacement",
    [
        "p._str = unknown",
        "alias = p\n    del alias._str",
        "setattr(p, field, unknown)",
        "vars(p)[name] = value",
        "alias = p\n    alias.written = 1",
    ],
)
def test_file_invalidation(head, replacement):
    from scripts import meridian_ownership as own
    from scripts import meridian_recheck as check_source

    source = sample("cached_path", head, True)
    p = "src/books/io.py"
    source[p] = source[p].replace(
        "p._str = str(Path(__file__).parent / ('io.' + 'py'))", replacement
    )
    for scan in (own.inspect, check_source.inspect):
        finding = scan(source, "tests/test_work.py::test_case", "bypass", "src/books/io.py", ())
        assert finding["blocked"]


@pytest.mark.parametrize(
    "setup",
    [
        "def __init__(self): self.submit = 9",
        "def setUp(self): self.submit = 2",
        "def __getattribute__(self, name): return None",
        "@property\n    def submit(self): return None",
    ],
)
def test_receiver_writes(setup):
    from scripts import meridian_ownership as own
    from scripts import meridian_recheck as check_source

    src = {
        "job.py": f"class Job:\n    {setup}\n    def submit(self): return 3\n"
        "    def go(self): return self.submit()\n"
    }
    for scan in (own.inspect, check_source.inspect):
        assert scan(src, "job.py::Job.go", "prefix", "job.py", ())["blocked"]


@pytest.mark.parametrize("alter", ["order", "site", "owner", "identity", "missing", "forged"])
def test_independent_check_rejects_corrupted_claim(alter):
    from scripts import meridian_verify, prism_engine

    pair = AnalysisRequest(
        **{
            key: {"files": sample("instance", head, True)}
            for key, head in (("base", False), ("head", True))
        }
    )
    inputs, kwargs, prism, result = check(pair)
    sid = PROCESS
    forged = deepcopy(result)
    row = forged["safety"][sid]["base"]
    if alter == "identity":
        forged["identities"]["head"] = forged["identities"]["base"]
    elif alter == "missing":
        del forged["safety"][sid]
    elif alter == "forged":
        forged["vetoes"].clear()
    elif alter == "order":
        row["events"].reverse()
    elif alter == "site":
        row["events"][0]["site"][0] += 1
    else:
        row["events"][0]["path"] = "unrelated.py"
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(prism_engine, "infer", None)
        with pytest.raises(ValueError):
            meridian_verify.examine(
                *inputs, prism, forged, **{k: v for k, v in kwargs.items() if k != "prism"}
            )


def test_unrelated_lookup_and_deferred_reader():
    from scripts import meridian_ownership, meridian_recheck

    for module in (meridian_ownership, meridian_recheck):

        def scan(src, kind, module=module):
            return module.inspect(
                {"t.py": src},
                "t.py::test",
                "prefix" if kind == "dispatch" else kind,
                "t.py",
                {"other"},
            )

        assert not scan("class Sample:\n def __init__(self): super().__init__()", "dispatch")[
            "blocked"
        ]
        assert scan("class Sample:\n def __class__(self): pass\nSample.__class__()", "dispatch")[
            "blocked"
        ]
        assert not scan("def test(): return hasattr(obj,'field')", "closed-call")["blocked"]
        for key in ("expr", "'other'"):
            assert scan(f"def test(): return hasattr(obj,{key})", "closed-call")["blocked"]
        steps = [dict(phase="binding", symbol="side.py::a", site=[1, 0, 1, 13])]
        for reader in (False, True):
            source = {
                "t.py": "from pkg import a",
                "side.py": "def a(): return open(p)" if reader else "def a(): pass",
                "out.py": "def unrelated():\n p._str = 'x'\n return open(p)",
            }
            proof = module.inspect(source, "t.py::test", "isolation", "out.py", (), steps)
            assert any(e["role"] == "reader" for e in proof["events"]) is reader


@pytest.mark.parametrize(
    "source",
    [
        "class Model:\n def send(self): pass\nobj=Model()\nsetattr(obj, field, 42)\nobj.send()",
        "class Model:\n def send(self): pass\nobj=Model()\nobj.__dict__['send']=other\nobj.send()",
    ],
)
def test_unlocated_attribute_interference(source):
    from scripts import meridian_ownership, meridian_recheck

    for m in (meridian_ownership, meridian_recheck):
        assert m.inspect({"a.py": source}, "a.py::test", "prefix", "a.py", ())["blocked"]


def test_written_owner_can_be_in_a_different_scope():
    from scripts import meridian_ownership, meridian_recheck

    files = {
        "work.py": "class Letter:\n def send(self): pass\n",
        "t.py": "from work import Letter\na=Letter()\nb=a\nb.send=other\na.send()",
    }
    for m in (meridian_ownership, meridian_recheck):
        assert m.inspect(files, "t.py::test", "prefix", "work.py", ())["blocked"]


def test_spelling_self_does_not_prove_path_disjointness():
    from scripts import meridian_ownership, meridian_recheck

    for m in (meridian_ownership, meridian_recheck):
        assert m.inspect(
            {"job.py": "self=Path(src)\nself.cache=other\nopen(self)"},
            "job.py::test",
            "bypass",
            "job.py",
            (),
        )["blocked"]


def test_long_alias_chain_and_bad_preparation():
    from scripts import meridian_ownership as a
    from scripts import meridian_recheck as b

    raw = "\n".join(
        [f"item{i + 1}=item{i}" for i in reversed(range(24))]
        + ["item0=Path(src)", "item24._str='new'", "open(item24)"]
    )
    cfg = {"job.py": raw}
    args = (cfg, "job.py::test", "bypass", "job.py", ())
    assert a.inspect(*args) == b.inspect(*args)
    assert a.inspect(*args, prepared=a.Inventory({"job.py": "pass"}))["blocked"]


def test_checker_reconstructs_blocker_separately(monkeypatch):
    from scripts import meridian_contract, meridian_recheck

    monkeypatch.setattr(meridian_contract, "record", lambda _: {"blocked": None})
    assert (
        meridian_recheck.inspect(
            {"job.py": "p._str='new'\nopen(p)"}, "job.py::test", "bypass", "job.py", ()
        )["blocked"]
        == "path mutation"
    )


@pytest.mark.parametrize("conflict", ["", "method", "manual", "alias", "base", "replace", "meta"])
def test_fresh_constructor_writes_have_a_specific_owner(conflict):
    from scripts import meridian_ownership, meridian_recheck

    files = {
        "jobs.py": "class Task:\n def run(self): return 1\n",
        "t.py": "from jobs import Task\n"
        + ("class Box(Task):" if conflict == "base" else "class Box:")
        + "\n def __init__(this,run):\n  this.run=run\n"
        + (" def run(this): pass\n" if conflict == "method" else "")
        + "a=Task()\n"
        + {
            "manual": "Box.__init__(a,None)\n",
            "alias": "b=a\nb.run=other\n",
            "replace": "class Both(Box,Task): pass\n",
            "meta": "rename=Box.__init__\n",
        }.get(conflict, "")
        + "a.run()\n",
    }
    for m in (meridian_ownership, meridian_recheck):
        result = m.inspect(files, "t.py::test", "prefix", "jobs.py", ())
        assert bool(result["blocked"]) == bool(conflict)


@pytest.mark.parametrize("field", ["data", "_str"])
def test_a_plain_holder_is_not_the_held_path(field):
    from scripts import meridian_ownership, meridian_recheck

    files = {"main.py": f"class Box:\n def __init__(owner,value):\n  owner.{field}=value\nopen(p)"}
    for m in (meridian_ownership, meridian_recheck):
        result = m.inspect(files, "main.py::test", "bypass", "main.py", ())
        assert bool(result["blocked"]) == (field == "_str")


@pytest.mark.parametrize(
    "header,after",
    [
        ("instance, /, receiver, callback", "Box(task, other)"),
        ("receiver, callback", 'getattr(Box, "__init__")(task,other)'),
    ],
)
def test_ctor_parameter_and_reflection_can_redirect_writes(header, after):
    from scripts import meridian_ownership, meridian_recheck

    files = {
        "t.py": f"class Task:\n def run(self): pass\nclass Box:\n"
        f" def __init__({header}):\n  receiver.run=callback\ntask=Task()\n{after}\ntask.run()"
    }
    for m in (meridian_ownership, meridian_recheck):
        assert m.inspect(files, "t.py::test", "prefix", "t.py", ())["blocked"]
