# Batch pipeline source judgments

The [protocol](PROTOCOL.md) and [frame](frame.json) were sealed before
source inspection. Read the [ledger](search.json) and [annotations](annotations.json)
with these traces. This was a source-only review by one agent.
Independent human review is pending. No test failures or runtime
behavior were observed.

## Search and coverage

All 80 pins were available. Across depth-51 bare repositories the 6,601
reachable commit IDs were disjoint and matched no earlier revision ID
in the checked baseline materials. Repository names, basenames, numeric
IDs and pins were also screened. Previous public catalog metadata was
available for discovery. The selections exclude earlier source samples
and earlier search frames, including their excluded projects.

Of 3,580 first-parent pairs, 3,529 failed mechanical screening. Of
51 leads, 45 were excluded on source review and four were skipped for
projects already represented. Fifty-six projects reached 50 pairs,
17 reached root and seven reached four leads. All mechanical results
were retained. No substitutions followed.

| Group | Mechanical markers | Primary selections | Cases exercising the mechanism |
| --- | ---: | ---: | ---: |
| Fixture-backed file or record pipeline | 16 | 0 | 0 |
| Package wildcard re-export | 12 | 2 | 2 |
| Edited first-match predicate | 35 | 0 | 1 |

Marker counts overlap. Primary selections use the declared precedence.
The predicate name filter missed a factory whose name ends in
`Factory`. Its package star import brought it into review. That one
change exercises **both** the wildcard and predicate mechanisms.
There is no separate predicate-only selection. Neither change tests
the complete Cucco-style pipeline or byte-signature matching.

**No qualifying batch change.** The subtitle parser uses setup-backed
files with a `.srt` suffix outside the fixed text allowlist. Workbook
inputs require different data handling. Other tests generate temporary
inputs, open streams without fixture delivery, reset unrelated state
or use in-memory socket data. The rules engine's historical license
text also excluded a promising ordered predicate despite catalog
metadata. See the individual reasons in the ledger.

Each capture contains both supported Python trees and hashes, raw Git
receipts, licenses, discovery inventories and review data. The verifier
checks configuration and supplemental inputs together against the count
and byte limits. No supplemental data files were required. Unused file
content was never inferred from a blob ID. Static test definitions are
counted once, without expanding inherited or parametrized executions.
Only the named reaching and bypass witnesses have operation judgments.
All other operation judgments are unknown. Ranges are one-based and
inclusive.

| Capture | Python files per revision | Head tests | Direct | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Split Folders](batch_split.json) | 7 | 18 | 0 | 8 | 10 | 0 |
| [Valideer](batch_factory.json) | 7 | 63 | 1 | 11 | 52 | 0 |

## Split Folders

[Upstream edit](https://github.com/jfilter/split-folders/commit/c10a1b8809146ba31f9abdd97514679d29124811)
under MIT. In both revisions, `tests/test_split.py:7` gets `fixed`
and `ratio` via `splitfolders/__init__.py:3` and its star import
from `.split`. Both public names are defined in the provider, with
no explicit export list or rebinding.

The test at lines 120–131 calls `fixed` with counts 2 and 2. The
Git trees contain 11 ordinary file entries in `tests/imgs/cats` and
nine in `tests/imgs/dogs`. Only the path inventory matters. The
directory and file enumeration helpers at `splitfolders/utils.py:4–19`
require no image contents. Assume an isolated project tree and ordinary
local enumeration. Input validation at `splitfolders/split.py:50–64`
passes. The loop at 126–138 calls `split_class_dir_fixed`. Listing,
sorting and shuffling at 213–226 leave the count intact. The guard at
**249–252** changes from strict to inclusive comparison on both classes.
Source reach does not imply a different result for these particular
counts. Prefix examples have paired names under `tests/imgs_texts`.

The control at `tests/test_split.py:25–36` passes the same directory
to `ratio`. Its call at `splitfolders/split.py:86–95` goes to the
separate ratio splitter at 229–240, skipping the edited comparison.

## Valideer

[Upstream edit](https://github.com/podio/valideer/commit/7de193a3a3aba4b57eb3ff0dbda94d8c3fd5f63a)
under MIT. Assume the legacy interpreter and dependency environment
described in the snapshot, including the collection aliases used by the
project. No compatibility with the local interpreter has been tested.

In both revisions `valideer/__init__.py:1–2` imports stars from
`.base` and `.validators`. The first export list at `base.py:7–11`
supplies `parse`. The second at `validators.py:9–15` leaves it intact
and supplies `Condition`. The test module binds `V.parse` as a static
method at `valideer/tests/test_validators.py:28`. At lines 519–535
`test_condition` passes its local function `is_odd` to the validation
helper. The helper invokes that parser at base 960 and head 971.

The function is neither an existing validator nor a class nor a named
schema. In `base.py:154–157` the first factory returning a validator
wins. Registration inserts at the front at line 205. Reading registrations
backward in `validators.py` gives the following path.

| Factory | Guard | Result for the local function |
| --- | ---: | --- |
| Object | 721 | No dictionary |
| Heterogeneous sequence | 557 | No tuple |
| Homogeneous sequence | 515 | No list |
| Pattern | 462 | No compiled pattern |
| Type | 318 | No class |
| Condition | **235–236** | Accepted on both sides |

The factory guard changes from routine recognition to checking for
a callable that is not a class. Its constructor checks a corresponding
condition at line 205. The unchanged control `test_int` at lines
66–70 passes the class `int` and stops at Type. Shared setup at
30–45 uses existing validators, named types and the earlier factories.
Property key prefixes are stripped separately at 724–727. In contrast,
a prefixed **schema value** reaches the changed callable check before
the two lower-priority prefix factories. That distinction also matters
for the subclass with its own setup. The new partial-function example
is a direct edit, separate from both unchanged witnesses.

## Reproduction

Run `python -m scripts.batch_screen` for offline verification.
Add `--mirrors DIR` for replay from bare stores `b01.git` through
`b80.git` in frame order. Each store needs its pinned tip and the
first 50 first-parent ancestors or the root. Replay reconstructs the
mechanical results, root stops and selected captures. Source judgments
remain frozen inputs.
