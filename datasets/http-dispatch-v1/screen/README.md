# Source selection and review

The [protocol](PROTOCOL.md) and [ordered tips](frame.json) were fixed
before opening Stage A. The frame has 54 distinct public Python projects.
There are 18 HTTP clients or middleware projects, 18 SDKs or service
clients, and 18 workers or retry utilities. Each stage interleaves
the three families. Repository metadata came from GitHub's default branch
and repository search records. Searches included HTTP retries, SDK
backoff, service integrations and retry decorators, plus named clients.
Descriptions, license IDs, project size and history length informed the
purposive sample. No source content or recommendation informed the order.
This does not estimate the prevalence of retry patterns across Python.

The frozen frame excludes forks known to GitHub, archives, repeated tips
and names found case-insensitively in earlier CodeImpact records. A second
check compares Git history and exact operation-provider syntax, including
the earlier policy-transfer HTTP providers. An exact AST comparison can
miss rewrites and a bounded history check can miss old common ancestry.
Review of actual retry ownership remains necessary.

## Stage A

[Decisions](group-a/search.json) · [traces](group-a/TRACE.md) ·
[definition labels](group-a/labels.json) · [operation annotations](group-a/operations.json)
· [input manifest](group-a/freeze.json)

All 18 pins were available. Of 722 pairs, 481 had no qualifying edit,
112 lacked a root license, 91 fell outside the review-size range, two
exceeded input limits and two lacked sufficient unchanged definitions.
Of 34 leads, 11 were reviewed. Seven failed source review and four
qualified. Two further leads in A01 and two in A06 were skipped after
acceptance, and the remaining 19 were beyond stage capacity. Ten
projects hit the lead limit, one the history bound, and seven reached
the root. The sample has three HTTP implementations and one retry
utility. No SDK passed within the review budget.

| Case | Python files | Python bytes | Discovered | Outside discovery | Direct | Unchanged affected | Unchanged unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tornado_status | 7 → 7 | 12,487 → 13,679 | 12 → 13 | 0 → 0 | 2 | 11 | 0 | 0 |
| resilient_delay | 10 → 10 | 9,006 → 10,100 | 3 → 3 | 0 → 0 | 0 | 3 | 0 | 0 |
| rtry_context | 12 → 12 | 37,266 → 39,856 | 88 → 98 | 0 → 0 | 15 | 50 | 33 | 0 |
| reqstorm_rounds | 8 → 18 | 28,683 → 88,829 | 34 → 84 | 0 → 0 | 50 | 34 | 0 | 0 |

A separate pass through the captured ASTs reconciled 198 head definitions
with their ranges and direct-edit flags. It checked that the 11 unchanged
Tornado definitions split into five client setup and six function calls,
the three Resilient tests exercise policy or circuit setup, and the 34
unchanged Reqstorm tests split into 24 ordinary fetches, three direct
streams and seven legacy calls with edited server setup. The 83 unchanged
rtry tests include nine timed retries, 22 direct contexts, 19 invoked
decorators, 32 untimed or rejected cases and one wrapper metadata check.
Only rtry contributes unchanged unaffected labels. These are single-agent
draft judgments. No independent human review was performed.

## Stage B

[Decisions](group-b/search.json) · [traces](group-b/TRACE.md) ·
[definition labels](group-b/labels.json) · [operation annotations](group-b/operations.json)
· [input manifest](group-b/freeze.json) · [manifest digest](group-b.sha256)

All 36 pins were available. The [candidate freeze](../freeze.json)
preceded source access. Of 1,867 first-parent pairs, 1,264 had no
qualifying edit, 285 fell outside the review-size range, 114 exceeded
input limits, 99 lacked a root license, 57 had a parse error and three
lacked sufficient unchanged definitions. Of 45 mechanical leads, 17 were
reviewed, 11 failed source review and six qualified. Seven additional
leads belonged to accepted projects and 21 followed the stage limit.
Fifteen projects hit the lead limit, seven the history bound and 14 the
root. The accepted changes cover three SDKs or integrations, two worker
or retry utilities and one HTTP client.

