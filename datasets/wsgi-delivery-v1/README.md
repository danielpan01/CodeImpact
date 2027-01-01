# Milestone 111 · Which application received the request?

**Offline development evidence on the two Relay populations.** Ten
conditional recoveries in one project. No new selections on the other
19 projects or any of the 596 earlier changes. No removals, reranking,
promotion or new repository sample. All labels remain source drafts
pending human review.

[Study plan](PLAN.md) · [Comparison receipt](receipt.json) ·
[Panel by project](PANEL.md) · [Prior web errors](../relay-fresh-v1/WEB.md) ·
[Relay delivery contract](../relay-v1/DELIVERY.md)

## Reproduction

Use the CodeImpact development environment with Python 3.12 and the
locked dependencies. No network access is required during evaluation.
The first run on a clean checkout may reconstruct older ignored reports.

```sh
make test-wsgi
make evaluate-wsgi
make verify-wsgi
.venv/bin/python -m scripts.evaluate_wsgi --case relay_063
make benchmark-wsgi
```

`reports/wsgi-delivery-v1/report.json` has the complete results.
Each `cases` entry records the head inventory through its labels, direct
IDs, all five full orders, missed affected IDs, additions and losses,
first refusals and earlier exclusions. Remove direct IDs for the unchanged
pool, then take the requested prefix within each change. The full
`proofs` records refer to paths in the authenticated parent snapshots.
`scores` gives pooled and per-project tables, including the historical
groups. For example, inspect `panel → pooled → unchanged/5/enabled`.
The second source review is kept separately under `alternate`.
A case lookup verifies the full comparison hash before reading the row.

## Spewe · a constructor reached before dispatch

