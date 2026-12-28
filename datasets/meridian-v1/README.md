# Meridian v1 · ownership, call reach and guarded exclusions

[Case study](../../docs/MERIDIAN_CASE_STUDY.md) · [Results and exact IDs](RESULTS.md) · [Cost](PERFORMANCE.md) · [Verification](CHECKS.md) · [Release rules](RELEASE.md)

**Keep experimental selection offline.** On 24 new projects there was
no difference in recommendation order among the 36 measured alternatives.
A [post-freeze review](REVIEW.md) also reproduced an unsupported inherited
script path. The original analytical results and the later review are
separate. No activation is included in this version.

## How to read the evidence

1. [Plan](PLAN.md), [baseline](baseline.json) and
   [release reconciliation](reconciliation.json). The input is the
   published Prism tree at `9f28e3529930661e4a916cd8e55ef01fcc199ebc`.
   The [historical inventory](historical.json) pins 1,884 paths.
2. [Earlier misses](MISSES.md) and [extras](EXTRAS.md). The
   [49 miss records](misses.json) and [45 selected controls](extras.json)
   include both revisions. [Rejected writes](rejected-writes.json)
   records an overbroad development attempt. The old 28 projects are
   included in the 536 supported development pairs. A 537th pair,
   `horizon_082`, retains 12 labels and both sets of conflicting owners
   outside the comparison.
3. [Contract](CONTRACTS.md). Both revisions need a proof for a new
   decision. A source-only alternative, inherited conditional orders,
   guard withdrawals and ranking are measured separately.
4. [Sampling protocol](screen/PROTOCOL.md), [source search](screen/TRACE.md),
   [draft labels and review](FRESH.md), [freeze](freeze.json),
   [first prospective observation](fresh-first.json) and [pins](pins.json).
   The reviewers were agents. Human adjudication remains open. The
   comparison uses source judgments and makes no runtime failure claims.
5. [Measured results](RESULTS.md) include micro and project macro rates,
   paired project bootstrap intervals, omissions, alternative drafts,
   both populations and all five budgets. [Fresh misses](FRESH_MISSES.md)
   and [fresh extras](FRESH_EXTRAS.md) are retrospective source reviews
   with separate [caller](fresh-misses.json) and [selection](fresh-extras.json)
   ledgers. Neither feeds inference.

## Decisions by component

| Component | Outcome | Disposition |
| --- | --- | --- |
| Ownership checks | Five earlier contradictions and seven prior controls pass. The later TestCase probe still reproduces two collisions. | Retain the protections in research. Block release. |
| Ordinary calls | Zero new unconditional recoveries on the earlier panel. | Preserve as an ablation. |
| Conditional reach | Seven native-package paths and four socket paths filled two previously empty queues. | Keep assumptions visible and opt-in for comparison. |
| Guarded exclusions | Two timestamp controls and one untyped setter bypass the edit in development. No fresh guard qualified. | Preserve earlier evidence outside the narrow contract. |
| Source projection | Inherits omission of earlier conditional paths. Compared with all references, 104 protected-loss records cover 80 distinct case/test pairs and 941 affected-count comparisons fall. | Reject as a replacement. |
| Combined | Zero measured protected losses, affected-count drops, weaker paths or reinstated vetoes. No strict fresh gain or independent fresh replication. | Reject promotion. |
| Ranking | Same affected counts as combined at every point. | Keep existing scoring. |
| Cost adapter | The [cold trial](PERFORMANCE.md) failed the python-aioretry +25% median cap at +26.232%. All memory limits passed. | Reject promotion. |
| Reviewer | Installed, read-only examples and checked projections. | Available for local review without running a new analysis. |

At 93 affected selections out of the previous 116, at most 23 extras
would allow 80% precision. Combined reached 78 with 35 extras.
On the new sample, classified precision and recall were 37.33% and
41.79%. At one slot precision reached 80% with only 12 of the 67 affected
definitions selected. That cutoff does not satisfy the joint objective.

## Reproduce and inspect

From the project root after `make setup`, using CPython 3.12 and Node 24.

```sh
make test-meridian verify-meridian-source verify-meridian-safety review-meridian
make evaluate-meridian-development
make evaluate-meridian verify-meridian-first audit-meridian
make verify-meridian-resources verify-meridian-comparisons
MERIDIAN_WORKERS=2 make verify-meridian-determinism
make compare-meridian CASE=prism_145 POOL=unchanged BUDGET=3
make explain-meridian CASE=prism_277 TEST=tests/test_jsoncli.py::test_set_value
make compare-meridian CASE=horizon_082
make export-meridian-comparison CASE=prism_145 OUTPUT=reports/socket-review.json
```

Use an unused export destination. The [viewer guide](../../docs/DASHBOARD_REVIEW.md#meridian-comparisons)
also works with bundled examples. For an offline diagnostic use
`make profile-meridian`. Use `make benchmark-meridian OUTPUT=reports/another-trial.json`
only for a separate local trial on an idle host. Keep the original observation.

## Local artifact map

In `reports/meridian-v1/`, the report contains every order, stable ID,
earlier evidence, proofs and stops. The matrix indexes unique views by
case, eligible pool, budget and arm. Pairwise differences omit identical
views. The inventory exposes changed membership and unsupported searches.
The summary contains aggregate gates and project effects, including
leave-one-out results. Sensitivity recomputes draft alternatives without
changing predictions. The seven [analytical pins](pins.json) cover the
freeze, first result and five report files. The release audit independently
checks the trial and post-freeze findings before writing `release.json`.

These ledgers are local research inputs. Removing generated comparison files
or exiting the viewer has no effect on shipped analyses. No production
integration, hosting, remote import or automatic test omission is authorized.
