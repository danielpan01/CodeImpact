# Public decorator factories and later calls

**Keep this experiment offline.** Both locked Cachetools tests move
into the top ten. Affected picks there rise from eight to nine.
The new Backoff change has **no gain** over either reference. The
three Backoff reports match, with all 32 draft positives already
selected and all available slots through ten already affected.
Preservation and resource checks pass. Production analysis and
public reports are unchanged.

[Caller traces and every Cachetools exit](TRACE.md) ·
[Ordered picks](PICKS.md) · [Precision and recall](BUDGETS.md) ·
[First measurement](first-result.json) · [Search protocol](PROTOCOL.md) ·
[Search decisions](search.json) · [Draft labels](labels.json) ·
[Timing and memory trials](resources.json)

## Results

The starting commit was merged main
`15f806ba8c3f66dbb4fba82db7d25750a5def6c8`. Before editing, the
formatter, initialization and guarded typing replays reproduced their
original reports. This gate reuses all 157 formatter cases, adds 34
authored controls and includes one previously unmeasured upstream pair.
Previous means the [offline formatter experiment](../formatter-exports-v1/README.md).
Shipped means the application at the starting commit.

| Full change | Shipped | Previous | Returned wrappers |
| --- | ---: | ---: | ---: |
| Cachetools zero-capacity locked rank | 18 | 18 | 1 |
| Cachetools mixin locked rank | 20 | 20 | 2 |
| Cachetools affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 9 |
| Cachetools uncapped precision and recall | 10/22 · 10/10 | 10/22 · 10/10 | 10/22 · 10/10 |
| Humanize affected at 1 / 3 / 5 / 10 | 0 / 0 / 1 / 2 | 1 / 2 / 2 / 3 | 1 / 2 / 2 / 3 |
| Humanize uncapped precision and recall | 12/43 · 12/12 | 12/43 · 12/12 | 12/43 · 12/12 |
| Backoff affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 |
| Backoff uncapped precision and recall | 32/50 · 32/32 | 32/50 · 32/32 | 32/50 · 32/32 |

Excluding the two directly edited Backoff tests gives 30/48 precision
and 30/30 recall, with the same affected counts at each budget. For
Cachetools and Humanize both populations coincide. All earlier draft
labels remain in force. Across the 192 cases, each arm selects the
same 170 affected and 266 uncertain case/test pairs. The cases
include overlapping projections and controls. These counts measure
preservation within this replay.

Relative to previous, six witnesses change in five cases. Two are
the Cachetools callers. Four cover a first miss, an alias import, a
later hit and a second distinct key. No selected ID changes. The five
new authored positives include a companion edit whose existing resolved
call wins. All 22 selected uncertain controls remain selected. The
rebound export control was already unselected. Relative to shipped,
twelve removals come from prior guarded-typing and initialization
experiments. All affected and uncertain selections survive in every
case and no affected count at any K declines relative to either arm.

## Proof boundary

The [candidate](../../scripts/returned_wrappers.py) starts from one
formatter analysis. It exits for changed file sets, deletions, more
than 28 files or 150,000 source characters per side. It needs a single
candidate re-exported module with a changed nested definition and a
possible setdefault operation, and at most 80 eligible fallbacks.
The string check only screens for work. Eligibility uses source and
graph evidence independently on each side. No repository name, rank,
snapshot hash, test ID or draft label participates.

* [Bindings](../../scripts/wrapper_bindings.py) follows a unique
  explicit child export in an acyclic package, with optional src
  layout. It checks eager siblings, import order, a limited set of
  standard library bindings, class bodies, defaults, key construction
  and the relevant mapping methods. It rejects wildcard bindings,
  shadowing of supported libraries and opaque initialization.
* [Calls](../../scripts/wrapper_calls.py) checks a factory returning
  an inner decorator and the decorator returning the chosen function
  through functools.update_wrapper. It matches the executed locked
  lookup, callback and write blocks structurally. Only a change between
  assignment and setdefault with the supported error handling qualifies.
  Function and package names can vary. Local parameters and several
  implementation details are deliberately constrained.
* The client must bind one explicit application, a local counting
  context manager and fresh storage. Supported callbacks are a simple
  identity function and a checked unittest counter method. For a mixin,
  require every concrete provider in the supported test module to
  yield the same event sequence. Track up to 16 following statements
  with integer keys 0–1,000, no eviction, external mutation or unknown
  branch. Check assertions against the abstract state. A hit alone
  proves no write. Setup alone, a replaced binding, disabled or
  unlocked caching, unknown contents, ambiguous dispatch or incomplete
  evidence leaves the previous recommendation intact.