[Source and provenance](../relay-fresh-v1/screen/relay_063.json) ·
[Original decisions](../relay-fresh-v1/first/relay_063.json) ·
[Change](https://github.com/josuebrunel/spewe/commit/0b57e9b533da098a22b9813a42f4b2eaf9865398)

Base `566051ca3b6aaa4cd56d80c8fc4f1d9ed09e5438` and head
`0b57e9b533da098a22b9813a42f4b2eaf9865398` have the same ten
callers and first requests. The prior operation search reported
`dynamic attribute name` for all 15 tests. The status table populates
attributes on a separate instance via `setattr` at `spewe/http.py:46`.
Relay's delivery rules for a Pyramid execution policy and Django
authentication never activate here. This successor checks the ownership
and limited effects of startup writes separately from request execution.

1. The test requests `app`. In `tests/conftest.py:1–10`, an ordinary
   pytest fixture returns WebTest's `TestApp(testapp)`. The import at
   line 5 follows `tests/myapp/__init__.py:3` to `tests/myapp/views.py:1,5`.
   The allocation there is the specific `Spewe()` from the package root.
2. `spewe/__init__.py:32–38` initializes fresh route and template lists.
   The decorators in the views module register handlers. There is no
   inference of route selection or execution from that registration.
3. Under synchronous WebTest delivery, `Spewe.__call__:40–43` stores the
   environment and response starter, then constructs `Request(env)`
   using the binding imported at line 28. The first construction precedes
   the second construction and routing on line 44. Even a 404 can get here.
4. `spewe/http.py:69–85` reads the environment and parses the query
   string. GET belongs to the literal sequence at line 31. POST takes
   the other arm and needs both helpers at lines 95–102 and 104–118
   in the base (96–103 and 105–119 in the head). The populated form supplies ordinary text fields,
   no uploaded files and a seekable byte stream. Empty POST remains open.
5. Both reach `Request.__init__`'s assignment to `self.headers`.
   The base RHS filters the environment by key. The head wraps the same
   dictionary items in a list and `wsgiref.headers.Headers` imported
   at line 28. Full assignment coordinates are `[88,8,88,91]` and
   `[88,8,89,95]` respectively, with one-based lines, zero-based
   UTF-8 byte columns and exclusive ends.

All IDs below use the prefix `tests/test_app.py::`. Ranks start after
the four retained fallbacks. The line is the first sufficient witness
in **both** snapshots.

| Rank | Definition | Line | First request |
| ---: | --- | ---: | --- |
| 5 | `test_404` | 13 | GET / |
| 6 | `test_app_absent_template` | 70 | GET /notemplate/ |
| 7 | `test_form_submission` | 37 | URL-encoded POST /login |
| 8 | `test_form_submission_with_file` | 51 | GET /users/ followed by eight literal abcd groups and /notes/ |
| 9 | `test_json_payload` | 77 | GET /api/users/ |
| 10 | `test_none_response` | 9 | GET /none/ |
| 11 | `test_response_as_str` | 29 | GET /index |
| 12 | `test_response_default_headers` | 21 | GET /index |
| 13 | `test_url_argument_parsing` | 60 | GET /users/120u12a/ |
| 14 | `test_url_qs_parsing` | 65 | GET /index/?user=Cartman&from=Southpark |

The producer stops at the first witness. It makes no claim about later
HTML form discovery, file uploads, JSON posts, assertions, response
status or test outcomes. `test_405_method_not_allowed` at line 17
has no proven form payload. It stays unselected and uncertain in the
primary review. The alternative labels remain unchanged too.

`tests/test_app.py::test_response_redirect` constructs redirect responses
directly. `tests/test_template.py::test_condition`, `::test_iteration`
and `::test_variables` have a module path via `spewe/exceptions.py`.
All four retain their original conservative evidence. None supplies
the client-to-request path. Spewe thus goes from 0 TP / 4 FP / 10 FN
to 10 TP / 4 FP / 0 FN, with no change to its uncertain definition.

## Proof boundary

The [producer](../../scripts/wsgi_delivery.py) consumes snapshots, runner
evidence and eligible test IDs. It traces a straight-line prefix from the
test through a local or fixture-held client, aliases, a particular application
allocation and up to three ordinary method delegations. It checks path and
method guards and the operations before a single changed constructor field
write. Both sides must succeed. An edit to another statement, a deletion
or a second AST change closes this adapter.

The [checker](../../scripts/wsgi_recheck.py) parses new trees, erases the
candidate RHS difference temporarily on its private tree and checks that
this explains the complete structural delta. It locates the first send
and fixture return independently, rebuilds local values, resolves the
allocation and imports, walks bound calls and re-evaluates the relevant
guards. The rebuilt record must agree on every field, including caller,
allocation and client sites, form digest, source and settings digests,
phase order, syntax, operation, spans and assumptions. Each path follows
caller to dependency. The independent walk shares the [syntax and input
checks](../../scripts/wsgi_sources.py) and [primitive effect rules](../../scripts/wsgi_contract.py)
for startup, assignments, form parsing and expressions. Errors in those
shared assumptions remain a common risk. This is programmatic checking,
with no independent label adjudication.

Relay's complete-tree, blob and runner checks precede a proof. The
experiment assumes successful isolated pytest collection, prepend imports,
ordinary unpatched Python bindings and compatible external dependencies.
[WebTest request semantics](https://docs.pylonsproject.org/projects/webtest/en/latest/api.html)
and legacy [CGI query and form parsing](https://github.com/python/cpython/blob/v3.6.15/Lib/cgi.py#L674-L687)
are conditional contracts. The captures do not establish the installed
runtime. No analyzed package was installed, imported or run.

Limits include 128 files per revision, 1,500,000 combined source characters,
100,000 AST nodes per side, 256 candidate definitions, 12 import/alias
steps, fewer than 24 local bindings per prefix, 120 proof sites per side,
32 registered functions, 16 populated text fields and 256-character local
URLs. A syntactic screen skips projects without a WebTest marker before
parsing. Inheritance, dynamic lookup, ambiguous setup, unproved alias
escape, shared mutable guard state, unverified decorators, asynchronous
work, opaque factories and unsupported branches cannot justify an addition.
All existing recommendations keep their relative order. Direct edits,
earlier withdrawals and vetoes remain outside the addition set.

## Development comparison

Unchanged definitions, primary draft, no cap. U gives uncertain picks
out of all uncertain definitions. Both U and unclassified picks consume a
slot and stay outside classified rates. No unclassified picks here.
Reduction is the share of eligible definitions left unselected.

| Engine | Picks | TP | FP | FN | TN | U | Precision | Recall | F1 | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Shipped | 93 | 44 | 49 | 46 | 92 | 0/3 | 47.31% | 48.89% | 48.09% | 60.26% |
| Compass 104 | 94 | 45 | 49 | 45 | 92 | 0/3 | 47.87% | 50.00% | 48.91% | 59.83% |
| Relay 110 | 94 | 45 | 49 | 45 | 92 | 0/3 | 47.87% | 50.00% | 48.91% | 59.83% |
| 111 disabled | 94 | 45 | 49 | 45 | 92 | 0/3 | 47.87% | 50.00% | 48.91% | 59.83% |
| 111 enabled | 104 | 55 | 49 | 35 | 92 | 0/3 | 52.88% | 61.11% | 56.70% | 55.56% |

Additional affected selections at budgets 1, 3, 5, 10 and all are
0, 0, 1, 6 and 10 respectively against Relay. No change in the
incumbent prefix, extra false positives or protected losses at any cut.
The improvement in precision comes entirely from the added affected
picks. Reviewers still see all 49 prior extras. Web recall goes from
10/40 to 20/40 with 12 extras and 15 true negatives. Excluding Spewe
leaves identical orders on the other 19 projects. Including direct
edits, the new order selects 110/240, with 61 TP, 49 FP, 35 FN and 92 TN.

The second frozen draft moves from 43/50/47/92 to 53/50/37/92 in
TP/FP/FN/TN order. One of its two uncertain definitions is selected by
each engine. Precision and recall under this review rise from 46.24%
and 47.78% to 51.46% and 58.89%. No reclassification was made.

Of 140 unselected unchanged definitions before the rule, ten gained
proofs, 114 lacked a WebTest marker and 15 in Pyramid Services stopped
at an unsupported startup binding (a built-in object allocation on
line 7). The remaining empty POST lacks a parsing guarantee. These
are adapter limits. The underlying mechanisms of the 35 residual
misses include request service access, session lookup, middleware,
before-hooks and non-web framework calls. See the [decision ledger](PANEL.md)
and the original [project analysis](../relay-fresh-v1/WEB.md).

### Earlier changes, unchanged and uncapped

The following values apply equally to Relay, disabled and enabled.
No ranks changed on either pool or any budget in these 596 changes.

| Group | Cases | Selected / tests | TP | FP | FN | TN | U | Precision | Recall | F1 | Reduction |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| History | 560 | 2635/4117 | 1475 | 743 | 53 | 1378 | 417/468 | 66.50% | 96.53% | 78.75% | 36.00% |
| Vantage | 24 | 157/250 | 89 | 68 | 7 | 86 | 0/0 | 56.69% | 92.71% | 70.36% | 37.20% |
| Compass | 12 | 67/96 | 49 | 18 | 0 | 29 | 0/0 | 73.13% | 100.00% | 84.48% | 30.21% |

### Authored checks and freeze

[Generator](../../scripts/wsgi_campaign.py) · [Manifest](freeze.json) ·
[Reservation](reserved.started) · [Original result](reserved.json)

Each product contains 544 distinct pairs with 48 arrivals and 496
negative controls. Four fixture or local layouts cross direct versus
delegated callbacks, three request spellings and two allocation styles.
A missing send is included once per otherwise identical source. The
reserved product changes identifiers, package and directory layout,
client import style and four hazards. It uses the same bounded language.

The development product passed. Before measuring the reserved set,
the implementation, tests, study plan, receipt, archived parent pins,
generator and transitive imports were frozen. The first reserved
observation matched all 544 expectations. Seed 73 with reversed files
reproduced its full digest. No post-result tuning. These controls test
regressions and cannot establish independent repository transfer.

### Performance design

In a development profile over all 15 Spewe tests, repeated structural
hashes accounted for 2,532 calls and repeated registration for 42.
Reusing immutable AST digests and initialization facts separately
per walk and revision reduced these counts to 328 and four. Both
versions emitted the same ten proof records, with canonical digest
`576554a7ff1978289cd84ca564b718aa0242c1ac576fd412b92c65da1fc1edc7`.
No source is cached across requests. The verifier reparses both sides.

The [diagnostic](../../scripts/benchmark_wsgi.py) runs the archived
Relay decision stage, then the new stage including its checker when
enabled. It compares every output with the sealed parent and the
successor report after timing. Each workload uses one validating
warm-up per arm followed by six fresh processes per arm, alternating
which goes first. Seed 11. Inputs are prepared before timing, with
receipt loading, prior engines, interpreter startup, final signatures
and serialization outside the interval. Peak RSS includes process
startup and inputs. Separate active and complete-panel results prevent
the screen on unrelated projects from hiding active proof cost.

### Observed cost and decision

[First diagnostic, all 28 observations including warm-ups](timing.json).
Python 3.12.0 on macOS arm64. Wall and CPU times are medians in ms,
RSS is maximum MiB. The panel row measures **all 20** changes together.
The active row is a separate measurement of Spewe alone.

| Workload | Relay wall | 111 wall | Difference | Relay CPU | 111 CPU | Relay RSS | 111 RSS | Extra RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Panel | 580.941 | 704.198 | +123.257 (+21.22%) | 575.923 | 696.739 | 112.578 | 113.625 | 1.047 |
| Active | 24.595 | 148.849 | +124.254 (+505.20%) | 24.398 | 147.572 | 90.578 | 92.969 | 2.391 |

Tests and replay workers had finished before this run. The one-minute
load average was 9.11 at the start and 6.65 at the end. The host was
not controlled for background work. The two absolute increments are
close, pointing to the active constructor and callback proof as the
main cost. This comparison has different workloads and boundaries
from the [original resource gates](../relay-v1/PERFORMANCE.md).
Neither the low additional RSS here nor the improvement in draft
recall clears those gates. The original +25%, +20%, +10% and +12 MiB
limits for python-aioretry, Riprova, Traitlets and maximum additional
peak respectively remain in force.

**Continue offline evaluation.** The rule warrants testing on
independent applications with different wiring and verified runtime
assumptions. It has just one positive development repository,
no independent human adjudication, no new prospective comparison and
a substantial active cost. No promotion. Keep route delivery, response
navigation and retrospective relabeling outside this result. The next
accuracy question is how to prove a registered request service is first
accessed on a specific receiver, starting with the nine Pyramid Services
misses. Registration alone cannot settle it.
