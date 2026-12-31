"""Exercise the measurement rules on authored samples. No official trial runs here."""

import json
import os
import subprocess
import sys
from contextlib import contextmanager
from copy import deepcopy
from itertools import count
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MIB = 2**20

BASE = {
    "shop/__init__.py": "",
    "shop/price.py": (
        "def rate(kind):\n    if kind == 'gift':\n        return 0\n"
        "    weight = 7\n    return weight\n"
    ),
    "tests/test_price.py": (
        "from shop.price import rate\n\n\n"
        "def test_gift():\n    assert rate('gift') == 0\n\n\n"
        "def test_book():\n    assert rate('book') >= 7\n"
    ),
}
HEAD = BASE | {"shop/price.py": BASE["shop/price.py"].replace("weight = 7", "weight = 8")}
BOOK, GIFT = "tests/test_price.py::test_book", "tests/test_price.py::test_gift"
RUNNER = {"pytest.ini": "[pytest]\ntestpaths = tests\n"}


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    monkeypatch.setenv("PYTHONHASHSEED", "11")
    from scripts import benchmark_operation

    return benchmark_operation


def outcome(arm, **changes):
    """What a worker reports besides its measurements."""
    if arm == "shipped":
        return dict(report="a" * 64)
    if arm == "meridian":
        return dict(parent={}, meridian="b" * 64)
    return (
        dict(
            meridian="b" * 64,
            inherited="c" * 64,
            proposed="c" * 64,
            accepted="c" * 64,
            claims={
                name: name[0] * 64 for name in ("additions", "cuts") if arm in (name, "combined")
            },
            verdicts={} if arm == "inherited" else dict(accepted=2),
            report_bytes=9_000,
            proof_bytes=3,
        )
        | changes
    )


def work(arm):
    row = dict(inherited=dict(parses=4, parsed_bytes=90))
    if arm != "inherited":
        row.update(
            operation=dict(parses=2, parsed_bytes=60, scripts=5, nodes=1_200),
            tried=7,
            proofs={"reach: confirmed": 2},
            outcomes=dict(reached=2, exhausted=5),
            reasons={"step limit": 5},
        )
    return row


def sample(bench, arm, pid, ns=1_000_000):
    row = dict(ns=ns, peak=90 * MIB, pid=pid)
    if arm != "shipped":
        row.update(verification_ns=400, signature_ns=50, end_to_end_ns=ns + 450)
        row.update(verified_peak=91 * MIB)
    if arm in bench.OWN:
        row.update(cpu_ns=ns)
    return row


def example(bench):
    """Complete, equal samples for every workload."""
    pids = count(100)
    cases = {}
    for cid in bench.LIMITS:
        rows = []
        for i, order in enumerate(bench.schedule()):
            results = {arm: outcome(arm) for arm in order}
            row = dict(
                load=[dict(time_ns=i + 1, load=[1.0, 2.5, 3.0])] * 2,
                stamps={a: bench.canonical_hash(r) for a, r in results.items()},
                samples={
                    arm: sample(bench, arm, next(pids)) | dict(position=position)
                    for position, arm in enumerate(order)
                },
            )
            if not i:
                row.update(results=results, work={arm: work(arm) for arm in bench.OWN})
            rows.append(row)
        cases[cid] = rows
    return cases


def samples(rows, arm):
    return [row["samples"][arm] for row in rows[1:]]


def slow(rows, arm, ns):
    for s in samples(rows, arm):
        s.update(ns=ns, end_to_end_ns=ns + 450)


# Protocol


def test_inherited_protocol_and_limits(bench):
    warmup, *timed = bench.schedule()
    assert warmup == bench.ARMS and len(timed) == 36
    assert timed[18:] == [row[::-1] for row in timed[:18]]
    for position in zip(*timed, strict=True):
        assert {position.count(arm) for arm in warmup} == {6}
    assert bench.LIMITS == dict(aioretry_policy=25, riprova_timeout=20, traitlets=10)
    assert bench.EXTRA_PEAK == 12 * MIB
    assert bench.REFERENCES + bench.NEW == bench.ARMS and bench.NEW[-1] == "combined"


