# Safe lifecycle proofs and pytest configuration

**Offline only.** All three documented generic proof defects now have
negative tests. The successor recovered three draft affected tests and
strengthened four more on one development project. The [first six new
projects](FRESH.md) tied every comparator. No production integration is
recommended. These judgments are drafts, pending independent human review.

[Decision rule](RELEASE.md) · [Safety](SAFETY.md) · [Post-freeze findings](REVIEW.md) ·
[Runner policy](CONFIG.md) ·
[Setup proof](SETUP.md) · [Results by repository and budget](RESULTS.md) ·
[Every changed ID and miss](CHANGES.md) ·
[Preparation profile](OPTIMIZATION.md) · [Resource trial](PERFORMANCE.md)

The first execution is preserved, including two later findings in
authored examples. The independent audit vetoes an unverified async driver
and invalid imported class construction. All 14 measured positive
certificates pass this additional check.

The first trial passed the timing and memory limits against all 13
comparators. Worst median overhead was 21.332% on python-aioretry,
17.378% on Riprova and 0.474% on Traitlets. Maximum additional peak RSS
was 8.25 MiB. Load varied on the shared machine. The first fresh result
failed the strict affected-count gain requirement and the two authored
counterexamples independently block release.

## What changed

The execution layer consumes snapshots and authenticated supplemental
inputs. Labels, sample membership and prior rankings used for measurement
stay in the study layer. The overlay preserves the frozen lifecycle engine
as a separately reproducible comparator. It only revisits generic positive
certificates and the specific runner barrier. Earlier exclusions and
independent precise recommendations are protected.

1. Bind a double-underscore field using the method's declaring class.
   Keep allocation identity separate. Reject collisions and uncertain owners.
2. Derive fixture precedence from explicit requests, autouse activation and
   dependencies. Only established inert siblings can commute. Returning a
   callable and invoking it are separate steps.
3. Locate one changed literal on each side. Record evaluation guards for
   Boolean and conditional operands, plus exact UTF-8 byte coordinates.
   Starting a statement cannot certify a skipped operand.
4. For a previously blocked caller, authenticate the pytest contract,
   inventory both trees and check every test directory independently.
   Report eligibility separately from delivery.
5. Reconstruct the accepted trace, then check the projected graph against
   source. A rejected generic proof can fall back to an independent target
   or the original conservative pick. No fallback is newly excluded.

## Development

All 454 earlier cases count as development. The comparison below uses
unchanged definitions, uncapped. The classified precision denominator is
TP + FP, and recall uses all 1,127 draft affected definitions. Each arm
also selects 396 uncertain and zero unclassified tests.

| Engine | TP | FP | FN | TN | Precision | Recall | TP at 1 / 3 / 5 / 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Shipped | 978 | 813 | 149 | 739 | 54.61% | 86.78% | 147 / 243 / 316 / 465 |
| Receiver | 1,040 | 751 | 87 | 801 | 58.07% | 92.28% | 160 / 271 / 355 / 511 |
| Semantic | 1,042 | 640 | 85 | 912 | 61.95% | 92.46% | 162 / 275 / 357 / 513 |
| Lifecycle v1 | 1,091 | 621 | 36 | 931 | 63.73% | 96.81% | 164 / 280 / 369 / 535 |
| Safety | 1,091 | 621 | 36 | 931 | 63.73% | 96.81% | 164 / 280 / 369 / 535 |
| Configuration | 1,091 | 621 | 36 | 931 | 63.73% | 96.81% | 164 / 280 / 369 / 535 |
| Combined | 1,094 | 621 | 33 | 931 | 63.79% | 97.07% | 164 / 280 / 370 / 538 |

With direct edits, lifecycle v1 has 1,280 TP, 621 FP, 37 FN and 931 TN.
Combined has 1,283 TP, 621 FP, 34 FN, 931 TN and 397 uncertain picks.
Without the nested pytest project, unchanged TP rises from 1,051 to 1,054,
FP stays 621, FN drops from 36 to 33 and TN stays 928. The previous
28-project panel moves from 99 to 102 TP with 72 FP and 24 remaining FN.
There are no strict precision wins against lifecycle v1. The precision
ratio rises because more affected tests are selected.

No affected-count reduction occurred at any cutoff against any reference.
No protected uncapped pick was lost. All seven historical generic proofs
survived at the expression level. No inherited veto was restored and no
retained precise dependency was weakened. Existing scores can reflect
fan-in. The published ranking preserves the previous order and appends
new tests by stable ID. Nothing moved out of a budget against lifecycle v1.

## Where the runner gate led

