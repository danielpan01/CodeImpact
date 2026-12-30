"""Every setting is a small authored text. Nothing here starts a runner or reads a project."""

from hashlib import sha1
from itertools import combinations
from pathlib import Path
from textwrap import indent

import iniconfig
import pytest

ROOT = Path(__file__).resolve().parents[1]
NOTHING = {"requirements.txt": "attrs\n"}  # a capture without any relevant setting


@pytest.fixture(scope="module")
def s():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import runner_settings

        yield runner_settings


def option(text, file="pytest.ini"):
    return {file: f"[{'tool:pytest' if file == 'setup.cfg' else 'pytest'}]\n{text}\n"}


def toml(text):
    return {"pyproject.toml": text + "\n"}


def ini_options(text):
    return toml("[tool.pytest.ini_options]\n" + text)


def setup(text):
    return {"setup.py": f"from setuptools import setup\n{text}\n"}


def scope(key):
    return (
        option(f"{key} = session"),
        ("pytest.ini", 2, ("session",)),
        option(f"{key} = module"),
        (option(f"{key} = Session"), "not understood"),
        (option(f"{key} ="), "not understood"),
    )


# For each key a normal text, its file, line and value, another valid text, then an ambiguous and
# a corrupted text with the reason that has to stop them.
FACTS = {
    "python_files": (
        option("; names\npython_files = check_*.py"),
        ("pytest.ini", 3, ("check_*.py",)),
        option("python_files = spec_*.py"),
        (
            option("python_files = check_*.py") | option("python_files = spec_*.py", "tox.ini"),
            "tox.ini:1 python_files disagrees with pytest.ini",
        ),
        (option('python_files = "check_*.py'), "malformed: No closing quotation"),
    ),
    "python_classes": (
        option("python_classes =\n    Check\n    *Case", "setup.cfg"),
        ("setup.cfg", 2, ("Check", "*Case")),
        option("python_classes = Check", "setup.cfg"),
        (option("python_classes = Check\npython_classes = Case", "setup.cfg"), "line 3 repeats"),
        (ini_options('python_classes = ["Check", 3]'), "malformed"),
    ),
    "python_functions": (
        ini_options('python_functions = ["check", "it_*"]'),
        ("pyproject.toml", 2, ("check", "it_*")),
        ini_options('python_functions = "check"'),
        (toml('[tool.pytest]\npython_functions = ["check"]'), "read by pytest 9"),
        (ini_options('python_functions = "check("'), "not understood"),
    ),
    "pythonpath": (
        option("pythonpath = src", "tox.ini"),
        ("tox.ini", 2, ("src",)),
        option("pythonpath = . src", "tox.ini"),
        (option("pythonpath = vendor", "tox.ini"), "vendor has a value that is not understood"),
        (option("pythonpath src", "tox.ini"), "line 2 is no option"),
    ),
    "--import-mode": (
        option("addopts = -v\n    --import-mode=importlib"),
        ("pytest.ini", 2, ("importlib",)),
        option("addopts = --import-mode append"),
        (option("addopts = --import-mode=append --import-mode=importlib"), "given twice"),
        (option("addopts = --import-mode"), "missing or impossible value"),
    ),
    "-p": (
        option("addopts = -p no:warnings"),
        ("pytest.ini", 2, ("no:warnings",)),
        option("addopts = -pno:doctest"),
        (option("addopts = -p tides"), "imports a plugin module"),
        (option("addopts = -p -v"), "missing or impossible value"),
    ),
    "asyncio_mode": (
        option("asyncio_mode = auto"),
        ("pytest.ini", 2, ("auto",)),
        option("asyncio_mode = strict"),
        (option("asyncio_mode = legacy"), "not understood"),
        (ini_options('asyncio_mode = ["auto"]'), "not understood"),
    ),
    "asyncio_default_fixture_loop_scope": scope("asyncio_default_fixture_loop_scope"),
    "asyncio_default_test_loop_scope": scope("asyncio_default_test_loop_scope"),
    "pytest": (
        {"requirements.txt": "attrs\npytest >=7  # runner\n"},
        ("requirements.txt", 2, "pytest >=7"),
        {"requirements.txt": "pytest>=8\n"},
        ({"requirements.txt": "pytest<6\n"} | ini_options(""), "ignores pyproject.toml"),
        ({"tox.ini": "[testenv]\ndeps = pytest{env:VERSION}\n"}, "not understood"),
    ),
    "plugin": (
        {"Pipfile": '[packages]\nattrs = "*"\n[dev-packages]\npytest-mock = "==3.1"\n'},
        ("Pipfile", 4, 'pytest-mock "==3.1"'),
        {"Pipfile": '[dev-packages]\npytest-mock = "==3.2"\n'},
        ({"requirements.txt": "-e git+https://example.org/pytest-mock\n"}, "not understood"),
        ({"requirements.txt": "pytest-mock==\n"}, "not understood"),
    ),
    "project": (
        toml('[project]\nversion = "1"\nname = "tide-table"'),
        ("pyproject.toml", 3, "tide-table"),
        toml('[project]\nname = "tides"'),
        (setup("setup(name=NAME)"), "computed or malformed"),
        (toml('[project]\nname = ["tide-table"]'), "computed or malformed"),
    ),
    "build-backend": (
        toml('[build-system]\nbuild-backend = "hatchling.build"'),
        ("pyproject.toml", 2, "hatchling.build"),
        toml('[build-system]\nbuild-backend = "flit_core.buildapi"'),
        (
            toml('[build-system]\nbuild-backend = "hatchling.build"\nbackend-path = ["."]'),
            "backend-path is a build hook",
        ),
        (toml("[build-system]\nbuild-backend = []"), "unknown build backend"),
    ),
    "tool.setuptools.package-dir": (
        toml('[tool.setuptools.package-dir]\ntide = "lib"'),
        ("pyproject.toml", 1, '{"tide": "lib"}'),
        toml('[tool.setuptools]\npackage-dir = {tide = "."}'),
        (
            toml('[tool.setuptools]\npackage-dir = {tide = "lib"}\next-modules = []'),
            "ext-modules is a build hook",
        ),
        (toml("[tool.setuptools.package-dir]\ntide = lib"), "does not parse"),
    ),
    "options.package_dir": (
        {"setup.cfg": "[options]\npackage_dir =\n    = src\n"},
        ("setup.cfg", 2, "= src"),
        {"setup.cfg": "[options]\npackage_dir =\n    tide = lib\n"},
        ({"setup.cfg": "[options]\npackage_dir =\n    = a\n[options]\n"}, "line 4 repeats"),
        ({"setup.cfg": "[options\npackage_dir =\n    = src\n"}, "line 1 is no section header"),
    ),
    "options.packages.find": (
        {"setup.cfg": "[options.packages.find]\nwhere = src\n"},
        ("setup.cfg", 2, "where = src"),
        {"setup.cfg": "[options.packages.find]\nwhere = lib\n"},
        ({"setup.cfg": "[options.packages.find]\nwhere = a\nwhere = b\n"}, "line 3 repeats where"),
        ({"setup.cfg": "[options.packages.find]\n    where = src\n"}, "line 2 continues nothing"),
    ),
    "setup.package_dir": (
        setup('setup(\n    package_dir=\n    {"": "src"},\n)'),
        ("setup.py", 3, "{'': 'src'}"),
        setup('setup(package_dir={"": "lib"})'),
        (setup("setup(package_dir=folders)"), "package_dir is computed"),
        (setup('setup(package_dir={"": "src"}'), "does not parse"),
    ),
    "setup.use_scm_version": (
        setup('setup(use_scm_version={"write_to": "tide/_version.py"})'),
        ("setup.py", 2, "{'write_to': 'tide/_version.py'}"),
        setup("setup(use_scm_version=True)"),
        (setup("setup(use_scm_version=options())"), "use_scm_version is computed"),
        (setup("setup(use_scm_version=)"), "does not parse"),
    ),
}