@pytest.mark.parametrize("arm", ["shipped", "meridian", "inherited"])
def test_limits_are_exact_for_every_reference(bench, arm):
    cases = example(bench)
    for cid, limit in bench.LIMITS.items():
        slow(cases[cid], "combined", 10_000 * (100 + limit))
        samples(cases[cid], "combined")[4].update(peak=102 * MIB, verified_peak=102 * MIB)
    assert all(r["passed"] for r in bench.assess(cases, 15).values())
    late = deepcopy(cases)
    for cid in bench.LIMITS:
        # One nanosecond in one of the two middle samples is enough.
        for s in samples(late[cid], arm)[:19]:
            s["ns"] -= 1
    for r in bench.assess(late, 15).values():
        assert not r["passed"] and r["checks"][arm] == dict(time=False, memory=True)
        assert sum(c["time"] for c in r["checks"].values()) == 2
    for cid in bench.LIMITS:
        samples(cases[cid], "combined")[4].update(peak=102 * MIB + 1, verified_peak=103 * MIB)
    for r in bench.assess(cases, 15).values():
        assert not r["passed"] and r["checks"][arm] == dict(time=True, memory=False)


def test_first_samples_and_outliers_stay(bench):
    cases = example(bench)
    rows = cases["traitlets"]
    rows[0]["samples"]["combined"].update(ns=7_000_000, end_to_end_ns=8_000_000)
    samples(rows, "combined")[-1].update(ns=50_000_000, end_to_end_ns=60_000_000)
    r = bench.assess(cases, 15)["traitlets"]
    assert r["first_ns"]["combined"] == 7_000_000
    assert r["latency_ns"]["combined"]["maximum"] == 50_000_000
    assert r["latency_ns"]["combined"]["median"] == r["latency_ns"]["combined"]["p95"] == 1_000_000
    assert r["latency_ns"]["combined"]["variance"] > 0 and r["passed"]
    for s in samples(rows, "combined")[:3]:
        s.update(ns=50_000_000, end_to_end_ns=60_000_000)
    # With 36 samples the 95th percentile is the 35th.
    assert bench.assess(cases, 15)["traitlets"]["latency_ns"]["combined"]["p95"] == 50_000_000


@pytest.mark.parametrize("verdicts", [dict(unavailable=0), dict(accepted=1, undecided=1)])
def test_unverified_proofs_never_pass(bench, verdicts):
    cases = example(bench)
    first = cases["riprova_timeout"][0]
    first["results"]["combined"] = outcome("combined", verdicts=verdicts)
    stamp = bench.canonical_hash(first["results"]["combined"])
    for row in cases["riprova_timeout"]:
        row["stamps"]["combined"] = stamp
    results = bench.assess(cases, 15)
    r = results["riprova_timeout"]
    assert r["within_limits"] and not r["verified"] and not r["passed"]
    assert results["traitlets"]["passed"]


def test_a_crowded_host_is_shown(bench):
    cases = example(bench)
    cases["traitlets"][20]["load"][1] = dict(time_ns=9, load=[7.6, 4.0, 3.0])
    results = bench.assess(cases, 15)
    assert results["traitlets"]["load"] == dict(maximum=7.6, crowded=True)
    assert not results["riprova_timeout"]["load"]["crowded"]
    assert not bench.assess(cases, 16)["traitlets"]["load"]["crowded"]


def change(**values):
    def apply(rows):
        rows[5]["samples"]["additions"].update(values)

    return apply


def reuse(rows):
    rows[9]["samples"]["cuts"]["pid"] = rows[2]["samples"]["shipped"]["pid"]


def swap(rows):
    rows[3], rows[4] = rows[4], rows[3]


