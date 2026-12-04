"""Source-only regressions for the bounded Parse fallback proofs."""

from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.corpus import CorpusCase
from codeimpact.evaluate import validate_report
from codeimpact.models import Recommendation

CASE = Path("datasets/real-v7/cases/parse_fractional_seconds.json")
TZ = "tests/test_bugs.py::test_tz_compare_to_None"
COLON = "tests/test_parse.py::test_flexible_datetime_with_colon"
READER = "tests/test_parse.py::test_flexible_time_ms"
GENERATED = "tests/test_parse.py::test_strftime_strptime_roundtrip"
ADDED = "tests/test_parse.py::test_datetime_with_various_subsecond_precision"


@pytest.fixture
def request_pair():
    return CorpusCase.model_validate_json(CASE.read_bytes()).request


def selected(request_pair, **analysis_options) -> dict[str, Recommendation]:
    report = analyze(request_pair, **analysis_options)
    validate_report(request_pair, report, fixtures=True, runtime_imports=True, equality=True)
    return {item.symbol: item for item in report.recommendations}


@pytest.mark.parametrize("sid", [TZ, COLON])
def test_unchanged_route_bypasses_fractional_entry(request_pair, sid):
    rows = selected(request_pair)
    assert sid not in rows
    assert rows[ADDED].evidence_path == [ADDED]
    for reader in (READER, GENERATED):
        assert rows[reader].path_revision == "both"
        assert rows[reader].evidence_path[-1] == "parse.py::<module>"


@pytest.mark.parametrize(
    "edit",
    [
        "\ndt_format_to_regex.update({'%f': 'something else'})\n",
        "\ndt_format_to_regex = dict(dt_format_to_regex)\n",
        "\ndt_format_symbols_re = re.compile('|'.join(dt_format_to_regex.values()))\n",
        "\nsetup_at_import()\n",
    ],
)
def test_unproved_initialization_keeps_fallback(request_pair, edit):
    for snapshot in (request_pair.base, request_pair.head):
        snapshot.files["parse.py"] += edit
    assert {TZ, COLON} <= selected(request_pair).keys()


@pytest.mark.parametrize("edit", ["provided_format", '"{dt:%Y-%m-%d %H:%M:%S.%f}"'])
def test_unknown_or_fractional_format_keeps_fallback(request_pair, edit):
    for snapshot in (request_pair.base, request_pair.head):
        path = "tests/test_parse.py"
        snapshot.files[path] = snapshot.files[path].replace('"{dt:%Y-%m-%d %H:%M:%S}"', edit)
    rows = selected(request_pair)
    assert COLON in rows
    assert TZ not in rows


@pytest.mark.parametrize("change", ["setup", "rebind", "fixture", "table_update", "table_alias"])
def test_unproved_collection_or_import(request_pair, change):
    for snapshot in (request_pair.base, request_pair.head):
        if change == "fixture":
            snapshot.files["tests/conftest.py"] = "def pytest_configure(config): ...\n"
        else:
            snapshot.files["tests/test_bugs.py"] += {
                "setup": "\ndef setup_module():\n    startup()\n",
                "rebind": "\nimport other_parser as parse\n",
                "table_update": "\ndef test_other():\n    parse.dt_format_to_regex.clear()\n",
                "table_alias": "\ndef test_other():\n    table = parse.dt_format_to_regex\n",
            }[change]
    assert TZ in selected(request_pair)


def test_one_sided_initialization_proof_keeps_fallback(request_pair):
    request_pair.head.files["parse.py"] += "\nsetup_at_import()\n"
    assert {TZ, COLON} <= selected(request_pair).keys()


def test_unrelated_test_seed_survives(request_pair):
    path = "tests/test_parse.py"
    request_pair.head.files[path] = request_pair.head.files[path].replace(
        "Python 3+ required for timezone support", "Python 3+ needed for this timezone assertion"
    )
    rows = selected(request_pair)
    assert rows[COLON].evidence_path == [COLON, "tests/test_parse.py::<module>"]
    assert TZ not in rows


def test_changed_test_keeps_direct_evidence(request_pair):
    path = "tests/test_bugs.py"
    request_pair.head.files[path] = request_pair.head.files[path].replace('!= "spam"', '!= "ham"')
    assert selected(request_pair)[TZ].evidence_path == [TZ]


DATE = "tests/test_parse.py::test_flexible_dates_single_digit"
ORDINAL = "tests/test_parse.py::test_flexible_dates_j"
TIME = "tests/test_parse.py::test_flexible_time"
MINUTES = "tests/test_parse.py::test_flexible_time_no_hour"
CURRENT_YEAR = "tests/test_parse.py::test_flexible_dates_year_current_year_inferred"
MULTI_FIELD = "tests/test_parse.py::test_flexible_datetimes"
PARSE_TESTS = "tests/test_parse.py"


@pytest.mark.parametrize("sid", [DATE, ORDINAL, TIME, MINUTES])
def test_literal_date_or_time_bypasses_fractional_entry(request_pair, sid):
    rows = selected(request_pair, format_directives="date-or-time")
    assert sid not in rows
    assert {READER, GENERATED, ADDED, CURRENT_YEAR, MULTI_FIELD} <= rows.keys()


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (
            'parse.parse("{dt:%Y/%j}", "2023/009")',
            'parse.parse("{dt:%Y/%j %f}", "2023/009 123456")',
        ),
        ('parse.parse("{dt:%Y/%j}", "2023/009")', 'parse.parse(runtime_format, "2023/009")'),
        ('parse.parse("{dt:%Y/%j}", "2023/009")', 'parse.parse("{dt:%Y/%j}", runtime_text)'),
        ('"2023/009"', '"2023/400"'),
    ],
)
def test_every_ordinal_call_requires_proof(request_pair, original, edited):
    for snapshot in (request_pair.base, request_pair.head):
        snapshot.files[PARSE_TESTS] = snapshot.files[PARSE_TESTS].replace(original, edited)
    rows = selected(request_pair)
    assert ORDINAL in rows
    assert DATE not in rows


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"a 23:27 b"', '"a 23:27 c"'),
        ('"a 23:27 b"', '"a 60:27 b"'),
        ("== time(0, 23, 27)", "== time(0, 24, 27)"),
    ],
)
def test_time_proof_checks_affixes_ranges_and_assertion(request_pair, original, edited):
    for snapshot in (request_pair.base, request_pair.head):
        snapshot.files[PARSE_TESTS] = snapshot.files[PARSE_TESTS].replace(original, edited)
    rows = selected(request_pair)
    assert MINUTES in rows
    assert TIME not in rows


def test_date_or_time_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3+ required for timezone support", "Python 3+ needed for this timezone assertion"
    )
    assert selected(request_pair)[DATE].evidence_path == [DATE, f"{PARSE_TESTS}::<module>"]


def test_date_or_time_keeps_one_sided_initializer(request_pair):
    request_pair.head.files["parse.py"] += "\ndt_format_symbols_re = initializer()\n"
    assert {DATE, ORDINAL, TIME, MINUTES} <= selected(request_pair).keys()


UTC = "tests/test_parse.py::test_flexible_datetime_with_timezone"
UTC_COLONS = "tests/test_parse.py::test_flexible_datetime_with_timezone_that_has_colons"


