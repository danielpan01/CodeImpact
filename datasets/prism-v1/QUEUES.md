# Four empty Horizon queues

These are development changes. The reference is Horizon combined, unchanged
tests, uncapped. The table uses the frozen [draft judgments](../horizon-v1/FRESH_ERRORS.md).
Prism's new rows are **conditional** on the named environments. The ordinary
source-only projection makes no additions on these four changes. No interpreter,
external service, project code or project test was run to establish any of these
paths.

| Snapshot pair | Unchanged definitions | Affected | Conditional additions | Affected still missed | Unaffected picked | Uncertain omitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [pandance](../horizon-v1/screen/horizon_005.json) | 13 | 11 | 5 | 6 | 0 | 1 |
| [dmr.py](../horizon-v1/screen/horizon_007.json) | 9 | 8 | 8 | 0 | 0 | 0 |
| [rustimport](../horizon-v1/screen/horizon_034.json) | 18 | 4 | 4 | 0 | 0 | 8 |
| [pytest-bisect-tests](../horizon-v1/screen/horizon_297.json) | 11 | 2 | 2 | 0 | 0 | 0 |
| Total | 51 | 25 | 19 | 6 | 0 | 9 |

The first two projects exercise explicit forwarding through package exports.
The last two exercise conditional local process delivery and parser
construction. Each narrower external contract has one positive real project
here. These examples establish development coverage only. They cannot
demonstrate prospective transfer of a particular library model.

## What the certificate means

[Prefix inference](../../scripts/prism_reach.py) starts at a plain test body.
It resolves the entire import request before looking up attributes on a module.
Later publication of a child can therefore invalidate an earlier provider.
Each revision has its own namespace timeline, scope inventory and live call
stack. Values describe arguments and shapes. The bound class is a value,
ordinary methods need an actual receiver, and a stored function must be
called. The trace stops **at entry** to the first changed statement following
an unchanged prefix. A return, raise, unresolved expression, ambiguous
descriptor, unsupported fixture, deferred invocation, resource limit or
one-sided failure provides no new evidence. There is no conclusion about
branch outcomes downstream, memory consumed, returned content or runtime
test results.

[The checker](../../scripts/prism_reach_check.py) independently reconstructs
module namespaces from the test entry, builds its own syntax and variable
frames, consumes each event against source order, checks argument slots,
receiver identity and external primitives, and validates the two terminal
boundaries. It requires identical preceding executable statements in the
target. An eager assignment, decorator or default expression can veto an
otherwise plausible path. Zipped values retain their iterator identity and a
NumPy range retains array identity until a supported consumer materializes
values.

The two [process producers](../../scripts/prism_process.py) construct finite
argument vectors from inert text. Their [separate verifier](../../scripts/prism_process_check.py)
works backwards from a changed registration or collector, reconstructs the
entry point and parser, and checks each event back to the requesting test.
Each uses its own runner verifier. The reader never resolves a live path or
probes the installed environment.

The shared limits are 32 Python files, 150,000 source characters and
30,000 syntax nodes per revision. Prefix search considers at most 64 pending
tests, 24 change records and 512 test/change combinations. A trace allows 32
events, 12 calls, nine stack frames and 400 bounded statement/expression visits.
Direct process matching uses at most 10,000 nodes per participating module
and a maximum of 16 argument tokens for an installed command. Each failure
declines a positive claim. No absence of a claim licenses a withdrawal.

## pandance · df9cd199 → d7d41dfc

The missing edge was from the alias in `test/test_ops.py` line 11 through
`pandance/__init__.py` line 3 and the literal export list in
`pandance/pandance.py` lines 15–16. A module connection by itself did not
justify entry to the estimate. These five tests now carry an explicit path.
The test sites are unchanged on both sides.

| ID in test/test_ops.py | First call | Materialized columns |
| --- | ---: | --- |
| test_fuzzy_join_simple | 37–38 | time_obs |
| test_ineq_join | 262–266 | price |
| test_theta_join_numeric | 207–208 | key |
| test_theta_join_relation | 245–247 | price |
| test_theta_join_strings | 422–425 | keyword, phrase |

