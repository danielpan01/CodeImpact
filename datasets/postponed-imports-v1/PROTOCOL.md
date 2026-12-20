# Postponed annotations and package imports

Declared at `03c7d9d0e59f47da621cc0dd3c0177c9d8406149` after the two
frozen replays, prior-use check and ref lookup. The four earlier pairs
are development data. No new history or source screened for this study
yet. Fresh means a previously unused change, even in a project mentioned
or screened in another search. Exclude previously measured commits.

## Source sample

Read bare Git objects only. Starting at the first first-parent revision
at or before 2025-12-31T23:59:59Z, walk newest first through at most
200 consecutive non-root pairs per repository. Use the first qualifying
pair per repository, stopping at two cases or exhaustion of the list.
Batching the structural screen is allowed. Keep all decisions up to each
stop. No replacements or extension on the basis of scores or eligibility
for the implementation.

| Repository | Branch | Tip |
| --- | --- | --- |
| hukkin/tomli | master | 43a86ade8b795c6ef9b4ec53372a607cd1ed426f |
| python-poetry/tomlkit | master | cb9cb4c4a434463891592479e1c01cabe5d68e06 |
| pypa/installer | main | d8b9c446604811a3e3e3b2eec6d0223f51cd867a |
| agronholm/typeguard | main | 0322f447717ee11ca96b37ffb2d123847ef7ebe6 |
| pydantic/typing-inspection | main | 57d4318924a0e7e71742636be4521054e5e31767 |
| python-trio/outcome | main | 03ed6218b08001877745bb1a9e180c8c5cf7c903 |
| hynek/stamina | main | b811ef22b83cca2cb045c8e4e5b530a58ef96e69 |
| agronholm/cbor2 | master | 7c554276859a2a1f73e884a150a362899fb1b223 |
| agronholm/exceptiongroup | main | 509eafcb435c48f46fc3b6c620f61a682bc83429 |
| python-trio/sniffio | master | 6996e05d9b9debe32f42f709c8041e744f850478 |
| python-hyper/h11 | master | db194cfc436a6f803cc5f0640029f5453d025f0e |
| tinche/cattrs | main | 46be811135633aee3fc97cd8c171bccdd14c5a93 |

* Require both complete, AST-readable supported UTF-8 snapshots within
  capture limits (300 files, 200,000 bytes/file and 2,000,000 total),
  1–80 discovered tests per side, unambiguous spans and an ordinary
  MIT, BSD-3-Clause or Apache-2.0 license. Retain the Git records.
* Require future annotations on both sides of a production child
  module edit. At least one changed top-level from-typing binding must
  occur by name in the changed annotations of a surviving undecorated
  synchronous function. Compare all other fields by AST. Require an
  explicit package re-export in both revisions. Reject ambiguous target
  bindings or runtime use of the focal typing name. Allow other edits.
* Require an unchanged discovered ordinary test calling the re-export
  or a sibling re-export from the same child, verified from source on
  both sides. Take the first eligible child path, function and test ID
  lexically. Record manual failures even if no case qualifies.
* Freeze all source labels including exact test spans, companion edits
  and uncertainty before ranking. Count a direct edit, a reached changed
  operation or an observed binding or metadata change as affected. Shared
  successful import alone is insufficient. Do not infer test failure.
  Preserve the separate Mapping, NamedTuple and Termcolor positives
  and an independent authored metadata consumer. Human review pending.

## Acceptance

Freeze implementation and authored probes before measuring fresh cases.
Require a confirmed fresh false positive removed, no lost affected or
uncertain selection or positive control, valid original evidence and
no loss in affected picks at 1, 3, 5 or 10 on either population of any
case. If no qualifying case is found, report transfer as unmeasured.
No second analysis per candidate run. Predeclare a median overhead
budget of at most 20% on Tomli-W IO, 10% on the large unsupported
Traitlets control and 12 MiB additional maximum process peak RSS on
each. This allows one small source scan and ordinary run variation,
while excluding a repeat of the earlier full second analysis. Measure
six trials per engine and input after warmup in alternating order.