@pytest.mark.parametrize("key", FACTS)
def test_a_normal_text_yields_the_fact_with_its_line(s, key):
    normal, (file, line, value), *_ = FACTS[key]
    result = s.compare(normal, normal)
    assert (result.status, result.open, result.changes) == ("supported", (), ())
    assert [f for f in result.facts if f.key == key] == [
        s.Fact(side, file, key, value, line) for side in ("base", "head")
    ]


@pytest.mark.parametrize("kind", ["ambiguous", "corrupted"])
@pytest.mark.parametrize("key", FACTS)
def test_an_unclear_text_is_unsupported_on_either_side(s, key, kind):
    normal, _, _, *unclear = FACTS[key]
    text, note = unclear[kind == "corrupted"]
    for side, pair in (("base", (text, text)), ("base", (text, normal)), ("head", (normal, text))):
        result = s.compare(*pair)
        assert result.status == "unsupported"
        assert result.open[0].side == side
        assert result.reason == str(result.open[0])
        assert note in result.reason


@pytest.mark.parametrize("key", FACTS)
def test_a_fact_supplied_changed_or_removed_is_a_change(s, key):
    normal, _, other, *_ = FACTS[key]
    for pair in ((NOTHING, normal), (normal, other), (other, normal), (normal, NOTHING)):
        result = s.compare(*pair)
        assert result.status == "changed"
        assert result.open == ()
        assert key in {name for name, *_ in result.changes}


