# From factory call to cache insertion

## Two Cachetools paths

Use the [original pair](../formatter-exports-v1/cachetools_locked.json)
and [original drafts](../formatter-exports-v1/labels.json). Base
`36a57bf33521a276b35ecfe92fca15ce1a12e750` and head
`33cc5a1da2cb94ca5985523dcec7a91d0b08cffd` have identical tests,
initializer, mapping and key code. A single span below holds on both sides.
An arrow separates different base and head locations. All observations
come from reading source. No upstream code ran.

1. In `tests/test_wrapper.py:1–4`, the two package imports bind the
   same root. The second also exposes the keys module. Package
   `cachetools/__init__.py:3–9` explicitly imports Cache, cached and
   cachedmethod before the other cache classes. The names at 12, 18 and
   19 in `__all__` agree. The binding of cached comes from line 4.
   Following the eager sibling imports shows no later write to that name.
2. `cachetools/decorators.py:1–6` binds functools and imports hashkey
   before defining `cached(cache, key=hashkey, lock=None)` at 6–44.
   The first call captures the mapping, key function and newly
   constructed local lock. It returns decorator at 44. Applying that
   decorator at the same test line binds func to the receiver's bound
   method. In 11–43 each non-None cache and non-None lock selects
   29–42. Line 43 updates the metadata of that wrapper and returns it.
   The assignment in the test keeps this callable for subsequent use.
   These steps alone perform no lookup or write.
3. On invocation, 30 builds the key. For the one positional integer
   and empty kwargs, `cachetools/keys.py:37–43` uses the positional
   tuple subclass at 6–20. It preserves tuple equality and caches the
   tuple hash. Thus repeated 1 has the same key and 0 has a different
   key. The first lock entry at 32 protects lookup at 33. A hit returns
   there. KeyError takes 34–35 and computes at 36 outside the lock.
   Each local context manager increments a class counter on entry and
   its exit suppresses no exception.
4. On re-entry at **38 → 39** the old **39** unconditionally assigns
   `cache[k] = v` and returns v at 42. The new **40** returns
   `cache.setdefault(k, v)`. The change prefers an existing entry if
   another writer inserted it between critical sections. Neither test
   creates such a writer. The proof establishes execution of the changed
   operation, without predicting a race or an assertion failure.

### tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock

The method spans 118–137. Its Lock at 119–127 starts at zero and
increments at 124. It is local to this method. The owner at 103–106
supplies `self.cache(0)` at 129, hence `Cache(maxsize=0)`. Line 130
calls the export with that object and a fresh Lock, applies the result
to self.func and binds wrapper. The inherited callback at 12–17
initializes the instance counter to zero on its first computation.
Lines 132–133 check the empty mapping and the wrapped method.

In `cachetools/cache.py` the concrete MutableMapping at 18 initializes
empty data at 25–32. The test's **135** invokes wrapper(0). Lookup at
42–46 in the mapping goes to 72–73 and raises KeyError. After computing
zero, both revisions attempt insertion. In head, setdefault at 97–102
checks membership at 69–70, then assigns at 101. In base the assignment
is direct. Both enter 48–52 with unit size from 114–117, exceeding zero
capacity. ValueError leaves the mapping empty. The handlers at
`decorators.py:40–42 → 41–42` return the computed value. Lines 135–137
observe zero, zero stored items and two entries into this lock.

### tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock

The definition spans 79–100. Its separate Lock at 80–88 increments
at 85. The mixin at 7 supplies func at 12–17. Its abstract cache
method at 9–10 is overridden by **both** concrete TestCase subclasses.
`CacheWrapperTest:103–106` supplies a fresh size-two Cache at 90,
while `DictWrapperTest:140–143` supplies a fresh dict. Both inherit
the same test and callback. Neither overrides dispatch or adds setup.
Line 91 applies cached with the local mapping and Lock as above.
Lines 93–94 establish an empty cache and the wrapped method.

