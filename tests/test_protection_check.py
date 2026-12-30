"""The second implementation for milestone 99, on small authored projects with true records.

Every project is text that never runs. Each rule has one project that settles it and controls that
differ from that project in one place. `reports` and saved verdicts are not read here.
"""

import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

import pytest

from codeimpact.real_evaluate import blob_hash

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import protection_check  # noqa: E402
from scripts.protection_check import STUDIES, check  # noqa: E402

TEST = "tests/test_core.py::test_used"
TABLES = "Unverified pyproject settings"
SAVED = f"base: {TABLES}; head: {TABLES}"
PYPROJECT = """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "ripple-app"
version = "1.0"
dependencies = ["requests>=2"]

[project.optional-dependencies]
test = ["pytest>=7", "pytest-mock"]

[tool.setuptools.packages.find]
where = ["."]
include = ["app*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers"

[tool.ruff]
line-length = 100
"""
CORE = "def used():\n    return 1\n\n\ndef other():\n    return 1\n"
CONFTEST = '''"""Shared values."""

import pytest


@pytest.fixture(scope="module")
def value():
    return 1
'''
FILES = {
    "app/__init__.py": "",
    "app/core.py": CORE,
    "app/tools.py": "def load(name):\n    return __import__(name)\n",
    "pyproject.toml": PYPROJECT,
    "requirements.txt": "requests>=2\npytest>=7  # runner\npytest-mock\n",
    "tests/__init__.py": "",
    "tests/conftest.py": CONFTEST,
    "tests/test_core.py": "from app.core import used\n\n\ndef test_used(value):\n"
    "    assert used() == value\n",
}
EDIT = {"app/core.py": CORE.replace("other():\n    return 1", "other():\n    return 2")}


def listing(texts):
    """The complete tree of one revision with real hashes for every file and folder."""
    kids, out = defaultdict(dict), []
    for path, text in texts.items():
        raw = text.encode()
        row = dict(path=path, mode="100644", type="blob", size=len(raw), sha=blob_hash(raw))
        while True:
            folder, _, name = row["path"].rpartition("/")
            kids[folder][name] = row
            if not folder:
                break
            row = dict(path=folder, mode="040000", type="tree", size=None)

    def seal(folder):
        raw = b""
        rows = kids[folder]
        for name in sorted(rows, key=lambda n: n + "/" * (rows[n]["type"] == "tree")):
            row = rows[name]
            if row["type"] == "tree":
                row["sha"] = seal(row["path"])
            out.append(row)
            raw += f"{row['mode'].lstrip('0')} {name}\0".encode() + bytes.fromhex(row["sha"])
        return hashlib.sha1(f"tree {len(raw)}\0".encode() + raw).hexdigest()

    sha = seal("")
    return dict(sha=sha, truncated=False, tree=out)


def capture(texts, hidden=()):
    """Root files with their text, as the captures of the studies hold them."""
    kept = {p: t for p, t in texts.items() if "/" not in p and p not in hidden}
    return dict(texts=kept, tree=listing(texts))


def python(texts):
    return {path: text for path, text in texts.items() if path.endswith(".py")}


@cache
def proved(base, head, test):
    """The records of both producers for one pair, or their open obligations."""
    from scripts import metaclass_run
    from scripts import operation_bypass as B
    from scripts import operation_harness as H
    from scripts import operation_record as R

    base, head = json.loads(base), json.loads(head)
    path, _, name = test.partition("::")

    def ask():
        verdict = B.clear(H.worlds(base, head), path, name)
        if verdict.failed:
            return dict(record=None, open=[list(row) for row in verdict.failed.items()])
        record = R.avoid((R.digest(base), R.digest(head)), test, verdict)
        return json.loads(json.dumps(dict(record=record, open=[])))

    sealed = ask()
    with metaclass_run.extended():
        return dict(sealed=sealed, extended=ask())


def levels(saved=SAVED, test=TEST, **rows):
    """What the older studies saved. Each keyword names a study and replaces its level."""
    row = dict(action="retain", kind="configuration", contract=None, reason=saved)
    old = dict(action="retain", kind="dependencies", contract=None)
    old["reason"] = "Unverified test runner configuration"
    found = {name: dict(decisions={}) for name in STUDIES}
    found["safe-runner"] = dict(decisions={test: row}, prior_exclusions=[])
    found["lifecycle"] = dict(lifecycle={test: old})
    return found | {name.replace("_", "-"): level for name, level in rows.items()}


def arguments(both=None, late=None, test=TEST, saved=SAVED, hidden=()):
    """Everything `check` gets for a project with some files replaced. None removes a file."""
    old = {p: t for p, t in (FILES | (both or {})).items() if t is not None}
    new = {p: t for p, t in (old | EDIT | (late or {})).items() if t is not None}
    base, head = python(old), python(new)
    claims = copy.deepcopy(proved(json.dumps(base), json.dumps(head), test))
    sides = dict(base=capture(old, hidden), head=capture(new, hidden))
    return dict(
        base=base,
        head=head,
        capture=sides,
        levels=levels(saved, test),
        test=test,
        claims=claims,
    )


def says(given, word, *fragments):
    """The answer starts with this word and names the condition that the control breaks."""
    answer = check(**given)
    assert answer is not None, "a control was accepted"
    assert answer.startswith(f"{word}: "), answer
    for fragment in fragments:
        assert fragment in answer, answer


def swap(old, new, text=PYPROJECT):
    assert text.count(old) == 1
    return text.replace(old, new)


# The complete case


def test_a_settled_test_is_confirmed():
    given = arguments()
    assert all(claim["record"] for claim in given["claims"].values())
    assert check(**given) is None


def test_the_inputs_stay_as_they_are():
    given = arguments()
    before = copy.deepcopy(given)
    check(**given)
    assert given == before