@pytest.mark.parametrize("sid", [UTC, UTC_COLONS])
def test_literal_utc_datetime_bypasses_fractional_entry(request_pair, sid):
    rows = selected(request_pair)
    assert sid not in rows
    assert {READER, GENERATED, ADDED} <= rows.keys()


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"2023-11-21 13:23:27 +0000"', '"2023-11-21 13:23:27 +000"'),
        ('"2023-11-21 13:23:27 +0000"', '"2023-11-21 13:23:27 +00:0000"'),
        ('"2023-11-21 13:23:27 +0000"', '"2023-11-21 13:23:27 +0100"'),
        ('"2023-11-21 13:23:27 +0000"', "dynamic_text"),
        (
            '"{dt:%Y-%m-%d %H:%M:%S %z}", "2023-11-21 13:23:27 +0000"',
            '"{dt:%Y-%m-%d %H:%M:%S.%f %z}", "2023-11-21 13:23:27.123456 +0000"',
        ),
        (
            'r = parse.parse("{dt:%Y-%m-%d %H:%M:%S %z}", "2023-11-21 13:23:27 +0000")',
            "timezone = other_timezone\n"
            '    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S %z}", "2023-11-21 13:23:27 +0000")',
        ),
        ("tzinfo=timezone.utc", "tzinfo=unknown_timezone"),
        ("sys.version_info[0] < 3", "sys.version_info[0] < 4"),
        (
            'assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, tzinfo=timezone.utc)',
            'parse.parse("{t:%M:%S:%f}", "23:27:123456")\n'
            '    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, tzinfo=timezone.utc)',
        ),
    ],
)
def test_utc_datetime_requires_complete_literal_proof(request_pair, original, edited):
    for snapshot in (request_pair.base, request_pair.head):
        source = snapshot.files[PARSE_TESTS]
        assert original in source
        snapshot.files[PARSE_TESTS] = source.replace(original, edited, 1)
    rows = selected(request_pair)
    assert UTC in rows
    assert {READER, GENERATED, ADDED} <= rows.keys()


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        '\ndt_format_to_regex["%z"] = "[+][0-9]+"\n',
    ],
)
def test_utc_datetime_keeps_unproved_initialization(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert {UTC, UTC_COLONS} <= selected(request_pair).keys()


def test_utc_datetime_keeps_independent_test_module_evidence(request_pair):
    path = PARSE_TESTS
    request_pair.head.files[path] = request_pair.head.files[path].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    assert rows[UTC].evidence_path == [UTC, f"{path}::<module>"]
    assert rows[UTC_COLONS].evidence_path == [UTC_COLONS, f"{path}::<module>"]


def test_six_literal_dates_bypass_fractional_entry(request_pair):
    rows = selected(request_pair)
    assert MULTI_FIELD not in rows
    assert {READER, GENERATED, ADDED} <= rows.keys()


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (
            '"a {:%Y%m%d} b", "a 19970716 b"',
            '"a {:%Y%m%d.%f} b", "a 19970716.123456 b"',
        ),
        ('"a {:%Y%m%d} b", "a 19970716 b"', 'runtime_format, "a 19970716 b"'),
        ('"a 19970716 b"', "runtime_text"),
        ('"a 19970716 b"', '"a 19970230 b"'),
        ('"a 1997-February-16 b"', '"a 1997-Février-16 b"'),
        ('"a 1997-Feb-16 8 b"', '"a 1997-Feb-16 eight b"'),
        ('r.named["num"]', 'r.named["missing"]'),
        ('r.named["num"]) == 8', 'r.named["num"]) == 9'),
        ("len(r.fixed) == 2", "len(r.fixed) == 3"),
        ("r[0] == date(1997, 2, 16)", "r[1] == date(1997, 2, 16)"),
    ],
)
def test_each_date_call_and_capture_requires_proof(request_pair, original, edited):
    for snapshot in (request_pair.base, request_pair.head):
        source = snapshot.files[PARSE_TESTS]
        start = source.index("def test_flexible_datetimes():")
        stop = source.index("def test_flexible_datetime_with_colon():", start)
        block = source[start:stop]
        assert original in block
        snapshot.files[PARSE_TESTS] = (
            source[:start] + block.replace(original, edited, 1) + source[stop:]
        )
    assert MULTI_FIELD in selected(request_pair)


@pytest.mark.parametrize(
    ("path", "edit"),
    [
        (
            "parse.py",
            '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        ),
        (PARSE_TESTS, "\nimport locale\nlocale.setlocale(locale.LC_TIME, '')\n"),
        (PARSE_TESTS, "\ndef len(value):\n    return 1\n"),
    ],
)
def test_literal_dates_keep_unproved_initialization(request_pair, path, edit):
    for snapshot in (request_pair.base, request_pair.head):
        snapshot.files[path] += edit
    assert MULTI_FIELD in selected(request_pair)


def test_literal_dates_keep_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    assert selected(request_pair)[MULTI_FIELD].evidence_path == [
        MULTI_FIELD,
        f"{PARSE_TESTS}::<module>",
    ]


LEGACY_GROUPS = "tests/test_parse.py::test_datetime_group_count"


def test_seven_legacy_datetime_calls_bypass_fractional_entry(request_pair):
    rows = selected(request_pair)
    assert LEGACY_GROUPS not in rows
    assert {READER, GENERATED, ADDED} <= rows.keys()


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"{:tt} {}", "10:21 spam"', '"{:%H:%M:%S.%f} {}", "10:21:22.123456 spam"'),
        ('"{:tt} {}", "10:21 spam"', '"{:unknown} {}", "10:21 spam"'),
        ('"{:tt} {}", "10:21 spam"', 'runtime_format, "10:21 spam"'),
        ('"{:tt} {}", "10:21 spam"', '"{:tt} {}", runtime_text'),
        (
            'parse.parse("{:tt} {}", "10:21 spam")',
            'parse.parse("{:tt} {}", "10:21 spam", extra_types={"tt": convert})',
        ),
        ("1972-01-01 spam", "1972-02-30 spam"),
        ("21/Nov/2011:10:21:36 +1000 spam", "21/Nov/2011:10:21:36 +9999 spam"),
        ('r.fixed[1] == "spam"', 'r.fixed[2] == "spam"'),
        ('r.fixed[1] == "spam"', 'r.fixed[1] == "other"'),
    ],
)
def test_every_legacy_datetime_call_and_capture_requires_proof(request_pair, original, edited):
    for snapshot in (request_pair.base, request_pair.head):
        source = snapshot.files[PARSE_TESTS]
        start = source.index("def test_datetime_group_count():")
        stop = source.index("\ndef ", start + 1)
        block = source[start:stop]
        assert original in block
        snapshot.files[PARSE_TESTS] = (
            source[:start] + block.replace(original, edited, 1) + source[stop:]
        )
    assert LEGACY_GROUPS in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\ndate_convert = custom_converter\n",
        '\nTIME_PAT = r"(.*)"\n',
    ],
)
def test_legacy_datetime_keeps_unproved_initialization(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert LEGACY_GROUPS in selected(request_pair)


def test_legacy_datetime_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    assert selected(request_pair)[LEGACY_GROUPS].evidence_path == [
        LEGACY_GROUPS,
        f"{PARSE_TESTS}::<module>",
    ]


PLAIN_CAPTURES = tuple(
    f"{PARSE_TESTS}::{name}" for name in ("test_fixed", "test_named", "test_mixed")
)


@pytest.mark.parametrize("sid", PLAIN_CAPTURES)
def test_plain_captures_bypass_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="legacy-datetime")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"hello {} {name} {} {spam}"', "runtime_format"),
        ('"hello world and other beings"', "runtime_text"),
        ('"hello {} {name} {} {spam}"', '"hello {} {name:d} {} {spam}"'),
        ('"hello {} {name} {} {spam}"', '"hello {} {name:%f} {} {spam}"'),
        ('"hello {} {name} {} {spam}"', '"hello {} {name} {} {name}"'),
        ('"hello {} {name} {} {spam}"', '"hello {} {name} {} {spam"'),
        ('"hello {} {name} {} {spam}"', '"hello {} {name} {} {spam:}"'),
        ('"hello world and other beings"', '"HELLO world  and other beings"'),
        ('"hello world and other beings"', '"goodbye world and other beings"'),
        ('"hello world and other beings"', '"hello world and other"'),
        ('("world", "other")', '("other", "world")'),
        ('{"name": "and", "spam": "beings"}', '{"name": "world", "spam": "beings"}'),
        ("assert r.named ==", "assert r.name =="),
        ('"hello world and other beings")', '"hello world and other beings", extra_types=types)'),
    ],
)
def test_plain_captures_require_literal_fields_values_and_assertions(
    request_pair, original, edited
):
    for snapshot in (request_pair.base, request_pair.head):
        source = snapshot.files[PARSE_TESTS]
        start = source.index("def test_mixed():")
        stop = source.index("\ndef ", start + 1)
        block = source[start:stop]
        assert original in block
        snapshot.files[PARSE_TESTS] = (
            source[:start] + block.replace(original, edited, 1) + source[stop:]
        )
    sid = f"{PARSE_TESTS}::test_mixed"
    assert selected(request_pair)[sid].evidence_path == [
        sid,
        "parse.py::parse",
        "parse.py::<module>",
    ]


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nfrom other_parser import parse\n",
        "\nResult = make_result_type()\n",
    ],
)
def test_plain_capture_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(PLAIN_CAPTURES) <= selected(request_pair).keys()


