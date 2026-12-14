# ULID provider export-list dependency

**The reader moves from 151st to fifth among unchanged tests.** Both the
full change and the production-only projection now cover all five affected
drafts in their first five unchanged picks. The four existing calls to
`Api.new` remain first through fourth. This is a ranking change on ULID
regression data. The [source labels](../real-bound-alias-v1/labels.json)
remain drafts pending independent review. A type check can read edited
data while its assertion still succeeds.

[Exact picks and misses](BUDGETS.md) · [Successor receipt](successor.json) ·
[Prior results](../module-fixture-v1/README.md) · [Engine transition](../../benchmarks/export-list-v1-preservation.json)

## Source trace

The [captured change](../real-bound-alias-v1/case.json) compares
`b85fda2a71100e1729a6a77c0e937885602ca2f7` and
`c111067b72b38d105f4cda991d29d65a77ce0d03`. The isolated projection
uses base tests and all eight production changes. Source was read as data.

1. In [base](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/test_providers_package.py#L7-L16)
   and [head](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_providers_package.py#L7-L16),
   line 7 imports `providers` from `ulid`. Line 8 imports two child
   modules under distinct names. The top-level test has no arguments,
   marks, decorators or local assignments. The check at 15 establishes
   the attribute's presence. The expression at 16 loads
   `providers.__all__` as the first argument of builtin `isinstance`.
   This observes the type of the list and makes no assertion about membership.
2. The root initializer at 10 loads the API modules. The API child
   initializer at 7 loads `default`, whose relative import at 7 loads
   the providers package. At root line 33 the root's own `__all__` comes
   from the API default module. It is a different list. Neither the
   parent nor the API modules replace the child package binding.
3. [Base provider initialization](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/providers/__init__.py#L8-L14)
   imports the provider modules, binds the base class, constructs
   `DEFAULT` and wraps it in `MONOTONIC`. The final list at 14 contains
   `Provider`, `DEFAULT` and `MONOTONIC`.
   [Head initialization](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/__init__.py#L8-L15)
   also imports `microsecond`, constructs `MICROSECOND` at 12 and
   inserts its name before `MONOTONIC` at 15. The new provider stores its
   reference to the default at `ulid/providers/microsecond.py:18–19`.
   The monotonic provider still initializes its reference, lock and two
   constants at `ulid/providers/monotonic.py:17–21`. The list is created
   after those constructors. The captured setup and peer code leave it intact.
4. The API package check at `tests/test_api_package.py:64–69` receives
   API modules from a fixture. Their lists refer to `api.ALL`. The
   provider checks at 30 and 37 inspect `DEFAULT` and `MONOTONIC`
   instances. All three bypasses keep their score-40 paths. The adjacent
   list equality at 23 remains a direct test edit in the full pair. With
   base tests it keeps its longer fallback because equality is outside
   the guarded type-check rule.

## Evidence and budgets

The former score-40 witness ran from the reader through its test module
to `ulid/__init__.py::<module>`. Those edges remain. The chosen path is
now a single `module` edge to `ulid/providers/__init__.py::<module>`.
Each revision locates the read at 16, cites its own declaration line and
retains the full module target range. The existing conservative score is
50 − 10 for one hop + 10 capped fan-in = 50. No call was inferred.
The full graph retains all 680 prior edges and the isolated graph retains
all 649. Each gains just that edge. Every other chosen witness, score and
diagnostic stays intact.

| Population | Reader rank | K | Classified precision before → after | Recall before → after | Uncertain before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unchanged on both | 151 → 5 | 1 | 1/1 → 1/1 | 1/5 → 1/5 | 0 → 0 |
| | | 3 | 3/3 → 3/3 | 3/5 → 3/5 | 0 → 0 |
| | | 5 | 4/4 → 5/5 | 4/5 → 5/5 | 1 → 0 |
| | | 10 | 4/7 → 5/8 | 4/5 → 5/5 | 3 → 2 |
| Full head | 170 → 24 | 1 | 1/1 → 1/1 | 1/18 → 1/18 | 0 → 0 |
| | | 3 | 2/3 → 2/3 | 2/18 → 2/18 | 0 → 0 |
| | | 5 | 4/5 → 4/5 | 4/18 → 4/18 | 0 → 0 |
| | | 10 | 8/10 → 8/10 | 8/18 → 8/18 | 0 → 0 |
| All base tests, production only | 154 → 5 | 1 | 1/1 → 1/1 | 1/8 → 1/8 | 0 → 0 |
| | | 3 | 3/3 → 3/3 | 3/8 → 3/8 | 0 → 0 |
| | | 5 | 4/4 → 5/5 | 4/8 → 5/8 | 1 → 0 |
| | | 10 | 4/7 → 5/8 | 4/8 → 5/8 | 3 → 2 |

Uncertain picks use capacity and are excluded from precision. All
definitions have drafts. In the unchanged and complete production-only
rankings the reader displaces `tests/benchmarks/test_creation.py::test_ulid_new`
at K=5 and `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness`
at K=10. Both displaced picks are uncertain. The external benchmark
callback remains sixth. The other mock-dependent test,
`test_api_from_randomness_calls_provider_timestamp`, is tenth. Whether
the mock spec observes the changed provider is unresolved. Two UUID
benchmarks and an API method inventory check are still unnecessary at ten
slots. No affected draft is displaced. On the full head, 19 direct edits
lead and no pick changes at the four budgets.

Without a cap every definition remains selected. The counts below are
identical before and after.

| Population | Selected | TP | FP | FN | TN | Uncertain selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged | 192 | 5 | 184 | 0 | 0 | 3 |
| Full head | 211 | 18 | 190 | 0 | 0 | 3 |
| Production only | 199 | 8 | 188 | 0 | 0 | 3 |

## Offline replay

`make evaluate-module-fixture` uses the byte-identical archived entry
point. `make evaluate-export-list` verifies that predecessor, both
input projections, the engine hashes, every typed path, the exact graph
delta and all budget rows before writing `reports/export-list-v1.json`.
Use `.venv/bin/python -m scripts.evaluate_export_list --reverse` for
reversed file order. The [architecture](../../docs/ARCHITECTURE.md#guarded-export-list-reads)
describes the bounded proof and its assumptions.
