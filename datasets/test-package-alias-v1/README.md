# Postponed typing imports through a test package alias

**Keep the rule offline.** On Tomli the candidate removes the 13
draft false positives. The independent class metadata reader survives
when the assignment changes. Selection, evidence, budget and resource
checks pass. The search yielded **zero eligible validation changes**.
Fresh transfer is unmeasured. The first result cannot support promotion.

[Tomli trace and proof](TRACE.md) · [Search protocol](PROTOCOL.md) ·
[Decision ledger](search.json) · [Draft control labels](labels.json) ·
[First 80-case result](first-result.json) · [Raw trials](resources.json)

## Experiment

Started on clean merged main at `ccd461850542694334496d098747b58a8265ca9a`.
Before edits, the postponed-import, annotation-impact and evidence-priority
replays reproduced their original bytes. Tomli now counts as regression
data. The new comparison uses the shipped analyzer as baseline and
isolates the four-hop rule. The [earlier three-hop experiment](../postponed-imports-v1/README.md)
remains separate. Its 22 Tomli-W IO removals get no credit here.

The protocol preceded history screening. Against the pass-through
adapter nine tests failed and two passed. Additional probes found
unprotected string annotations, another exception attribute write and
an external metadata read. The [candidate freeze](freeze.json) pins
the final implementation, source fixtures, tests, benchmark, search
code, settings and historical inputs before inspecting the leads.
The [validation freeze](validation-freeze.json) pins that freeze, the
full screening record, excluded control, draft judgments and cost
measurements before running the successor comparison. Independent
review is pending. Measurements did not change the candidate.

## What the search established

Across 24 unrelated histories, 4,684 consecutive first-parent pairs
met the date and depth window. Of those, 3,439 had no child edit in
scope, 658 lacked postponement on both sides, 523 lacked the typing
delta, and 60 lacked a matching surviving definition. Four structural
leads needed manual review. None re-exported the edited function
from its package in either revision. Three also exceeded 120 tests.
Both validation slots remain empty.