def test_every_layout_key_is_a_fact(s):
    for key in sorted(s.LAYOUT - {"options.packages.find"}):
        table, _, name = key.rpartition(".")
        pair = []
        for value in ("tide", "tides"):
            if table == "setup":
                pair.append(setup(f"setup({name}='{value}')"))
            elif table in ("options", "files"):
                pair.append({"setup.cfg": f"[{table}]\n{name} = {value}\n"})
            else:
                pair.append(toml(f'[{table}]\n{name} = "{value}"'))
        assert s.compare(pair[0], pair[0]).status == "supported"
        result = s.compare(*pair)
        assert (result.status, [c[0] for c in result.changes]) == ("changed", [key])
        assert result.names == {"tide", "tides"}


def test_an_explicit_default_equals_an_omitted_one(s):
    written = "python_files = test_*.py *_test.py\npython_classes = Test\npython_functions = test"
    written += "\naddopts = --import-mode=prepend"
    result = s.compare(option(written), NOTHING)
    assert (result.status, result.changes) == ("supported", ())


def test_absent_text_is_missing_and_never_a_default(s):
    for pair, where in (
        ((None, NOTHING), "base"),
        ((NOTHING, None), "head"),
        ((None, None), "base and head"),
        # A plain empty mapping may be a capture that was never made.
        (({}, NOTHING), "base"),
    ):
        result = s.compare(*pair)
        assert result == s.Settings("missing", f"no captured configuration in {where}")


def test_a_setup_script_without_its_text_is_missing(s):
    known = setup("setup(name='tide')")
    unread = option("usefixtures = tide") | {"setup.py": None}
    for pair, where in (
        ((unread, known), "base"),
        ((known, unread), "head"),
        ((unread, unread), "base and head"),
    ):
        reason = f"the text of setup.py was not passed for {where}"
        assert s.compare(*pair) == s.Settings("missing", reason)


# A text that makes the file active, in the order in which pytest looks.
ACTIVE = {
    "pytest.ini": "",
    ".pytest.ini": "[pytest]\n",
    "pyproject.toml": "[tool.pytest.ini_options]\n",
    "tox.ini": "[pytest]\n",
    "setup.cfg": "[tool:pytest]\n",
}
IDLE = {"pyproject.toml": "[tool.black]\n", "tox.ini": "[tox]\n", "setup.cfg": "[metadata]\n"}


def runners(result, side="head"):
    keys = ("runner", "ignored runner")
    return [(f.key, f.file) for f in result.facts if f.side == side and f.key in keys]


def test_only_the_first_active_file_is_used(s):
    for size in range(1, len(ACTIVE) + 1):
        for files in combinations(ACTIVE, size):
            texts = IDLE | {file: ACTIVE[file] for file in reversed(files)}
            result = s.compare(texts, texts)
            assert result.status == "supported"
            rest = [("ignored runner", file) for file in files[1:]]
            assert runners(result) == [("runner", files[0]), *rest]


def test_no_runner_section_is_a_positive_fact(s):
    for texts in (IDLE, s.Inventory()):
        result = s.compare(texts, texts)
        assert result.status == "supported"
        assert runners(result) == [("runner", None)]
    # Moving harmless options into a new file changes the evidence and no relevant fact.
    result = s.compare(IDLE, IDLE | option("addopts = -v"))
    assert (result.status, result.changes) == ("supported", ())
    assert runners(result, "base") != runners(result, "head")


def test_a_later_file_may_repeat_but_not_contradict_the_first(s):
    first = option("python_files = check_*.py\naddopts = -v")
    same = first | ini_options('python_files = ["check_*.py"]')
    result = s.compare(same, same)
    assert result.status == "supported"
    assert {f.file for f in result.facts if f.key == "python_files"} == {"pytest.ini"}
    for later, note in (
        ("", "pyproject.toml:1 python_files disagrees with pytest.ini"),
        ('python_files = "check_*.py"\nusefixtures = "tide"', "starts a fixture"),
    ):
        texts = first | ini_options(later)
        result = s.compare(texts, texts)
        assert result.status == "unsupported"
        assert note in result.reason


@pytest.mark.parametrize(
    "texts",
    [
        {"setup.cfg": "[pytest]\naddopts = -v\n"},
        {"tox.ini": "[tool:pytest]\naddopts = -v\n"},
        {"pytest.ini": "[tool:pytest]\n"},
        toml("[pytest.ini_options]"),
        toml('[tool.pytest_env]\nTIDE = "1"'),
    ],
)
def test_a_runner_section_in_the_wrong_file_is_unsupported(s, texts):
    assert "is no runner section of this file" in s.compare(texts, texts).reason


