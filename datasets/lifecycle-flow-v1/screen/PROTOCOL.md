# Prospective lifecycle study · source protocol v1

All 426 changes through merged CodeImpact
`4dc7b45b66a23b34038825b17d8e2267433e8625` are development material.
Freeze this protocol and the [ordered frame](frame.json) before fetching
any project source. The reviewer receives no recommendations or scores
from the new engines. Draft source judgments precede measurement.

## Frame and order

Select public Python repositories by metadata, default branch, and
regular test-like filenames directly under `tests` or `test`. Query
GitHub by topic or description across three catalogs using star order.

| Stars | Size (KiB) | Created before | Maximum hits per query |
| --- | --- | --- | --- |
| 5–170 | 25–500 | 2025-11-01 | 44 |
| 171–2,000 | 25–1,100 | unrestricted | 32 |
| 2–30 | 18–380 | 2024-06-01 | 52 |

Each catalog contains 128 searches. Keep the first qualifying metadata
record per project within each focus, in catalog order then query order.
Require a public, unarchived nonfork project with a default tip, at least
21 commits, reported disk usage below 1,800 KiB and an MIT, BSD-3-Clause
or Apache-2.0 license indication. Exclude known earlier project names,
basenames, GitHub IDs and tips using repository records and previous
frames. Also omit matches by ID, slug or tip in locally available earlier
metadata catalogs, even when the project never entered a source screen.

The fixed frame defines the prospective sample. Search results can
change. Within each focus order remaining records by ascending SHA-256
of UTF-8 `lifecycle-flow-v1/` followed by the decimal GitHub database ID.
Take the first unused projects within the filename strata below. Reject
repeated slugs, basenames, IDs and tips, ignoring case. Take general
first, then fixtures, receivers, arguments and events. Interleave the
four enriched focuses in that order after the 112 general projects.

| Focus | Search themes | 1–2 test files | 3–6 | 7+ |
| --- | --- | ---: | ---: | ---: |
| General | Python libraries, packages, tools, clients, utilities and applications | 60 | 40 | 12 |
| Fixtures | pytest, unittest, test tools and mocks | 20 | 12 | 4 |
| Receivers | construction, classes, object mappers, decorators and serialization | 20 | 12 | 4 |
| Arguments | parsing, CLI, validation, configuration and conversion | 20 | 12 | 4 |
| Events | async, callbacks, plugins, dispatch and state machines | 20 | 12 | 4 |

These are purposive samples. Neither group estimates prevalence across
all Python projects. Metadata focus is a search aid. Assign actual
mechanisms only from source.

## Source boundaries

Inspect only pinned commits via bare, depth-41 Git stores. No checkout,
installation, imports, test runs, builds, target-controlled shell
commands, submodules or archive extraction. Never execute source. Allow
two retries at the same tip after transport failures. Retain persistent
failures in the ledger without replacement. Compare first-parent and
other reachable IDs in each bounded fetch (at most 10,000 IDs) against
earlier ledgers and previous pins. Exclude detected overlaps, aliases,
copied histories and duplicate operations. Do not extrapolate to
unobserved history.

Run the frozen [mechanical screen](../../../scripts/package_screen.py)
newest first at each pin. Stop at the root, 40 consecutive first-parent
pairs or four leads. Complete this ledger even after the review fills.
Record all examined commits, trees and reasons. Keep both complete
supported Python snapshots. Preserve the existing 300-file,
200,000-byte/file, 2,000,000-byte total and 20,000-entry recursive tree
limits. Reject missing root licenses, invalid UTF-8 Python, ambiguous
discovery and parse failures. Require an existing production function
or method body change confined to one module after masking literal
versions. Companion edits may occur. Exclude fewer than two common
test IDs or more than 64 discoveries on either side. Limit source
review further to at most 36 discoveries per side. Never truncate.

## Eligibility and stopping

Review qualifying leads in order. Take the first eligible pair per
project. Stop after **12 general** and **16 enriched** selections or
the end of each frame. Never backfill from the other population.
Reserve the final enriched place for a stored callable that actually
reaches an edit if no enriched example already does. If none qualifies
leave that slot empty. A resource interruption stops the remaining
prefix, with no replacement. Report shortfalls and empty mechanisms.