TAMPER = {
    "missing rotation": lambda rows: rows.pop(),
    "missing arm": lambda rows: rows[7]["samples"].pop("inherited"),
    "missing field": lambda rows: rows[7]["samples"]["cuts"].pop("cpu_ns"),
    "extra field": change(note="slow"),
    "swapped rotations": swap,
    "reused process": reuse,
    "wrong position": change(position=0),
    "boolean": change(ns=True),
    "float": change(ns=1e6),
    "zero": change(peak=0),
    "negative": change(verification_ns=-1),
    "impossible interval": change(end_to_end_ns=1_000_449),
    "impossible peak": change(verified_peak=1),
    "changed decision": lambda rows: rows[30]["stamps"].update(combined="e" * 64),
    "changed result": lambda rows: rows[0]["results"]["combined"].update(report_bytes=1),
    "missing work": lambda rows: rows[0]["work"].pop("additions"),
    "late result": lambda rows: rows[1].update(results=rows[0]["results"]),
    "no host": lambda rows: rows[8]["load"].pop(),
    "impossible load": lambda rows: rows[8].update(
        load=[dict(time_ns=1, load=[float("nan"), 1.0, 1.0])] * 2
    ),
}


@pytest.mark.parametrize("name", TAMPER)
def test_altered_samples_are_refused(bench, name):
    cases = example(bench)
    assert bench.assess(cases, 15)["aioretry_policy"]["passed"]
    TAMPER[name](cases["aioretry_policy"])
    with pytest.raises(ValueError):
        bench.assess(cases, 15)


def test_workloads_cannot_be_left_out(bench):
    cases = example(bench)
    del cases["traitlets"]
    with pytest.raises(ValueError, match="workload set"):
        bench.assess(cases, 15)


def test_earlier_decisions_are_repeated(bench):
    data = dict(request=dict(base=dict(files={}), head=dict(files={})))
    results = {arm: outcome(arm) for arm in bench.ARMS}
    wanted = dict(
        input_sha256=bench.canonical_hash(data["request"]),
        shipped=outcome("shipped"),
        meridian=outcome("meridian"),
        queue="c" * 64,
    )
    bench.compare(data, results, wanted)
    bench.compare(data, results, wanted | dict(queue=None))
    for arm in bench.OWN:
        for key in ("meridian", "inherited"):
            with pytest.raises(ValueError, match="Detached queue"):
                bench.compare(data, results | {arm: outcome(arm, **{key: "f" * 64})}, wanted)
    for arm in ("additions", "cuts"):
        with pytest.raises(ValueError, match="other tests of the arm"):
            bench.compare(data, results | {arm: outcome(arm, claims={arm: "f" * 64})}, wanted)
    for key in ("shipped", "meridian"):
        with pytest.raises(ValueError, match="Changed decisions"):
            bench.compare(data, results, wanted | {key: {}})
    for key, message in (("queue", "Detached queue"), ("input_sha256", "Changed workload")):
        with pytest.raises(ValueError, match=message):
            bench.compare(data, results, wanted | {key: "0" * 64})


def test_saved_references_are_authentic(bench):
    """The limits compare against the pinned receipts, the queues against the pinned study."""
    if not (ROOT / bench.STUDY).exists():
        pytest.skip("The milestone 94 report is not generated here")
    wanted = bench.expected()
    assert wanted.keys() == bench.LIMITS.keys()
    assert all(row["meridian"]["meridian"] for row in wanted.values())
    assert [cid for cid, row in wanted.items() if row["queue"] is None] == ["traitlets"]


# A complete phase with stand-in workers


def agree(base, head, record):
    return None


