# ULID method calls on fixture instances

**Both production-only misses now fit in the first two slots.** At ten
slots this increases draft recall from 6/8 to 8/8 and classified precision
from 6/9 to 8/9. No full upstream pick changes. The two removed tests
have no head rank upstream.

[Exact ranks, scores, picks and misses](BUDGETS.md) ·
[Successor receipt](successor.json) ·
[Frozen audit](../ulid-mock-api-v1/README.md) ·
[Original labels](../real-bound-alias-v1/labels.json)

## Source and evidence

The [frozen pair](../real-bound-alias-v1/case.json) compares
`b85fda2a71100e1729a6a77c0e937885602ca2f7` with
`c111067b72b38d105f4cda991d29d65a77ce0d03`. The isolated projection
uses all eight production edits and the old tests. ULID informed this
rule and is regression data. Independent review of the source drafts
is pending. Runtime outcomes are unmeasured.

1. In the [base tests](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/test_api_api.py#L7-L73)
   the unaliased imports at 7, 9 and 10 bind pytest, providers and
   `ulid.api.api.Api`. Both isolated revisions retain the two local
   function-scoped fixtures at 13–21 and 24–29. The first uses
   `mocker` to construct a provider. The second returns
   `Api(mock_provider)` at 29. The randomness test's additional
   parameter requests that same `mocker` dependency. Its use of
   `mocker.ANY` follows the call.
2. The class at `ulid/api/api.py:38` uses ordinary construction and
   method lookup in each revision. Lines 42–49 assign only
   `self.provider`. Under ordinary pytest delivery and successful
   setup each test receives a fresh instance. Its first operation
   binds the real `new` method. Neither the fixture return nor the
   later mock assertion invokes that method.
3. The two new production-only `call` edges point from lines 62 and
   71 to `ulid/api/api.py::Api.new` at
   [51–63 before](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/api/api.py#L51-L63)
   and [51–62 after](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/api.py#L51-L62).
   The previous two-hop witnesses via the test module and its line 9
   import remain available in the graph. All 651 earlier edges survive,
   including the separate fixture-to-class constructor call.
4. The base method requests timestamp and randomness separately.
   Head line 61 requests a pair from `self.provider.new()`. The isolated
   head keeps the old component mocks. The changed spec alone cannot
   establish mock delegation or successful unpacking. The proof stops
   at entry to the real API method. It makes no assertion about plugin
   loading, mock behavior or test outcomes.
5. The [upstream head](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_api.py#L13-L66)
   adds a `DEFAULT.new` side effect at 19. The fixture now constructs
   at 30. The old callers have before-only edges. The replacement
   `test_api_new_calls_provider_new` has an after-only edge at 64 and
   retains its zero-hop direct recommendation at rank 1, score 90.
   All 682 earlier edges survive. Only the warnings for the resolved
   sites disappear in each projection.

## What moved

The existing formula counts distinct callers across the two revisions.
The four already resolved calls keep their exact evidence. Their scores
rise from 84 to 86 with six callers on the isolated pair and to 87 with
seven on the full pair. The latter includes the two deleted tests and
their replacement. The six isolated one-hop witnesses tie, so the stable
IDs put randomness first and timestamp second. The component-only
tests keep their separate score-40 fallbacks and uncertain labels.

| K | New production-only picks | Displaced production-only picks | Precision before → after | Recall before → after |
| ---: | --- | --- | --- | --- |
| 1 | Randomness | `test_new_returns_ulid_instance` | 1/1 → 1/1 | 1/8 → 1/8 |
| 3 | Both | `test_parse_returns_given_ulid_instance`, `test_github_issue_452` | 3/3 → 3/3 | 3/8 → 3/8 |
| 5 | Both | `test_github_issue_463`, `test_package_exposes_expected_interface` | 5/5 → 5/5 | 5/8 → 5/8 |
| 10 | Both | `test_uuid_v4_new`, `test_all_defined_expected_methods` | 6/9 → 8/9 | 6/8 → 8/8 |

At the three smaller budgets the displaced picks are themselves affected.
At ten, both displaced picks are draft false positives. One uncertain
benchmark (`test_ulid_new`) spends a slot and one draft false positive
(`test_uuid_v1_new`) remains. Precision excludes uncertain picks. The
full head keeps 8/10 precision and 8/18 recall at ten. The common
unchanged competition excludes the deleted and added tests and retains
5/5 recall at five and ten in both projections.

| Uncapped population | Selected | Draft TP | FP | FN | TN | Uncertain selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Production only | 199/199 | 8 | 188 | 0 | 0 | 3 |
| Full head | 211/211 | 18 | 190 | 0 | 0 | 3 |
| Common unchanged | 192/192 | 5 | 184 | 0 | 0 | 3 |

## Offline replay

Run `make evaluate-ulid-mock-api` to reproduce the frozen source audit
and `make evaluate-fixture-instances` for the comparison. Reverse file order
with `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_fixture_instances --reverse`.
The gate checks the [engine transition](../../benchmarks/fixture-instances-v1-preservation.json),
the frozen inputs and both previous report digests, validates the typed
paths and requires the complete successor receipt. It writes
`reports/fixture-instances-v1.json` only after verification.
