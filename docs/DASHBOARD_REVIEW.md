# Reviewing recommended tests and comparing offline experiments

## Start a local review

With the project dependencies installed, run `make dev` from the repository
root and open [the dashboard](http://127.0.0.1:5173/). Keep that process
running while you review. Use Ctrl-C to stop both local services.

1. Choose **Load demo**. The checkout example has three recommendations.
   **Review limit → Top 1** shows the highest analysis rank. The count reports
   one visible test and two hidden. The API response, **Review plan** and
   **Export report** keep the full ordered list.
2. Search for `test_create_order` while that limit is active. The empty state
   lets you clear the controls. Choose **All ranks** to keep the search and
   reveal the third recommendation. Sorting changes the display order while
   the numbered ranks keep their original meaning.
3. Select the row. The inspector names the edited definition, gives its line
   ranges, and shows whether the path exists before, after or in both
   revisions. Follow the trail from the test through `create_order` and
   `checkout` to `discount`. Expand a **Before** or **After** location
   to check the caller and target file ranges.
4. Choose **Open changed code**. The demo changes the discount from 10% to
   15%. Select another changed symbol and use **Back to test** to recover
   the original test, scroll position, search, explanation filter, sort and
   limit. On phones and tablets **Back to results** or Escape closes the
   inspector. **Focus path in Map** keeps the caller-to-dependency direction.
5. To try a longer list without a new analysis, choose **New analysis → Open
   saved report** and select
   [the pinned Cachetools UI fixture](../web/tests/quality/fixtures/large.json).
   Try **Top 1**, **Top 3**, **Top 5** and **Top 10**. The picker only offers
   limits below the number of recommendations. **All ranks** is the default
   for each new report.

The review limit applies **before** filtering and sorting. A search within
the first five ranks can return fewer than five rows. The hidden count
includes every recommendation outside the current view. **Show selected
test** clears the controls and restores focus to the selected row. The limit
only controls the view. Keep running the full suite.

## Reading evidence

The row gives the test name and path, followed by its reason and changed
target. Heuristic priority orders review. It cannot predict whether a test
will fail.

| Evidence | What to inspect |
| --- | --- |
| Test itself changed | Compare the test definition in both snapshots. Its path has one symbol. |
| Resolved call path | Read the recorded call sites in order. A call edge alone cannot establish which branches executed. |
| Resolved fixture dependency | Check the pytest injection edge and any further calls from the fixture. |
| Conservative module/import dependency | Check the broader dependency. A module link alone cannot establish execution of an edited statement. |
| Mixed revisions | Inspect the revision on each edge. No single revision contains this entire combined path. |

The target ranges describe the recorded definition or module. A dash means
that no range is available on that side. Changed code retains the original
distinction between deleted, empty and unparseable files. A direct edit can
have a single-sided range. These additions use the existing schema 2.0 and
2.1 fields and leave the report unchanged.

## Compare two experimental results

In a second terminal at the repository root, export a local comparison.

```sh
make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged FORMAT=json > comparison.json
```

Follow **Compare experiments** in the dashboard footer or open
[the read-only viewer](http://127.0.0.1:5173/?compare) directly. Choose
**Open comparison** and select the JSON. This view loads separately from
the analysis workspace. It makes no API requests and performs no analysis.
It reads only the chosen file, in memory. No experiment data is uploaded
or stored in the review plan.

- Compare the two engines' pick and miss counts for the chosen case, pool
  and budget. All source labels remain drafts. They do not establish runtime
  failures, independent review or the accuracy of a user's own analysis.
- Use **Show tests** to isolate changes in rank, tests entering or leaving
  the budget, or draft affected tests the candidate missed. A rank refers to
  the full list for that pool. A dash means the engine did not recommend
  the test. An affected test can be missed at this budget and still have a
  rank below the cutoff.
- Within **Left selection**, **Displaced** means the test still has a
  candidate rank outside the budget. **No longer recommended** means that
  the candidate has no rank for the test.
- Search by test or file, then expand a result to compare the two evidence
  paths, recorded operations and any exit explanation. Read the side-by-side
  columns on a desktop or scroll through the stacked phone view.
- For the example above, search `::test_failed_request`. Follow **Source
  locations** on each side and expand **Before** or **After** for the exact
  caller and target ranges. **Base operations** and **Head operations** show
  where each engine recorded retry behavior. A missing proof leaves that
  behavior unknown.

In the pinned HTTPX comparison the failed request moves from rank 51 to
rank 2. The earlier path stops at the test module. The candidate follows
`RetryTransport.handle_request`, `RetryTransport._retry_operation` and
`Retry.sleep`. Both engines still pick five draft affected tests and miss
45 at this budget. The stronger path changes what the reviewer sees first
without increasing the top-five affected count for this case.

### Local file checks

The separate viewer accepts UTF-8 `impact-comparison-v1` JSON with draft
review metadata. It rejects files over 8 MiB before reading them. Display
limits are 10,000 rows, 128 symbols per evidence path, 256 source locations
per edge per revision, 64 operation locations per revision and 2,048
characters per displayed JSON text field. Twenty-five results render per
page. The limits bound local display work and do not alter the analyzer's
ingestion limits.

The browser checks engine names, labels, unique test IDs, contiguous ranks,
budget membership, pick lists and classification counts, precision and recall
fractions, evidence start IDs, distances, typed caller-to-dependency edges,
revision labels and ordered positive source ranges. An edge ID must always
identify the same source, target and kind. Both sides must agree on direct
edits. Comparing an engine with itself requires matching details for each
test. Locations must use relative Python file paths. The viewer checks the
fields used for display. It cannot authenticate a file, verify the original
source or establish that an inventory is exhaustive. Use the offline evaluation
and comparison commands to check the original evidence and receipts. A
failed import keeps the previous comparison visible and returns focus to
**Open comparison**.

## Screenshots

The links open full-size Chromium captures. The checkout, Cachetools and
mixed-revision examples use pinned visual fixtures with a fixed 12.5 ms
field for repeatability. This value is unsuitable for timing comparisons.

| Workflow | What to look for |
| --- | --- |
| [Desktop recommendations](../web/tests/quality/baselines/impact-tests-desktop-light.png) | Test, path, reason, edited dependency and original rank |
| [Desktop top one](../web/tests/quality/baselines/impact-review-limit-desktop-light.png) | Active limit, one visible, two hidden and a complete export |
| [Tablet top five](images/http-dispatch/cachetools-tablet.png) | Direct test edits and 134 hidden recommendations in the Cachetools fixture |
| [Phone evidence](../web/tests/quality/baselines/impact-evidence-phone-dark.png) | Four-symbol path and expanded caller and target locations |
| [Desktop changed code](../web/tests/quality/baselines/impact-changes-desktop-light.png) | Before and after snippets with a return to the selected test |
| [Phone mixed revisions](../web/tests/quality/baselines/impact-mixed-phone-dark.png) | Conservative warning and a removed dependency |
| [Desktop HTTPX comparison](images/http-dispatch/httpx-failed-request.png) | Draft source labels and two different explanations for the same failed request |
| [Phone experiment](../web/tests/quality/baselines/impact-comparison-phone-light.png) | Stacked evidence and a missed test in an authored `demo/orders` UI example |

## Reproduce the browser checks

Run from the repository root after setup. The first three commands inside
`web` use the host toolchain. The final two use the project's pinned Linux
ARM64 environment. For the existing local Colima profile, follow the
[start instructions](FRONTEND_MILESTONE8C.md#run-and-inspect) and set
`CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact` for both quality commands.

```sh
cd web
npm run format:check
npm run build
npm run test:e2e
npm run quality:container -- visual
npm run quality:container -- a11y
```

The full browser suite exercises Chromium desktop and Pixel 7, Firefox
desktop, WebKit desktop and iPhone 13 profiles. The review tests resize to
tablet and narrow phone widths and cover review limits, preserved exports,
search, navigation, focus, scroll restoration, conservative evidence,
offline import, malformed files and pagination. The quality suite uses
Chromium in both themes with pinned local data and no external network.
Automated axe checks cover the enabled WCAG 2.0, 2.1 and 2.2 A/AA rules.
They cannot establish full accessibility or replace assistive technology
testing by people.

### Coverage change

The measured behavioral run used `npm run test:e2e -- --workers=3`. The
package script expanded this to
`PLAYWRIGHT_BROWSERS_PATH=0 playwright test --workers=3`. Playwright
scheduled up to three worker processes across the five configured projects
with zero retries and no test filter. Each canonical gate used one worker
inside its container.

The earlier counts come from the checked-in suites and recorded results
at `7b656830b1af6f3c6fbd2420b9611c36b2686a36`. Each profile gained seven
browser scenarios. The two Chromium projects also run four parser tests
each in the Playwright worker without launching a page.

| Local test matrix | Before | After |
| --- | ---: | ---: |
| Desktop Chromium | 88 | 99 |
| Chromium with Pixel 7 emulation | 88 | 99 |
| Desktop Firefox | 38 | 45 |
| Desktop WebKit | 38 | 45 |
| WebKit with iPhone 13 emulation | 38 | 45 |
| **Behavioral suite total** | **290** | **333** |
| Canonical appearance comparisons | 20 | 23 |
| Canonical axe scans across two themes and two viewport sizes | 60 | 72 |

### Visual review

The first comparison against the existing 20 states identified 14 differences
and six matches. Reviewing the images showed that a repeated explanation
pushed the changed-code action partly below the desktop inspector. The more
compact revision keeps the action in view. A second pass included three new
states and retained the six matches.

The 17 reviewed captures use an `impact-` prefix. All previous images remain
available. The unchanged entry phone, review plan phone, diagnostics desktop,
zero-discovery desktop, loading desktop and server-error phone comparisons
still use their exact previous baselines. The pixel threshold, zero-difference
allowance, selectors for existing states, browser and fonts are unchanged.

| Reviewed states | Reason for new captures |
| --- | --- |
| Desktop entry | The footer now links to the independent comparison viewer. |
| Three test screens, two saved reports and the phone empty search | Review limit, original rank, edited target, hidden count, explanation and recovery controls. |
| Phone evidence and mixed revisions, desktop map and changes, phone deletion | Revision and target ranges in the inspector, plus the return control on the changed-code view. |
| Desktop review plan and phone diagnostics | The underlying inspector shows through the rounded dialog corner. The longer phone rows shift text rasterization below the 139-row list. Inspection also caught an off-screen skip link overlay in the tall diagnostic capture. The unfocused link now uses visual clipping and remains keyboard accessible. |
| New desktop review limit, desktop and phone comparison | Exercise active review controls and the two experimental layouts. |

### Verification log

Local wall times below include setup by the named command. Several suites
ran concurrently, so timings reflect these runs and should not be used as
an analyzer performance benchmark. The container commands used
`CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact`.

| Final check from `web` | Exit | Wall time | Observation |
| --- | ---: | ---: | --- |
| `npm run format:check` | 0 | 1.840 s | All checked files formatted |
| `npm run build` | 0 | 3.738 s | TypeScript and Vite, separate comparison chunk |
| `npm run test:e2e -- --workers=3` | 0 | 354.78 s | 333 passed. 99 each on Chromium desktop and Pixel 7, 45 each on Firefox, WebKit and iPhone 13 |
| `npm run quality:container -- visual` | 0 | 44.033 s | 23 of 23 matched with zero differing pixels allowed |
| `npm run quality:container -- a11y` | 0 | 257.63 s | 72 states, zero reported violations |
| HTTPX `make compare-impact` command above, from repository root | 0 | 1.286 s | 511,683-byte JSON export |
| Local Chromium inspection of the production build with that export | 0 | 4.105 s | 57 HTTPX rows in three pages, 45 candidate misses, 360 px reflow and a tablet top-five view |

The first run of a native browser needed permission to start Chromium on
this host. Verification continued with authorized local browser execution.
The following development checks explain the failures seen before the final
passes. No browser expectations, automatic retries or pixel tolerances were
relaxed.

| Development check | Exit | Observation |
| --- | ---: | --- |
| Three existing canonical states before implementation | 0 | 3 passed |
| New dashboard, offline comparison and phone navigation tests against the earlier UI | 1 each | 4, 1 and 2 expected failures respectively |
| First desktop and mobile subset | 1 | 9 passed and one stalled browser worker was stopped |
| Focused `impact.spec.ts`, `comparison-validation.spec.ts` and `release.spec.ts` with two workers | 0 | 34 passed in 83.01 s |
| Parser checks for contradictory reasons, edits, malformed edges and conflicting identities | 1 then 0 | Each set failed before its implementation. The isolated parser run passed all four tests after the final hardening. Type checking then caught inferred empty-array types in the test fixture, fixed with explicit string array types. |
| Full `npm run test:e2e -- --workers=2` during edits | 1 | 316 passed, 8 failed in 637.70 s. The Pixel 7 case exposed fractional scrolling of the discovery notice. Other failures coincided with live reloads or the added nested comparison controls. |
| Full `npm run test:e2e -- --workers=3` after fixing these failures | 0 | 331 passed in 379.02 s. A development-server reload logged a duplicate-root warning during further parser work, so the final run used unchanged sources. |
| Initial `npm run quality:container -- a11y` | 1 | 68 passed, 4 failed in 319.14 s. In both phone themes, the sticky toolbar obscured part of **Back to results** or **Reset notes**. |
| Focused axe rerun for mixed, diagnostics and comparison states in both phone themes | 0 | All 8 passed in 51.705 s after limiting sticky controls to their own workspace. |
| Two full visual comparisons and a seven-state mobile and comparison review | 1 each | 14 changed states, then 14 changes and three missing captures. The focused comparison verified the final designs before recording them. |
| Explicit `quality:container -- update --grep` restricted to reviewed states | 0 | 17 new captures, 58.241 s. Inspection identified the skip link overlay in the tall diagnostics capture. |
| Diagnostics-only comparison and explicit diagnostics-only update | 1 then 0 | Verified the overlay fix in the diff. The corrected image is byte-identical to the previously inspected clean diagnostics capture. |
| First complete visual and axe passes after fixes | 0 each | 23 of 23 visual in 109.21 s and 72 of 72 axe in 249.69 s, before the final comparison consistency checks. |
| Visual pass after singular count handling | 1 | 21 passed, 2 failed in 57.707 s. Inspection showed four antialiased pixels at the count in each new comparison capture after rendering the count as one string. |
| Explicit `quality:container -- update --grep 'comparison-desktop-dark\|comparison-phone-light'` | 0 | 2 captures in 7.129 s. Both matched the inspected images byte for byte. |

The final axe run marked color contrast for manual review in 30
cases. The reported nodes included decorative arrow characters, diagram
text drawn over connector paths, trail labels and plan footer text.
The browser contrast test now checks the row colors on selected and
unselected backgrounds and diagram text on both change backgrounds. It also
checks inspector and panel text. Across both themes the smallest of the
additional pair ratios is 4.95 to 1. The checks concern CSS colors and
cannot certify every rendered pixel of a zoomed diagram.

Two compatibility checks used only the 353 historical policy-transfer cases.
An initial projection of stored edges and tests outside both budgets passed
for all 3,530 inputs. A second check passed each historical case through
`scripts.compare_impact.compare` and streamed its output to the compiled
TypeScript parser. Both pools, five budgets and three pairings
(`shipped → transfer`, `async → policy`, `transfer → transfer`) produced
10,590 accepted inputs, including deterministic self-comparisons. The
second check exited 0 in 9.367 s. These checks cover input compatibility
only. They supply no additional accuracy or independent-validation evidence.

## Default concurrency verification

The unchanged `npm run test:e2e` command initially ran in a sandbox
that prevented Chromium and WebKit launches. It exited 1 after
198.30 s with 41 passes and 292 launch errors. Outside that sandbox
Playwright selected seven workers. With other local verification running,
three large analyses exceeded the 20-second worker limit. The mobile
Slugify boundary case received 504. The Firefox and WebKit LFU checks
received timeout payloads without the expected warning lists. That run
exited 1 in 310.23 s with 330 passes.

The default now uses half the available CPUs rounded down, with at least
one and at most three browser workers. Test coverage, assertions, retry
policy and service timeouts are unchanged. A fresh `npm run test:e2e`
with this default passed 333/333 tests in 382.03 s, exit 0.
`npm run format:check` passed in 2.169 s and `npm run build` passed in
4.590 s, both exit 0. The separate canonical configuration, UI sources
and screenshots did not change in this follow-up.