@pytest.fixture
def phase(bench, monkeypatch, tmp_path):
    pids = count(100)
    seen = []

    def worker(arm, data):
        seen.append((data["name"], arm, data["warmup"], os.environ.get("PYTHONPYCACHEPREFIX")))
        row = outcome(arm) | sample(bench, arm, next(pids))
        return row | (dict(work=work(arm)) if data["warmup"] and arm in bench.OWN else {})

    def workloads(names=tuple(bench.LIMITS)):
        for name in names:
            request = {side: dict(files={"a.py": f"# {name} {side}\n"}) for side in bench.SIDES}
            yield name, dict(request=request, opts={}, metadata=None, settings={}, name=name)

    wanted = {
        cid: dict(
            input_sha256=bench.canonical_hash(data["request"]),
            shipped=outcome("shipped"),
            meridian=outcome("meridian"),
            queue=None,
        )
        for cid, data in workloads()
    }
    # An authored root keeps edits of the working tree out of these phases.
    study = tmp_path / "study"
    (study / "scripts").mkdir(parents=True)
    (study / "scripts/benchmark_operation.py").write_text("from scripts import engine\n")
    (study / "scripts/engine.py").write_text("")
    (study / "pins.json").write_text("{}\n")
    monkeypatch.setattr(bench, "ROOT", study)
    monkeypatch.setattr(bench, "ROTATIONS", 1)
    monkeypatch.setattr(bench, "PINS", {"pins.json": "unused by the stand-in"})
    monkeypatch.setattr(bench, "worker", worker)
    monkeypatch.setattr(bench, "workloads", workloads)
    monkeypatch.setattr(bench, "expected", lambda: wanted)
    monkeypatch.setattr(bench, "checkers", lambda: dict(reach=agree, avoid=agree))
    monkeypatch.setattr(bench.os, "getloadavg", lambda: (1.0, 1.0, 1.0))
    return seen


def test_a_run_is_one_reserved_phase(bench, phase, tmp_path):
    folder = tmp_path / "trial"
    report = bench.run(folder)
    assert report["passed"] and report["first"] and report["attempt"] == 1
    assert {p.name for p in folder.iterdir()} == {
        "manifest.json",
        "attempt-1.json",
        "attempt-1.jsonl",
    }
    assert [row[:3] for row in phase if row[0] == "traitlets"] == [
        ("traitlets", arm, not i) for i, order in enumerate(bench.schedule()) for arm in order
    ]
    assert len({row[3] for row in phase}) == 1 and phase[0][3] is not None
    # Every process is in the journal, the validating ones included.
    lines = [json.loads(x) for x in (folder / "attempt-1.jsonl").read_bytes().splitlines()]
    assert sum(len(x["payload"]["samples"]) for x in lines) == len(phase) == 3 * 3 * 6
    assert lines[0]["case"] == "aioretry_policy/00"
    assert bench.verify(folder) == report
    text = bench.table(report)
    assert text.count("| pass |") == 9 and "FAIL" not in text
    with pytest.raises(ValueError, match="in use"):
        bench.run(folder)


def test_all_workers_share_one_private_bytecode_cache(bench, monkeypatch):
    """A module that every process compiles again would add memory to the candidate alone."""
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setenv("PYTHONPYCACHEPREFIX", "elsewhere")
    code = (
        "import sys, scripts.operation_contract as m; print(sys.dont_write_bytecode, m.__cached__)"
    )
    with bench.bytecode():
        folder = Path(os.environ["PYTHONPYCACHEPREFIX"])
        assert not list(folder.iterdir())
        shown = subprocess.check_output([sys.executable, "-c", code], cwd=ROOT, text=True)
        flag, cached = shown.split()
        assert flag == "False" and Path(cached).is_relative_to(folder) and Path(cached).exists()
    assert not folder.exists()
    assert os.environ["PYTHONDONTWRITEBYTECODE"] == "1"
    assert os.environ["PYTHONPYCACHEPREFIX"] == "elsewhere"


def test_a_smoke_run_shows_each_workload_and_claims_nothing(bench, phase, capsys, monkeypatch):
    report = bench.smoke(["traitlets"])
    assert report == dict(phase="smoke, not a measurement", cases=["traitlets"])
    (line,) = capsys.readouterr().out.splitlines()
    row = json.loads(line)["traitlets"]
    assert [set(r) for r in row["samples"]] == [set(bench.ARMS)] * 2 and "passed" not in row
    assert [r[1] for r in phase] == [*bench.ARMS, *bench.ARMS[::-1]]
    wanted = bench.expected()
    monkeypatch.setattr(bench, "expected", lambda: wanted | dict(traitlets=dict(input_sha256="0")))
    with pytest.raises(ValueError, match="Changed workload"):
        bench.smoke(["traitlets"])


