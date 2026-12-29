"""Inert fixture and command examples for the offline runner successor."""

import ast
import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


P = "studio.py"
T = "checks/test_music.py"
SID = T + "::test_mix"
APP = """import sys
import shlex
import shutil
from pathlib import Path
from getopt import getopt

def process(words=None):
    if words is None:
        words = sys.argv[1:]
    switches, rest = getopt(words, 'h', ['help'])
    for flag, operand in switches:
        if flag in ('-h', '--help'):
            return 0
    if not rest or not shlex.split(rest[0]):
        return 1
    binary, *tail = rest
    binary, *bits = shlex.split(binary)
    bits = [*bits, *tail]
    folder = Path.cwd()
    if not folder.is_dir():
        return 1
    found = shutil.which(binary)
    if found:
        binary = found
    else:
        return 1
    def normalize(piece):
        target = ACTION
        return str(target)
    binary, *bits = [normalize(piece) for piece in [binary, *bits]]
    return binary
"""
CHECK = """import pytest
import shutil
import sys
import shlex
from pathlib import Path
from studio import process as render

@pytest.fixture
def ticket():
    return ['mix', 'demo']

@pytest.fixture
def catalogue(monkeypatch):
    def locate(word):
        return word
    monkeypatch.setattr(shutil, 'which', locate)
    return locate

@pytest.fixture
def player(catalogue, ticket, capsys):
    action = render
    def invoke(*values, **options):
        return action(*values, **options)
    return invoke

def test_mix(player, ticket):
    USE
"""


def sample(use="player(ticket)", *, app=APP, test=CHECK, mutate=None):
    from scripts.check_prism import authored_runner

    change = dict(symbol=P + "::process.normalize", path=P, status="modified")
    inputs = {}
    for side, slot in (("base", "before"), ("head", "after")):
        files = {
            P: app.replace("ACTION", "Path(piece).resolve()" if side == "base" else "Path(piece)"),
            T: test.replace("USE", use.replace("\n", "\n    ")),
        }
        if mutate:
            mutate(files, side)
        fn = next(
            n
            for n in ast.walk(ast.parse(files[P]))
            if type(n) is ast.FunctionDef and n.name == "normalize"
        )
        change[slot] = dict(line=fn.lineno, end_line=fn.end_lineno)
        inputs[side] = dict(files=files)
    pair = AnalysisRequest(**inputs)
    return pair, change, [SID], authored_runner(pair)


def run(inputs):
    from scripts import fixture_runner_check, fixture_runner_flow

    pair, change, ids, info = inputs
    result = fixture_runner_flow.infer(pair, change, ids, **info)
    fixture_runner_check.verify(pair, change, ids, result, **info)
    return result["claims"]


@pytest.mark.parametrize(
    "use,first",
    [
        ("player(ticket)", "mix"),
        ("player(words=['cat', '-n'])", "cat"),
        ("program = ['song']\narguments = program\nresult = player(arguments)", "song"),
        ("bits = ['clip']\nplayer(['sound', *bits])", "sound"),
        ("player(['/opt/bin/tool'])", "/opt/bin/tool"),
        ("player([shlex.join(['wave', '-b'])])", "wave"),
        ("player(['frame -a'])", "frame"),
    ],
)
def test_ordinary_returned_call(use, first):
    result = run(sample(use))[SID]
    assert result["base"]["identity"] != result["head"]["identity"]
    for witness in result.values():
        assert witness["token"] == first
        assert witness["steps"][-1]["role"] == "construction"
        assert witness["fixture"] == "player"
        assert witness["assumptions"]


def test_forward_named_parameter():
    test = CHECK.replace("invoke(*values, **options)", "invoke(playlist)").replace(
        "action(*values, **options)", "action(words=playlist)"
    )
    assert SID in run(sample("player(playlist=ticket)", test=test))


def test_default_argument():
    test = CHECK.replace("test_mix(player, ticket)", "test_mix(player, ticket, monkeypatch)")
    row = run(sample("monkeypatch.setattr(sys,'argv',['entry',*ticket])\nplayer()", test=test))
    assert row[SID]["base"]["argv"] == ["mix", "demo"]