| Test line | Key | Entry state | Reached source in decorators.py | Result | Cumulative lock entries |
| ---: | --- | --- | --- | ---: | ---: |
| 95 | (0,) | empty | 33, 36, 39 → 40 | 0 | 2 at 96 |
| 97 | (1,) | only (0,) | 33, 36, 39 → 40 | 1 | 4 at 98 |
| 99 | (1,) | both keys stored | 33 returns immediately | 1 | 5 at 100 |

The two unit writes fit without eviction at `cache.py:48–62`. Dict
insertion has the same state transitions. The hit neither invokes
the callback nor reaches insertion. Both providers give identical
events, so the single definition ID has one witness. The receipt
records the hit for both receivers and attaches only misses to the edit.

### Bypasses and companion edits

* Original rank **17**, `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator`
  (108–116), supplies zero capacity at 109 and omits lock at 110.
  The invocation at 115 attempts the unchanged assignment at 24 under
  the 15–27 unlocked branch. It still catches the size error.
* Original rank **19**, `tests/test_wrapper.py::DecoratorTestMixin.test_decorator`
  (19–45), supplies size two at 20 and omits lock at 21. Even the miss
  at 26 takes that same unchanged branch. These two tests now rank 19
  and 20. The typed case at 47–77 also omits the lock. NoneWrapperTest
  at 151–157 passes None at 152 and uses the forwarding branch at 12–14.
  All four keep conservative evidence.
* In `tests/test_method.py:30–44`, Locked.get uses **cachedmethod** at
  36 with the instance's cache and the instance as lock. The dict and
  zero-size LRU callers at 143–150 and 161–168 miss at 146 and 164,
  reaching `decorators.py:70–86`, specifically **83 → 84**.
  They move from 8 and 10 to 10 and 12. Locked(None) at 152–159
  returns via 72–73. The other methods use unlocked branches at 53–68.
  All ten keep their package-import paths at score 25.
* The six `tests/test_func.py` mixin definitions at 6–89 use providers
  at 92–114 and factories in `cachetools/func.py:96–161`. The first
  misses at 17, 30, 43, 56, 69 and 84 reach **_cache** at 49–93,
  with its own RLock at 54, lookup at 59–65, computation at 66 and
  insertion at **69 → 70**. All six keep the two-edge path via
  `tests/test_func.py::<module>` to `cachetools/func.py::<module>`
  at score 40, moving from 1–6 to 3–8.

## Graph and budget audit

Shipped and the preceding formatter experiment give both locked
callers the path through `tests/test_wrapper.py::<module>`,
`cachetools/__init__.py::<module>` and
`cachetools/decorators.py::<module>`, score 25. The successor adds
two caller-to-`cachetools/decorators.py::cached` call edges. The
factory call sits at 130 or 91, with continuation evidence at 135 or
95 and 97. Each evidence item targets the indexed 6–44 definition.
The three conditional wrapper definitions share a name without a
separate unique indexed symbol. The proof stores the selected wrapper,
callback, receiver and write spans. A later wrapper invocation does
not call the factory again. The ordinary one-hop score is
90 − 10 + 2 distinct incoming sources = **82**. Stable IDs break the
tie. Existing graph edges and the other 20 selected witnesses survive.

For both references and both populations, the first entrant is the
zero-capacity test. The second is the mixin test. Every displacement
below is a change in the first K, with no loss from the full list.

| K | Entrants | Exits in prior order | Draft affected before → after |
| ---: | --- | --- | --- |
| 1 | Zero only | `tests/test_func.py::DecoratorTestMixin.test_decorator` | 1 → 1 |
| 3 | Both | `tests/test_func.py::DecoratorTestMixin.test_decorator_clear` and `tests/test_func.py::DecoratorTestMixin.test_decorator_nocache` | 3 → 3 |
| 5 | Both | `tests/test_func.py::DecoratorTestMixin.test_decorator_typed` and `tests/test_func.py::DecoratorTestMixin.test_decorator_unbound` | 5 → 5 |
| 10 | Both | `tests/test_method.py::CachedMethodTest.test_locked_nocache` and `tests/test_method.py::CachedMethodTest.test_locked_nospace` | 8 → 9 |

