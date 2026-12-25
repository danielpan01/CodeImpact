# Exported helpers and guarded loops v1

**Keep this candidate offline.** Eight unchanged tests gain bilateral
call evidence on development data. No new affected selection appears
in the four fresh cases. The worst time increases were 25.631% for
python-aioretry and 24.635% for Riprova, above the respective 25% and
20% limits. None of the changes alters production.

Run `make evaluate-exported-helper` to reproduce the 401 cases and
`make compare-helper` to inspect the default comparison. The
[guide](GUIDE.md) covers exact ranks, misses, removed picks and
proofs. The [command log](COMMANDS.md) records observed checks and
hashes. All labels are draft source judgments pending independent
review. No upstream projects ran.

## What changed against the frozen batch candidate

The [Split Folders operation](GUARD.md) changed at
`splitfolders/split.py:249`. Each ID below gains the missing
`test → fixed` edge. The existing `fixed → split_class_dir_fixed`
edge supplies the second hop. The call lines and truth values
are identical across revisions. The class columns show separate
possibilities for the first iteration.

| Rank | ID | Call line | cats | dogs |
| ---: | --- | ---: | --- | --- |
| 1 | `tests/test_split.py::test_split_fixed` | 126 | true | true |
| 2 | `tests/test_split.py::test_split_fixed_limit_test` | 192 | true | true |
| 3 | `tests/test_split.py::test_split_fixed_oversample` | 168 | true | true |
| 4 | `tests/test_split.py::test_split_fixed_oversample_prefix` | 243 | true | true |
| 5 | `tests/test_split.py::test_split_fixed_oversample_unbalanced` | 183 | true | false |
| 6 | `tests/test_split.py::test_split_fixed_prefix` | 224 | true | true |
| 7 | `tests/test_split.py::test_split_fixed_simple` | 140 | true | true |
| 8 | `tests/test_split.py::test_split_fixed_simple_2` | 154 | true | true |

The edit changes strict to inclusive comparison. Reaching it
establishes source impact. Only equality could change the result,
and none of these inputs is at equality. The invalid caller uses
an absent directory at line 19. Its second invalid path at 22 is
outside the first-invocation rule. Ratio uses a different helper.
No image bytes or directory ordering enter the proof.

The [Valideer investigation](FACTORY.md) distinguishes the local
predicate reaching both modified guards from two builtin classes
accepted by Type. The independent path through the test module
remains open for all 52 draft false positives. Zero were removed.
The earlier scope exclusions, eight package and two Cucco recoveries
remain intact. The two watchers still lack a delivery witness, and
four Filetype definitions retain their uncertain status.

## First measurement

The [protocol](screen/PROTOCOL.md), [ledger](screen/search.json)
and [source traces](screen/TRACE.md) cover 80 pinned histories.
Two cases per group qualified with unchanged witnesses and independent
bypasses. One batch case uses a parametrized pytest fixture and the
other a literal fixture path. This sample does not independently
replicate the specific directory-count proof.

All eleven arms tied on the [first fresh comparison](FRESH.md).
Across whole heads they found 39 of 49 affected definitions in
45 classified picks. Filtering direct edits gives 38 of 48 in 44.
All ten affected misses come from Partial JSON Parser. Poyo and
Readsql contribute four and two draft false positives respectively.
All three uncertain definitions remain unselected.

See the [metrics](METRICS.md) for both pools and five budgets,
the [performance analysis](PERFORMANCE.md) for Riprova and active
Cucco, and the [release criteria](RELEASE.md) for the strict
fresh-gain and safety requirements. Treat all 401 cases as
development material in subsequent work.
