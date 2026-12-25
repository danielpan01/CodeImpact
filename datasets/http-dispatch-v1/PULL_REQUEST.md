# Proposed pull request

**Add offline HTTP retry evidence and budget comparisons to CodeImpact**

## Summary

Make test selection easier to review. The Tests workspace can limit the
visible ranks, inspect evidence in either revision and return from changed
code to the same result. A separate local viewer compares two pinned
experimental selections. It never submits the input or changes the user's
analysis.

Add a frozen offline successor for constructor binding, explicit HTTP
responses, validation exits and operation-aware ordering. Keep the
production analyzer, default ranking, public report schemas and prior
benchmark results intact.

## Why

A dependency can be established at client construction even when a
successful request bypasses a changed retry delay. A real class call can
also raise before any edited assignment. The preceding comparison could
neither distinguish those paths nor recover most of the unchanged
aiohttp-retry callers. Prefix budgets obscured explanation quality because
they were already filled with affected tests.

## Implementation

- Reuse the argument and graph machinery for bounded, revision-specific
  setup and response proofs. Require closed, matching evidence in both
  revisions before withholding an isolated validation recommendation.
- Add immutable comparisons of the four earlier engines and independent
  development slices. Record source review, operation labels, first
  results, raw resource trials and all exclusions.
- Add `make compare-impact`, `make explain-impact`, `make audit-accuracy`,
  `make evaluate-http-dispatch`, `make profile-impact` and
  `make benchmark-impact`. Offer a focused `make check-fast` and a
  parallel full Python gate. Split independent CI evaluations into jobs.
- Add bounded local JSON import, rank and membership changes, bilateral
  evidence inspection, responsive layouts and keyboard navigation.

## Results and release scope

The 387-case study recovers 25 of 27 previous development misses.
It removes seven HTTPX validation recommendations without losing
affected membership. The failed and successful async request controls
move to unchanged ranks 1 and 5. On the six new blind pairs, each
engine still picks 243 affected, 130 unaffected and 18 uncertain
unchanged tests. No gain over all references. Twelve operation
judgments stay unknown. Two historical witness differences remain.
The first resource timing limits fail on two workloads. A separate
lighter-load repeat met the limits. The first decision stands.

**Do not enable this candidate in production.** Source annotations
remain draft judgments. The complete suite remains the merge gate.
A future proposal needs independent validation and a passing resource
decision. No new hosting service, database, upstream execution or
privileged integration is introduced.

## Local verification

- The expanded full check passed with six workers in 1,064.662 seconds.
  Pytest passed 5,038 tests at 92% coverage. The one macOS skip passed
  separately on Linux. The fast check took 49.655 seconds.
- All 90 existing CI evaluations, pilot verification and the new replay
  passed. Eight stable reports matched at two seeds in both input orders.
  The new gate verifies the recorded decision, including its failures.
- The browser suite passed 333 tests. All 23 visual comparisons matched
  and 72 axe scans reported zero violations. Contrast flags from 30 scans
  need manual review. No hosted CI run covers this local work.

## How to review

1. Read [the release decision](DECISION.md), [contracts](PROOF.md)
   and [source paths](PATHS.md).
2. Run `make setup`, `make check-fast`, `make audit-accuracy` and
   `make evaluate-http-dispatch`. Follow [the CLI examples](GUIDE.md).
3. Start `make dev` and follow [the dashboard walkthrough](../../docs/DASHBOARD_REVIEW.md).
   Review the changed and previously retained baselines in both themes.
4. Inspect [the verification log](COMMANDS.md), [performance study](PERFORMANCE.md)
   and [full validation record](../../docs/VALIDATION.md). Run all release
   gates before merging.

## Risks and rollback

Interpretation assumes explicit library versions, ordinary isolated
collection and normal setup in the stated scenarios. The broadest
remaining errors concern module and test registration. UI import
validates shape, consistency and size but cannot authenticate a supplied
file. Keep the original machine-readable results available for audit.
The viewer and CLI can be withdrawn independently. Reverting the
development runner and CI partition changes restores serial checks.
No service data migration or report conversion is required.