def test_an_interrupted_run_keeps_its_samples(bench, phase, tmp_path, monkeypatch):
    from scripts import phase_manifest

    folder = tmp_path / "trial"
    whole = bench.worker

    def broken(arm, data):
        if len(phase) == 25:
            raise KeyboardInterrupt
        return whole(arm, data)

    monkeypatch.setattr(bench, "worker", broken)
    with pytest.raises(KeyboardInterrupt):
        bench.run(folder)
    state = phase_manifest.status(folder, bench.ROOT)
    assert (state["recorded"], state["total"], state["attempt"]) == (4, 9, 1)
    with pytest.raises(ValueError, match="Only 4 of 9"):
        bench.verify(folder)


def test_an_engine_edit_stops_the_run(bench, phase, tmp_path, monkeypatch):
    whole = bench.worker

    def edited(arm, data):
        if len(phase) == 25:
            (bench.ROOT / "scripts/engine.py").write_text("LIMIT = 1\n")
        return whole(arm, data)

    monkeypatch.setattr(bench, "worker", edited)
    with pytest.raises(ValueError, match="Changed module: scripts/engine.py"):
        bench.run(tmp_path / "trial")


def test_a_failed_limit_is_a_failed_run(bench, phase, tmp_path, monkeypatch):
    whole = bench.worker

    def heavy(arm, data):
        row = whole(arm, data)
        return row | dict(peak=200 * MIB, verified_peak=200 * MIB) if arm == "combined" else row

    monkeypatch.setattr(bench, "worker", heavy)
    report = bench.run(tmp_path / "trial")
    assert not report["passed"]
    assert bench.table(report).count("| FAIL |") == 9


def test_a_busy_host_does_not_spend_the_first_run(bench, phase, tmp_path, monkeypatch):
    monkeypatch.setattr(bench.os, "getloadavg", lambda: (40.0, 1.0, 1.0))
    with pytest.raises(ValueError, match="Busy host"):
        bench.run(tmp_path / "trial")
    assert not (tmp_path / "trial").exists() and not phase


def test_a_missing_checker_does_not_spend_the_first_run(bench, phase, tmp_path, monkeypatch):
    monkeypatch.setattr(bench, "checkers", lambda: None)
    with pytest.raises(ValueError, match="checker is missing"):
        bench.run(tmp_path / "trial")
    assert not (tmp_path / "trial").exists() and not phase


# Decisions on an authored change


@pytest.fixture
def captured(bench):
    """Equal runner settings, captured with the complete tree of each revision."""
    from codeimpact.real_evaluate import blob_hash

    def side(files):
        blobs = {path: text.encode() for path, text in (files | RUNNER).items()}
        tree = [
            dict(path=path, type="blob", mode="100644", sha=blob_hash(raw), size=len(raw))
            for path, raw in blobs.items()
        ]
        return dict(texts=RUNNER, tree=dict(truncated=False, tree=tree))

    return dict(base=side(BASE), head=side(HEAD))


@pytest.fixture
def authored(captured):
    from scripts import benchmark_scope

    return dict(
        request=dict(base=dict(files=BASE), head=dict(files=HEAD)),
        metadata=None,
        opts=benchmark_scope.settings()[0],
        settings=captured,
        warmup=True,
    )


@pytest.fixture
def given(captured):
    """Both tests are unchanged. The earlier methods found only the one that avoids the edit."""
    return dict(
        tests=[BOOK, GIFT],
        direct=[],
        parent=[GIFT],
        evidence={GIFT: "resolved"},
        protected=[],
        withdrawn=[],
        settings=captured,
    )


def test_each_arm_tries_only_its_own_tests(bench, given):
    """The gift returns before the edit. The book evaluates it."""
    seen = {}
    for arm in bench.NEW:
        claims = bench.propose((BASE, HEAD), given, arm)
        seen[arm] = {sid: c["record"]["claim"] for sid, c in claims.items()}
        seen[arm]["order"] = bench.settle(given, claims)["orders"][arm]
    assert seen == dict(
        additions={BOOK: "reach", "order": [GIFT, BOOK]},
        cuts={GIFT: "avoid", "order": []},
        combined={BOOK: "reach", GIFT: "avoid", "order": [BOOK]},
    )
    # Without captured runner settings the same proof may not withdraw anything.
    open_ = given | dict(settings=dict.fromkeys(bench.SIDES))
    claims = bench.propose((BASE, HEAD), open_, "combined")
    assert bench.settle(open_, claims)["orders"]["combined"] == [GIFT, BOOK]


