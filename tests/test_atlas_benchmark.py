"""Exercise measurement integrity without running an official resource trial."""

import json
from copy import deepcopy
from itertools import count
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import benchmark_atlas

    return benchmark_atlas


def example(b):
    historical = json.loads((ROOT / "datasets/safe-runner-v1/resources.json").read_bytes())
    pids = count(1000)

    def sample(arm, i, rotation):
        s = dict(ns=1_000_000, peak=4096, pid=next(pids), rotation=i, position=rotation.index(arm))
        if arm == "combined":
            s.update(
                verification_ns=40_000,
                end_to_end_ns=2_000_000,
                verified_peak=10240,
                signature_ns=20_000,
            )
        return s

    cases = {}
    for key, old in historical["cases"].items():
        hashes = old["hashes"].copy()
        hashes["safe_runner"] = hashes.pop("combined")
        hashes["combined"] = dict(parent=hashes["safe_runner"], atlas="2" * 64)
        series = {
            arm: [sample(arm, i, rotation) for i, rotation in enumerate(b.schedule())]
            for arm in b.ARMS
        }
        cases[key] = dict(
            warmup={a: records.pop(0) for a, records in series.items()},
            samples=series,
            hashes=hashes,
            input_sha256=old["input_sha256"],
            host_load=[dict(time_ns=i + 1, load=[1.0, 2.2, 2.5]) for i in range(32)],
        )
    return cases


def test_balanced_rotations(bench):
    warm, *timed = bench.schedule()
    assert warm == bench.ARMS and len(warm) == 15 and warm[-2:] == ("safe_runner", "combined")
    assert len(timed) == 30 and timed[15:] == [r[::-1] for r in timed[:15]]
    for arm in warm:
        assert sorted(r.index(arm) for r in timed) == sorted([*range(15)] * 2)


def test_equal_thresholds_and_unrounded_failures(bench):
    cases = example(bench)
    for key, limit in bench.LIMITS.items():
        for sample in cases[key]["samples"]["combined"]:
            sample.update(ns=10_000 * (100 + limit), peak=4096 + 12 * 2**20)
            sample["verified_peak"] = sample["peak"] + 1
    assert all(r["passed"] for r in bench.assess(cases).values())
    for case in cases.values():
        for sample in case["samples"]["safe_runner"]:
            sample["ns"] -= 1
        case["samples"]["lifecycle"][0]["peak"] -= 1
        case["samples"]["combined"][0]["peak"] += 1
    checks = bench.assess(cases)
    for case in checks.values():
        assert not case["passed"] and not case["checks"]["safe_runner"]["time"]
        assert case["checks"]["semantic"]["time"] and not case["checks"]["shipped"]["memory"]


def test_percentiles_use_timed_sorted_observations(bench):
    cases = example(bench)
    for case in cases.values():
        for i, r in enumerate(reversed(case["samples"]["combined"]), 1):
            r["ns"] = 1000 * i
        case["warmup"]["combined"]["ns"] = 1_900_000
    for row in bench.assess(cases).values():
        assert row["median_ns"]["combined"] == 15500
        assert row["p90_ns"]["combined"] == 27000
        assert row["p95_ns"]["combined"] == 29000
        assert row["maximum_ns"]["combined"] == 30000
        assert row["variance_ns2"]["combined"] > 0
        assert row["atlas"]["verification_ns"]["median"] == 40000
        assert row["atlas"]["end_to_end_ns"]["median"] == 2000000


@pytest.mark.parametrize(
    "fault",
    [
        "pid",
        "position",
        "missing",
        "negative",
        "float",
        "order",
        "bad-rss",
        "bool",
        "host",
        "duplicate",
    ],
)
def test_bad_samples_rejected(bench, fault):
    cases = example(bench)
    case = next(iter(cases.values()))
    row = case["samples"]["combined"][0]
    if fault == "pid":
        row["pid"] = case["warmup"]["shipped"]["pid"]
    if fault == "position":
        row["position"] = 0
    if fault == "missing":
        case["samples"]["shipped"].pop()
    if fault == "negative":
        row["verification_ns"] = -1
    if fault == "float":
        row["ns"] = 1.0
    if fault == "order":
        row["end_to_end_ns"] = row["ns"]
    if fault == "bad-rss":
        row["verified_peak"] = row["peak"] - 1
    if fault == "bool":
        row["rotation"] = True
    if fault == "host":
        case["host_load"].pop()
    if fault == "duplicate":
        case["samples"]["combined"][1] = row
    with pytest.raises(ValueError):
        bench.assess(cases)


