# Private calls and guarded typing imports

**Keep this candidate offline.** On Humanize the strongest witness for
`tests/test_time.py::test_date_and_delta` changes from a resolved call
at **rank 1, score 83** to a conservative dependency at **rank 18,
score 40**. All 43 selections remain. The four removals are authored
controls. The bounded search found no eligible fresh change, so the
required independent false-positive removal is unmeasured.

[Source trace and protected tests](TRACE.md) ·
[Per-case budgets](BUDGETS.md) · [First 108-case result](first-result.json) ·
[Search protocol](PROTOCOL.md) · [Ledger](search.json) ·
[Review](labels.json) · [Raw resource trials](resources.json)

## What changed

The baseline is the analyzer on merged main at
`039d94b5c0588215b41a0ee3f020a76c6aafdd16`. The previous three gates
first reproduced the original receipts byte for byte. This comparison
isolates one new [candidate](../../scripts/guarded_typing.py).
It replays the 80 prior cases against the shipped analyzer and
verifies each original baseline digest, label and witness. It does
not stack earlier offline filters. Hence the 13 Tomli and 22 Tomli-W
IO recommendations still appear here. The Tomli module assignment
control, 21 affected Mapping tests, 20 NamedTuple tests and all four
affected and five uncertain Termcolor selections retain their evidence.

The first difference on Humanize moves the 17 IDs formerly at ranks
2–18 forward by one position. All other positions are unchanged.
`tests/test_i18n.py::TestActivate.test_en_locale` is now first and is
also draft-unaffected. The first affected test, `tests/test_i18n.py::test_intcomma`,
moves from fifth to fourth. There is no gain or loss at the four
fixed budgets. Affected counts are 0, 0, 1 and 2. Uncapped precision
is 12/43 and recall is 12/12 with either engine.

| Case | ID | Baseline witness | Candidate |
| --- | --- | --- | --- |
| humanize_private | `tests/test_time.py::test_date_and_delta` | `src/humanize/time.py::_date_and_delta`, 83 | Continue to `src/humanize/time.py::<module>`, 40 |
| guard-ordinary | `test_clock.py::test_value` | `clockwork.py::_step`, 81 | Removed |
| guard-direct | `test_clock.py::test_value` | `clockwork.py::_step`, 81 | Removed |
| guard-standard | `test_clock.py::test_value` | `clockwork.py::_step`, 81 | Removed |
| guard-readers | `test_clock.py::test_value` | `clockwork.py::_step`, 82 | Removed |
| guard-mixed | `test_clock.py::test_value` | `clockwork.py::_step`, 81 | `clockwork.py::extra`, 81 |

These are all changes to membership or individual evidence. No ID
was added. The authored call edge is
`e5f457acb6ec95b36f95600b6d067eef9ce460c15a53b66804eed8a059214169`.
The changed return in the mixed control is reached independently
through `e9ff512a6316251b36b8793bedad6cd2497348da4b96ca4e362c356eb0e4ab57`.
All six original paths and both replacements exist on both sides.
The first result stores original `witnesses`, changed `replacements`,
ordered `retained` IDs, `removed` IDs and the union of used
`evidence_edges` with before and after spans. Each arm goes through
the independent report validator. Validation re-indexing and the
separate baseline measurement are outside candidate analysis.

## Proof boundary

The pass-through adapter failed seven tests and passed the conservative
controls. A later probe caught an opaque sibling import. The final
proof rejects it. The [candidate freeze](freeze.json) covers the source,
protocol, authored controls, focused tests, benchmark, historical inputs
and screen before lead review. No case label, repository name, source
digest or measured rank participates in eligibility.

1. Run the analyzer once. Decline changed file sets, removed symbols,
   more than 16 files or 110,000 source characters per side, and more
   than four eligible direct private calls. Only a distance-one resolved
   call present on both sides is considered. The client source must
   be identical. Its AST can be shared. Each revision must independently
   justify the module binding, callable, definition and every call site.
2. Check postponed mode, unshadowed imports, unique module bindings,
   order and guard structure. This candidate handles qualified
   `typing.Any` becoming bare `Any` behind a unique literal false
   TYPE_CHECKING or the standard imported flag. No else branch is
   admitted. Only the Any import or a paired collections.abc Iterable
   and Any move is supported. Check uses before normalizing the two
   supported qualified annotation forms. Compare executable ASTs
   including defaults, parameter kinds and bodies. Reject rebinding,
   runtime reads, unsupported classes, decorators, dynamic access and
   escapes of the tested function. Keep the actual graph and changes.
3. Removal is limited to an isolated two-file module and client with
   simple expressions, no other changed symbol beyond the helper and
   module, and no initialization or metadata dependency in this
   caller. An independently changed second function with a bilateral
   direct call keeps its own resolved witness. Other tests inspecting
   annotations, signatures, module attributes or evaluated hints keep
   their recommendations. A caller combining a call with inspection
   also keeps its original path.
4. A larger package can **only retain the recommendation**. Check its
   child import, initializer, standard date operations, local call
   closure, simple Enum shape and sibling references. Require changed
   sibling imports on both sides and the original module edge. Keep
   the initialization fallback even when the call cannot observe the
   spelling change. Scoring still uses the original distance, precision
   class and capped incoming-source count. Ties use stable symbol IDs.

The package check assumes standard libraries, ordinary package
installation, independent test execution and no ambient instrumentation.
It does not model arbitrary external imports, plugin behavior or
generated code. It never establishes that a package import can be
dropped. The annotation-only diagnostic has no guard move and the
companion diagnostic has no edited helper header. Neither qualifies.

## Transfer and resources

The 44 histories provided 8,136 first-parent pairs. Of those, 4,838
had no edited surviving production file, 2,078 lacked a qualifying
file with postponement on both sides, 1,136 lacked the live/guarded
typing import combination and 84 had no matching private function.
There were **zero structural leads** to take into caller review.
The screen includes unchanged annotation spelling and accepts private
module access without a public export. A regression checks that it
finds both private Any users in Humanize. No extra history or projection
filled the empty slots. The [validation freeze](validation-freeze.json)
pins the ledger, empty transfer labels, control judgments, derived
input hashes, projection code and trials before the first successor
comparison. The labels remain drafts, pending independent review.

| Input | Files and UTF-8 bytes, base → head | Median ms, baseline → candidate | Overhead / limit | Maximum process RSS bytes, baseline → candidate |
| --- | --- | ---: | ---: | ---: |
| Humanize | 12, 92,362 → 92,363 | 284.881 → 325.764 | 14.351% / 20% | 64,684,032 → 66,748,416 |
| Traitlets | 34, 413,958 → 415,612 | 1,440.436 → 1,443.168 | 0.190% / 10% | 136,871,936 → 133,365,760 |

Both pass the additional 12 MiB peak RSS ceiling. On this Mac with
Python 3.12.0 and seed 11, identical imports preceded one warmup and
six alternating fresh process measurements per arm. The large case
kept the same report digest. Replay recomputes the decision from
frozen samples. No protected selection or affected budget slot was
lost in either pool in any case.

## Reproduce

```sh
make evaluate-guarded-typing
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_guarded_typing --reverse
.venv/bin/python -m scripts.guarded_validation
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_guarded_typing
```

The first two commands compare against the same receipt and write
`reports/guarded-typing-v1.json`. The third validates the frozen
screen offline. With optional `--mirrors` directories containing
`<project>.git` bare repositories, it replays every screening decision.
The last command prints fresh timings without replacing the receipt.