def test_plain_capture_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    for sid in PLAIN_CAPTURES:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


def test_plain_capture_keeps_direct_test_edit(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        'r = parse.parse("hello {name}", "hello world")\n    assert r.named == {"name": "world"}',
        'r = parse.parse("hello {name}", "hello there")\n    assert r.named == {"name": "there"}',
    )
    sid = f"{PARSE_TESTS}::test_named"
    assert selected(request_pair)[sid].evidence_path == [sid]


REPEATED_CAPTURES = tuple(
    f"{PARSE_TESTS}::{name}"
    for name in (
        "test_named_repeated",
        "test_named_repeated_fail_value",
        "test_named_repeated_type",
        "test_named_repeated_type_fail_value",
    )
)
TYPE_MISMATCH = f"{PARSE_TESTS}::test_named_repeated_type_mismatch"


@pytest.mark.parametrize("sid", REPEATED_CAPTURES)
def test_repeated_capture_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="plain-captures")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, TYPE_MISMATCH):
        assert rows[retained] == previous[retained]


def replace_test_source(request_pair, name, original, edited, *, path=PARSE_TESTS):
    for snapshot in (request_pair.base, request_pair.head):
        source = snapshot.files[path]
        start = source.index(f"def {name}():")
        stop = source.find("\ndef ", start + 1)
        if stop == -1:
            stop = len(source)
        block = source[start:stop]
        assert original in block
        snapshot.files[path] = source[:start] + block.replace(original, edited, 1) + source[stop:]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"{n:d} {n:d}"', "runtime_format"),
        ('"{n:d} {n:d}"', '"{n:d} {n:w}"'),
        ('"{n:d} {n:d}"', '"{n:%f} {n:%f}"'),
        ('"{n:d} {n:d}"', '"{n:d} {other:d}"'),
        ('"{n:d} {n:d}"', '"{n:d} {n:d} {n:d}"'),
        ('"{n:d} {n:d}"', '"{n:03d} {n:03d}"'),
        ('"1 1"', "runtime_text"),
        ('"1 1"', '"1  1"'),
        ('"1 1"', '"0x10 0x10"'),
        ('"1 1"', '"1 2"'),
        ('"1 1")', '"1 1", extra_types={"d": convert})'),
        ('{"n": 1}', '{"n": "1"}'),
        ('{"n": 1}', '{"other": 1}'),
    ],
)
def test_repeated_capture_requires_supported_format_input_and_result(
    request_pair, original, edited
):
    name = "test_named_repeated_type"
    replace_test_source(request_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    assert selected(request_pair)[sid].evidence_path == [
        sid,
        "parse.py::parse",
        "parse.py::<module>",
    ]


def test_repeated_capture_requires_none_for_mismatch(request_pair):
    name = "test_named_repeated_fail_value"
    replace_test_source(request_pair, name, "assert r is None", 'assert r.named == {"n": "x"}')
    assert f"{PARSE_TESTS}::{name}" in selected(request_pair)


def test_decimal_backreference_compares_text_before_conversion(request_pair):
    name = "test_named_repeated_type_fail_value"
    replace_test_source(request_pair, name, '"1 2"', '"01 1"')
    assert f"{PARSE_TESTS}::{name}" not in selected(request_pair)


def test_plain_backreference_matches_case_insensitively(request_pair):
    name = "test_named_repeated"
    replace_test_source(request_pair, name, '"x x"', '"x X"')
    assert f"{PARSE_TESTS}::{name}" not in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nint_convert = custom_converter\n",
        '\nALLOWED_TYPES.discard("d")\n',
    ],
)
def test_repeated_capture_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(REPEATED_CAPTURES) <= selected(request_pair).keys()


def test_repeated_capture_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    for sid in REPEATED_CAPTURES:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


TYPED_CAPTURES = tuple(
    f"{PARSE_TESTS}::{name}"
    for name in ("test_typed", "test_named_typed", "test_typed_fail", "test_hexadecimal")
)


@pytest.mark.parametrize("sid", TYPED_CAPTURES)
def test_typed_literal_capture_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="repeated-captures")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, TYPE_MISMATCH):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"hello {:w} {:w}"', "runtime_format"),
        ('"hello {:w} {:w}"', '"hello {:%f} {:w}"'),
        ('"hello {:w} {:w}"', '"hello {:d} {:D}"'),
        ('"hello {:w} {:w}", "hello 12 people"', '"hello {:w} {:w}", runtime_text'),
        (
            '"hello {:w} {:w}", "hello 12 people")',
            '"hello {:w} {:w}", "hello 12 people", extra_types={"w": convert})',
        ),
        ('"hello 12 people"', '"hello 0x10 people"'),
        ('"hello 12 people"', '"hello -12 people"'),
        ('"hello 12 people"', '"hello １２ people"'),
        ('"hello 12 people"', '"hello 1234 people"'),
        ('"hello 12 people"', '"hello  12 people"'),
        ('("12", "people")', '(12, "people")'),
        ('(12, "people")', '(12, "wrong")'),
    ],
)
def test_all_typed_capture_calls_require_proof(request_pair, original, edited):
    replace_test_source(request_pair, "test_typed", original, edited)
    sid = f"{PARSE_TESTS}::test_typed"
    assert selected(request_pair)[sid].evidence_path == [
        sid,
        "parse.py::parse",
        "parse.py::<module>",
    ]


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_typed_fail", '"hello people 12"', '"hello 12 people"'),
        ("test_hexadecimal", '"abcdef"', '"0xabcdef"'),
        ("test_hexadecimal", '"abcdef"', '"12"'),
        ("test_named_typed", '"number": "12"', '"number": 12'),
        ("test_named_typed", "{number:w} {things}", "{number:w} {number}"),
    ],
)
def test_typed_capture_keeps_mismatched_assertions_or_bindings(
    request_pair, name, original, edited
):
    replace_test_source(request_pair, name, original, edited)
    assert f"{PARSE_TESTS}::{name}" in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nint_convert = custom_converter\n",
        '\nALLOWED_TYPES.discard("w")\n',
    ],
)
def test_typed_capture_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(TYPED_CAPTURES) <= selected(request_pair).keys()


def test_typed_capture_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    for sid in TYPED_CAPTURES:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


ALIGNED_CAPTURES = tuple(
    f"{PARSE_TESTS}::{name}"
    for name in ("test_left", "test_right", "test_center", "test_named_aligned_typed")
)


