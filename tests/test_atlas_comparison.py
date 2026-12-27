"""Authored source for the read-only review illustration. No upstream code runs."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "courier/rates.py": """def quote(service):
    if service == "express":
        return 12
    return 4


def region():
    return "local"
""",
    "courier/plugin.py": """import pytest
from courier.rates import quote

@pytest.fixture
def rate_for():
    def price(service):
        return quote(service)
    return price
""",
    "tests/test_requests.py": """def test_express_rate(rate_for):
    assert rate_for("express") > 0


def test_dynamic_rate(request):
    price = request.getfixturevalue("rate_for")
    assert price("express") < 25


def test_scheduled_rate(rate_for, queue):
    queue.submit(rate_for, "express")
""",
    "tests/test_rates.py": """import courier.rates as rates


def test_quote_is_callable():
    fetch = rates.quote
    assert callable(fetch)


def test_standard_rate():
    fetch = rates.quote
    assert fetch("standard") == 4


def test_express_invoice():
    price = rates.quote
    assert price("express") < 25


def test_configured_service(options):
    assert rates.quote(options.service) > 0
""",
}
SOURCE = "courier/rates.py"


def base():
    pair = AnalysisRequest.model_validate(
        dict(
            base=dict(files=FILES),
            head=dict(files=FILES | {SOURCE: FILES[SOURCE].replace("return 12", "return 18")}),
        )
    )
    return pair, analyze(pair)


TEST = "tests/test_requests.py::test_express_rate"
QUOTE = "courier/rates.py::quote"
PRICE = "courier/plugin.py::rate_for.price"
FIXTURE = "courier/plugin.py::rate_for"
KNOWN = "tests/test_rates.py::test_express_invoice"
REMOVED = "tests/test_rates.py::test_standard_rate"


def event(symbol, phase, line, detail):
    value = FILES[symbol.split("::")[0]].splitlines()[line - 1]
    return dict(
        symbol=symbol,
        phase=phase,
        site=[line, len(value) - len(value.lstrip()), line, len(value)],
        detail=detail,
    )


def example():
    """Deliberately authored decisions illustrate the UI, never evaluated as measurements."""
    from scripts.http_dispatch import witnesses
    from scripts.scope_study import ranges

    pair, report = base()
    parent = witnesses(report)
    labels = {n.id: "uncertain" for n in report.nodes if n.kind == "test"}
    dynamic = "tests/test_requests.py::test_dynamic_rate"
    other = "tests/test_rates.py::test_quote_is_callable"
    labels.update(
        {
            TEST: "affected",
            KNOWN: "affected",
            REMOVED: "unaffected",
            other: "unaffected",
            dynamic: "affected",
        }
    )
    old = dict(
        repository="example/courier",
        population="illustration",
        labels=labels,
        direct=[],
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        changes=[c.model_dump(mode="json") for c in report.changes],
        orders={"combined": list(parent)},
        witnesses=parent,
        categories={"combined": {sid: w["kind"] for sid, w in parent.items()}},
        edges=ranges(report.edges),
        decisions={
            TEST: dict(
                action="retain",
                kind="fixture",
                reason="The fixture provider has no verified activation.",
            )
        },
    )
    proof = {}
    why = {}

    def note(sid, reason, message):
        proof[sid] = dict(action="retain", kind="prerequisite", reason=reason, assumptions=[])
        why[sid] = message

    note(
        dynamic,
        "Dynamic fixture lookup has no delivery proof.",
        "The dynamic request names the pricing fixture and calls its returned function "
        "with express service.",
    )
    note(
        other,
        "The module import remains a possible dependency.",
        "The test checks that the stored function is callable without invoking it.",
    )
    note(
        "tests/test_requests.py::test_scheduled_rate",
        "No callback delivery is recorded.",
        "Queue scheduling depends on the runner environment.",
    )
    note(
        "tests/test_rates.py::test_configured_service",
        "The fixture value is unavailable.",
        "The service option can select either branch.",
    )

    def trace(test, action, reason, steps):
        side = dict(
            target=QUOTE,
            steps=steps
            + [
                dict(
                    symbol=QUOTE,
                    phase="operation",
                    detail="The edited express price."
                    if action == "exclude"
                    else "Evaluate the express price before returning.",
                    site=[3, 15, 3, 17],
                )
            ],
            expression=[3, 15, 3, 17],
        )
        proof[test] = dict(
            action=action,
            kind="fixture" if test == TEST else "guard",
            reason=reason,
            assumptions=["pytest-explicit-v1"] if test == TEST else [],
            before=side,
            after=deepcopy(side),
        )
        why[test] = reason

    trace(
        TEST,
        "add",
        "The test calls the fixture’s returned function with express service.",
        [
            event(TEST, "test", 1, "The test requests a pricing function."),
            event(FIXTURE, "plugin", 4, "The scenario loads courier.plugin explicitly."),
            event(FIXTURE, "fixture", 5, "Bind the requested rate_for fixture."),
            event(FIXTURE, "return", 8, "Return the pricing closure without calling it."),
            event(TEST, "invocation", 2, "Pass express to the returned function."),
            event(PRICE, "invocation", 7, "Forward service to the imported quote function."),
            event(QUOTE, "guard", 2, "The express branch is taken."),
        ],
    )
    trace(
        KNOWN,
        "upgrade",
        "The local price alias reaches the changed express branch.",
        [
            event(KNOWN, "test", 14, "The test checks the invoice."),
            event(KNOWN, "binding", 15, "Bind price to the imported quote function."),
            event(KNOWN, "invocation", 16, "Request express delivery."),
            event(QUOTE, "guard", 2, "The service matches the guard."),
        ],
    )
    trace(
        REMOVED,
        "exclude",
        "Standard service skips the changed rate. The module only declares functions.",
        [
            event(REMOVED, "test", 9, "The test checks standard delivery."),
            event(REMOVED, "binding", 10, "Bind fetch to quote."),
            event(REMOVED, "invocation", 11, "Pass standard service."),
            event(
                QUOTE,
                "bypass",
                2,
                "The express guard is false. No fixture or import invokes this branch.",
            ),
        ],
    )
    case = old | dict(
        orders=dict(
            safe_runner=list(parent),
            conditional=[TEST, KNOWN] + [s for s in parent if s not in {KNOWN, REMOVED}],
        ),
        decisions=proof,
    )
    return ("parcel_rates", case, old, pair, "conditional", why.get)


@pytest.fixture
def export(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import export_atlas_comparison

    return export_atlas_comparison


def test_example_is_reproducible_and_distinguishes_roles(export):
    args = example()
    value = export.envelope(export.project(*args), "unchanged", "all")
    assert value == json.loads((ROOT / "web/src/atlas-example.json").read_bytes())
    rows = {r["test"]: r for r in value["study"]["rows"]}
    assert rows[TEST]["reference"]["rank"] is None and rows[TEST]["rank"] == 1
    assert rows[REMOVED]["rank"] is None and rows[REMOVED]["reference"]["witness"]
    assert rows[KNOWN]["proof"]["action"] == "upgrade"
    assert rows[TEST]["proof"]["head"][-1]["snippet"].endswith("18")
    assert rows[TEST]["proof"]["base"][-1]["snippet"].endswith("12")


@pytest.mark.parametrize(
    "fault",
    [
        "source",
        "reorder",
        "assumption",
        "fabricate",
        "outside",
        "swapped",
        "identity",
        "expression",
        "detached",
        "label",
        "alias",
        "extra",
        "one-sided",
        "duplicate",
    ],
)
def test_does_not_export_detached_proof(export, fault):
    args = example()
    _, c, p, pair, _, _ = args
    d = c["decisions"][TEST]
    steps = d["before"]["steps"]
    if fault == "source":
        pair.head.files[SOURCE] += "x"
    if fault == "reorder":
        steps.reverse()
    if fault == "assumption":
        d["assumptions"] = ["forged"]
    if fault == "fabricate":
        steps[1]["phase"] = "scheduled"
    if fault == "outside":
        steps[1]["site"][3] = 10000
    if fault == "swapped":
        steps[0]["symbol"] = KNOWN
    if fault == "identity":
        c["orders"]["safe_runner"].reverse()
    if fault == "expression":
        d["before"]["expression"][3] = 16
    if fault == "detached":
        del c["decisions"][TEST]
    if fault == "label":
        c["labels"] = dict(p["labels"]) | {TEST: "uncertain"}
    if fault == "alias":
        steps[2]["symbol"] = QUOTE
    if fault == "extra":
        p["witnesses"][TEST] = p["witnesses"][KNOWN]
    if fault == "one-sided":
        del d["after"]
    if fault == "duplicate":
        c["orders"]["conditional"].append(TEST)
    with pytest.raises((ValueError, KeyError)):
        export.project(*args)


def test_arms_reuse_revision_indexes_only_inside_one_pair(export, monkeypatch):
    """Preparing three arms does not pay for six identical source parses."""
    cid, case, prior, pair, _, rationale = example()
    from scripts import atlas_inputs

    monkeypatch.setattr(atlas_inputs, "snapshots", lambda key: pair)
    monkeypatch.setattr(atlas_inputs, "reference", lambda key, row: prior)
    monkeypatch.setattr(atlas_inputs, "rationale", lambda key, sid: rationale(sid))
    parser = export.lifecycle.build_index
    calls = []

    def observe(snapshot):
        calls.append(id(snapshot))
        return parser(snapshot)

    monkeypatch.setattr(export.lifecycle, "build_index", observe)
    prior["categories"] = {"combined": {sid: w["kind"] for sid, w in prior["witnesses"].items()}}
    case["orders"]["combined"] = [s for s in prior["orders"]["combined"] if s != REMOVED]
    case["orders"]["ranking"] = list(reversed(case["orders"]["combined"]))
    rows = list(export.projections({cid: case}, export.ARMS))
    assert sorted(calls) == sorted((id(pair.base), id(pair.head)))
    for arm, item in zip(export.ARMS, rows, strict=True):
        assert item == export.project(cid, case, prior, pair, arm, rationale)
    pair.head.files[SOURCE] += " "
    with pytest.raises(ValueError):
        list(export.projections({cid: case}, export.ARMS))


def test_inherited_driver_cannot_be_attached_to_an_import(export):
    args = example()
    prior = args[2]
    prior["categories"] = {"combined": {sid: w["kind"] for sid, w in prior["witnesses"].items()}}
    prior["categories"]["combined"][REMOVED] = "conditional"
    with pytest.raises(ValueError):
        export.project(*args)


def test_nonconditional_arm_keeps_actual_scenario_blocker(export):
    cid, case, prior, pair, _, rationale = example()
    case["orders"]["combined"] = [s for s in prior["orders"]["combined"] if s != REMOVED]
    args = (cid, case, prior, pair, "combined", rationale)
    projection = export.project(*args)
    caller = next(row for row in projection["rows"] if row["test"] == TEST)
    assert caller["rank"] is None and caller["proof"]["action"] == "retain"
    assert "pytest-explicit-v1" in caller["proof"]["reason"]
    assert not caller["proof"]["assumptions"]
    case["decisions"][TEST]["assumptions"] = ["unknown"]
    with pytest.raises(ValueError):
        export.project(*args)


def test_invalid_safety_withdrawals_cannot_inherit_previous_proofs(export):
    args = example()
    args[1]["invalid"] = {KNOWN: {"reason": "replacement blocked by earlier evaluation"}}
    with pytest.raises(ValueError, match="withdrawal"):
        export.project(*args)


@pytest.mark.parametrize(
    "fault", ["bypassed", "retained", "scenario", "decision", "repository", "pool"]
)
def test_proof_cannot_contradict_its_action_or_reference(export, fault):
    args = example()
    _, c, _, _, _, _ = args
    row = c["decisions"][TEST]
    if fault == "bypassed":
        row["before"]["steps"][-2]["phase"] = "bypass"
    if fault == "retained":
        c["decisions"][KNOWN]["action"] = "retain"
    if fault == "scenario":
        c["decisions"][REMOVED]["assumptions"] = ["pytest-explicit-v1"]
    if fault == "decision":
        c["decisions"][KNOWN] = {}
    if fault == "repository":
        c["repository"] = "other/project"
    if fault == "pool":
        c["population"] = "unrelated"
    with pytest.raises((ValueError, KeyError)):
        export.project(*args)


def test_an_authentic_driver_for_another_mechanism_is_not_an_activation(export):
    args = example()
    args[1]["decisions"][TEST]["assumptions"] = ["flask-registration-v1"]
    with pytest.raises(ValueError, match="scenario"):
        export.project(*args)
