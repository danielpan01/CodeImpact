# Retry policy calls after a failed async attempt

**Keep the proof offline.** On python-aioretry, the unchanged top
five now contain five affected tests instead of four. The source
search yielded no eligible fresh change. Transfer against shipped
CodeImpact and the async-dispatch candidate remains unmeasured.

[Revision trace](TRACE.md) · [Exact picks and misses](PICKS.md) ·
[Draft precision and recall](BUDGETS.md) · [First result](first-result.json) ·
[Search protocol](PROTOCOL.md) · [Exclusion ledger](search.json)

## Results

The starting commit was `23006c4c58a024ad25c020b1a51ae0ec10db0e40`.
The [261-case predecessor](../async-dispatch-v1/first-result.json)
reproduced byte for byte before editing. The new receipt retains all
261 and adds [20 authored cases](labels.json) with a relocated copy
of the pinned MIT provider. The original [source](../async-dispatch-v1/aioretry_policy.json),
[license](../async-dispatch-v1/aioretry.LICENSE), labels, review
status and provenance remain in place. All labels are drafts.

| python-aioretry | K=1 | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- |
| Whole head, all three engines | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 8/10 · 8/8 |
| Unchanged, shipped and previous | 1/1 · 1/7 | 3/3 · 3/7 | 4/5 · 4/7 | 7/10 · 7/7 |
| Unchanged, candidate | 1/1 · 1/7 | 3/3 · 3/7 | 5/5 · 5/7 | 7/10 · 7/7 |

Cells show classified precision · draft recall. Unchanged K=5
misses fall from three to two. `test_recursive` and
`test_retry_policy_on_exceptions` remain outside that budget.
`test_abandon` keeps its rank with stronger evidence.
`test_retry_policy_raises` moves from 9 to 3 overall and from 8 to
2 among unchanged tests. That brings it into the five picks.
`test_error_normal_before_retry` shifts from fourth to fifth and
`test_error_usage` drops to sixth. All twelve selections survive,
including four draft false positives.

Compared with async dispatch, only the two real and five synthetic
witnesses change. Uncapped membership is identical. Compared with
shipped, there are 66 replacements, one inherited addition and
twelve inherited removals. Across overlapping whole-head case/test
pairs, shipped selects 265 affected and 313 uncertain. Both offline
engines select 266 affected and 313 uncertain. There are no lost
affected or uncertain selections or per-case drops in affected
counts at any fixed budget in either pool. Riprova, both Backoff
changes, Cachetools and Humanize retain their previous reports.

## Bounded proof

The [experiment](../../scripts/retry_policy.py) runs the previous
engine once. It considers only bilateral conservative paths from
unchanged top-level tests. It requires one changed `retry.py::perform`,
identical file sets, no removed symbols, at most 32 files and 150,000
characters per side, and at most 64 candidate tests. It uses the
predecessor's explicit Python 3.10 scenario.

The [provider check](../../scripts/policy_library.py) verifies the
package export, imports, evaluated type expressions, first failure
state, factory, wrapper, lookup and one of two supported result
protocols. The [caller check](../../scripts/policy_calls.py) requires
a unique local or module binding, one driven decorated async function,
and a recognized first outcome. It handles literal pairs, a first
failure counter, simple coroutine returns, a one-yield custom awaitable,
a direct raise and argument binding failure. Uncertain calls, rebinding,
opaque return values, unsupported class shapes and missing evidence
on either side keep the earlier recommendation. Setup hooks, other
library layouts, arbitrary exception predicates, cancellation and
execution after unpacking are outside the proof.

Both revisions must establish the same caller, binding kind, result
category and wrapper path. They must use different result protocols.
The two operations at the original single assignment may have the
same source span. The report separates invocation, inspection,
await and unpack, records failure before a result exists and
distinguishes attempted unpack from a returned pair. Bypasses keep
their fallbacks. The validator rebuilds each index outside the
timing loop and cross-checks operation expressions and locations.
Production code, public schemas, IDs and scoring are unchanged.

## Fresh search

