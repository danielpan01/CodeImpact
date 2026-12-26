"""Source-only controls for authenticated, system-format input dispatch."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).resolve().parents[1] / "datasets" / "semantic-flow-v1" / "screen"
VALID = "test_main.py::test_system_valid_file_returns_zero"
INVALID = "test_main.py::test_system_incorrect_file_returns_non_zero"
FIELD = "checkcrontab/checker.py::check_user"


@pytest.fixture(scope="module")
def raw():
    stored = json.loads((DATA / "sem_cron.json").read_text())
    return stored["inputs"], stored["review_data"]


@pytest.fixture
def check(monkeypatch):
    monkeypatch.syspath_prepend(str(DATA.parents[2]))
    from scripts import lifecycle_cron

    return lifecycle_cron


def test_two_bilateral_rows_and_independent_user_paths(check, raw):
    inputs, data = raw
    pair = AnalysisRequest(**inputs)
    report = analyze(pair)
    results = check.inspect(pair, report, data)
    assert {sid for sid, v in results.items() if v["action"] == "add"} == {VALID, INVALID}
    for sid, number, minute in [(VALID, 12, "*/13"), (INVALID, 37, "60")]:
        for side in ["before", "after"]:
            proof = results[sid][side]
            assert proof["row"] == number and proof["minute"] == minute
            assert proof["user"] == "root" and proof["target"] == FIELD
            assert proof["steps"][-1]["kind"] == "operation"
            assert proof["steps"][-1]["site"] == [
                FIELD.split("::")[0],
                167 if side == "before" else 165,
                174,
            ]
    for sid in ["test_user_valid_file_returns_zero", "test_user_incorrect_file_returns_non_zero"]:
        assert results["test_main.py::" + sid]["action"] == "retain"


@pytest.mark.parametrize(
    "text",
    [
        "",
        "# only comments\n",
        "0 0 * * * root\n",
        "@reboot root /job\n",
        "x=y\n0 * * * * root /job",
        "\x000 * * * * root /job",
        "0 * * * * user extra /job",
        "0 * * * * root \\\n /job",
        "0 * * * * root /job" + " " * 34000,
    ],
)
def test_untrusted_input_is_a_limited_prefix(check, text):
    with pytest.raises(ValueError):
        check.first_row(text)


def test_renamed_input_and_invalid_minute_still_enter_the_user_guard(check):
    row = check.first_row("  # note\n\n0 2 * * * /missing\n75 3 * * * station /opt/task\n")
    assert (row.number, row.minute, row.user) == (4, "75", "station")


@pytest.fixture(scope="module")
def report(raw):
    return analyze(AnalysisRequest(**raw[0]))


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("test_main.py", 'return "true"', 'return "false"'),
        ("test_main.py", "mock_exists.return_value = True", "mock_exists.return_value = False"),
        ("test_main.py", "checkcrontab.main.os.getenv", "checkcrontab.main.os.getenv2"),
        (
            "test_main.py",
            "exit_code = check_crontab.main()",
            "return\n        exit_code = check_crontab.main()",
        ),
        (
            "checkcrontab/main.py",
            '"system" in os.path.basename(arg)',
            '"system2" in os.path.basename(arg)',
        ),
        ("checkcrontab/main.py", "lines = f.readlines()", "lines = []"),
        ("checkcrontab/main.py", "checker.check_line(line,", "checker.check_line(line[1:],"),
        (
            "checkcrontab/checker.py",
            "SYSTEM_CRONTAB_MIN_FIELDS = 7",
            "SYSTEM_CRONTAB_MIN_FIELDS = 8",
        ),
        ("checkcrontab/checker.py", "user = parts[5]", "user = parts[4]"),
        (
            "checkcrontab/checker.py",
            "user_errors = check_user(user)",
            "return []\n        user_errors = check_user(user)",
        ),
        ("checkcrontab/checker.py", "return formatted_errors", "raise ValueError"),
        (
            "checkcrontab/logging_config.py",
            "level = logging.DEBUG",
            "raise RuntimeError\n    level = logging.DEBUG",
        ),
    ],
)
def test_any_broken_prefix_declines(check, raw, report, file, old, new):
    pair = AnalysisRequest(**raw[0])
    before = pair.head.files[file]
    assert old in before
    pair.head.files[file] = before.replace(old, new)
    assert check.inspect(pair, report, raw[1]).get(INVALID, {}).get("action") != "add"


def test_tampered_input_or_missing_revision(check, raw, report):
    pair = AnalysisRequest(**raw[0])
    payload = raw[1]
    assert check.inspect(pair, report, {}) == {}
    data = {**payload, "head": {**payload["head"], "examples/system_valid.txt": ""}}
    assert check.inspect(pair, report, data)[VALID]["action"] == "retain"


def test_package_test_and_helper_renaming(check, raw):
    inputs, data = raw

    def renamed(value):
        for old, new in [
            ("checkcrontab", "pulse"),
            ("check_user", "verify_owner"),
            ("check_line", "parse_row"),
            ("check_file", "read_plan"),
            ("test_main", "test_plan"),
            ("check_crontab", "cli"),
            ("examples", "sample"),
            ("system_valid", "system_open"),
        ]:
            value = value.replace(old, new)
        return value

    pair = AnalysisRequest(**json.loads(renamed(json.dumps(inputs))))
    paths = json.loads(renamed(json.dumps(data)))
    outcome = check.inspect(pair, analyze(pair), paths)
    assert outcome[renamed(VALID)]["action"] == "add"
    assert outcome[renamed(INVALID)]["after"]["target"] == renamed(FIELD)


def test_missing_supplement_short_circuits_before_report(check):
    assert check.inspect(None, SimpleNamespace(), None) == {}


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("test_main.py", "from checkcrontab import main", "from ..checkcrontab import main"),
        ("test_main.py", "from unittest.mock", "from absent import x\nfrom unittest.mock"),
        ("checkcrontab/main.py", "import argparse", "import argparse as imported"),
        ("checkcrontab/main.py", "def check_file(", "def check_file(" + "extra, "),
        ("checkcrontab/main.py", "import tempfile", "import tempfile\nraise RuntimeError"),
        ("checkcrontab/main.py", "parser.parse_args()", "parser.parse_args([])"),
        ("checkcrontab/main.py", "is_github = ", "is_github = False and "),
        ("checkcrontab/logging_config.py", "use_colors: bool", "other: bool"),
        (
            "checkcrontab/logging_config.py",
            "def _get_color_compatibility(cls)",
            "def _get_color_compatibility(cls,x)",
        ),
        (
            "checkcrontab/logging_config.py",
            "def setup_logging(debug:",
            "def setup_logging(extra, debug:",
        ),
        ("checkcrontab/checker.py", "import subprocess", "import subprocess\nfrom absent import x"),
        ("checkcrontab/checker.py", "logger = logging.getLogger(__name__)", "logger = None"),
    ],
)
def test_active_environment_and_invalid_signatures(check, raw, report, file, old, new):
    pair = AnalysisRequest(**raw[0])
    txt = pair.base.files[file]
    assert old in txt
    pair.base.files[file] = txt.replace(old, new)
    assert check.inspect(pair, report, raw[1]).get(INVALID, {}).get("action") != "add"


def test_patch_aliases_and_file_argument_names(check, raw):
    inputs, data = raw
    serialized = json.dumps(inputs)
    for original, replacement in [
        ("mock_platform", "simulation"),
        ("mock_permissions", "mode_check"),
        ("mock_env", "settings"),
        ("mock_daemon", "startup"),
        ("mock_exists", "present"),
    ]:
        serialized = serialized.replace(original, replacement)
    serialized = serialized.replace("MagicMock, patch", "MagicMock, patch as replace").replace(
        "patch(", "replace("
    )
    pair = AnalysisRequest(**json.loads(serialized))
    result = check.inspect(pair, analyze(pair), data)
    assert result[VALID]["action"] == "add"


def test_repeated_cli_syntax_stays_revision_local(check, raw, report, monkeypatch):
    pair = AnalysisRequest(**raw[0])
    calls = []
    original = check.unconditional

    def count(rev, path):
        calls.append((rev, path))
        return original(rev, path)

    monkeypatch.setattr(check, "unconditional", count)
    results = check.inspect(pair, report, raw[1])
    assert results[VALID]["action"] == "add"
    assert results[INVALID]["action"] == "add"
    assert len(set(calls)) == len(calls)
    assert len({r for r, _ in calls}) == 2
    pair.head.files["test_main.py"] = pair.head.files["test_main.py"].replace(
        "from unittest.mock", "from broken import fake\nfrom unittest.mock"
    )
    assert check.inspect(pair, report, raw[1])[VALID]["action"] == "retain"
    assert len({r for r, _ in calls}) == 4
