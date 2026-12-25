# A line that can reach normalization

The input is the [existing Cucco capture](../package-dispatch-v1/screen/pkg_cucco.json).
Each location below is a one-based inclusive source range, shared by
both snapshots unless an arrow separates them. The route assumes an
isolated project tree, working dependencies, successful setup and
ordinary text I/O. It makes no prediction about failures or how many
files finish processing.

| Revision | Commit | Recursive tree |
| --- | --- | --- |
| Before | `b83d4420de01810230b95f94aff13c6b0ff86800` | `fc9191d6ff90c049fb818b2014bd30b35b61dfcb` |
| After | `972390f97f9b8dfa910aa512370f287ccfda9ad9` | `349cc0c7d1bd8977ce6250ec9dad5b57ff326cd8` |

## What changed in the recommendations

Both pools have these same five picks. The comparison retains the
first three ranks. The package reference stops there. The batch and
combined arms append ranks 4 and 5.

| Rank | Stable ID | Draft source judgment |
| ---: | --- | --- |
| 1 | `tests/test_cucco.py::TestCucco.test_normalize` | Affected |
| 2 | `tests/test_cucco.py::TestCucco.test_remove_accent_marks` | Unaffected |
| 3 | `tests/test_cucco.py::TestCucco.test_replace_symbols` | Unaffected |
| 4 | `tests/test_batch.py::TestConfig.test_process_file` | Affected |
| 5 | `tests/test_batch.py::TestConfig.test_process_files` | Affected |

The two helper tests call methods directly. They bypass the changed
dispatch in `normalize`. The batch proof cannot withdraw the inherited
recommendations. For Cucco alone, uncapped classified precision moves
from 1/3 to 3/5 and recall from 1/3 to 3/3. The two unaffected picks
remain. At K = 1 and 3 there is no change. At 5, 10 and all the
combined arm gains two affected picks without displacement.

## Check the bytes before interpreting the path

The [path resolver](../../scripts/batch_paths.py) checks the raw commit
ID, parent link, tree header, complete supported Python snapshots and
license records. It authenticates each supplied payload as a regular
Git blob by mode, byte length and object ID. The sealed inventory
also covers the payloads. Limits per side are 16 entries, 32 KiB per
entry and 128 KiB total. A witness requires nonempty ASCII text with
no NUL and a supported output path. A missing payload gives no proof.
A corrupt receipt fails verification. No upstream filesystem is used.

Both tests have the same witness on each side. Line 1 exists in
`tests/files/batch/batch_one_line`, an ordinary 13-byte file. Git blob
`827aec2a4cc912ba723da9caee32e2a45c2d5e73` has byte SHA-256
`bb2037fd1c81e83fb71406bd0b3c200d9ab5c65b1b5a08a29b60152d92926f67`.
Choosing the first eligible path in lexical order makes the proof
reproducible. It says nothing about directory order at runtime.

## Two callers, one consumed line

1. In `tests/test_batch.py` the literal roots at 25–26 are disjoint.
   The class setup at 69–71 calls cleanup at 28–36. It removes only
   files ending in the output suffix under the batch root and a
   separate watch tree. The [fixture](FIXTURE.md) at 62–67 supplies
   the batch instance. Its stored receiver comes from line 65.
2. **Direct file**, test lines 97–104. Line 98 interpolates the root
   and `batch_one_line`. This selects that exact path. The first edge
   enters `cucco/batch.py::Batch._process_file` at 76–97.
3. **Directory**, test lines 106–119. Line 107 passes the root and
   literal `False` to `cucco/batch.py::Batch.process_files` at 99–115.
   Its loop at 113 advances `files_generator` at 11–35. The selected
   branch at 32–35 admits an immediate regular child whose name skips
   the suffix at 9. Line 114 checks the suffix again. Line 115 joins
   root and name and calls the same processor on the same instance.
   A nested file alone would not suffice. The later recursive call at
   test line 112 follows assertions and is unnecessary for this proof.
4. **Shared consumer.** Line 90 appends `.cucco`. The output at
   92 is distinct from the input. Line 93 consumes `lines_generator`
   at 37–50. Its read loop at 48–50 yields a line. Evaluating the
   argument of the write at 94 calls `self._cucco.normalize(line)`.
   The [first normalization rule](LOOP.md) reaches the operation at
   `cucco/cucco.py:131 → 131–134`. Dispatch is at 131 → 132. The
   exception handler need never run.

In both graphs the call edges lead from test to processor to changed
method, with the extra directory method for rank 5. The fixture,
generators and rule are supporting facts attached to the caller.
Constructing a generator without iterating it cannot establish reach.
The two generator-only controls at 77–84 and 86–94 consume generators
without calling the processor. Neither enters the order.

## Watchers remain uncertain

* `tests/test_batch.py::TestConfig.test_watch` at 122–134 calls
  `watch_directory` at 126 with recursion disabled.
* `tests/test_batch.py::TestConfig.test_watch_recursive` at 135–149
  calls it at 142 with a nested path and recursion enabled.

The helper at 38–57 starts a thread at 40, sleeps at 43, writes
at 44–45, polls until a deadline and requests a stop. The worker
in `cucco/batch.py:130–157` schedules the observer at 144 and starts
it at 147. The first gap is readiness and delivery. Neither a sleep
nor the eventual assertions order a delivered event after a nonempty
write and before shutdown. If delivered, creation at 191–200 or
modification at 202–211 could enter the guard at 186–187 and call
the processor at 189. Neither callback is guaranteed on either side.
Both IDs stay unselected and uncertain.

## Limits and negative controls

The proof follows the first unconditional test call only. It accepts
a literal relative root, optional fixed interpolation or a directory
with a literal boolean. It checks the two directory branches, suffix,
join, processor and line consumer using fixed syntax with consistent
renaming. Client, provider and relevant initializer checks cap each
tree at 6,000 syntax nodes. The [engine](../../scripts/batch_engine.py)
considers at most 32 unchanged class tests for one modified method.
The fixture and rule proofs have separate [binding](FIXTURE.md) and
[iteration](LOOP.md) bounds. Unsupported shapes leave earlier picks
intact. [Path controls](../../tests/test_batch_paths.py) and
[graph tests](../../tests/test_batch_engine.py) exercise missing,
empty, excluded and nested inputs, conflicting writes, receiver
changes, eager effects, missing consumption and one-sided evidence.
