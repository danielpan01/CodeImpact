# Vantage v1 · comparison on new projects · milestone 97

**24 projects that no earlier study used.** The panel measures whether
[Operation reach](../operation-reach-v1/README.md) and
[Path closure](../path-closure-v1/README.md) also help outside the
projects that shaped them.

[Protocol](screen/PROTOCOL.md) · [Selection record](screen/TRACE.md) · [Contract of a proof](../operation-reach-v1/CONTRACT.md) · [Arms and conditions](../path-closure-v1/POLICIES.md) · [Runner](../../scripts/vantage_run.py) · [Tests](../../tests/test_vantage_run.py)

Among unchanged tests without a budget, the combined order selects 74 of 96
draft affected definitions and 68 unaffected ones. Milestone 94 selects 73
and 71, the shipped order 73 and 71. Against milestone 94 that is 1 more
affected and 3 fewer unaffected picks.

All labels are source judgments drafted by agents. Human review is
pending. They do not show that a test fails. Keep selection offline and
the full test suite as the gate.

## What was sampled

* Public Python repositories under the MIT license with 12 to 360 KiB, no
  forks and no archived ones. The search used the topics of an earlier
  study in periods and star ranges that no study had opened.
* No project, name, tip or commit of an earlier study. One gap remains. A
  private list of file names from the Horizon study is not in this
  workspace, so a project that appears only there could return.
* The first eligible change of each project, in the order of a hash of the
  repository ID, until 12 general and 12 enriched projects were found.
* A change is eligible when it edits an executable operation, at least one
  unchanged test reaches the edit in both revisions, another one bypasses
  it, and each revision has at most 18 test definitions.
* Enriched means that the source shows a mechanism on such a path, for
  example a fixture, a decorator or an early guard. At most four projects
  share a category. General has no such condition.

The [selection record](screen/TRACE.md) counts every rejected change with
its reason and explains each rule for admission and labels. It also names
the special cases. `vantage_290` reaches its edit only through a child
process that runs captured code. `vantage_109` and `vantage_150` contain a
small part from another source.

The head revisions have 274 test definitions, 250 of them unchanged. The
changes themselves add or edit the other 24.

## Labels

Two agent contexts labeled every definition from the source alone. Neither
saw a recommendation, a result of this cycle or the other draft. They
agree on 268 of the 274 definitions, with a Cohen kappa of 0.956. The
author of the first draft compared the six others with the source again
and kept the first label each time. No third reader decided them. The
first draft gives every score below. The second one shows how much the
result depends on the reader.

## What was frozen, in this order

1. The protocol, before any search.
2. The ordered list of candidates, before any source was fetched.
3. The captured sources and the edited places of the 24 changes.
4. Both label drafts and their comparison.
5. The contract, the producer, both checkers, the arms, the settings
   reader, the scoring rules and the development result, with a digest for
   every file.
6. The first prediction. It wrote one journal line for each change. The
   labels were joined only after the last line.

The digest of the [manifest](first/manifest.json) is
`39716ed0ad4d9ee48479f27c1d6a88918f9f0bd2d80c23f9cf9cb1cd6c22f89a`. The
first observation
`1e7646c864bb775f0c29f2fb02d9abeb103de404f62c45cce47b2ef84259b129` ran once
and is complete. The prediction was then repeated in eight process states,
with two hash seeds, forward and reversed file order, and shared or fresh
workers. 8 of the 8 gave the same bytes.

## Arms

| Order | What it does |
| --- | --- |
| Shipped | the order that the released tool gives |
| Meridian | the last candidate that was measured on new projects |
| Milestone 94 | the parent of all new orders |
| `additions` | adds tests with a reach proof |
| `cuts` | withdraws tests with an avoidance proof |
| `combined` | does both |
| `ranking` | sorts the milestone 94 selection by evidence |
| `combined-ranking` | sorts the combined selection by evidence |
| `unconditional` | as `combined`, from confirmed reach and closed avoidance proofs only |