@pytest.mark.parametrize(
    "use",
    [
        "pass",
        "return\nplayer(ticket)",
        "sink = player",
        "other(ticket)",
        "player()",
        "player([])",
        "player([''])",
        "player(['-h'])",
        "player(['--help'])",
        "player(['-z'])",
        "player(['--directory', 'oops', 'cmd'])",
        "player([cmd])",
        "player(**stuff)",
        "player(words=ticket, bad=True)",
        "player(ticket, words=ticket)",
        "player(*ticket)",
        'ticket.append("x")\nplayer(ticket)',
        "if condition:\n    player(ticket)",
        "player = other\nplayer(ticket)",
        "player(ticket)\nyield 1",
        "player(ticket)\nrender = other",
        "player(['unterminated\\''])",
        "player([shlex.join([unknown])])",
    ],
)
def test_no_invocation_or_unverified_arguments(use):
    assert not run(sample(use))


@pytest.mark.parametrize(
    "old,new",
    [
        ("return invoke", "return render"),
        ("return invoke", "invoke = other\n    return invoke"),
        ("action = render", "action = dynamic()"),
        ("action = render", "render = other\n    action = render"),
        ("return action(*values, **options)", "return action()"),
        ("return action(*values, **options)", "return\n        action(*values, **options)"),
        ("ticket():", "ticket(player):"),
        ("player(catalogue, ticket, capsys)", "player(ticket, capsys)"),
        ("def catalogue(monkeypatch)", "def catalogue(other)"),
        ("return word", "return None"),
        ("return word", "return dynamic(word)"),
        ("'which', locate", "'copy', locate"),
        ("return locate", "monkeypatch.undo()\n    return locate"),
        ("@pytest.fixture", "@pytest.fixture(autouse=True)"),
        ("@pytest.fixture", "@pytest.fixture(name=other)"),
        ("@pytest.fixture", "@pytest.fixture(params=[1])"),
        ("def test_mix", '@pytest.mark.parametrize("ticket", [[]])\ndef test_mix'),
        ("def test_mix", "@pytest.fixture\ndef player(): return None\n\ndef test_mix"),
        ("def test_mix", "render = replacement\n\ndef test_mix"),
    ],
)
def test_fixture_veto(old, new):
    assert not run(sample(test=CHECK.replace(old, new, 1)))


@pytest.mark.parametrize(
    "old,new",
    [
        ("target = ACTION", "return\n        target = ACTION"),
        ("target = ACTION", "target = Path(other)"),
        ("def normalize", "@wrap\n    def normalize"),
        ("binary, *bits = [normalize", "normalize = other\n    binary, *bits = [normalize"),
        ("normalize(piece) for", "normalize(other) for"),
        ("in [binary, *bits]", "in bits"),
        ("if found:", "if not found:"),
        ("shutil.which(binary)", "finder(binary)"),
        ("folder = Path.cwd()", 'folder = Path("/unknown")'),
        ("if not folder.is_dir():", "if folder.is_dir():"),
        ("getopt(words, 'h'", "getopt(words, 'x'"),
        ("binary, *tail = rest", "raise RuntimeError\n    binary, *tail = rest"),
        ("return binary", "yield binary"),
        ("return binary", "Path = other\n    return binary"),
        ("return str(target)", "yield target"),
        ("return str(target)", "Path = other\n        return str(target)"),
    ],
)
def test_production_veto(old, new):
    assert not run(sample(app=APP.replace(old, new)))


@pytest.mark.parametrize("side", ["base", "head"])
def test_one_sided_proof(side):
    def alter(files, key):
        if key == side:
            files[P] = files[P].replace("shutil.which(binary)", "missing(binary)")

    assert not run(sample(mutate=alter))


@pytest.mark.parametrize(
    "addition",
    [
        {"conftest.py": "pytest_plugins=dynamic()"},
        {"checks/conftest.py": ""},
        {"shutil.py": ""},
        {"studio/__init__.py": ""},
        {"checks/test_music/__init__.py": ""},
    ],
)
def test_competing_ownership(addition):
    assert not run(sample(mutate=lambda files, key: files.update(addition)))


def test_exhaustion():
    assert not run(sample(app=APP + "#" + "x" * 102400))
    assert not run(sample("player([" + ",".join(["'x'"] * 100) + "])"))
    pair, change, _, info = sample()
    assert not run((pair, change, [SID] + [T + f"::test_{i}" for i in range(72)], info))


