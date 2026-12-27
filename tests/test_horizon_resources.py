"""Synthetic resource receipts and a tiny source-only control, never an official trial."""

import json
import os
import subprocess
import sys
from copy import deepcopy
from itertools import count
from pathlib import Path

import pytest

from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def bench():
    # The pytest console entry point does not put the project scripts on sys.path.
    sys.path.insert(0, str(ROOT))
    try:
        from scripts import benchmark_horizon

        yield benchmark_horizon
    finally:
        sys.path.remove(str(ROOT))


def projection():
    from scripts.horizon_engine import OPTIONS

    return dict(
        orders={arm: [] for arm in OPTIONS},
        categories={arm: {} for arm in OPTIONS},
        decisions={},
        audits={},
        coverage="No selections",
        assistance=[],
        diagnostics={},
        identities={},
    )


@pytest.fixture
def cases(bench):
    atlas = json.loads((ROOT / "datasets/atlas-v1/resources.json").read_bytes())
    pids = count(1)
    rows = bench.schedule()
    cases = {}
    for cid, previous in atlas["cases"].items():
        hashes = previous["hashes"]
        hashes["atlas"] = hashes.pop("combined")
        hashes["combined"] = dict(
            parent=deepcopy(hashes["atlas"]), horizon=canonical_hash(projection())
        )
        samples = {arm: [] for arm in bench.ARMS}
        for i, row in enumerate(rows):
            for j, arm in enumerate(row):
                obs = dict(ns=1_000_000, peak=4096, pid=next(pids), rotation=i, position=j)
                if arm in {"atlas", "combined"}:
                    obs.update(
                        verification_ns=200,
                        signature_ns=400,
                        end_to_end_ns=2_000_000,
                        verified_peak=16 * 2**20,
                    )
                samples[arm].append(obs)
        cases[cid] = dict(
            input_sha256=previous["input_sha256"],
            samples=samples,
            warmup={arm: series.pop(0) for arm, series in samples.items()},
            hashes=hashes,
            host_load=[dict(time_ns=i + 1, load=[0, 1, 2.2]) for i in range(34)],
        )
    return cases


def test_balanced_schedule_and_inherited_caps(bench):
    assert bench.LIMITS == {"aioretry_policy": 25, "riprova_timeout": 20, "traitlets": 10}
    warm, *timed = bench.schedule()
    assert len(warm) == len(set(warm)) == 16
    assert warm == bench.ARMS and warm[-3:] == ("safe_runner", "atlas", "combined")
    assert timed[:16] == [warm[i:] + warm[:i] for i in range(16)]
    assert timed[16:] == [row[::-1] for row in timed[:16]]


def test_all_gates_use_exact_middle_sum_and_highest_peak(bench, cases):
    for cid, cap in bench.LIMITS.items():
        for obs in cases[cid]["samples"]["combined"]:
            obs.update(ns=(100 + cap) * 10_000, peak=4096 + 12 * 2**20)
    assert all(result["passed"] for result in bench.assess(cases).values())
    for case in cases.values():
        # Half a nanosecond over the Atlas threshold, one byte over the RSS threshold.
        for obs in case["samples"]["atlas"][:16]:
            obs["ns"] -= 1
        case["samples"]["combined"][-1]["peak"] += 1
    for result in bench.assess(cases).values():
        assert not result["passed"]
        assert set(result["checks"]) == set(bench.ARMS[:-1])
        for name, checks in result["checks"].items():
            assert checks == {"time": name != "atlas", "memory": False}


def test_timed_only_nearest_rank_and_component_summaries(bench, cases):
    for case in cases.values():
        for i, obs in enumerate(reversed(case["samples"]["combined"]), 1):
            obs["ns"] = i * 1000
        case["warmup"]["combined"]["ns"] = 1_900_000
    for result in bench.assess(cases).values():
        assert result["median_ns"]["combined"] == 16500
        assert result["p90_ns"]["combined"] == 29000
        assert result["p95_ns"]["combined"] == 31000
        assert result["maximum_ns"]["combined"] == 32000
        assert result["variance_ns2"]["combined"] > 0
        assert result["horizon"]["verification_ns"]["median"] == 200
        assert result["horizon"]["signature_ns"]["median"] == 400
        assert result["atlas"]["end_to_end_ns"]["median"] == 2_000_000


@pytest.mark.parametrize(
    "fault",
    ["position", "pid", "rss", "clock", "missing", "float", "warmup", "load"],
)
def test_malformed_observations(bench, cases, fault):
    case = cases["traitlets"]
    row = case["samples"]["combined"][0]
    if fault == "position":
        row["position"] = 0
    if fault == "pid":
        row["pid"] = case["warmup"]["shipped"]["pid"]
    if fault == "rss":
        row["verified_peak"] = row["peak"] - 1
    if fault == "clock":
        case["samples"]["atlas"][0]["end_to_end_ns"] = 1_000_599
    if fault == "missing":
        case["samples"]["shipped"].pop()
    if fault == "float":
        row["ns"] = 1.0
    if fault == "warmup":
        case["warmup"]["atlas"]["rotation"] = False
    if fault == "load":
        case["host_load"][0]["load"][0] = float("nan")
    with pytest.raises(ValueError):
        bench.assess(cases)


