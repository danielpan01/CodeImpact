# Two blind screens for retry decisions

Declared against cbc2211ea359aeb624f82ba9a8299b8a894014a5 before source review.
Order within each group is binding. Pins come from GitHub default branch metadata.
The frame spans HTTP clients, SDKs, workers and retry packages with permissive
licenses. Compare slugs case-insensitively against the historical search and
measurement records, including known aliases. Exclude forks and shared retry
implementations from transfer counts. Compare ancestry, provider source and
delegation on each eligible pair. Multiple front ends for the same implementation
count once, retaining the earliest. No recommendations enter selection or labels.

| Group | Order | GitHub repository | Branch | Tip | License at tip |
| --- | --- | --- | --- | --- | --- |
| A | 01 | inyutin/aiohttp_retry | master | 6f751ad61c07e1a958b04bb4ed690261ffae6f10 | MIT |
| A | 02 | mharrisb1/httpx-retry | main | 3c88454c8fc729302727405ecfead7baf81042c7 | MIT |
| A | 03 | mas-aleksey/base-async-client | main | 76cca2a012945b828c7427d35874927c62fd3098 | MIT |
| A | 04 | python-arq/arq | main | 5ee4b48cf6faf4dc181f1ccb76dfb1bc1fedf9bf | MIT |
| A | 05 | gidgethub/gidgethub | main | ff6f7bab962e1716152c17b0a0180e66614f0a26 | Apache-2.0 |
| A | 06 | quant84/avantage | main | be58508ae3e07d64e1802842a505ee1b8250d71d | MIT |
| A | 07 | loootai/looot-python | main | 8b0074bebb37988ec1c8874d4ac3bb9bd64779c0 | MIT |
| A | 08 | qiyascc/epoint-python-sdk | main | f2c5a497df826caa4c9d00e15f2a699fe64c25cd | MIT |
| A | 09 | WCN-DEV-CO/retry-jitter | main | 20c6c4b7824bc80e92e8dd6fc81547bb07677695 | MIT |
| A | 10 | Alexanderrf27/veyra-python | main | 25f5d8b9f19c028acc0e53aa77beed57bf315bec | MIT |
| A | 11 | vuongtlt13/aqworker | master | 508ea0db302a382f85b9f24cd30ca34ada32cf7b | MIT |
| A | 12 | liayan/retryhop | main | fad5774f918786be0fdace2df2e1a4b779e4c3aa | MIT |
| B | 01 | will-ockmore/httpx-retries | main | c8955d0e502708cb19de31f0770ab89c1c67cc8b | MIT |
| B | 02 | austind/retryhttp | develop | 94365a7929c9a3e815d5682a1583c30babb7fb90 | Apache-2.0 |
| B | 03 | aafre/httpx-client | main | 827a466495c03d525e345f2ae9df89c81e8f0db5 | MIT |
| B | 04 | taskiq-python/taskiq | master | 469b7478f7bf618d7c7ab9ef8969e0d8d537ec94 | MIT |
| B | 05 | plutopulp/rheo | main | 18f2e48ff66765819642052c68bc25ca7b28e2d7 | MIT |
| B | 06 | s-block/aiomonzo | main | be1272da5b50bf3334d3630e13162c024082d80d | MIT |
| B | 07 | g-mill/aio-pika-batch | main | a9b2b4dfd13f3c0c3f8c08b3c379e628e2cd6cb9 | MIT |
| B | 08 | vsevalid/jitretry | main | 0e188758c39630687855c825b1eba9ff9210978b | MIT |
| B | 09 | hussain-alsaibai/tiny-retry | main | 0c668507a29498179d5259fa96a369b1ed7f216f | MIT |
| B | 10 | Doclinth/doclinth-python | main | b8e0244c062dbe3337cd3304f6c94c1c1c1335a2 | MIT |
| B | 11 | AkibUllah/bkash-python-sdk | main | 5a706d3057ed6591097fdc6a00e03b3eb25b05a7 | MIT |
| B | 12 | iamjatinyadav/agencyzoom-python-sdk | main | 28848ebb76ca7683d83805553f93ef24dedbd7ec | MIT |

## Limits and order

1. Open A as a blind test of the existing retry-policy rule. Save its first result
   before using it for development. Open B source only after freezing the combined
   successor. No substitutions or adjustments from B.
2. Inspect at most 80 adjacent first-parent pairs per pinned project, newest first.
   Use Git objects only. No checkout, archives, dependency installation, imports or
   execution. Log unavailable tips or missing parents. Screen for an edited non-test
   Python file containing retry, retri, backoff or attempt (case insensitive) on
   either side and an added or removed line in that file mentioning one of those
   stems or error, except, rais, status, sleep, fail, wait, policy, delay or limit.
   Require async or await in test source, at least two unchanged test definitions
   including one with await, and at most 64 discovered tests each side to bound
   whole-head labeling. Require complete supported UTF-8 Python snapshots, valid
   syntax, existing capture limits and license text at both revisions.
3. Review up to four such leads per project in order. Keep the first eligible pair
   per independent implementation and project. Stop after four eligible pairs per
   group. Report the exclusions, bounds, actual counts and unused tail even if
   yield is zero.
4. Require a change to invocation, binding, result handling or a retry decision after
   an unsuccessful async attempt (including a retryable response). On both sides an
   unchanged test must drive it and reach the relevant operation. Require a separate
   unchanged test bypassing it through first-try success, lookup failure, earlier
   return or an undriven coroutine. Reject ambiguous witnesses. Companion edits are
   allowed. A bypass can still be affected through another edit. Eligibility does
   not depend on the provider layout or whether an analyzer can prove the path.
5. Freeze complete Python snapshots, Git provenance, license text, source traces,
   discovery inventory and draft labels before any ranking. Label every head test
   affected when source reaches changed behavior or the test itself is edited,
   unaffected for a supported bypass of all relevant edits and uncertain where
   proof is incomplete. Report any missing label separately. Include source-based
   reasons, exact extents and direct-edit flags. These are single-pass static
   judgments without independent review or runtime outcomes.
