"""Source-only counterexamples for the frozen lifecycle proof and its successor."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
SID = "test_harbor.py::test_signal"
TARGET = "radar.py::transmit"
IMPORTS = "from pytest import fixture\nfrom radar import transmit\n"
TARGET_SOURCE = "def transmit(active=True):\n return 31\n"
RETURNED = IMPORTS + "@fixture\ndef sender(): return transmit\n"


@pytest.fixture
def prove(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts.safeproof_flow import prove

    return prove


def sample(tests, lib=TARGET_SOURCE):
    return AnalysisRequest.model_validate(
        {
            rev: {"files": {"radar.py": lib.replace("31", token), "test_harbor.py": tests}}
            for rev, token in (("base", "31"), ("head", "410"))
        }
    )


DEVICE = """class Station:
 def __init__(self):
  self.__send = transmit
 def report(self):
  self.__send()
class Ship(Station):
 def relay(self):
  self.__send()
"""
SHIP = """from pytest import fixture
from radar import Ship
@fixture
def radio():
 return Ship()
def test_signal(radio):
 radio.relay()
"""


@pytest.mark.parametrize("owner", ["Station", "_Pier", "Tower"])
def test_private_storage_uses_lexical_class(prove, owner):
    lib = TARGET_SOURCE + DEVICE.replace("Station", owner)
    assert prove(sample(SHIP, lib), SID, TARGET)["action"] == "retain"
    inherited = SHIP.replace("radio.relay()", "radio.report()")
    assert prove(sample(inherited, lib), SID, TARGET)["action"] == "add"
    assert prove(sample(SHIP, lib.replace("__send", "send")), SID, TARGET)["action"] == "add"


def test_same_spelling_distinct_fields_on_one_receiver(prove):
    lib = TARGET_SOURCE + DEVICE.replace(
        " def relay", " def __init__(self):\n  super().__init__()\n  self.__send = None\n def relay"
    )
    inherited = SHIP.replace("radio.relay()", "radio.report()")
    assert prove(sample(inherited, lib), SID, TARGET)["action"] == "add"
    assert prove(sample(SHIP, lib), SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "device",
    [
        DEVICE.replace("class Ship", "class Station: pass\nclass Ship"),
        DEVICE.replace("Station):", "choose(Station)):"),
        DEVICE.replace(" def report", " @property\n def __send(self): return None\n def report"),
        DEVICE.replace(
            " def relay", " @property\n def _Station__send(self):return None\n def relay"
        ),
    ],
)
def test_uncertain_owner_or_descriptor_blocks_private_claim(prove, device):
    inherited = SHIP.replace("radio.relay()", "radio.report()")
    assert prove(sample(inherited, TARGET_SOURCE + device), SID, TARGET)["action"] == "retain"


RADIO = "@fixture(autouse=True)\ndef radio(): transmit()\n"
STOP = "@fixture(autouse=True)\ndef stop(): raise ValueError\n"
EMPTY = "def test_signal(): pass\n"


@pytest.mark.parametrize("reverse", [False, True])
def test_autouse_precedence_needs_dependency(prove, reverse):
    def check(first, second):
        fixtures = second + first if reverse else first + second
        return prove(sample(IMPORTS + fixtures + EMPTY), SID, TARGET)["action"]

    assert check(RADIO, STOP) == "retain"
    assert check(RADIO, STOP.replace("stop()", "stop(radio)")) == "add"
    assert check(RADIO.replace("radio()", "radio(stop)"), STOP) == "retain"
    assert check(RADIO, STOP.replace("raise ValueError", "pass")) == "add"


def test_autouse_dependencies_before_unrelated_requested_fixtures(prove):
    text = (
        IMPORTS
        + STOP.replace("stop()", "stop(radio)")
        + RADIO.replace("(autouse=True)", "")
        + "@fixture\ndef late(): raise ValueError\ndef test_signal(late): pass\n"
    )
    assert prove(sample(text), SID, TARGET)["action"] == "add"


def test_return_is_not_invocation_and_unrequested_sibling_cannot_block(prove):
    tests = (
        RETURNED
        + STOP.replace("(autouse=True)", "")
        + ("def test_signal(sender): sender()\ndef test_quiet(sender): return sender\n")
    )
    pair = sample(tests)
    assert prove(pair, SID, TARGET)["action"] == "add"
    assert prove(pair, "test_harbor.py::test_quiet", TARGET)["action"] == "retain"


def expression(source, arg):
    return sample(
        RETURNED + f"def test_signal(sender): sender({arg})\n",
        f"def transmit(active):\n return ({source})\n",
    )


@pytest.mark.parametrize(
    "source,truth",
    [
        ("active and 31", False),
        ("active or 31", True),
        ("31 if active else 0", False),
        ("0 if active else 31", True),
        ("(active or False) and 31", False),
        ("active and (31 if False else 1)", True),
        ("1 if active else (False or 31)", True),
        ("(active and 31,)", False),
        ("other(active or 31)", True),
        ("1 < 0 < 31", True),
        ("(lambda: 31)", True),
    ],
)
def test_skipped_or_deferred_expression_cannot_receive_operation(prove, source, truth):
    row = prove(expression(source, truth), SID, TARGET)
    assert row["action"] == "retain"
    assert "before" not in row and "after" not in row


@pytest.mark.parametrize(
    "source,truth",
    [
        ("31 and active", False),
        ("31 or active", True),
        ("active and\n    31", True),
        ("active or 31", False),
        ("31 if active else 0", True),
        ("0 if active else 31", False),
        ("0 if 31 else active", False),
        ("(active and True) and (31 if not False else 0)", True),
        ("active and ('é' if 31 else None)", True),
    ],
)
def test_evaluated_operand_has_exact_bilateral_source_span(prove, source, truth):
    from scripts.lifecycle_evidence import validate_sites

    pair = expression(source, truth)
    row = prove(pair, SID, TARGET)
    assert row["action"] == "add"
    validate_sites(pair, SID, row)
    for side, snapshot, token in (("before", pair.base, "31"), ("after", pair.head, "410")):
        terminal = row[side]["steps"][-1]
        start, col, end, stop = row[side]["expression"]
        assert terminal["site"] == ["radar.py", start, end]
        assert terminal["kind"] == "operation" and start == end
        assert (
            snapshot.files["radar.py"].splitlines()[start - 1].encode()[col:stop] == token.encode()
        )


def test_one_sided_short_circuit_declines_bilateral_proof(prove):
    pair = expression("active and 31", True)
    pair.head.files["test_harbor.py"] = pair.head.files["test_harbor.py"].replace("True", "False")
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "sid",
    [
        "tests/test_robokassa.py::test_generate_open_payment_link",
        "tests/test_robokassa.py::test_generate_subscription_link",
        "tests/test_robokassa.py::test_is_redirect_valid",
        "tests/test_robokassa.py::test_is_result_notification_valid",
        "tests/test_merchant.py::test_get_state_success",
        "tests/test_merchant.py::test_handle_result_error",
        "tests/test_merchant.py::test_parse_xml_fail",
    ],
)
def test_preserve_recorded_fixture_proofs(prove, sid):
    from scripts.lifecycle_evidence import validate_sites
    from scripts.lifecycle_flow import prove as previous

    capture = ROOT / "datasets/semantic-flow-v1/screen/sem_merchant.json"
    pair = AnalysisRequest.model_validate(json.loads(capture.read_text())["inputs"])
    target = "robokassa/merchant.py::OperationStateChecker.__init__"
    first, second = previous(pair, sid, target), prove(pair, sid, target)
    assert first["action"] == second["action"] == "add"
    validate_sites(pair, sid, second)
    for side in ("before", "after"):
        assert first[side]["trace"][:-1] == second[side]["trace"][:-1]
        assert second[side]["steps"][-1]["site"] == ["robokassa/merchant.py", 18, 18]


@pytest.mark.parametrize(
    "device",
    [
        DEVICE.replace("Ship(", "_Station("),
        "__source = transmit\n" + DEVICE.replace("= transmit", "= __source"),
    ],
)
def test_mangling_collision_or_unverified_global_cannot_supply_private_field(prove, device):
    inherited = SHIP.replace("radio.relay()", "radio.report()")
    if "_Station(" in device:
        inherited = inherited.replace("Ship", "_Station")
    assert prove(sample(inherited, TARGET_SOURCE + device), SID, TARGET)["action"] == "retain"


def test_private_parameter_cannot_bind_unmangled_keyword(prove):
    caller = SHIP.replace("radio.relay()", "radio.report(__name=True)")
    lib = DEVICE.replace("report(self)", "report(self, __name)")
    assert prove(sample(caller, TARGET_SOURCE + lib), SID, TARGET)["action"] == "retain"


def test_inert_dependency_cannot_hide_autouse_competitor(prove):
    harmless = "@fixture\ndef wake(): return False\n"
    text = IMPORTS + RADIO + STOP.replace("stop()", "stop(wake)") + harmless + EMPTY
    assert prove(sample(text), SID, TARGET)["action"] == "retain"


def test_reserved_fixture_prevents_startup(prove):
    text = IMPORTS + RADIO + "@fixture\ndef request(): pass\n" + EMPTY
    assert prove(sample(text), SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "condition",
    ["unknown and 31", "unknown or 31", "31 if unknown else 2", "1 if unknown else 31"],
)
def test_unresolved_guard_stops_operand_proof(prove, condition):
    row = prove(expression(condition, True), SID, TARGET)
    assert row["action"] == "retain"


@pytest.mark.parametrize("corruption", ["range", "site", "binding", "identity", "order", "type"])
def test_source_reconstruction_rejects_detached_proof(prove, corruption):
    from scripts.safeproof_flow import validate

    pair = expression("active and\n 31", True)
    row = prove(pair, SID, TARGET)
    validate(pair, SID, row)
    witness = row["before"]
    match corruption:
        case "range":
            witness["expression"][1] += 1
        case "site":
            witness["steps"][-1]["site"] = ["radar.py", 2, 3]
        case "binding":
            witness["schedule"][0]["symbol"] = SID
        case "identity":
            pair.base.files["test_harbor.py"] = pair.base.files["test_harbor.py"].replace(
                "True", "False"
            )
        case "order":
            witness["schedule"][0]["autouse"] = True
        case "type":
            witness["schedule"][0]["autouse"] = 0
    with pytest.raises(ValueError):
        validate(pair, SID, row)


def test_prepared_facts_are_revision_local_and_input_order_independent(prove):
    from scripts.lifecycle_ir import Revision

    pair = expression("active and 31", True)
    revs = [Revision(snapshot) for snapshot in (pair.base, pair.head)]
    baseline = prove(pair, SID, TARGET)
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(reversed(snapshot.files.items()))
    assert prove(pair, SID, TARGET, revisions=revs) == baseline
    assert prove(pair, SID, TARGET, revisions=list(reversed(revs)))["action"] == "retain"
    pair.head.files["test_harbor.py"] = pair.head.files["test_harbor.py"].replace("True", "False")
    assert prove(pair, SID, TARGET, revisions=revs)["action"] == "retain"
