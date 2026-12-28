# Meridian v1 · Guarded calls and uncertain observations

[All 45 IDs and bilateral paths](extras.json) · [Original draft](../prism-v1/EXTRAS.md) · [Inference](../../scripts/meridian_cut.py) · [Independent reconstruction](../../scripts/meridian_cut_check.py) · [Controls](../../tests/test_meridian_cut.py)

A resolved call can be correct even when the changed operation cannot run.
In the **previous 28 projects**, 17 of the 38 unchanged extra picks have
resolved evidence. Eleven more end at a test module and ten at a production
module. Among the seven selected uncertainties, three have resolved evidence
and four end at test modules. No uncertain judgment was changed. The eighth
uncertain definition in 159 was already outside the queue.

These are retrospective source judgments from the first Prism draft, pending
human review. The counts below apply the guard rule alone to Prism combined.
They exclude new calls, reranking and prospective results. Each case is
filtered by population before applying the budget.

| Pool | Cutoff | Prism TP / FP | Guard TP / FP | Uncertain picks |
| --- | ---: | ---: | ---: | ---: |
| Unchanged | 1 | 13 / 6 | 14 / 5 | 0 |
| Unchanged | 3 | 31 / 15 | 31 / 14 | 3 |
| Unchanged | 5 | 44 / 23 | 44 / 22 | 4 |
| Unchanged | 10 | 63 / 35 | 63 / 34 | 7 |
| Unchanged | All | 67 / 38 | 67 / 35 | 7 |
| Whole head | 1 | 16 / 5 | 17 / 4 | 0 |
| Whole head | 3 | 40 / 13 | 40 / 12 | 2 |
| Whole head | 5 | 53 / 21 | 53 / 20 | 3 |
| Whole head | 10 | 75 / 35 | 75 / 34 | 6 |
| Whole head | All | 81 / 38 | 81 / 35 | 7 |

The uncapped unchanged queue shrinks from 112 to 109 of 241. Classified
precision rises from 67/105 (63.81%) to 67/102 (65.69%). Recall remains
67/116 (57.76%). F1 rises from 60.63% to 61.47%. No affected, uncertain or
unclassified pick was lost. At one slot, an already recommended typed
setter advances to first place. This is a budget benefit. There is no new
uncapped affected selection from this rule.

## Three exclusions across two projects

| ID | Prism rank, whole / unchanged | Reason |
| --- | ---: | --- |
| `tests/test_setctime.py::test_timestamp_exceeds_lower_bound` | 12 / 11 | The supplied integer converts to 0. |
| `tests/test_setctime.py::test_timestamp_exceeds_upper_bound` | 13 / 12 | Binary64 multiplication and addition give 18,446,744,073,709,551,616, the excluded upper endpoint. |
| `tests/test_jsoncli.py::test_set_value` | 1 / 1 | The four calls all omit the type. Both setter branches forward the same default. |

**[008 · win32-setctime](../prism-v1/screen/prism_008.json).** The tests at
45–50 and 61–66 move to 54–59 and 70–75. In both snapshots the import
at line 6 resolves one ordinary function. Platform declarations at 3–36
are unchanged. Lack of platform support stops execution at 45–46. Even when
the platform and temporary path work, conversion at 49 and rejection at
51–52 precede the file flags at 58. The added directory test at head 22–27
has a deferred body without decoration. Neither caller observes its binding.
The tunneling test remains uncertain because recreation must preserve the
original timestamp before its call. No native library was loaded.

**[277 · jsonwiz](../prism-v1/screen/prism_277.json).** Lines 42, 45, 48
and 52 pass a copied literal container and omit the last parameter. The
default at provider line 19 is `None`. Either write at 42 or 44 forwards
that unchanged argument. Earlier failures can stop progress. Neither
assignment can enter the Boolean branch at 88, whose body changes at
89 → 89–96. The typed sibling at 55–68 passes the matching string on
line 64. Its call remains selected. The separate main guard stays inactive
when the package is imported.