The last seven are the arms of the [policy study](../path-closure-v1/POLICIES.md#arms).
The closure study has another set. It adds `closed-cuts` and two
diagnostic arms and has neither `combined-ranking` nor `unconditional`. No
arm is chosen per project or budget.

## Result on unchanged tests

| Projects | Order | Selected | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 24 | Shipped | 144 | 73 | 71 | 23 | 83 | 0 | 50.69% | 76.04% |
| All 24 | Meridian | 144 | 73 | 71 | 23 | 83 | 0 | 50.69% | 76.04% |
| All 24 | Milestone 94 | 144 | 73 | 71 | 23 | 83 | 0 | 50.69% | 76.04% |
| All 24 | `additions` | 145 | 74 | 71 | 22 | 83 | 0 | 51.03% | 77.08% |
| All 24 | `cuts` | 141 | 73 | 68 | 23 | 86 | 0 | 51.77% | 76.04% |
| All 24 | `combined` | 142 | 74 | 68 | 22 | 86 | 0 | 52.11% | 77.08% |
| All 24 | `unconditional` | 141 | 73 | 68 | 23 | 86 | 0 | 51.77% | 76.04% |
| 12 general | Milestone 94 | 69 | 33 | 36 | 14 | 37 | 0 | 47.83% | 70.21% |
| 12 general | `combined` | 67 | 34 | 33 | 13 | 40 | 0 | 50.75% | 72.34% |
| 12 enriched | Milestone 94 | 75 | 40 | 35 | 9 | 46 | 0 | 53.33% | 81.63% |
| 12 enriched | `combined` | 75 | 40 | 35 | 9 | 46 | 0 | 53.33% | 81.63% |

TP, FP, FN and TN count draft affected and unaffected tests. Uncertain
tests stay outside precision and recall. `ranking` and `combined-ranking`
have the members of milestone 94 and of `combined`, so they differ only
under a budget.

Against milestone 94, the recall of `combined` differs by +1.04 points,
with a 95% interval of +0.00 to +3.74 points from 2,000 paired draws of
projects. The precision differs by +1.42 points, with an interval of +0.00
to +4.66 points. The panel is small, and more draws do not make it
representative.

### Projects where the combined order differs

Each pair of columns counts affected, unaffected and uncertain picks.

| Change | Project | Group | Affected | Milestone 94 | `combined` |
| --- | --- | --- | ---: | ---: | ---: |
| `vantage_058` | open-data-benchmarks/rapidapi-fallback-mcp | general | 1 | 1 / 3 / 0 | 1 / 0 / 0 |
| `vantage_110` | octoenergy/s3migrate | general | 2 | 1 / 2 / 0 | 2 / 2 / 0 |

### Under a budget

Each cell counts affected, unaffected and uncertain picks. A budget
applies to each change after edited tests are filtered out.

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| Milestone 94 | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| `combined` | 16 / 7 / 0 | 37 / 23 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |
| `ranking` | 16 / 7 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| `combined-ranking` | 16 / 7 / 0 | 38 / 22 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |

### With the second label draft

| Order | Labels | Selected | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Milestone 94 | first draft | 144 | 73 | 71 | 23 | 83 | 0 | 50.69% | 76.04% |
| Milestone 94 | second draft | 144 | 79 | 65 | 23 | 83 | 0 | 54.86% | 77.45% |
| `combined` | first draft | 142 | 74 | 68 | 22 | 86 | 0 | 52.11% | 77.08% |
| `combined` | second draft | 142 | 80 | 62 | 22 | 86 | 0 | 56.34% | 78.43% |

## Release conditions

The [conditions](../path-closure-v1/POLICIES.md#release-conditions) come
from earlier milestones. A condition that fails or cannot be checked
blocks promotion.

| Order | Fails | Cannot be checked |
| --- | --- | --- |
| `additions` | `assumptions`, `breadth`, `checked proofs`, `replication` | `audits`, `resources` |
| `cuts` | `assumptions`, `breadth`, `checked proofs`, `replication` | `audits`, `resources` |
| `combined` | `assumptions`, `checked proofs`, `replication` | `audits`, `resources` |
| `ranking` | `assumptions`, `benefit`, `breadth`, `checked proofs`, `development`, `replication` | `audits`, `resources` |
| `combined-ranking` | `assumptions`, `checked proofs`, `replication` | `audits`, `resources` |
| `unconditional` | `assumptions`, `breadth`, `checked proofs`, `replication` | `audits`, `resources` |

`assumptions` fails for every arm, because milestone 94 already contains
evidence that needs a scenario. `replication` fails because one project
gains an affected test and another one loses extras, so no kind of gain
occurs twice. `checked proofs` counts one proposed reach proof in
`vantage_344` that the second implementation refused. No order uses it.

This table cannot answer `resources`. A [separate benchmark](../operation-reach-v1/PERFORMANCE.md)
did, on the inherited workloads. The combined order misses the limits for
time and memory there. The other audits are in the [validation record](../../docs/VALIDATION.md).

## The two changes

* `vantage_110` gains `tests/test_api.py::test_iterformats`. It loops over
  a generator, and the generator calls the function with the edited
  pattern. No earlier order selects this test. The proof assumes that
  the test passed before the change, so its tier is conditional.
* `vantage_058` loses three tests of the class `TestRapidApiFallback`. They
  run code of the package and finish without the edited lines. The proofs
  need no assumption about outside code. An affected test moves up to the
  first slot.

## Why the gain is small

This table was made after the labels were joined. It explains the result
and changed nothing in it. It sorts what the combined order still gets
wrong among unchanged tests by the first step that the producer could not
follow.

| Affected tests still missed | Tests | Projects |
| --- | ---: | ---: |
| a class that a metaclass of the project builds | 15 | 2 |
| the trace ends before the edit | 5 | 2 |
| a step limit | 1 | 1 |
| an attribute that the trace does not find | 1 | 1 |

| Unaffected tests still selected | Tests | Projects |
| --- | ---: | ---: |
| outside code may keep an edited function or call it later | 16 | 3 |
| names that are built at run time | 14 | 1 |
| one branch reaches the edit | 6 | 2 |
| Django finds project code by name | 6 | 1 |
| a module table is read as data | 6 | 1 |
| other causes, at most four tests each | 20 | 12 |

* The runner settings are supported in 19 of the 24 projects, and 58 of
  the 68 extras are in these 19. Here the settings hold back little.
* One extra has a confirmed avoidance proof and stays because an earlier
  study protects it.
* Two projects hold 28 of the 68 extras.
* With every one of the 15 metaclass cases proved, recall could rise to at
  most 89 of 96. No other order can do that, because these tests are in no
  queue.

## Reproduce and inspect

```sh
make test-vantage
make check-vantage-source
make replay-vantage
make compare-vantage
make why-vantage CASE=vantage_110 TEST=tests/test_api.py::test_iterformats
```

`check-vantage-source` compares the captures with their digests and opens
no label. `replay-vantage` repeats the prediction in eight process states.
`compare-vantage` joins the labels and writes every table to
`reports/vantage-v1/result`. `why-vantage` prints one decision with the
source of both revisions. No command replaces the journal or a result. The
[receipt](receipt.json) keeps the digests, every total and the changed tests
in the repository, because `reports/` is ignored.

## Limits

* 24 small MIT projects are no sample of all Python projects. The search
  terms and the size limits shape the panel.
* Every change has a test that reaches the edit and one that bypasses it.
  The share of affected tests therefore says nothing about ordinary
  changes.
* Both label drafts come from the same kind of reader and can share an
  error.
* The panel can be opened once. From then on it is development data, and
  the next method needs other projects.
* On some small programs the frozen producer still makes a wrong claim,
  and only the second implementation refuses it. These [known limits](../operation-reach-v1/LIMITS.md)
  were left alone, because a repair would have changed what this study
  measures.
* A proof says that an edited operation starts or that no followed path
  starts one. It does not say that a test fails.
