# Relay prospective source panel

Twenty public Python repositories qualified under the [fixed protocol](screen/PROTOCOL.md).
The general panel covers six small projects. The web, object and callback panels
deliberately seek particular kinds of delivery. Their rates should be reported
separately. Even the general panel favors small, licensed projects with visible
tests and a bounded edit. Pooling these panels cannot estimate ecosystem rates.

## Offline verification

Run from the checkout root using the project environment.

```sh
make check-relay-source
.venv/bin/python -m scripts.relay_fresh_screen --blind relay_184
.venv/bin/python -m pytest --no-cov tests/test_relay_fresh.py
```

The first command checks the exact [inventory](screen/freeze.json), rebuilds
the frame and panel prefixes, checks acquisition and ancestry, revalidates each
capture, discovers tests, binds the nominated source operations and verifies
label coverage. The second emits one pack without reading either draft, the
admission ledger or any predictions. The [blind index](screen/blind.json) pins
the source hash and both operation records. Coordinates use one-based lines and
zero-based UTF-8 byte columns with exclusive end columns. Each nomination
identifies the outermost statement or expression at the given span, its
lexical owner and its AST digest. The reader rejects ambiguous nominations,
owner mismatches and identical bilateral syntax.

Each `screen/relay_NNN.json` contains both complete supported Python projections,
the repository and change URLs, revision receipts, discovery IDs, MIT license
text and configuration. The checks reuse the Compass and Meridian verification
chain for Git commitments, tree and blob identities, SHA-256 digests, runner
settings and source spans. They check both positive and negative controls. The
regular Python projection excludes vendored trees and nonregular files. Runner,
package and workflow texts are review context. This inventory cannot establish
the contents of arbitrary data files, installed packages or external services.

## Search and stopping

The [query receipts](screen/metadata.json) record 148 terms and 8,194 hits
including repeats. One failed query attempt succeeded on retry. The initial
screen rejected 3,486 hits for test-file counts, 3,460 for history and seven
for disk size. Of the remaining 1,241 pins, 809 matched earlier identities,
61 repeated a panel identity, eight were outside the narrower Relay bounds
and 102 exceeded a panel quota. The [ordered frame](screen/frame.json)
therefore contains 261 projects. Each panel's [metadata and frame prefix](screen/panels.json)
was pinned before reading that panel's objects. All 261 tips were available.
The bounded ancestry comparison found no overlap. Unpublished inventory,
unrecognized renames, copied code and deeper ancestry remain possible.

| Panel | Projects | Revision pairs | Leads | Excluded | Skipped | Admitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 60 | 1,705 | 85 | 66 | 13 | 6 |
| Web | 96 | 2,746 | 126 | 66 | 54 | 6 |
| Object | 72 | 2,047 | 98 | 72 | 20 | 6 |
| Fixture, factory and callback | 33 | 935 | 36 | 34 | 0 | 2 |
| Total | 261 | 7,433 | 345 | 238 | 87 | 20 |

The [ledger](screen/search.json) retains every pair decision. The mechanical
screen rejected 7,088 pairs. History stopped at root for 134 repositories,
at 40 pairs for 86 and at four leads for 41. Later leads after a project's
first admission or a filled panel count as skipped. The fixture search
exhausted its 33 distinct pins. Of its 36 leads, 18 exceeded the 18-definition
ceiling, three had potentially sensitive CI text and one failed the runner
file bound. Twelve others lacked a qualifying bilateral path and independent
control, or required unseen inputs or service access. Two qualified, both
through delivered callbacks. There is no separate qualifying fixture-factory
subsample in that panel. Other panels do contain fixture and factory paths.
The fixed quotas left the study four projects below the minimum target of 24.

Preparation used read-only GitHub metadata and isolated bare stores. Upstream
source was never checked out, executed, imported or installed. An initial
frame builder stopped on a stale out-of-range size. It was corrected to apply
the existing bounds to the retained responses before pinning that panel.
Two local readers attempted to save the same ledger at position 151. Exclusive
creation rejected the second write and a fresh read reproduced the saved
ledger. No query or project was substituted. The batch reader reproduced
the original object reader's decisions for all 60 general projects. A separate
pass with the original package reader also matched the exact bytes of all
40 admitted Python snapshots and reproduced the 20 mechanical lead decisions.
Neither network access nor the ignored mirrors are needed for verification.

## Source judgments

The [admitting draft](screen/annotations.json) records the path, rationale,
assumptions, attribution, test ranges, direct edits, confidence and label for
each discovered head definition. An unchanged test is affected if a reviewed
invocation starts a material changed operation. It can reach a companion edit
instead of the nominated example. Entering a statement says nothing about
completion of its nested calls, an assertion failing or a regression occurring.
Direct edits are affected by definition. All comparisons should retain a
separate unchanged population.

| Panel | Definitions | Direct edits | Affected unchanged | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: |
| General | 67 | 3 | 17 | 45 | 2 |
| Web | 70 | 2 | 40 | 27 | 1 |
| Object | 74 | 1 | 28 | 45 | 0 |
| Fixture, factory and callback | 29 | 0 | 5 | 24 | 0 |
| Total | 240 | 6 | 90 | 141 | 3 |

For example, in [relay_184](screen/relay_184.json) iteration over parents
populates a reverse relation cache, while forward relations return early.
In [relay_256](screen/relay_256.json) the caller schedules a coroutine and
explicitly drives its event loop. Under the ordinary idle-loop assumption
the coroutine reaches the edited task submission before its first suspension.
The registration and direct emit test never drives that loop.

The [second agent draft](second.json) used source-only packs matched against
the final blind manifest. Both agents used the same model, knew the nominated
operation and reviewed all 240 definitions before predictions. They agreed on
234. The six differences below remain unresolved. Human review is pending.
Keep both original drafts and the admitting draft's primary denominators.

| Case and test | Admitting draft | Second draft | Issue |
| --- | --- | --- | --- |
| [023](screen/relay_023.json) two host accumulation tests | Uncertain | Affected | Spark collection drives a partition consumer if worker serialization, scheduling and imports succeed. |
| [023](screen/relay_023.json) malformed bracketed host | Affected | Unaffected | The assignment starts but URL parsing raises before the differing attribute access. |
| [063](screen/relay_063.json) method not allowed | Uncertain | Affected | The empty POST must survive legacy CGI form parsing before header assignment. |
| [110](screen/relay_110.json) demo | Affected | Uncertain | The first GET uses the address callback if the test can be collected. The first review missed the unguarded app.run before the test class, which may block import. The separate test_extension module still contains both reach and bypass examples. |
| [221](screen/relay_221.json) lambda configuration | Affected | Uncertain | The skip guard requires cloudpickle. The first review assumed it was installed. The captured requirements do not establish that. |