The omitted relation defaults to None. Each supplied condition is a lambda.
Both rejection checks at 473–481 in `theta_join` fall through. Line 483
binds either one shared column name or the two explicit names through
`_validate_input_col_names` at 820–828 → 828–836. Line 485 forwards to
`_cartesian_join_with_mem_check`. Both projected columns exist at 519 → 521.
The estimate reads two memory vectors and computes column cost before entering
the former index-cost assignment at 816 or the new index guard at 816–823.
The empty-result check at head 503 happens later. No evidence depends on
joining successfully.

* `pandas-columns-v1` assumes ordinary compatible Pandas behavior for rectangular
  literal records with explicit unique columns, optional length-matched index,
  supported sorting and resetting, column selection, shape and memory usage
  including the index. Both memory vectors must have an element at offset one.
* `numpy-range-v1` additionally assumes NumPy integer ranges for
  `test_ineq_join`. Two short lists are built from zip and sorted. The
  argument direction and sizes are independent of directory or hash order.

The six remaining draft misses in the same test file have distinct blockers.

| ID | First unresolved prerequisite |
| --- | --- |
| test_fuzzy_join_datetime | Datetime conversion at 52–63 and a completed separate fuzzy join at 73 before the reference call at 79 |
| test_fuzzy_join_range_overlap | Generated dates, assumption at 98 and successful fuzzy join at 110 before 116 |
| test_ineq_join_edges | The disjoint shortcut at 713–725 → 715–727 needs the interval and branch proof. Both frames have three rows. The draft disagreement remains recorded. |
| test_ineq_join_overlap | Generated inputs and an earlier inequality result at 404 before 405 |
| test_ineq_join_temporal | Generated normal samples and conversion to timestamps at 317–330 before 332 |
| test_theta_join_circle | Generated angle array and trigonometric transforms at 429–437 before 439 |

`test_fuzzy_join_safe` remains uncertain and omitted. It also needs a passing
assertion at 155. `test_fuzzy_join_type_combos` exercises early input rejection
only. The directly edited `test_mem_usage` retains its whole-head recommendation.

## dmr.py · 4801ecba → e3dedea9

Horizon linked the comparison helper but lost the exported classmethod.
`dmr/__init__.py` line 7 binds the actual class. In `dmr/dmr.py` the
validation method at 14–29 tests the uppercased ASCII input against a finite
anchored range of letters and digits. The checker validates the grammar with
string operations. No target-supplied regex is compiled. Even the literal
seven letters pass the length guard. Both revisions use the same calling sites.

| ID | Call | Input and route |
| --- | ---: | --- |
| tests/test_dmr_methods.py::test_invalid_license_plate | 15 | GGGGGGG, sync |
| tests/test_dmr_methods.py::test_invalid_license_plate_async | 19–20 | GGGGGGG, driven async |
| tests/test_dmr_object.py::test_dmr_object_normal_car | 5 | cw87553, sync |
| tests/test_dmr_object.py::test_dmr_object_electric_car | 10 | ap43115, sync |
| tests/test_dmr_object.py::test_dmr_object_plugin_hybrid_car | 15 | dd24506, sync |
| tests/test_dmr_object.py::test_dmr_object_hydrogen_car | 20 | cy41511, driven async |
| tests/test_dmr_object.py::test_dmr_object_van | 25 | ap22698, driven async |
| tests/test_dmr_object.py::test_dmr_object_motorcycle | 30 | ca20548, driven async |

The six object calls first bind the boolean in `tests/helper_methods.py` 7–12.
The class dispatch at 46–49 or 70–74 resolves the actual wildcard provider
from `dmr/utils/__init__.py` 1–2. The synchronous route enters
`dmr/utils/scraper.py` 20–22 then 9. The asynchronous route enters
`dmr/utils/async_scraper.py` 22–24 then 10. Both construct a header argument
**before** requesting a network result. The helper at
`dmr/utils/user_agent.py` 61–62 selects from 55 literal strings. No specific
string is asserted. The default argument is None when the statement at
`dmr/utils/headers.py` 8–12 → 9–10 starts. The validator-only test at
`tests/test_dmr_methods.py` 5–11 never invokes a scraper.