| Case | Python files | Python bytes | Discovered | Outside discovery | Direct | Unchanged affected | Unchanged unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| maps_quota | 28 → 31 | 177,164 → 185,538 | 98 → 99 | 0 → 0 | 1 | 82 | 13 | 3 |
| scrapedo_hooks | 30 → 30 | 202,139 → 205,191 | 83 → 86 | 0 → 0 | 11 | 20 | 46 | 9 |
| dagflow_jitter | 16 → 16 | 72,098 → 73,560 | 62 → 66 | 0 → 0 | 4 | 46 | 16 | 0 |
| db_reason | 17 → 21 | 55,251 → 63,841 | 48 → 55 | 0 → 0 | 7 | 12 | 30 | 6 |
| toolops_retry | 36 → 37 | 191,900 → 221,548 | 44 → 74 | 0 → 0 | 34 | 34 | 6 | 0 |
| polite_headers | 21 → 22 | 121,457 → 133,287 | 85 → 100 | 0 → 0 | 15 | 49 | 36 | 0 |

The 480 draft labels include 72 direct edits, 243 affected unchanged
tests, 147 unaffected and 18 uncertain, with none unclassified. Each
case has two explicit operation judgments. A bypass can still use a
changed constructor, executor or companion edit. No source labels were
derived from recommendations. Across both stages, 4,614 distinct fetched
Git commit IDs showed no overlap across projects or exact matches to
prior recorded revisions. Older history beyond the bounded fetch was
outside this check. A separate AST pass reconciled all 480 definition
ranges and direct-edit flags. The enclosing edited functions in both
stages were distinct from 552 unique function ASTs across both revisions
of the earlier Backoff, Riprova, aioretry, aiohttp-retry and HTTPX
Retries captures.

## Offline verification

From the repository root, use the development environment.

```sh
.venv/bin/python -m scripts.http_screen a
.venv/bin/python -m scripts.http_screen b
.venv/bin/pytest --no-cov tests/test_http_screen.py
```

The reader checks the fixed frame, search order and stopping rules. It
verifies raw commit identities and first parents, rebuilds recursive Git
trees, verifies SHA-256 and Git blob identities of every supported Python
source, checks root licenses and configuration, redoes discovery and the
accepted-pair screen, and verifies the complete draft label inventory and
operation controls. The manifest binds the reviewed text and rejected
pair ledger. Offsets are one-based inclusive lines. Non-annotated tests
have unknown operation reach, even when the dependency label is known.
Each accepted case includes original license text in both revision
receipts and a link to its upstream change.

For an optional mechanical replay, use the appropriate command.

```sh
.venv/bin/python -m scripts.http_screen a --mirrors PATH
.venv/bin/python -m scripts.replay_screen_mirrors b --mirrors PATH
```

During the initial mechanical scan the frozen discovery helper stopped
on duplicate test names in B29, after the stage review limit. The
[source trace](group-b/TRACE.md#mechanical-exclusion-and-review-boundary)
identifies the three affected pairs. The companion mirror command handles
the same discovery exception only if the snapshot provably has more than
100 distinct ordinary test IDs. Each such snapshot had 701. This recovery
can prove a size exclusion only. The ordinary offline input verifier
remains the original frozen reader.

The local directory must contain bare Git stores
named `a01.git` through `a18.git` or `b01.git` through `b36.git`, each
containing the pinned tip, its first 120 first parents or root, and their
trees and blobs. This mode also compares every mechanical exclusion,
verifies claimed root stops and reconstructs accepted source captures.
Both commands completed against the original bare stores, matching all
2,589 pair records and ten accepted captures.
No network, checkout, extraction, target import or installation is part
of either verification path.
