# Fresh subprocess validation protocol v1

CodeImpact reference `870e59e1f0b319d387e5101882b33b1b6c03e215`. The original fixed-budget replay ran before selection. Freeze this protocol before reading candidate source and freeze source drafts before measuring any candidate. Repository selection uses CLI and static-analysis projects with Python test suites. None supplied a previous CodeImpact labeled evaluation.

1. myint/eradicate
2. PyCQA/mccabe
3. PyCQA/autoflake
4. mgedmin/check-manifest
5. PyCQA/pycodestyle
6. PyCQA/pyflakes
7. nedbat/cog
8. kislyuk/argcomplete

Follow repository redirects and record the resulting identity. For each repository take the first-parent tip at or before 2024-12-31 23:59:59 UTC. Start at tests at this cutoff. Inspect launch expressions and any source-owned helpers they call. If there is a plausible anchored Python child, follow its file history within the newest 120 first-parent commits up to the cutoff, newest first. Inspect changes to the launcher/child or to a source-defined function the child calls. Compare with the exact first parent. Order ties between launch tests by stable ID. The first qualifying change ends the search. Keep the case regardless of subsequent rankings. A repository without a candidate at the cutoff is a recorded coverage gap.

Require a discovered unchanged test in both revisions with source-visible setup, a direct Python child launched with explicit arguments and a path derived from a captured module's file location. Follow setup, argv, entry and the edited definition in both revisions. Accept a real functional edit to that entry or a function it invokes. Require an unchanged source-backed bypass, either a nonforwarding runner or a test that demonstrably avoids the edit. Exclude installed console scripts without file identity, shell/PATH guesses, unbound working directories, generated or missing child source, unproved setup/dispatch and incidental test/config edits without a functional child edit. Standard-library runner and filesystem contracts may be used on their normal paths. No changes to the analyzer or discovery. Read Git objects as data without checkout, executing upstream code, importing it or installing dependencies.

Require both full supported snapshots within the existing capture limits, a verifiable redistributable license, and a source-review budget of at most 150 discovered head tests. Record exclusions and the scope of each search. Draft a label, rationale and source span(s) for every discovered test before measurement. Separate added/edited or removed tests and report outside-discovery counts. Uncertainty remains explicit. Review status records only the review performed.

For a selected case use the previous fixed-budget rules, score descending then stable ID, one unchanged universe, budgets 1, 3, 5 and 10, and separate combined, resolved and conservative lists. Preserve exact evidence and revisions, direct edits, all affected misses and uncertain outcomes. Compare every replay with the frozen first result. If the search is exhausted, report the ledger, missing evidence and unmeasured recall.
