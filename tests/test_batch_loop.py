"""A default must supply a concrete first dispatch in both source revisions."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

PATH = "app/text.py"
SETTINGS = "app/settings.py"
TARGET = PATH + "::Engine.transform"
SOURCES = {
    "app/__init__.py": "from .text import Engine\n",
    SETTINGS: """STEPS = ['trim', 'later']

class Settings:
    filters = STEPS

    def __init__(self, filters=None):
        if filters:
            self.filters = filters
""",
    PATH: """from .settings import Settings

class Engine:
    def __init__(self, options=None):
        self.options = options if options else Settings()

    @staticmethod
    def pairs(steps):
        for item in steps:
            yield (item, {})

    def transform(self, line, active=None):
        for step, kw in self.pairs(active or self.options.filters):
            line = getattr(self, step)(line, **kw)
        return line

    def trim(self, line):
        return line.strip()
""",
}
LOOKUP = "line = getattr(self, step)(line, **kw)"
WRAPPED = (
    "try:\n                " + LOOKUP + "\n            except AttributeError:\n                pass"
)


@pytest.fixture
def prove(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.batch_loop import prove

    return prove


def pair(*changes, head_only=None):
    before = SOURCES.copy()
    for path, old, new in changes:
        assert old in before[path]
        before[path] = before[path].replace(old, new)
    after = before | {PATH: before[PATH].replace(LOOKUP, WRAPPED)}
    if head_only:
        path, old, new = head_only
        assert old in after[path]
        after[path] = after[path].replace(old, new)
    return AnalysisRequest(base={"files": before}, head={"files": after})


def test_literal_rules_consumed_in_order(prove):
    data = pair()
    saved = data.model_dump()
    result = prove(data, TARGET)
    assert data.model_dump() == saved
    assert json.loads(json.dumps(result)) == result
    for side in ("before", "after"):
        trace = result[side]
        assert trace["receiver"] == PATH + "::Engine"
        assert trace["constructor"] == [PATH, 4, 5]
        assert trace["assignment"] == [PATH, 5, 5]
        assert trace["config"] == SETTINGS + "::Settings"
        assert trace["defaults"] == [SETTINGS, 1, 1]
        assert trace["binding"] == [SETTINGS, 4, 4]
        assert trace["first_rule"] == "trim"
        assert trace["yield"] == [PATH, 10, 10]
        assert trace["loop"][:2] == [PATH, 13]
    assert result["before"]["operation"] == [PATH, 14, 14]
    assert result["after"]["operation"] == [PATH, 14, 17]
    assert result["after"]["dispatch"] == [PATH, 15, 15]
    for snapshot in (data.base, data.head):
        snapshot.files = dict(reversed(snapshot.files.items()))
    assert prove(data, TARGET) == result


def test_first_attempt_does_not_assume_lookup_or_handler_success(prove):
    row = prove(pair((SETTINGS, "'trim', 'later'", "'missing'")), TARGET)
    assert row["after"]["first_rule"] == "missing"
    assert "handler_ran" not in row["after"]


def test_only_edits_to_the_handler_body_are_unproved(prove):
    data = pair()
    data.base.files[PATH] = data.head.files[PATH].replace("pass", "raise")
    assert not prove(data, TARGET)
    assert not prove(pair(), PATH + "::Engine.trim")
    assert not prove(pair(), PATH + "::Engine.pairs")
    assert not prove(pair(), PATH + "::Missing.transform")


def test_literal_default_and_static_parser_alias_import(prove):
    result = prove(
        pair(
            (PATH, "import Settings", "import Settings as Preferences"),
            (PATH, "else Settings()", "else Preferences()"),
            (PATH, "yield (item, {})", "yield (item, {}) if isinstance(item, str) else item"),
        ),
        TARGET,
    )
    assert result["after"]["first_rule"] == "trim"


@pytest.mark.parametrize(
    "edit",
    [
        (SETTINGS, "['trim', 'later']", "[]"),
        (SETTINGS, "['trim', 'later']", "[unknown()]"),
        (SETTINGS, "['trim', 'later']", "['trim']*4"),
        (SETTINGS, "'trim', 'later'", ", ".join(["'x'"] * 65)),
        (SETTINGS, "filters = STEPS", "filters = STEPS.copy()"),
        (SETTINGS, "class Settings:", "other = STEPS\nclass Settings:"),
        (SETTINGS, "class Settings:", "STEPS.clear()\nclass Settings:"),
        (SETTINGS, "class Settings:", "STEPS = []\nclass Settings:"),
        (SETTINGS, "filters = STEPS", "filters = STEPS\n    filters = []"),
        (SETTINGS, "filters = STEPS", "filters = STEPS\n    alias = filters"),
        (SETTINGS, "if filters:", "self.filters.pop()\n        if filters:"),
        (SETTINGS, "if filters:", "self.filters = []\n        if filters:"),
        (SETTINGS, "if filters:", "if not filters:"),
        (SETTINGS, "filters=None", "filters='a'"),
        (SETTINGS, "filters=None", "filters=STEPS"),
        (
            SETTINGS,
            "self.filters = filters",
            "self.filters = filters\n        else:\n            self.filters = []",
        ),
        (SETTINGS, "class Settings:", "class Settings(Parent):"),
        (PATH, "class Engine:", "Settings.filters.reverse()\nclass Engine:"),
        (PATH, "class Engine:", "Settings = Factory\nclass Engine:"),
        (PATH, "class Engine:", "getattr = other\nclass Engine:"),
        (PATH, "class Engine:", "@wrapped\nclass Engine:"),
        (PATH, "class Engine:", "class Engine:\n    def __getattr__(self,key): return other"),
        (PATH, "class Engine:", "class Engine:\n    def __new__(cls): return other"),
        (PATH, "options=None", "options=alias"),
        (PATH, "else Settings()", "else Settings(['trim'])"),
        (PATH, "else Settings()", "else Settings()\n        self.options.filters.clear()"),
        (PATH, "else Settings()", "else Settings()\n        self.pairs = fake"),
        (PATH, "else Settings()", "else Settings()\n        self.options = fake"),
        (PATH, "else Settings()", "else Settings()\n        self.unknown()"),
        (PATH, "@staticmethod", "@classmethod"),
        (PATH, "for item in steps:", "return\n        for item in steps:"),
        (PATH, "for item in steps:", "for item in reversed(steps):"),
        (PATH, "yield (item, {})", "yield (item, {}) if False else item"),
        (PATH, "yield (item, {})", "yield (item, {'p': 1})"),
        (PATH, "yield (item, {})", "yield (item, {})\n            return"),
        (PATH, "active=None", "active=['other']"),
        (PATH, "active=None", "active=True"),
        (PATH, "active or", "active and"),
        (PATH, "active or self.options.filters", "active or ()"),
        (PATH, "for step, kw", "return line\n        for step, kw"),
        (PATH, "for step, kw", "self.pairs(active or self.options.filters)\n        for step, kw"),
        (PATH, "for step, kw", "for kw, step"),
        (PATH, "def transform", "@staticmethod\n    def transform"),
        ("app/__init__.py", "import Engine", "import Engine\nEngine.transform = alternate"),
        (
            "app/__init__.py",
            "import Engine",
            "import Engine\nfrom .settings import STEPS as items\nitems.clear()",
        ),
        ("app/__init__.py", "import Engine", "import Engine\nsetattr(Engine,'pairs', other)"),
    ],
)
def test_unknown_or_bypassed_default_proves_nothing(prove, edit):
    assert not prove(pair(edit), TARGET)


@pytest.mark.parametrize(
    "change",
    [
        (SETTINGS, "'trim'", "'move'"),
        (PATH, "self.options.filters", "self.options.different"),
        (PATH, "except AttributeError", "except Exception"),
        (PATH, "try:", "if not line: break\n            try:"),
        (PATH, "**kw", "**others"),
        (PATH, "getattr(self, step)", "getattr(self, 'trim')"),
        (PATH, "return line.strip()", "return ''"),
    ],
)
def test_incompatible_revision_or_edit(prove, change):
    assert not prove(pair(head_only=change), TARGET)


def captured():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "datasets/package-dispatch-v1/screen/pkg_cucco.json").read_text())
    return AnalysisRequest(**data["inputs"])


def test_pinned_first_dispatch(prove):
    path = "cucco/cucco.py"
    result = prove(captured(), path + "::Cucco.normalize")
    for side in ("before", "after"):
        trace = result[side]
        assert trace["constructor"] == [path, 26, 37]
        assert trace["assignment"] == [path, 30, 30]
        assert trace["defaults"] == ["cucco/config.py", 10, 15]
        assert trace["binding"] == ["cucco/config.py", 32, 32]
        assert trace["first_rule"] == "replace_punctuation"
        assert trace["yield"] == [path, 82, 82]
        assert trace["loop"][:2] == [path, 129]
        assert trace["argument_default"] == [path, 116, 116]
        assert trace["constructor_default"] == [path, 28, 28]
        assert trace["override_default"] == ["cucco/config.py", 35, 35]
        assert trace["setup"] == [["cucco/logging.py", 5, 23], [path, 39, 62], [path, 84, 114]]
    assert result["before"]["operation"] == [path, 131, 131]
    assert result["after"]["operation"] == [path, 131, 134]
    assert result["after"]["dispatch"] == [path, 132, 132]


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            "cucco.py",
            "loaded = False",
            "self._config.normalizations.clear()\n        loaded = False",
        ),
        ("cucco.py", "str_type = str if", "str_type = bytes if"),
        ("cucco.py", "self._characters_regexes = dict()", "self._load_stop_words = dict()"),
        ("cucco.py", "self._characters_regexes = dict()", "self._parse_stop_words_file = dict()"),
        ("cucco.py", "self._logger = self._config.logger", "self._logger = dict()"),
        (
            "cucco.py",
            "self._load_stop_words(self._config.language",
            "self._lookup(self._config.language",
        ),
        ("cucco.py", "loaded = False", "assert False\n        loaded = False"),
        ("cucco.py", "import sys", "import sys\nraise Exception()"),
        ("logging.py", "return logger", "return None"),
        ("logging.py", "import logging", "import alternate as logging"),
        ("config.py", "logger or logging.initialize_logger(debug)", "logger"),
        (
            "cucco.py",
            "self._logger = self._config.logger",
            "self._logger = self._config.normalizations",
        ),
        ("config.py", "self.debug = debug", "self.normalizations = []\n        self.debug = debug"),
        (
            "logging.py",
            "return logger",
            "from cucco.config import Config\n    Config.normalizations.clear()\n    return logger",
        ),
    ],
)
def test_side_effects_in_setup_decline(prove, path, old, new):
    data = captured()
    path = "cucco/" + path
    for snapshot in (data.base, data.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new, 1)
    assert not prove(data, "cucco/cucco.py::Cucco.normalize")


@pytest.mark.parametrize(
    "change",
    [
        (SETTINGS, "filters = STEPS", "STEPS = []\n    filters = STEPS"),
        (SETTINGS, "self.filters = filters", "yield filters"),
        (SETTINGS, "class Settings:", "class Settings:\n    STEPS = None"),
        (PATH, "class Engine:", "getattr(Settings, 'filters').clear()\nclass Engine:"),
        (PATH, "self.options", "self.pairs"),
        (PATH, "else Settings()", "else Settings()\n        self.__dict__.clear()"),
        (PATH, "def __init__", "def __getattribute__(self, attr): return fake\n    def __init__"),
        ("app/__init__.py", "import Engine", "import Engine as Other\nOther.__new__ = alternate"),
        (
            "app/__init__.py",
            "import Engine",
            "import Engine\nimport builtins\nbuiltins.getattr = fake",
        ),
        (
            "app/__init__.py",
            "import Engine",
            "import Engine\nfrom builtins import setattr as patcher\n"
            "patcher(Engine,'transform',other)",
        ),
    ],
)
def test_shadowing_and_indirect_writes(prove, change):
    assert not prove(pair(change), TARGET)


def test_large_or_missing_sources_and_unknown_ids(prove):
    data = pair()
    for side in (data.base, data.head):
        side.files[SETTINGS] += "\n#" + "x" * 150_000
    assert not prove(data, TARGET)
    for value in ("unknown", PATH + "::Engine", PATH + "::Engine.other", None):
        assert not prove(pair(), value)


def test_exception_wrapper_removal_reverses_the_sites(prove):
    data = pair()
    data.base, data.head = data.head, data.base
    row = prove(data, TARGET)
    assert row["before"]["operation"] == [PATH, 14, 17]
    assert row["after"]["operation"] == [PATH, 14, 14]


def test_mutation_on_import_and_callback_change(prove):
    for text in [
        "import sys\nsys.version_info=(2,0)",
        "from .settings import Settings\nSettings.__getattribute__=custom",
    ]:
        assert not prove(
            pair(("app/__init__.py", "import Engine", "import Engine\n" + text)), TARGET
        )


def test_nonconfiguration_escape_of_shared_defaults(prove):
    data = pair()
    for snapshot in (data.base, data.head):
        snapshot.files["tests/test_rules.py"] = (
            "from app.settings import STEPS\nclear(filters=STEPS)\n"
        )
    assert not prove(data, TARGET)
