# What does a Python test actually call?

[CodeImpact](../README.md) · [Study](../datasets/prism-v1/README.md) ·
[Explore the comparison](DASHBOARD_REVIEW.md#prism-comparisons)

A method called `test_invalid_license_plate` supplies seven letters.
Does it reach a changed HTTP header? The name suggests an early exit.
The validator accepts that string. A call to the exported class method can
therefore enter a scraper and construct the headers **before** it receives
a network result. A neighboring test calls only the validator.

That distinction motivated Prism, an offline successor to
[Horizon](HORIZON_CASE_STUDY.md). It tests whether more precise Python
binding, argument and execution-order facts improve a test review queue.
The new evidence helped on familiar code. It changed no recommendations
on 28 additional projects. Adversarial review also found five unsafe
decisions. **Keep this candidate offline.**

## A path needs a receiver, a value and an execution point

Horizon found 87 of 119 unchanged definitions judged affected in its
last panel. Four projects had empty queues containing 25 of the 32
misses. Every earlier alternative tied on the same 25 projects. Another
project had two owners of `sockslib` in each revision. Removing a file
or silently resolving an import one way would have changed the experiment.

Prism checks module identities on both sides before scoring. It preserves
the reference graph, follows caller-to-dependency direction, and uses
the complete draft labels only for evaluation. New inference sees source,
graph facts, input receipts and the preceding order. It never sees draft
judgments. A missing prerequisite stops the corresponding proof.

```mermaid
flowchart LR
    B[Base snapshot] --> BI[Base bindings and effects]
    H[Head snapshot] --> HI[Head bindings and effects]
    BI --> C[Proposed witnesses]
    HI --> C
    B --> V[Independent source reconstruction]
    H --> V
    R[Runner and entry point receipts] --> V
    C --> V
    V --> P[Offline projections]
    O[Frozen Horizon orders] --> P
    P --> M[Budget and protection checks]
    L[Draft labels] --> M
    A[Adversarial review and resource trial] --> G[Release decision]
    M --> G
```

[Binding events](../scripts/prism_events.py) record a revision, an owner,
a source span, the old and new value and preceding events. Resolving an
import can write to a parent package. Consider this authored shape.

```python
# shop/__init__.py
from .catalog import Shelf
# shop/helpers.py
from . import Shelf  # an existing name could already satisfy this request
# consumer.py
from shop import Shelf, helpers
```

An existing attribute alone can satisfy that relative import. In the
hazardous variant, `helpers` explicitly loads `shop.Shelf` instead. Python
publishes that module on its parent, replacing the class. Processing the
whole from-list before copying values into the consumer changes which
object `Shelf` denotes. Calling a module cannot establish a constructor
path. [The producer](../scripts/prism_events.py) processes publication
events. [The checker](../scripts/prism_guard.py) reconstructs the suspended
lookups directly, without consulting those events.

A [prefix search](../scripts/prism_reach.py) binds finite arguments,
tracks explicit invocation and evaluates only a small supported prefix.
The [second pass](../scripts/prism_reach_check.py) independently consumes
the claimed steps against the two sources. It checks receiver identity,
argument slots, early exits, order and the first changed statement.
A certificate ends at entry to an operation. Whether a comparison changes
value, the remainder of the function succeeds or the test fails is unknown.

The [process model](../scripts/prism_process.py) and its
[checker](../scripts/prism_process_check.py) parse launch arguments and
project entry metadata as inert text. They never run a child command from
an analyzed source. The [withdrawal analysis](../scripts/prism_cut.py)
requires both revisions to account for every competing path. Its
[checker](../scripts/prism_cut_check.py) independently reconstructs
consumers, eager behavior, argument guards and unchanged syntax outside
the proposed edit. Both rely on the documented [bounded vocabulary and
assumptions](../datasets/prism-v1/CONTRACTS.md).

## What the safety tests caught

The successor preserves and replays Horizon's [six rejection cases](../datasets/horizon-v1/REVIEW.md).
Its [strict controls](../scripts/check_prism.py) make the following
distinctions at the actual selection boundary.

| Risk | Required behavior on the original control |
| --- | --- |
| Class-private names | `__role` and `_T__role` can refer to one local in class T. Decline the unsafe withdrawal. |
| Source reads | A helper can observe the edited Python file without asking for an annotation object. Retain the original selection. |
| Transitive package writes | Implicit publication can replace an exported class. Reject the new invocation. |
| Whole from-list | Resolve the later child load before final binding. A child module is recorded as a module. |
| Literal expansion | Both passes bind the same finite string operands. Unsupported unpacking has no certificate. |
| Absent runner evidence | Missing, hollow or mismatched captures cannot justify a withdrawal or a driver dependency. |

The older Atlas collision stays protected. Pre-freeze probes also exposed
dotted imports, eager initialization, monkeypatching of file enumeration,
manual calls to parameterized consumers and invalid reuse across source
changes. [Tests](../tests/test_prism_safety.py) exercise one-sided failures,
reordered inputs and altered facts. The model has finite budgets and
allows abstention, including on ambiguous discovery and lifecycle effects.

Agreement of two implementations does not guarantee that their shared
premises cover Python. After freezing, independent agents demonstrated
[five additional contradictions](../datasets/prism-v1/REVIEW.md). A cached
path spelling can redirect a source read. A new function can be observed by
assigning to one of its attributes without ever calling it. A metaclass
descriptor and a TestCase instance field can each take precedence over a
method. A file beside an explicitly launched script can shadow a library.
Both the producer and checker accepted these examples. One withdrawal was
inherited. One withdrawal and three additions were new. These authored
examples are release vetoes outside the draft panel. All measured
recommendations and labels remain frozen.

## What changed in development

The following comparisons use **uncapped unchanged definitions**. TP, FP
and FN refer to draft source judgments. Uncertain selections stay in the
queue and outside classified precision. The 25-project subset belongs to
the 508 supported development changes.

| Panel and projection | TP / FP / FN / TN | Precision | Recall | F1 | Accuracy |
| --- | --- | ---: | ---: | ---: | ---: |
| 508 · shipped | 1112 / 911 / 233 / 934 | 54.97% | 82.68% | 66.03% | 64.14% |
| 508 · Horizon combined | 1296 / 694 / 49 / 1151 | 65.13% | 96.36% | 77.72% | 76.71% |
| 508 · Prism combined | 1315 / 688 / 30 / 1157 | 65.65% | 97.77% | 78.55% | 77.49% |
| 25 · Horizon | 87 / 45 / 32 / 103 | 65.91% | 73.11% | 69.32% | 71.16% |
| 25 · Prism source | 87 / 39 / 32 / 109 | 69.05% | 73.11% | 71.02% | 73.41% |
| 25 · Prism combined | 106 / 39 / 13 / 109 | 73.10% | 89.08% | 80.30% | 80.52% |

All 19 additions on the last development panel depend on explicit
assumptions. Each narrower scenario has positive development evidence
in just one real project. Their shared use of package forwarding or
local process delivery occurs in two projects each. The isolated prefix
pass added no selections. The [queue analysis](../datasets/prism-v1/QUEUES.md)
gives every caller and first unresolved step.

| Project | Recovered | What must happen first |
| --- | ---: | --- |
| pandance | 5 | Known columns survive input validation and reach the memory estimate. |
| dmr.py | 8 | An ordinary HTTP session starts. Async cases additionally need the explicit loop to drive the coroutine. |
| rustimport | 4 | A source-relative script starts and registers the changed subparser before parsing. |
| pytest-bisect-tests | 2 | A fixture parameter supplies an invoked callable and the installed entry point matches the capture. Pipe setup must succeed. |

![DMR conditional evidence in the local comparison viewer](screenshots/prism/recovery.png)

The six [withdrawals](../datasets/prism-v1/PRECISION.md) include five
conservative companion-test recommendations from srt_equalizer. The default
`greedy` method excludes the punctuation branch in both revisions.
An unrelated file loader cannot reach that splitter. A separate Django
mockingbird helper is actually called, but the supplied empty list triggers
the length guard before the changed iteration. Another affected caller
still reaches the edit. The original paths and argument values remain
inspectable after withdrawal. CDI lifetime dispatch and SphinxConfig plugin
prerequisites are examples among the 39 draft extras retained.

![Removed subtitle recommendation with both revision sites](screenshots/prism/withdrawal.png)

The combined projection lost no previously protected selection, no precise
witness and no affected count at a protected budget. Relative to Horizon
combined, the source projection omits 61 inherited conditional affected
selections across eight development cases. Relative to Horizon source
it removes only the six draft extras. The [metrics](../datasets/prism-v1/METRICS.md)
separate coverage gained by moving a cutoff from genuinely new paths.

## A prediction-blind transfer check

The [source protocol](../datasets/prism-v1/screen/PROTOCOL.md) fixed 450
project slots. Screening considered 13,212 revision pairs. A reaching test
and an independent bypass were required. The [selected panel](../datasets/prism-v1/FRESH.md)
has 14 general and 14 enriched changes. All 28 supported both module layouts.
Two agents made independent draft judgments before prediction, agreeing on
253 of 256 definitions and all 56 nominated controls. No human adjudication
or runtime outcome is implied. The first observation was reserved before
prediction. No subsequent finding informed the measured rules.

| New projects · unchanged | TP / FP / FN / TN | Precision | Recall | F1 | Accuracy | Empty |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| General | 41 / 16 / 26 / 43 | 71.93% | 61.19% | 66.13% | 66.67% | 7 |
| Enriched | 26 / 22 / 23 / 36 | 54.17% | 53.06% | 53.61% | 57.94% | 2 |
| All 28 | 67 / 38 / 49 / 79 | 63.81% | 57.76% | 60.63% | 62.66% | 9 |

Shipped, Horizon and Prism have identical uncapped membership here.
Among 241 unchanged definitions, seven of eight uncertain tests were
selected. Reviewing the three disagreements as uncertain instead would
leave 46 misses and 59.29% recall. Neither draft shows a gain. The paired
project bootstrap change against Horizon is zero throughout. This purposive
sample cannot establish how often similar changes occur in the wild.

**Why did transfer fail?** A shared receiver or fixture is only one part
of a feasible proof. Of the [49 misses](../datasets/prism-v1/MISSES.md),
13 encounter package or setup restrictions. For another 27, a sufficient
blocker is the shape of the first changed statement. Nine more need method
resolution outside the supported entry shape. These are source diagnoses.
The recorded search stop can be coarser. Among the [38 extras](../datasets/prism-v1/EXTRAS.md)
there are 17 resolved calls and 21 conservative dependencies. Simply
promoting resolved calls would leave real operation-level errors.

## Cost and release decision

Inference and verification own separate indexes. Prepared verification
can amortize repeated syntax work within a revision and entry. It cannot
reuse a decision, share inference's live objects or infer a base binding
from head. The [performance report](../datasets/prism-v1/PERFORMANCE.md)
separates active-path diagnostics, validation and signatures from the
17-engine cold trial. See the [local check ledger](../datasets/prism-v1/CHECKS.md)
for the exact environment and replay commands.

The first Riprova schedule measured 181.221 ms shipped, 217.691 ms for
Horizon and 217.747 ms for Prism. The last value exceeds the 20% cap by
0.282 ms. The 38-file input already exceeds Prism's proof-search limit,
so this cost is visible even without a new witness. Earlier graph and
syntax work dominates the comparison. The 0.057 ms difference between
Prism and Horizon is too small to attribute reliably. The other timing
gates and every peak-memory comparison passed.

Neither the strict common-point gain nor the two-project prospective
requirement passed. The 80% precision and recall target remains unmet on
new projects. The safety veto alone also blocks promotion. The [next
milestone](BUILD_PLAN.md#next-decisions-after-prism) should first address
observable bindings, receiver precedence and launch ownership. Then seek
ordinary call paths across multiple projects before introducing more
library contracts. Preserve this entire panel for regression and use a
new source frame for the next prospective result.
