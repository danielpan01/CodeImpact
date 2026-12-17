# Inherited member reads on Cacheout

**The FIFO test moves from unselected to rank 1.** It reads two added
functions during enumeration. The ten previous witnesses and their
scores are intact. At ten slots `test_cache_values` drops to rank 11.
Uncapped draft recall rises from 10/11 to 11/11. No fixed budget recovers
an additional affected test.

Run `make evaluate-inherited-members` offline. The output is
`reports/inherited-members-v1.json`. The strict replay verifies the archived
analyzer, original Cacheout source and draft labels, both indexes, every
old edge and recommendation, the new data reads and all four budgets.
Use `.venv/bin/python -m scripts.evaluate_inherited_members --reverse` to
reverse file order. The original command remains
`make evaluate-real-fixture-instances`.

[First measurement](../real-fixture-instances-v1/first-result.json) ·
[Successor](successor.json) ·
[Source transition](../../benchmarks/inherited-members-v1-preservation.json) ·
[Frozen labels](../real-fixture-instances-v1/labels.json)

## Which reads are established?

The first-parent pair is
[daa966dc79cee9a87db700c974b95afa9d4b4350](https://github.com/dgilland/cacheout/tree/daa966dc79cee9a87db700c974b95afa9d4b4350)
to [aee9e57f2e79ef20951532743d125151716b0781](https://github.com/dgilland/cacheout/commit/aee9e57f2e79ef20951532743d125151716b0781).
Cacheout informed this rule and now serves as regression data. The
[original capture](../real-fixture-instances-v1/case.json) has the same
74 tests in both revisions. Full and production-only inputs coincide.
No test was edited, added or removed. There are 11 affected, 63 unaffected
and zero uncertain or unreviewed definitions. Independent review is
pending. Upstream source was read only as data. Runtime outcomes are
unmeasured.

1. The identical [base](https://github.com/dgilland/cacheout/blob/daa966dc79cee9a87db700c974b95afa9d4b4350/tests/test_fifo.py#L1-L17)
   and [head](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/tests/test_fifo.py#L1-L17)
   readers import standard-library `inspect` at 1 and both classes at 3.
   Neither `inspect` nor builtin `getattr` is shadowed. No local module
   replaces `inspect`. Both [package initializers](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/__init__.py#L5-L21)
   bind `Cache` from `.cache` at 5 and `FIFOCache` from `.fifo` at 6.
   The later imports leave the bindings intact. In both revisions
   [fifo.py:9–20](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/fifo.py#L9-L20)
   uses that same base and defines a single-base subclass with a docstring
   and `pass`. The ordinary base begins at `cache.py:26`. No custom
   metaclass, overriding attribute or custom descriptor intervenes.
2. [inspect.getmembers](https://docs.python.org/3.12/library/inspect.html#inspect.getmembers)
   constructs the sorted list at **line 8** before iteration. Both new
   functions are absent in base. In head this reads the inherited
   function objects for [`_delete_many` at 382–389](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/cache.py#L382-L389)
   and [`_set_many` at 328–330](https://github.com/dgilland/cacheout/blob/aee9e57f2e79ef20951532743d125151716b0781/src/cacheout/cache.py#L328-L330).
   Neither body is invoked. The 271 previous edges remain. Of 36 added
   `module` edges from FIFO, 34 have both-revision evidence and these two
   have after-only evidence. The first eligible stable target is
   `Cache._delete_many`. The one-hop data score is 41. Ordinary unresolved
   call diagnostics remain because the analyzer does not resolve those
   external calls to captured Python functions.
3. Lines 9–16 skip `__doc__`, `__module__`, `__dict__`,
   `__init_subclass__` and `__subclasshook__`. Both helper names pass the
   filter. If reached, each comparison at 17 sees the identical inherited
   function through both classes. **Reaching line 17 for these names is
   version-sensitive.** The base declares annotations at 55–57. The
   subclass declares none. On the captured tox matrix of CPython
   3.6–3.9, the child inherits that dictionary. Under ordinary lookup
   the unfiltered earlier members agree and the helper comparisons can
   proceed. The package allows Python 3.6 and later. [Python's annotation
   rules changed in 3.10](https://docs.python.org/3.12/howto/annotations.html#accessing-the-annotations-dict-of-an-object-in-python-3-10-and-newer).
   On CPython 3.12 the child has a separate empty dictionary. The
   unfiltered `__annotations__` sorts first and its identity assertion
   would stop the loop before the helpers. An independent authored class
   pair verifies this distinction on 3.12. The graph credits only the
   eager read at 8 for this case.

## Exact selections

The keys below identify tests across both rankings. Each range in the
budget table includes both endpoints. All ten prior recommendations
retain their score-30, both-revision module/import paths.

| Key | Test | Old rank | New rank |
| --- | --- | ---: | ---: |
| F | `tests/test_fifo.py::test_fifo_does_not_override_cache_class` | absent | 1 |
| 1 | `tests/test_cache.py::test_cache_clear` | 1 | 2 |
| 2 | `tests/test_cache.py::test_cache_copy` | 2 | 3 |
| 3 | `tests/test_cache.py::test_cache_delete_many` | 3 | 4 |
| 4 | `tests/test_cache.py::test_cache_get_many` | 4 | 5 |
| 5 | `tests/test_cache.py::test_cache_get_many__ttl_expires_during_call` | 5 | 6 |
| 6 | `tests/test_cache.py::test_cache_items` | 6 | 7 |
| 7 | `tests/test_cache.py::test_cache_iter` | 7 | 8 |
| 8 | `tests/test_cache.py::test_cache_keys` | 8 | 9 |
| 9 | `tests/test_cache.py::test_cache_set_many` | 9 | 10 |
| 10 | `tests/test_cache.py::test_cache_values` | 10 | 11 |

| K | Previous picks | Previous misses | New picks | New misses | Displaced | Precision, both | Recall, both |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 2–10, F | F | 1–10 | 1 | 1/1 | 1/11 |
| 3 | 1–3 | 4–10, F | F, 1–2 | 3–10 | 3 | 3/3 | 3/11 |
| 5 | 1–5 | 6–10, F | F, 1–4 | 5–10 | 5 | 5/5 | 5/11 |
| 10 | 1–10 | F | F, 1–9 | 10 | 10 | 10/10 | 10/11 |

All slots are filled by draft-affected tests. Uncapped TP/FP/FN/TN move
from 10/0/1/63 to 11/0/0/63. Classified precision goes from 10/10 to
11/11. The original fixture caller at line 290 still has conservative
evidence. The shared-fixture bypass `test_cache_add` remains unselected.
