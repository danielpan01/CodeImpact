# Retry limits across wrapper calls

Declared at merged main `0fabaf2c95f1df5f74737f90e7f5883c369ee5d6`
after the 218-case replay and repository name and remote tip checks,
before fetching or screening source. The projects below have no prior
repository slug in the starting datasets, corpus, benchmarks, scripts
or docs. All measured changes, including both Backoff pairs, are
regressions.

## Source-only search

| Repository | Branch | Tip |
| --- | --- | --- |
| h2non/riprova | master | b719c59462d3f9cc7b064e899c2eb1a9205ae890 |
| Llucs/backon | main | c331e386b459cc70f2426421d5717389764c694c |
| pydanny/refry | main | 023d923711d763b734c9edb5f283788a4041180a |
| fjsj/retry_on_exceptions | master | 5ccc344f58b3efbf8e4a5f8fbfadd0c12ba04fec |
| insightindustry/backoff-utils | master | a6be3889418fcd2b93da8f0e57812ba767d038af |
| Hoopoes/retrytools | main | cc91637dd1044a0024661ce1b2899544b6794729 |
| nicolasmota/simple_retry | master | 65eab450e65fe8c08d07cd213628e655baa5ae55 |
| chrisK824/retry | main | 4bd7c191d1618410459bfe9dc160e8fe4be423c2 |
| jerber/retry-async | master | f074ac446ace75c194ba39eaca32f697f9534a80 |
| Anvil/kaioretry | main | badb5db6ed7aca4d1cadc2fd6eeeabc73ec82bf2 |
| rholder/retrying | master | 1d5699348d707e377aad7488da6a8a1b48a65933 |
| pnpnpn/retry-decorator | master | 82f828493b42930f561e890b48fccbb0e86c16d0 |

Read at most 120 first-parent pairs per pin, newest first. Use raw
bare Git objects only. No checkout, import or execution. Keep every
decision, including unavailable or out-of-scope pairs. Screen ordinary
Python sources for a surviving function or method with an executable
edit and an attempt, timeout or retry limit identifier in the body.
Allow nested wrappers, helpers, decorators and companion edits.
Require at least two unchanged discovered tests and 2–100 discovered
definitions in each complete, parseable, supported snapshot.

Review at most 16 lead pairs in table and history order. Freeze the
candidate and screen before opening leads. Select the first pair where
an unchanged test actually invokes a decorated retry target and reaches
an edited retry bound evaluation, storage or consumption on both sides.
A single invocation is eligible. Distinguish it from observed reuse.
Require a separate unchanged test bypassing that operation, a verifiable
first parent, full source and MIT, Apache-2.0 or BSD-3-Clause receipts.
Freeze the ledger, selected source and all draft labels before ranking.
Preserve the first measurement, including an empty search. Never use
analyzer output to choose, extend or substitute cases.

## Gates

Require an affected addition or increase in affected count for the
same fresh case, population and K against both shipped and the retry
predecessor. Preserve every affected and uncertain selection and all
per-case affected counts at 1, 3, 5 and 10 in the whole and unchanged
populations. Stronger paths alone cannot support release.

Use seed 11, a discarded warm-up per arm then six fresh processes in
all arm orders. Limit median time overhead to 25% on Backoff limits,
15% on Backoff give-up and 10% on large nonqualifying Traitlets against
each reference. Cap added peak RSS at 12 MiB per input against either.
A failed check leaves the experiment offline.
