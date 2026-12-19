"""Benchmark definitions are data, metrics are explicit, and old inputs stay frozen."""

import hashlib
import importlib
import json
from pathlib import Path

import pytest

from codeimpact.fresh_evaluate import CURRENT_SOURCES

ROOT = Path(__file__).parents[1]


def benchmark(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("benchmark")


def test_benchmark_uses_explicit_nearest_rank_and_valid_bounded_inputs(monkeypatch):
    script = benchmark(monkeypatch)
    assert script.summarize(list(range(1, 21))) == {"median": 10.5, "p95": 19, "min": 1, "max": 20}
    inputs = script.inputs()
    assert set(inputs) == {
        "demo",
        "cachetools_lfu",
        "inflection_title",
        "iso8601_errors",
        "chain_180",
        "wide_200",
    }
    assert "def f179(): return 2" in inputs["chain_180"].head.files["chain.py"]
    assert len(inputs["wide_200"].head.files["test_wide.py"].splitlines()) == 201
    for request in inputs.values():
        assert len(request.model_dump_json().encode()) < 6_000_000


def test_benchmark_cannot_write_into_historical_corpus(monkeypatch):
    with pytest.raises(SystemExit) as failure:
        benchmark(monkeypatch).main(["--output", str(ROOT / "corpus/measurement.json")])
    assert failure.value.code == 2
    assert not (ROOT / "corpus/measurement.json").exists()


def test_historical_corpus_engine_and_evaluators_remain_preserved():
    receipt = json.loads((ROOT / "benchmarks/preservation.json").read_text())
    current = json.loads((ROOT / "benchmarks/test-discovery-v1-preservation.json").read_text())
    assert (
        hashlib.sha256((ROOT / "benchmarks/preservation.json").read_bytes()).hexdigest()
        == (current["previous_receipt_sha256"])
    )
    latest = json.loads((ROOT / "benchmarks/lfu-callback-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/test-discovery-v1-preservation.json").read_bytes()
        ).hexdigest()
        == latest["previous_receipt_sha256"]
    )
    assert set(latest["changed_historical_sources"]) == {
        "src/codeimpact/mapping_protocols.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/holdout_evaluate.py",
    }
    assert set(latest["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/lfu-callback-v1.json",
        "corpus/real-v3/baselines/lfu-callback-v1.json",
    }
    assert set(latest["current_sources_sha256"]) == set(current["current_sources_sha256"])
    descriptor = json.loads(
        (ROOT / "benchmarks/descriptor-binding-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/lfu-callback-v1-preservation.json").read_bytes()
        ).hexdigest()
        == descriptor["previous_receipt_sha256"]
    )
    changed = set(descriptor["changed_historical_sources"])
    assert changed == {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/holdout_evaluate.py",
    }
    assert set(descriptor["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/descriptor-binding-v1.json",
        "corpus/real-v3/baselines/descriptor-binding-v1.json",
    }
    assert set(descriptor["current_sources_sha256"]) == set(latest["current_sources_sha256"]) | {
        "src/codeimpact/descriptor_binding.py"
    }
    dispatch = json.loads((ROOT / "benchmarks/legacy-dispatch-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/descriptor-binding-v1-preservation.json").read_bytes()
        ).hexdigest()
        == dispatch["previous_receipt_sha256"]
    )
    assert set(dispatch["changed_historical_sources"]) == changed
    assert set(dispatch["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/legacy-dispatch-v1.json",
        "corpus/real-v3/baselines/legacy-dispatch-v1.json",
    }
    assert set(dispatch["current_sources_sha256"]) == set(descriptor["current_sources_sha256"]) | {
        "src/codeimpact/dispatch_fallback.py"
    }
    tables = json.loads((ROOT / "benchmarks/literal-tables-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/legacy-dispatch-v1-preservation.json").read_bytes()
        ).hexdigest()
        == tables["previous_receipt_sha256"]
    )
    assert set(tables["changed_historical_sources"]) == changed
    assert set(tables["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/literal-tables-v1.json",
        "corpus/real-v3/baselines/literal-tables-v1.json",
    }
    assert set(tables["current_sources_sha256"]) == set(dispatch["current_sources_sha256"]) | {
        "src/codeimpact/module_data.py"
    }
    corpus = {p.relative_to(ROOT).as_posix() for p in (ROOT / "corpus").rglob("*") if p.is_file()}
    historical = {p for p in receipt["files_sha256"] if p.startswith("corpus/")}
    assert len(historical) == 106
    assert set(current["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/test-discovery-v1.json",
        "corpus/real-v3/baselines/test-discovery-v1.json",
        "corpus/real-v3/baselines/test-discovery-v1-labels.json",
    }
    exports = json.loads((ROOT / "benchmarks/additive-exports-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/literal-tables-v1-preservation.json").read_bytes()
        ).hexdigest()
        == exports["previous_receipt_sha256"]
    )
    assert set(exports["changed_historical_sources"]) == changed
    assert set(exports["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/additive-exports-v1.json",
        "corpus/real-v3/baselines/additive-exports-v1.json",
    }
    assert set(exports["current_sources_sha256"]) == set(tables["current_sources_sha256"]) | {
        "src/codeimpact/additive_exports.py"
    }
    params = json.loads((ROOT / "benchmarks/parameter-tables-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/additive-exports-v1-preservation.json").read_bytes()
        ).hexdigest()
        == params["previous_receipt_sha256"]
    )
    assert set(params["changed_historical_sources"]) == {
        "src/codeimpact/module_data.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/holdout_evaluate.py",
    }
    assert set(params["added_corpus_sha256"]) == {
        "corpus/real-v2/baselines/parameter-tables-v1.json",
        "corpus/real-v3/baselines/parameter-tables-v1.json",
    }
    assert set(params["current_sources_sha256"]) == set(exports["current_sources_sha256"])
    v4 = json.loads((ROOT / "benchmarks/fresh-v4-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/parameter-tables-v1-preservation.json").read_bytes()
        ).hexdigest()
        == v4["previous_receipt_sha256"]
    )
    assert set(v4["changed_historical_sources"]) == {
        "src/codeimpact/holdout_evaluate.py",
        "src/codeimpact/real_evaluate.py",
    }
    assert all(path.startswith("corpus/real-v4/") for path in v4["added_corpus_sha256"])
    assert set(v4["current_sources_sha256"]) == set(params["current_sources_sha256"]) | {
        "src/codeimpact/v4_evaluate.py"
    }
    unittest = json.loads((ROOT / "benchmarks/unittest-discovery-v1-preservation.json").read_text())
    assert (
        hashlib.sha256((ROOT / "benchmarks/fresh-v4-preservation.json").read_bytes()).hexdigest()
        == unittest["previous_receipt_sha256"]
    )
    assert set(unittest["changed_historical_sources"]) == {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/corpus.py",
        "src/codeimpact/discovery.py",
        "src/codeimpact/evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/holdout_evaluate.py",
        "src/codeimpact/real_evaluate.py",
        "src/codeimpact/v4_evaluate.py",
    }
    assert set(unittest["added_corpus_sha256"]) == {
        f"corpus/real-v4-successors/unittest-discovery-v1/{file}"
        for file in ("baseline.json", "labels.json")
    }
    assert set(unittest["current_sources_sha256"]) == set(v4["current_sources_sha256"]) | {
        "src/codeimpact/unittest_evaluate.py"
    }
    variadic = json.loads((ROOT / "benchmarks/variadic-dispatch-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/unittest-discovery-v1-preservation.json").read_bytes()
        ).hexdigest()
        == variadic["previous_receipt_sha256"]
    )
    assert set(variadic["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "evaluate",
            "fresh_evaluate",
            "holdout_evaluate",
            "real_evaluate",
            "unittest_evaluate",
            "v4_evaluate",
        )
    }
    assert set(variadic["added_corpus_sha256"]) == {
        "corpus/real-v4-successors/variadic-dispatch-v1/baseline.json",
    }
    assert set(variadic["current_sources_sha256"]) == set(unittest["current_sources_sha256"]) | {
        "src/codeimpact/variadic_fallback.py",
        "src/codeimpact/variadic_evaluate.py",
    }
    rows = json.loads((ROOT / "benchmarks/parameter-rows-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/variadic-dispatch-v1-preservation.json").read_bytes()
        ).hexdigest()
        == rows["previous_receipt_sha256"]
    )
    assert set(rows["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "evaluate",
            "fresh_evaluate",
            "holdout_evaluate",
            "real_evaluate",
            "unittest_evaluate",
            "v4_evaluate",
            "variadic_evaluate",
        )
    }
    assert set(rows["added_corpus_sha256"]) == {
        "corpus/real-v4-successors/parameter-rows-v1/baseline.json",
    }
    assert set(rows["current_sources_sha256"]) == set(variadic["current_sources_sha256"]) | {
        "src/codeimpact/parameter_rows.py",
        "src/codeimpact/parameter_rows_evaluate.py",
    }
    reexports = json.loads(
        (ROOT / "benchmarks/explicit-reexports-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/parameter-rows-v1-preservation.json").read_bytes()
        ).hexdigest()
        == reexports["previous_receipt_sha256"]
    )
    assert set(reexports["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "evaluate",
            "fresh_evaluate",
            "holdout_evaluate",
            "parameter_rows_evaluate",
            "real_evaluate",
            "unittest_evaluate",
            "v4_evaluate",
        )
    }
    assert set(reexports["added_corpus_sha256"]) == {
        "corpus/real-v4-successors/explicit-reexports-v1/baseline.json",
    }
    assert set(reexports["current_sources_sha256"]) == set(rows["current_sources_sha256"]) | {
        "src/codeimpact/explicit_reexports.py",
        "src/codeimpact/explicit_reexports_evaluate.py",
    }
    previous = ROOT / "benchmarks/explicit-reexports-v1-preservation.json"
    cleanup = json.loads((ROOT / "benchmarks/set-cleanup-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == cleanup["previous_receipt_sha256"]
    assert set(cleanup["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "explicit_reexports_evaluate",
            "fresh_evaluate",
            "holdout_evaluate",
            "module_data",
            "v4_evaluate",
        )
    }
    assert set(cleanup["added_corpus_sha256"]) == {"corpus/real-v3/baselines/set-cleanup-v1.json"}
    assert set(cleanup["current_sources_sha256"]) == set(reexports["current_sources_sha256"])
    previous = ROOT / "benchmarks/set-cleanup-v1-preservation.json"
    guard = json.loads((ROOT / "benchmarks/empty-string-guard-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == guard["previous_receipt_sha256"]
    assert set(guard["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("fresh_evaluate", "holdout_evaluate", "module_data", "v4_evaluate")
    }
    assert set(guard["added_corpus_sha256"]) == {
        "corpus/real-v3/baselines/empty-string-guard-v1.json"
    }
    assert set(guard["current_sources_sha256"]) == set(cleanup["current_sources_sha256"])
    previous = ROOT / "benchmarks/empty-string-guard-v1-preservation.json"
    finite = json.loads((ROOT / "benchmarks/finite-string-guards-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == finite["previous_receipt_sha256"]
    assert finite["changed_historical_sources"] == guard["changed_historical_sources"]
    assert set(finite["added_corpus_sha256"]) == {
        "corpus/real-v3/baselines/finite-string-guards-v1.json"
    }
    assert set(finite["current_sources_sha256"]) == set(guard["current_sources_sha256"])
    previous = ROOT / "benchmarks/finite-string-guards-v1-preservation.json"
    fixtures = json.loads((ROOT / "benchmarks/pytest-fixtures-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == fixtures["previous_receipt_sha256"]
    assert fixtures["added_corpus_sha256"] == {}
    assert set(fixtures["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "evaluate",
            "explicit_reexports_evaluate",
            "fresh_evaluate",
            "models",
        )
    }
    assert set(fixtures["current_sources_sha256"]) == set(finite["current_sources_sha256"]) | {
        "src/codeimpact/pytest_fixtures.py"
    }
    previous = ROOT / "benchmarks/pytest-fixtures-v1-preservation.json"
    runtime_imports = json.loads(
        (ROOT / "benchmarks/literal-runtime-imports-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == runtime_imports["previous_receipt_sha256"]
    )
    assert runtime_imports["added_corpus_sha256"] == {}
    assert set(runtime_imports["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("analyzer", "evaluate", "explicit_reexports", "fresh_evaluate")
    }
    assert set(runtime_imports["current_sources_sha256"]) == set(
        fixtures["current_sources_sha256"]
    ) | {"src/codeimpact/runtime_imports.py"}
    previous = ROOT / "benchmarks/literal-runtime-imports-v1-preservation.json"
    equality = json.loads((ROOT / "benchmarks/exact-equality-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == equality["previous_receipt_sha256"]
    assert equality["added_corpus_sha256"] == {}
    assert set(equality["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py" for name in ("analyzer", "evaluate", "fresh_evaluate")
    }
    assert set(equality["current_sources_sha256"]) == set(
        runtime_imports["current_sources_sha256"]
    ) | {"src/codeimpact/equality.py"}
    previous = ROOT / "benchmarks/exact-equality-v1-preservation.json"
    factories = json.loads(
        (ROOT / "benchmarks/prerelease-factories-v1-preservation.json").read_text()
    )
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == factories["previous_receipt_sha256"]
    assert factories["added_corpus_sha256"] == {}
    assert set(factories["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("analyzer", "evaluate", "equality", "fresh_evaluate")
    }
    assert set(factories["current_sources_sha256"]) == set(equality["current_sources_sha256"]) | {
        f"src/codeimpact/{name}.py"
        for name in ("v5_evaluate", "equality_evaluate", "factory_evaluate")
    }
    previous = ROOT / "benchmarks/prerelease-factories-v1-preservation.json"
    first_assertion = json.loads(
        (ROOT / "benchmarks/first-assertion-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == first_assertion["previous_receipt_sha256"]
    )
    assert first_assertion["added_corpus_sha256"] == {}
    assert set(first_assertion["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "factory_evaluate",
        )
    }
    assert set(first_assertion["current_sources_sha256"]) == set(
        factories["current_sources_sha256"]
    ) | {"src/codeimpact/first_assertion_evaluate.py"}
    previous = ROOT / "benchmarks/first-assertion-v1-preservation.json"
    less_than = json.loads((ROOT / "benchmarks/exact-less-than-v1-preservation.json").read_text())
    assert hashlib.sha256(previous.read_bytes()).hexdigest() == less_than["previous_receipt_sha256"]
    assert less_than["added_corpus_sha256"] == {}
    assert set(less_than["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "first_assertion_evaluate",
        )
    }
    assert set(less_than["current_sources_sha256"]) == set(
        first_assertion["current_sources_sha256"]
    ) | {"src/codeimpact/less_than_evaluate.py"}
    previous = ROOT / "benchmarks/exact-less-than-v1-preservation.json"
    inequality = json.loads((ROOT / "benchmarks/exact-inequality-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest() == inequality["previous_receipt_sha256"]
    )
    assert inequality["added_corpus_sha256"] == {}
    assert set(inequality["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("equality", "fresh_evaluate", "equality_evaluate", "less_than_evaluate")
    }
    assert set(inequality["current_sources_sha256"]) == set(less_than["current_sources_sha256"]) | {
        "src/codeimpact/inequality_evaluate.py"
    }
    previous = ROOT / "benchmarks/exact-inequality-v1-preservation.json"
    dictionary_inequality = json.loads(
        (ROOT / "benchmarks/dictionary-inequality-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == dictionary_inequality["previous_receipt_sha256"]
    )
    assert dictionary_inequality["added_corpus_sha256"] == {}
    assert set(dictionary_inequality["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("equality", "fresh_evaluate", "equality_evaluate", "inequality_evaluate")
    }
    assert set(dictionary_inequality["current_sources_sha256"]) == set(
        inequality["current_sources_sha256"]
    ) | {"src/codeimpact/dictionary_inequality_evaluate.py"}
    previous = ROOT / "benchmarks/dictionary-inequality-v1-preservation.json"
    parameterized = json.loads(
        (ROOT / "benchmarks/parameterized-less-than-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == parameterized["previous_receipt_sha256"]
    )
    assert parameterized["added_corpus_sha256"] == {}
    assert set(parameterized["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "dictionary_inequality_evaluate",
        )
    }
    assert set(parameterized["current_sources_sha256"]) == set(
        dictionary_inequality["current_sources_sha256"]
    ) | {"src/codeimpact/parameterized_less_than_evaluate.py"}
    previous = ROOT / "benchmarks/parameterized-less-than-v1-preservation.json"
    string_parameterized = json.loads(
        (ROOT / "benchmarks/string-parameter-less-than-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == string_parameterized["previous_receipt_sha256"]
    )
    assert string_parameterized["added_corpus_sha256"] == {}
    assert set(string_parameterized["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "parameterized_less_than_evaluate",
        )
    }
    assert set(string_parameterized["current_sources_sha256"]) == set(
        parameterized["current_sources_sha256"]
    ) | {"src/codeimpact/string_parameter_less_than_evaluate.py"}
    previous = ROOT / "benchmarks/string-parameter-less-than-v1-preservation.json"
    raises_less_than = json.loads(
        (ROOT / "benchmarks/raises-less-than-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == raises_less_than["previous_receipt_sha256"]
    )
    assert raises_less_than["added_corpus_sha256"] == {}
    assert set(raises_less_than["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "string_parameter_less_than_evaluate",
        )
    }
    assert set(raises_less_than["current_sources_sha256"]) == set(
        string_parameterized["current_sources_sha256"]
    ) | {"src/codeimpact/raises_less_than_evaluate.py"}
    previous = ROOT / "benchmarks/raises-less-than-v1-preservation.json"
    raises_greater_than = json.loads(
        (ROOT / "benchmarks/raises-greater-than-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == raises_greater_than["previous_receipt_sha256"]
    )
    assert raises_greater_than["added_corpus_sha256"] == {}
    assert set(raises_greater_than["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in ("equality", "fresh_evaluate", "equality_evaluate", "raises_less_than_evaluate")
    }
    assert set(raises_greater_than["current_sources_sha256"]) == set(
        raises_less_than["current_sources_sha256"]
    ) | {"src/codeimpact/raises_greater_than_evaluate.py"}
    previous = ROOT / "benchmarks/raises-greater-than-v1-preservation.json"
    keyed_extrema = json.loads((ROOT / "benchmarks/keyed-extrema-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == keyed_extrema["previous_receipt_sha256"]
    )
    assert keyed_extrema["added_corpus_sha256"] == {}
    assert set(keyed_extrema["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "raises_greater_than_evaluate",
        )
    }
    assert set(keyed_extrema["current_sources_sha256"]) == set(
        raises_greater_than["current_sources_sha256"]
    ) | {"src/codeimpact/keyed_extrema_evaluate.py"}
    previous = ROOT / "benchmarks/keyed-extrema-v1-preservation.json"
    keyed_parameters = json.loads(
        (ROOT / "benchmarks/keyed-parameters-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == keyed_parameters["previous_receipt_sha256"]
    )
    assert keyed_parameters["added_corpus_sha256"] == {}
    assert set(keyed_parameters["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "keyed_extrema_evaluate",
        )
    }
    assert set(keyed_parameters["current_sources_sha256"]) == set(
        keyed_extrema["current_sources_sha256"]
    ) | {"src/codeimpact/keyed_parameters_evaluate.py"}
    previous = ROOT / "benchmarks/keyed-parameters-v1-preservation.json"
    parameter_dictionary_equality = json.loads(
        (ROOT / "benchmarks/parameter-dictionary-equality-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == parameter_dictionary_equality["previous_receipt_sha256"]
    )
    assert parameter_dictionary_equality["added_corpus_sha256"] == {}
    assert set(parameter_dictionary_equality["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "keyed_parameters_evaluate",
        )
    }
    assert set(parameter_dictionary_equality["current_sources_sha256"]) == set(
        keyed_parameters["current_sources_sha256"]
    ) | {"src/codeimpact/parameter_dictionary_equality_evaluate.py"}
    previous = ROOT / "benchmarks/parameter-dictionary-equality-v1-preservation.json"
    parameter_replace_equality = json.loads(
        (ROOT / "benchmarks/parameter-replace-equality-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == parameter_replace_equality["previous_receipt_sha256"]
    )
    assert parameter_replace_equality["added_corpus_sha256"] == {}
    assert set(parameter_replace_equality["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "parameter_dictionary_equality_evaluate",
        )
    }
    assert set(parameter_replace_equality["current_sources_sha256"]) == set(
        parameter_dictionary_equality["current_sources_sha256"]
    ) | {"src/codeimpact/parameter_replace_equality_evaluate.py"}
    previous = ROOT / "benchmarks/parameter-replace-equality-v1-preservation.json"
    comparison_helper = json.loads(
        (ROOT / "benchmarks/comparison-helper-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == comparison_helper["previous_receipt_sha256"]
    )
    assert comparison_helper["added_corpus_sha256"] == {}
    assert set(comparison_helper["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "fresh_evaluate",
            "equality_evaluate",
            "parameter_replace_equality_evaluate",
        )
    }
    assert set(comparison_helper["current_sources_sha256"]) == set(
        parameter_replace_equality["current_sources_sha256"]
    ) | {"src/codeimpact/comparison_helper.py", "src/codeimpact/comparison_helper_evaluate.py"}
    previous = ROOT / "benchmarks/comparison-helper-v1-preservation.json"
    dictionary_comparison_helper = json.loads(
        (ROOT / "benchmarks/dictionary-comparison-helper-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == dictionary_comparison_helper["previous_receipt_sha256"]
    )
    assert dictionary_comparison_helper["added_corpus_sha256"] == {}
    assert set(dictionary_comparison_helper["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "comparison_helper",
            "comparison_helper_evaluate",
            "equality",
            "equality_evaluate",
            "fresh_evaluate",
        )
    }
    assert set(dictionary_comparison_helper["current_sources_sha256"]) == set(
        comparison_helper["current_sources_sha256"]
    ) | {"src/codeimpact/dictionary_comparison_helper_evaluate.py"}
    previous = ROOT / "benchmarks/dictionary-comparison-helper-v1-preservation.json"
    namespace_callback = json.loads(
        (ROOT / "benchmarks/namespace-callback-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == namespace_callback["previous_receipt_sha256"]
    )
    assert namespace_callback["added_corpus_sha256"] == {}
    assert set(namespace_callback["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "comparison_helper",
            "dictionary_comparison_helper_evaluate",
            "equality",
            "equality_evaluate",
            "fresh_evaluate",
        )
    }
    assert set(namespace_callback["current_sources_sha256"]) == set(
        dictionary_comparison_helper["current_sources_sha256"]
    ) | {"src/codeimpact/namespace_callback.py", "src/codeimpact/namespace_callback_evaluate.py"}
    previous = ROOT / "benchmarks/namespace-callback-v1-preservation.json"
    warning_callback = json.loads(
        (ROOT / "benchmarks/warning-callback-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == warning_callback["previous_receipt_sha256"]
    )
    assert warning_callback["added_corpus_sha256"] == {}
    assert set(warning_callback["changed_historical_sources"]) == {
        f"src/codeimpact/{name}.py"
        for name in (
            "analyzer",
            "equality",
            "equality_evaluate",
            "fresh_evaluate",
            "namespace_callback",
            "namespace_callback_evaluate",
        )
    }
    assert set(warning_callback["current_sources_sha256"]) == set(
        namespace_callback["current_sources_sha256"]
    ) | {"src/codeimpact/warning_callback.py", "src/codeimpact/warning_callback_evaluate.py"}
    xml_successor = json.loads(
        (ROOT / "benchmarks/xml-declaration-v1-preservation.json").read_text()
    )
    v6_analyzer = ROOT / "datasets/real-v6/analyzer.json"
    assert (
        hashlib.sha256(v6_analyzer.read_bytes()).hexdigest()
        == xml_successor["frozen_analyzer_sha256"]
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/warning-callback-v1-preservation.json").read_bytes()
        ).hexdigest()
        == xml_successor["previous_receipt_sha256"]
    )
    assert xml_successor["added_corpus_sha256"] == {}
    frozen_sources = json.loads(v6_analyzer.read_bytes())["sources_sha256"]
    assert set(xml_successor["current_sources_sha256"]) == set(frozen_sources) | {
        "src/codeimpact/v6_evaluate.py",
        "src/codeimpact/xml_declaration.py",
        "src/codeimpact/xml_declaration_evaluate.py",
    }
    assert set(xml_successor["changed_historical_sources"]) == {
        path
        for path, digest in frozen_sources.items()
        if xml_successor["current_sources_sha256"][path] != digest
    }
    formatting = json.loads((ROOT / "benchmarks/xml-formatting-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-declaration-v1-preservation.json").read_bytes()
        ).hexdigest()
        == formatting["previous_receipt_sha256"]
    )
    assert formatting["added_corpus_sha256"] == {}
    assert set(formatting["current_sources_sha256"]) == set(
        xml_successor["current_sources_sha256"]
    ) | {
        "src/codeimpact/xml_formatting_evaluate.py",
    }
    assert set(formatting["changed_historical_sources"]) == {
        path
        for path, digest in xml_successor["current_sources_sha256"].items()
        if formatting["current_sources_sha256"][path] != digest
    }
    attr_prefix = json.loads((ROOT / "benchmarks/xml-attr-prefix-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-formatting-v1-preservation.json").read_bytes()
        ).hexdigest()
        == attr_prefix["previous_receipt_sha256"]
    )
    assert attr_prefix["added_corpus_sha256"] == {}
    assert set(attr_prefix["current_sources_sha256"]) == set(
        formatting["current_sources_sha256"]
    ) | {
        "src/codeimpact/xml_attr_prefix_evaluate.py",
    }
    assert set(attr_prefix["changed_historical_sources"]) == {
        path
        for path, digest in formatting["current_sources_sha256"].items()
        if attr_prefix["current_sources_sha256"][path] != digest
    }
    text_formatting = json.loads(
        (ROOT / "benchmarks/xml-text-formatting-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-attr-prefix-v1-preservation.json").read_bytes()
        ).hexdigest()
        == text_formatting["previous_receipt_sha256"]
    )
    assert text_formatting["added_corpus_sha256"] == {}
    assert set(text_formatting["current_sources_sha256"]) == set(
        attr_prefix["current_sources_sha256"]
    ) | {"src/codeimpact/xml_text_formatting_evaluate.py"}
    assert set(text_formatting["changed_historical_sources"]) == {
        path
        for path, digest in attr_prefix["current_sources_sha256"].items()
        if text_formatting["current_sources_sha256"][path] != digest
    }
    selective_cdata = json.loads(
        (ROOT / "benchmarks/xml-selective-cdata-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-text-formatting-v1-preservation.json").read_bytes()
        ).hexdigest()
        == selective_cdata["previous_receipt_sha256"]
    )
    assert selective_cdata["added_corpus_sha256"] == {}
    assert set(selective_cdata["current_sources_sha256"]) == set(
        text_formatting["current_sources_sha256"]
    ) | {"src/codeimpact/xml_selective_cdata_evaluate.py"}
    assert set(selective_cdata["changed_historical_sources"]) == {
        path
        for path, digest in text_formatting["current_sources_sha256"].items()
        if selective_cdata["current_sources_sha256"][path] != digest
    }
    cdata_callback = json.loads(
        (ROOT / "benchmarks/xml-cdata-callback-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-selective-cdata-v1-preservation.json").read_bytes()
        ).hexdigest()
        == cdata_callback["previous_receipt_sha256"]
    )
    assert cdata_callback["added_corpus_sha256"] == {}
    assert set(cdata_callback["current_sources_sha256"]) == set(
        selective_cdata["current_sources_sha256"]
    ) | {"src/codeimpact/xml_cdata_callback_evaluate.py"}
    assert set(cdata_callback["changed_historical_sources"]) == {
        path
        for path, digest in selective_cdata["current_sources_sha256"].items()
        if cdata_callback["current_sources_sha256"][path] != digest
    }
    postprocessor = json.loads(
        (ROOT / "benchmarks/xml-postprocessor-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-cdata-callback-v1-preservation.json").read_bytes()
        ).hexdigest()
        == postprocessor["previous_receipt_sha256"]
    )
    assert postprocessor["added_corpus_sha256"] == {}
    assert set(postprocessor["current_sources_sha256"]) == set(
        cdata_callback["current_sources_sha256"]
    ) | {"src/codeimpact/xml_postprocessor_evaluate.py"}
    assert set(postprocessor["changed_historical_sources"]) == {
        path
        for path, digest in cdata_callback["current_sources_sha256"].items()
        if postprocessor["current_sources_sha256"][path] != digest
    }
    usecwd = json.loads((ROOT / "benchmarks/dotenv-usecwd-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/xml-postprocessor-v1-preservation.json").read_bytes()
        ).hexdigest()
        == usecwd["previous_receipt_sha256"]
    )
    assert usecwd["added_corpus_sha256"] == {}
    assert set(usecwd["current_sources_sha256"]) == set(postprocessor["current_sources_sha256"]) | {
        "src/codeimpact/usecwd_fallback.py",
        "src/codeimpact/usecwd_evaluate.py",
    }
    assert set(usecwd["changed_historical_sources"]) == {
        path
        for path, digest in postprocessor["current_sources_sha256"].items()
        if usecwd["current_sources_sha256"][path] != digest
    }
    middle = json.loads((ROOT / "benchmarks/tokenize-middle-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/dotenv-usecwd-v1-preservation.json").read_bytes()
        ).hexdigest()
        == middle["previous_receipt_sha256"]
    )
    assert middle["added_corpus_sha256"] == {}
    assert set(middle["current_sources_sha256"]) == set(usecwd["current_sources_sha256"]) | {
        "src/codeimpact/middle_tokens.py",
        "src/codeimpact/middle_tokens_evaluate.py",
    }
    assert set(middle["changed_historical_sources"]) == {
        path
        for path, digest in usecwd["current_sources_sha256"].items()
        if middle["current_sources_sha256"][path] != digest
    }
    registration = json.loads(
        (ROOT / "benchmarks/pytest-registration-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/tokenize-middle-v1-preservation.json").read_bytes()
        ).hexdigest()
        == registration["previous_receipt_sha256"]
    )
    assert registration["added_corpus_sha256"] == {}
    assert set(registration["current_sources_sha256"]) == set(middle["current_sources_sha256"]) | {
        "src/codeimpact/pytest_registration.py",
        "src/codeimpact/pytest_registration_evaluate.py",
    }
    assert set(registration["changed_historical_sources"]) == {
        path
        for path, digest in middle["current_sources_sha256"].items()
        if registration["current_sources_sha256"][path] != digest
    }
    regex = json.loads((ROOT / "benchmarks/regex-initializer-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/pytest-registration-v1-preservation.json").read_bytes()
        ).hexdigest()
        == regex["previous_receipt_sha256"]
    )
    assert regex["added_corpus_sha256"] == {}
    assert set(regex["current_sources_sha256"]) == set(registration["current_sources_sha256"]) | {
        "src/codeimpact/regex_initializer.py",
        "src/codeimpact/regex_initializer_evaluate.py",
    }
    assert set(regex["changed_historical_sources"]) == {
        path
        for path, digest in registration["current_sources_sha256"].items()
        if regex["current_sources_sha256"][path] != digest
    }
    tokens = json.loads((ROOT / "benchmarks/token-operations-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/regex-initializer-v1-preservation.json").read_bytes()
        ).hexdigest()
        == tokens["previous_receipt_sha256"]
    )
    assert tokens["added_corpus_sha256"] == {}
    assert set(tokens["current_sources_sha256"]) == set(regex["current_sources_sha256"]) | {
        "src/codeimpact/token_operations.py",
        "src/codeimpact/token_operations_evaluate.py",
    }
    assert set(tokens["changed_historical_sources"]) == {
        path
        for path, digest in regex["current_sources_sha256"].items()
        if tokens["current_sources_sha256"][path] != digest
    }
    helpers = json.loads((ROOT / "benchmarks/regex-helpers-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-operations-v1-preservation.json").read_bytes()
        ).hexdigest()
        == helpers["previous_receipt_sha256"]
    )
    assert helpers["added_corpus_sha256"] == {}
    assert set(helpers["current_sources_sha256"]) == set(tokens["current_sources_sha256"]) | {
        "src/codeimpact/regex_helpers.py",
        "src/codeimpact/regex_helpers_evaluate.py",
    }
    assert set(helpers["changed_historical_sources"]) == {
        path
        for path, digest in tokens["current_sources_sha256"].items()
        if helpers["current_sources_sha256"][path] != digest
    }
    pipelines = json.loads((ROOT / "benchmarks/token-pipelines-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/regex-helpers-v1-preservation.json").read_bytes()
        ).hexdigest()
        == pipelines["previous_receipt_sha256"]
    )
    assert pipelines["added_corpus_sha256"] == {}
    assert set(pipelines["current_sources_sha256"]) == set(helpers["current_sources_sha256"]) | {
        "src/codeimpact/token_pipelines.py",
        "src/codeimpact/token_pipelines_evaluate.py",
    }
    assert set(pipelines["changed_historical_sources"]) == {
        path
        for path, digest in helpers["current_sources_sha256"].items()
        if pipelines["current_sources_sha256"][path] != digest
    }
    string_parts = json.loads(
        (ROOT / "benchmarks/token-string-parts-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-pipelines-v1-preservation.json").read_bytes()
        ).hexdigest()
        == string_parts["previous_receipt_sha256"]
    )
    assert string_parts["added_corpus_sha256"] == {}
    assert set(string_parts["current_sources_sha256"]) == set(
        pipelines["current_sources_sha256"]
    ) | {
        "src/codeimpact/token_string_parts_evaluate.py",
    }
    assert set(string_parts["changed_historical_sources"]) == {
        path
        for path, digest in pipelines["current_sources_sha256"].items()
        if string_parts["current_sources_sha256"][path] != digest
    }
    adjacent = json.loads(
        (ROOT / "benchmarks/token-adjacent-strings-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-string-parts-v1-preservation.json").read_bytes()
        ).hexdigest()
        == adjacent["previous_receipt_sha256"]
    )
    assert adjacent["added_corpus_sha256"] == {}
    assert set(adjacent["current_sources_sha256"]) == set(
        string_parts["current_sources_sha256"]
    ) | {
        "src/codeimpact/token_adjacent_strings_evaluate.py",
        "src/codeimpact/token_ordinary_strings.py",
    }
    assert set(adjacent["changed_historical_sources"]) == {
        path
        for path, digest in string_parts["current_sources_sha256"].items()
        if adjacent["current_sources_sha256"][path] != digest
    }
    versioned = json.loads(
        (ROOT / "benchmarks/token-versioned-fstrings-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-adjacent-strings-v1-preservation.json").read_bytes()
        ).hexdigest()
        == versioned["previous_receipt_sha256"]
    )
    assert versioned["added_corpus_sha256"] == {}
    assert set(versioned["current_sources_sha256"]) == set(adjacent["current_sources_sha256"]) | {
        "src/codeimpact/token_versioned_fstrings.py",
        "src/codeimpact/token_versioned_fstrings_evaluate.py",
    }
    assert set(versioned["changed_historical_sources"]) == {
        path
        for path, digest in adjacent["current_sources_sha256"].items()
        if versioned["current_sources_sha256"][path] != digest
    }
    cli = json.loads((ROOT / "benchmarks/token-cli-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-versioned-fstrings-v1-preservation.json").read_bytes()
        ).hexdigest()
        == cli["previous_receipt_sha256"]
    )
    assert cli["added_corpus_sha256"] == {}
    assert set(cli["current_sources_sha256"]) == set(versioned["current_sources_sha256"]) | {
        "src/codeimpact/token_cli.py",
        "src/codeimpact/token_cli_evaluate.py",
    }
    assert set(cli["changed_historical_sources"]) == {
        path
        for path, digest in versioned["current_sources_sha256"].items()
        if cli["current_sources_sha256"][path] != digest
    }
    curly_escape = json.loads(
        (ROOT / "benchmarks/token-curly-escape-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-cli-v1-preservation.json").read_bytes()
        ).hexdigest()
        == curly_escape["previous_receipt_sha256"]
    )
    assert curly_escape["added_corpus_sha256"] == {}
    assert set(curly_escape["current_sources_sha256"]) == set(cli["current_sources_sha256"]) | {
        "src/codeimpact/token_curly_escape.py",
        "src/codeimpact/token_curly_escape_evaluate.py",
    }
    assert set(curly_escape["changed_historical_sources"]) == {
        path
        for path, digest in cli["current_sources_sha256"].items()
        if curly_escape["current_sources_sha256"][path] != digest
    }
    directives = json.loads(
        (ROOT / "benchmarks/format-directives-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/token-curly-escape-v1-preservation.json").read_bytes()
        ).hexdigest()
        == directives["previous_receipt_sha256"]
    )
    directive_sources = directives["current_sources_sha256"]
    assert directives["added_corpus_sha256"] == {}
    directive_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/token_curly_escape_evaluate.py",
        "src/codeimpact/v6_evaluate.py",
    }
    assert set(directives["changed_historical_sources"]) == directive_changes
    assert set(directive_sources) == directive_changes | {
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/v7_evaluate.py",
    }
    assert directive_changes == {
        path
        for path in directive_sources.keys() & curly_escape["current_sources_sha256"].keys()
        if directive_sources[path] != curly_escape["current_sources_sha256"][path]
    }
    date_time = json.loads((ROOT / "benchmarks/format-date-time-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-directives-v1-preservation.json").read_bytes()
        ).hexdigest()
        == date_time["previous_receipt_sha256"]
    )
    date_time_sources = date_time["current_sources_sha256"]
    assert date_time["added_corpus_sha256"] == {}
    assert set(date_time_sources) == set(directive_sources) - {
        "src/codeimpact/token_curly_escape_evaluate.py",
    } | {"src/codeimpact/format_date_time_evaluate.py"}
    assert (
        set(date_time["changed_historical_sources"])
        == (set(date_time_sources) & set(directive_sources))
        == {
            path
            for path in date_time_sources.keys() & directive_sources.keys()
            if date_time_sources[path] != directive_sources[path]
        }
    )
    timezone = json.loads((ROOT / "benchmarks/format-timezone-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-date-time-v1-preservation.json").read_bytes()
        ).hexdigest()
        == timezone["previous_receipt_sha256"]
    )
    timezone_sources = timezone["current_sources_sha256"]
    timezone_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_date_time_evaluate.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert timezone["added_corpus_sha256"] == {}
    assert set(timezone_sources) == timezone_changes | {
        "src/codeimpact/format_timezone_evaluate.py",
    }
    assert (
        set(timezone["changed_historical_sources"])
        == timezone_changes
        == {
            path
            for path in timezone_sources.keys() & date_time_sources.keys()
            if timezone_sources[path] != date_time_sources[path]
        }
    )
    multi_date = json.loads(
        (ROOT / "benchmarks/format-multi-date-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-timezone-v1-preservation.json").read_bytes()
        ).hexdigest()
        == multi_date["previous_receipt_sha256"]
    )
    multi_date_sources = multi_date["current_sources_sha256"]
    multi_date_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_timezone_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert multi_date["added_corpus_sha256"] == {}
    assert set(multi_date_sources) == multi_date_changes | {
        "src/codeimpact/format_multi_date_evaluate.py",
    }
    assert (
        set(multi_date["changed_historical_sources"])
        == multi_date_changes
        == {
            path
            for path in multi_date_sources.keys() & timezone_sources.keys()
            if multi_date_sources[path] != timezone_sources[path]
        }
    )
    legacy_datetime = json.loads(
        (ROOT / "benchmarks/format-legacy-datetime-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-multi-date-v1-preservation.json").read_bytes()
        ).hexdigest()
        == legacy_datetime["previous_receipt_sha256"]
    )
    legacy_sources = legacy_datetime["current_sources_sha256"]
    legacy_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_multi_date_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert legacy_datetime["added_corpus_sha256"] == {}
    assert set(legacy_sources) == legacy_changes | {
        "src/codeimpact/format_legacy_datetime_evaluate.py",
    }
    assert (
        set(legacy_datetime["changed_historical_sources"])
        == legacy_changes
        == {
            path
            for path in legacy_sources.keys() & multi_date_sources.keys()
            if legacy_sources[path] != multi_date_sources[path]
        }
    )
    plain_captures = json.loads(
        (ROOT / "benchmarks/format-plain-captures-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-legacy-datetime-v1-preservation.json").read_bytes()
        ).hexdigest()
        == plain_captures["previous_receipt_sha256"]
    )
    plain_sources = plain_captures["current_sources_sha256"]
    plain_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_legacy_datetime_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert plain_captures["added_corpus_sha256"] == {}
    assert set(plain_sources) == plain_changes | {
        "src/codeimpact/format_plain_captures_evaluate.py",
    }
    assert (
        set(plain_captures["changed_historical_sources"])
        == plain_changes
        == {
            path
            for path in plain_sources.keys() & legacy_sources.keys()
            if plain_sources[path] != legacy_sources[path]
        }
    )
    repeated_captures = json.loads(
        (ROOT / "benchmarks/format-repeated-captures-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-plain-captures-v1-preservation.json").read_bytes()
        ).hexdigest()
        == repeated_captures["previous_receipt_sha256"]
    )
    repeated_sources = repeated_captures["current_sources_sha256"]
    repeated_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_plain_captures_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert repeated_captures["added_corpus_sha256"] == {}
    assert set(repeated_sources) == repeated_changes | {
        "src/codeimpact/format_repeated_captures_evaluate.py",
    }
    assert (
        set(repeated_captures["changed_historical_sources"])
        == repeated_changes
        == {
            path
            for path in repeated_sources.keys() & plain_sources.keys()
            if repeated_sources[path] != plain_sources[path]
        }
    )
    typed_captures = json.loads(
        (ROOT / "benchmarks/format-typed-captures-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-repeated-captures-v1-preservation.json").read_bytes()
        ).hexdigest()
        == typed_captures["previous_receipt_sha256"]
    )
    typed_sources = typed_captures["current_sources_sha256"]
    typed_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_repeated_captures_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert typed_captures["added_corpus_sha256"] == {}
    assert set(typed_sources) == typed_changes | {
        "src/codeimpact/format_typed_captures_evaluate.py",
    }
    assert (
        set(typed_captures["changed_historical_sources"])
        == typed_changes
        == {
            path
            for path in typed_sources.keys() & repeated_sources.keys()
            if typed_sources[path] != repeated_sources[path]
        }
    )
    aligned_captures = json.loads(
        (ROOT / "benchmarks/format-aligned-captures-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-typed-captures-v1-preservation.json").read_bytes()
        ).hexdigest()
        == aligned_captures["previous_receipt_sha256"]
    )
    aligned_sources = aligned_captures["current_sources_sha256"]
    aligned_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_typed_captures_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert aligned_captures["added_corpus_sha256"] == {}
    assert set(aligned_sources) == aligned_changes | {
        "src/codeimpact/format_aligned_captures_evaluate.py",
    }
    assert (
        set(aligned_captures["changed_historical_sources"])
        == aligned_changes
        == {
            path
            for path in aligned_sources.keys() & typed_sources.keys()
            if aligned_sources[path] != typed_sources[path]
        }
    )
    fixed_point = json.loads(
        (ROOT / "benchmarks/format-fixed-point-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-aligned-captures-v1-preservation.json").read_bytes()
        ).hexdigest()
        == fixed_point["previous_receipt_sha256"]
    )
    fixed_point_sources = fixed_point["current_sources_sha256"]
    fixed_point_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_aligned_captures_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert fixed_point["added_corpus_sha256"] == {}
    assert set(fixed_point_sources) == fixed_point_changes | {
        "src/codeimpact/format_fixed_point_evaluate.py",
    }
    assert (
        set(fixed_point["changed_historical_sources"])
        == fixed_point_changes
        == {
            path
            for path in fixed_point_sources.keys() & aligned_sources.keys()
            if fixed_point_sources[path] != aligned_sources[path]
        }
    )
    deferred_match = json.loads(
        (ROOT / "benchmarks/format-deferred-match-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-fixed-point-v1-preservation.json").read_bytes()
        ).hexdigest()
        == deferred_match["previous_receipt_sha256"]
    )
    deferred_match_sources = deferred_match["current_sources_sha256"]
    deferred_match_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_fixed_point_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert deferred_match["added_corpus_sha256"] == {}
    assert set(deferred_match_sources) == deferred_match_changes | {
        "src/codeimpact/format_deferred_match_evaluate.py",
    }
    assert (
        set(deferred_match["changed_historical_sources"])
        == deferred_match_changes
        == {
            path
            for path in deferred_match_sources.keys() & fixed_point_sources.keys()
            if deferred_match_sources[path] != fixed_point_sources[path]
        }
    )
    findall = json.loads((ROOT / "benchmarks/format-findall-v1-preservation.json").read_text())
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-deferred-match-v1-preservation.json").read_bytes()
        ).hexdigest()
        == findall["previous_receipt_sha256"]
    )
    findall_sources = findall["current_sources_sha256"]
    findall_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_deferred_match_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert findall["added_corpus_sha256"] == {}
    assert set(findall_sources) == findall_changes | {
        "src/codeimpact/format_findall_evaluate.py",
    }
    assert (
        set(findall["changed_historical_sources"])
        == findall_changes
        == {
            path
            for path in findall_sources.keys() & deferred_match_sources.keys()
            if findall_sources[path] != deferred_match_sources[path]
        }
    )
    eager_search = json.loads(
        (ROOT / "benchmarks/format-eager-search-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-findall-v1-preservation.json").read_bytes()
        ).hexdigest()
        == eager_search["previous_receipt_sha256"]
    )
    eager_search_sources = eager_search["current_sources_sha256"]
    eager_search_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_findall_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert eager_search["added_corpus_sha256"] == {}
    assert set(eager_search_sources) == eager_search_changes | {
        "src/codeimpact/format_eager_search_evaluate.py",
    }
    assert (
        set(eager_search["changed_historical_sources"])
        == eager_search_changes
        == {
            path
            for path in eager_search_sources.keys() & findall_sources.keys()
            if eager_search_sources[path] != findall_sources[path]
        }
    )
    literal_escaping = json.loads(
        (ROOT / "benchmarks/format-literal-escaping-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-eager-search-v1-preservation.json").read_bytes()
        ).hexdigest()
        == literal_escaping["previous_receipt_sha256"]
    )
    literal_escaping_sources = literal_escaping["current_sources_sha256"]
    literal_escaping_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_eager_search_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert literal_escaping["added_corpus_sha256"] == {}
    assert set(literal_escaping_sources) == literal_escaping_changes | {
        "src/codeimpact/format_literal_escaping_evaluate.py",
    }
    assert (
        set(literal_escaping["changed_historical_sources"])
        == literal_escaping_changes
        == {
            path
            for path in literal_escaping_sources.keys() & eager_search_sources.keys()
            if literal_escaping_sources[path] != eager_search_sources[path]
        }
    )
    untyped_flags = json.loads(
        (ROOT / "benchmarks/format-untyped-flags-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-literal-escaping-v1-preservation.json").read_bytes()
        ).hexdigest()
        == untyped_flags["previous_receipt_sha256"]
    )
    untyped_flags_sources = untyped_flags["current_sources_sha256"]
    untyped_flags_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_literal_escaping_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert untyped_flags["added_corpus_sha256"] == {}
    assert set(untyped_flags_sources) == untyped_flags_changes | {
        "src/codeimpact/format_untyped_flags_evaluate.py",
    }
    assert (
        set(untyped_flags["changed_historical_sources"])
        == untyped_flags_changes
        == {
            path
            for path in untyped_flags_sources.keys() & literal_escaping_sources.keys()
            if untyped_flags_sources[path] != literal_escaping_sources[path]
        }
    )
    hyphenated_fields = json.loads(
        (ROOT / "benchmarks/format-hyphenated-fields-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-untyped-flags-v1-preservation.json").read_bytes()
        ).hexdigest()
        == hyphenated_fields["previous_receipt_sha256"]
    )
    hyphenated_sources = hyphenated_fields["current_sources_sha256"]
    hyphenated_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_untyped_flags_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert hyphenated_fields["added_corpus_sha256"] == {}
    assert set(hyphenated_sources) == hyphenated_changes | {
        "src/codeimpact/format_hyphenated_fields_evaluate.py",
    }
    assert (
        set(hyphenated_fields["changed_historical_sources"])
        == hyphenated_changes
        == {
            path
            for path in hyphenated_sources.keys() & untyped_flags_sources.keys()
            if hyphenated_sources[path] != untyped_flags_sources[path]
        }
    )
    hyphenated_typed = json.loads(
        (ROOT / "benchmarks/format-hyphenated-typed-captures-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-hyphenated-fields-v1-preservation.json").read_bytes()
        ).hexdigest()
        == hyphenated_typed["previous_receipt_sha256"]
    )
    hyphenated_typed_sources = hyphenated_typed["current_sources_sha256"]
    hyphenated_typed_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_hyphenated_fields_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert hyphenated_typed["added_corpus_sha256"] == {}
    assert set(hyphenated_typed_sources) == hyphenated_typed_changes | {
        "src/codeimpact/format_hyphenated_typed_evaluate.py",
    }
    assert (
        set(hyphenated_typed["changed_historical_sources"])
        == hyphenated_typed_changes
        == {
            path
            for path in hyphenated_typed_sources.keys() & hyphenated_sources.keys()
            if hyphenated_typed_sources[path] != hyphenated_sources[path]
        }
    )
    hyphenated_alignment = json.loads(
        (ROOT / "benchmarks/format-hyphenated-alignment-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-hyphenated-typed-captures-v1-preservation.json").read_bytes()
        ).hexdigest()
        == hyphenated_alignment["previous_receipt_sha256"]
    )
    hyphenated_alignment_sources = hyphenated_alignment["current_sources_sha256"]
    hyphenated_alignment_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_hyphenated_typed_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert hyphenated_alignment["added_corpus_sha256"] == {}
    assert set(hyphenated_alignment_sources) == hyphenated_alignment_changes | {
        "src/codeimpact/format_hyphenated_alignment_evaluate.py",
    }
    assert (
        set(hyphenated_alignment["changed_historical_sources"])
        == hyphenated_alignment_changes
        == {
            path
            for path in hyphenated_alignment_sources.keys() & hyphenated_typed_sources.keys()
            if hyphenated_alignment_sources[path] != hyphenated_typed_sources[path]
        }
    )
    guarded_writes = json.loads(
        (ROOT / "benchmarks/guarded-writes-v1-preservation.json").read_text()
    )
    assert (
        hashlib.sha256(
            (ROOT / "benchmarks/format-hyphenated-alignment-v1-preservation.json").read_bytes()
        ).hexdigest()
        == guarded_writes["previous_receipt_sha256"]
    )
    guarded_writes_sources = guarded_writes["current_sources_sha256"]
    guarded_writes_changes = {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/format_directives.py",
        "src/codeimpact/format_directives_evaluate.py",
        "src/codeimpact/format_hyphenated_alignment_evaluate.py",
        "src/codeimpact/fresh_evaluate.py",
    }
    assert guarded_writes["added_corpus_sha256"] == {}
    assert set(guarded_writes_sources) == guarded_writes_changes | {
        "src/codeimpact/guarded_writes_evaluate.py",
        "src/codeimpact/guarded_writes.py",
    }
    assert (
        set(guarded_writes["changed_historical_sources"])
        == guarded_writes_changes
        == {
            path
            for path in guarded_writes_sources.keys() & hyphenated_alignment_sources.keys()
            if guarded_writes_sources[path] != hyphenated_alignment_sources[path]
        }
    )
    extensions = (
        current,
        latest,
        descriptor,
        dispatch,
        tables,
        exports,
        params,
        v4,
        unittest,
        variadic,
        rows,
        reexports,
        cleanup,
        guard,
        finite,
        fixtures,
        runtime_imports,
        equality,
        factories,
        first_assertion,
        less_than,
        inequality,
        dictionary_inequality,
        parameterized,
        string_parameterized,
        raises_less_than,
        raises_greater_than,
        keyed_extrema,
        keyed_parameters,
        parameter_dictionary_equality,
        parameter_replace_equality,
        comparison_helper,
        dictionary_comparison_helper,
        namespace_callback,
        warning_callback,
        xml_successor,
        formatting,
        attr_prefix,
        text_formatting,
        selective_cdata,
        cdata_callback,
        postprocessor,
        usecwd,
        middle,
        registration,
        regex,
        tokens,
        helpers,
        pipelines,
        string_parts,
        adjacent,
        versioned,
        cli,
        curly_escape,
        directives,
        date_time,
        timezone,
        multi_date,
        legacy_datetime,
        plain_captures,
        repeated_captures,
        typed_captures,
        aligned_captures,
        fixed_point,
        deferred_match,
        findall,
        eager_search,
        literal_escaping,
        untyped_flags,
        hyphenated_fields,
        hyphenated_typed,
        hyphenated_alignment,
        guarded_writes,
    )
    filename = json.loads((ROOT / "benchmarks/filename-dispatch-v1-preservation.json").read_bytes())
    assert (
        filename["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/guarded-writes-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    prior_sources = dict(receipt["files_sha256"])
    for prior in extensions:
        prior_sources.update(prior["current_sources_sha256"])
    assert set(filename["previous_sources_sha256"]) == set(filename["changed_historical_sources"])
    for path, previous in filename["previous_sources_sha256"].items():
        if path in prior_sources:
            assert previous == prior_sources[path]
    fixture_boundary = json.loads(
        (ROOT / "benchmarks/descriptor-fixtures-v1-preservation.json").read_bytes()
    )
    assert (
        fixture_boundary["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/filename-dispatch-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert fixture_boundary["previous_sources_sha256"] == {
        path: filename["current_sources_sha256"][path]
        for path in fixture_boundary["changed_historical_sources"]
    }
    registration = json.loads(
        (ROOT / "benchmarks/cached-registration-v1-preservation.json").read_bytes()
    )
    assert (
        registration["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/descriptor-fixtures-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert registration["previous_sources_sha256"] == {
        path: fixture_boundary["current_sources_sha256"][path]
        for path in registration["changed_historical_sources"]
    }
    marks = json.loads((ROOT / "benchmarks/fixture-marks-v1-preservation.json").read_bytes())
    assert (
        marks["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/cached-registration-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    for prior in (filename, fixture_boundary, registration):
        prior_sources.update(prior["current_sources_sha256"])
    assert marks["previous_sources_sha256"] == {
        path: prior_sources[path] for path in marks["changed_historical_sources"]
    }
    receivers = json.loads(
        (ROOT / "benchmarks/fixture-receivers-v1-preservation.json").read_bytes()
    )
    assert (
        receivers["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/fixture-marks-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert receivers["previous_sources_sha256"] == {
        path: marks["current_sources_sha256"][path]
        for path in receivers["changed_historical_sources"]
    }
    settings_budget = json.loads(
        (ROOT / "benchmarks/settings-budget-v1-preservation.json").read_bytes()
    )
    assert (
        settings_budget["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/fixture-receivers-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert settings_budget["previous_sources_sha256"] == {
        path: receivers["current_sources_sha256"][path]
        for path in settings_budget["changed_historical_sources"]
    }
    streams = json.loads(
        (ROOT / "benchmarks/fixture-stream-budget-v1-preservation.json").read_bytes()
    )
    assert (
        streams["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/settings-budget-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert streams["previous_sources_sha256"] == {
        path: settings_budget["current_sources_sha256"][path]
        for path in streams["changed_historical_sources"]
    }
    fresh = json.loads((ROOT / "benchmarks/fresh-method-budget-v1-preservation.json").read_bytes())
    assert (
        fresh["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/fixture-stream-budget-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert fresh["previous_sources_sha256"] == {
        path: streams["current_sources_sha256"][path]
        for path in fresh["changed_historical_sources"]
    }
    generator = json.loads(
        (ROOT / "benchmarks/consumed-generator-v1-preservation.json").read_bytes()
    )
    assert (
        generator["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/fresh-method-budget-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert generator["previous_sources_sha256"] == {
        path: fresh["current_sources_sha256"][path]
        for path in generator["changed_historical_sources"]
    }
    outer = json.loads((ROOT / "benchmarks/outer-generator-v1-preservation.json").read_bytes())
    assert (
        outer["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/consumed-generator-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert outer["previous_sources_sha256"] == {
        path: generator["current_sources_sha256"][path]
        for path in outer["changed_historical_sources"]
    }
    inner = json.loads((ROOT / "benchmarks/inner-generator-v1-preservation.json").read_bytes())
    assert (
        inner["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/outer-generator-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert inner["previous_sources_sha256"] == {
        path: outer["current_sources_sha256"][path] for path in inner["changed_historical_sources"]
    }
    lexer = json.loads((ROOT / "benchmarks/lexer-rule-v1-preservation.json").read_bytes())
    assert (
        lexer["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/inner-generator-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert lexer["previous_sources_sha256"] == {
        path: inner["current_sources_sha256"][path] for path in lexer["changed_historical_sources"]
    }
    assert (
        lexer["current_sources_sha256"]["scripts/frozen_v8/inner_generator_analyzer.py"]
        == inner["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    split = json.loads((ROOT / "benchmarks/split-registration-v1-preservation.json").read_bytes())
    assert (
        split["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/lexer-rule-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert split["previous_sources_sha256"] == {
        path: lexer["current_sources_sha256"][path] for path in split["changed_historical_sources"]
    }
    assert (
        split["current_sources_sha256"]["scripts/frozen_v8/lexer_rule_analyzer.py"]
        == lexer["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    eager = json.loads((ROOT / "benchmarks/eager-sql-v1-preservation.json").read_bytes())
    assert (
        eager["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/split-registration-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert eager["previous_sources_sha256"] == {
        path: split["current_sources_sha256"][path] for path in eager["changed_historical_sources"]
    }
    assert (
        eager["current_sources_sha256"]["scripts/frozen_v8/split_registration_analyzer.py"]
        == split["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    joined = json.loads((ROOT / "benchmarks/joined-sql-v1-preservation.json").read_bytes())
    assert (
        joined["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/eager-sql-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert joined["previous_sources_sha256"] == {
        path: eager["current_sources_sha256"][path] for path in joined["changed_historical_sources"]
    }
    assert (
        joined["current_sources_sha256"]["scripts/frozen_v8/eager_sql.py"]
        == eager["current_sources_sha256"]["src/codeimpact/eager_sql.py"]
    )
    local = json.loads((ROOT / "benchmarks/local-receiver-v1-preservation.json").read_bytes())
    assert (
        local["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/joined-sql-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert local["previous_sources_sha256"] == {
        path: joined["current_sources_sha256"][path] for path in local["changed_historical_sources"]
    }
    assert (
        local["current_sources_sha256"]["scripts/frozen_v8/joined_sql_analyzer.py"]
        == joined["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    alias = json.loads((ROOT / "benchmarks/bound-alias-v1-preservation.json").read_bytes())
    assert (
        alias["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/local-receiver-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert alias["previous_sources_sha256"] == {
        path: local["current_sources_sha256"][path] for path in alias["changed_historical_sources"]
    }
    assert (
        alias["current_sources_sha256"]["scripts/frozen_v8/local_receivers.py"]
        == local["current_sources_sha256"]["src/codeimpact/local_receivers.py"]
    )
    package = json.loads((ROOT / "benchmarks/package-method-v1-preservation.json").read_bytes())
    assert (
        package["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/bound-alias-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    previous = local["current_sources_sha256"] | alias["current_sources_sha256"]
    assert package["previous_sources_sha256"] == {
        path: previous[path] for path in package["changed_historical_sources"]
    }
    assert (
        package["current_sources_sha256"]["scripts/frozen_v8/bound_alias_analyzer.py"]
        == previous["src/codeimpact/analyzer.py"]
    )
    fixture = json.loads((ROOT / "benchmarks/module-fixture-v1-preservation.json").read_bytes())
    assert (
        fixture["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/package-method-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert fixture["previous_sources_sha256"] == {
        path: package["current_sources_sha256"][path]
        for path in fixture["changed_historical_sources"]
    }
    assert (
        fixture["current_sources_sha256"]["scripts/frozen_v8/package_methods.py"]
        == package["current_sources_sha256"]["src/codeimpact/package_methods.py"]
    )
    exports = json.loads((ROOT / "benchmarks/export-list-v1-preservation.json").read_bytes())
    assert (
        exports["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/module-fixture-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert exports["previous_sources_sha256"] == {
        path: fixture["current_sources_sha256"][path]
        for path in exports["changed_historical_sources"]
    }
    assert (
        exports["current_sources_sha256"]["scripts/frozen_v8/module_fixture_analyzer.py"]
        == fixture["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    membership = json.loads(
        (ROOT / "benchmarks/export-membership-v1-preservation.json").read_bytes()
    )
    assert (
        membership["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/export-list-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert membership["previous_sources_sha256"] == {
        path: exports["current_sources_sha256"][path]
        for path in membership["changed_historical_sources"]
    }
    assert (
        membership["current_sources_sha256"]["scripts/frozen_v8/export_list_analyzer.py"]
        == exports["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    loop = json.loads((ROOT / "benchmarks/export-loop-v1-preservation.json").read_bytes())
    assert (
        loop["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/export-membership-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert loop["previous_sources_sha256"] == {
        path: membership["current_sources_sha256"][path]
        for path in loop["changed_historical_sources"]
    }
    assert (
        loop["current_sources_sha256"]["scripts/frozen_v8/export_membership_analyzer.py"]
        == membership["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    export_equality = json.loads(
        (ROOT / "benchmarks/export-equality-v1-preservation.json").read_bytes()
    )
    assert (
        export_equality["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/export-loop-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert export_equality["previous_sources_sha256"] == {
        path: loop["current_sources_sha256"][path]
        for path in export_equality["changed_historical_sources"]
    }
    assert (
        export_equality["current_sources_sha256"]["scripts/frozen_v8/export_loop_analyzer.py"]
        == loop["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    instances = json.loads(
        (ROOT / "benchmarks/fixture-instances-v1-preservation.json").read_bytes()
    )
    assert (
        instances["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/export-equality-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert instances["previous_sources_sha256"] == {
        path: export_equality["current_sources_sha256"][path]
        for path in instances["changed_historical_sources"]
    }
    assert (
        instances["current_sources_sha256"]["scripts/frozen_v8/export_equality_analyzer.py"]
        == export_equality["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    members = json.loads((ROOT / "benchmarks/inherited-members-v1-preservation.json").read_bytes())
    assert (
        members["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/fixture-instances-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert members["previous_sources_sha256"] == {
        path: instances["current_sources_sha256"][path]
        for path in members["changed_historical_sources"]
    }
    assert (
        members["current_sources_sha256"]["scripts/frozen_v8/fixture_instances_analyzer.py"]
        == instances["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    construction = json.loads(
        (ROOT / "benchmarks/construction-members-v1-preservation.json").read_bytes()
    )
    assert (
        construction["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/inherited-members-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert construction["previous_sources_sha256"] == {
        path: members["current_sources_sha256"][path]
        for path in construction["changed_historical_sources"]
    }
    assert (
        construction["current_sources_sha256"]["scripts/frozen_v8/inherited_members_analyzer.py"]
        == members["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    local_class = json.loads(
        (ROOT / "benchmarks/local-class-members-v1-preservation.json").read_bytes()
    )
    assert (
        local_class["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/construction-members-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert local_class["previous_sources_sha256"] == {
        path: construction["current_sources_sha256"][path]
        for path in local_class["changed_historical_sources"]
    }
    assert (
        local_class["current_sources_sha256"]["scripts/frozen_v8/construction_members_analyzer.py"]
        == construction["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    setup = json.loads((ROOT / "benchmarks/setup-properties-v1-preservation.json").read_bytes())
    assert (
        setup["previous_receipt_sha256"]
        == hashlib.sha256(
            (ROOT / "benchmarks/local-class-members-v1-preservation.json").read_bytes()
        ).hexdigest()
    )
    assert setup["previous_sources_sha256"] == {
        path: local_class["current_sources_sha256"][path]
        for path in setup["changed_historical_sources"]
    }
    assert (
        setup["current_sources_sha256"]["scripts/frozen_v8/local_class_members_analyzer.py"]
        == local_class["current_sources_sha256"]["src/codeimpact/analyzer.py"]
    )
    extensions = (
        *extensions,
        filename,
        fixture_boundary,
        registration,
        marks,
        receivers,
        settings_budget,
        streams,
        fresh,
        generator,
        outer,
        inner,
        lexer,
        split,
        eager,
        joined,
        local,
        alias,
        package,
        fixture,
        exports,
        membership,
        loop,
        export_equality,
        instances,
        members,
        construction,
        local_class,
        setup,
    )
    assert corpus == historical.union(*(r["added_corpus_sha256"] for r in extensions))
    assert CURRENT_SOURCES <= params["current_sources_sha256"].keys()
    assert set(current["current_sources_sha256"]) == {
        p for p in receipt["files_sha256"] if p.startswith("src/")
    } | {"src/codeimpact/discovery.py"}
    assert set(current["changed_historical_sources"]) == {
        "src/codeimpact/analyzer.py",
        "src/codeimpact/corpus.py",
        "src/codeimpact/fresh_evaluate.py",
        "src/codeimpact/holdout_evaluate.py",
        "src/codeimpact/real_evaluate.py",
    }
    source_inventories = [
        receipt["files_sha256"],
        *(r["current_sources_sha256"] for r in extensions),
    ]
    for i, hashes in enumerate(source_inventories):
        superseded = {p for r in extensions[i:] for p in r["changed_historical_sources"]}
        for path, expected in hashes.items():
            if path not in superseded:
                assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    for receipt in extensions:
        for path, expected in receipt["added_corpus_sha256"].items():
            assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
