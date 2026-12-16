# Local fixture instances on Cacheout

**The resolver did not add a method-entry witness or change a pick.**
Both frozen engines put an affected test first. The selected first-call
example ranks third by conservative import evidence. Its sibling stays
unselected. This is one previously unused repository. The earlier ULID
result is regression data and contributes no observations here.

Run `make evaluate-real-fixture-instances` offline. The command verifies
the frozen inputs and engine sources, re-indexes both revisions to check
the evidence, and compares the complete measurement to the
[first receipt](first-result.json). Output goes to
`reports/real-fixture-instances-v1.json`. For reverse file order run
`.venv/bin/python -m scripts.evaluate_real_fixture_instances --reverse`.
An optional `--mirror /path/to/cacheout.git` checks the cutoff, parents
and changed Python paths using an existing bare object store.

## Selection and freeze

The [protocol](PROTOCOL.md) preceded source screening. The [ledger](search.json)
follows first parents from the cutoff on the first repository,
[dgilland/cacheout](https://github.com/dgilland/cacheout). Forty-seven pairs
had no surviving production method body edit after removing docstrings.
Eleven lacked an unchanged first call with the required fixture and sibling.
At [pair 24](https://github.com/dgilland/cacheout/commit/e620899d254fa4ce6f082ba7904d90016b467b99)
every sibling constructed a cache through changed setup, including
`configure`. The search stopped at pair 60. No other repository was screened.

| Revision | Commit | Python files | UTF-8 bytes |
| --- | --- | ---: | ---: |
| Base | [daa966dc79cee9a87db700c974b95afa9d4b4350](https://github.com/dgilland/cacheout/tree/daa966dc79cee9a87db700c974b95afa9d4b4350) | 23 | 78,486 |
| Head | [aee9e57f2e79ef20951532743d125151716b0781](https://github.com/dgilland/cacheout/commit/aee9e57f2e79ef20951532743d125151716b0781) | 23 | 78,767 |

[MIT license and attribution](LICENSE.rst) · [Complete supported Python
snapshots and provenance](case.json) · [Source drafts](labels.json) ·
[Pre-measurement hashes, engine revisions and settings](freeze.json)

Git objects were read as data. The case includes raw commit bytes, recursive
tree inventories, Git object IDs, file SHA-256 hashes and configuration
text. There was no upstream checkout, installation, import or execution.
The two trees change only `src/cacheout/cache.py` among supported files.
The production-only projection equals the full input. All 74 discovered
definitions are unchanged, with zero directly edited, added or removed
tests. Both competitions therefore use one result per engine. Discovery
found no additional test-shaped definitions or unparseable files.

Draft labels were frozen before measurement. They count source dependencies
under ordinary imports and fixture delivery, including a read of the changed
class surface. There are 11 affected, 63 unaffected, zero uncertain and
zero unreviewed definitions. Independent review is pending. Runtime outcomes
are unmeasured.

## Method entry and control

* The [base tests](https://github.com/dgilland/cacheout/blob/daa966dc79cee9a87db700c974b95afa9d4b4350/tests/test_cache.py#L256-L294)
  and [head tests](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/tests/test_cache.py#L256-L294)
  are byte-identical. Both first-call candidates start with
  `cache.set_many(items)`. By the declared tie-break,
  `test_cache_delete_many` at 256–294 precedes `test_cache_get_many` at
  172–202. The five rows at 256–285 supply literal dictionaries for
  `items`. They parameterize `iteratee` and `expected` too, leaving
  `cache` bound to the local fixture. None of the filter objects is
  invoked by the first call.
* In both trees the [test module](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/tests/test_cache.py#L5-L28)
  imports `Cache` at 7. The [package initializer](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/__init__.py#L5)
  imports it from `.cache` at 5. Later imports leave that binding in
  place. There is no captured conftest or competing registration in the
  module. The local `timer` and `cache` fixtures at 21–28 create a
  callable Timer and return a fresh `Cache(timer=timer)`. The class at
  26 has ordinary lookup. Its initializer, setup and configuration at
  59–116 initialize fields, storage and lock without shadowing the method.
* After the docstring the first operation at line 290 enters
  `src/cacheout/cache.py::Cache.set_many` at 317–326 in both revisions.
  [Base 325–326](https://github.com/dgilland/cacheout/blob/daa966dc79cee9a87db700c974b95afa9d4b4350/src/cacheout/cache.py#L317-L326)
  iterates and calls `set`. [Head 325–330](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/cache.py#L317-L330)
  holds the lock and calls the new `_set_many`, which uses `_set`.
  The same test independently calls `delete_many` at 292, changed from
  the loop at base 357–381 to delegation at head 361–389. A recommendation
  alone cannot establish which call was resolved.
* [Sibling `test_cache_add`](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/tests/test_cache.py#L94-L108)
  requests the same cache and only uses `add`, `get`, `expire_times` and
  `set`. In both revisions `_add` at 273–276 and `_set` at 304–315
  operate on individual keys. Neither route calls the two bulk wrappers.
  The shared module edge survives in the graph. Neither engine recommends
  the sibling.

## Measured ranking

The archived entry from `41420bf` and merged `39cbf83` produced identical
stable reports. Every pick scores 30 with a both-revision path from the
test to its module, via the import at 7 to the package module and the
import at 5 to the production module. No call edge from the focal test
to `Cache.set_many` exists in either revision. The first resolver guard
rejects the parametrized, four-argument, annotated test. The call takes
an argument, the fixture passes a keyword, and the re-export and constructor
also exceed the current proof. A correct pick here does not demonstrate
transfer of the ULID call proof.

The IDs below are exact. Rows 1–10 are the tie-broken ranking for both
engines. Row 11 is the only uncapped miss and has no rank.

| ID key | Definition |
| ---: | --- |
| 1 | `tests/test_cache.py::test_cache_clear` |
| 2 | `tests/test_cache.py::test_cache_copy` |
| 3 | `tests/test_cache.py::test_cache_delete_many` |
| 4 | `tests/test_cache.py::test_cache_get_many` |
| 5 | `tests/test_cache.py::test_cache_get_many__ttl_expires_during_call` |
| 6 | `tests/test_cache.py::test_cache_items` |
| 7 | `tests/test_cache.py::test_cache_iter` |
| 8 | `tests/test_cache.py::test_cache_keys` |
| 9 | `tests/test_cache.py::test_cache_set_many` |
| 10 | `tests/test_cache.py::test_cache_values` |
| 11 | `tests/test_fifo.py::test_fifo_does_not_override_cache_class` |

| K | Picks in order | Missed affected IDs | Precision | Recall | Entered / displaced |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | 1 | 2–11 | 1/1 | 1/11 | none |
| 3 | 1–3 | 4–11 | 3/3 | 3/11 | none |
| 5 | 1–5 | 6–11 | 5/5 | 5/11 | none |
| 10 | 1–10 | 11 | 10/10 | 10/11 | none |

All slots are filled. No uncertain or unaffected pick occurs at any budget.
Uncapped counts are 10 TP, 0 FP, 1 FN and 63 TN. Precision uses classified
picks and recall uses all 11 affected drafts. The missed
[FIFO test](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/tests/test_fifo.py#L6-L17)
uses `inspect.getmembers(FIFOCache)` and compares each retained value with
`getattr(Cache, name)`. The empty subclass inherits both new private
helpers. The test observes their addition even if all identity checks pass.
It never invokes them. A follow-up could measure this bounded class-member
read separately from method calls.