@pytest.mark.parametrize(
    "text",
    [
        "addopts = -vvl -q --tb=short --color yes -r fE",
        "addopts = --cov --cov-report=term-missing",
        "addopts = --cov src/ --cov-fail-under 85",
        "addopts = --strict-markers --maxfail=2 --durations 5 -k 'not slow' -m fast",
        "addopts = -o junit_family=legacy --junitxml=out.xml",
        "addopts = -W ignore::DeprecationWarning",
        "cache_dir = .tmp",
        "doctest_optionflags = ELLIPSIS",
        "filterwarnings =\n    ignore\n    default:old:pytest.PytestWarning:tide:3",
        "log_cli = true",
        "markers =\n    slow: it's slow\n    net",
        "minversion = 7.0",
        "norecursedirs = build",
        "testpaths = tests checks/test_tide.py",
        "timeout = 30",
        "xfail_strict = true",
    ],
)
def test_a_harmless_option_may_differ_and_is_recorded(s, text):
    key = text.partition(" =")[0]
    for pair, lines in (((text, ""), (2, None)), (("", text), (None, 2))):
        result = s.compare(*map(option, pair))
        assert (result.status, result.open, result.changes) == ("supported", (), ())
        assert result.differences == (("pytest.ini", f"pytest.{key}", *lines),)


@pytest.mark.parametrize(
    "text, note",
    [
        ("usefixtures = tide", "starts a fixture for every collected test"),
        ("DJANGO_SETTINGS_MODULE = tide.settings", "starts Django"),
        ("addopts = --ds=tide.settings", "starts Django"),
        ("env =\n    TIDE=1", "changes the environment"),
        ("log_level = DEBUG", "more project log records"),
        ("addopts = --log-cli-level INFO", "more project log records"),
        ("filterwarnings =\n    ignore\n    error::DeprecationWarning", "into exceptions"),
        ("addopts = -W error", "into exceptions"),
        ("filterwarnings = ignore::tide.TideWarning", "imports the module of its category"),
        ("filterwarnings = i", "filter that is not understood"),
        ("filterwarnings = ignore::int", "filter that is not understood"),
        ("filterwarnings = ignore:a:Warning:b:1:2", "filter that is not understood"),
        ("testpaths = tide.py tests", "imports a project module as a test"),
        ("addopts = --doctest-modules", "to find doctests"),
        ("addopts = --doctest-glob *.md", "to find doctests"),
        ("addopts = --pyargs tide", "which roots or conftest files"),
        ("addopts = --noconftest", "which roots or conftest files"),
        ("addopts = --confcutdir=tests", "which roots or conftest files"),
        ("addopts = -c other.ini", "which roots or conftest files"),
        ("addopts = -n4", "over processes"),
        ("addopts = --numprocesses auto", "over processes"),
        ("addopts = --random-order", "reorders tests"),
        ("addopts = -v tests", "tests is a fixed argument"),
        ("addopts = --cov @options.txt", "@options.txt is a fixed argument"),
        ("addopts = -o python_files=check.py", "overrides an option that matters"),
        ("addopts = -o xfail_strict", "overrides an option that matters"),
        ("addopts = -vZ", "-Z is not an option that this reader knows"),
        ("addopts = --lf", "not an option that this reader knows"),
        ("addopts = --verbose=1", "missing or impossible value"),
        ("addopts = -p no:tides", "not understood"),
        ("required_plugins = pytest-mock pytest-tides>=2", "pytest-tides is a declared plugin"),
        ("norecursedir = build", "norecursedir is not an option that this reader knows"),
        ("--import-mode = append", "not an option that this reader knows"),
    ],
)
def test_an_option_that_matters_or_is_unknown_is_unsupported(s, text, note):
    texts = option(text)
    result = s.compare(texts, texts)
    assert result.status == "unsupported"
    assert note in result.reason
    assert {(fact.file, fact.line) for fact in result.open} == {("pytest.ini", 2)}


@pytest.mark.parametrize(
    "texts",
    [
        toml('[project]\ndependencies = ["attrs", "Pytest_Tides[all]>=2; python_version>\'3\'"]'),
        toml('[project.optional-dependencies]\ntest = ["pytest-tides"]'),
        toml('[dependency-groups]\ntest = [{include-group = "lint"}, "pytest-tides"]'),
        toml('[build-system]\nrequires = ["setuptools", "pytest-tides"]'),
        toml('[tool.poetry.group.test.dependencies]\npytest-tides = "^2"'),
        toml('[tool.poetry.dev-dependencies]\npytest-tides = [{version = "2", python = "3.9"}]'),
        toml('[tool.hatch.envs.test]\nextra-dependencies = ["pytest-tides"]'),
        {"Pipfile": '[dev-packages]\npytest-tides = {version = "*"}\n'},
        {"requirements-dev.txt": "pytest-tides==2 --hash=sha256:00\n"},
        {"setup.cfg": "[options]\ntests_require =\n    attrs\n    pytest-tides\n"},
        {"setup.cfg": "[options.extras_require]\ntest = pytest-tides\n"},
        {"tox.ini": "[testenv]\ndeps =\n    py{39,310}: pytest-tides\n"},
        {"tox.ini": "[tox]\nrequires = tides-pytest\n"},
        setup('EXTRA = ["pytest-tides"]\nsetup(tests_require=EXTRA)'),
    ],
)
def test_an_unknown_plugin_is_found_wherever_it_is_declared(s, texts):
    result = s.compare(texts, texts)
    assert {(f.key, f.note) for f in result.open} == {
        ("plugin", "is a declared plugin that is not known here")
    }