def captured():
    from scripts.scope_study import ROOT, checked

    d = ROOT / "datasets/meridian-v1"
    src = json.loads(
        checked(
            d / "screen",
            "meridian_271.json",
            "9c6b3d4d97a246aeb2fc00646369cffdc3636889d66ffd3e7d497cd78be97de9",
        )
    )
    c = json.loads(
        checked(
            d,
            "fresh-first.json",
            "521d4c65bba0693006567ec0e62fa71ba3c687540e90bb957270cc2fe421013d",
        )
    )["cases"]["meridian_271"]
    [change] = [x for x in c["changes"] if x["symbol"].endswith(".fix_relative_path")]
    return (
        AnalysisRequest(**src["inputs"]),
        change,
        sorted(c["labels"]),
        dict(extra=src["review_data"], revisions=src["revisions"]),
    ), c


def test_seven_real_callers_and_help():
    inputs, case = captured()
    claims = run(inputs)
    assert not case["orders"]["combined"]
    assert len(claims) == 7 and set(claims) == {
        k for k, v in case["labels"].items() if v == "affected"
    }
    assert not any(k.endswith("test_prints_help") for k in claims)
    for sid, pair in claims.items():
        for side, w in pair.items():
            assert w["operation"] == [118, 19, 118, 38 if side == "base" else 28]
            assert w["construction"] == [118, 19, 118, 28]
            assert w["token"] == (
                "/usr/bin/prettier"
                if sid.endswith("in_path")
                else "false"
                if "propagates" in sid
                else "prettier"
            )
    for s in (inputs[0].base, inputs[0].head):
        s.files = dict(reversed(s.files.items()))
    assert run(inputs) == claims


def variant(old, new):
    from scripts.check_prism import authored_runner

    (pair, edit, ids, runner), _ = captured()
    synthetic = {}
    for side in ("base", "head"):
        files = getattr(pair, side).files
        [p] = [path for path, t in files.items() if old in t]
        assert old.count("\n") == new.count("\n")
        files[p] = files[p].replace(old, new, 1)
        synthetic[side] = SimpleNamespace(files=files | runner["extra"][side])
    info = authored_runner(SimpleNamespace(**synthetic))
    info["extra"] = runner["extra"]
    for side in ("base", "head"):
        del info["revisions"][side]["receipt"]["source_sha256"]["pyproject.toml"]
    return pair, edit, ids, info


@pytest.mark.parametrize(
    "old,new",
    [
        ('"-l", "2"', '"-l", "3"'),
        ('"-l", "2"', '"-l", "-1"'),
        ('"-l", "2"', '"-l", "x"'),
        ('"-l", "2", *command', '"-l", "2", "echo"'),
        ('"-d", str(directory)', '"-d", "missing"'),
        ('"-d", str(directory)', '"-l","2","-d", str(directory)'),
        ("directory.mkdir(parents=True, exist_ok=True)", "pass"),
        ("directory.mkdir(parents=True, exist_ok=True)", "directory.mkdir(parents=False)"),
        ('"argv", ["run-in-subdirectory"', '"other", ["run-in-subdirectory"'),
        ('lambda x: str(Path("/usr/bin") / x)', "lambda x: None"),
        ('["false"]', "[]"),
    ],
)
def test_real_guard_vetoes(old, new):
    assert len(run(variant(old, new))) == 6


