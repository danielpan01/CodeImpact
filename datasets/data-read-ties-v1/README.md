# When does an import tie cost a reader a slot?

**Only the controlled Trendspyg change loses a budget slot this way.**
Eight incidental imports precede the reader at score 50. The reader
misses at K = 1, 3 and 5 and enters at rank 9. This is one observation
across five predeclared changes. The [protocol](PROTOCOL.md) requires
recurrence on two distinct changes to recommend a ranking change.
Keep the current scoring and stable-ID ordering.

[Exact picks, affected misses and source lines](BUDGETS.md) ·
[First result with all denominators and cutoff causes](first-result.json) ·
[Replay implementation](../../scripts/evaluate_data_read_ties.py)

## Population and measurement

The audit uses merged CodeImpact `dec48dd0c987c87d73a1a8bc5c3bc6d6d9035e80`.
Trendspyg, Multidict, ULID and sqlparse informed analyzer development.
Pyproject-hooks informed a prior source audit. All five are regression
data. The same pinned labels apply throughout. They remain source drafts
with independent review pending. No upstream test or program was run.

The primary ranking includes every unchanged recommendation in each
change, with uncertain and unreviewed entries competing for slots.
Each cell gives **precision · recall**. Precision divides affected picks
by classified picks. Recall divides them by all eligible affected drafts,
including tests with no recommendation. An empty denominator would give
`null`. Every budget filled, and no unreviewed test reached the first ten.

| Population | K = 1 | K = 3 | K = 5 | K = 10 |
| --- | --- | --- | --- | --- |
| Trendspyg | 0/1 · 0/1 | 0/3 · 0/1 | 0/5 · 0/1 | 1/10 · 1/1 |
| Multidict | 1/1 · 1/1 | 1/3 · 1/1 | 1/5 · 1/1 | 1/8 · 1/1 |
| ULID unchanged, either pair | 1/1 · 1/5 | 3/3 · 3/5 | 5/5 · 5/5 | 5/8 · 5/5 |
| sqlparse lexer only | 1/1 · 1/19 | 3/3 · 3/19 | 5/5 · 5/19 | 10/10 · 10/19 |
| pyproject-hooks | 1/1 · 1/21 | 3/3 · 3/21 | 5/5 · 5/21 | 9/10 · 9/21 |
| ULID full, complete head | 1/1 · 1/18 | 2/3 · 2/18 | 4/5 · 4/18 | 8/10 · 8/18 |
| ULID production only, complete head | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 5/8 · 5/8 |

Only Multidict and ULID have uncertain top-ten picks, two each at K = 10
in the views with precision denominator eight. ULID's complete full head
has ten directly edited picks at K = 10. The last two rows are sensitivity
checks on the same change. Multidict's full and production-only snapshots
are identical.

| Unchanged population | Selected / eligible | Affected selected / total | Unaffected selected | Uncertain selected / total | Unreviewed selected / total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trendspyg | 160/359 | 1/1 | 159 | 0/0 | 0/0 |
| Multidict | 332/354 | 1/1 | 327 | 4/5 | 0/0 |
| ULID | 192/192 | 5/5 | 184 | 3/3 | 0/0 |
| sqlparse | 272/272 | 19/19 | 1 | 7/7 | 245/245 |
| pyproject-hooks | 15/28 | 13/21 | 1 | 1/2 | 0/0 |

## Evidence audit

A proven read here means that the retained edge identifies the specific
changed data at its use site. The application still classifies those
`module` paths as conservative. A matching draft or an edge to a test's
own module supplies no such proof. The diagnostic removes nothing from
the ranking. For each reader it counts only reviewed unaffected direct
imports of the **same** target at the same score, ahead in stable-ID
order. A loss requires the reader's rank minus that count to fit the
budget. Higher scores alone, other equal-score competitors, and missing
paths are counted separately.

### Trendspyg — one tie loss across three cutoffs

The [controlled pair](../trendspyg-membership-v1/README.md) holds head
code and tests fixed except for the four root exports. In both snapshots
`tests/test_monitor.py:12,223–226` binds the package and checks an
attribute before each membership assertion. The [loop proof](../export-loop-v1/README.md)
links line 226 to `trendspyg/__init__.py` (1–105 → 1–109). Line 35
imports the monitor functions before line 73 binds the list. The first
membership check for `watch_google_trends_rss` would stop the base loop.
The head can check all four names. The failing read still counts.

All 16 other score-50 edges are direct named imports of the root in
both revisions. The audit checks the import inside the test span, the
preceding explicit package binding, the defining function and the
absence of export-list reads and wildcard imports in the audited files.
In particular, the following operations consume bound attributes without
enumerating the root list.

| Ranks | Import sites in both snapshots | Source route |
| --- | --- | --- |
| 1–6 | `tests/test_async_mocked.py` lines 18, 24, 35, 44, 79, 67 | Callable checks, invalid geo and format, and signature inspection. Root lines 43–48 bind RSS functions from `rss_downloader.py:354–971`. |
| 7–8 | `tests/test_explore.py` lines 315, 281 | The local alias `fn` is checked with `callable`. Root lines 28–32 import the two definitions at `explore.py:464–523,526–593`. |
| 10–17 | `tests/test_rss_downloader.py` lines 727, 689, 706, 638, 650, 664, 619, 593 | Cache access and RSS calls. Root lines 66–70 bind helpers in `utils.py:171–188`. The cache and downloaded data are distinct from the export list. |