def test_a_name_that_only_mentions_the_runner_is_no_plugin(s):
    texts = {"requirements.txt": "flake8-pytest-style==1.5\npytestarch\n# pytest-tides later\n"}
    result = s.compare(texts, texts)
    assert (result.status, len(result.facts)) == ("supported", 2)


@pytest.mark.parametrize(
    "texts, note",
    [
        (toml('[project.entry-points.pytest11]\ntide = "tide.plugin"'), "runner plugin"),
        (toml('[tool.poetry.plugins."pytest11"]\ntide = "tide.plugin"'), "runner plugin"),
        (toml('[tool.flit.entrypoints.pytest11]\ntide = "tide.plugin"'), "runner plugin"),
        ({"setup.cfg": "[options.entry_points]\npytest11 =\n    tide = tide.p\n"}, "runner plugin"),
        (setup('setup(entry_points={"pytest11": [f"{NAME} = tide"]})'), "runner plugin"),
        (toml('[project.entry-points."flake8.extension"]\nT = "tide:T"'), "by name"),
        ({"setup.cfg": "[options]\nentry_points = file: points.txt\n"}, "in another file"),
        (toml('[project]\ndynamic = ["version", "entry-points"]'), "in another file"),
        (toml('[tool.flit.metadata]\nentry-points-file = "a.txt"'), "in another file"),
        (setup("setup(entry_points=points())"), "entry_points is computed"),
        (setup('setup(entry_points={**more, "gui_scripts": []})'), "entry_points is computed"),
        (setup("setup(ext_modules=[])"), "is a build hook"),
        (setup("setup(distclass=Tide)"), "is a build hook"),
        ({"setup.cfg": "[global]\nsetup-hooks = tide.hook\n"}, "is a build hook"),
        (toml('[tool.poetry.build]\nscript = "build.py"'), "is a build hook"),
        (toml('[tool.hatch.build.targets.wheel.hooks.custom]\npath = "b.py"'), "is a build hook"),
        (toml('[build-system]\nbuild-backend = "tide_build"'), "unknown build backend"),
        (setup("print('no call')"), "no single call"),
        (setup("setup(name='a')\nsetup(name='b')"), "no single call"),
        (setup("setup(**metadata)"), "no single call"),
        ({"pytest.toml": "[pytest]\n"}, "read by pytest 9"),
        ({"tests/pytest.ini": None}, "can replace the root configuration"),
        ({"tox.ini": None}, "without captured text"),
        (toml("tool = 5"), "tool is no table"),
        (toml("[tool.pytest]\nini_options = 5"), "ini_options is no table"),
        ({"setup.cfg": "[a]\nb = \u2028\n"}, "control characters"),
        ({"setup.cfg": "#" * 40000}, "oversized"),
        (toml("a = [\n" + "1,\n" * 300 + "]"), "overlong statement"),
    ],
)
def test_project_hooks_and_unread_text_are_unsupported(s, texts, note):
    result = s.compare(texts, texts)
    assert result.status == "unsupported"
    assert note in result.reason


HELPER = """
def commands(given=None):
    found = {} if given is None else given.copy()
    found["upload"] = Upload
    if "sdist" in found:
        kept = found["sdist"]
    elif SLOW:
        found["docs"] = Docs
    return found
"""
CALL = "import tools\nsetup(cmdclass=tools.commands())"
UNFIXED = "cmdclass has names that captured text does not fix"


@pytest.mark.parametrize(
    "texts, names",
    [
        (setup('setup(cmdclass={"upload": Upload, "docs": tide.Docs})'), "docs upload"),
        (setup("setup(cmdclass={})"), ""),
        (setup(CALL) | {"tools.py": HELPER}, "docs sdist upload"),
        (
            setup("from tools import commands as c\nsetup(cmdclass=c())") | {"tools.py": HELPER},
            "docs sdist upload",
        ),
        (setup(HELPER + "setup(cmdclass=commands())"), "docs sdist upload"),
        (
            setup(CALL) | {"tools.py": HELPER.replace("given=None", "*, given=None")},
            "docs sdist upload",
        ),
        (setup("def c(): return {'docs': Docs}\nsetup(cmdclass=c())"), "docs"),
        ({"setup.cfg": "[options]\ncmdclass =\n    b = tide.B\n    a = tide.A\n"}, "a b"),
        (toml('[tool.setuptools.cmdclass]\ndocs = "tide.Docs"'), "docs"),
    ],
)
def test_a_packaging_command_does_not_matter_for_the_runner(s, texts, names):
    # pytest reads no command class. It can change neither options nor plugins nor collection.
    result = s.compare(texts, texts)
    assert (result.status, result.open) == ("supported", ())
    assert [f.value for f in result.facts if f.key == "cmdclass"] == [tuple(names.split())] * 2
    for pair in ((NOTHING, texts), (texts, NOTHING)):
        result = s.compare(*pair)
        assert (result.status, result.changes) == ("supported", ())
        assert "tools.py" not in {file for file, *_ in result.differences}