def test_tampering(monkeypatch):
    from scripts import fixture_runner_check as checker
    from scripts import fixture_runner_flow as producer

    (pair, change, ids, runner), _ = captured()
    infer = producer.infer
    valid = producer.infer(pair, change, ids, **runner)

    def fail(*a, **kw):
        raise AssertionError("producer reused")

    monkeypatch.setattr(producer, "infer", fail)
    checker.verify(pair, change, ids, valid, **runner)
    for mode in (
        "identity",
        "token",
        "operation",
        "construction",
        "assumptions",
        "fixture",
        "argv",
        "steps",
        "test",
        "target",
        "mixed",
        "reorder",
        "location",
        "drop",
        "more",
    ):
        bad = deepcopy(valid)
        row = next(iter(bad["claims"].values()))
        if mode == "mixed":
            row["head"] = row["base"]
        elif mode == "location":
            row["base"]["steps"][1]["site"][0] += 1
        elif mode == "reorder":
            row["head"]["steps"].reverse()
        elif mode == "drop":
            row["head"]["steps"].pop(2)
        elif mode == "more":
            bad["extra"] = True
        else:
            del row["head"][mode]
        with pytest.raises(ValueError):
            checker.verify(pair, change, ids, bad, **runner)
    for side in ("base", "head"):
        modified = deepcopy(runner)
        modified["revisions"][side]["receipt"]["commit"]["sha"] = "0" * 40
        with pytest.raises(ValueError):
            checker.verify(pair, change, ids, valid, **modified)
        assert not infer(pair, change, ids, **modified)["claims"]


@pytest.mark.parametrize(
    "name", ["setup_function", "teardown_module", "pytest_plugins", "pytestmark"]
)
def test_import_as_collection_hook(name):
    assert not run(sample(test=CHECK.replace("render", name)))


def test_empty_sys_argv_cannot_build_help():
    # Even an explicit command does not restore argv[0] for ArgumentParser.
    proof = run(
        variant(
            '["run-in-subdirectory", *command])\n    result = run_in_subdirectory()',
            "[])\n    result = run_in_subdirectory(command)",
        )
    )
    assert not any(k.endswith("by_default") for k in proof)


def test_command_from_nested_fixture_request():
    text = CHECK.replace("catalogue(monkeypatch)", "catalogue(monkeypatch, ticket)")
    assert SID in run(sample(test=text))


def test_unproved_absolute_path_normalization():
    # A marker joining a noncanonical absolute path may normalize separators.
    before = "def test_executable_is_searched_in_path(run_in_subdirectory, which):\n"
    proof = run(
        variant(
            before + '    command = ["prettier", "-w", "-u"]',
            before + '    command = ["/usr//tool", "-w", "-u"]',
        )
    )
    assert not any(k.endswith("in_path") for k in proof)


def test_location_types_and_recomputed_forgery():
    from scripts.fixture_runner_check import verify
    from scripts.fixture_runner_flow import infer

    p, c, i, r = sample()
    proof = infer(p, c, i, **r)
    for side in ("base", "head"):
        bad = deepcopy(proof)
        w = bad["claims"][SID][side]
        w["operation"] = tuple(w["operation"])
        with pytest.raises(ValueError):
            verify(p, c, i, bad, **r)
        bad = deepcopy(proof)
        w = bad["claims"][SID][side]
        w["token"] = "other"
        for step in w["steps"]:
            for key in ("argument", "value"):
                if step.get(key) == "mix":
                    step[key] = "other"
        with pytest.raises(ValueError):
            verify(p, c, i, bad, **r)
    for slot in ("before", "after"):
        wrong = deepcopy(c)
        wrong[slot]["end_line"] += 1
        assert not run((p, wrong, i, r))


def test_depth_consistent_for_shared_dependency():
    # Visit the shared dependency first, then through an overlong chain.
    rows = "".join(
        "@pytest.fixture\ndef dep"
        + str(n)
        + "("
        + ("dep" + str(n + 1) if n < 8 else "ticket")
        + "): return []\n\n"
        for n in range(9)
    )
    text = CHECK.replace(
        "def test_mix(player, ticket)", rows + "def test_mix(ticket, player, dep0)"
    )
    assert not run(sample(test=text))


def test_independent_recount_filters_before_cut_and_protects_misses():
    from scripts.recount_fixture_runner import count

    case = dict(
        labels=dict(
            edited="affected",
            unclear="uncertain",
            missing="affected",
            other="unclassified",
            noise="unaffected",
            reached="affected",
        ),
        direct=["edited"],
    )
    order = ["edited", "unclear", "other", "reached"]
    row, miss = count(case, order, "unchanged", "3")
    assert row["tp"] == row["tn"] == row["fn"] == 1 and row["fp"] == 0
    assert row["uncertain_selected"] == row["unclassified_selected"] == 1
    assert miss == ["missing"]
    for broken in (order + ["edited"], order + ["unowned"]):
        with pytest.raises(ValueError):
            count(case, broken, "whole_head", "all")
