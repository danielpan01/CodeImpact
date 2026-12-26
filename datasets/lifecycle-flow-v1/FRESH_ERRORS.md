# What the first predictions missed

This is a post-measurement diagnosis. No prediction, label, cutoff or
enrollment changed. [Source judgments](screen/annotations.json) and
[original predictions](fresh-first.json) are separate records.
Use [the ID ledger](CHANGES.md) for individual misses and residual picks.

## 27 affected omissions among unchanged definitions

| Change | Misses | First recorded stop | Independent work still required |
| --- | ---: | --- | --- |
| [life_fields](screen/life_fields.json) | 17 | Runner configuration | Follow inherited DRF field construction through serializer validation, including `Meta.fields = "__all__"`. The production edit is at `rest_dataclasses/serializers.py` head 146. |
| [life_collector](screen/life_collector.json) | 3 | Runner configuration | A companion edit changes the response assigned in `TestElasticSearchCollector.setUp`. Even constructor-only checks share setup. The patch and HTTP parser are separate dependencies. |
| [life_feed](screen/life_feed.json) | 3 | Runner configuration | `TestDownload.setUpClass` consumes `Search.results` once before the three methods run. Delivery involves the API client and a request boundary. |
| [life_workers](screen/life_workers.json) | 2 | Unmatched executable edit | The original prefix validates subtraction. A lambda supplies four for `n/2` or eight for `n/999`. Both choose division in `_parse_core_spec`. |
| [life_tokens](screen/life_tokens.json) | 1 | Unmatched executable edit | Setup reads the captured text line by line. A unigram iteration reaches the changed tokenizer logic. Establishing one character would be insufficient. |
| [life_registry](screen/life_registry.json) | 1 | Target limit | The smoke case consumes package sources as parser inputs, including the edited file. A source-content dependency differs from invocation of a handler. |

**The largest obstruction was early.** Twenty-three misses came from
three projects where the generic rule declined to assume a test runner
configuration. In these examples, settings include reporting options
(`--tb native`, `-r`), logging, `--verbose` or `norecursedirs`. The rule
stops before following the actual fixture or receiver. These observations
do not imply that skipping the guard would recover 23 tests. A successor
could separately verify test selection, plugin and fixture activation,
then model the remaining setup obligations. Removing a check after seeing
these examples would invalidate the prospective comparison.

The whole-head denominator also includes
`tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters`.
The direct text change removes a TODO comment. The semantic detector
does not report a changed test definition for that edit. Keep the frozen
source label, the omitted pick and the distinction between textual and
executable change. Filtering direct edits before applying budgets
removes this observation from the unchanged population.

## The stored-method positive

In [life_registry](screen/life_registry.json),
`tests/test_handlers.py::test_cannot_infer_expr` already appears via a
conservative test-module edge. Its expression parses as a call. The
re-exported `get_type` stores a bound method at head 52. A registered
call handler reaches `_get_attr_call_type` at 210, then resolves a list
receiver at 307. This reaches the changed first statement at
`astypes/_handlers.py` 73 → 74 even if the outer type cannot be inferred.
`tests/test_type.py::test_merge` uses the separate type object API.
The generic path stopped at its modified-target limit. Neither recovery
nor a stronger explanation was achieved. This is one genuine stored
callable, with no proof of general transfer from the simpler constructor
or setup cases.

## 72 draft false positives

Sixty-eight selections ended in conservative evidence. Four had a
resolved path yet still missed a necessary branch or operation distinction.
A definition-level dependency is useful and can still be too broad.

| Change | Picks | Distinction the evidence needs |
| --- | ---: | --- |
| [life_hashing](screen/life_hashing.json) | 21 | Counter access and field reads versus hashing the decorated instance |
| [life_datasets](screen/life_datasets.json) | 15 | A string triggers dataset expansion. Supplied arrays, name lists and tuples can bypass it. |
| [life_device](screen/life_device.json) | 5 | Success responses and intercepted requests versus client and DNS error handling |
| [life_results](screen/life_results.json) | 5 | Patch replacement versus execution of the singular result body |
| [life_hub](screen/life_hub.json) | 4 | Component-level behavior versus the invoked application branch |
| [life_identicon](screen/life_identicon.json) | 4 | Real image allocation versus mocked rendering, argument rejection or a text format |
| [life_graphs](screen/life_graphs.json) | 3 | Impossible bounds rejected before construction |
| [life_number](screen/life_number.json) | 3 | Address metadata versus number decoding |
| [life_orders](screen/life_orders.json) | 3 | One conflicting-margin check exits early and two market orders bypass limit-only validation |
| [life_tokens](screen/life_tokens.json) | 2 | Initial stream setup and limited consumption versus reaching the input boundary |
| [life_cascade](screen/life_cascade.json) | 1 | Empty log before tick traversal |
| [life_epoch](screen/life_epoch.json) | 1 | Utility and package dependencies versus timestamp conversion |
| [life_feed](screen/life_feed.json) | 1 | No links to iterate and no feed request |
| [life_representation](screen/life_representation.json) | 1 | Class access to descriptor metadata versus instance formatting |
| [life_toml](screen/life_toml.json) | 1 | Incompatible flags before initialization |
| [life_walrus](screen/life_walrus.json) | 1 | CLI argument error before file handling |
| [life_weights](screen/life_weights.json) | 1 | Valid dimensions and positive weights avoid an error branch |

The two largest groups account for half of all 72. Verifying a narrow
ordinary data-flow bypass in either one would still require closing
independent import, registration and fixture paths. Direct inspection
of a bypass example alone cannot authorize suppression.

## Interpretation

None of these 28 changes is eligible for another unseen validation.
The [screen](screen/TRACE.md) records a genuine stored alias but no
qualifying returned fixture closure. The earlier controller gains are
conditional on one project. Retain all 28 uncertain judgments and the
14 uncertain selections. A new study needs independently reviewed
examples, a versioned successor and newly frozen eligibility.
