# Argument-sensitive helper dispatch v1

**Keep this candidate offline.** The [first fresh comparison](FRESH.md)
ties all nine references. Production behavior, ranking and public schemas
are unchanged. All annotations are draft source judgments. Independent
review is pending. No target repository was run, installed or checked out.

| Scope | Result against exported-helper v1 |
| --- | --- |
| [401 development cases](PATHS.md) | 10 unchanged parser IDs recovered, 2 Readsql and 4 Poyo false positives removed. No other full-order membership changes. |
| [Four new changes](FRESH.md) | All 13 arms select the same IDs at every cutoff. One affected miss, 37 draft false positives, nine uncertain picks and zero unclassified picks uncapped in both pools. |
| [Cost](PERFORMANCE.md) | All three first-trial limits pass. Local parser proof preparation reduces syntax parses from 90 to 36. |
| [Release rules](RELEASE.md) | No strict fresh affected-count gain over every reference at a common case, pool and budget. |

```sh
make evaluate-argument-dispatch
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_list_objects
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_multiline_string
```

* [Use the CLI](GUIDE.md) to compare picks and inspect before/after
  paths, verified arguments, missing evidence and withheld witnesses.
* [Read the matrix](METRICS.md) for both pools, budgets 1, 3, 5, 10
  and all, nine reference arms, three isolated slices and combined.
* [Reproduce checks](COMMANDS.md) and verify [first full results](first-result.json)
  against [the previous experiment](../exported-helper-v1/README.md).
* [Screen protocol](screen/PROTOCOL.md), [frame](screen/frame.json),
  [search decisions](screen/search.json), [source traces](screen/TRACE.md)
  and [all labels](screen/annotations.json) precede first measurement.
  Source records include upstream licenses, commits, trees, blobs,
  supported snapshots, fixture hashes and discovered ID sets.