def test_the_order_of_the_inputs_does_not_matter():
    def turned(value):
        if isinstance(value, dict):
            return {key: turned(value[key]) for key in reversed(list(value))}
        return value

    several = {"pytest.ini": "[pytest]\nusefixtures = value\n"}
    nested = {"docs/tox.ini": "", "app/setup.cfg": "", "tests/pytest.ini": ""}
    for given in (arguments(), arguments(several), arguments(nested)):
        other = {key: turned(value) for key, value in given.items()}
        for side in other["capture"].values():
            side["tree"]["tree"].reverse()
        assert check(**other) == check(**given)


def test_the_hash_seed_does_not_matter(tmp_path):
    many = arguments({"pyproject.toml": PYPROJECT + "[tool.zeta]\n[tool.beta]\n[tool.alpha]\n"})
    path = tmp_path / "inputs.json"
    path.write_text(json.dumps([arguments(), many]))
    code = "import json, sys; from scripts.protection_check import check\n"
    code += "print([check(**given) for given in json.load(open(sys.argv[1]))])"
    root = Path(__file__).resolve().parents[1]
    seen = {
        subprocess.run(
            [sys.executable, "-c", code, str(path)],
            cwd=root,
            env=os.environ | dict(PYTHONHASHSEED=seed, PYTHONPATH=f"{root}:{root / 'src'}"),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(seen) == 1
    assert "[None, 'undecided: " in seen.pop()


# Section 3. Reasons of older studies

OTHER = [
    ("atlas", "dependencies", "Unverified test runner configuration"),
    ("lifecycle", "dependencies", "Unverified test runner configuration at line 2"),
    ("lifecycle", "driver", "Unverified test runner configuration"),
    ("horizon", "configuration", "Unverified pyproject settings"),
    ("prism", "bounds", "Call limit"),
    ("meridian", "flow", "Unverified fixture"),
]


@pytest.mark.parametrize("study, kind, reason", OTHER)
def test_any_other_reason_keeps_the_test(study, kind, reason):
    given = arguments()
    row = dict(action="retain", kind=kind, reason=reason)
    given["levels"][study].setdefault("decisions", {})[TEST] = row
    says(given, "refused", study, kind)


def test_lifecycle_rows_of_another_level_count():
    given = arguments()
    row = dict(action="retain", kind="driver", reason="Unverified driver")
    given["levels"]["atlas"]["lifecycle"] = {TEST: row}
    says(given, "refused", "lifecycle", "driver")


@pytest.mark.parametrize(
    "study, level",
    [
        ("prism", dict(vetoes=[TEST])),
        ("meridian", dict(vetoes={TEST: "reason"})),
        ("atlas", dict(prior_exclusions=[["reference", TEST]])),
        ("horizon", dict(decisions={TEST: dict(action="restore", kind="x", reason="y")})),
    ],
)
def test_a_refused_withdrawal_keeps_the_test(study, level):
    given = arguments()
    given["levels"][study] = level
    says(given, "refused", study)


def test_a_restored_configuration_row_is_no_configuration_doubt():
    given = arguments()
    given["levels"]["safe-runner"]["decisions"][TEST]["action"] = "restore"
    says(given, "refused", "safe-runner")


def test_rows_of_other_tests_and_withdrawals_do_not_protect():
    given = arguments()
    row = dict(action="retain", kind="driver", reason="Call limit")
    given["levels"]["atlas"]["decisions"] = {"tests/test_core.py::test_more": row}
    given["levels"]["prism"] = dict(vetoes=["tests/test_core.py::test_more"])
    given["levels"]["horizon"]["decisions"] = {TEST: dict(action="remove", kind="x", reason="y")}
    assert check(**given) is None


@pytest.mark.parametrize(
    "change",
    [
        lambda levels: levels.update(vantage={}),
        lambda levels: levels.pop("prism"),
        lambda levels: levels["prism"].update(notes=[]),
        lambda levels: levels.update(prism=None),
        lambda levels: levels["prism"].update(vetoes="none"),
        lambda levels: levels["prism"].update(prior_exclusions=[[TEST]]),
        lambda levels: levels["prism"]["decisions"].update({TEST: None}),
        lambda levels: levels["prism"]["decisions"].update({TEST: dict(action="wait")}),
        lambda levels: levels["prism"]["decisions"].update({TEST: dict(action="add")}),
        lambda levels: levels["safe-runner"]["decisions"].clear(),
    ],
)
def test_unknown_studies_and_shapes_stay_open(change):
    given = arguments()
    change(given["levels"])
    says(given, "undecided")


def test_a_test_without_a_protection_is_not_reconsidered():
    given = arguments()
    given["levels"] = {name: {} for name in STUDIES}
    says(given, "undecided")


# Section 4. The saved reason

INI = "[pytest]\naddopts = -v --tb=short\n"


@pytest.mark.parametrize(
    "both, first",
    [
        ({"pytest.ini": INI}, "Unsupported addopts at line 2"),
        ({"pytest.ini": INI, "pyproject.toml": None}, "Unsupported addopts at line 2"),
        ({"pytest.ini": "[pytest]\n# caf\u00e9\n"}, "Unsupported text or size in pytest.ini"),
        (
            {"pytest.ini": "[pytest]\n", "tox.ini": "[pytest]\n", "pyproject.toml": None},
            "Competing runner configurations",
        ),
        (
            {"setup.cfg": "[flake8]\nper file = 1\n", "pyproject.toml": None},
            "Unsupported or repeated option at line 2",
        ),
        (
            {
                "setup.cfg": "[options.entry_points]\nconsole_scripts =\n    a = app:b\n",
                "pyproject.toml": None,
            },
            "Unsupported section [options.entry_points] in setup.cfg",
        ),
        ({"pyproject.toml": None}, "Unverified runner binding at app/tools.py:2"),
        (
            {"pyproject.toml": None, "app/tools.py": None},
            "Unverified runner extension at tests/conftest.py",
        ),
    ],
)
def test_the_first_stop_has_to_be_the_saved_one(both, first):
    if "pytest.ini" in both and "pyproject.toml" not in both and "addopts" in first:
        first = TABLES  # The options are read after every file.
    given = arguments(both, saved=f"base: {first}; head: {first}")
    assert check(**given) is None
    given["levels"]["safe-runner"]["decisions"][TEST]["reason"] = f"base: {first}"
    says(given, "refused", "saved reason")
    given["levels"]["safe-runner"]["decisions"][TEST]["reason"] = "Runner contract drift"
    says(given, "refused", "saved reason")


def test_a_stop_of_one_revision_only():
    both = {"pyproject.toml": None, "app/tools.py": None, "tests/conftest.py": None}
    both["tests/test_core.py"] = "from app.core import used\n\n\ndef test_used():\n    used()\n"
    given = arguments(both, {"pyproject.toml": "[tool.ruff]\n"}, saved=f"head: {TABLES}")
    assert check(**given) is None
    given = arguments(both, saved=SAVED)
    says(given, "refused", "saved reason")


# Section 4. The rule `extension`

PLAIN = [
    CONFTEST + "\n\ndef helper(x=1, *, y: int = None) -> None:\n    return x\n",
    CONFTEST.replace('(scope="module")', ""),
    CONFTEST.replace("import pytest", "from pytest import fixture").replace("@pytest.", "@"),
    CONFTEST.replace('scope="module"', 'params=[1, 1], ids=("a", "b"), name="value"'),
]
LOOSE = {
    "an automatic fixture": CONFTEST.replace('scope="module"', "autouse=False"),
    "a hook": CONFTEST + "\n\ndef pytest_configure(config):\n    pass\n",
    "a hook variable": CONFTEST + '\n\ndef helper():\n    return "collect_ignore"\n',
    "a mutation word": CONFTEST + "\n\ndef helper(monkeypatch):\n    pass\n",
    "a module list": CONFTEST + "\n\ndef helper(sys):\n    return sys.modules\n",
    "a dotted mutation word": CONFTEST + "\n\ndef helper():\n    import importlib.util\n",
    "an assignment": CONFTEST + "\n\nLIMIT = 3\n",
    "a class": CONFTEST + "\n\nclass Helper:\n    pass\n",
    "a condition": CONFTEST + "\n\nif True:\n    pass\n",
    "a star import": CONFTEST.replace("import pytest", "import pytest\nfrom app import *"),
    "a call as scope": CONFTEST.replace('"module"', 'str("module")'),
    "a call as default": CONFTEST + "\n\ndef helper(x=dict()):\n    pass\n",
    "a call as annotation": CONFTEST + "\n\ndef helper(x: dict[str, int]):\n    pass\n",
    "another decorator": CONFTEST + "\n\n@helper\ndef more():\n    pass\n",
    "two decorators": CONFTEST.replace("@pytest", "@pytest.fixture\n@pytest"),
    "another fixture": CONFTEST.replace("import pytest", "import pytest_asyncio as pytest"),
    "a second binding": CONFTEST.replace("import pytest", "import pytest\nfrom app import pytest"),
}


@pytest.mark.parametrize("text", PLAIN)
def test_a_plain_extension_is_settled(text):
    assert check(**arguments({"tests/conftest.py": text})) is None


@pytest.mark.parametrize("name", LOOSE)
@pytest.mark.parametrize("where", ["both", "late"])
def test_an_extension_that_is_not_plain_stays_open(name, where):
    given = arguments()
    for side in ("base", "head") if where == "both" else ("head",):
        texts = given[side]
        texts["tests/conftest.py"] = LOOSE[name]
        whole = {**FILES, **texts}
        given["capture"][side] = capture(whole)
    says(sealed_again(given), "undecided", "tests/conftest.py")


def sealed_again(given):
    """The same claims with the digests of the changed sources."""
    from scripts.operation_record import digest

    for claim in given["claims"].values():
        for side in ("base", "head"):
            claim["record"][side]["source"] = digest(given[side])
    return given


def test_every_extension_of_the_snapshot_has_to_be_plain():
    other = {"other/conftest.py": "LIMIT = 3\n"}
    says(arguments(other), "undecided", "other/conftest.py")
    more = CONFTEST.replace("value", "other")
    deep = {"tests/test_core.py": None, "tests/unit/test_core.py": SOURCE}
    deep |= {"tests/unit/__init__.py": "", "tests/unit/conftest.py": more}
    test = "tests/unit/test_core.py::test_used"
    assert check(**arguments(deep, test=test)) is None
    deep["tests/unit/conftest.py"] = more + "\n\nLIMIT = 3\n"
    says(arguments(deep, test=test), "undecided", "tests/unit/conftest.py is not plain")


def test_an_extension_in_one_revision_stays_open():
    says(arguments({}, {"other/conftest.py": CONFTEST}), "undecided", "other/conftest.py")


# Section 4. The rule `binding`

BINDING = {
    "at the top": ({"app/tools.py": "import importlib\n"}, "app/tools.py"),
    "as a default": (
        {"app/tools.py": "def load(name=globals()):\n    return name\n"},
        "app/tools.py",
    ),
    "as a decorator": (
        {"app/tools.py": "@vars\ndef load():\n    return 1\n"},
        "app/tools.py",
    ),
    "as a method name": (
        {"app/tools.py": "class A:\n    def __getattr__(self, name):\n        return 1\n"},
        "app/tools.py",
    ),
    "in the root folder": ({"tools.py": FILES["app/tools.py"]}, "tools.py"),
    "in the test module": (
        {"tests/test_core.py": FILES["tests/test_core.py"] + "\n\ndef more():\n    vars()\n"},
        "tests/test_core.py:9 binds",
    ),
    "above a test module": ({"tests/__init__.py": FILES["app/tools.py"]}, "tests/__init__.py"),
    "in a loaded module": ({"app/__init__.py": FILES["app/tools.py"]}, "app/__init__.py"),
    "with a runner call": (
        {"app/tools.py": "def main():\n    import pytest\n    pytest.main()\n"},
        "app/tools.py",
    ),
}


@pytest.mark.parametrize("name", BINDING)
def test_a_binding_that_can_matter_stays_open(name):
    both, path = BINDING[name]
    says(arguments(both), "undecided", path)


def test_a_binding_in_a_function_that_nothing_loads_is_settled():
    text = "class A:\n    def load(self):\n        return self.__dict__, 'PYTEST_X'\n"
    assert check(**arguments({"app/tools.py": text})) is None


# Section 4. Stops that no rule settles

SOURCE = FILES["tests/test_core.py"]
NEVER = {
    "a star import": {"tests/test_core.py": "from app.core import *\n" + SOURCE},
    "a write": {"tests/test_core.py": SOURCE + "\n\nused.name = 1\n"},
    "a raise": {"tests/test_core.py": SOURCE + "\n\nif used is None:\n    raise ValueError\n"},
    "an assert": {"tests/test_core.py": SOURCE + "\n\nassert True\n"},
    "a lambda": {"tests/test_core.py": SOURCE + "\n\nf = lambda: 1\n"},
    "a skip": {"tests/test_core.py": "import pytest\n" + SOURCE + "\n\npytest.skip('no')\n"},
    "a default": {"tests/test_core.py": SOURCE + "\n\ndef f(x=lambda: 1):\n    pass\n"},
    "a setup": {"tests/test_core.py": SOURCE + "\n\ndef setup_module():\n    assert True\n"},
    "a runner name": {"app/pytest.py": ""},
    "a runner folder": {"_pytest/core.py": ""},
    "a syntax error": {"app/broken.py": "def\n"},
    "many files": {f"app/part{i}.py": "" for i in range(33)},
    "many characters": {"app/big.py": "#" * 150_001},
    "many nodes": {"app/big.py": "x = 1\n" * 8_000},
    "a nested runner file": {"tests/pytest.ini": "[pytest]\n"},
    "a virtual environment": {"env/bin/activate": ""},
}


NAMED = {"a virtual environment": "environment"}


@pytest.mark.parametrize("name", NEVER)
def test_a_stop_without_a_rule_keeps_the_test(name):
    given = arguments()
    for side in ("base", "head"):
        texts = {**FILES, **given[side], **NEVER[name]}
        given[side], given["capture"][side] = python(texts), capture(texts)
    path = next(iter(NEVER[name]))
    says(sealed_again(given), "undecided", "limit" if "many" in name else NAMED.get(name, path))


def test_setup_may_write_to_its_receiver_and_bodies_are_deferred():
    more = SOURCE + "\n\nclass TestMore:\n    def setup_method(self):\n        self.x = 1\n\n"
    more += "    def test_more(self):\n        assert self.x == 1\n"
    assert check(**arguments({"tests/test_core.py": more})) is None


@pytest.mark.parametrize("path", ["tests/check_core.py", "tests/test.py", "build/test_core.py"])
def test_the_name_and_the_folder_of_the_test_file(path):
    both = {path: SOURCE.replace("value", "").replace(" == ", " == 1")}
    says(arguments(both, test=f"{path}::test_used"), "undecided", path)


@pytest.mark.parametrize(
    "change, word",
    [
        (lambda tree: tree.update(truncated=True), "undecided"),
        (lambda tree: tree.pop("truncated"), "undecided"),
        (lambda tree: tree["tree"].append(tree["tree"][0]), "refused"),
        (lambda tree: tree["tree"].pop(), "refused"),
        (lambda tree: tree.update(sha="0" * 40), "refused"),
        (lambda tree: tree["tree"][-1].update(mode="120000"), "undecided"),
        (lambda tree: tree["tree"][-1].update(sha="0" * 40), "refused"),
        (lambda tree: tree["tree"].append(dict(path="x")), "undecided"),
        (lambda tree: tree.update(tree=None), "undecided"),
    ],
)
def test_the_tree_has_to_be_complete(change, word):
    given = arguments()
    change(given["capture"]["head"]["tree"])
    says(given, word)


def test_text_and_tree_have_to_agree():
    given = arguments()
    given["capture"]["head"]["texts"]["requirements.txt"] += "\n"
    says(given, "refused", "requirements.txt")
    given = arguments()
    extra = {**FILES, **EDIT, "app/late.py": "x = 1\n"}
    given["capture"]["head"] = capture(extra)
    says(given, "undecided", "app/late.py")


def test_a_module_among_the_root_texts_only_is_not_enough():
    given = arguments({"tools.py": "x = 1\n"})
    assert check(**given) is None
    for side in ("base", "head"):
        given[side].pop("tools.py")
    says(sealed_again(given), "undecided", "tools.py")


# Section 5. The settings


@pytest.mark.parametrize("side", ["base", "head"])
def test_a_missing_capture_stays_open(side):
    given = arguments()
    given["capture"][side] = None
    says(given, "undecided", side)


@pytest.mark.parametrize(
    "path, text",
    [
        ("requirements-dev.txt", "pytest\n"),
        ("requirements/dev.txt", "pytest\n"),
        ("docs/requirements.txt", "sphinx\n"),
        ("requirements.in", "pytest\n"),
        (".pytest.ini", "[pytest]\n"),
        ("pytest.toml", ""),
        ("tests/.pytest.toml", ""),
        ("sitecustomize.py", ""),
        ("ripple.egg-info/entry_points.txt", "[pytest11]\n"),
        ("Pipfile", "[packages]\n"),
        ("environment.yml", "dependencies: [pytest]\n"),
        ("ci/environment-dev.yaml", "dependencies: [pytest]\n"),
        ("setup.cfg", "[flake8]\n"),
        ("setup.py", "from setuptools import setup\nsetup(name='ripple-app')\n"),
    ],
)
def test_a_file_without_captured_text_stays_open(path, text):
    says(arguments({path: text}, hidden=(path,)), "undecided", path)


SETUP = """import os
from setuptools import find_packages, setup

with open("requirements.txt") as stream:
    needed = [line.strip() for line in stream]

setup(
    name="ripple-app",
    version="1.0",
    packages=find_packages(include=["app*"]),
    install_requires=needed,
    extras_require={"test": ["pytest-cov"]},
    entry_points={"console_scripts": ["ripple = app.core:used"]},
)
"""
POETRY = """[tool.poetry]
name = "ripple-app"
version = "1.0"
packages = [{ include = "app" }]
[tool.poetry.dependencies]
python = "^3.9"
requests = "*"
[tool.poetry.group.dev.dependencies]
pytest = "^7.0"
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
"""
HATCH = """[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
[project]
name = "ripple-app"
dynamic = ["version"]
[tool.hatch.version]
path = "app/__init__.py"
[tool.hatch.build.targets.wheel]
packages = ["app"]
"""
FLIT = """[build-system]
requires = ["flit_core >=3.2,<4"]
build-backend = "flit_core.buildapi"
[project]
name = "ripple-app"
dynamic = ["version", "description"]
[tool.flit.module]
name = "app"
"""
CFG = """[metadata]
name = ripple-app
version = attr: app.VERSION

[options]
packages = find:
install_requires =
    requests>=2

[options.packages.find]
include = app*

[options.extras_require]
test = pytest; pytest-cov

[tool:pytest]
testpaths = tests
addopts = -ra -q --no-cov --durations 5 -k "not slow"
filterwarnings =
    ignore::DeprecationWarning
"""
TOX = """[tox]
envlist = py39, py310

[testenv]
deps =
    -r{toxinidir}/requirements.txt
    py39: pytest-cov
commands = pytest {posargs}

[flake8]
max-line-length = 100
"""


@pytest.mark.parametrize(
    "both",
    [
        {"pyproject.toml": POETRY},
        {"pyproject.toml": HATCH},
        {"pyproject.toml": FLIT},
        {"setup.py": SETUP},
        {"tox.ini": "[pytest]\naddopts = -v\n\n[flake8]\nmax-line-length = 100\n"},
        {"setup.cfg": "[aliases]\ntest = pytest\n"},
        {"setup.cfg": CFG},
        {"pytest.ini": INI},
        {"pytest.ini": "[pytest]\nmarkers =\n    slow: takes long; really\nminversion = 6.0\n"},
        {"requirements.txt": "-r requirements-dev.txt\n", "requirements-dev.txt": "pytest\n-e .\n"},
        {"pyproject.toml": swap("version = ", 'readme = "caf\u00e9.md"\nversion = ')},
    ],
)
def test_ordinary_settings_are_understood(both):
    text = both.get("pyproject.toml") or ""
    first = TABLES if text.isascii() else "Unsupported text or size in pyproject.toml"
    assert check(**arguments(both, saved=f"base: {first}; head: {first}")) is None


def test_a_new_version_number_does_not_matter():
    assert check(**arguments({}, {"pyproject.toml": swap('"1.0"', '"1.1"')})) is None


def runner(line):
    return {"pytest.ini": f"[pytest]\n{line}\n"}


def tables(text):
    return {"pyproject.toml": PYPROJECT + text}


OPEN = {
    "an import mode": runner("addopts = --import-mode=importlib"),
    "a source path": runner("pythonpath = ."),
    "no cache plugin": runner("addopts = -p no:cacheprovider"),
    "a plugin": runner("addopts = -p app.plugin"),
    "an async mode": runner("asyncio_mode = auto"),
    "a loop scope": runner("asyncio_default_fixture_loop_scope = function"),
    "an unknown option": runner("addopts = --speed"),
    "an unknown key": runner("speed = 1"),
    "a fixed argument": runner("addopts = -v tests"),
    "a missing value": runner("addopts = -k --tb=short"),
    "an open quote": runner("addopts = -k 'slow"),
    "a comment in a value": runner("addopts = -v # loud"),
    "a used fixture": runner("usefixtures = value"),
    "a log level": runner("log_level = DEBUG"),
    "an error filter": runner("filterwarnings = error"),
    "an imported category": runner("filterwarnings = ignore::app.core.Loud"),
    "doctests": runner("addopts = --doctest-modules"),
    "a module as test path": runner("testpaths = app/core.py"),
    "an absent test path": runner("testpaths = nowhere"),
    "a repeated key": runner("addopts = -v\naddopts = -q"),
    "a repeated section": runner("addopts = -v\n[pytest]"),
    "an orphan": {"pytest.ini": "  addopts = -v\n"},
    "a foreign section": runner("[tool:pytest]"),
    "a control character": runner("addopts = -v\x0c"),
    "a long text": runner("#" * 40_000),
    "a runner section in the wrong file": {"setup.cfg": "[pytest]\naddopts = -v\n"},
    "a later file that disagrees": {
        "pytest.ini": "[pytest]\n",
        "pyproject.toml": swap("addopts", 'python_files = ["check_*.py"]\naddopts'),
    },
    "a later file with an unknown option": {
        "pytest.ini": "[pytest]\n",
        "pyproject.toml": swap("addopts", "speed = 1\naddopts"),
    },
    "a skipped path": runner("norecursedirs = docs/old"),
    "a skipped folder": runner("norecursedirs = docs test*"),
    "a skipped folder in the table": {
        "pyproject.toml": swap("addopts", "norecursedirs='tests'\naddopts")
    },
    "an unknown tool": tables("[tool.speed]\nfast = true\n"),
    "a native table": {"pyproject.toml": "[tool.pytest]\naddopts = ['-v']\n"},
    "an unknown table": {"pyproject.toml": "[speed]\nfast = true\n"},
    "an entry point": tables("[project.entry-points.pytest11]\nripple = 'app.core'\n"),
    "a coverage plugin": tables("[tool.coverage.run]\nplugins = ['app.core']\n"),
    "a build hook": tables("[tool.hatch.build.hooks.custom]\npath = 'x.py'\n"),
    "an unknown backend": {"pyproject.toml": swap("setuptools.build_meta", "app.build")},
    "a backend path": {
        "pyproject.toml": swap("build-backend", 'backend-path = ["."]\nbuild-backend')
    },
    "an unknown plugin": {"pyproject.toml": swap("pytest-mock", "pytest-speed")},
    "an old runner": {"pyproject.toml": swap("pytest>=7", "pytest<6")},
    "a broken table": {"pyproject.toml": PYPROJECT + "[["},
    "a plugin in a list": {"requirements.txt": "pytest\nspeed_pytest\n"},
    "a link in a list": {"requirements.txt": "git+https://example.org/x.git\n"},
    "an absent list": {"requirements.txt": "-r more.txt\n"},
    "a start with tox": {"tox.ini": TOX},
    "a replaced command": {"setup.py": SETUP.replace("version=", "cmdclass={}, version=")},
    "compiled modules": {"setup.py": SETUP.replace("version=", "ext_modules=[], version=")},
    "unknown arguments": {"setup.py": SETUP.replace("version=", "**os.environ, version=")},
    "a computed name": {"setup.py": SETUP.replace('"ripple-app"', "os.name")},
    "two setups": {"setup.py": SETUP + "setup(name='ripple-app')\n"},
    "a runner entry point": {"setup.py": SETUP.replace("console_scripts", "pytest11")},
    "a hidden list": {"setup.py": SETUP.replace('"requirements.txt"', '"docs/require.txt"')},
    "a plugin in setup.py": {"setup.py": SETUP.replace("pytest-cov", "pytest-speed")},
    "an entry point in setup.cfg": {
        "setup.cfg": CFG + "[options.entry_points]\npytest11 =\n    a = app.core\n"
    },
    "an unknown section in setup.cfg": {"setup.cfg": CFG + "[global]\nsetup-hooks = app.hook\n"},
}


# The older policy already stopped at the text of these files, before it read `pyproject.toml`.
FIRST = {
    "a repeated key": "Unsupported or repeated option at line 3",
    "a repeated section": "Repeated section at line 3",
    "an orphan": "Orphan continuation at line 1",
    "a foreign section": "Unsupported section [tool:pytest] in pytest.ini",
    "a control character": "Unsupported text or size in pytest.ini",
    "a long text": "Unsupported text or size in pytest.ini",
    "a broken table": "Malformed runner evidence",
}


@pytest.mark.parametrize("name", OPEN)
def test_a_setting_that_is_not_understood_stays_open(name):
    first = FIRST.get(name, TABLES)
    given = arguments(OPEN[name], saved=f"base: {first}; head: {first}")
    assert all(claim["record"] for claim in given["claims"].values())
    says(given, "undecided")


COMMANDS = [
    "PYTEST_ADDOPTS",
    "--import-mode=append",
    "--rootdir=app",
    "--confcutdir app",
    "--override-ini=x=y",
    "--pyargs app",
    "--cov=app",
    "--cov-report xml",
    "-p app.plugin",
    "-papp.plugin",
    "-vp app.plugin",
    "-c other.ini",
    "-o addopts=-v",
]


@pytest.mark.parametrize("option", COMMANDS)
@pytest.mark.parametrize("side", ["base", "head"])
def test_a_command_in_any_root_text_may_load_a_plugin(option, side):
    given = arguments({"setup.cfg": f"[aliases]\ntest = pytest {option}\n"})
    says(given, "undecided", "setup.cfg")
    notes = {"NOTICE": f"Run pytest {option} here.\n"}
    given = arguments(
        notes if side == "base" else {"NOTICE": ""}, None if side == "base" else notes
    )
    says(given, "undecided", "NOTICE")


STARTS = ["PYTHONPATH=src", "tox", "[TestEnv]", "Nox -s", "[tool.poe.tasks]", "taskipy", "PIXI"]
STARTS += ["[tool.hatch.envs.test]", "[tool.hatch . env]", "[tool.pdm.scripts]", "tox-uv"]


@pytest.mark.parametrize("word", STARTS)
def test_a_text_that_describes_another_start_keeps_the_test(word):
    given = arguments({"NOTICE": f"See {word} here.\n"})
    says(given, "undecided", "NOTICE")
    assert check(**given, quiet=True) == check(**given)


def test_longer_words_describe_no_start():
    text = "Toxic poems by a poet, an equinox, a pixie, hatchling, hatch.environs, pythonpath\n"
    assert check(**arguments({"NOTICE": text})) is None


@pytest.mark.parametrize("path", ["test_notes.txt", "docs/test.txt", "tests/data/testing.txt"])
def test_a_text_that_runs_as_a_doctest_keeps_the_test(path):
    given = arguments({}, {path: ""}, hidden=(path,))
    says(given, "undecided", path)
    assert check(**given, quiet=True) == check(**given)
    assert check(**arguments({"docs/notes_test.txt": "", "docs/test.rst": ""})) is None


def test_other_words_with_a_dash_are_no_option():
    text = "Non-profit, up-to-date, --no-cov, -r list.txt, -k name, python -m pytest - ok\n"
    assert check(**arguments({"NOTICE": text, **runner("norecursedirs = docs .git *.egg")})) is None


@pytest.mark.parametrize(
    "late",
    [
        runner("python_functions = test_*"),
        {"pyproject.toml": swap("pytest>=7", "pytest>=8")},
        {"pyproject.toml": swap("ripple-app", "ripple-two")},
        {"pyproject.toml": swap('"app*"', '"a*"')},
        {"pyproject.toml": swap("setuptools.build_meta", "hatchling.build")},
    ],
)
def test_a_changed_setting_keeps_the_test(late):
    says(arguments({}, late), "refused", "differ")


BOXED = "from app.core import used\n\n\nclass TestCore:\n    def test_used(self):\n"
BOXED += "        assert used() == 1\n"
CASE = BOXED.replace("from app", "import unittest\n\nfrom app").replace(
    "TestCore:", "Core(unittest.TestCase):"
)
LOOKALIKE = CASE.replace("import unittest\n", "from app import unittest\n")


@pytest.mark.parametrize(
    "line, text, name, good",
    [
        ("python_files = test_*.py", BOXED, "TestCore.test_used", True),
        ("python_files = check_*.py", BOXED, "TestCore.test_used", False),
        ("python_files = tests/test_*.py", BOXED, "TestCore.test_used", False),
        ("python_files =", BOXED, "TestCore.test_used", False),
        ("python_classes = Test*", BOXED, "TestCore.test_used", True),
        ("python_classes = *Suite", BOXED, "TestCore.test_used", False),
        ("python_functions = test_* check_*", BOXED, "TestCore.test_used", True),
        ("python_functions = check", BOXED, "TestCore.test_used", False),
        ("minversion = 6", CASE, "Core.test_used", True),
    ],
)
def test_the_names_of_the_test_match(line, text, name, good):
    given = arguments(
        {"tests/test_core.py": text} | runner(line), test=f"tests/test_core.py::{name}"
    )
    if good:
        assert check(**given) is None
    else:
        says(given, "undecided", line.partition(" ")[0])


@pytest.mark.parametrize(
    "text", [BOXED.replace("TestCore", "Core"), LOOKALIKE, CASE + "\n\nunittest = None\n"]
)
def test_a_lookalike_of_a_test_case_needs_a_matching_name(text):
    given = arguments()
    given["test"] = test = "tests/test_core.py::Core.test_used"
    given["levels"] = levels(test=test)
    for side in ("base", "head"):
        texts = {**FILES, **given[side], "tests/test_core.py": text}
        given[side], given["capture"][side] = python(texts), capture(texts)
    for claim in given["claims"].values():
        claim["record"]["test"] = test
    says(sealed_again(given), "undecided", "python_classes")


@pytest.mark.parametrize(
    "both",
    [
        {"tests/test_core.py": "import ripple_app\n" + SOURCE},
        {"tests/test_core.py": "import shipped\n" + SOURCE, "src/shipped/fast.pyx": "x = 1\n"},
        {
            "tests/test_core.py": "import other_name\n" + SOURCE,
            "pyproject.toml": PYPROJECT + '[tool.setuptools.package-dir]\nother_name = "app"\n',
        },
    ],
)
def test_a_package_of_the_project_is_no_outside_package(both):
    given = arguments(both)
    assert all(claim["record"] for claim in given["claims"].values())
    says(given, "undecided", "provide")


# Section 6. The proof


@pytest.mark.parametrize("name", ["sealed", "extended"])
@pytest.mark.parametrize(
    "change, word",
    [
        (lambda claim: claim.update(record=None), "refused"),
        (lambda claim: claim.update(record=None, open=[["paths", "a limit"]]), "refused"),
        (lambda claim: claim.update(open=[["reach", "internal KeyError"]]), "refused"),
        (lambda claim: claim.update(refused="disagrees: x"), "refused"),
        (lambda claim: claim["record"].update(claim="reach"), "refused"),
        (lambda claim: claim["record"].update(claim="reach", refused="x"), "refused"),
        (lambda claim: claim["record"].update(test="tests/test_core.py::test_x"), "refused"),
        (lambda claim: claim["record"]["head"].update(source="0" * 64), "refused"),
        (lambda claim: claim["record"]["head"]["loaded"].pop(), "refused"),
        (lambda claim: claim["record"]["base"]["entered"].pop(), "refused"),
        (lambda claim: claim["record"].update(assumptions=[]), "refused"),
        (lambda claim: claim["record"].pop("tier"), "refused"),
        (lambda claim: claim.update(verdict="confirmed"), "undecided"),
        (lambda claim: claim.pop("open"), "undecided"),
    ],
)
def test_a_claim_that_is_not_complete_keeps_the_test(name, change, word):
    given = arguments()
    change(given["claims"][name])
    says(given, word)


def test_both_claims_are_needed():
    given = arguments()
    given["claims"].pop("extended")
    says(given, "undecided")
    given = arguments()
    given["claims"]["third"] = given["claims"]["sealed"]
    says(given, "undecided")


def test_both_checkers_are_asked_again(monkeypatch):
    for name in ("avoid_check", "metaclass_avoid_check"):
        for answer, word in (("disagrees: x", "refused"), ("undecided: x", "undecided")):
            with monkeypatch.context() as patch:
                patch.setattr(
                    getattr(protection_check, name), "check", lambda *_, answer=answer: answer
                )
                says(arguments(), word)


# Section 6. Hidden starts and names


HIDDEN = {
    "a function": "def setup():\n    pass\n",
    "a late function": "async def teardown():\n    pass\n",
    "a method": "class Box:\n    def setup_package(self):\n        pass\n",
    "an inner function": "def more():\n    def teardown_package():\n        pass\n",
    "an import": "from app.core import used as setup\n",
    "another name": "from app.core import used\n\nteardown = used\n",
}


@pytest.mark.parametrize("name", HIDDEN)
@pytest.mark.parametrize("path", ["tests/__init__.py", "tests/test_core.py"])
def test_a_hidden_start_keeps_the_test(name, path):
    text = HIDDEN[name] + "\n\n" + FILES[path]
    given = arguments({}, {path: FILES[path]})
    for side in ("base", "head"):
        texts = {**FILES, **given[side]} | ({path: text} if side == "head" else {})
        given[side], given["capture"][side] = python(texts), capture(texts)
    sealed_again(given)
    says(given, "undecided", path, "older")
    assert check(**given, quiet=True) == check(**given)


def test_a_hidden_start_in_an_extension_keeps_the_test():
    given = arguments({"tests/conftest.py": CONFTEST + "\n\ndef setup():\n    pass\n"})
    says(given, "undecided", "tests/conftest.py", "older")


def test_a_hidden_start_elsewhere_does_not_matter():
    both = {"app/tools.py": "def setup():\n    pass\n", "setup.py": SETUP}
    both["tests/test_core.py"] = SOURCE + "\n\ndef setup_more():\n    pass\n"
    assert check(**arguments(both)) is None


@pytest.mark.parametrize(
    "path", ["lib/app/core.py", "core.py", "lib/app/__init__.py", "lib/app.py", "app.py"]
)
def test_a_loaded_module_with_a_second_file_keeps_the_test(path):
    for sides in (("base", "head"), ("base",), ("head",)):
        given = arguments()
        for side in sides:
            texts = {**FILES, **given[side], path: ""}
            given[side], given["capture"][side] = python(texts), capture(texts)
        sealed_again(given)
        says(given, "undecided", path, "second file")
        assert check(**given, quiet=True) == check(**given)


def test_a_second_file_that_does_not_count():
    assert check(**arguments({"lib/app/tools.py": "", "lib/score.py": ""}), quiet=True) is None
    root = {"conftest.py": CONFTEST.replace("value", "other"), "setup.py": SETUP}
    assert check(**arguments(root)) is None


# Section 6. Other files of the same run


@pytest.mark.parametrize("path", ["tests/test_more.py", "app/more_test.py", "app/test.py"])
def test_a_second_test_module_keeps_the_test(path):
    says(arguments({path: "x = 1\n"}), "undecided", f"{path} is another test module")
    given = arguments({}, {path: "x = 1\n"})
    says(given, "undecided", f"{path} is another test module")


def test_a_second_module_of_the_configured_pattern_keeps_the_test():
    line = runner("python_files = test_*.py check_*.py")
    assert check(**arguments(line)) is None
    says(arguments(line | {"app/check_more.py": ""}), "undecided", "app/check_more.py is another")
    assert check(**arguments({"app/check_more.py": ""})) is None


def test_an_extension_that_the_proof_did_not_run_keeps_the_test():
    given = arguments({"other/conftest.py": CONFTEST})
    says(given, "undecided", "other/conftest.py", "did not run")


@pytest.mark.parametrize("path", ["tests/__init__.py", "tests/conftest.py"])
@pytest.mark.parametrize("name", ["sealed", "extended"])
@pytest.mark.parametrize("side", ["base", "head"])
def test_both_records_ran_every_file_above_the_test(path, name, side):
    given = arguments()
    given["claims"][name]["record"][side]["loaded"].remove(path)
    says(given, "undecided", path, "did not run")


# The diagnostic arm that leaves out the rules about other files of the same run

SECOND = {"tests/test_more.py": "x = 1\n"}


@pytest.mark.parametrize("both", [SECOND, {"other/conftest.py": CONFTEST}])
def test_the_quiet_check_leaves_out_other_files_of_the_run(both):
    given = arguments(both)
    assert check(**given, quiet=True) is None
    for strict in ({}, dict(quiet=False), dict(quiet=1), dict(quiet="True"), dict(quiet=None)):
        assert check(**given, **strict).startswith("undecided: ")
    with pytest.raises(TypeError):
        check(*given.values(), True)


def test_the_quiet_check_confirms_what_the_strict_one_confirms():
    assert check(**arguments(), quiet=True) is None


def spoil_level(given):
    row = dict(action="retain", kind="driver", reason="Unverified driver")
    given["levels"]["atlas"]["decisions"] = {TEST: row}


def spoil_reason(given):
    given["levels"]["safe-runner"]["decisions"][TEST]["reason"] = "Runner contract drift"


def spoil_proof(given):
    given["claims"]["extended"]["open"] = [["reach", "internal KeyError"]]


@pytest.mark.parametrize(
    "both, spoil, word",
    [
        ({}, spoil_level, "refused: atlas"),
        ({}, spoil_reason, "refused: the saved reason"),
        ({"other/conftest.py": "LIMIT = 3\n"}, None, "undecided: other/conftest.py is not plain"),
        ({"tests/test_more.py": "assert True\n"}, None, "undecided: tests/test_more.py:1 may end"),
        (runner("norecursedirs = docs/old"), None, "undecided: norecursedirs"),
        ({"NOTICE": "pytest -p app.plugin\n"}, None, "undecided: NOTICE"),
        ({"NOTICE": "Run tox.\n"}, None, "undecided: NOTICE"),
        ({"docs/test_notes.txt": ""}, None, "undecided: docs/test_notes.txt"),
        (runner("python_functions = check"), None, "undecided: python_functions"),
        ({}, spoil_proof, "refused: the extended claim"),
    ],
)
def test_the_quiet_check_keeps_every_other_rule(both, spoil, word):
    given = arguments(SECOND | both)
    if spoil:
        spoil(given)
    assert check(**given, quiet=True).startswith(word)


def test_the_quiet_check_still_asks_both_checkers():
    given = arguments(SECOND)
    given["claims"]["sealed"]["record"]["head"]["loaded"].remove("tests/conftest.py")
    assert check(**given, quiet=True).startswith("refused: the checker of milestone 96")


def test_a_reached_test_has_no_way_out():
    source = SOURCE.replace("import used", "import other, used").replace("used()", "other()")
    given = arguments({"tests/test_core.py": source})
    assert given["claims"]["sealed"]["record"] is None
    says(given, "refused")
    forged = arguments()["claims"]
    given["claims"] = forged
    says(sealed_again(given), "refused")


# Section 7. Nothing leaves the check but one string


def test_an_exception_becomes_an_answer(monkeypatch):
    def broken(*_):
        raise LookupError("no")

    monkeypatch.setattr(protection_check.avoid_check, "check", broken)
    assert check(**arguments()) == "undecided: the check stopped with LookupError"


@pytest.mark.parametrize("name", ["base", "head", "capture", "levels", "test", "claims"])
@pytest.mark.parametrize("value", [None, 3, [], {}, "x", {"x": None}, {3: 4}])
def test_malformed_inputs_become_an_answer(name, value):
    says(arguments() | {name: value}, "undecided")


@pytest.mark.parametrize("test", ["tests/test_core.py", "tests/test_core.py::", "::test_used"])
def test_an_id_that_names_no_test(test):
    says(arguments() | dict(test=test), "undecided")
