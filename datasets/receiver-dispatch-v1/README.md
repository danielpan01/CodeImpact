# Receiver dispatch v1

**Keep offline.** The candidate recovers one missed test and filters
16 draft false positives on development data. It ties every reference
on the [first fresh comparison](FRESH.md). The strict fresh gain
required by the [release rules](RELEASE.md) is absent. No production
analysis, ordering, IDs or report schema changed.

## Reproduce and inspect

```sh
make evaluate-receiver-dispatch
make compare-receivers CASE=arg_bencode TEST=tests/test_bencode.py::test_decode_simple
make compare-receivers CASE=arg_tokens TEST=tests/test_key_length.py::test_key_length
make compare-receivers CASE=arg_config TEST=tests/test_argparse.py::TestArgparse.test_missing_toml
```

- [Decision ledger](DECISIONS.md) gives IDs, old and new ranks,
  source ranges and blockers by test.
- [Traces and contracts](PATHS.md) explains the recovered stack
  operation, validator selection and superclass controls.
- [Review guide](GUIDE.md) covers individual paths and exact budget
  differences. [All results](METRICS.md) groups identical orders
  within populations.
- [Fresh protocol](screen/PROTOCOL.md), [ledger](screen/search.json),
  [review notes](screen/TRACE.md) and [draft labels](screen/annotations.json)
  preserve every decision. Independent review remains pending.
- [Resource trial](PERFORMANCE.md) gives all reference timings.
  [Verification](COMMANDS.md) includes commands and input identities.

## What changed

The 405 prior cases are development material. In the four former
holdouts, the ten frozen references agree. The isolated stored arm
recovers `tests/test_bencode.py::test_decode_simple` on both sides,
after all existing picks. It first appears at rank 14 whole-head and
13 unchanged. No earlier order is reshuffled.

| Former holdouts, all | Whole precision | Whole recall | Unchanged precision | Unchanged recall | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Any reference | 12/49 | 12/13 | 10/47 | 10/11 | 37 | 9 |
| Stored | 13/50 | 13/13 | 11/48 | 11/11 | 37 | 9 |
| Validators | 12/37 | 12/13 | 10/35 | 10/11 | 25 | 9 |
| Superclass | 12/45 | 12/13 | 10/43 | 10/11 | 33 | 9 |
| Combined | 13/34 | 13/13 | 11/32 | 11/11 | 21 | 9 |

Unaffected and uncertain counts are the same in both pools. There
are zero unclassified picks here. Uncertain and unclassified picks
take budget slots and stay outside the classified denominators.

Both precision slices preserve all affected selections uncapped on
their own case, in both pools. Filtering four tomlparse controls also
brings one, three and four more already-selected affected definitions
into budgets 1, 3 and 5. Keeping a graph witness and adding a separate
receiver trace leaves its evidence quality unchanged.

There are no uncapped protected losses, affected-count losses at any
cutoff or weaker retained witnesses against the ten frozen references.
Comparing against the immediate parent, no affected IDs leave a
capped selection either. Other comparisons include historical ranking
substitutions reported in [the tables](METRICS.md).

## Transfer and cost

On three new changes, every arm returns the same IDs in the same order.
Whole-head precision is 22/24 with 22/22 recall. Unchanged precision
is 18/20 with 18/18 recall. Neither fresh precision nor explanation
improves. No uncertain or unclassified definitions were selected.
Worst uncached median overhead is +22.683%, +9.566% and +1.607%
respectively on python-aioretry, Riprova and Traitlets. All pass.
The largest peak increase is 8.875 MiB.

## Output identities

The [408-case report](first-result.json) SHA-256 is
`6263123dbc4642c42f8c61608b898308a7d1fd385a4f69aef64fe53c395781d5`.
The derived `reports/receiver-dispatch-picks-v1.json` SHA-256 is
`36ce32e0092e7f637f91b680c2bc254197394770faab0739bf117a8e7fb9391d`.
The [first fresh result](fresh-first.json) SHA-256 is
`b03ab54038d5fd5f104d98c3b06495b98361f5ddc72bd3a87f36e1cd898a6438`.
The [first resource trial](resources.json) SHA-256 is
`06355a5424a9b03d157679523782a49782a1c033e3f47f440d09908848969ec7`.