The [implementation freeze](freeze.json) preceded source review.
The [validation freeze](validation-freeze.json) pins the search,
inputs, draft labels and first cost measurements. GitHub's Git
data supplied 158 first-parent revision records across 16 previously
unused repositories. The source-only screen verified 508 distinct
tree objects, including 155 root trees, and 275 distinct Python
blobs. Three single-commit projects had no pairs. All 142 pairs
were distinct. No upstream checkout, import, installation or execution
was used.

| Screen result | Pairs |
| --- | ---: |
| No shared changed non-test source | 95 |
| Outside source bounds | 25 |
| No matching executable async edit | 12 |
| Test count outside bounds | 5 |
| Reviewed leads | 5 |

All five leads were excluded. The [ledger](search.json) includes
tips, revision and tree IDs, every decision and each review rationale.

* [orbit-resilience](https://github.com/pranavmanglik/orbit-resilience/commit/7b3f48df7d5ab6b411ffb36bba9cc2a57e8c2ce1)
  changes delay jitter and admission behavior. The retry predicate
  at 194 → 215 and classifier call at 285 → 306 stay the same.
* [reattempt](https://github.com/sylvainmouquet/reattempt/commit/5a01e1ddd49ae16a8b2c256a27a21d967b320e2d)
  extracts logging and wait calculation. The exception path has no
  changed policy dispatch.
* pytryagain changes the predicate at
  [a04eb74](https://github.com/eugeneliukindev/pytryagain/commit/a04eb74c2038e7565469b69791d090c41361cb79),
  reverses it at [aaaa305](https://github.com/eugeneliukindev/pytryagain/commit/aaaa30548a789ed3bdaef659496c54fba4087c95)
  and changes it again at [9518395](https://github.com/eugeneliukindev/pytryagain/commit/95183951ccda32635eb3febf64c7ee9de93af781).
  The wrapper delegates at 224 ↔ 189 and the helper consults a
  predicate at 19 ↔ 42. The same five unchanged tests in each pair
  cover three backoff calculations, empty exception validation and
  deadline calculation. None drives a failed async attempt.

There is no qualifying snapshot pair to add. The fresh population
and label map remain empty. This leaves the required fresh gain
unestablished. Excluded sources are identified by their Git objects.
Re-screening them requires those objects. The offline evaluation
needs only the checked-in data.

## Resources

[First trials](resources.json) used Python 3.12.0 on macOS arm64,
seed 11. Each input had one discarded warm-up per engine followed
by six fresh processes per engine in all six orders. The timer covers
analysis. Peak RSS is the largest process high-water mark. Times and
memory below follow shipped / previous / candidate order.

| Input | Median ms | Candidate overhead vs shipped / previous | Time cap | Peak MiB |
| --- | --- | --- | ---: | --- |
| python-aioretry | 68.620 / 70.120 / 77.921 | +13.555% / +11.126% | 25% | 55.14 / 56.75 / 56.56 |
| Riprova | 174.784 / 189.636 / 189.008 | +8.138% / −0.331% | 20% | 61.83 / 62.78 / 63.61 |
| Traitlets | 1450.361 / 1488.582 / 1456.110 | +0.396% / −2.181% | 10% | 143.25 / 139.72 / 136.62 |

All caps passed, including at most 12 MiB extra peak RSS against
each reference. Small negative differences may reflect run variation.
The replay checks the recorded trials and stable report digests.
For optional remeasurement use
`PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_retry_policy`.

## Replay

Run `make evaluate-retry-policy` or
`.venv/bin/python -m scripts.evaluate_retry_policy --reverse`.
The result is written to `reports/retry-policy-v1.json` after a byte
comparison with the 9,290,755-byte first result. Its SHA-256 is
`973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023`.

Each case contains the full witness set, relevant evidence edges,
before/after proof and bypass records and separate `vs_previous`
and `vs_shipped` comparisons. The `whole_head` and `unchanged` fields
record rankings, uncertain picks, misses and displacements. Identical
rankings share a `both` record.
