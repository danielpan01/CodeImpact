# Ordered equality on ULID's provider exports

**The production-only reader moves from rank 153 to 5.** At ten slots
this raises draft recall from 5/8 to 6/8. The upstream change also edits
the assertion itself. Its existing direct recommendation stays at rank 15.
Neither projection gains or loses a recommendation without a budget.

[Exact picks, ranks and misses](BUDGETS.md) · [Successor receipt](successor.json) ·
[Historical tie audit](../data-read-ties-v1/README.md) ·
[Original labels](../real-bound-alias-v1/labels.json)

## What the source establishes

The [frozen ULID pair](../real-bound-alias-v1/case.json) compares
`b85fda2a71100e1729a6a77c0e937885602ca2f7` with
`c111067b72b38d105f4cda991d29d65a77ce0d03`. The production-only
projection applies the eight production edits to base files and retains
the original tests. This is an existing development case. All labels
remain source drafts pending independent review. The comparison values
below are static results conditional on reaching the assertion. No
upstream code or tests were run.

1. In both test snapshots `tests/test_providers_package.py:7` binds
   `providers` through `from ulid import providers`. The import at 8
   binds `default` and `monotonic` separately. Lines 19–23 define a plain
   test with a docstring and one assertion. There is no parameter,
   decorator or local binding of the package.
2. In both production snapshots `ulid/__init__.py:10` loads the API
   modules. The API initializer at line 7 imports `default`, whose
   relative import at `ulid/api/default.py:7` loads the providers package.
   The root list at `ulid/__init__.py:33` belongs to the default API.
   The assertion reads the child package's distinct list.
3. `ulid/providers/__init__.py:8–12` in base and 8–13 in head import
   the submodules, bind `Provider` and instantiate the providers before
   the final list assignment. The monotonic initializer at
   `monotonic.py:17–21` stores a reference, lock and initial values.
   The new `microsecond.py:18–19` stores the default provider. Neither
   receives the export list. The [existing package audit](../export-list-v1/README.md)
   also covers peer tests, fixtures and transitive initialization.
4. The guard and type test at lines 15–16 and the equality test at 23
   use the same unique import statement in each snapshot. The resolver
   reuses the verified static binding. It assumes no order between the
   two tests. The default and monotonic checks at 30 and 37 read
   provider instances. The API test at `tests/test_api_package.py:69`
   observes a different export list.

Let **A** be `['Provider', 'DEFAULT', 'MONOTONIC']` and **B** be
`['Provider', 'DEFAULT', 'MICROSECOND', 'MONOTONIC']`.

| Input | List declaration | Expected literal at 23 | Ordered equality |
| --- | --- | --- | --- |
| Base of either pair | Line 14, A | A | True |
| Production-only head | Line 15, B | A | False |
| Full upstream head | Line 15, B | B | True |

The [resolver](../../src/codeimpact/export_equality.py) preserves order
and multiplicity. Reordering the same names can change equality.
Even an assertion with the same answer on both sides can read changed
data. The proof requires exact literal lists of strings. It declines
dynamic operands, shadowed imports, unknown initialization and mutations.

## Graph and ranking

Both projections gain exactly one `module` edge from
`tests/test_providers_package.py::test_package_exposes_expected_interface`
at 23 to `ulid/providers/__init__.py::<module>` at 1–14 → 1–15.
The stable edge ID is
`057ea9f9bb8c835afcc4243f0a4fb50695cb6d34f4b647e5831e3b076731f983`.
The full pair retains all 681 prior edges and the isolated pair retains
all 650. All existing IDs, warnings, graph directions and independent
witnesses remain intact.

On the production-only input this one-hop read replaces the chosen
two-hop path through the test module to `ulid/__init__.py::<module>`.
The conservative score rises from 40 to 50 under the same formula.
Four resolved `Api.new` calls still lead at score 84. The equality test
sorts before the other provider-list reader at score 50 by stable ID.
The old ranks 5–152 shift down by one. All other scores stay fixed.

- At K = 1 and 3 the picks and misses are unchanged.
- At K = 5 the equality reader displaces the affected
  `tests/test_providers_package.py::test_package_has_dunder_all`.
  Recall stays 5/8.
- At K = 10 both readers fit. The displaced test is the uncertain
  `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp`.
  The remaining uncertain pick is `tests/benchmarks/test_creation.py::test_ulid_new`.
  Two UUID benchmarks and the API method inventory are still draft
  false positives. The two missed affected tests now rank 13 and 14.
  They invoke `mock_api.new()` at `tests/test_api_api.py:71,62` respectively.

The full upstream recommendation stays at score 90 with a single-node
path and zero edges. All 19 direct edits remain ahead of the resolved
calls. The equality reader is outside the 192-definition common
unchanged population because its source changed upstream. Neither
that population nor the full upstream ranking has any displacement.

Each cell below gives classified precision and draft recall in that order.
Uncertain tests spend slots and are excluded from classified precision.
All slots fill. A single value pair applies to both engines.

| Ranking | K = 1 | K = 3 | K = 5 | K = 10 |
| --- | --- | --- | --- | --- |
| Production only, prior | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 5/8 · 5/8 |
| Production only, successor | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 6/9 · 6/8 |
| Full upstream head | 1/1 · 1/18 | 2/3 · 2/18 | 4/5 · 4/18 | 8/10 · 8/18 |
| Common unchanged, either pair | 1/1 · 1/5 | 3/3 · 3/5 | 5/5 · 5/5 | 5/8 · 5/5 |

Without a cap both engines select every eligible test. All views have
zero false negatives and true negatives.

| Ranking | Selected | TP | FP | Uncertain |
| --- | ---: | ---: | ---: | ---: |
| Production only | 199 | 8 | 188 | 3 |
| Full upstream head | 211 | 18 | 190 | 3 |
| Common unchanged | 192 | 5 | 184 | 3 |

## Offline replay

Run `make evaluate-export-equality` after project setup. Reverse the input
order with `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_export_equality --reverse`.
The gate checks the [engine transition](../../benchmarks/export-equality-v1-preservation.json),
the frozen inputs, the prior audit's stable report hashes, every typed
recommendation path, both added edge sites and the exact ranking tables.
It writes `reports/export-equality-v1.json` only after the pinned
successor matches. The earlier loop and data-read audit gates use the
byte-identical archived analyzer entry from `97c8c8b`.