@pytest.mark.parametrize(
    "texts, note",
    [
        # A test command may start the runner with options that no file shows.
        (setup('setup(cmdclass={"docs": Docs, "test": Runner})'), "replaces the test command"),
        (
            setup(CALL) | {"tools.py": HELPER.replace("docs", "test")},
            "replaces the test command",
        ),
        ({"setup.cfg": "[options]\ncmdclass = a = t.A, test = t.B\n"}, "replaces the test command"),
        (toml('[tool.setuptools.cmdclass]\ntest = "tide.Runner"'), "replaces the test command"),
        # An installer may add code that starts before the runner, or a plugin.
        (setup('PATH = "tide.pth"\nsetup(cmdclass={"install": Install})'), "a startup file"),
        (setup(CALL) | {"tools.py": HELPER + "GROUP = 'pytest11'\n"}, "a startup file or a plugin"),
        # Nothing shows the names.
        (setup("setup(cmdclass=commands)"), UNFIXED),
        (setup('setup(cmdclass={**more, "docs": Docs})'), UNFIXED),
        (setup("setup(cmdclass={NAME: Docs})"), UNFIXED),
        (setup("setup(cmdclass=dict(docs=Docs))"), UNFIXED),
        ({"setup.cfg": "[options]\ncmdclass = tide.commands\n"}, UNFIXED),
        (toml('[tool.setuptools]\ncmdclass = "tide.commands"'), UNFIXED),
        (setup(CALL), UNFIXED),
        (setup(CALL) | {"tools.py": None}, UNFIXED),
        (setup(CALL) | {"tools.py": "def commands(:\n"}, "tools.py, line 1"),
    ],
)
def test_a_command_that_may_reach_the_runner_is_unsupported(s, texts, note):
    result = s.compare(texts, texts)
    assert result.status == "unsupported"
    assert note in result.reason


@pytest.mark.parametrize(
    "body",
    [
        "return more",
        "return {**more}",
        "return {NAME: Docs}",
        "return",
        "pass",
        "yield {}",
        "if SLOW:\n    return more\nreturn {}",
        "found = more\nreturn found",
        "found = {} if more is None else more.copy()\nreturn found",
        "given = more\nfound = {} if given is None else given\nreturn found",
        "from other import given\nfound = {} if given is None else given\nreturn found",
        "found = {}\nfound[NAME] = Docs\nreturn found",
        "found = {}\nfound.update(more)\nreturn found",
        "found = {}\nfound |= more\nreturn found",
        "found = {}\nfill(found)\nreturn found",
        "found = {}\nother = found\nother[NAME] = Docs\nreturn found",
        "found = other = {}\nother[NAME] = Docs\nreturn found",
        "found = {}\nfor found in more: pass\nreturn found",
        "found = {}\nif more in found: found = more\nreturn found",
        "found = {}\nif found in more: pass\nreturn found",
        "found = {}\nif SLOW: from other import found\nreturn found",
        "found = {}\nif SLOW: import found\nreturn found",
        "found = {}\ndef found(): pass\nreturn found",
        "found = {}\ndef fill(found): found['docs'] = Docs\nreturn found",
        "found = {}\nmatch more:\n    case {**found}: pass\nreturn found",
        "found = {}\nmatch more:\n    case [*found]: pass\nreturn found",
        "found = {}\nmatch more:\n    case dict() as found: pass\nreturn found",
        "found = {}\ndef fill():\n    nonlocal found\n    found = {}\nreturn found",
        "found = {}\nvars()\nreturn found",
        "global found\nfound = {}\nreturn found",
    ],
)
def test_a_helper_that_could_add_a_name_unseen_stays_open(s, body):
    helper = f"def commands(given=None):\n{indent(body, '    ')}\n"
    texts = setup(CALL) | {"tools.py": helper}
    assert UNFIXED in s.compare(texts, texts).reason


