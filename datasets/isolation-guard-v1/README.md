# Isolation Guard v1

Milestone 102 adds an offline veto between a checked exclusion and a
selection change. An unsupported operation restores or keeps the proposal's
parent recommendation, retaining its evidence. The guard never generates a
new dependency, score or exclusion. No production policy changed.

Read the [contract](CONTRACT.md) for assumptions and bounds and the
[failure inventory](FAILURES.md) for the minimal examples and historical
comparison. The new code and controls are in
[producer](../../scripts/isolation_guard.py),
[independent checker](../../scripts/isolation_guard_check.py),
[campaign](../../scripts/isolation_guard_campaign.py) and
[regressions](../../tests/test_isolation_guard.py).

## Reproduction

Run from the root of this checkout with its Python 3.12 environment.

```sh
.venv/bin/pytest --no-cov tests/test_isolation_guard.py
PYTHONHASHSEED=73 .venv/bin/python -m scripts.isolation_guard_campaign --verify
```

The verifier rebuilds both campaign receipts and checks the code pins.
It never replaces a first observation. During development the recording
commands were run once in order with `PYTHONHASHSEED=11`, first
`--development`, then `--freeze`, then `--final`. Each writes its own
artifact exclusively. The first stage includes the historical paired
replay of the minimal controls. No third-party program is imported or run.

## Effect on the existing proposals

A source-only check of eleven development projects covered all 36 test
definitions with affirmative isolation and a withdrawal or protection
role in milestone 100. The 27 earlier withdrawals remain eligible.
Four protected proposals also pass this extra check. They still require
the separate milestone 101 obligation and checked ancestor evidence.

| Development change | Caller | Guard outcome |
|---|---|---|
| life_cascade | `tests/test_event_query.py::test_print_event_cascade_empty_log` | Eligible. Two field resets at `tests/test_event.py:58,93` are deferred. Both earlier checks independently report this sibling unrelated on both sides. |
| meridian_246 | `tests/test_recognizer.py::test_check_string_group` | Eligible. Imported enum data and literal string rows are supported. |
| meridian_246 | `tests/test_recognizer.py::test_retrieve_unmatched` | Eligible. The recognizer fixture yields once at the end of its body. |
| meridian_246 | `tests/test_recognizer.py::test_split_format_components` | Eligible. The scanner found no new setup or alias veto. |
| vantage_339 | `tests/test_analytics.py::AnalyticsTests.test_empty` | Keep. The first stop is the suspension in `insightnexus/quality.py:45` on base. The loop resumes and changes its local state. The gate cannot prove isolation through that resume. |
| prism_299 | `test/test_dryable.py::test_decorator_leaves_docstring_intact_issue_2` | Extra veto at `examples/dryable_save_to_db.py:8` on base. A custom decorator runs at definition time. The preceding obligation can stop independently. |
| life_number | `tests/test_elements.py::TypeOfAddressTestCase.test_decode_invalid_extension`, `test_decode_invalid_npi`, `test_unknown` | Extra veto from alternate runner activation in `tox.ini`. These were already protected. |

These are retrospective safety checks. The decisions and accuracy effects
of the combined candidate are recorded separately in the
[Compass study](../compass-v1/). The extra refusal on the generator illustrates
the cost of scanning every captured module. A less conservative rule needs
a separate argument that the suspended function cannot affect the test,
or that its relevant state remains valid through the resume.

## Interpretation

The four documented same-file counterexamples still receive affirmative
records from both earlier pairs. The new gate rejects each. Among all 27
minimal risk templates, 14 reached that historical acceptance point, 11
lacked checked avoidance and two stopped at isolation. All four positive
controls passed the historical pairs. This measures what the methods accept
on source examples. It does not establish a failure rate on real projects.
The source judgments and challenge design were produced by agents. There
was no independent human adjudication.

## Recorded challenges

The focused suite passed 124 tests under Python 3.12.0. Ruff checked and
formatted the four new Python files. The campaign also measured each scan
in isolation. Both agreed on every generated pair.

| Receipt | Seed | Unique pairs | Hazards declined | Positive controls admitted | Unsafe confirmations | Disagreements |
|---|---:|---:|---:|---:|---:|---:|
| [Development](development.json) | 11 | 3,720 | 3,240 | 480 | 0 | 0 |
| [First reserved run](final.json) | 73 | 3,720 | 3,240 | 480 | 0 | 0 |

The table lists generator seeds. The recording process used Python
hash seed 11 for both phases. The reserved cases began only after
[the implementation was pinned](freeze.json). These 7,440 programs are
variations within one grammar, not independent projects. Cases can be
intentionally conservative, especially for unused declarations.

| File | SHA-256 |
|---|---|
| `development.json` | `9e62d9a92dcf1c98a6b603c7c1c3ecdb1d45869b77383eec1ba7395e51090b7a` |
| `freeze.json` | `bb5e5f5b5592a020c54d357ce351d38784b27740f1d2d368348a56d1c6af2f1e` |
| `final.json` | `d4655b54593d50b488568e6ed07c67cfa3c8aef254ced702b09385eeb694420d` |

For each phase, `observations_sha256` inside the receipt separately
commits to the stream of normalized pairs, expected answers and three
actual decisions. Neither that digest nor the source manifest supplies an
external signature. Reproduction requires trusted copies of the pins and
the sealed parent implementations.

A new process running `--verify` with Python hash seed 73 reproduced both
receipts byte for byte, including the minimal ancestor decisions.