@pytest.mark.parametrize("sid", ALIGNED_CAPTURES)
def test_aligned_literal_capture_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="typed-captures")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, TYPE_MISMATCH):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"hello {number:^d} {things}"', "runtime_format"),
        ("{number:^d}", "{number:*^d}"),
        ("{number:^d}", "{number: ^d}"),
        ("{number:^d}", "{number:^4d}"),
        ("{number:^d}", "{number:^%f}"),
        ("{number:^d} {things}", "{number:^d} {number}"),
        ('"hello      12      people"', "runtime_text"),
        ('"hello      12      people"', '"hello      -12      people"'),
        ('"hello      12      people"', '"hello      0x12      people"'),
        ('"hello      12      people"', '"hello      1234      people"'),
        ('"hello      12      people"', '"hello      １２      people"'),
        ('"hello      12      people"', '"hello\t12      people"'),
        ('"hello      12      people")', '"hello      12      people", extra_types=types)'),
        ('{"number": 12, "things": "people"}', '{"number": "12", "things": "people"}'),
        ('{"number": 12, "things": "people"}', '{"number": 12, "things": " people"}'),
    ],
)
def test_all_aligned_calls_require_supported_arguments_and_results(request_pair, original, edited):
    name = "test_named_aligned_typed"
    replace_test_source(request_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    assert selected(request_pair)[sid].evidence_path == [
        sid,
        "parse.py::parse",
        "parse.py::<module>",
    ]


def test_aligned_decimal_can_capture_a_single_leading_space(request_pair):
    name = "test_named_aligned_typed"
    replace_test_source(request_pair, name, '"hello 12      people"', '"hello  12      people"')
    assert f"{PARSE_TESTS}::{name}" not in selected(request_pair)


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"hello {:^} world"', '"hello {:^8} world"'),
        ('"hello {:^} world"', '"hello {:*^} world"'),
        ('"hello  there     world"', '"hello  over there     world"'),
        ('"hello  there     world"', '"hello  there     elsewhere"'),
        ('("there",)', '(" there",)'),
    ],
)
def test_aligned_fixed_capture_requires_supported_layout(request_pair, original, edited):
    replace_test_source(request_pair, "test_center", original, edited)
    assert f"{PARSE_TESTS}::test_center" in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nint_convert = custom_converter\n",
        '\nALLOWED_TYPES.discard("d")\n',
    ],
)
def test_aligned_capture_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(ALIGNED_CAPTURES) <= selected(request_pair).keys()


def test_aligned_capture_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    for sid in ALIGNED_CAPTURES:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


FIXED_POINT = tuple(f"{PARSE_TESTS}::{name}" for name in ("test_sign", "test_precision"))


@pytest.mark.parametrize("sid", FIXED_POINT)
def test_literal_fixed_point_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="aligned-captures")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, TYPE_MISMATCH):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', 'runtime_format, "Pi/10 = -.31415"'),
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', '"Pi/10 = {:%f}", "Pi/10 = -.31415"'),
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', '"Pi/10 = {:9.5f}", "Pi/10 = -.31415"'),
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', '"Pi/10 = {:08.5f}", "Pi/10 = -.31415"'),
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', '"Pi/10 = {:*>8.5f}", "Pi/10 = -.31415"'),
        ('"Pi/10 = {:8.5f}", "Pi/10 = -.31415"', '"Pi/10 = {:8.15f}", "Pi/10 = -.31415"'),
        ('"Pi/10 = -.31415"', "runtime_text"),
        ('"Pi/10 = -.31415")', '"Pi/10 = -.31415", extra_types={"f": other_float})'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -3.1415e-1"'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -inf"'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -0x1.2"'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -31415"'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -１２.３"'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -.31415 "'),
        ('"Pi/10 = -.31415"', '"Pi/10 = -.314150000"'),
        ('"Pi/10 = -.31415"', '"Pi/100 = -.31415"'),
        ("(-0.31415,)", "(0.31415,)"),
        ("(-0.31415,)", "(-0.31416,)"),
    ],
)
def test_all_fixed_point_calls_require_supported_arguments_and_results(
    request_pair, original, edited
):
    replace_test_source(request_pair, "test_precision", original, edited)
    sid = f"{PARSE_TESTS}::test_precision"
    assert selected(request_pair)[sid].evidence_path == [
        sid,
        "parse.py::parse",
        "parse.py::<module>",
    ]


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nfloat = custom_float\n",
        "\nconvert_first = custom_convert_first\n",
    ],
)
def test_fixed_point_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(FIXED_POINT) <= selected(request_pair).keys()


def test_fixed_point_keeps_independent_test_module_evidence(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    rows = selected(request_pair)
    for sid in FIXED_POINT:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


SEARCH_TESTS = "tests/test_search.py"
DEFERRED_TEST = "test_no_evaluate_result"
DEFERRED_MATCHES = (f"{PARSE_TESTS}::{DEFERRED_TEST}", f"{SEARCH_TESTS}::{DEFERRED_TEST}")
DEFERRED_FINDALL = f"tests/test_findall.py::{DEFERRED_TEST}"
SEARCH_TEXT = r'"name: Rufus\nage: 42\ncolor: red\n"'


@pytest.mark.parametrize(
    ("sid", "entry"), tuple(zip(DEFERRED_MATCHES, ("parse", "search"), strict=True))
)
def test_literal_deferred_match_bypasses_fractional_entry(request_pair, sid, entry):
    previous = selected(request_pair, format_directives="fixed-point")
    assert previous[sid].evidence_path == [sid, f"parse.py::{entry}", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair, format_directives="deferred-match")
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, DEFERRED_FINDALL):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ('"hello {}"', "runtime_format"),
        ('"hello {}"', '"hello {:%f}"'),
        ('"hello world"', "runtime_text"),
        ('"hello world"', '"prefix hello world"'),
        ('"hello world"', '"bye world"'),
        ("evaluate_result=False", "evaluate_result=True"),
        ("evaluate_result=False", "evaluate_result=0"),
        ("evaluate_result=False", "extra_types=converters, evaluate_result=False"),
        ("r = match.evaluate_result()", "r = another_match.evaluate_result()"),
        ("r = match.evaluate_result()", "r = match.evaluate_result(1)"),
        ("r = match.evaluate_result()", "use(match)\n    r = match.evaluate_result()"),
        (
            "r = match.evaluate_result()",
            "match.match = replacement\n    r = match.evaluate_result()",
        ),
        ('("world",)', '("other",)'),
    ],
)
def test_deferred_parse_requires_literal_match_and_immediate_evaluation(
    request_pair, original, edited
):
    replace_test_source(request_pair, DEFERRED_TEST, original, edited)
    assert DEFERRED_MATCHES[0] in selected(request_pair)


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        ("evaluate_result=False", "pos=13, evaluate_result=False"),
        ("evaluate_result=False", "endpos=19, evaluate_result=False"),
        ("evaluate_result=False", 'extra_types={"d": converter}, evaluate_result=False'),
        (SEARCH_TEXT, "runtime_text"),
        (SEARCH_TEXT, r'"name: Rufus\ncolor: red\n"'),
        (SEARCH_TEXT, r'"age: 17\nname: Rufus\nage: 42\n"'),
        (SEARCH_TEXT, r'"age: 0x10\nname: Rufus\nage: 42\n"'),
        ("(42,)", '("42",)'),
    ],
)
def test_deferred_search_requires_default_bounds_and_exact_first_match(
    request_pair, original, edited
):
    replace_test_source(request_pair, DEFERRED_TEST, original, edited, path=SEARCH_TESTS)
    assert DEFERRED_MATCHES[1] in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nMatch.evaluate_result = alternate_evaluation\n",
    ],
)
def test_deferred_match_keeps_unproved_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(DEFERRED_MATCHES) <= selected(request_pair).keys()