On development data the barrier appeared on 335 definitions in 44 files
across 21 captures. The new eligibility test admits 107 definitions in
13 files. On the prospective panel, 48 more definitions in seven files
across five captures reached that gate. None passed it. Of the
23 targeted misses, three now have complete dependencies and 20 stop
later. Eligibility alone changes no picks. The configuration arm requires
agreement of the old generic trace and the new safety check. Combined
also permits the separately documented setup argument.

* **[Collector](../lifecycle-flow-v1/screen/life_collector.json)**.
  In both revisions pytest.ini line 2 excludes .git, .tox and tmp*.
  The directory tests matches none. tox.ini supplies no pytest table.
  Direct pytest is the scenario, with no tox execution. The class inherits
  BaseTestCase through tests/__init__.py. The setup on lines 8–10 calls
  the inherited patch helper, which constructs a replacement, skips the
  empty-keyword branch, registers cleanup and starts the existing urlopen
  patch. All seven methods then reach the changed argument at line 10.
  The base expression spans bytes [69,85) and the head [69,86).
  This proves the companion setup edit. It proves nothing about successful
  parsing at elasticmetrics/http.py line 100. The three constructor tests
  can reach setup without requesting JSON.
* **[Fields](../lifecycle-flow-v1/screen/life_fields.json)**.
  No active base pytest table. Head setup.cfg lines 5–7 add native
  tracebacks and result reporting. The first generic expression check
  rejects the switch on serializer line 146 from
  `[f for f in dataclass_fields]` to `list(dataclass_fields)`. A broader witness would also have to justify Django settings,
  setup and environment initialization at tests/__init__.py lines 9–12,
  SimpleTestCase delivery and DRF field assembly into the call at line 122.
  Those external contracts are unavailable for all 17 affected omissions.
* **[Feed](../lifecycle-flow-v1/screen/life_feed.json)**.
  setup.cfg lines 5–7 enable verbosity and DEBUG live logging on both
  sides. The generic resolver cannot establish the edited nested argument
  or deferred filter. TestDownload.setUpClass requests the first result on
  line 11. On both sides Search.results delegates to a Client at line 525.
  The external session is created at 575, before the islice at 607.
  Iteration would build the URL and parse the first page at 610–611,
  then delegate to the private request method at 658. Neither successful
  construction nor that traversal is established. The header at
  arxiv/__init__.py line 692 would be evaluated before any response.
  Logging can affect execution and a successful response is not the
  prerequisite for that particular argument. All three remain missed.

## Reproduce

Run from the repository root with the project's pinned development environment.
The [receipt](pins.json) fixes the four materialized hashes, implementation
freeze, prospective observation and first trial. The [verification anchor](../../scripts/verify_safe_runner.py)
is separate from the pre-prediction freeze. For a source-only review of a
prospective case, run `.venv/bin/python -m scripts.safescreen_study --review safe_encode`.
All eight local combinations of seeds 11 and 73, forward and reversed
input order, and cold and prepared analysis matched the [recorded
digests](../../docs/VALIDATION.md#safe-runner-sha-256-receipts) and
the offline decision. Each run verifies the first timing receipt.

```sh
make evaluate-lifecycle-flow
make evaluate-safe-runner
make audit-safe-runner
make verify-safe-runner-determinism
make compare-safe-runner CASE=life_collector POOL=unchanged BUDGET=5
make compare-safe-runner CASE=life_collector TEST=tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_init_uses_es_port_by_default
make compare-safe-runner CASE=life_feed TEST=tests/test_download.py::TestDownload.test_download_from_query
make compare-safe-runner CASE=safe_encode
.venv/bin/pytest --no-cov -o addopts= tests/test_safe*.py
make profile-safe-runner
make benchmark-safe-runner OUTPUT=reports/another-uncached-run.json
```

The last command is optional, expensive and requires a new filename and
a quiet host. It never replaces the first observation. The inspection
command reads hash-checked local JSON and does not emit a dashboard
import. It needs the materialized predecessor for historical test details.
The existing comparison reader, exports and production schema are unchanged.

| Materialized under reports/ | How to inspect |
| --- | --- |
| safe-runner-v1.json | All orders, draft labels, categories by arm, candidate witnesses, edge ranges, decisions, bilateral sites and path policy per file. The sealed lifecycle report supplies earlier witnesses. |
| safe-runner-picks-v1.json | Per case, look up pool, cutoff and arm in lookup, then use that index in views. Differences compare each reference to combined, plus lifecycle to both ablations. Equal cells have no delta entry. |
| safe-runner-audit-v1.json | Protected selections, added and removed IDs, retained evidence changes, rank moves, unresolved IDs and runner decisions. |
| safe-runner-summary-v1.json | Per-repository and panel counts, denominator-aware micro results, macro means and budgets. Authored, control and derived cases remain in panels but do not count as independent repositories. |
