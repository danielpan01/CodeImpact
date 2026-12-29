# Constructor flow v1 · milestone 92

**Offline development replay.** The successor recovers nine draft affected
tests from an empty Light Cache queue. All four static controls stay out.
The other 559 supported changes have identical selections and ranks. One
project accounts for the entire gain. There is no new transfer or runtime
evidence and no production integration.

[Receipt](receipt.json) · [Remaining IDs](MISSES.md) · [Syntax contract](../../scripts/constructor_contract.py) · [Producer](../../scripts/constructor_flow.py) · [Checker](../../scripts/constructor_check.py) · [Evaluator](../../scripts/evaluate_constructor_flow.py) · [Regressions](../../tests/test_constructor_flow.py)

## Where resolution stopped

A cold replay of Meridian combined matched the five saved orders.
[Meridian's operation selector](../../scripts/meridian_reach.py#L44-L67)
discards dotted symbols before comparing statements. The containing class
is ineligible as a function. For every affected Light Cache caller the first
failure is therefore admission of `Cacher.__init__`. The recorded message
“No supported bilateral operation prefix” is generic. Import resolution
and constructor entry are further obligations even after admission.

Each of the five cases has one modified production method. The counts below
measure bilateral operation admission before looking for callers. The
[original path review](../meridian-v1/FRESH_MISSES.md) covers other prerequisites.

| Case | Changed definition | Admitted before → after | Unchanged misses before → after | Next required fact |
| --- | --- | ---: | ---: | --- |
| 026 | `dkjason/jason.py::DkJSONEncoder.default` | 0 → 0 | 1 → 1 | JSON library delivers a datetime to the encoder |
| 232 | `devlog/decorator.py::LogOnError._on_error` | 0 → 0 | 4 → 4 | Wrapper accepts the exception and invokes the policy |
| 300 | `__init__.py::ContextFilter.filter` | 0 → 0 | 5 → 5 | Mapped package, logging configuration and filter delivery |
| 346 | `src/simple_cache/cacher.py::Cacher.__init__` | 0 → 1 | 9 → 0 | Both revisions establish construction and the prefix below |
| 351 | `lifeomic_logging/logger.py::_JSONFormatter._getjsondata` | 0 → 0 | 5 → 5 | Logger construction or context manager, record delivery and field selection |

Across all 560 changes, 36 modified production symbols end in `.__init__`.
Seven hit the evaluator's case limits, 28 lack the supported paired edit
or syntax, and one is admitted. The other 464 modified dotted symbols are
outside this constructor rule. Counts here are symbol occurrences.

## The nine paths and four controls

[Sealed fpcorso/light-cache inputs](../meridian-v1/screen/meridian_346.json)
compare `597ba5ceea7640f0f26c284777e8301186da844f` with
`c7894aeb206fcbf3aa6530290ec2d30313fc3439`. The test module is identical.
Line ranges are inclusive, columns are zero-based UTF-8 offsets with
exclusive ends. In both revisions the binding path is

1. `tests/test_cacher.py` line 6 imports `Cacher` from `src.simple_cache`.
   The empty `src/__init__.py` makes `src` a literal package component.
2. `src/simple_cache/__init__.py` line 1 exports `Cacher` from `.cacher`.
3. `src/simple_cache/cacher.py` defines the ordinary class at 9–123 → 9–128
   and its constructor at 10–21 → 10–26. Each construction supplies
   `namespace` and `cache_directory` by keyword and omits both booleans.
   `persist_cache` defaults to `True` at 10[45,49). The write at 11 binds
   that value to this instance. Lines 12–15 initialize memory policy,
   namespace, directory and an empty cache without an intervening call.
4. Base reaches `self._ensure_cache_directory_exists()` at 16[8,45).
   Head evaluates `self.persist_cache` at 18[11,29). It is true in all
   nine paths, so the call at 19[12,49) targets the method at 96–103
   (base 91–98). Even a missing or empty directory leaves the boolean true.
   No claim is made about directory creation, later statements or failures.

| Recovered test ID | Definition | Construction on both sides | Directory |
| --- | --- | --- | --- |
| `tests/test_cacher.py::test_is_cache_directory_needed_with_valid_directory` | 9–11 | 10[13,65) | `'test_dir'` |
| `tests/test_cacher.py::test_is_cache_directory_needed_with_dot_directory` | 13–15 | 14[13,58) | `'.'` |
| `tests/test_cacher.py::test_is_cache_directory_needed_with_none_directory` | 17–19 | 18[13,59) | `None` |
| `tests/test_cacher.py::test_is_cache_directory_needed_with_empty_directory` | 21–23 | 22[13,57) | `''` |
| `tests/test_cacher.py::test_get_cache_path_with_directory` | 55–59 | 57[13,72) | `'cache_dir'` |
| `tests/test_cacher.py::test_get_cache_path_without_directory` | 61–64 | 63[13,65) | `None` |
| `tests/test_cacher.py::test_get_cache_path_with_dot_directory` | 66–69 | 68[13,64) | `'.'` |
| `tests/test_cacher.py::test_get_cache_path_with_empty_directory` | 71–74 | 73[13,63) | `''` |
| `tests/test_cacher.py::test_get_cache_path_with_nested_directory` | 76–81 | 79[13,72) | Symbolic join of `'path'`, `'to'`, `'cache'` at 78 |

The controls call `Cacher._is_expired` directly (104–123 → 109–128).
They never construct an instance. They were absent before and remain
absent. This is a lack of new construction evidence, with no exclusion
of any prior recommendation. The ten literal rows at lines 39–50 share
one stable test ID.

| Static control | Definition | Static call on both sides |
| --- | --- | --- |
| `tests/test_cacher.py::test_is_expired_with_no_expiration` | 25–27 | 27[11,35) |
| `tests/test_cacher.py::test_is_expired_with_future_expiration` | 29–32 | 32[11,35) |
| `tests/test_cacher.py::test_is_expired_with_past_expiration` | 34–37 | 37[11,35) |
| `tests/test_cacher.py::test_is_expired_with_invalid_items` | 51–53 | 53[11,43) |

## Proof boundary

The producer admits a single differing constructor statement. A zero-argument
call on the receiver becomes an identical call under a boolean field guard.
Signatures, preceding statements and tails must correspond. A false field
still reaches the changed head condition. The certificate records the
nested call site separately and sets `called` to false for that path.
The helper's internal behavior is outside the proof.

Within each authenticated revision, a single provider and unchanged test
module can use direct imports, one explicit package re-export and simple
module or local aliases. The test must be a parameterless, undecorated
function. Trace only the first named call after literal or alias statements
and bounded symbolic `os.path.join` assignments. Bind positional arguments,
keywords and literal defaults, then replay unique plain instance writes up
to the change. Reject dynamic bases, class hooks, competing imports, unknown
decorators, shadowed methods, earlier branches, deferred execution and
unresolved values. Assume valid runnable Python, isolated ordinary pytest
invocation, project-root imports, available standard dependencies and no
external hooks or runtime mutation. The proof does not predict collection
success or actions by other tests.

The checker locates the change backwards from the common tail, resolves
physical import destinations and follows aliases backwards. It binds
arguments by parameter index and scans preceding field writes in reverse,
rejecting collisions. The passes share a restricted syntax vocabulary and
certificate format. They use separate Prism runner checks. The verifier
compares the entire reconstructed record, including revision identity,
source spans, omissions and the branch outcome. Neither pass sees labels.

Limits include 16 Python files, 100,000 source characters and 10,000 AST
nodes per revision, six path components, 64 class statements, 12 parameters
including the receiver, eight module aliases, eight test prefix statements,
16 constructor prefix statements and 64 eligible callers per target.
The evaluator caps each case at 24 changes, 128 tests and a product of 512
modified dotted production symbols times eligible callers. Unsupported
proofs add nothing. Existing decisions, vetoes, direct edits and selected
tests are ineligible for new claims.

## Measurement

The [Case owner receipt](../case-owner-v1/receipt.json) verifies that its
retained orders equal Meridian combined. Keep those orders as exact prefixes
and append verified IDs in lexical order. Every count below uses existing
source judgments. Independent human review of the Meridian panel is pending.
Precision uses classified picks, recall uses all affected definitions in
the population. Filtering precedes budget cutting. Uncertain picks consume
budget. `horizon_082` remains outside both arms as previously unscorable.

| Uncapped population | TP | FP | FN | TN | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Light Cache, unchanged | 0 → 9 | 0 | 9 → 0 | 4 | undefined → 100% | 0 → 100% |
| Five projects, unchanged | 2 → 11 | 0 | 24 → 15 | 29 | 100% | 7.69 → 42.31% |
| Meridian 24, unchanged | 28 → 37 | 47 | 39 → 30 | 112 | 37.33 → 44.05% | 41.79 → 55.22% |
| Meridian 24, whole head | 45 → 54 | 47 | 39 → 30 | 112 | 48.91 → 53.47% | 53.57 → 64.29% |
| All 560, unchanged | 1,421 → 1,430 | 770 | 107 → 98 | 1,351 | 64.86 → 65.00% | 93.00 → 93.59% |
| All 560, whole head | 1,665 → 1,674 | 770 | 110 → 101 | 1,351 | 68.38 → 68.49% | 93.80 → 94.31% |

Across 560 cases the unchanged affected counts at 1, 3, 5, 10 and uncapped
move from 230/435/587/834/1,421 to 231/438/592/843/1,430.
The older 536 cases are unchanged. All 2,849 whole-head picks survive
including 414 uncertain selections (413 unchanged). Zero withdrawals,
displacements or new false positives at any measured cutoff.
The [remaining IDs](MISSES.md) include 30 of the original 39 panel misses.

## Reproduction

Run from the project root with the existing development environment.

```sh
make verify-case-owner
make test-constructor-flow
make evaluate-constructor-flow
make verify-constructor-flow
```

The evaluator reads the pinned Meridian report, creating it on demand
through the existing Make dependency. Inspect `reports/constructor-flow-v1.json`
under `cases.meridian_346.claims` for both witnesses per test, or
`totals` for all fixed budgets and both populations. Verification checks
the [receipt](receipt.json) across seeds 11 and 73 with forward and reversed
file insertion. The historical resource and release decisions still stand.
