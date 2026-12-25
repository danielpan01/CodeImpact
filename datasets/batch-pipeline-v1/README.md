# Fixture-backed batch pipelines v1

**Keep this experiment offline.** Two missed Cucco definitions now
have resolved paths through the edited operation. The first unused
sample tied all references. No change in that sample met the batch
criteria. Riprova also exceeded its time limit in the first resource
trial (+27.679% against shipped, limit 20%). All peak memory checks
passed. Draft source judgments await independent review. Nothing
here establishes runtime failures, callback delivery or a safe skip.

## Reproduce locally

```sh
make evaluate-batch-pipeline
make compare-batch BUDGET=5
make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_files
make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch
make compare-batch CASE=batch_split FORMAT=json
```

The [comparison guide](GUIDE.md) covers all arms, IDs, cutoffs and
proof fields. See the [verification record](COMMANDS.md) for cold
replay and [resource trial](PERFORMANCE.md) for the uncached limits.

## Outcomes

| Population | Package precision · recall | Combined precision · recall |
| --- | --- | --- |
| Cucco only | 1/3 · 1/3 | 3/5 · 3/3 |
| Former package sample, including Cucco | 14/19 · 14/16 | 16/21 · 16/16 |
| Former module-scope sample | 25/38 · 25/25 | 25/38 · 25/25 |
| New whole head | 11/63 · 11/19 | 11/63 · 11/19 |
| New unchanged | 10/62 · 10/18 | 10/62 · 10/18 |

These are uncapped classified counts. The first two rows coincide
across pools. The module-scope row uses unchanged tests. Other populations,
all budgets, undefined ratios, saturation and uncertain picks are in
[the full tables](METRICS.md). Do not sum overlapping rows.

* **Recall.** Only the [Cucco callers](PATHS.md) enter the combined
  order over package. The [fixture](FIXTURE.md) stores the receiver.
  An eligible nonempty input and a consumed line reach the [edited
  loop](LOOP.md). Both watcher judgments remain uncertain. No
  protected selection is lost.
* **Precision.** No draft false positive was removed or added relative
  to package. The precision fraction rises solely from recovering two
  affected definitions. All [13 Colorlog fallbacks](FIXTURE.md#why-colorlog-stays-unchanged)
  remain. The explicit LevelFormatter setup and both direct edits stay.
* **Ranking and explanations.** Prior ranks and witnesses stay intact.
  Each new call path is proved on both sides. The isolated arm starts
  from scope. Combined retains all five [Persian](../package-dispatch-v1/EXPORTS.md)
  and three [Filetype](../package-dispatch-v1/REGISTRY.md) recoveries.
  The URL, spacing, JPEG and raw JXL controls and the four uncertain
  Filetype definitions keep their earlier outcomes.
* **Transfer.** The [source screen](screen/TRACE.md) records the empty
  batch group and the overlap between wildcard and predicate changes.
  All nine arms miss the same eight Split Folders tests and retain
  the same 52 Valideer false positives. See the [exact IDs](FRESH.md).

## Evidence and receipts

The [release rules](RELEASE.md) and [source protocol](screen/PROTOCOL.md)
separate screening and scoring. The [frame](screen/frame.json) precedes
the [exclusion ledger](screen/search.json). The two commits per
selected case, complete supported sources, tree inventory and licenses
are in [Split Folders](screen/batch_split.json) and
[Valideer](screen/batch_factory.json). Their [annotations](screen/annotations.json)
and [screen seal](screen/freeze.json) precede inference. The
[implementation seal](freeze.json) chains the prior release and all
seven references. The [inventory seal](sources.json) includes the
source verifier. The [first fresh receipt](fresh-first.json) is
separate from the [397-case comparison](first-result.json).
Only those two new cases enter the fresh promotion test. The
[previous 395](../package-dispatch-v1/first-result.json) remain
development material with their original receipts.

The [replay driver](../../scripts/evaluate_batch_pipeline.py)
checks release hashes before projecting the full budget matrix.
The [study](../../scripts/batch_study.py) verifies prior signatures,
orders and evidence. The [experiment](../../scripts/batch_engine.py)
reads source and provenance, without access to labels. All code is
local to the offline scripts and tests. No target file operation runs.
