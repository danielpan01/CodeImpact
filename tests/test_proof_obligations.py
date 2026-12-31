"""Inert, independently authored controls for the two lifecycle stops."""

import copy
import sys
from pathlib import Path

import pytest

from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from test_protection_counterexamples import listing  # noqa: E402

from scripts import cross_file_state, operation_arms, protection_resolution  # noqa: E402

SID = "checks/test_dye.py::test_tint"
TEST = """import pytest
import pigment

@pytest.fixture
def shade():
    return 'blue'

def test_tint(shade):
    assert pigment.cold(shade)
"""
PROGRAM = """TONE = {0}
def cold(name):
    return name == 'blue'

def price(count):
    if count: return count * {0}
    return 0
"""


def scenario(program=PROGRAM, test=TEST, reason="Unmatched executable change", sidecar=None):
    snapshots = []
    settings = {}
    for side, factor in [("base", 3), ("head", 5)]:
        files = {"pigment.py": program.format(factor), SID.partition("::")[0]: test}
        files.update(sidecar or {})
        settings[side] = dict(
            tree=listing(files, {}), texts={p: t for p, t in files.items() if "/" not in p}
        )
        snapshots.append({k: v for k, v in files.items() if k.endswith(".py")})
    levels = {k: {} for k in protection_resolution.STUDIES}
    levels["lifecycle"]["lifecycle"] = {
        SID: dict(action="retain", kind="dependencies", reason=reason)
    }
    inputs = dict(
        tests=[SID],
        direct=[],
        parent=[SID],
        evidence={SID: "conservative"},
        protected=[SID],
        withdrawn=[],
        settings=settings,
    )
    claim = operation_arms.study(
        *snapshots,
        inputs | dict(settings=dict.fromkeys(settings)),
        (SID,),
        operation_arms.checkers(),
    )[SID]
    claims = {"sealed": claim, "extended": copy.deepcopy(claim)}
    record = claim.get("record")
    row = {}
    if record and record["claim"] == "avoid":
        iso = cross_file_state.Session(*snapshots, settings).study(record)
        answer = {
            **iso,
            "proof": canonical_hash(record),
            "claim": "avoid",
            "check": "confirmed",
            "isolated": True,
        }
        row = dict(
            role="protected",
            answers={k: copy.deepcopy(answer) for k in claims},
            isolated=True,
            withdrawn=False,
            restored=False,
            crash="",
            trust=None,
        )
    return *snapshots, inputs, SID, levels, claims, row


def test_unmatched_and_limit():
    from scripts import proof_obligations as rule

    good = scenario()
    assert rule.resolve(*good)["withdrawn"]
    bulk = PROGRAM + "".join(f"\ndef fee{i}(): return {{0}}\n" for i in range(4))
    assert rule.resolve(*scenario(bulk, reason="Target limit reached."))["withdrawn"]
    assert not rule.resolve(*scenario(reason="Target limit reached."))["withdrawn"]
    assert not rule.resolve(*scenario(bulk))["withdrawn"]


@pytest.mark.parametrize(
    "control",
    [
        "veto",
        "restored",
        "positive",
        "configuration",
        "direct",
        "incomplete",
        "other",
        "unknown",
        "capture",
        "claim",
        "isolation",
        "order",
        "ambiguous",
        "one revision",
        "orphan",
        "checker status",
    ],
)
def test_protected(control):
    from scripts import proof_obligations as rule

    args = scenario()
    base, head, inputs, sid, levels, claims, row = args
    if control == "veto":
        levels["atlas"]["vetoes"] = [sid]
    if control == "restored":
        levels["prism"]["decisions"] = {sid: dict(action="restore")}
    if control == "positive":
        levels["meridian"]["decisions"] = {sid: dict(action="add")}
    if control == "configuration":
        levels["safe-runner"]["decisions"] = {
            sid: dict(action="retain", kind="configuration", reason="missing")
        }
    if control == "direct":
        inputs["direct"] = [sid]
    if control == "incomplete":
        del levels["horizon"]
    if control == "other":
        levels["horizon"]["prior_exclusions"] = [["held", sid]]
    if control == "unknown":
        levels["lifecycle"]["lifecycle"][sid]["reason"] = "arbitrary"
    if control == "capture":
        inputs["settings"]["head"]["tree"]["truncated"] = True
    if control == "claim":
        claims["extended"]["open"] = [["paths", "contradiction"]]
    if control == "isolation":
        row["answers"]["extended"]["record"] = None
    if control == "order":
        inputs["parent"] = []
    if control == "ambiguous":
        head["pigment.py"] += "\ndef price(n): return 5\n"
    if control == "one revision":
        head["pigment.py"] = base["pigment.py"]
    if control == "orphan":
        del claims["sealed"]
    if control == "checker status":
        row["answers"]["sealed"]["check"] = "timeout"
    assert not rule.resolve(*args)["withdrawn"]


@pytest.mark.parametrize("result", [False, True, "", {}, None, 1, "approved"])
def test_invalid_checker(monkeypatch, result):
    from scripts import proof_obligations as rule
    from scripts import proof_obligations_check as verify

    monkeypatch.setattr(verify, "verify", lambda *args: result)
    assert not rule.resolve(*scenario())["withdrawn"]