def test_deferred_match_keeps_independent_test_modules(request_pair):
    request_pair.head.files[PARSE_TESTS] = request_pair.head.files[PARSE_TESTS].replace(
        "Python 3.5 removed the limit of 100 named groups",
        "Python 3.5 changed the limit of 100 named groups",
    )
    search = request_pair.head.files[SEARCH_TESTS].replace(
        "import parse\n", "import parse\nimport pytest\nimport sys\n", 1
    )
    request_pair.head.files[SEARCH_TESTS] = search.replace(
        "def test_basic():",
        '@pytest.mark.skipif(sys.version_info[0] < 3, reason="requires Python 3")\n'
        "def test_basic():",
        1,
    )
    rows = selected(request_pair)
    for sid, path in zip(DEFERRED_MATCHES, (PARSE_TESTS, SEARCH_TESTS), strict=True):
        assert rows[sid].evidence_path == [sid, f"{path}::<module>"]


FINDALL_TESTS = "tests/test_findall.py"
FINDALL_ITERATION = tuple(
    f"{FINDALL_TESTS}::{name}" for name in ("test_findall", DEFERRED_TEST, "test_case_sensitivity")
)
FINDALL_TEXT = '"<p>some <b>bold</b> text</p>"'


@pytest.mark.parametrize("sid", FINDALL_ITERATION)
def test_literal_findall_iteration_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="deferred-match")
    assert previous[sid].evidence_path == [sid, "parse.py::findall", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_findall", FINDALL_TEXT, "runtime_text"),
        ("test_findall", FINDALL_TEXT, repr("x" * 257)),
        ("test_findall", '">{}<"', "runtime_format"),
        ("test_findall", '">{}<"', '""'),
        ("test_findall", '">{}<"', '"{}"'),
        ("test_findall", '">{}<"', '">{:%f}<"'),
        ("test_findall", FINDALL_TEXT, f"{FINDALL_TEXT}, pos=3"),
        ("test_findall", FINDALL_TEXT, f"{FINDALL_TEXT}, endpos=24"),
        ("test_findall", FINDALL_TEXT, f"{FINDALL_TEXT}, extra_types=converters"),
        ("test_findall", "r.fixed[0]", "r.fixed[1]"),
        ("test_findall", '"".join(', '" ".join('),
        ("test_findall", f"{FINDALL_TEXT})", f"{FINDALL_TEXT}) if keep(r)"),
        ("test_findall", '"some bold text"', '"someboldtext"'),
        (DEFERRED_TEST, "evaluate_result=False", "evaluate_result=0"),
        (DEFERRED_TEST, "m.evaluate_result()", "m.evaluate_result(1)"),
        (DEFERRED_TEST, "m.evaluate_result().fixed[0]", "m.fixed[0]"),
        ("test_case_sensitivity", "case_sensitive=True", "case_sensitive=runtime_case"),
        ("test_case_sensitivity", "case_sensitive=True", "case_sensitive=1"),
        ("test_case_sensitivity", 'assert l == ["hi"]', 'assert l == ["HI"]'),
        ("test_case_sensitivity", "assert l == []", 'assert l == ["hi"]'),
    ],
)
def test_findall_keeps_unproved_calls_and_consumers(request_pair, name, original, edited):
    replace_test_source(request_pair, name, original, edited, path=FINDALL_TESTS)
    assert f"{FINDALL_TESTS}::{name}" in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        "\nResultIterator.__next__ = alternate_next\n",
        "\nMatch.evaluate_result = alternate_evaluation\n",
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
    ],
)
def test_findall_keeps_changed_iterator_or_initialization(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(FINDALL_ITERATION) <= selected(request_pair).keys()


def test_findall_keeps_independent_test_module_evidence(request_pair):
    for snapshot, reason in ((request_pair.base, "Python 3"), (request_pair.head, "Python 3 only")):
        source = snapshot.files[FINDALL_TESTS].replace(
            "import parse\n", "import parse\nimport pytest\nimport sys\n", 1
        )
        snapshot.files[FINDALL_TESTS] = (
            source
            + f"\n\n@pytest.mark.skipif(sys.version_info[0] < 3, reason={reason!r})\n"
            + "def test_independent_registration():\n    assert True\n"
        )
    rows = selected(request_pair)
    for sid in FINDALL_ITERATION:
        assert rows[sid].evidence_path == [sid, f"{FINDALL_TESTS}::<module>"]


EAGER_SEARCH = tuple(
    f"{SEARCH_TESTS}::{name}" for name in ("test_basic", "test_multiline", "test_pos")
)
PLAIN_SEARCH_TEXT = '" a b c "'


@pytest.mark.parametrize("sid", EAGER_SEARCH)
def test_eager_search_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="findall")
    assert previous[sid].evidence_path == [sid, "parse.py::search", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_basic", '"a {} c"', "runtime_format"),
        ("test_basic", '"a {} c"', '"a {:%f} c"'),
        ("test_basic", PLAIN_SEARCH_TEXT, "runtime_text"),
        ("test_basic", PLAIN_SEARCH_TEXT, repr("x" * 257 + " a b c ")),
        ("test_basic", PLAIN_SEARCH_TEXT, '"é a b c "'),
        ("test_basic", PLAIN_SEARCH_TEXT, '" a x c a b c "'),
        ("test_basic", PLAIN_SEARCH_TEXT, f"{PLAIN_SEARCH_TEXT}, endpos=6"),
        ("test_basic", PLAIN_SEARCH_TEXT, f"{PLAIN_SEARCH_TEXT}, evaluate_result=False"),
        ("test_basic", PLAIN_SEARCH_TEXT, f"{PLAIN_SEARCH_TEXT}, case_sensitive=False"),
        ("test_basic", '("b",)', '("z",)'),
        ("test_basic", 'assert r.fixed == ("b",)', 'observe(r)\n    assert r.fixed == ("b",)'),
        ("test_multiline", SEARCH_TEXT, f'{SEARCH_TEXT}, extra_types={{"d": convert}}'),
        ("test_multiline", SEARCH_TEXT, r'"age: 17\nage: 42\n"'),
        ("test_multiline", SEARCH_TEXT, r'"age: +42\nage: 42\n"'),
        ("test_multiline", SEARCH_TEXT, r'"age: 0X2a\nage: 42\n"'),
        ("test_multiline", SEARCH_TEXT, r'"age: 0B101010\nage: 42\n"'),
        ("test_multiline", SEARCH_TEXT, r'"age: 0O52\nage: 42\n"'),
        ("test_multiline", SEARCH_TEXT, r'"age: 0042\nage: 42\n"'),
        ("test_multiline", "(42,)", '("42",)'),
        ("test_pos", ", 2)", ", runtime_offset)"),
        ("test_pos", ", 2)", ", 3)"),
        ("test_pos", ", 2)", ", 2.0)"),
        ("test_pos", ", 2)", ", True)"),
        ("test_pos", ", 2)", ", pos=2)"),
        ("test_pos", ", 2)", ", 2, 7)"),
        ("test_pos", PLAIN_SEARCH_TEXT, '" a b c a d c "'),
        ("test_pos", PLAIN_SEARCH_TEXT, '"no matching text"'),
        ("test_pos", "assert r is None", "assert r is not None"),
    ],
)
def test_eager_search_keeps_unproved_calls_or_first_matches(request_pair, name, original, edited):
    replace_test_source(request_pair, name, original, edited, path=SEARCH_TESTS)
    sid = f"{SEARCH_TESTS}::{name}"
    row = selected(request_pair)[sid]
    assert row.evidence_path == [sid, "parse.py::search", "parse.py::<module>"]
    assert row.score == 40
    assert row.path_revision == "both"


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nParser.evaluate_result = alternate_evaluation\n",
    ],
)
def test_eager_search_keeps_changed_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(EAGER_SEARCH) <= selected(request_pair).keys()