@pytest.mark.parametrize(
    "fault", ["arm", "source", "reference", "parent", "seed", "result", "component"]
)
def test_frozen_reference_identity(bench, fault):
    cases = example(bench)
    raw = dict(
        seed=11,
        python="3.12.0",
        system="example",
        cpu_count=4,
        wall_ns=90,
        arms=list(bench.ARMS),
        cases=cases,
        results=bench.assess(cases),
    )
    assert bench.verify(raw) == raw["results"]
    case = next(iter(cases.values()))
    if fault == "arm":
        raw["arms"].reverse()
    if fault == "source":
        case["input_sha256"] = "f" * 64
    if fault == "parent":
        case["hashes"]["combined"]["parent"] = {}
    if fault == "reference":
        case["hashes"]["safe_runner"] = {}
    if fault == "seed":
        raw["seed"] = 73
    if fault == "result":
        next(iter(raw["results"].values()))["passed"] = False
    if fault == "component":
        del case["hashes"]["combined"]["atlas"]
    with pytest.raises(ValueError):
        bench.verify(raw)


def test_exclusive_path_before_any_measurement(bench, tmp_path, monkeypatch):
    out = tmp_path / "test.json"
    out.write_text("first")
    monkeypatch.setenv("PYTHONHASHSEED", "11")
    monkeypatch.setattr(bench.sys, "version_info", (3, 12, 0))
    monkeypatch.setattr(bench, "measure", lambda: pytest.fail("started a repeat trial"))
    with pytest.raises(FileExistsError):
        bench.record(out)
    assert out.read_text() == "first"


def test_wrong_seed_cannot_reserve_trial(bench, tmp_path, monkeypatch):
    out = tmp_path / "not-an-official-run.json"
    monkeypatch.setenv("PYTHONHASHSEED", "73")
    with pytest.raises(ValueError, match="seed 11"):
        bench.record(out)
    assert not out.exists()


def test_request_only_trial_and_signature(bench):
    request = {
        "base": {
            "files": {
                "a.py": "def f(): return 2\n",
                "test_a.py": "from a import f\ndef test_a(): f()\n",
            }
        },
        "head": {
            "files": {
                "a.py": "def f(): return 3\n",
                "test_a.py": "from a import f\ndef test_a(): f()\n",
            }
        },
    }
    data = dict(request=request, metadata=None, opts={}, warmup=True, arm="combined")
    out = bench.trial(deepcopy(data))
    cold = bench.trial(data | dict(warmup=False))
    assert out["atlas"] == cold["atlas"] and out["parent"] == cold["parent"]
    assert out["end_to_end_ns"] > out["ns"] > 0 and out["verification_ns"] > 0
    assert out["verified_peak"] >= out["peak"]
    ref = bench.trial(data | dict(arm="safe_runner"))
    assert out["parent"] == {k: v for k, v in ref.items() if k not in {"ns", "peak", "pid"}}


def test_graph_projection_preserves_edge_provenance(bench):
    files = {
        "timecards.py": "def run(): return 2\n",
        "test_parts.py": "from timecards import run\ndef test_due(): run()\n",
    }
    pair = bench.AnalysisRequest.model_validate(
        dict(
            base=dict(files=files),
            head=dict(files=files | {"timecards.py": "def run(): return 3\n"}),
        )
    )
    parent = bench.saferunner_engine.Experiment(None, cold=True)
    report = parent.analyze(pair)
    observed, tests = bench.inputs(parent)
    assert len(report.recommendations) == 1
    rec = report.recommendations[0]
    assert tests == (rec.symbol,)
    assert observed.witnesses[rec.symbol]["evidence_edges"] == rec.evidence_edges
    for edge in rec.evidence_edges:
        assert observed.edges[edge][3] and observed.edges[edge][4]


def test_signature_binds_verified_revision_identities(bench):
    from scripts.atlas_engine import ARMS

    projection = dict(
        orders={arm: [] for arm in ARMS},
        categories={arm: {} for arm in ARMS},
        decisions={},
        invalid={},
        identities={"base": "a" * 64, "head": "b" * 64},
    )
    old = bench.signature(projection)
    projection["identities"]["head"] = "1" * 64
    assert bench.signature(projection) != old