| Project and pair | Head | Focal function | Tests per side |
| --- | --- | --- | ---: |
| Humanize 45 | [13f71a36](https://github.com/python-humanize/humanize/commit/13f71a36deb0d0f46e7c53fdbf48ef2f5f603913) | `time._date_and_delta` | 43 |
| attrs 109 | [74007f67](https://github.com/python-attrs/attrs/commit/74007f67d203f902e88bdecba169786bf44a8aa2) | `_make._compile_and_eval` | 623 |
| packaging 31 | [4b015117](https://github.com/pypa/packaging/commit/4b015117d76b6e4f86e8d58bbfd02e5ed2da3238) | `markers._normalize_extra_values` | 385 |
| watchdog 70 | [2872c7e4](https://github.com/gorakhargosh/watchdog/commit/2872c7e4983b826a38d76c7dfc162653fcd5cd23) | `watchmedo.argument` | 130 |

### Separate preservation check

After the empty search and before measurement, the [control plan](CONTROL.md)
retained the only in-limit lead. Humanize is excluded from transfer.
The [capture](humanize_private.json) pairs
`c6455cfee2eef8c4ee2ed2f3b91613251046df7a` with
`13f71a36deb0d0f46e7c53fdbf48ef2f5f603913`.
Copyright 2010–2020 Jason Moiron and Contributors, [MIT](humanize.LICENSE).
Both sides include 12 Python files (92,362 → 92,363 bytes), raw commits,
full recursive trees, source hashes, license and build/test configuration.
Hatch generates `_version.py` per `pyproject.toml:56`. Assume the normal
built package. No generated file was supplied to the analyzer.

* The test initializer is empty. `tests/test_time.py:70,73` calls the
  private helper on the time module. Its body at base 65–87 and head
  67–87 is unchanged after removing the immediate hints. The new
  `Any` binding at 20 is behind a false guard. No test evaluates it.
  The resolved call still ranks first in both reports.
* The companion edit moves `import re` from `number.py:6` into
  `intcomma` at head 168 and `scientific` at 434. The affected draft
  tests include finite number formatting, metric fallback, localized
  separators and multi-year duration rows through `time.py:220,601`.
  The guard in `i18n` remains false. The changed typing names in
  `lists` and `number` have no observed metadata consumer.
* All 43 unchanged definitions remain selected with identical evidence,
  including 12 draft positives. The other 31 remain false positives.
  The first ten include two affected definitions. This case tests
  conservative behavior on a mixed edit. It cannot prove a fresh
  exclusion through a test alias.

## Decisions and exact picks

The [first measurement](first-result.json) stores the baseline
`witnesses` by stable ID. The replay requires identical score, reason,
revision, order and edge IDs for every retained witness. The
`evidence_edges` map contains before and after locations. `proof`
includes the actual called member, source sites, exception assignment
and recursive sibling edges for every removed ID. `removed`, `retained`
and `added` are exact ID lists. Each strategy is validated against
both source indexes. No graph edges, changed symbols, removed symbols
or public report fields change. Only the selected test IDs and related
counts narrow. Canonical analyzer hashes exclude elapsed time.

Each of the 80 cases has an unchanged and a whole-head population.
The report includes ranking order, affected and uncertain picks,
unused slots, misses, precision and recall at K=1, 3, 5 and 10 plus
the uncapped result. Identical strategy results are stored as `both`.
Uncertain selections occupy slots and are excluded from precision
and recall. Each table cell gives precision then recall. A dash means
an empty denominator. Both populations match except for Termcolor.

| Pair | K=1 | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- |
| Tomli typing, baseline | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| Tomli typing, candidate | — · — | — · — | — · — | — · — |
| Tomli assignment control, both | 0/1 · 0/1 | 0/3 · 0/1 | 0/5 · 0/1 | 1/10 · 1/1 |
| Tomli-W IO, both | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| Tomli-W Mapping, both | 1/1 · 1/21 | 3/3 · 3/21 | 5/5 · 5/21 | 9/10 · 9/21 |
| Tomli-W future mode, both | 1/1 · 1/20 | 3/3 · 3/20 | 5/5 · 5/20 | 10/10 · 10/20 |
| RGB unchanged, both | — · 0/2 | 0/1 · 0/2 | 1/2 · 1/2 | 2/3 · 2/2 |
| RGB whole head, both | 1/1 · 1/4 | 2/2 · 2/4 | 2/3 · 2/4 | 4/5 · 4/4 |
| Humanize control, both | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 2/10 · 2/12 |

All 21 draft-affected Mapping tests reach changed body checks.
The independent NamedTuple mode effect protects 20. Termcolor keeps
all four affected and five uncertain selections. Its uncertain counts
are 1, 2, 3 and 5 among unchanged tests and 0, 1, 2 and 5 on the full
head. Across 73 authored fixtures, all ten affected and 195 uncertain
selections survive and 20 unaffected selections leave. No case lost an
affected slot at a fixed budget.

## Cost and replay

The [resource harness](../../scripts/benchmark_package_alias.py) used
macOS arm64 and Python 3.12.0 with seed 11. Each engine and input had
one warmup with path validation followed by six fresh processes in
alternating order. Both engines load the same modules. Timing covers
one analysis and any proof. Peak process RSS includes interpreter and
inputs. Local samples are observations, not general capacity figures.

| Case | Median ms baseline → candidate | Overhead / limit | Maximum RSS MiB baseline → candidate |
| --- | ---: | ---: | ---: |
| Tomli, 12 files per side | 216.659 → 242.988 | +12.152% / 20% | 59.97 → 58.06 |
| Traitlets, 34 files per side | 1,475.228 → 1,476.579 | +0.092% / 10% | 129.75 → 131.25 |

The additional RSS allowance was 12 MiB each. Both passed. Traitlets
exits before parsing the alias chain and retains its original hash.
The replay recomputes the decision from frozen raw samples. New live
timings go to stdout.

```sh
make evaluate-test-package-alias
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_package_alias --reverse
cmp datasets/test-package-alias-v1/first-result.json reports/test-package-alias-v1.json
.venv/bin/python -m scripts.search_package_alias
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_package_alias
```

Optional `--mirrors /path/to/mirrors` on the search command repeats
all history screens and the four export and discovery checks using
local bare repositories named `<project>.git`. Normal replay is offline.
All upstream sources were inspected as data, with no checkout, import,
installation or execution.