@pytest.mark.parametrize(
    "script, helper",
    [
        (CALL, HELPER + HELPER),
        (CALL, "@change" + HELPER),
        (CALL, "if SLOW:" + indent(HELPER, "    ")),
        (CALL, "class Tide:" + indent(HELPER, "    ")),
        (CALL, HELPER + "commands = change(commands)\n"),
        (CALL, HELPER + "from other import *\n"),
        (CALL, HELPER + "from other import commands\n"),
        (CALL, HELPER.replace("def", "async def")),
        (CALL, HELPER.replace("=None", "")),
        (CALL, HELPER.replace("=None", "=MORE")),
        (CALL, HELPER.replace("given=None", "*, given")),
        (CALL.replace("()", "(more)"), HELPER),
        (CALL.replace("()", "(given=more)"), HELPER),
        (CALL.replace("import tools", ""), HELPER),
        (CALL.replace("import tools", "from tools import *"), HELPER),
        (CALL.replace("import tools", "import tools\nimport other as tools"), HELPER),
        (CALL.replace("import tools", "import tools\ntools = change(tools)"), HELPER),
        (CALL.replace("import tools", "import tools\ntools.commands = change"), HELPER),
        (CALL.replace("import tools", "from other import tools"), HELPER),
        ("from tools import commands\nsetup(cmdclass=commands.commands())", HELPER),
        ("import tools\nsetup(cmdclass=tools())", HELPER),
    ],
)
def test_a_helper_that_is_not_plainly_one_function_stays_open(s, script, helper):
    texts = setup(script) | {"tools.py": helper}
    assert UNFIXED in s.compare(texts, texts).reason


def test_project_metadata_only_counts_in_the_file_that_holds_it(s):
    text = "[metadata]\nname = tide\n[options.entry_points]\npytest11 = tide.plugin\n"
    result = s.compare({"tox.ini": text}, {"tox.ini": text})
    assert (result.status, result.names) == ("supported", frozenset())
    assert s.compare({"setup.cfg": text}, {"setup.cfg": text}).status == "unsupported"


def test_scripts_and_package_lists_need_no_explanation(s):
    for texts in (
        setup('setup(entry_points={"console_scripts": [f"{NAME} = tide:main"]})'),
        # A computed list only finds captured folders. Only a mapping can rename them.
        setup("setup(packages=find_packages(exclude=EXCLUDED))"),
        toml('[project.scripts]\ntide = "tide:main"'),
    ):
        assert s.compare(texts, texts).status == "supported"


def test_other_text_may_differ_and_every_difference_is_recorded(s):
    def project(version, extra=""):
        return toml(f'[project]\nname = "tide"\nversion = "{version}"\n{extra}')

    result = s.compare(project("1"), project("2", "[tool.black]\nline-length = 90"))
    assert result.status == "supported"
    assert result.differences == (
        ("pyproject.toml", "project.version", 3, 3),
        ("pyproject.toml", "tool.black.line-length", None, 5),
    )
    # Files without a key table are recorded as a whole, comments included.
    base = {"setup.py": "setup(version='1')\n", "NOTICE": "a\n", "tox.ini": "[tox]\n"}
    head = {"setup.py": "setup(version='2')\n", "tox.ini": "[tox]\n# later\n"}
    result = s.compare(base, head)
    assert result.status == "supported"
    assert result.differences == tuple(
        (f, "", None, None) for f in ("NOTICE", "setup.py", "tox.ini")
    )


def test_a_change_is_not_repeated_among_the_harmless_differences(s):
    base, head = option("python_files = a_*.py\nlog_cli = 1"), option("python_files = b_*.py")
    result = s.compare(base, head)
    assert result.reason == "python_files differs between the revisions"
    assert result.changes == (("python_files", (("a_*.py",),), (("b_*.py",),)),)
    assert result.differences == (("pytest.ini", "pytest.log_cli", 3, None),)


@pytest.mark.parametrize(
    "text",
    [
        "[a]\nx = 1\n y = 2\n\n  z\n# c\n\t; d\n more\n[b] ; note\nk: v = w\n",
        "[a]\nx=1 # kept\nempty =\n  first\n  second\n",
        "[a:b.c]\nk = [d]\n [e]\n",
        "[a]\r\nx = 1\r\n y\r\n",
        "[a]\nx = 1\n[a]\n",
        "[a]\nx = 1\nx = 2\n",
        "x = 1\n",
        "[a]\n continued\n",
        "[a]\nword\n",
    ],
)
def test_ini_text_and_lines_agree_with_iniconfig(s, text):
    try:
        known = iniconfig.IniConfig("text", data=text)
    except iniconfig.ParseError:
        with pytest.raises(ValueError):
            s.ini(text)
        return
    assert s.ini(text) == {
        name: (known.lineof(name), {k: (v, known.lineof(name, k)) for k, v in options.items()})
        for name, options in known.sections.items()
    }


def test_toml_lines_survive_text_that_looks_like_a_header(s):
    text = (
        '[a]\nb = """\n[tool.pytest]\nc = 1\n"""\nd.e = [\n  1, # ]\n]\n\n[["f.g"]]\nh = {i = 1}\n'
    )
    assert s.positions(text) == {
        ("a",): 1,
        ("a", "b"): 2,
        ("a", "d"): 6,
        ("a", "d", "e"): 6,
        ("f.g",): 10,
        ("f.g", "h"): 11,
        ("f.g", "h", "i"): 11,
    }