## Proof boundary

A common argument must exclude the only edited production statement in both
revisions. There is one top-level provider and one test module, optionally
accompanied by unchanged packaging metadata. Ordinary isolated pytest entry
and standard CPython 3.12 behavior apply, including binary64 arithmetic.
No implicit plugin, alternate importer, prior test contamination, tracing,
installation, process launch or native success is presumed. The runner
receipts must authenticate both trees. Configuration, competing setup,
possible pytest entry points, unverified files, alias escapes, metadata
observation, rebinding and unresolved calls prevent withdrawal.

Inference walks all consumer calls and checks parameter stability across
the optional relay. The checker separately rebuilds the namespace, runner
and supplier of each argument, locates the claimed edit and compares the
rest of the syntax after masking it. The original graph must match every
reachable edge and source interval. Two calls can share one line interval.
Their separate byte columns remain in the certificate. A file may parse
even when an unreachable statement such as a stray `break` would prevent
import. A restricted statement grammar excludes those cases. Both passes
parse inert data and share only static vocabulary, syntax primitives and
serialization. Neither uses review judgments.

The search caps callers at 32 among 128 tests, Python files at three per
revision, parameters at 12, consumer sites at eight, relay sites at four
and selector depth at 12. Up to eight intervening assignments may follow a
range rejection before the edit. The inherited 150,000-character,
30,000-node and 32-event bounds still apply. The direct numeric and
forwarded selector forms each have one real example project. Only their
shared guard mechanism has evidence in two development projects.

## Remaining 35 extras and seven selected uncertainties

| Prism case | Extra / uncertain | Why the recommendation stays |
| --- | ---: | --- |
| 008 | 0 / 1 | File tunneling and the earlier timestamp assertion remain uncertain. |
| 068 | 1 / 0 | Markdown registration and new parametrization require framing callback delivery separately from construction. |
| 071 | 1 / 0 | Both trees list `libgen_api/setup.cfg` without captured bytes. The short query suggests rejection, but the shared object and companion test also need isolation. |
| 165 | 6 / 0 | An eager companion import, frame inspection, file access and delayed destructor effects remain open. |
| 166 | 6 / 0 | Bound arithmetic operators, exception dispatch and separate module-level test execution require more than constructor reach. |
| 257 | 9 / 0 | Nested encoding, reordered decoder tags, wildcard publication and shelf setup require distinct proofs. |
| 270 | 0 / 2 | Neither tokenizer delivery nor a sufficiently long word is established. |
| 278 | 0 / 4 | The wrapper is called by its outer owner. Independent collection of each nested ID is unproven. |
| 299 | 2 / 0 | Metadata and explicit normal mode suggest bypasses. Wrapper setup, shared mode and additional module edits remain open. |
| 306 | 4 / 0 | Encoding differs from parsing. Package initialization, imports and inherited fields remain unresolved. |
| 310 | 4 / 0 | The parsers request no launcher fixture. Configuration and independent initialization effects remain open. |
| 320 | 2 / 0 | The event lacks the activating key. Decorator capture, logging, shared state and fake clients still need closure. |

## Reproduce locally

```sh
.venv/bin/python -m pytest --no-cov tests/test_meridian_cut.py
.venv/bin/python -m scripts.meridian_cut_inventory --check
.venv/bin/python -m scripts.meridian_cut_inventory > reports/meridian-guard-review.json
```

The [inventory builder](../../scripts/meridian_cut_inventory.py) authenticates
the frozen panel, replays the isolated rule and checks each withdrawal
before joining source judgments. Each record preserves the original witness,
rank, test spans, alternative edge IDs by revision and the first open
question or verified decision. Case-level edge rows contain caller, kind,
dependency, base sites and head sites. Supporting ranges contain path,
base and head, with null for an addition. The runner flag describes
receipt authentication only. It does not certify runner behavior.