def test_only_accepted_claims_change_the_order(bench, given, monkeypatch):
    from scripts import operation_arms

    claims = bench.propose((BASE, HEAD), given, "combined")
    replies = dict(reach=lambda *_: None, avoid=lambda *_: "disagrees: rows")
    sound, verdicts = bench.audit((BASE, HEAD), claims, replies)
    assert verdicts == dict(accepted=1, disagrees=1)
    assert bench.settle(given, sound)["orders"]["combined"] == [GIFT, BOOK]
    assert "refused" not in claims[GIFT]

    def missing():
        raise RuntimeError("A checker is missing")

    monkeypatch.setattr(operation_arms, "checkers", missing)
    sound, verdicts = bench.audit((BASE, HEAD), claims, bench.checkers())
    assert verdicts == dict(unavailable=2)
    assert bench.settle(given, sound)["orders"]["combined"] == [GIFT]
    assert bench.audit((BASE, HEAD), {}, None) == ({}, dict(unavailable=0))


def variants(settings):
    """Changes with the same file names. Each one differs from the first in a single respect."""
    price, tests = BASE["shop/price.py"], BASE["tests/test_price.py"]

    def change(price=price, tests=tests, more=None):
        base = BASE | {"shop/price.py": price, "tests/test_price.py": tests} | (more or {})
        return base, base | {"shop/price.py": price.replace("weight = 7", "weight = 8")}

    def backward(files):
        return dict(reversed(files.items()))

    question = "kind == 'gift'"
    adopting = "import abc\n\n\nclass Kinds(dict, metaclass=abc.ABCMeta):\n    pass\n\n\n"
    found = dict(
        plain=change(),
        reordered=tuple(map(backward, change())),
        bytes=change(price.replace("'gift'", "'card'")),
        moved=change("# Prices\n" + price),
        root=change(more={"tests/__init__.py": ""}),
        settings=change(),
        # The first two write to a class of the interpreter. The others ask it something.
        stores=change(
            tests=tests.replace("    assert", "    ValueError.__str__ = repr\n    assert")
        ),
        adopts=change(adopting + "Kinds.register(int)\n\n\n" + price),
        text=change(price.replace(question, "str(ValueError(kind)) == kind")),
        kind=change(price.replace(question, "not isinstance(kind, dict)")),
    )
    return {
        name: [*files, dict.fromkeys(settings) if name == "settings" else settings]
        for name, files in found.items()
    }


def test_no_change_meets_what_an_earlier_one_left_in_the_process(bench, given):
    """Any cache of the engine or of a checker that outlives a change has to be exact."""
    code = (
        "import json, sys\n"
        "from scripts import operation_arms as arms\n"
        "out = []\n"
        "for base, head, inputs in json.load(sys.stdin):\n"
        "    claims = arms.study(base, head, inputs)\n"
        "    out.append([claims, arms.settle(inputs, claims)])\n"
        "print(json.dumps(out))\n"
    )

    def process(changes):
        output = subprocess.check_output(
            [sys.executable, "-c", code],
            input=json.dumps([(*files, given | dict(settings=s)) for *files, s in changes]),
            text=True,
            cwd=ROOT,
            timeout=300,
        )
        return json.loads(output)

    changes = variants(given["settings"])
    alone = {name: process([change])[0] for name, change in changes.items()}
    claims = {name: found for name, (found, _) in alone.items()}
    assert claims["plain"][BOOK]["record"]["claim"] == "reach"
    for name in ("plain", "text", "kind"):
        assert claims[name][GIFT]["record"]["claim"] == "avoid"
    # A stale answer can only be seen where the right ones differ.
    assert all(claims[name] != claims["plain"] for name in ("bytes", "moved", "root"))
    assert claims["settings"] == claims["plain"] and alone["settings"] != alone["plain"]
    assert alone["reordered"] == alone["plain"]
    for names in (list(changes), list(changes)[::-1]):
        assert dict(zip(names, process([changes[n] for n in names]), strict=True)) == alone