At ten, the first exit bypasses the method write and the second reaches
it. The unaffected unlocked test_dict remains ninth. The total gain is
one affected slot. This is the only incremental budget change across
all 192 pairs. [Ordered picks](PICKS.md) and the [receipt](first-result.json)
also show all inherited differences from shipped, including the
[Humanize audit](../formatter-exports-v1/TRACE.md).

## Fresh Backoff paths

The [captured change](backoff_giveup.json) compares
`4a4b5658abc1c168c75731c842379f1e06ac662a` with
`bc33cbbf41f1d6d78bbf6145e8bdf93ed7d16b6b`. Both revisions have
14 supported Python files and the same 59 discovered definitions.
The new option controls whether to re-raise on give-up. The
[drafts](labels.json) distinguish reaching that later choice from
exercising the changed builder call alone.

* **Public factory.** In both trees `backoff/__init__.py:15,21`
  binds and lists on_exception. In `backoff/_decorator.py:123–218 →
  123–222` the option defaults to true at head 133. The factory
  returns decorate at 218 → 222. Applying it to the function at a
  decoration site configures handlers, chooses the coroutine or
  ordinary builder at 198–201 → 201–204 and returns the built retry
  wrapper at 203–215 → 206–219. Head 217 forwards the option.
* **Unchanged reaching caller.** In
  `tests/test_backoff.py::test_on_exception_max_tries` (117–132),
  sleep is stubbed and 120 decorates the ordinary function at 121–126
  with KeyError, no jitter and three tries. The call at 130 with an
  empty log and target length ten cannot succeed in three tries.
  `backoff/_sync.py:81–133 → 81–135` returns retry (88–132 → 88–134).
  Each target call at 110 appends one exception and raises it. At
  the third failure, 112–116 meets the limit. The handler at 117 runs
  and the old unconditional raise at 118 becomes 118–120, taking the
  default true branch. The test expects KeyError and three log entries.
* **Async control.** In `tests/test_backoff_async.py:86–102` the
  decorator at 90 receives a coroutine and the later await at 100
  drives the same three failures. The builder in
  `backoff/_async.py:116–186 → 116–188` returns retry (131–185 →
  131–187). It awaits the target at 153, tests the limit and awaits
  the handlers at 160–161, then reaches 162 → 162–164. The two
  directly edited test_on_exception_giveup definitions at sync
  263–292 → 263–297 and async 237–267 → 237–272 exercise both
  option values. In the false rows a normal return is expected.
  They do not assert a specific return value.
* **Bypasses.** In `tests/test_backoff.py::test_on_exception`
  (80–93) the decorator at 83 supplies no limit. The call at 92 fails
  three times, then returns true. It uses the changed forwarding call
  but skips the later give-up decision. Exhausting a finite wait
  iterator also uses a separate exception handler at sync 122–124 →
  124–126. In contrast, `test_on_predicate` (17–29) uses the separate
  export at 20, calls at 27 and succeeds on attempt three. It exercises
  unchanged `_decorator.py:27–120` and `_sync.py:23–78`. The async
  cancellation test also uses on_predicate at 598 → 603 despite
  its exception-oriented name.

Sixteen definitions reach the later give-up operation, sixteen
exercise the edited setup while bypassing that operation and 27
bypass both. All 32 affected definitions and 18 bypasses appear in
each engine's 50 selections. The two directly edited tests lead at
90. The unchanged sync and async max-tries tests sit at **14 and 36**,
respectively. Both retain score 50 through their own changed test
module. Even the sync predicate bypass at 20 has that same type of
evidence. The cache-specific proof cannot establish retry behavior.
The changed modules, handler setup and coroutine dispatch remain
intact in the input.

The top ten are already all affected in both populations, and all
affected tests were already selected. That leaves no room for a gain
under the declared fresh criterion on this pair. No later lead was
substituted and the scope remained frozen.
