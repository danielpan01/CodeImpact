"""The producer of milestone 99 on authored projects. Every program is text and never runs."""

import copy
import hashlib
from functools import cache
from pathlib import Path

import pytest

from codeimpact.real_evaluate import blob_hash

LIB = "VERSION = '{side}'\n\n\ndef touched():\n    return {side}\n\n\ndef quiet():\n    return 0\n"
TEST = "import lib\n\n\ndef test_it():\n    assert lib.quiet() == 0\n"
PYPROJECT = '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n'
SID = "test_lib.py::test_it"
BARRIER = "Unverified test runner configuration"


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        yield


def tree(files, folder=""):
    """The complete listing of a Git tree, with the real object names."""
    names = {p[len(folder) :].partition("/")[0]: "/" in p[len(folder) :] for p in files}
    rows, raw = [], b""
    for name in sorted(names, key=lambda n: n + "/" * names[n]):
        path = folder + name
        if names[name]:
            inner = tree({p: t for p, t in files.items() if p.startswith(path + "/")}, path + "/")
            row = dict(path=path, mode="040000", type="tree", sha=inner["sha"])
            rows += [row, *inner["tree"]]
        else:
            text = files[path].encode()
            row = dict(path=path, mode="100644", type="blob", sha=blob_hash(text), size=len(text))
            rows.append(row)
        raw += f"{row['mode'].lstrip('0')} {name}\0".encode() + bytes.fromhex(row["sha"])
    sha = hashlib.sha1(b"tree %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
    return dict(sha=sha, truncated=False, tree=rows)


def project(extra=(), base=(), **config):
    """Both revisions of a small project. `extra` adds Python files, `config` holds root files."""
    texts = {"pyproject.toml": PYPROJECT} | {k.replace("_dot_", "."): v for k, v in config.items()}
    texts = {path: text for path, text in texts.items() if text is not None}
    sides = {}
    for number, side in enumerate(("base", "head"), 1):
        files = {"lib.py": LIB.format(side=number), "test_lib.py": TEST} | dict(extra)
        rows = texts | (dict(base) if side == "base" else {})
        root = {p: t for p, t in files.items() if "/" not in p}
        sides[side] = (
            files,
            dict(texts=dict(sorted((root | rows).items())), tree=tree(files | rows)),
        )
    return sides


def reason(sides, sid=SID):
    from scripts import protection_resolution as p

    first = {side: p.first(files, given, sid) for side, (files, given) in sides.items()}
    return "; ".join(f"{side}: {why}" for side, why in first.items() if why)


def levels(sides, sid=SID, **more):
    config = dict(action="retain", kind="configuration", reason=reason(sides, sid))
    barrier = dict(action="retain", kind="dependencies", reason=BARRIER)
    found = dict(lifecycle=dict(lifecycle={sid: barrier}))
    found["safe-runner"] = dict(decisions={sid: config}, prior_exclusions=[])
    return found | more


@cache
def answers(key):
    """Claims of both methods, from the real producers and checkers."""
    from scripts import metaclass_avoid_check, metaclass_reach_check, metaclass_run, operation_arms

    base, head, sid = dict(key[0]), dict(key[1]), key[2]
    nothing = dict.fromkeys(("base", "head"))
    inputs = dict(tests=[sid], direct=[], parent=[sid], evidence={sid: "conservative"})
    inputs |= dict(protected=[], withdrawn=[], settings=nothing)
    sealed = operation_arms.study(base, head, inputs)[sid]
    checks = dict(reach=metaclass_reach_check.check, avoid=metaclass_avoid_check.check)
    with metaclass_run.extended():
        extended = operation_arms.study(base, head, inputs, None, checks)[sid]
    return dict(sealed=sealed, extended=extended)


def claims(sides, sid=SID):
    key = *(tuple(sorted(sides[side][0].items())) for side in ("base", "head")), sid
    return copy.deepcopy(answers(key))


def decide(sides, sid=SID, given=None, said=None):
    from scripts import protection_resolution as p

    (base, one), (head, two) = sides["base"], sides["head"]
    said = said or claims(sides, sid)
    return p.decide(base, head, dict(base=one, head=two), given or levels(sides, sid), sid, said)


def still(found):
    return [name for name, state, _ in found["obligations"] if state != "settled"]


def test_a_settled_runner_doubt_and_two_proofs_are_eligible():
    found = decide(project())
    assert found["eligible"], found["obligations"]
    assert [row[-1] for row in found["protections"]] == ["runner configuration"] * 2
    assert found["protections"][0][3] == "base and head"


CATEGORIES = """
safe-runner | configuration | base: Unsupported addopts at line 2 | runner configuration
lifecycle | dependencies | Unverified test runner configuration | runner configuration
prism | dependencies | Unverified test runner configuration | unclassified
lifecycle | dependencies | Target limit reached. | resource exhaustion
lifecycle | dependencies | Source limit | resource exhaustion
lifecycle | driver | Missing tox section | collection
lifecycle | membership | Monkeypatch fixture and command delivery remain unresolved | fixtures
safe-runner | dependencies | pair — Unknown evaluation order or deferred expression | callbacks
atlas | isolation | External test dependency | imports
atlas | generator | Unavailable import or shadowed identity | imports
atlas | generator | Missing or competing binding | ambiguous binding
lifecycle | dependencies | Dynamic binding or patch | ambiguous binding
lifecycle | fields | Unverified eager annotation. Keep original fallback. | dynamic behavior
safe-runner | dependencies | pair — Unmatched executable change | unmatched change
atlas | isolation | Independent source change | unmatched change
lifecycle | dependencies | Active class statement | unclassified
"""


@pytest.mark.parametrize("row", CATEGORIES.strip().splitlines())
def test_a_reason_has_one_category_and_only_one_kind_can_be_reconsidered(row):
    from scripts import protection_resolution as p

    study, kind, why, category = row.split(" | ")
    assert p.categorize(study, kind, why) == category
    given = {study: dict(decisions={SID: dict(action="retain", kind=kind, reason=why)})}
    if category != "runner configuration":
        assert "protection reasons" in still(decide(project(), given=levels(project()) | given))


@pytest.mark.parametrize(
    "extra",
    [
        dict(prism=dict(vetoes={SID: []})),
        dict(meridian=dict(vetoes=[SID])),
        dict(horizon=dict(decisions={SID: dict(action="restore", kind="x", reason="y")})),
        dict(atlas=dict(prior_exclusions=[["ref", SID]])),
    ],
)
def test_a_refused_withdrawal_protects(extra):
    sides = project()
    found = decide(sides, given=levels(sides, **extra))
    assert not found["eligible"]
    assert "withdrawal refused" in [row[-1] for row in found["protections"]]


def test_a_test_without_a_protection_or_with_an_unknown_study_is_no_case():
    sides = project()
    assert not decide(sides, given=dict(prism={}))["eligible"]
    with pytest.raises(ValueError):
        decide(sides, given=levels(sides) | dict(other={}))


def test_the_recorded_first_stop_has_to_come_from_the_source():
    sides = project()
    given = levels(sides)
    given["safe-runner"]["decisions"][SID]["reason"] = "base: Unsupported addopts at line 3"
    assert still(decide(sides, given=given)) == ["provenance"]


SETTINGS = {
    "harmless option": (dict(pytest_dot_ini="[pytest]\naddopts = -v --tb=short\n"), True),
    "import mode": (dict(pytest_dot_ini="[pytest]\naddopts = --import-mode=importlib\n"), False),
    "python path": (dict(pytest_dot_ini="[pytest]\npythonpath = .\n"), False),
    "blocked plugin": (dict(pytest_dot_ini="[pytest]\naddopts = -p no:warnings\n"), False),
    "named plugin": (dict(pytest_dot_ini="[pytest]\naddopts = -p helper\n"), False),
    "matching names": (dict(pytest_dot_ini="[pytest]\npython_files = test_*.py\n"), True),
    "other files": (dict(pytest_dot_ini="[pytest]\npython_files = check_*.py\n"), False),
    "other functions": (dict(pytest_dot_ini="[pytest]\npython_functions = it_*\n"), False),
    "doctests": (dict(pytest_dot_ini="[pytest]\naddopts = --doctest-modules\n"), False),
    "changed": (dict(base={"pytest.ini": "[pytest]\npython_classes = Case\n"}), False),
    "unknown plugin": (dict(requirements_dot_txt="pytest\npytest-black\n"), False),
    "ignored folders": (dict(pytest_dot_ini="[pytest]\nnorecursedirs = build old\n"), True),
    "ignored path": (dict(pytest_dot_ini="[pytest]\nnorecursedirs = */tests\n"), False),
    "plugin of a command": (dict(tox_dot_ini="[testenv]\ncommands = pytest -p lib\n"), False),
    "joined plugin": (dict(tox_dot_ini="[testenv]\ncommands =\n  pytest \\\n  -plib\n"), False),
    "coverage": (dict(pytest_dot_ini="[pytest]\naddopts = --cov=lib\n"), False),
    "plain command": (dict(tox_dot_ini="[testenv]\ncommands = pytest\n"), False),
}


@pytest.mark.parametrize("name", SETTINGS)
def test_settings_settle_only_what_the_reader_and_the_proof_understand(name):
    config, good = SETTINGS[name]
    found = decide(project(**config))
    assert found["eligible"] == good, found["obligations"]
    names = {"settings", "honored settings", "start options", "test names"}
    assert good or names & set(still(found))


def test_a_text_file_that_pytest_runs_as_a_doctest_keeps_the_test():
    sides = project()
    for name, good in (("docs/usage.txt", True), ("docs/test_usage.txt", False)):
        files, given = sides["head"]
        everything = files | given["texts"] | {name: ">>> import lib\n"}
        head = files, given | dict(tree=tree(everything))
        assert decide(sides | dict(head=head), given=levels(sides))["eligible"] == good


def test_missing_and_detached_captures_stay():
    sides = project()
    assert "settings" in still(
        decide(sides | dict(base=(sides["base"][0], None)), given=levels(sides))
    )
    files, given = sides["head"]
    given = copy.deepcopy(given)
    given["texts"]["pyproject.toml"] += "\n"
    assert "settings" in still(decide(sides | dict(head=(files, given)), given=levels(sides)))


CONFTEST = {
    "import pytest\n\n\n@pytest.fixture\ndef box():\n    return 1\n": True,
    '"""Doc."""\nfrom pytest import fixture\n\n\n@fixture(scope="module")\n'
    "def box():\n    return 1\n": True,
    "import pytest\n\n\n@pytest.fixture(autouse=True)\ndef box():\n    return 1\n": False,
    "import pytest\n\n\n@pytest.fixture(autouse=False)\ndef box():\n    return 1\n": False,
    "import lib\nlib.VERSION = 3\n": False,
    "SIZE = 1\n": False,
    "from lib import *\n": False,
    "def pytest_configure(config):\n    pass\n": False,
    "collect_ignore = []\n": False,
    "pytest_plugins = []\n": False,
    "def box():\n    return globals()\n": False,
    "def box(monkeypatch):\n    return 1\n": False,
    "def box(size=len([])):\n    return 1\n": False,
    "def box(size: len([]) = 1):\n    return 1\n": False,
    "import other as pytest\n\n\n@pytest.fixture\ndef box():\n    return 1\n": False,
    "import other\n\n\n@other.fixture\ndef box():\n    return 1\n": False,
    "class Box:\n    pass\n": False,
    "if True:\n    import lib\n": False,
}


@pytest.mark.parametrize("text", CONFTEST)
def test_only_a_plain_conftest_settles_the_extension_stop(text):
    sides = project(extra={"conftest.py": text})
    found = decide(sides)
    assert found["eligible"] == CONFTEST[text], found["obligations"]


INNER = "def load():\n    return __import__('os')\n"
BINDING = {
    "deferred in a file that nothing loads": ({"pack/tool.py": INNER}, True),
    "at module level": ({"pack/tool.py": "NAMES = globals()\n"}, False),
    "in a default": ({"pack/tool.py": "def load(names=globals()):\n    return names\n"}, False),
    "in a class body": ({"pack/tool.py": "class Tool:\n    names = locals()\n"}, False),
    "in the root folder": ({"tool.py": INNER}, False),
    "in another test module": ({"pack/test_tool.py": INNER}, False),
    "in a package above a test": ({"pack/__init__.py": INNER, "pack/test_x.py": ""}, False),
    "loaded by the test": (
        {
            "pack/tool.py": INNER,
            "test_lib.py": "import pack.tool\n" + TEST,
        },
        False,
    ),
}


@pytest.mark.parametrize("name", BINDING)
def test_a_dynamic_word_is_settled_only_in_deferred_code_that_nothing_loads(name):
    extra, good = BINDING[name]
    found = decide(project(extra=extra))
    assert found["eligible"] == good, found["obligations"]
    assert good or any(row.startswith(("stop: ", "loaded files")) for row in still(found))


@pytest.mark.parametrize(
    "extra",
    [
        {"test_other.py": "def test_x():\n    pass\n"},
        {"test.py": ""},
        {"docs/conftest.py": "import lib\n"},
        {"docs/conftest.py": ""},
        {"test_other.py": "import lib\nlib.VERSION = 3\n"},
        {"test_other.py": "import pytest\npytest.skip('no', allow_module_level=True)\n"},
        {"test_other.py": "from lib import *\n"},
        {"pytest.py": ""},
    ],
)
def test_nothing_else_is_collected_without_a_proof(extra):
    assert not decide(project(extra=extra))["eligible"]


HIDDEN = "\n\ndef {}():\n    lib.quiet()\n"


@pytest.mark.parametrize("name", ["setup", "teardown", "setup_package", "prepare"])
def test_a_function_that_older_runners_call_keeps_the_test(name):
    found = decide(project(extra={"test_lib.py": TEST + HIDDEN.format(name)}))
    assert found["eligible"] == (name == "prepare")
    assert found["eligible"] or still(found) == ["hidden setup"]


@pytest.mark.parametrize("path, good", [("core/lib.py", False), ("core/libs.py", True)])
def test_a_module_with_two_possible_files_keeps_the_test(path, good):
    found = decide(project(extra={path: ""}))
    assert found["eligible"] == good
    assert good or still(found) == ["module files"]


def test_a_pattern_that_collects_another_module_keeps_the_test():
    config = "[pytest]\npython_files = test_*.py *_spec.py\n"
    assert decide(project(pytest_dot_ini=config))["eligible"]
    found = decide(project(extra={"pack/a_spec.py": ""}, pytest_dot_ini=config))
    assert still(found) == ["other test modules"]


def test_a_doubt_without_a_place_in_the_source_stays():
    sides = project()
    given = levels(sides)
    del given["safe-runner"]
    assert still(decide(sides, given=given)) == ["provenance"]


def test_proofs_have_to_agree_and_fit():
    sides = project()
    good = claims(sides)
    assert decide(sides, said=good)["eligible"]
    for name in ("sealed", "extended"):
        for change in (
            dict(record=None, open=[["paths", "unknown call"]]),
            dict(record=None, open=[["reach", "internal KeyError"], ["paths", "x"]]),
            dict(record=good[name]["record"], open=[], refused="undecided: no"),
            dict(record=good[name]["record"], open=[], refused=""),
            dict(record=good[name]["record"] | dict(claim="reach"), open=[]),
            dict(record=good[name]["record"] | dict(test="test_lib.py::test_b"), open=[]),
            dict(record=good[name]["record"], open=[["reach", "internal KeyError"]]),
        ):
            assert not decide(sides, said=good | {name: change})["eligible"], (name, change)
        other = copy.deepcopy(good)
        other[name]["record"]["base"]["source"] = "0" * 64
        assert still(decide(sides, said=other)) == [f"{name} proof"]


def test_a_test_that_arrives_at_the_change_stays():
    sides = project(extra={"test_lib.py": TEST.replace("quiet() == 0", "touched()")})
    assert not decide(sides)["eligible"]


def test_the_answer_does_not_depend_on_the_order_of_the_inputs():
    sides = project(extra={"pack/tool.py": INNER, "conftest.py": "import lib\n"})
    turned = {
        side: (
            dict(reversed(files.items())),
            dict(texts=dict(reversed(given["texts"].items())), tree=given["tree"]),
        )
        for side, (files, given) in sides.items()
    }
    given = levels(sides)
    assert decide(sides) == decide(turned, given=dict(reversed(given.items())), said=claims(sides))