def test_a_worker_reports_decisions_checks_and_work(bench, authored, monkeypatch):
    monkeypatch.setattr(bench, "checkers", lambda: dict(reach=agree, avoid=agree))
    rows = {arm: bench.trial(arm, authored) for arm in bench.OWN}
    assert len({r["inherited"] for r in rows.values()}) == 1
    # Both tests are inherited recommendations here, so there is nothing to add.
    assert rows["additions"]["accepted"] == rows["inherited"]["accepted"]
    assert rows["additions"]["work"]["tried"] == 0 and rows["additions"]["verdicts"] == {}
    for arm in ("cuts", "combined"):
        assert rows[arm]["accepted"] == rows[arm]["proposed"] == bench.canonical_hash([BOOK])
        assert rows[arm]["verdicts"] == dict(accepted=2)
        assert rows[arm]["work"]["proofs"] == {"reach: confirmed": 1, "avoid: closed": 1}
        assert rows[arm]["work"]["outcomes"] == dict(reached=1, avoided=1)
        assert 0 < rows[arm]["work"]["operation"]["parses"] <= 6
        assert rows[arm]["work"]["operation"]["scripts"] >= 2
        assert rows[arm]["report_bytes"] > rows["inherited"]["report_bytes"]
    assert rows["combined"]["claims"] == rows["additions"]["claims"] | rows["cuts"]["claims"]
    for arm, row in rows.items():
        assert row["work"]["inherited"]["parses"] > 0 and row["pid"] == os.getpid()
        assert set(bench.fields(arm)) < row.keys()


def test_protection_comes_from_every_earlier_method(bench):
    """Retain decisions, vetoes and earlier exclusions of any age keep a test, as in the study."""
    kept, cut = dict(action="retain"), dict(action="exclude")
    oldest = dict(decisions=dict(a=kept, b=cut), prior_exclusions=[("import", "c")])
    case = dict(
        direct=[],
        categories=dict(combined=dict(a="resolved")),
        decisions={},
        vetoes=["d"],
        reference=dict(decisions={}, reference=oldest),
    )
    row = bench.facts(case, "edcba", ["a", "d", "e"], {})
    assert row["tests"] == ["a", "b", "c", "d", "e"]
    assert row["protected"] == ["a", "c", "d"] == bench.policy_study.inherited(case)
    assert row["withdrawn"] == ["b", "c"]
    assert row["evidence"]["a"] == "resolved" and row["evidence"].keys() == {"a", "d", "e"}


# The inherited method imports these on first use, in its own workers as well.
LATE = {"codeimpact.mapping_protocols", "scripts.semantic_isolation_imports"}


def test_no_further_module_loads_while_the_clock_runs(authored):
    """An import inside the interval would be charged to every arm and hide the added cost."""
    code = (
        "import json, sys\n"
        "from scripts import benchmark_operation as bench\n"
        "marks, clock = [], bench.perf_counter_ns\n"
        "bench.perf_counter_ns = lambda: marks.append(set(sys.modules)) or clock()\n"
        "bench.trial('combined', json.load(sys.stdin))\n"
        "print(json.dumps(sorted(marks[1] - marks[0])))\n"
    )
    output = subprocess.check_output(
        [sys.executable, "-c", code],
        input=json.dumps(authored | dict(warmup=False)),
        text=True,
        cwd=ROOT,
        timeout=300,
    )
    assert set(json.loads(output)) <= LATE


def test_the_manifest_covers_what_a_worker_loads(authored):
    """Every repository file behind a real worker has to be pinned, nested imports included."""
    code = (
        "import json, sys\n"
        "from scripts import benchmark_operation, phase_manifest as phase\n"
        "files, _ = phase.closure(phase.ROOT, ['scripts.benchmark_operation'])\n"
        "benchmark_operation.trial('combined', json.load(sys.stdin))\n"
        "print(json.dumps([len(files), sorted(phase.loaded(phase.ROOT) - files.keys())]))\n"
    )
    output = subprocess.check_output(
        [sys.executable, "-c", code],
        input=json.dumps(authored),
        text=True,
        cwd=ROOT,
        timeout=300,
    )
    pinned, missing = json.loads(output)
    assert pinned > 100 and missing == []


