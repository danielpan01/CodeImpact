# Held-out ranking protocol

Declared December 13, 2026 before fetching either repository or inspecting any candidate ranking. The joined-SQL gate passed on clean CodeImpact main at `e41ea561e084726339e0a35dbe3eacf48d2924ed`. Compare it with the analyzer from `44e5756e580502625899ea6b03a0c8be2a585014` under identical default analysis settings. Freeze both. Neither repository appears in the prior CodeImpact datasets, corpus or documentation.

## Search and stop

1. `skorokithakis/shortuuid`
2. `python-hyper/hpack`

Use the default branch, with a cutoff of 2025-12-31 23:59:59 UTC. Start at its latest first-parent commit by traversal at or before that cutoff. Read supported tests first, identifying calls and potential bypasses. Walk back at most 60 adjacent first-parent pairs per project, newest first, at most 120 pairs total. For each pair check unchanged test bodies before tracing the production delta. Break ties by test path then definition line. Stop at the first eligible pair. Record the exact tip, screened revisions, exclusions and source basis. If a project cannot be captured, record why and proceed in order. Never replace a measured case.

## Criteria

* Require one functional edit within one existing Python function or method in a single production file. A change confined to one branch qualifies. Exclude pure refactors, comments, packaging-only changes, multiple production operations and edits that require an unavailable input or environmental assumption to classify the focal paths. Permit companion test or documentation changes. Preserve the full pair and separately project just the production file onto the base when companions exist.
* Require an unchanged discovered test with a source-visible input or setup reaching the edited operation and another unchanged discovered test that bypasses it. Accept a bypass within the same callable or another operation importing the same module or package. The shared dependency must plausibly support conservative selection. Verify both routes in both snapshots. Do not require a particular analyzer result or syntax.
* Require complete supported Python snapshots under CodeImpact limits, valid UTF-8 and parseable source for the audited paths, exact raw commits and recursive inventories, and a captured MIT, BSD-3-Clause or Apache-2.0 license. Inspect Git objects as data only. Never check out, execute, import or install upstream code.

## Labels and measurement

Freeze a source review before running either engine on the selected pair. Affected means at least one reachable input consults the changed operation. Unaffected requires a supported bypass for all relevant inputs. Mark unresolved routes uncertain. Directly edited tests are separately visible on the full change. Include exact definition ranges, cited production ranges and review status. Account for all discovered definitions, preserve discovery gaps, and record any unreviewed IDs separately. Never infer runtime failures.

Use the unchanged definitions as the primary competition and also show whole-head results. Rank by descending existing score then ascending stable ID. Compare K=1, 3, 5 and 10. Record picks, missed affected IDs, uncertainty, unreviewed picks, unused slots, typed evidence and the first slot. Uncertain and unreviewed picks spend slots but have no classified precision or recall labels. Report undefined ratios explicitly. A resolved witness needs a complete path within the same revision. Retain the first measurement including any mistakes. A stronger witness without a better first pick is not a first-slot gain.
