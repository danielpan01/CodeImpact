# Export membership history protocol

Declared December 15, 2026 before screening. Keep the [earlier
search](../real-export-membership-v1/README.md) separate. Freeze both
engines at `cfb6880c58ac5ee6c0dc432c5e7b07a97850570b` and
`7850aa50a00ae57cb748a199fbc2fa442feea5bc`, with the settings and
ranking rules of the Multidict replay.

## Repository order and budget

Start with the two corrected canonical slugs annotated-types/annotated-types
and dateutil/dateutil. To direct the search toward existing readers,
take only repository names from up to 30 GitHub file results per query,
in query order and then result order. Do not inspect snippets or use
rankings to select repositories. Use these three queries in order.

1. `"assert" "in" ".__all__" "def test_"`
2. `"not in" ".__all__" "assert"`
3. `"in __all__" "assert" "def test_"`

Then fill available slots in this order from a fixed pool of libraries
with public package APIs.

- encode/httpx, encode/httpcore, agronholm/anyio, python-trio/trio,
  python-trio/sniffio, python-trio/outcome, python-trio/async_generator
- python-attrs/attrs, python-attrs/pytest-examples, pydantic/pydantic,
  pydantic/pydantic-settings, pydantic/pydantic-core, marshmallow-code/marshmallow
- scrapy/parsel, scrapy/w3lib, scrapy/itemadapter, scrapy/itemloaders,
  aio-libs/yarl, aio-libs/frozenlist, aio-libs/aiosignal
- python-hyper/h11, python-hyper/h2, python-hyper/hpack,
  python-hyper/hyperframe, urllib3/urllib3, florimondmanca/djangorestframework-api-key
- pallets/itsdangerous, pallets/click, pallets/flask, pallets/werkzeug,
  pallets/jinja, python-babel/babel, python-jsonschema/rpds

Deduplicate canonical repository IDs. Skip unavailable or nonpublic slugs,
repositories over 40,000 KiB in GitHub metadata and repositories already
used for ranking or development in the historical evaluations. Freeze
up to 32 verified repositories in order, including GitHub IDs and default
branches, before inspecting any source. Record exclusions. Do not replace
inaccessible histories after freezing the roster.

## Source selection

For each repository take the first default-branch first-parent commit
at or before 2026-11-30 23:59:59 UTC. Start from existing assertions in
supported test files there. Inspect at most 20 distinct reader sites in
path and line order per repository and 40 literal values per site in
source order. Use only direct Python `in` and `not in` comparisons in
assertions against a package's `__all__` attribute or explicit import.
Inspect source-visible literal cases, pytest rows, fixtures including
`request.param`, and finite loops. Record order-sensitive comparisons
separately. Reject unresolved inputs, shadowed names and indirect APIs.
Treat each upstream tree as data only.

Trace each package at the same path through at most 1,200 adjacent
first-parent pairs back from the starting commit, newest first. Include
missing-export fixes regardless of commit message. Check both directions
of membership even when the original assertion might fail. Trace the
reader's own package and literal names, including each fixture value.
Exclude new-only rows, changed or missing tests, and names with no
demonstrable change in the predicate. For each transition recheck both
revisions independently, including setup, export initialization and
input binding. Require a stable source-visible export sequence. A
reorder, a changed container or a changed assertion alone is insufficient.
Distinguish membership truth, the enclosing assertion's Boolean result
and any observed test outcome.

Require an unchanged discovered named-import consumer from the same
package that bypasses the export collection and companion changes. Break
ties by bypass ID. Keep a full pair and a coherent production-only
projection preserving base tests and setup. Both witnesses must qualify
on both projections. Require complete supported Python snapshots within
the current limits, verifiable commits, trees, file digests and MIT,
Apache-2.0 or BSD-3-Clause licensing. Stop at the first qualifying pair
in repository, reader, input and history order. Never replace a selected
case on the basis of a measured result.

Freeze captures, provenance, license, engine identities, source ranges
and draft affected, unaffected and uncertain labels for every discovered
definition before running either engine. Record independent review status.
Compare unchanged and complete-head populations at 1, 3, 5 and 10 picks
by score descending then stable ID. Preserve typed evidence by revision.
Report picks, misses, displacements, unused slots, uncertain picks,
classified precision, recall over all affected drafts and uncapped counts.
If exhausted, preserve the ledger and report both projections unmeasured.