Require an executable operation with a changed AST, an unchanged test
reaching that operation in both revisions, and a distinct unchanged
test independently bypassing the changes in both. Reject pairs when
either witness relies on opaque fixture contents, guessed scheduling,
live services, dynamic framework configuration or other unverified
prerequisites. Record explicit assumptions, including normal isolated
framework operation and dependencies where applicable. Reject conflicting
license or attribution evidence, unavailable required text, unsupported
snapshots and cases beyond review limits. Keep reasons for all rejected
and skipped leads, including filled quotas.

Assign the first applicable primary mechanism with room in this order.
Cap enriched cases at three per primary mechanism. General projects have
no mechanism requirement or cap. Record secondary supported mechanisms
separately. A mechanism must participate in a reaching or bypass path.

1. **stored** calls a function or bound method previously stored under a
   different name or on an object, and that invocation reaches an edit.
2. **closure** invokes a callable supplied by a fixture.
3. **setup** uses unittest setup, class setup or teardown.
4. **fixture** depends on pytest fixture execution or a provided value.
5. **inherited** selects an inherited method, constructor or override.
6. **factory** receives an object or class from another callable and uses it.
7. **callback** relies on actual callback or plugin delivery.
8. **descriptor** selects an annotated field or descriptor implementation.
9. **async** depends on coroutine or async fixture execution.
10. **collection** uses collection operations including membership, equality or iteration.
11. **parser** dispatches on a parsing, decoding or serialization input.
12. **exception** raises, catches or avoids a relevant exception.
13. **receiver** distinguishes paths by receiver or bound method.
14. **argument** distinguishes paths by known argument or default within a callable.
15. **ordinary** covers other general changes only.

Tag **companion** additionally for any directly edited discovered test.
This tag does not fill a mechanism quota.

## Judgments and provenance

Keep raw commit and parent identities, tree inventories, source, SHA-256
hashes, license texts, attribution, discovery and root configuration for
both sides. Verify required regular UTF-8 text fixtures using the
[bounded helper capture](../../../scripts/helper_screen.py). Combined
review inputs per revision must fit 16 files, 32 KiB each and 128 KiB
total. Keep every case and metadata file within 4,000,000 bytes.

Draft a rationale and one-based inclusive spans for every discovered
head definition, retaining its base span where present. A direct edit
or supported execution of changed behavior qualifies as affected.
Operation entry suffices without a different return value or failure.
One reaching parameter row suffices for that definition. Require a
source-supported bypass of all changes for unaffected. Mark unresolved
delivery, inputs or reachability uncertain. Include a specific bilateral
operation and both unchanged controls, leaving other operation judgments
unknown. Report any unclassified items. These are agent drafts pending
independent human review. No label indicates an observed runtime failure.

## Measurement and release

Freeze source, decisions, labels, engine and reference code, alternatives,
settings, framework contracts and resource policy before obtaining the
first prediction. Create the first result exclusively. No tuning,
relabeling, dropping or replacing cases after measurement.

Compare shipped, async, policy, transfer, HTTP, scope, package, batch,
exported, arguments, receiver, full semantic and successor alternatives
on whole head and unchanged definitions. Filter before cutting at 1, 3,
5, 10 and uncapped. Keep uncertain and unclassified picks inside budgets
but outside classified denominators. Report undefined ratios, precision,
recall, F1, reduction, ranks, evidence, exact errors and protected losses
by case and population, with project-level sensitivity. Separate direct
and conditional evidence. Report breadth of precision wins with affected
selections preserved, apart from recall and ranking gains.

Promotion requires strictly more affected picks than **every** reference
on one common fresh case, pool and budget. Require zero uncapped affected,
uncertain or unclassified losses, zero protected budget drops, no weaker
precise evidence, no restored protected veto or unsupported exclusion,
complete provenance and evidence checks, deterministic cold and prepared
replay, passing safety, browser and regression checks and all existing
resource limits against every reference. A precision-only win cannot
replace this gate. Keep the experiment offline throughout this study.