# Profile


def test_nested_stages_are_exclusive(bench):
    ticks = iter([0, 10, 13, 20, 21, 30, 34])
    clock = bench.Clock(now=lambda: next(ticks))
    with clock.stage("search"):
        with clock.stage("parsing"):
            pass
        with pytest.raises(KeyError), clock.stage("parsing"):
            raise KeyError
    assert clock.spent == dict(search=3 + 1 + 4, parsing=7 + 9)
    assert clock.calls == dict(search=1, parsing=2) and not clock.open


def study(given):
    return dict(
        request=dict(base=dict(files=BASE), head=dict(files=HEAD)),
        labels={BOOK: "affected", GIFT: "unaffected"},
        given=given,
    )


def test_a_hook_that_no_longer_fits_the_engine_stops_the_profile(bench, given, monkeypatch):
    """`operation_arms` turns any error of the engine into an open obligation."""
    from scripts import operation_bypass

    whole = bench.staged

    @contextmanager
    def outdated(clock):
        with whole(clock) as repeats, monkeypatch.context() as patch:
            inner = operation_bypass.trace
            patch.setattr(operation_bypass, "trace", lambda world, path: inner(world, path))
            yield repeats

    monkeypatch.setattr(bench, "staged", outdated)
    with pytest.raises(ValueError, match="changed a decision"):
        bench.dissect(study(given))


def test_a_workload_without_labels_is_profiled_but_not_scored(bench, authored, monkeypatch):
    from scripts import evaluate_meridian

    wanted = dict(input_sha256=bench.canonical_hash(authored["request"]))
    monkeypatch.setattr(evaluate_meridian, "load", lambda: dict(cases={}))
    monkeypatch.setattr(bench, "pinned", lambda: {bench.STUDY: '{"cases": {}}'})
    monkeypatch.setattr(bench, "workloads", lambda: dict.fromkeys(bench.LIMITS, authored).items())
    monkeypatch.setattr(bench, "expected", lambda: dict.fromkeys(bench.LIMITS, wanted))
    monkeypatch.setattr(bench, "checkers", lambda: dict(reach=agree, avoid=agree))
    [(cid, data, _)] = bench.studied(["traitlets"])
    assert cid == "traitlets" and data["labels"] is None
    assert sorted(data["given"]["parent"]) == [BOOK, GIFT]
    row = bench.dissect(data)
    assert row["tried"] == row["records"] == 2 and "scoring" not in row["stages"]
    with pytest.raises(ValueError, match="Unknown cases"):
        next(bench.studied(["elsewhere"]))


def test_stages_cover_a_case_and_leave_no_hooks(bench, given, monkeypatch):
    import ast

    from scripts import operation_arms, operation_bypass, operation_engine, operation_harness

    owners = (operation_arms, operation_bypass, operation_harness)
    owners += (operation_engine.Run, operation_harness.Delivery)

    def state():
        return [ast.parse, *(dict(vars(owner)) for owner in owners)]

    before = state()
    monkeypatch.setattr(bench, "checkers", lambda: dict(reach=agree, avoid=agree))
    row = bench.dissect(study(given))
    assert state() == before
    assert row["records"] == row["tried"] == 2 and row["verdicts"] == dict(accepted=2)
    assert row["outcomes"] == dict(reached=1, avoided=1)
    assert {
        "loading",
        "parsing",
        "alignment",
        "ownership",
        "reach search",
        "avoidance search",
        "startup",
        "decisions",
        "records",
        "checking",
        "scoring",
        "serialization",
    } <= row["stages"].keys()
    repeats = row["repeats"]
    assert repeats["startup first"] and repeats["startup again"]
    assert repeats["startup first"] + repeats["startup again"] == repeats["scripts"]
    assert 0 < repeats["startup first nodes"] < repeats["nodes"]