def test_eager_search_keeps_independent_test_module_evidence(request_pair):
    for snapshot, reason in ((request_pair.base, "Python 3"), (request_pair.head, "Python 3 only")):
        source = snapshot.files[SEARCH_TESTS].replace(
            "import parse\n", "import parse\nimport pytest\nimport sys\n", 1
        )
        snapshot.files[SEARCH_TESTS] = (
            source
            + f"\n\n@pytest.mark.skipif(sys.version_info[0] < 3, reason={reason!r})\n"
            + "def test_independent_registration():\n    assert True\n"
        )
    rows = selected(request_pair)
    for sid in EAGER_SEARCH:
        assert rows[sid].evidence_path == [sid, f"{SEARCH_TESTS}::<module>"]


LITERAL_ESCAPING = tuple(
    f"{PARSE_TESTS}::{name}"
    for name in ("test_no_match", "test_nothing", "test_question_mark", "test_pipe")
)
BRACE_FORMAT = '"{{hello}}"'
BRACE_TEXT = '"{hello}"'
QUESTION_TEXT = repr('"teststr"?')
PIPE_TEXT = '"| teststr"'


@pytest.mark.parametrize("sid", LITERAL_ESCAPING)
def test_literal_escaping_bypasses_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="eager-search")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, f"{PARSE_TESTS}::test_regular_expression"):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize("text", ["before {hello}", "{hello} after", "{hello}\n"])
def test_literal_brace_miss_requires_the_entire_input(request_pair, text):
    replace_test_source(request_pair, "test_no_match", '"hello"', repr(text))
    assert LITERAL_ESCAPING[0] not in selected(request_pair)


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_no_match", BRACE_FORMAT, '"{{hello}"'),
        ("test_no_match", BRACE_FORMAT, '"{hello}}"'),
        ("test_no_match", BRACE_FORMAT, '"{hello:%f}"'),
        ("test_no_match", BRACE_FORMAT, "runtime_format"),
        ("test_no_match", '"hello"', BRACE_TEXT),
        ("test_no_match", '"hello"', "runtime_text"),
        ("test_no_match", " is None", " == None"),
        ("test_no_match", '"hello")', '"hello", evaluate_result=False)'),
        ("test_nothing", BRACE_FORMAT, '"{hello}"'),
        ("test_nothing", BRACE_TEXT, '"hello"'),
        ("test_nothing", BRACE_TEXT, f'{BRACE_TEXT}, extra_types={{"x": convert}}'),
        ("test_nothing", "r.fixed == ()", 'r.fixed == ("hello",)'),
        ("test_nothing", "r.named == {}", "r.named == dict()"),
        ("test_nothing", "    assert r.named == {}", ""),
        ("test_question_mark", QUESTION_TEXT, repr('"teststr"')),
        ("test_question_mark", QUESTION_TEXT, repr('"teststr"??')),
        ("test_question_mark", QUESTION_TEXT, repr('"téststr"?')),
        ("test_question_mark", QUESTION_TEXT, f"{QUESTION_TEXT}, case_sensitive=False"),
        ("test_question_mark", "r[0]", "r.fixed[0]"),
        ("test_question_mark", "r[0]", "r[-1]"),
        ("test_question_mark", "r[0]", "r[:1]"),
        ("test_pipe", PIPE_TEXT, '" teststr"'),
        ("test_pipe", PIPE_TEXT, "value"),
        ("test_pipe", PIPE_TEXT, repr("| " + "x" * 257)),
        ("test_pipe", '"| {}"', '"| {:d}"'),
        ("test_pipe", "r[0]", 'r["0"]'),
        ("test_pipe", '== "teststr"', '== "wrong"'),
    ],
)
def test_literal_escaping_keeps_unproved_calls_or_results(request_pair, name, original, edited):
    replace_test_source(request_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    row = selected(request_pair)[sid]
    assert row.evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert row.score == 40
    assert row.path_revision == "both"


@pytest.mark.parametrize(
    "edit",
    [
        '\nREGEX_SAFETY = re.compile("x")\n',
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nResult.__getitem__ = alternate_index\n",
    ],
)
def test_literal_escaping_keeps_changed_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(LITERAL_ESCAPING) <= selected(request_pair).keys()


def test_literal_escaping_keeps_independent_test_module_evidence(request_pair):
    for snapshot, reason in ((request_pair.base, "Python 3"), (request_pair.head, "Python 3 only")):
        snapshot.files[PARSE_TESTS] += (
            f"\n\n@pytest.mark.skipif(sys.version_info[0] < 3, reason={reason!r})\n"
            "def test_independent_registration():\n    assert True\n"
        )
    rows = selected(request_pair)
    for sid in LITERAL_ESCAPING:
        assert rows[sid].evidence_path == [sid, f"{PARSE_TESTS}::<module>"]


BUG_TESTS = "tests/test_bugs.py"
PARSETYPE_TESTS = "tests/test_parsetype.py"
UNTYPED_FLAGS = (
    f"{PARSE_TESTS}::test_multiline",
    f"{PARSE_TESTS}::test_unicode",
    f"{BUG_TESTS}::test_match_trailing_newline",
    f"{PARSETYPE_TESTS}::test_case_sensitivity",
)
MULTILINE_FORMAT = r'"hello\n{}\nworld"'
MULTILINE_TEXT = r'"hello\nthere\nworld"'
CASE_TEXT = '"spam spam spam"'
CASE_ASSERTION = f'assert parse.parse("SPAM {{}} SPAM", {CASE_TEXT}, case_sensitive=True) is None'


@pytest.mark.parametrize("sid", UNTYPED_FLAGS)
def test_untyped_flags_bypass_fractional_entry(request_pair, sid):
    previous = selected(request_pair, format_directives="literal-escaping")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    rows = selected(request_pair)
    assert sid not in rows
    for retained in (READER, GENERATED, ADDED, f"{PARSE_TESTS}::test_regular_expression"):
        assert rows[retained] == previous[retained]


@pytest.mark.parametrize(
    ("path", "name", "original", "edited"),
    [
        (PARSE_TESTS, "test_multiline", MULTILINE_FORMAT, "runtime_format"),
        (PARSE_TESTS, "test_multiline", MULTILINE_FORMAT, r'"hello\n{:d}\nworld"'),
        (PARSE_TESTS, "test_multiline", MULTILINE_TEXT, "runtime_text"),
        (PARSE_TESTS, "test_multiline", MULTILINE_TEXT, r'"hello\nthere\nworld\n"'),
        (PARSE_TESTS, "test_multiline", '== "there"', '== "wrong"'),
        (PARSE_TESTS, "test_multiline", "r.fixed[0]", "r.fixed[1]"),
        (PARSE_TESTS, "test_multiline", "r.fixed[0]", "r[0]"),
        (PARSE_TESTS, "test_unicode", '"t€ststr"', '""'),
        (PARSE_TESTS, "test_unicode", '"t€ststr"', repr("€" * 257)),
        (PARSE_TESTS, "test_unicode", '"t€ststr"', 'f"{value}€"'),
        (PARSE_TESTS, "test_unicode", '"t€ststr")', '"t€ststr", extra_types={"x": convert})'),
        (PARSE_TESTS, "test_unicode", "r[0]", "r[-1]"),
        (PARSE_TESTS, "test_unicode", "r[0]", 'r["0"]'),
        (BUG_TESTS, "test_match_trailing_newline", r'"test\n"', '"test"'),
        (
            BUG_TESTS,
            "test_match_trailing_newline",
            r'"test\n")',
            r'"test\n", evaluate_result=False)',
        ),
    ],
)
def test_untyped_flags_keep_unproved_captures(request_pair, path, name, original, edited):
    replace_test_source(request_pair, name, original, edited, path=path)
    row = selected(request_pair)[f"{path}::{name}"]
    assert row.evidence_path == [f"{path}::{name}", "parse.py::parse", "parse.py::<module>"]
    assert row.score == 40
    assert row.path_revision == "both"


@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (CASE_TEXT, "runtime_text"),
        ('"SPAM {} SPAM"', '"SPAM {:%f} SPAM"'),
        (f"{CASE_TEXT})", f"{CASE_TEXT}, case_sensitive=True)"),
        ("case_sensitive=True", "case_sensitive=False"),
        ("case_sensitive=True", "case_sensitive=runtime_flag"),
        ("case_sensitive=True", "case_sensitive=1"),
        ("case_sensitive=True", "**options"),
        ("case_sensitive=True", "case_sensitive=True, extra_types=converters"),
        (CASE_ASSERTION, CASE_ASSERTION.replace(CASE_TEXT, '"SPAM spam SPAM"')),
        (CASE_ASSERTION, CASE_ASSERTION.replace(CASE_TEXT, '"different text"')),
        (CASE_ASSERTION, CASE_ASSERTION.replace(" is None", " == None")),
        (CASE_ASSERTION, ""),
        ('== "spam"', '== "SPAM"'),
    ],
)
def test_untyped_flags_require_both_case_assertions(request_pair, original, edited):
    replace_test_source(
        request_pair, "test_case_sensitivity", original, edited, path=PARSETYPE_TESTS
    )
    assert UNTYPED_FLAGS[-1] in selected(request_pair)