Only the first eight affect the reader's rank. Omitting those eight
gives diagnostic rank 1. The actual first pick remains
`tests/test_async_mocked.py::TestAsyncImportError.test_async_function_exists`.
The other 143 selected tests have score 40.

### Multidict — no import at the reader's score

The [two literal fixture values](../export-membership-v1/README.md)
from `tests/conftest.py:79–86` reach `tests/test_multidict.py:70`.
The tuple at `multidict/__init__.py:13–23` moves to 14–24 and changes
order. Both strings remain members. The edge to the package (1–59 →
1–60) scores 50. Every other selection scores 40. The first bypass,
`tests/test_abc.py:11–15`, uses the named imports at 3–8 for inheritance
checks. Its two-edge path goes through the test module. The circular
import tests at ranks 6 and 7 retain their uncertain labels.

### ULID — higher scores and an additional missing read witness

In both projections [four resolved calls](../module-fixture-v1/README.md)
to `ulid/api/api.py::Api.new` (51–63 → 51–62) score 84. The fixture
sites at `tests/test_api_package.py:131,139` and the direct calls at
`tests/test_bugs.py:49,60` take ranks 1–4. Their internal ties are
between affected callers. The [provider reader](../export-list-v1/README.md)
at `tests/test_providers_package.py:16` checks the type of the list
bound at `ulid/providers/__init__.py:14` → 15. Adding `MICROSECOND`
changes the contents and preserves the type. Its score of 50 has no
ties. The default and monotonic checks at 30 and 37 use provider
instances. The API test at `tests/test_api_package.py:69` reads an API
list. Their score-40 paths reach the root through the test modules.

The complete full head adds 19 direct edits scoring 90. They push
the four calls to 20–23 and the read to 24. The provider interface
assertion at line 23 is itself edited at rank 15. In the production-only
projection that assertion still compares the original list against the
changed export. Its score-40 path ends at the **root** via the import at
line 7. It lacks a provider-list read edge and ranks 153rd. The other
two extra affected base definitions call `mock_api.new()` at
`tests/test_api_api.py:62,71`. They rank 13th and 12th on generic root
evidence. These three tests are outside the common unchanged population.
Their weak evidence cannot establish a tie involving a proven read.

### sqlparse — readers competing with readers

The [expanded review](../joined-sql-v1/README.md) covers 27 of 272 tests.
The [ordered lexer scan](../lexer-rule-v1/README.md) attempts the new GO
rule at `sqlparse/keywords.py:81` through `lexer.py:131–137`. The head
rejects the first word at that rule. The base has no such row. Fourteen
score-50 read edges are consequently head-only. All fourteen are affected
drafts. The four outside ten are `test_split_simple`, `test_split_stream`,
`test_split_unicode_parsestream` and `test_tokenize_simple`.

The five other affected drafts have both-revision fallback paths from
`parse` or `split` through module imports to the table. Their score is 1
with 87 higher scores apiece. The [source review](../split-registration-v1/review.json)
includes DECLARE, DROP, an earlier CREATE match followed by another
word, and two parameterized tests. They lack the specific rule witness.
The seven file-backed cases stay uncertain. All 245 unreviewed tests
keep their slots in the competition.

### pyproject-hooks — absent paths and incidental test-module evidence

The [child-process audit](../../docs/FIXED_BUDGET_RANKING.md#child-process-audit-of-the-wheel-requirements-fallback)
identifies the unproved external context and installed script identity.
All eight affected `tests/test_hook_fallbacks.py` tests lack any
recommendation. All 15 unchanged selections instead reach
`tests/test_call_hooks.py::<module>` in both snapshots at score 50.
The edited test is excluded from that ranking. Even the mocked runner
at base 174–185 and head 175–186 gets that fallback at rank 7. It never
forwards the request to the child. The other nine top-ten picks agree
with the drafts without proving child dispatch. The four additional
affected tests at ranks 11–14 lose an equal-score contest between test
module paths. None of those ties involves an import and a proven read.

## Replay

Run `make evaluate-data-read-ties` offline after project setup. For
reversed snapshot order use
`PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_data_read_ties --reverse`.
The gate verifies source and label pins, re-indexes typed sites on each
side and checks each stable report against its earlier receipt. Only
`stats.elapsed_ms` is omitted from the stable analyzer report hash.
It checks the complete audit hash and budget tables before writing
`reports/data-read-ties-v1.json`.

In that report, look up a test in `cases → case → witnesses`. Follow
its ordered `evidence_edges` IDs into the case's edge table for both
site lists, endpoints and evidence text. Direct edits have
`direct_spans`. Each view contains the full `ranked_ids` order.
For any affected recommendation the first `higher` entries outrank
its score and the following `equal_ahead` entries precede it at that
score. Each cutoff lists all misses, their causes and the subset with
only broad fallback evidence. No application report format changed.
