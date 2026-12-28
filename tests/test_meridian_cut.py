"""Literal guard dominance must survive independent reconstruction and falsification."""

import copy
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def package_path(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


PANEL = Path(__file__).resolve().parents[1] / "datasets/prism-v1"
TEST = "test_cost.py::test_price"


def numeric(head):
    return {
        "prices.py": (
            "def rate(grams):\n"
            "    grams = int(grams * 5 + 10)\n"
            "    if not 0 < grams < (1 << 12):\n"
            "        raise ValueError('range')\n"
            f"    return grams * {3 if head else 2}\n"
        ),
        "test_cost.py": (
            "import pytest\nfrom prices import rate as quote\n"
            "def test_price():\n"
            "    x = -2\n"
            "    with pytest.raises(ValueError):\n"
            "        quote(x)\n" + ("def test_live():\n    quote(10)\n" if head else "")
        ),
    }


def forwarded(head):
    return {
        "prices/__init__.py": (
            "def rate(cost, currency):\n"
            "    if currency == 'euro':\n"
            f"        return cost * {3 if head else 2}\n"
            "    return cost\n"
            "def offer(value, unit=None):\n"
            "    if value:\n"
            "        return rate(value, unit)\n"
            "    return rate(value, currency=unit)\n"
        ),
        "test_cost.py": (
            "import prices as store\n"
            "def test_price():\n"
            "    assert store.offer(10) == 10\n"
            "    assert store.offer(0, unit=None) == 0\n"
            "def test_live():\n"
            "    store.offer(100, 'euro')\n"
        ),
    }


def history(build, *, reverse=False):
    from scripts import atlas_engine, check_prism, http_dispatch
    from scripts.scope_study import ranges

    base, head = build(False), build(True)
    if reverse:
        base = dict(reversed(base.items()))
        head = dict(reversed(head.items()))
    pair = AnalysisRequest(base={"files": base}, head={"files": head})
    report = analyze(pair)
    witnesses = http_dispatch.witnesses(report)
    tests = tuple(sorted(n.id for n in report.nodes if n.kind == "test"))
    old = atlas_engine.Parent(
        tuple(r.symbol for r in report.recommendations),
        {s: w["kind"] for s, w in witnesses.items()},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        {},
        (),
        witnesses,
    )
    return pair, old, tests, check_prism.authored_runner(pair)


def candidates(inputs, *, cold=False):
    from scripts import meridian_cut, meridian_cut_check
    from scripts.atlas_core import Context, check_sites

    pair, old, tests, args = inputs
    rows = meridian_cut.infer(pair, old, tests, set(old.order), cold=cold, **args)
    for sid, row in rows.items():
        assert row["kind"] == "guard-dominance" and row["action"] == "remove"
        check_sites(Context(pair), sid, {**row, "action": "exclude"})
        meridian_cut_check.verify(pair, old, sid, row, **args)
    return rows


@pytest.mark.parametrize("build", [numeric, forwarded])
def test_single_or_forwarded_guard(build):
    inputs = history(build)
    assert TEST in inputs[1].order
    rows = candidates(inputs)
    assert list(rows) == [TEST]
    assert rows == candidates(history(build, reverse=True), cold=True)
    assert rows[TEST]["before"]["target"] == rows[TEST]["after"]["target"]
    for side in ("before", "after"):
        phases = [s["phase"] for s in rows[TEST][side]["steps"]]
        assert {"invocation", "guard", "argument", "bypass", "operation"} <= set(phases)


@pytest.mark.parametrize(
    "build,filename,old,new",
    [
        (numeric, "test_cost.py", "x = -2", "x = 1"),
        (numeric, "test_cost.py", "x = -2", "x = unknown"),
        (numeric, "test_cost.py", "quote(x)", "quote(x)\n    test_live.index = 1"),
        (numeric, "test_cost.py", "quote(x)", "quote(x)\n    quote(9)"),
        (numeric, "test_cost.py", "quote(x)", "quote(x)\n    open('prices.py').read()"),
        (numeric, "test_cost.py", "quote(x)", "quote(x)\n    assert quote.__code__"),
        (numeric, "test_cost.py", "x = -2", "x = -2\n    x += 100"),
        (numeric, "test_cost.py", "def test_price", "quote = replacement\ndef test_price"),
        (numeric, "prices.py", "grams * 5", "grams * 4"),
        (numeric, "prices.py", "raise ValueError('range')", "pass"),
        (numeric, "prices.py", "1 << 12", "1 << 500000000"),
        (numeric, "prices.py", "def rate", "int = helper\ndef rate"),
        (numeric, "prices.py", "def rate", "@record\ndef rate"),
        (forwarded, "test_cost.py", "unit=None", "unit='euro'"),
        (forwarded, "test_cost.py", "unit=None", "unit=flag"),
        (forwarded, "test_cost.py", "assert store.offer(10)", "assert store.offer(10, 'euro')"),
        (forwarded, "test_cost.py", "== 10", "== 10\n    store.rate(7, 'euro')"),
        (forwarded, "test_cost.py", "== 10", "== 10\n    store.rate.flag = 1"),
        (forwarded, "prices/__init__.py", "currency=unit", "currency='euro'"),
        (forwarded, "prices/__init__.py", "if value:", "unit = 'euro'\n    if value:"),
        (forwarded, "prices/__init__.py", "if value:", "for unit in ('euro',):"),
        (forwarded, "prices/__init__.py", "if value:", "globals().update()\n    if value:"),
        (forwarded, "prices/__init__.py", "if currency", "rate(1, 'euro')\n    if currency"),
    ],
)
def test_any_other_observation_or_invalidated_guard_retains(build, filename, old, new):
    def modified(head):
        files = build(head)
        assert old in files[filename]
        files[filename] = files[filename].replace(old, new)
        return files

    assert TEST not in candidates(history(modified))


def test_one_revision_is_insufficient():
    def changed(head):
        files = numeric(head)
        if head:
            files["prices.py"] = files["prices.py"].replace("* 5", "* 4")
        return files

    assert TEST not in candidates(history(changed))


def test_runner_and_ownership_are_required():
    from scripts import meridian_cut_check

    args = history(numeric)
    record = candidates(args)[TEST]
    args[-1]["revisions"]["base"]["raw_commit_base64"] = ""
    assert not candidates(args)
    with pytest.raises(ValueError):
        meridian_cut_check.verify(*args[:2], TEST, record, **args[-1])

    def extra(head):
        return {**numeric(head), "conftest.py": "def setup_function(): pass\n"}

    assert not candidates(history(extra))


@pytest.mark.parametrize(
    "field", ["site", "symbol", "detail", "phase", "drop", "duplicate", "swap"]
)
def test_detached_events_are_rejected(field):
    from scripts import meridian_cut_check

    args = history(forwarded)
    proof = copy.deepcopy(candidates(args)[TEST])
    events = proof["before"]["steps"]
    if field == "drop":
        events.pop(1)
    elif field == "duplicate":
        events.insert(2, events[1])
    elif field == "swap":
        events[1], events[2] = events[2], events[1]
    else:
        step = next(e for e in events if e["phase"] == "argument")
        step[field] = [1, 0, 2, 10] if field == "site" else "forged"
    with pytest.raises(ValueError):
        meridian_cut_check.verify(*args[:2], TEST, proof, **args[-1])


@pytest.mark.parametrize(
    "case,expected",
    [
        (
            "prism_008",
            {
                "tests/test_setctime.py::test_timestamp_exceeds_lower_bound",
                "tests/test_setctime.py::test_timestamp_exceeds_upper_bound",
            },
        ),
        ("prism_277", {"tests/test_jsoncli.py::test_set_value"}),
    ],
)
def test_bilateral_project_routes(case, expected):
    from scripts import prism_inputs

    raw = json.loads((PANEL / "screen" / (case + ".json")).read_bytes())
    pair = AnalysisRequest.model_validate(raw["inputs"])
    previous = json.loads((PANEL / "fresh-first.json").read_bytes())["cases"][case]
    old, tests, _, args = prism_inputs.inputs(previous["reference"], {"capture": raw})
    args.pop("previous")
    inputs = pair, old, tests, args
    assert expected <= set(previous["orders"]["combined"])
    rows = candidates(inputs)
    assert rows.keys() == expected
    assert candidates(inputs, cold=True) == rows


@pytest.mark.parametrize(
    "head_statement",
    [
        "break",  # ast.parse accepts it. Import would fail outside a loop.
        "yield 12",  # call now creates a generator
        "return globals()['counter']",
        "int = lambda _: 4096",
        "continue",
    ],
)
def test_an_unreachable_statement_can_still_change_ownership(head_statement):
    def changed(head):
        case = numeric(head)
        if head:
            case["prices.py"] = case["prices.py"].replace("return grams * 3", head_statement)
        return case

    assert TEST not in candidates(history(changed))


def test_no_inference_state_in_reconstruction(monkeypatch):
    from scripts import meridian_cut, meridian_cut_check

    args = history(numeric)
    record = candidates(args)[TEST]

    def forbidden(*_args, **_kwargs):
        raise AssertionError("checker consulted candidate state")

    for key in ("infer", "_side", "_startup", "_consumer", "_range", "_bind"):
        monkeypatch.setattr(meridian_cut, key, forbidden)
    meridian_cut_check.verify(*args[:2], TEST, record, **args[-1])


@pytest.mark.parametrize(
    "defect", ["old_edge", "old_bound", "revision", "guard", "commit", "order"]
)
def test_unverified_prior_and_sites_fail_closed(defect):
    from scripts import meridian_cut_check

    args = history(numeric)
    pair, old, _, kwargs = args
    record = candidates(args)[TEST]
    key = old.witnesses[TEST]["evidence_edges"][0]
    if defect == "old_edge":
        old.edges[key][3][0][0] += 1
    elif defect == "old_bound":
        next(c for c in old.changes if c["symbol"] == "prices.py::rate")["before"]["line"] = 12
    elif defect == "revision":
        record["after"]["revision"] = record["before"]["revision"]
    elif defect == "guard":
        record["before"]["cut"] = "selector"
    elif defect == "order":
        old.witnesses[TEST]["evidence_path"].reverse()
    else:
        pair.head.files["prices.py"] = pair.head.files["prices.py"].replace(
            "grams * 3", "grams * 4"
        )
        from scripts import check_prism

        kwargs = check_prism.authored_runner(pair)
    with pytest.raises(ValueError):
        meridian_cut_check.verify(pair, old, TEST, record, **kwargs)


def test_complete_extra_inventory():
    from scripts import meridian_cut_inventory

    inventory = meridian_cut_inventory.build()
    assert inventory == json.loads((PANEL.parent / "meridian-v1" / "extras.json").read_bytes())


@pytest.mark.parametrize(
    "statement",
    [
        "quote(\n            x\n        )",
        "quote(x); quote(x)",
    ],
)
def test_origin_graph_line_intervals_and_all_column_distinct_sites(statement):
    def wrapped(head):
        source = numeric(head)
        source["test_cost.py"] = source["test_cost.py"].replace(
            "        quote(x)", "        " + statement
        )
        return source

    inputs = history(wrapped)
    if ";" in statement:
        # Multiple statements inside the expected-exception block remain unsupported.
        assert TEST not in candidates(inputs)
    else:
        assert TEST in candidates(inputs)


def test_shared_prior_line_still_requires_both_call_sites():
    def tied(head):
        source = forwarded(head)
        source["test_cost.py"] = source["test_cost.py"].replace(
            "assert store.offer(10) == 10", "assert store.offer(10) == store.offer(10)"
        )
        return source

    proof = candidates(history(tied))[TEST]
    calls = [s for s in proof["before"]["steps"] if s["phase"] == "invocation"]
    assert len(calls) == 5 and calls[0]["site"] != calls[1]["site"]


def test_non_integer_shift_operand_does_not_prove_the_rejection():
    def invalid(head):
        source = numeric(head)
        source["prices.py"] = source["prices.py"].replace("1 << 12", "1.0 << 12")
        return source

    assert not candidates(history(invalid))


@pytest.mark.parametrize(
    "security",
    [
        "setup(entry_points={'pytest11': ['plugin=prices']})\n",
        "setup(**options)\n",
        "setup(entry_points=choose_plugins())\n",
    ],
)
def test_unverified_project_registration_remains_visible(security):
    def plugin(head):
        return {**numeric(head), "setup.py": security}

    assert not candidates(history(plugin))


def test_move_and_rename_both_formals_and_file():
    def moved(head):
        renamed = {}
        for path, text in forwarded(head).items():
            path = path.replace("prices/", "rules/").replace("test_cost.py", "qa/test_distance.py")
            for a, b in [
                ("prices", "rules"),
                ("store", "convert"),
                ("currency", "units"),
                ("euro", "fathoms"),
                ("offer", "distance"),
                ("rate", "adjust"),
                ("test_price", "test_roundtrip"),
            ]:
                text = text.replace(a, b)
            renamed[path] = "# Local notes do not affect ownership.\n" + text
        return renamed

    assert list(candidates(history(moved, reverse=True))) == ["qa/test_distance.py::test_roundtrip"]


@pytest.mark.parametrize("build", [numeric, forwarded])
def test_no_new_unsupported_selection_on_missing_runner(build):
    from scripts import meridian_cut

    pair, old, tests, _ = history(build)
    assert not meridian_cut.infer(pair, old, tests, set(old.order))


def test_conflicting_source_encoding_changes_string_identity():
    def files(head):
        return {
            "test_cost.py": "# coding: latin-1\nfrom prices import rate\n"
            'def test_price():\n    assert rate("é") == 1\n',
            "prices.py": 'def rate(n):\n    if n == "Ã©":\n'
            f"        return {1 + head}\n    return 0\n",
        }

    assert not candidates(history(files))


@pytest.mark.parametrize("modified", [False, True])
def test_verifier_vetoes_an_unknown_coding_cookie(modified):
    from scripts import meridian_cut_check

    inputs = history(forwarded)
    claim = candidates(inputs)[TEST]

    def files(head):
        src = forwarded(head)
        if head == modified:
            src["test_cost.py"] = "# coding=custom-target\n" + src["test_cost.py"]
        return src

    pair, old, _, kwargs = history(files)
    with pytest.raises(ValueError, match="encoding"):
        meridian_cut_check.verify(pair, old, TEST, claim, **kwargs)


def test_forbidden_attribute_write_in_bypassed_branch_prevents_import():
    def files(head):
        data = numeric(head)
        if head:
            data["prices.py"] = data["prices.py"].replace("return grams * 3", "grams.__debug__ = 4")
        return data

    assert not candidates(history(files))
