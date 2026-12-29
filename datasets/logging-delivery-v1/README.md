# Logging delivery v1 · milestone 93

**Offline development replay.** Five additional tests reach an edited
logger filter and five reach an edited formatter operation under explicit
framework assumptions. The first group depends on successful handler
setup. The second requires an application-supplied field that passes the
formatter's actual predicate. All 2,858 prior whole-head selections
retain their ranks. No draft unaffected, uncertain or unclassified picks
are added or lost.

[Caller traces](TRACE.md) · [All budgets](BUDGETS.md) · [Remaining misses](MISSES.md) · [Receipt](receipt.json) · [Tests](../../tests/test_logging_delivery.py)

## Measurement

The baseline is the exact [Constructor flow v1](../constructor-flow-v1/README.md)
report. Both projects were chosen from its known misses. The original
Meridian judgments are source-based drafts with human review pending.
The gains concern two different delivery paths in two development
projects. Neither path has prospective replication here. No runtime
failures, speed improvement or release eligibility can be inferred.

| Population, uncapped | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian 24, unchanged | 37 → 47 | 47 | 30 → 20 | 44.05 → 50.00% | 55.22 → 70.15% | 49.01 → 58.39% |
| Meridian 24, whole head | 54 → 64 | 47 | 30 → 20 | 53.47 → 57.66% | 64.29 → 76.19% | 58.38 → 65.64% |
| All 560, unchanged | 1,430 → 1,440 | 770 | 98 → 88 | 65.00 → 65.16% | 93.59 → 94.24% | 76.72 → 77.05% |
| All 560, whole head | 1,674 → 1,684 | 770 | 101 → 91 | 68.49 → 68.62% | 94.31 → 94.87% | 79.36 → 79.64% |

The 24-project unchanged panel now selects 47 of 67 draft affected
definitions. Precision is 47/94 with two more uncertain picks consuming
budget. Across 560 cases, unchanged selections total 2,623, including
413 of 468 uncertain definitions. Whole-head selections total 2,868,
including 414 of 469 uncertain definitions. Both populations have zero
unclassified selections or omissions. The previously unsupported layout
`horizon_082` remains outside both arms.

The evaluator filters the population before cutting each case's queue.
At 1, 3, 5, 10 and uncapped, unchanged affected gains are 2, 6, 10, 10
and 10. Whole-head gains are 1, 3, 7, 10 and 10. The three previously
selected direct edits in logging-py remain first. All 558 other supported
cases, including the nine Light Cache additions, have identical orders.
No incumbent is displaced at any measured cutoff. The precision gain
comes entirely from additional affected picks. No fallback was removed.

## Exact additions

Ranks are one-based within the named case, before any budget cut.
The [pre-implementation review](TRACE.md) records source locations,
revision IDs and first missing facts per caller. Both real-socket tests
and seven tests relying on implicit record fields remain uncertain and
unselected.

| Stable test ID | Unchanged / whole rank | Witness |
| --- | ---: | --- |
| `test/test_ut.py::TestDd.test_dd_reports_its_caller` | 1 / 1 | First DEBUG call before assertLogs |
| `test/test_ut.py::TestWaitListening.test_wait_listening_bounds_each_wait_by_timeout` | 2 / 2 | Mocked connect timeout |
| `test/test_ut.py::TestWaitListening.test_wait_listening_closes_the_socket_when_setsockopt_fails` | 3 / 3 | Mocked option failure |
| `test/test_ut.py::TestWaitListening.test_wait_listening_connects_after_a_refusal` | 4 / 4 | First mocked refusal |
| `test/test_ut.py::TestWaitListening.test_wait_listening_retries_a_failed_socket` | 5 / 5 | Mocked construction failure |
| `tests/logger_test.py::LoggerTest.test_error_context` | 1 / 4 | ERROR merges account and error |
| `tests/logger_test.py::LoggerTest.test_extra` | 2 / 5 | INFO with explicit bar |
| `tests/logger_test.py::LoggerTest.test_json_logger_exception_includes_error` | 3 / 6 | Caught TypeError, ERROR with parentContext |
| `tests/logger_test.py::LoggerTest.test_json_logger_will_log_additional_context_using_child` | 4 / 7 | Child INFO with parentContext and childContext |
| `tests/logger_test.py::LoggerTest.test_normal_context` | 5 / 8 | INFO carries account only |

In `meridian_300`, the base operation is `inspect.stack()[1:]` at
60[16,35). Head reaches `inspect.currentframe().f_back` at 60[16,45).
A logger filter runs before the handler threshold check. No record
formatting or successful output is required.

In `meridian_351`, a stream handler with threshold NOTSET receives the
record after the INFO logger threshold and any logger filter. The
formatter must pass its message, exception, host and process prefix.
At least one explicit public key survives the reserved-name and underscore
guards. The base append at 264[16,43) becomes a serialization attempt at
265[20,32). The proof stops at the attempt. It does not require an
exception, model conversion or successful serialization. Offsets are
zero-based UTF-8 bytes, with exclusive ends.

## Model and verification

1. The [evaluator](../../scripts/evaluate_logging_delivery.py) authenticates
   the parent receipt, original source joins and Meridian report. It
   inherits Constructor flow's candidate restrictions, including ancestor
   vetoes and decisions. Direct edits and existing picks are excluded.
   No draft classification or project key enters the producer or checker.
2. The [syntax index](../../scripts/logging_syntax.py) accepts a physical
   module, one explicit package facade or a literal setuptools mapping
   to a root initializer. It checks startup effects, class ownership,
   test setup, aliases, local shadowing and paired definition ranges.
   [Route extraction](../../scripts/logging_routes.py) recognizes bounded
   synchronous prefixes and emits ordered facts with source locations.
   Its grammar fragments are authored AST patterns. No target statement
   is evaluated. A mocked exception needs the exact patched symbol and
   entered object, a reachable failing operation and a matching handler.
