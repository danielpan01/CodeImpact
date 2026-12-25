# When can a neighbor ignore a new pytest row?

The [offline companion check](../../scripts/scope_companion.py) considers
an unchanged top-level test with a one-hop conservative path to its own
changed module. A literal parameter table on another test can change
which instances pytest collects for that sibling. Whether the unchanged
test also calls an edited function is a separate question. Both checks
must succeed in the relevant source revisions. Neither the graph nor
the original recommendations are edited in place.

## An example from development

In [Backoff's give-up change](../returned-wrappers-v1/backoff_giveup.json),
`tests/test_backoff_async.py:237–267 → 237–272` gains two boolean rows
on the existing exception test. The original asyncio marker stays in
place. The row parameter supplies the only argument, with no fixture or
indirect lookup. The sync module has a parallel edit beginning at line
263. The main production edits are separate from both registrations.

| Production definition | Base lines | Head lines |
| --- | ---: | ---: |
| `backoff/_decorator.py::on_exception` | 123–218 | 123–222 |
| `backoff/_sync.py::retry_exception` | 81–133 | 81–135 |
| `backoff/_async.py::retry_exception` | 116–186 | 116–188 |

The unchanged async `test_on_predicate` at 15–28 requests the ordinary
function-scoped monkeypatch fixture and replaces the standard async
sleep in its test body. Its decorator reads the predicate export.
Following the export and both possible factory branches reaches the
unchanged predicate handlers. No branch reads the exception factories.
The graph also contains 16 reachable edge IDs in each revision,
including the package imports. Their changed endpoints are covered
by the checked declaration and registration differences. The
neighboring exception tests can read an edited factory, so their
module fallbacks stay selected even where that read is absent from
the chosen graph path.

On this development pair, the integrated review retained all 32
draft-affected selections and removed 13 of the 18 draft-unaffected
ones. Of the five remaining negatives, two tests construct local
classes, two patch another target and one requests an event-loop
fixture. The source labels were used to count outcomes after the
decisions. This case informed development. The [other historical
examples](DEVELOPMENT.md) include rtry, which changes test package
imports and production class declarations, and Toolops, whose file
inventory changes. Neither admits this proof.

## What the check requires

1. **Account for the entire edit.** Both snapshots have the same file
   set, no deleted definitions and matching report source captures.
   Compare the top-level statements in order, including explicit
   imports, exports and assignments. Only changes to ordinary functions
   and test definitions, including appended tests, can qualify. Require
   a changed sibling with direct literal parametrization in at least
   one revision. A production function may gain keyword-only slots
   with absent or literal defaults and absent or plain scalar annotations.
   Existing parameters, defaults and return annotations stay fixed.
2. **Check collection and eager setup in both trees.** Reuse the
   analyzer's module names, import decoding, partial binding audit,
   fixture-import check and direct pytest row validation. Require
   unambiguous bindings, no captured conftest, no hooks or fixture
   registrations, and no top-level class execution. Check defaults,
   decorators and annotations even in otherwise unchanged modules.
   Enforce restricted constant, typing, logger and import forms. An
   untouched generator table can only combine a bounded Cartesian
   product of log levels with directly bound functions. It cannot
   justify an edited parameter table.
3. **Check possible execution independently.** Start at the unchanged
   definition. Follow all matching top-level function names for every
   name and attribute read, including arguments, both branches and
   nested functions. A shared spelling follows all matches to avoid
   guessing which object was called. Reject unresolved names, module
   escapes, unsupported external operations, reflective access,
   runtime imports and local classes on the route. Follow explicit
   same-name package re-exports to ordinary declarations. A load of
   any changed definition, even through an alias assignment inside
   a function, blocks removal. The resulting names and inclusive
   source ranges are an overestimate of possible references.
4. **Check competing graph paths.** Follow all outgoing edges, closing
   cycles with a visited set. Require the sole bilateral initialization
   evidence on the selected module edge at the test's exact range.
   One-sided evidence, fixture edges, independent data reads or another
   changed endpoint keep the recommendation. Only the focal test module
   and the separately reviewed production modules can be covered. The
   [shared engine](../../scripts/scope_engine.py) independently traverses
   each revision and can veto any proposed exclusion.

The ledger exposes `before` and `after` test, registration, production
definition and possible reference ranges as `[path, first, last]`. An
empty registration list on the base side can indicate a new test.
`competing` records graph edge IDs considered by the slice.
`covered_modules` lists the checked module paths for a proposed removal.
Use the final action and reason after the shared veto. A retained
recommendation can have a partial trace ending at the first blocker.

## Assumptions and limits

This is a source comparison under ordinary successful imports, standard
Python and pytest bindings, standard asyncio test delivery and isolated
test execution. It assumes a complete Python capture. It cannot observe
installed plugins, out-of-tree hooks, import instrumentation or state
leaked between test executions. The supported logging setup uses
an unchanged named logger, null handler and standard log levels.
The selected test can request only the ordinary monkeypatch fixture.
The supported replacements apply to standard synchronous or async
sleep. Unknown external drivers and arbitrary collection logic stay
outside the proof.

The slice stops above 20 files, 95,000 source characters or 14,000 AST
nodes per revision, 64 eligible callers, 512 report edges or 96 reached
definitions per traversal. The shared engine applies its own limits.
Failure or an incomplete check retains the original recommendation.
The rule uses no source hashes, project names, test IDs or label values.

Run the [focused controls](../../tests/test_scope_companion.py) with
`.venv/bin/pytest tests/test_scope_companion.py --no-cov`. They contrast
literal and computed rows, unchanged and active setup, ordinary and
shadowed imports, disjoint and shared production calls, direct and
indirect reads, and valid and stale bilateral evidence.