* `http-session-v1` assumes ordinary successful construction and context
  entry for requests.Session or aiohttp.ClientSession and availability of
  the bound get method. The project declares requests 2.31.0 and aiohttp 3.8.5.
* `async-loop-v1` requires explicit creation of a new event loop,
  run_until_complete on the coroutine, and explicit awaits along its path.
  Ordinary loop startup and scheduling are assumptions.

## rustimport · 2066158a → d7bb8430

The earlier graph had no edge from a command to a script. Four
`tests/test_cli.py::CLITestCase` methods now establish an explicit first launch.
`test_singlefile` at 25, `test_crate` at 42 and `test_debug_and_release_builds`
at 123 all enter the temporary directory before calling the static helper.
`test_build_all` at 93 additionally needs the first entry of the nonempty
literal list at 83–87, a split at 91 and directory setup at 92. Every first
command uses the new subcommand. There is no dependency on a subsequent build.

Lines 17–18 identify the current interpreter and a script relative to the
test source. Lines 143–149 forward the arguments without a shell.
`rustimport/__main__.py` 196–197 forwards the vector under the script guard.
The parser at 87–96 registers distinct options and the subparser group.
The changed help text at 98–101 is reached **before** parsing the command.

`python-script-v1` assumes a normal unittest entry, absolute source location,
working temporary directory, successful interpreter launch, compatible
imports and ordinary argparse construction. It says nothing about installed
native compilers, subprocess exit codes or build results. The six IPython
tests in `tests/test_ipython_magic.py` use other entry points. The eight
`tests/test_examples.py::TestExamples` methods at 31–77 remain omitted and
uncertain because full initialization of the copied native examples is unknown.

## pytest-bisect-tests · 4a0170d6 → d79e95df

The missing dependency began at a fixture returning a request parameter.
`tests/integration_test.py::test_should_detect_faulty_test` at 74–82 and
`tests/integration_test.py::test_should_work_with_items_modifying_plugins`
at 85–93 both invoke the returned function. Lines 67–71 supply the first
declared provider. Its literal and conditional argument vector at 13–26
selects the entry in `pyproject.toml` 26–27. The second parameter runs a
different program and provides no witness here. One supported parameter is
sufficient for the definition-level claim.

`pytest_bisect_tests/cli.py` 9–30 declares and parses the option vector.
The second test forwards a single string containing spaces after the
collection option. Lines 32–38 construct the imported runner and invoke the
collector while evaluating the consumer's first keyword argument. In
`pytest_bisect_tests/pytest_runner.py`, lines 9–17 assign options, 24–27
establish a pipe and the changed statement at 28–40 begins. The collector
need not return any tests. The six input examples in `integration_data/`
and the three direct algorithm tests in `tests/bisect_test.py` do not launch
that authenticated entry point.

* `pytest-param-v1` assumes ordinary pytest selection and delivery of the
  first literal parameter without additional plugin interference.
* `project-script-v1` assumes an installation matching the verified
  project.scripts mapping, executable resolution to that installation,
  working directory availability, successful imports and a compatible
  argparse implementation. A command string alone is insufficient.
* `posix-pipe-v1` assumes POSIX descriptor creation and successful
  set_inheritable. No capture of a real descriptor is needed.

## Reproduce locally

```sh
.venv/bin/python -m pytest tests/test_prism_reach*.py -o addopts= -q
make evaluate-prism
```

The [process probes](../../tests/test_prism_reach_process.py) separate
full runner validation from mutations of individual source prerequisites.
The [call probes](../../tests/test_prism_reach.py) also cover renamed authored
examples, private names, argument rejection, competing imports, eager
mutations and one-sided edits. All judgments remain draft.