def test_untyped_flags_keep_a_case_sensitive_match(request_pair):
    for _ in range(2):
        replace_test_source(
            request_pair,
            "test_case_sensitivity",
            CASE_TEXT,
            '"SPAM spam SPAM"',
            path=PARSETYPE_TESTS,
        )
    assert UNTYPED_FLAGS[-1] in selected(request_pair)


@pytest.mark.parametrize(
    "edit",
    [
        '\ndt_format_symbols_re = re.compile("|".join(dt_format_to_regex.values()))\n',
        "\nParser._match_re = alternate_match\n",
        "\nResult.__getitem__ = alternate_index\n",
    ],
)
def test_untyped_flags_keep_changed_initialization_in_one_revision(request_pair, edit):
    request_pair.head.files["parse.py"] += edit
    assert set(UNTYPED_FLAGS) <= selected(request_pair).keys()


def test_untyped_flags_keep_independent_test_module_evidence(request_pair):
    imports = {
        PARSE_TESTS: "",
        BUG_TESTS: "import pytest\nimport sys\n",
        PARSETYPE_TESTS: "import sys\n",
    }
    for snapshot, reason in ((request_pair.base, "Python 3"), (request_pair.head, "Python 3 only")):
        for path, extra_imports in imports.items():
            source = snapshot.files[path].replace(
                "import parse\n", "import parse\n" + extra_imports, 1
            )
            snapshot.files[path] = (
                source
                + f"\n\n@pytest.mark.skipif(sys.version_info[0] < 3, reason={reason!r})\n"
                + "def test_independent_registration():\n    assert True\n"
            )
    rows = selected(request_pair)
    for sid in UNTYPED_FLAGS:
        assert rows[sid].evidence_path == [sid, f"{sid.split('::')[0]}::<module>"]


HYPHENATED_CASE = CASE.with_name("parse_hyphenated_fields.json")
HYPHENATED_CAPTURES = (
    "test_fixed",
    "test_named",
    "test_mixed",
    "test_multiline",
    "test_unicode",
    "test_no_match",
    "test_nothing",
    "test_pipe",
    "test_question_mark",
)
ADDED_HYPHENATED_TESTS = (
    "test_hyphen_inside_field_name",
    "test_hyphen_inside_field_name_collision_handling",
)


@pytest.fixture
def hyphenated_pair():
    return CorpusCase.model_validate_json(HYPHENATED_CASE.read_bytes()).request


@pytest.mark.parametrize("name", HYPHENATED_CAPTURES)
def test_hyphenated_fields_exclude_proven_captures(hyphenated_pair, name):
    sid = f"{PARSE_TESTS}::{name}"
    previous = selected(hyphenated_pair, format_directives="untyped-flags")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    current = selected(hyphenated_pair)
    assert sid not in current
    for added in ADDED_HYPHENATED_TESTS:
        changed_sid = f"{PARSE_TESTS}::{added}"
        assert current[changed_sid] == previous[changed_sid]
        assert current[changed_sid].evidence_path == [changed_sid]
        assert current[changed_sid].path_revision == "after"


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_fixed", '"hello {}"', "runtime_format"),
        ("test_fixed", '"hello world"', "runtime_text"),
        ("test_fixed", '"hello {}"', '"hello {:w}"'),
        ("test_fixed", '"hello world")', '"hello world", extra_types={"w": convert})'),
        ("test_fixed", '== ("world",)', '== ("other",)'),
        ("test_named", '"hello {name}"', '"hello {new-name}"'),
        ("test_named", '"hello {name}", "hello world"', '"{new_name} {new.name}", "one two"'),
        ("test_named", '"hello {name}", "hello world"', '"{name} {name}", "one two"'),
        ("test_no_match", BRACE_FORMAT, '"{{hello}"'),
    ],
)
def test_hyphenated_fields_keep_unproved_captures(hyphenated_pair, name, original, edited):
    replace_test_source(hyphenated_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert row.path_revision == "both"


@pytest.mark.parametrize(
    "edit",
    [
        "\nPARSE_RE = re.compile(provided_pattern)\n",
        "\nParser._to_group_name = alternate_group_name\n",
        "\ninitialize()\n",
    ],
)
def test_hyphenated_fields_keep_one_sided_initialization(hyphenated_pair, edit):
    hyphenated_pair.head.files["parse.py"] += edit
    assert f"{PARSE_TESTS}::test_fixed" in selected(hyphenated_pair)


@pytest.mark.parametrize(
    "header",
    [
        "@pytest.mark.skipif(sys.version_info[0] < 3, reason='Python 3')\ndef added():",
        "def added(fixture):",
    ],
)
def test_hyphenated_fields_require_isolated_registration(hyphenated_pair, header):
    added = ADDED_HYPHENATED_TESTS[0]
    hyphenated_pair.head.files[PARSE_TESTS] = hyphenated_pair.head.files[PARSE_TESTS].replace(
        f"def {added}():", header.replace("added", added)
    )
    sid = f"{PARSE_TESTS}::test_fixed"
    assert sid in selected(hyphenated_pair)


def test_hyphenated_fields_keep_independent_resolved_path(hyphenated_pair):
    replace_test_source(
        hyphenated_pair,
        "test_fixed",
        'assert r.fixed == ("world",)',
        'assert r.fixed == ("world",)\n    check_marker()',
    )
    for i, snapshot in enumerate((hyphenated_pair.base, hyphenated_pair.head)):
        snapshot.files[PARSE_TESTS] += f"\n\ndef check_marker():\n    return {i}\n"
    sid = f"{PARSE_TESTS}::test_fixed"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, f"{PARSE_TESTS}::check_marker"]
    assert row.path_revision == "both"


def test_hyphenated_fields_keep_unproved_collection_hook(hyphenated_pair):
    for snapshot in (hyphenated_pair.base, hyphenated_pair.head):
        snapshot.files["tests/conftest.py"] = "def pytest_collection_modifyitems(items): ...\n"
    sid = f"{PARSE_TESTS}::test_fixed"
    assert sid in selected(hyphenated_pair)