def test_timeout(monkeypatch):
    from scripts import proof_obligations as rule
    from scripts import proof_obligations_check as verify

    def timeout(*args):
        raise TimeoutError()

    monkeypatch.setattr(verify, "verify", timeout)
    assert not rule.resolve(*scenario())["withdrawn"]


def test_tox_and_independent_path():
    from scripts import proof_obligations as rule

    assert not rule.resolve(*scenario(sidecar={"tox.ini": "[testenv]\ncommands = pytest\n"}))[
        "withdrawn"
    ]
    assert not rule.resolve(*scenario(test=TEST + "    pigment.price(1)\n"))["withdrawn"]


def test_historical_lifecycle_container():
    from scripts import proof_obligations as rule

    args = scenario()
    levels = args[4]
    levels["safe-runner"] = levels["lifecycle"]
    levels["lifecycle"] = {}
    assert rule.resolve(*args)["withdrawn"]
    levels["atlas"] = levels["safe-runner"]
    levels["safe-runner"] = {}
    assert not rule.resolve(*args)["withdrawn"]


def test_gap_agreement_is_local_to_one_statement_list():
    import ast

    from scripts import proof_obligations_check as checker

    tree = ast.parse("def take(xs):\n for n in xs:\n  if n: pass\n  continue\n return 0")
    fn = tree.body[0]
    anchor = (3, 2, 3, 12)
    assert checker.follows(fn, (4, 2, 4, 2), anchor)
    assert not checker.follows(fn, (5, 1, 5, 1), anchor)
    assert not checker.follows(fn, (3, 8, 3, 8), anchor)


@pytest.mark.parametrize(
    "control",
    ["revision", "target", "caller", "origin", "proof", "path", "binding", "terminal", "truth"],
)
def test_forged_reconstruction(control):
    from scripts import proof_obligations as rule
    from scripts import proof_obligations_check as verify

    args = scenario()
    record = rule.propose(*args)
    origin = record["origin"]
    if control == "revision":
        del origin["base"]
    if control == "target":
        origin["targets"].clear()
    if control == "caller":
        origin["base"]["test"][0] += 1
    if control == "origin":
        origin["reason"] = "Target limit reached."
    if control == "proof":
        record["proof"] = ""
    if control == "path":
        origin["path"] = []
    if control == "binding":
        record["source"] = ""
    if control == "terminal":
        origin["base"]["operations"][0][2][0] += 1
    if control == "truth":
        origin["head"]["operations"][0][2][0] = True
    with pytest.raises(ValueError, match="mismatch"):
        verify.verify(*args, record)


def test_declined_settings_are_not_provenance():
    from scripts import proof_obligations as rule

    files = {
        "setup.py": """from setuptools import setup, find_packages
testing = ['pytest']
setup(name='pigment', packages=find_packages(), extras_require={'test':testing})
"""
    }
    result = rule.resolve(*scenario(sidecar=files))
    assert not result["withdrawn"]
    assert result["reason"] == "setup.py computes extras_require"


def test_renamed_source_and_order_have_their_own_evidence():
    from scripts import proof_obligations as rule

    after = scenario(program=PROGRAM.replace("price", "cost"))
    record = rule.propose(*after)
    assert record["origin"]["first"] == "pigment.py::cost"
    base, head, *rest = after
    result = rule.resolve(
        dict(reversed(list(base.items()))), dict(reversed(list(head.items()))), *rest
    )
    assert result.get("record") == record


@pytest.mark.parametrize(
    "fault", ["none", "label", "rank", "placement", "claim", "evidence", "status"]
)
def test_recount_derives_cut_from_verified_records(fault):
    from scripts import proof_obligations as rule
    from scripts import recount_proof_obligations as recount

    args = scenario()
    old = dict(orders=dict(isolated=[SID]), direct=[], tests={SID: args[-1]})
    change = dict(
        proofs={SID: args[5]["sealed"]["record"]},
        labels=dict(first={SID: "unaffected"}),
        family="pigments",
    )
    row = rule.resolve(*args) | dict(
        rank=1, evidence="conservative", protections=protection_resolution.protections(args[4], SID)
    )
    source = {
        side: dict(sites={SID: record["test"]}, operations=record["operations"])
        for side in ("base", "head")
        for record in [row["record"]["origin"][side]]
    }
    if fault == "label":
        change["labels"]["first"][SID] = "affected"
    if fault == "rank":
        old["orders"]["isolated"] = []
    if fault == "placement":
        source["head"]["operations"] = []
    if fault == "claim":
        row["confirmation"] = "forged"
    if fault == "evidence":
        row["evidence"] = "resolved"
    if fault == "status":
        old["tests"][SID]["restored"] = True
    if fault in ("none", "label"):
        # The count must expose any protected loss, never change the prediction to hide one.
        result = recount.changed(SID, row, old, source, change)
        assert result["labels"] == dict(first="affected" if fault == "label" else "unaffected")
    else:
        with pytest.raises(ValueError):
            recount.changed(SID, row, old, source, change)