@pytest.mark.parametrize(
    "requirement, old",
    [
        ("pytest==5.3.5", True),
        ('pytest "^5.2"', True),
        ("pytest[all] ~= 5.4", True),
        ("pytest<6", True),
        ("pytest>=3,<6.0", True),
        ("py38: pytest<=5.9", True),
        ("pytest", False),
        ("pytest>=5", False),
        ("pytest!=5.4", False),
        ("pytest<6.1", False),
        ("pytest<=6", False),
        ("pytest==6.0; python_version<'3.8'", False),
        ("pytest==7.4.4 --hash=sha256:3f", False),
    ],
)
def test_only_an_upper_bound_below_six_rules_out_pyproject(s, requirement, old):
    assert s.predates(requirement) is old


def test_an_old_runner_only_matters_when_pyproject_is_the_active_file(s):
    old = {"requirements.txt": "pytest<6\n"}
    for texts, status in ((ini_options(""), "unsupported"), (option(""), "supported")):
        assert s.compare(texts | old, texts | old).status == status


def test_damaged_text_ends_in_a_status_and_never_in_an_error(s):
    strange = setup("setup(package_dir={[1]: 2})")
    assert "package_dir is computed" in s.compare(strange, strange).reason
    for normal, *_ in FACTS.values():
        ((file, text),) = normal.items()
        for i in range(len(text) + 1):
            for damaged in (text[:i], text[:i] + text[i + 1 :], f"{text[:i]}[{text[i:]}"):
                assert s.compare(normal, {file: damaged}).status in {
                    "supported",
                    "changed",
                    "unsupported",
                }


def tree(files, truncated=False, **modes):
    rows = [dict(path="tests", type="tree", mode="040000", size=None, sha="0" * 40)]
    for path, text in files.items():
        raw = text.encode()
        sha = sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        mode = modes.get(path.partition(".")[0], "100644")
        rows.append(dict(path=path, type="blob", mode=mode, size=len(raw), sha=sha))
    return dict(truncated=truncated, tree=rows)


def test_an_inventory_names_what_the_capture_left_out(s):
    files = {
        "pyproject.toml": "[tool.black]\n",
        ".pytest.ini": "[pytest]\n",
        "tox.ini": "[tox]\n",
        "setup.py": "setup()\n",
        "checks/setup.cfg": "[tool:pytest]\n",
        "checks/slow/test_tide.py": "",
        "docs/pytest.ini": "",
        "docs/requirements.txt": "attrs\n",
        "requirements/dev.in": "pytest-tides\n",
        "test-requirements.txt": "",
        "environment.yml": "",
    }
    held = ("pyproject.toml", "setup.py", "docs/pytest.ini", "docs/requirements.txt")
    texts = {path: files[path] for path in held}
    found = s.inventory(texts, tree(files, tox="120000"))
    assert isinstance(found, s.Inventory)
    # No test lies below docs, so pytest never looks there.
    unread = dict.fromkeys((".pytest.ini", "tox.ini", "checks/setup.cfg"))
    # Any list of requirements may name a plugin, wherever it lies.
    unread |= dict.fromkeys(("requirements/dev.in", "test-requirements.txt", "environment.yml"))
    known = ("pyproject.toml", "setup.py", "docs/requirements.txt")
    assert found == {path: files[path] for path in known} | unread
    result = s.compare(found, found)
    assert result.status == "unsupported"
    assert {f.file for f in result.open} == unread.keys()
    whole = {k: v for k, v in files.items() if k in ("pyproject.toml", "tox.ini", "setup.py")}
    assert s.compare(*[s.inventory(whole, tree(whole))] * 2).status == "supported"
    assert s.inventory({}, tree({"tide.py": ""})) == {}
    # The caller has to bring the setup script, and no other source is asked for.
    bare = s.inventory({}, tree({"setup.py": "", "tools.py": ""}))
    assert bare == {"setup.py": None}
    assert s.compare(bare, bare).status == "missing"


def test_an_inventory_rejects_text_that_the_tree_does_not_hold(s):
    files = {"tox.ini": "[tox]\n"}
    for texts, listing in (
        ({"tox.ini": "[pytest]\n"}, tree(files)),
        ({"tox.ini": "[tax]\n"}, tree(files)),
        ({"tox.ini": "[tox]\n", "setup.cfg": ""}, tree(files)),
        (files, tree(files, tox="120000")),
    ):
        with pytest.raises(ValueError, match="Detached configuration text"):
            s.inventory(texts, listing)
    with pytest.raises(ValueError, match="Incomplete tree listing"):
        s.inventory(files, tree(files, truncated=True))


def test_declared_names_cover_the_import_names_a_project_may_claim(s):
    texts = toml('[project]\nname = "Tide-Table"\n[tool.setuptools.package-dir]\nk3 = "lib"')
    names = s.compare(texts, texts).names
    assert {"Tide_Table", "tide_table", "k3"} <= names
    assert "attrs" not in names