3. The [producer](../../scripts/logging_delivery.py) resolves imports
   forward and tracks one configured logger, its aliases, handler, filters
   and formatter. A child must reuse the verified constructor with the
   parent's level and the merged literal context. It checks the enabled
   severity, record keys, delivery stage and terminal expression.
4. The [checker](../../scripts/logging_check.py) uses a separate Prism
   revision validator and fresh syntax trees. It shares the restricted
   syntax and event grammar, so errors in a shared rule remain a risk.
   It follows imports and aliases backwards, re-indexes source statements,
   checks binding sites, arguments, thresholds and registrations, and
   checks each use against preceding receiver definitions. It reconstructs
   the field set and terminal operation separately. A missing, additional,
   moved or contradictory witness changes the complete expected record.
5. Only unchanged tests with a verified witness in each revision are
   appended, in stable ID order. The scoring pass reads labels afterward.
   The parent order must be an exact prefix in every case and at each
   measured population and cutoff.

### Conditional execution contract

The projects’ actual runtime environments were not measured. The
analysis assumes a normally invoked isolated test,
valid Python, project imports as mapped, a fresh unmodified CPython 3.12
logging manager, stock record factory, global logging enabled, and no
prior handlers, filters, external plugins or concurrent mutation. The
supported logger has an explicit positive level. Source-visible competing
configuration, replacement, disabled logging, unresolved control flow
or missing evidence prevents a claim. An existing handler can bypass
a registration guard. An unverified handler filter never proves delivery.

* The cached logger path needs a working temporary directory and successful
  FileHandler construction. The optional environment flag referenced by
  the source is assumed unset. No file is opened or written by the model.
  For mock paths, assume standard synchronous patch, MagicMock and
  exception context behavior. Only the first failure is used.
* The scoped path assumes fresh thread-local stacks, successful context
  entry and the verified unittest setup patches. INFO takes normal context.
  A non-INFO message adds error context. Direct and child loggers merge
  instance context via their forwarding override. Collisions with standard
  record fields decline. No implicit version-dependent key such as
  `taskName` supplies a positive witness.

The framework model was checked against local CPython 3.12.0 sources.
In `Lib/logging/__init__.py`, relevant sites include 298–377 (record),
831–865 (filter), 988–1031 and 1148–1168 (handler and stream), 1497–1508
and 1570–1574 (initialization and exception), 1645–1700 (creation and
filtering), 1746–1810 (dispatch and levels). Context entry is in
`Lib/contextlib.py` 132–139. First mock effects are in
`Lib/unittest/mock.py` 1186–1210. The inspected file SHA-256 values
are recorded for reference. The evaluator does not load those files.

| File | SHA-256 |
| --- | --- |
| logging/__init__.py | `c246c90b76621840a71d59360039b713544d351fde5c9ac4994dbf42d304fe55` |
| contextlib.py | `0a22ae0b5a49f78d1a224326acf921440c14979e7927643142f83b8f4b458d97` |
| unittest/mock.py | `95ff8bcee28a785f84ab7df968cafe0bc630023e8b17d24b98a7ec1b9176a747` |

### Limits and unresolved cases

No arbitrary logging configuration, handler propagation to ancestors,
unbounded dispatch, asynchronous delivery, real network outcome, storage
effect or arbitrary formatter is supported. Limits per revision include
16 Python files, 100,000 source characters, 10,000 AST nodes, five path
components, eight import or alias statements, 16 literal record fields
per dictionary, 20 statements per configuration block, two levels of
nested configuration and 64 route events before terminal checks.
The evaluator caps work at 24 changes, 128 tests and 512 change-caller
pairs per case. At most 64 undecided callers enter each proof pass.

For eligible callers of modified, non-constructor methods, 104 symbol
occurrences stopped at the base source boundary and 36 at the case limit.
Two reached per-caller analysis. These counts concern targets with
undecided callers. They do not measure mistakes. Unchanged misses across the full
history are listed in [MISSES.md](MISSES.md). In the Meridian panel,
the remaining 20 include seven fixture-returned command runner cases,
five other method cases and eight other unresolved paths.

* The two real-socket waits depend on network behavior. A successful
  close control, interval rejection and an empty test supply no forced
  failure. See the [k3ut review](TRACE.md).
* In logging-py, message dictionary keys are separate from record extras.
  The seven uncertain cases comprise a dict, exception, formatted
  arguments and four plain messages. They lack supported explicit
  application fields or fall outside the accepted message prefix.
  The unrelated request-context test has no proven record delivery.

## Reproduction

From the worktree root with the existing CodeImpact development environment

```sh
make test-logging-delivery
make evaluate-logging-delivery
make verify-logging-delivery
```

The evaluation builds missing parent inputs via the previous Make targets.
The verification target checks seeds 11 and 73 in forward and reverse file
insertion order. Inspect one witness locally with

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

report = json.loads(Path("reports/logging-delivery-v1.json").read_bytes())
case = report["cases"]["meridian_351"]
caller = "tests/logger_test.py::LoggerTest.test_extra"
for side, proof in case["claims"][caller].items():
    print(side, proof["assumptions"], proof["fields"])
    for step in proof["steps"]:
        print(step["role"], step["path"], step["site"])
PY
```

The same case record contains retained IDs in order, additions with
their original classifications, unsupported paths and remaining misses.
The [receipt](receipt.json) pins the complete report. No production
selection, scoring, public schema or historical result changes.
