# Explicit formatter exports and reached operations

**Keep the rule offline.** The first two Humanize picks now reach the
moved regex import. The preceding first pick checks short intervals
and falls to third. On the fresh Cachetools change all three engines
produce the same 22 recommendations in the same order, including the
two affected public callers at ranks 18 and 20. No fresh affected
selection or ranking gain was observed. All preservation and resource
checks passed. The application and report schema are unchanged.

[Source and displacement audit](TRACE.md) · [Exact picks](PICKS.md) ·
[Per-case precision and recall](BUDGETS.md) · [First result](first-result.json) ·
[Protocol](PROTOCOL.md) · [History screen](search.json) ·
[Drafts](labels.json) · [Raw resource trials](resources.json)

## First measurement

Starting on merged main `04fbbbce3d080294f34920c5e66796ea43d71c8d`,
the initialization, guarded-typing and test-package-alias reports matched
their saved bytes before edits. The successor replays all 134 initialization
cases, adds 22 authored pairs and one fresh pair. It compares the shipped
analyzer and the previous offline result separately. No change in an
earlier filter counts as a gain for this rule.

| Full Humanize change | Shipped | Initialization | Formatter |
| --- | ---: | ---: | ---: |
| Rank of `test_intcomma` in test_i18n | 5 | 2 | 1 |
| Rank of `test_naturaldelta` in test_i18n | 8 | 5 | 2 |
| Rank of `test_i18n` | 4 | 1 | 3 |
| Affected at 1 / 3 / 5 / 10 | 0 / 0 / 1 / 2 | 0 / 1 / 2 / 3 | 1 / 2 / 2 / 3 |
| Uncapped precision | 12/43 | 12/43 | 12/43 |
| Uncapped recall | 12/12 | 12/12 | 12/12 |

Only the two formatter witnesses change on the full pair relative to
initialization. Their scores rise from 40 to 83 and 73. The other 41
witnesses match. The prior changes to the private helper and two
locale tests still place them at ranks 16, 38 and 39. The full data
and both companion projections gain the same two calls. Neither the
annotation-only nor the guard-only projection gains a call. The
[trace](TRACE.md) includes every real displacement at the four budgets.

There are **16** incremental replacements in ten cases. Ten are in the
new controls. The seven controls with new paths cover a direct member,
a package alias, an exported alias imported under another name, a changed
string prefix, integer forwarding, an asymmetric branch and a companion
edit. In the asymmetric case only the independent direct caller qualifies.
In the companion case the short input reaches the edited literal return
and the large one reaches the forwarded edit. A separate direct dependency
on marker keeps its existing resolved path. All 12 affected and 14
uncertain authored selections in the new cases survive.

Relative to the previous result there are **zero** additions and
removals. Relative to shipped the only removals are inherited from the
[guarded](../guarded-typing-v1/README.md) and
[initialization](../initialization-impact-v1/README.md) studies.
Termcolor retains four affected and five uncertain selections. The
Tomli-W Mapping and Tomli NamedTuple cases retain 21 and 20 affected
selections. The earlier 22 Tomli-W and 13 Tomli annotation-only false
positives remain. No protected selection or affected slot count declines
in either pool of any case.

## What the proof covers

The candidate calls the preceding offline analyzer once. Its cheap
exit requires the same file set, no deleted symbols, at most 16 files
and 110,000 source characters per revision, at most 80 qualifying
fallbacks and a changed definition. Selection, direct edits and existing
resolved paths stay intact. No ID, rank, project name, source digest
or label decides eligibility.

* [Bindings](../../scripts/formatter_bindings.py) checks a single root
  package, optional src layout, explicit immediate-child exports and
  aliases, unique definitions and acyclic sibling imports independently
  in each revision. Supported initialization includes literals, simple
  definitions, a small standard import list, false typing guards, a
  bounded power table, pair constructors, a unit enum and the preceding
  translation-provider proof. A missing generated version import needs
  the corresponding captured Hatch declaration. The harness supplies
  the original build records to the unchanged package and its projections.
