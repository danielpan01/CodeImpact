# Fresh package export-list ranking protocol

Recorded December 14, 2026 after the export-list replay matched its pin,
before fetching any candidate or seeing any candidate ranking. Freeze
CodeImpact at `0c5045d9a5655894cba40378b3581dbb8cf7117a` and
`2c7f5de9e337e497c67bca4971d7038f8bbe4b8a`. Use the same default
analysis settings, scores and stable-ID tie breaks as the ULID comparison.

## Order and limits

These repositories are absent from earlier CodeImpact datasets, benchmarks,
corpus and documentation. Search in this order.

1. python-trio/outcome
2. python-trio/sniffio
3. agronholm/exceptiongroup
4. aio-libs/aiosignal
5. aio-libs/async-timeout
6. aio-libs/frozenlist
7. python-hyper/h11
8. python-hyper/hyperframe
9. hynek/stamina
10. encode/httpcore
11. aio-libs/multidict
12. hynek/structlog
13. marshmallow-code/marshmallow
14. encode/httpx
15. python-attrs/attrs
16. pydantic/pydantic-settings
17. pydantic/pydantic-core
18. python-trio/async_generator
19. python-hyper/h2
20. python-trio/trio
21. aio-libs/aiohttp
22. pydantic/pydantic

From each default branch tip follow first parents to the first commit at
or before 2025-12-31 23:59:59 UTC. Examine up to 300 adjacent first-parent
pairs from there, newest first (6,600 pairs maximum). Record tip, start,
pairs and exclusion reasons. Move on if inaccessible or exhausted.
Stop permanently at the first qualifying change. Break reader and control
ties by stable ID. Retain the case regardless of syntax support or results.

## Source screen

* Require an existing production package or subpackage initializer with a
  source-visible change to the ordered string contents of its explicit
  `__all__` list or tuple. Reject formatting-only changes and indeterminate
  dynamic exports. Additional production and companion edits are allowed.
* Require a discovered unchanged test that explicitly reads that list in
  both revisions (including import, iteration or membership), and another
  unchanged discovered test using the same package but bypassing the list
  and the other edited behavior. Verify the bindings and input paths from
  source. An implicit star import alone is insufficient.
* Require both complete supported Python trees under the current limits,
  UTF-8 sources, verifiable commits, trees, blobs and redistributable
  MIT, Apache-2.0 or BSD-3-Clause licensing. Use bare Git objects as data
  only. Never check out, import, install or run upstream code.
* Retain the full pair. Apply only production Python changes to the base
  for a separate projection, retaining base tests and setup. Confirm that
  the projection remains coherent. Identical projections are allowed.

## Review and measurement

Freeze the protocol, ledger, captures, provenance, license, draft labels,
cited ranges, engine sources and settings before running either engine.
Inventory both revisions. Label all discovered definitions in each head.
Count a source path to the changed operation or a directly edited test as
affected, a proved bypass as unaffected and unresolved behavior as
uncertain. Record review status, discovery gaps and direct edits separately.

Rank unchanged definitions first, also report each complete head. At
K = 1, 3, 5 and 10 sort by descending score then ascending stable ID.
Record exact picks, misses, displacements, uncertainty, unused slots and
uncapped counts. Precision excludes uncertain picks, recall includes all
draft affected in that universe. Leave empty denominators undefined.
Validate typed evidence per revision and distinguish reads from calls,
fallback, direct edits and mixed paths. Preserve the first measurement.
