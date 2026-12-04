# Fresh evaluation v8 selection and labeling protocol

Recorded on December 3, 2026 before requesting candidate history or running
either analyzer on a v8 input. V7 is development/regression data. Exclude
all repositories selected in v1–v7 and the separate Pathvalidate slice.

Fill two slots for **production-only** edits and two for **paired** edits.
At most one change per stratum per repository. Visit repositories in the
following fixed order. Within each, inspect GitHub's default-branch commit
listing for the indicated production path through 2025-10-01T00:00:00Z,
newest first, up to 35 entries. Take the first eligible change for each
still-open stratum and move on once that repository can supply no more slots.
Stop when all four slots are filled. Keep all selected changes after measurement.

| Order | Repository | Production history path |
| ---: | --- | --- |
| 1 | pytest-dev/iniconfig | src/iniconfig |
| 2 | asottile/classify-imports | classify_imports.py |
| 3 | pre-commit/identify | identify/identify.py |
| 4 | hukkin/tomli | src/tomli/_parser.py |
| 5 | zopefoundation/roman | src/roman |
| 6 | tartley/colorama | colorama/ansitowin32.py |

Require a public repository, one parent, an ordinary root MIT or BSD license
supported by the capture validator, complete supported snapshots in both
revisions within the product's limits, and 2–60 statically discovered head
definitions. Inspect the diff as text. Require a functional production Python
change with a source-supported affected test and a distinguishable control.
Exclude packaging, typing-only and formatting changes, broad unrelated
refactors, and behavior whose primary dependency cannot be inspected.
The production-only stratum requires an unchanged test tree including fixtures
and test assets. The paired stratum requires a functional test-source edit
alongside the production edit. Record inspected revisions and reasons.
Ancillary docs or release metadata are allowed. Never truncate a snapshot.

Inventory test-shaped definitions in both revisions using test-files-v3,
with exclusions reported outside the matrix. Count head test definitions once
per change, including parameterized definitions. Label directly changed or
added tests and tests with a source-supported route to the edited behavior
affected. Label a demonstrably separate route unaffected. Use uncertain for
ambiguous setup, runtime inputs or opaque dependencies. Record per-ID source
rationales and spans and the actual review status. Freeze the source, selection,
labels, review packet, engine identities and settings before the first analysis.
Keep the first results, including discrepancies. Never run the upstream code.

Compare merged 9064e24 (hyphenated-alignment), merged 5d72878 (guarded-writes)
and the existing one-hop changed-module baseline on identical inputs. Micro
aggregate case-qualified IDs, keep uncertain selections separate, and report
undefined ratios explicitly. Verify the retained earlier profile against the
original CodeImpact engine. The primary split for interpreting results is
production-only versus paired. This purposive sample cannot estimate
population-wide accuracy.