* For an unchanged client, require a unique unshadowed import and the
  first unconditional numeric call of an undecorated, parameterless
  test. A single assignment can bind its argument. Nonnegative integer
  products are capped at 2⁴⁵. Unknown values, rebinding, opaque setup
  or incomplete imports decline the proof.
* [Operations](../../scripts/formatter_operations.py) recognizes a
  literal prefix return, substitution on integer text, a quotient with
  an early return and the specific finite-number and default-duration
  control flow explained in the trace. It checks active statements,
  defaults, enclosing bindings, separator reads and plural formatting
  before claiming the reached operation. An unchanged operation on a
  short branch cannot borrow a changed return from another branch.
  A moved regex binding requires the executed substitution on each
  side. Line movement alone does not qualify.
* [Evidence](../../scripts/formatter_exports.py) requires the same
  definition route and a changed reached operation in both source
  traces. Each import hop and any forwarded call must exist with the
  expected spans in each revision. Only missing public call edges are
  added, with the standard ID, typed evidence and ordering. Existing
  edges remain. Only the matching unresolved-call warnings leave.
  The existing call distance and capped incoming-source formula applies.
  Unsupported paths keep their earlier evidence.
* [Replay](../../scripts/evaluate_formatter_exports.py) rebuilds the
  source index for every arm and side, including the public sites and
  target spans on the successor. It checks the graph extension, previous
  report digests, unchanged witnesses, fixed budgets and resource results.
  The extra validation passes run outside the candidate. Paths show
  static dependencies under the documented assumptions. They do not
  predict assertion failures.

## Transfer and cost

The [protocol](PROTOCOL.md) froze the search order, stopping rule and
budgets before screening. We read the 44 pinned bare histories as data.
Of 8,136 pairs, 6,135 lacked an edited immediate child and 1,899 lacked
a changed exported body. Another 29 lacked an unchanged caller and 28
exceeded the review population. The source screen had 45 leads. The
[implementation freeze](freeze.json) preceded opening them. The first
lead was eligible, so 44 received no manual review or measurement.
The only prior references to the selected commit were search ledgers.
The [validation freeze](validation-freeze.json) pins the full
[Git capture](cachetools_locked.json), both license receipts, draft
labels and search decisions before any holdout ranking. Independent
review is pending.

All engines recover ten of ten affected Cachetools tests uncapped.
At the four budgets they recover **1, 3, 5 and 8**. Two bypasses precede
the locked callers. A 23-file package with a decorator factory and
subsequent wrapper invocation falls outside the proof. The next useful
question is which returned wrapper a later call enters and whether the
cache lookup misses. Increasing the file bound cannot prove that route.

| Input | Shipped median | Previous median | Candidate median | Over shipped / previous | Peak RSS bytes, shipped / previous / candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Humanize, 12 files | 306.087 ms | 381.152 ms | 450.831 ms | +47.288% / +18.281% | 71,811,072 / 76,447,744 / 76,955,648 |
| Traitlets, 34 files | 1,750.220 ms | 1,608.877 ms | 1,639.341 ms | −6.335% / +1.894% | 149,618,688 / 143,966,208 / 143,065,088 |

Six fresh-process trials per arm used all arm orders after a discarded
warm-up. Timing includes the full candidate analysis. Source revalidation
and hashing are outside the interval. Maximum process RSS was sampled
immediately after analysis. Limits are +50% and +20% on Humanize,
+10% on Traitlets and 12 MiB additional peak RSS against either reference.
Humanize has little timing margin. The lower median against shipped on
Traitlets is local timing variability. Its three report digests match.

## Offline commands

```sh
make evaluate-formatter-exports
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_formatter_exports --reverse
.venv/bin/python -m scripts.formatter_validation
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_formatter_exports
```

The gate checks the original 5,721,996 bytes against SHA-256
`1dc8030e549b29ad81666f8ebbfe629dee7a8288103d215942fb2732b254d1e6`
and writes a copy to `reports/formatter-exports-v1.json`. The benchmark
prints a new local sample without replacing the resource receipt.
The optional validation argument `--mirrors DIR [DIR ...]` repeats
the source screen against local bare mirrors named for the repository
with a .git suffix. Normal replay uses only the frozen inputs.