* Each revision must supply its own factory, decorator, wrapper,
  application, lock constructor, mapping, callback and later calls.
  The two traces must agree on the route and receiver capacities.
  Validate existing imports and lock edges on each side. Add only a
  missing test-to-factory call, with the actual creation and miss
  locations. The wrapper is represented in the proof and evidence
  text. Stable edge IDs, caller direction, revision ranges, scoring
  and ranking use the existing mechanisms. Keep unrelated warnings,
  independent paths and all old graph edges.
* The [replay](../../scripts/evaluate_returned_wrappers.py) rebuilds
  each source index separately outside the timed analysis. It validates
  all retained paths, targets, source spans, edge changes, scores,
  historical report digests and fixed-budget outcomes. In the receipt,
  each case lists candidate witnesses, any removed witnesses, evidence
  edges, the additional proof in both revisions, and two comparisons
  with old and new paths for replacements. Each pool records exact
  picks, uncertain IDs, exits and entries.

The model assumes ordinary standard library behavior, fresh test
instances and enabled assertions. It makes no claim about concurrent
writers, framework plugins, runtime monkeypatching or general decorator
semantics. Reaching an edited operation need not change the test result.

## Search and transfer

The [predeclared protocol](PROTOCOL.md) fixed six tips, 200
first-parent pairs per project at most, and the first eligible pair
within twelve reviews. The [screen](../../scripts/search_returned_wrappers.py)
read Git objects as data. It inspected 86 Retry, 140 Python Memoization,
33 Ratelimit, 200 Backoff, 200 Stamina and 200 Tenacity pairs. Of
859 pairs, 572 lacked an edited package module, 236 lacked a factory
edit, 11 lacked unchanged use, four failed parsing and 20 fell outside
the review bounds. This left 16 leads.

The [candidate freeze](freeze.json) preceded opening the leads. The
first three Retry changes lacked a distinct unchanged reaching and
bypassing pair. The fourth lead, [Backoff](backoff_giveup.json),
qualified. Twelve leads remained unreviewed. The [validation freeze](validation-freeze.json)
pins the ledger, both trees and commit receipts, [MIT license](backoff.LICENSE),
all draft labels and resource sample before ranking. Independent
review is pending. Both trees were inspected as data only.

The fresh pair uses decorator syntax and selects a separate sync or
async retry builder. Its later give-up operation depends on the
exception and retry limit. The new proof recognizes a locked cache
insertion and does not infer retry semantics. All three Backoff
report digests equal
`6dfbcc7ddfa0c1f2984ea07c068190c13391de817b5726e5477dfc5cc3ee4fe2`.
The required fresh affected addition or affected budget gain against
both references is absent. Cachetools and Humanize are regressions.
They cannot satisfy this condition.

## Resources and replay

| Input | Shipped median | Previous median | Candidate median | Over shipped / previous | Maximum RSS bytes, shipped / previous / candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cachetools, 23 files | 317.186 ms | 325.221 ms | 354.265 ms | +11.690% / +8.930% | 69,107,712 / 68,730,880 / 71,958,528 |
| Humanize, 12 files | 291.055 ms | 428.774 ms | 422.561 ms | +45.183% / −1.449% | 71,434,240 / 74,743,808 / 76,365,824 |
| Traitlets, 34 files | 1,469.924 ms | 1,455.940 ms | 1,482.472 ms | +0.854% / +1.822% | 139,591,680 / 143,441,920 / 150,798,336 |

Six measured fresh processes per arm covered all orders after one
discarded warm-up per arm on macOS arm64, Python 3.12.0, seed 11.
Each measured interval includes one analysis and excludes validation
and hashing. RSS is the process maximum sampled just after analysis.
Median caps over shipped and previous were +25% each on Cachetools,
+60% and +10% on Humanize and +10% each on Traitlets. All additional
RSS peaks were within 12 MiB of each reference. Small differences
can reflect local variability. Humanize matches the previous report
and Traitlets produces identical reports in all three engines.

```sh
make evaluate-returned-wrappers
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_returned_wrappers --reverse
.venv/bin/python -m scripts.wrapper_validation
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_returned_wrappers
```

Normal replay needs no network. It compares the original 6,599,542
bytes with SHA-256
`f40043ec2b70909d67ed37916e87bf4dab3163b57ea4f2e1ed5b8c0d3572e818`
and writes `reports/returned-wrappers-v1.json`. The optional
`--mirrors DIR [DIR ...]` validation argument repeats the search
with pinned bare histories named by repository plus .git. The
benchmark prints a new sample without replacing the frozen one.
