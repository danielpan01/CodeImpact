# Fresh real-repository evaluation v7

V7 measures merged CodeImpact `302fbbb57c14ed4c75269dd9cb3c832678badc9e`
on six unseen changes. V6 serves as development and regression data. Before
the first v7 run, the v6 dotenv-values replay matched its frozen result of
150/399 selections, 119 draft false positives and zero false negatives.
[V6 regression result](REAL_EVALUATION_V6.md#dotenv-explicit-file-and-stream-audit)

V7 selects **417/519** definitions with **22 draft true positives, 381 false
positives, zero false negatives, and 102 true negatives**. All 14 uncertain
definitions were selected. On classified definitions in this sample,
precision is 22/403 (5.5%) and recall is 22/22 (100%). Evidence is dominated
by 403 conservative paths and 14 directly changed tests. No selected
recommendation has a resolved-call reason. These counts describe this
purposive sample and its draft labels. Independent review is pending.

## Source and label freeze

The ranked GitHub default-branch history ends at `2025-10-01T00:00:00Z`.
The protocol records the initial queue and reserves, the 60-commit cap,
and the first-two-eligible rule. The selection ledger records 362 ranked
decisions across eight repository prefixes. The three accepted pairs are
MIT licensed in their pinned revisions. Both complete supported Python
trees, Git blob and tree IDs, source SHA-256 hashes, and license texts are
kept with each case. The engine inventory pins 95 reference files and
the exact analysis settings, including `test-files-v3` discovery and the
merged fallback, call, fixture, equality and runtime-import options.
[Protocol](../datasets/real-v7/PROTOCOL.md) · [Candidate decisions](../datasets/real-v7/CANDIDATES.md)
· [Exact source pins](../datasets/real-v7/selection.json) · [Analyzer inventory](../datasets/real-v7/analyzer.json)

All 519 discovered head definitions were labeled from source before
measurement. The before/head discovery counts are 513/519 and no
test-shaped definition in the selected snapshots fell outside the
reference policy. The review pack contains test spans, draft rationales,
and complete Python diffs. It is suitable for a reviewer to read before
seeing the recommendations. Review metadata is draft with both reviewer
and review reference empty. The analyzer reads captured files as data.
[Source-only review](../datasets/real-v7/REVIEW.md) · [Frozen inputs](../datasets/real-v7/frozen-inputs.json)

## First measured result

Conservative counts include mixed paths whose last dependency is an
aggregated module. Direct counts are recommendations whose test itself
changed. Uncertain definitions are excluded from TP, FP, FN and TN.

| Case | Selected | TP | FP | FN | TN | Uncertain selected / total | Conservative | Resolved | Direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parse fractional seconds | 95/95 | 3 | 92 | 0 | 0 | 0/0 | 94 | 0 | 1 |
| parse hyphenated fields | 97/97 | 2 | 95 | 0 | 0 | 0/0 | 95 | 0 | 2 |
| schema named subschema titles | 53/104 | 8 | 45 | 0 | 51 | 0/0 | 47 | 0 | 6 |
| schema null type | 52/103 | 2 | 50 | 0 | 51 | 0/0 | 50 | 0 | 2 |
| zipp in-memory path string | 60/60 | 3 | 50 | 0 | 0 | 7/7 | 59 | 0 | 1 |
| zipp internal path string | 60/60 | 4 | 49 | 0 | 0 | 7/7 | 58 | 0 | 2 |
| **Overall** | **417/519** | **22** | **381** | **0** | **102** | **14/14** | **403** | **0** | **14** |

| Repository | Selected | TP | FP | FN | TN | Uncertain selected / total | Conservative | Resolved | Direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `r1chardj0n3s/parse` | 192/192 | 5 | 187 | 0 | 0 | 0/0 | 189 | 0 | 3 |
| `keleshev/schema` | 105/207 | 10 | 95 | 0 | 102 | 0/0 | 97 | 0 | 8 |
| `jaraco/zipp` | 120/120 | 7 | 99 | 0 | 0 | 14/14 | 117 | 0 | 3 |

`make evaluate-real-v7` replays the complete frozen inputs offline and
validates every recommendation's direction, edge IDs, and revision evidence.
CI runs the same gate, which requires the recorded engine bytes and settings.
The first receipt keeps all selected IDs, scores,
reasons, exact paths, metrics, initial discrepancies, and report hashes.
The separate baseline pins the observed false positives, false negatives,
and selected uncertainties. The replay writes the detailed report to
`reports/real-v7-evaluation.json`. [First-run receipt](../datasets/real-v7/first-run.json)
· [Discrepancy baseline](../datasets/real-v7/baseline.json)

## What the first result exposes

- **parse** selects every definition in both cases. In the fractional
  seconds case, even `test_tz_compare_to_None` is selected via
  `FixedTzOffset → parse.py::<module>`. The comparison stays in timezone
  equality. `test_flexible_time_ms` reads the edited `%f` pattern through
  its literal format, and `test_strftime_strptime_roundtrip` reads it
  through the captured table's generated directive list. Both are real
  dependencies and currently receive conservative evidence. The hyphen
  case also selects all ordinary formats whose field names lack hyphens.
  [Fractional-seconds edit](https://github.com/r1chardj0n3s/parse/commit/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61)
  · [Hyphenated-field edit](https://github.com/r1chardj0n3s/parse/commit/9c9ec7fe886c195a369446ec5f2a57930b627f8a)
- **schema** separates many validation-only tests, with 51 true negatives
  in each case. The remaining conservative paths group callers of
  `json_schema`, including `test_json_schema_array`, whose unnamed list
  reaches neither the named-title assignment nor a literal `None` type.
  [Nested title edit](https://github.com/keleshev/schema/commit/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d)
  · [Null type edit](https://github.com/keleshev/schema/commit/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d)
- **zipp** selects all file-reading and traversal tests. `TestPath.test_read`
  follows import fallback through the overlay in the in-memory case. Its
  evidence ends at the changed test module in the internal-string case.
  The captured overlay assigns `zipfile.Path = zipp.Path`. Explicit `str`
  and `relative_to` dependencies can be audited separately from file reads.
  The measurement and warning tests remain uncertain because their external
  helpers or runtime filters are outside the captured effect proof.
  [In-memory string edit](https://github.com/jaraco/zipp/commit/f7bdf7cc2227b18567378cd859709d44f8179c47)
  · [Internal string edit](https://github.com/jaraco/zipp/commit/c5320cca2c08055e7df17eaf84e025d4aca1c9f2)

## Next bounded analyzer milestone

Start with the single `%f` table-entry edit in `parse_fractional_seconds`.
First prove why the fixed-offset comparison has no table-reading path.
Then trace a bounded literal format through the public parser and prove
which directive keys it reads in each revision. Keep the explicit `%f`
call, the generated-format reader, and the directly added fractional
test as positive controls. Decline on opaque initialization, unknown
formats or table users, and independent evidence. This case puts 92 draft
false positives on the same broad fallback while supplying exact positive
controls and a complete source path. The original v7 result becomes
regression data for any follow-up.