@pytest.mark.parametrize(
    "fault",
    [
        "seed",
        "python",
        "arms",
        "source",
        "old",
        "atlas",
        "parent",
        "hash",
        "result",
        "study",
        "study-source",
        "study-missing",
    ],
)
def test_identity_and_derived_results(bench, cases, fault):
    raw = dict(
        seed=11,
        python="3.12.0",
        implementation="CPython",
        system="test",
        cpu_count=4,
        wall_ns=100,
        arms=list(bench.ARMS),
        cases=cases,
        results=bench.assess(cases),
    )
    study = {
        cid: projection() | {"inputs_sha256": cases[cid]["input_sha256"]}
        for cid in ("aioretry_policy", "riprova_timeout")
    }
    assert bench.verify(raw, study) == raw["results"]
    case = cases["aioretry_policy"]
    if fault == "seed":
        raw["seed"] = 73
    if fault == "python":
        raw["implementation"] = "PyPy"
    if fault == "arms":
        raw["arms"].reverse()
    if fault == "source":
        case["input_sha256"] = "0" * 64
    if fault == "old":
        case["hashes"]["shipped"] = {}
    if fault == "atlas":
        case["hashes"]["atlas"]["atlas"] = "1" * 64
    if fault == "parent":
        case["hashes"]["combined"]["parent"] = {}
    if fault == "hash":
        del case["hashes"]["combined"]["horizon"]
    if fault == "result":
        raw["results"]["traitlets"]["passed"] = False
    if fault == "study":
        study["riprova_timeout"]["assistance"] = ["changed"]
    if fault == "study-source":
        study["riprova_timeout"]["inputs_sha256"] = "0" * 64
    if fault == "study-missing":
        del study["riprova_timeout"]
    with pytest.raises(ValueError):
        bench.verify(raw, study)


def test_signature_binds_complete_engine_output_but_excludes_evaluation(bench):
    p = projection()
    digest = bench.signature(p)
    assert digest == canonical_hash(p)
    for key in p:
        changed = deepcopy(p)
        if key in ("orders", "categories"):
            for arm in p[key]:
                changed[key][arm] = ["new"]
                assert bench.signature(changed) != digest
                changed[key][arm] = p[key][arm]
        else:
            changed[key] = "changed"
            assert bench.signature(changed) != digest
    p["orders"]["atlas"] = ["earlier"]
    p["categories"]["atlas"] = {"earlier": "conservative"}
    assert bench.signature(p | dict(labels={}, reference={}, repository="study")) == digest


def test_validating_warmup_and_atlas_parent_match(bench):
    files = {"a.py": "def f(): return 1\n", "test_a.py": "from a import f\ndef test_x(): f()\n"}
    request = dict(base=dict(files=files), head=dict(files=files | {"a.py": "def f(): return 2\n"}))
    data = dict(request=request, metadata=None, opts={}, warmup=True, arm="combined")
    warm = bench.trial(data)
    timed = json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_horizon", "--trial"],
            cwd=ROOT,
            env=dict(os.environ, PYTHONHASHSEED="11"),
            input=json.dumps(data | dict(warmup=False)),
            text=True,
            timeout=30,
        )
    )
    assert timed["pid"] != warm["pid"]
    atlas = bench.trial(data | dict(arm="atlas"))
    assert warm["parent"] == timed["parent"] == {k: atlas[k] for k in ("parent", "atlas")}
    assert warm["horizon"] == timed["horizon"]
    for obs in (warm, timed, atlas):
        assert obs["end_to_end_ns"] >= obs["ns"] + obs["verification_ns"] + obs["signature_ns"]
        assert obs["verified_peak"] >= obs["peak"] > 0
    with pytest.raises(ValueError):
        bench.trial(data | dict(arm="unknown"))


@pytest.mark.parametrize("seed", ["11", "73"])
def test_cli_refuses_overwrite_and_wrong_seed_before_work(tmp_path, seed):
    path = tmp_path / "resources.json"
    if seed == "11":
        path.write_text("first")
    result = subprocess.run(
        [sys.executable, "-m", "scripts.benchmark_horizon", str(path)],
        cwd=ROOT,
        env=dict(os.environ, PYTHONHASHSEED=seed),
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode != 0
    if seed == "11":
        assert "FileExistsError" in result.stderr and path.read_text() == "first"
    else:
        assert "seed 11" in result.stderr and not path.exists()
