# Controlled Trendspyg membership evaluation

Recorded December 15, 2026 before measuring either engine. This is a
constructed comparison from the [reader history](../export-reader-history-v1/README.md).
It does not measure ranking on the upstream release or count as a fresh
repository result.

## Construction

Use [flack0x/trendspyg](https://github.com/flack0x/trendspyg) at first
parent `f28354769f3e15c13b896bb4d69847e9f0bebacf` and release commit
`a02aef6c9c49448753c150deaf5401f6491f6d20`. Preserve both original
supported trees, raw commits, recursive tree entries, license, packaging
metadata and source hashes. The release introduces the test and the four
names together. Keep the parent solely for provenance.

Construct both analysis snapshots from the release. Delete precisely
lines 85–88 of the package initializer from the controlled base, including
the inline comments and line endings on those entries. Retain the heading,
all imports, the monitor implementation and all tests verbatim. The head
is unchanged. Only this pair is scored.

## Source labels

Use current static discovery on both controlled snapshots. Label a test
affected if its source or setup consumes the changed export list, including
a proven indirect read. Explicit imports and attribute access alone bypass
the list. Label a demonstrated bypass unaffected. Mark unresolved routes
to this list uncertain and retain them in the rankings. Assume normal
imports of the captured package, isolated test environments and standard
pytest and import behavior. Treat external services as data sources.
A skip, network failure or unavailable browser can affect execution
without creating a dependency on the export list. No upstream execution,
installation or collection. All labels are source drafts awaiting
independent review. Record expression values conditional on reaching the
statement with assertions enabled, including where iteration would stop.

## Frozen comparison

Use CodeImpact at `cfb6880c58ac5ee6c0dc432c5e7b07a97850570b` and
`7850aa50a00ae57cb748a199fbc2fa442feea5bc` with the same settings as
the reader-history protocol. Freeze the labels, inputs, settings and
engine source hashes before measuring. Retain the first results. Validate
each typed witness against its revision. Rank by descending score and
ascending stable ID at 1, 3, 5 and 10 picks. Every definition is unchanged,
so these rankings also cover the whole head. Count precision over classified
picks and recall over all affected drafts. Keep uncertain selections,
unused slots, uncapped outcomes, entered and displaced IDs explicit.
