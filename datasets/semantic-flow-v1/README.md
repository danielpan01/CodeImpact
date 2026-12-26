# Semantic flow v1

**Research only.** Keep the shipped analyzer and ranking. The candidate
reduces noise on a development inventory but does not improve on the
independent panel. The read-only review workspace can ship separately.
All judgments are drafts, pending independent review.

| Unchanged, uncapped | Shipped | #175 combined | Successor |
| --- | ---: | ---: | ---: |
| Prior 408 cases, affected / eligible affected | 788/852 | 850/852 | 852/852 |
| Prior 408, affected / classified picks | 788/1,423 | 850/1,423 | 852/1,314 |
| Prior 408, unnecessary / uncertain picks | 635 / 376 | 573 / 376 | 462 / 376 |
| New 18 projects, affected / eligible affected | 91/149 | 91/149 | 91/149 |
| New 18, affected / classified picks | 91/197 | 91/197 | 91/197 |
| New 18, unnecessary / uncertain picks | 106 / 6 | 106 / 6 | 106 / 6 |

The first three rows include projections, authored cases and controls
with shared history. They measure differences on that inventory only.
Across the 18 new projects no order changed and the strict fresh
affected-selection requirement failed. No uncertain or unclassified
picks were removed. See [the frozen policy](RELEASE.md).

## Inspect one decision

```sh
make compare-semantic-flow CASE=recv_number
make explain-semantic-flow CASE=recv_number TEST=tests/json5kit_test.py::test_json5_to_json
make export-semantic-comparison CASE=recv_number REFERENCE=receivers CANDIDATE=combined OUTPUT=number.json
make dev
```

Open [the local viewer](http://127.0.0.1:5173/?compare), choose
**Open comparison** and select `number.json`. Choose **Removed**.
The earlier module explanation remains visible alongside the evidence
that the conversion calls bypass numeric parsing. Change the filter to
show all tests and inspect the visitor the analyzer still recommends.
Use an unused output filename or omit `OUTPUT` for stdout.

* [Review walkthrough and screenshots](../../docs/DASHBOARD_REVIEW.md#semantic-review-screenshots)
* [Exact commands, pins and verification](COMMANDS.md)
* [Coverage, comparisons and residual errors](METRICS.md)
* [Returned identities, parser controls and conditional recoveries](PATHS.md)
* [Registration, setup, initialization and per-test vetoes](ISOLATION.md)
* [External assumptions and dependency sources](CONTRACTS.md)
* [Prospective results and human review](FRESH.md) · [all fresh misses](FRESH_ERRORS.md)
* [Resource trial and profile](PERFORMANCE.md)

## How the experiment works

The [engine](../../scripts/semantic_engine.py) layers one projection over
the sealed receiver reference. Its eight arms are `safety`, `receiver`,
`parser`, `exception`, `prerequisite`, `isolation`, `factory` and `bypass`.
Each measures a change relative to the previous reference with binding
safety enforced. `dependencies` combines them without reranking.
`ranking` measures ordering separately. `combined` applies both.
No prediction code consults the labels. Only the study layer joins
predictions to reviewed IDs. [Architecture and bounds](../../docs/ARCHITECTURE.md#offline-semantic-flow-and-review)

[The first development receipt](first-result.json) stores exact changes
against the pinned parent. It avoids duplicating unchanged graphs.
The separate [fresh receipt](fresh-first.json) preserves the original
orders, evidence, labels and judgments. Running the study checks both
and reconstructs the expanded report and matrix under ignored `reports/`.
Timing runs produce new observations on stdout. They never replace
the first trial. A successful replay verifies reproducibility even when
the promotion decision is negative.