def test_hyphenated_fields_keep_shadowed_parse_binding(hyphenated_pair):
    replace_test_source(
        hyphenated_pair,
        "test_fixed",
        "    r = parse.parse(",
        "    import other as parse\n    r = parse.parse(",
    )
    sid = f"{PARSE_TESTS}::test_fixed"
    assert sid in selected(hyphenated_pair)


def test_hyphenated_fields_keep_directly_edited_capture(hyphenated_pair):
    hyphenated_pair.head.files[PARSE_TESTS] = hyphenated_pair.head.files[PARSE_TESTS].replace(
        'r = parse.parse("hello {}", "hello world")\n    assert r.fixed == ("world",)',
        'r = parse.parse("hello {}", "hello hello")\n    assert r.fixed == ("hello",)',
        1,
    )
    sid = f"{PARSE_TESTS}::test_fixed"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid]
    assert row.path_revision == "both"
    assert row.score == 90


@pytest.mark.parametrize("sid", TYPED_CAPTURES + REPEATED_CAPTURES)
def test_hyphenated_typed_captures_exclude_proven_routes(hyphenated_pair, sid):
    previous = selected(hyphenated_pair, format_directives="hyphenated-fields")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    current = selected(hyphenated_pair)
    assert sid not in current
    assert current[TYPE_MISMATCH] == previous[TYPE_MISMATCH]
    for name in ADDED_HYPHENATED_TESTS:
        changed_sid = f"{PARSE_TESTS}::{name}"
        assert current[changed_sid] == previous[changed_sid]
        assert current[changed_sid].evidence_path == [changed_sid]


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_hexadecimal", '"{:d}"', "provided_format"),
        ("test_hexadecimal", '"abcdef")', '"abcdef", extra_types={"d": convert})'),
        (
            "test_typed",
            '"hello 12 people")\n    assert r.fixed == ("12",',
            'computed_text)\n    assert r.fixed == ("12",',
        ),
        ("test_typed", '== ("12", "people")', '== (12, "people")'),
        ("test_typed", '"hello 12 people"', '"hello 0xC people"'),
        ("test_typed_fail", '"hello people 12"', '"hello 12 people"'),
        ("test_named_typed", '"hello {number:w} {things}"', '"hello {number-w:w} {things}"'),
        ("test_named_typed", '"hello {number:w} {things}"', '"hello {number:w} {number.x}"'),
        ("test_named_repeated_type", '"{n:d} {n:d}"', '"{n:d} {n:w}"'),
        ("test_named_repeated_type", '== {"n": 1}', '== {"n": "1"}'),
        ("test_named_repeated_type_fail_value", '"1 2"', '"1 1"'),
        (
            "test_named_repeated",
            '"{n} {n}", "x x"',
            '"{user_id} {user.id}", "x x"',
        ),
    ],
)
def test_hyphenated_typed_captures_keep_unproved_routes(hyphenated_pair, name, original, edited):
    replace_test_source(hyphenated_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert row.path_revision == "both"


def test_hyphenated_typed_captures_keep_one_sided_converter(hyphenated_pair):
    hyphenated_pair.head.files["parse.py"] += "\nint_convert = other_converter\n"
    assert set(TYPED_CAPTURES + REPEATED_CAPTURES) <= selected(hyphenated_pair).keys()


def test_hyphenated_typed_captures_keep_unproved_registration(hyphenated_pair):
    name = ADDED_HYPHENATED_TESTS[0]
    hyphenated_pair.head.files[PARSE_TESTS] = hyphenated_pair.head.files[PARSE_TESTS].replace(
        f"def {name}():", f"def {name}(fixture):"
    )
    assert set(TYPED_CAPTURES + REPEATED_CAPTURES) <= selected(hyphenated_pair).keys()


def test_hyphenated_typed_captures_keep_independent_resolved_path(hyphenated_pair):
    replace_test_source(
        hyphenated_pair,
        "test_named_repeated_type",
        'assert r.named == {"n": 1}',
        'assert r.named == {"n": 1}\n    check_marker()',
    )
    for i, snapshot in enumerate((hyphenated_pair.base, hyphenated_pair.head)):
        snapshot.files[PARSE_TESTS] += f"\n\ndef check_marker():\n    return {i}\n"
    sid = f"{PARSE_TESTS}::test_named_repeated_type"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, f"{PARSE_TESTS}::check_marker"]
    assert row.path_revision == "both"


@pytest.mark.parametrize("sid", ALIGNED_CAPTURES + FIXED_POINT)
def test_hyphenated_alignment_excludes_only_proved_routes(hyphenated_pair, sid):
    previous = selected(hyphenated_pair, format_directives="hyphenated-typed-captures")
    assert previous[sid].evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert previous[sid].score == 40
    assert previous[sid].path_revision == "both"
    current = selected(hyphenated_pair)
    assert sid not in current
    assert current[TYPE_MISMATCH] == previous[TYPE_MISMATCH]
    for name in ADDED_HYPHENATED_TESTS:
        changed = f"{PARSE_TESTS}::{name}"
        assert current[changed] == previous[changed]
        assert current[changed].evidence_path == [changed]


@pytest.mark.parametrize(
    ("name", "original", "edited"),
    [
        ("test_right", '"hello {:>}"', "provided_format"),
        ("test_center", "{:^}", "{:*^}"),
        ("test_left", '("hello",)', '("hello ",)'),
        ("test_named_aligned_typed", "{number:^d} {things}", "{field-id:^d} {field_id}"),
        ("test_named_aligned_typed", "{number:^d} {things}", "{number:^d} {number}"),
        ("test_named_aligned_typed", '"hello      12      people"', '"hello      0xc      people"'),
        ("test_sign", "{: .7f}", "{:%f}"),
        ("test_precision", '"Pi/10 = -.31415"', "provided_text"),
        ("test_precision", '"Pi/10 = -.31415")', '"Pi/10 = -.31415", extra_types=types)'),
        ("test_precision", '"Pi/10 = -.31415"', '"Pi/10 = -3.1415e-1"'),
        ("test_precision", "(-0.31415,)", "(0.31415,)"),
    ],
)
def test_hyphenated_alignment_keeps_incomplete_calls(hyphenated_pair, name, original, edited):
    replace_test_source(hyphenated_pair, name, original, edited)
    sid = f"{PARSE_TESTS}::{name}"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, "parse.py::parse", "parse.py::<module>"]
    assert row.path_revision == "both"


@pytest.mark.parametrize("revision", ["base", "head"])
def test_hyphenated_alignment_requires_initialization_in_each_revision(hyphenated_pair, revision):
    getattr(hyphenated_pair, revision).files["parse.py"] += "\nfloat = other_converter\n"
    assert set(ALIGNED_CAPTURES + FIXED_POINT) <= selected(hyphenated_pair).keys()


def test_hyphenated_alignment_keeps_unproved_collection(hyphenated_pair):
    added = ADDED_HYPHENATED_TESTS[0]
    hyphenated_pair.head.files[PARSE_TESTS] = hyphenated_pair.head.files[PARSE_TESTS].replace(
        f"def {added}():", f"def {added}(fixture):"
    )
    assert set(ALIGNED_CAPTURES + FIXED_POINT) <= selected(hyphenated_pair).keys()


def test_hyphenated_alignment_keeps_independent_call(hyphenated_pair):
    replace_test_source(
        hyphenated_pair, "test_precision", "(-0.31415,)", "(-0.31415,)\n    check_marker()"
    )
    for i, snapshot in enumerate((hyphenated_pair.base, hyphenated_pair.head)):
        snapshot.files[PARSE_TESTS] += f"\n\ndef check_marker():\n    return {i}\n"
    sid = f"{PARSE_TESTS}::test_precision"
    row = selected(hyphenated_pair)[sid]
    assert row.evidence_path == [sid, f"{PARSE_TESTS}::check_marker"]
    assert row.path_revision == "both"
