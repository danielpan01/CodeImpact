# Fresh consumed-generator search

Declared December 8, 2026 after replaying the Bracex gate at CodeImpact
`88b322487cced479ee9c5ae5a12504368367aa59`, before inspecting these histories,
labeling a candidate or viewing candidate recommendations. Compare that frozen
engine to `44e5756e580502625899ea6b03a0c8be2a585014`. Both use the original
settings, score and stable-ID tie break.

## Order and budget

1. wbolster/jsonlines (iterating records from a stream)
2. jd/tenacity (retry iteration)
3. andialbrecht/sqlparse (token streams)
4. tqdm/tqdm (iterator wrapping)

Use the default branch's latest first-parent commit at or before December 31,
2024 23:59:59 UTC. Inspect at most 100 non-root first-parent pairs per repository,
newest first, up to 400 pairs total. Resolve ties by path and definition source
order. Stop at the first qualifying pair. Record the exact revisions and reason
for every rejection. Access only Git objects in bare repositories.

## Eligibility and measurement

* The supported production Python change must be confined to the body of one
  synchronous instance generator method, with a yield or yield-from in its own
  scope in both revisions. Include generator special methods and compound edits
  inside the one method. Allow companion tests, docs, metadata and formatting.
* Require complete supported snapshots in both revisions, a redistributable
  license and at most 150 discovered definitions per revision for source review.
  Test the ordinary CodeImpact snapshot limits without dropping source.
* Require two distinct unchanged discoverable tests in both revisions. Establish
  the exact class of a freshly constructed receiver, bound method and arguments
  through source, including visible helpers/fixtures or ordinary special-method
  dispatch. One test must advance to the edited operation. The other must create
  the same kind of generator and leave its body unstarted. Empty iterables passed
  to a loop can still advance a generator. An unrelated method, merely constructing
  the receiver, or stopping after a first yield cannot establish the negative control.
  Check aliasing, cleanup, intervening calls and alternate paths.
* Freeze source hashes, license, revisions and source ranges, draft affected,
  unaffected and uncertain labels for every discovered test before either engine
  sees a candidate. Preserve companion edits separately. The reviewer is the
  author of the source audit. Independent review has not been arranged.
* Measure both frozen engines at 1, 3, 5 and 10 picks in the same unchanged-test
  universe. Retain exact picks, misses, uncertainty and revision-specific typed
  evidence. Use all classified picks for precision and all draft-affected tests for
  recall. If no pair qualifies, publish the ledger, closest trace and missing
  evidence and leave the fresh ranking metrics unmeasured.
