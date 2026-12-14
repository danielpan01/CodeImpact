# Imported bound methods on a fresh ULID change

**The first pick did not improve.** Against the same 192 unchanged
definitions, neither frozen engine found any of the five draft-affected
tests in its first ten picks. Both selected every test without a cap.
The unchanged test that calls the captured method ranked 53rd.
A neighboring bypass ranked 55th. Their evidence and scores were the same.

This is a **multi-file comparison** on one real change. The initial
single-module search found no qualifying pair. Its ranking result is
**unmeasured**. I added the single-module restriction during search design.
After reviewing the source and before measuring, I recorded a
[separate decision](MULTI_FILE.md) to admit supporting production files.
That comparison takes the first eligible pair in the original order.
It measures how the two engines handle the whole feature, including the
provider and package edits. It cannot isolate an effect of the alias
assignment alone. No ranking was used to select or replace the change.

[Exact picks, misses and revision witnesses](BUDGETS.md) ·
[First measured report](first-result.json) · [Draft review](labels.json) ·
[Source and engine pins](freeze.json)

## Search and provenance

The [protocol](PROTOCOL.md) fixes the repository order, cutoff, budget
and stopping rule. The [ledger](search.json) lists every adjacent pair,
changed paths and reason. Neither project had been used in earlier
CodeImpact datasets. All upstream material was read as data from Git
objects. There was no checkout, installation, import or upstream test run.

| Project in order | Screened | No package Python edit | Other exclusions |
| --- | ---: | ---: | --- |
| [ahawker/ulid](https://github.com/ahawker/ulid) | 100 | 76 | 9 version bumps, 10 earlier function-based API changes, 3 multi-module changes, 1 unrelated property edit and 1 unused provider method removal |
| [pallets-eco/blinker](https://github.com/pallets-eco/blinker) | 100 | 64 | 36 package edits without a test invoking the imported signal alias |

The cutoff was December 31, 2025 UTC. In ULID pair 2, the
[hex change](https://github.com/ahawker/ulid/commit/143713cfb8929530d32b3f7537f332fd0ef1e713)
is in `MemoryView.hex`. The apparent `api.parse(value.hex)` route reads
[the standard UUID's hex string](https://github.com/ahawker/ulid/blob/143713cfb8929530d32b3f7537f332fd0ef1e713/tests/test_api_package.py#L167-L175)
before calling the parser. In pair 15, [Api.new](https://github.com/ahawker/ulid/blob/1e3876a84477298eaa156333c78b898be69895be/ulid/api/api.py#L51-L63)
still calls two individual methods when the unused provider method is
removed. In Blinker the module exports
[`default_namespace.signal`](https://github.com/pallets-eco/blinker/blob/c3364059663df1ddce32799d6b1922af89a345f6/src/blinker/base.py#L483-L508).
The [test](https://github.com/pallets-eco/blinker/blob/c3364059663df1ddce32799d6b1922af89a345f6/tests/test_signals.py#L204-L216)
constructs its own namespace and calls `ns.signal` directly.

The supplemental search stops at **ULID pair 9**. Pair 1 changes tests,
pairs 3–5 change documentation, and pairs 6–8 change version metadata
or packaging. Pair 2 is the unrelated property change above.
The [selected change](https://github.com/ahawker/ulid/commit/c111067b72b38d105f4cda991d29d65a77ce0d03)
adds a microsecond provider and changes how the API requests a pair
of timestamp and randomness bytes.

| Snapshot | Commit | Root tree | Python files | Python bytes | Discovered |
| --- | --- | --- | ---: | ---: | ---: |
| Base | [b85fda2a71100e1729a6a77c0e937885602ca2f7](https://github.com/ahawker/ulid/tree/b85fda2a71100e1729a6a77c0e937885602ca2f7) | `b1c77a8fa82d37d71bed700100d70371f101b53a` | 39 | 153,068 | 199 |
| Head | [c111067b72b38d105f4cda991d29d65a77ce0d03](https://github.com/ahawker/ulid/tree/c111067b72b38d105f4cda991d29d65a77ce0d03) | `49f8155bd75455ade1c5225598c8a688b5c8bdc9` | 43 | 162,014 | 211 |

The [capture](case.json) contains both raw commits, complete tree inventories,
blob IDs, file hashes, supported sources and the other 35 blobs per side
including the [Apache-2.0 license](LICENSE), copyright 2017 Andrew R. Hawker.
No excluded Python files, parse failures or test-shaped definitions outside
discovery were found. The **full** inputs include eight production paths
and ten test paths changed upstream. The synthetic **production-only**
head applies all eight production changes to the base, retaining its old
tests and fixture setup. It has 41 files and 199 discovered definitions.
Changing only `Api.new` would reference a missing provider method.

## Source evidence before measurement

The [source drafts](labels.json) cover the union of 213 IDs with definition
ranges, production and fixture citations, and rationales. Independent
review is pending. There are no unreviewed definitions. The 192 common
bodies are textually unchanged, including decorators. The full pair adds
14 definitions, edits five and removes two. The production-only view
includes both removed tests and the five old bodies. The common
competition excludes all seven of those base tests in both views.

Labels concern dependency on the production change under ordinary import
and fixture delivery on a common supported interpreter, such as CPython
3.8 in the captured tox matrix. Reading the changed provider export list
counts even if an assertion checks only its type. A direct edit is scored
separately from the production label. An assertion about an unchanged
clock or provider type can bypass the edit even if the test itself changed.

1. The unchanged [test fixture](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_package.py#L13-L39)
   imports the default and monotonic modules. Its literal rows and
   `return request.param` yield those modules, despite the docstring
   referring to an instance. The same two rows are present at base.
   The [positive at 127–131](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_package.py#L127-L142)
   calls `api.new()` on line 131. The adjacent identity parse calls it
   at 139. The [bypass at 64–69](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_package.py#L64-L69)
   reads the API's unchanged list type without invoking generation.
2. In both revisions [default](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/default.py#L7-L20)
   and [monotonic](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/monotonic.py#L7-L20)
   construct `api.Api` on line 10 with their corresponding provider.
   The ordinary class stores that argument on line 49. Neither custom
   lookup nor an instance write masks the method. Line 19 saves
   `new = API.new` in each module. The new third provider is registered
   separately. It does not replace these instances or join the fixture.
3. At [base lines 51–63](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/api/api.py#L51-L63)
   the method calls `timestamp()` then `randomness(timestamp)`.
   At [head lines 51–62](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/api.py#L51-L62)
   it requests `self.provider.new()`. Both fixture providers inherit
   [the new base implementation](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/base.py#L16-L29),
   which makes the two calls. The microsecond override has its own tests.
4. The two [bug regressions](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_bugs.py#L43-L61)
   reach the same change directly through `from ulid import api` and
   `api.new()` at 49 and 60. The package re-exports `default.new`
   at `ulid/api/__init__.py:16`. The fifth unchanged affected test
   reads the modified `ulid.providers.__all__` binding. It is distinct
   from the API interface bypass with the same test name.
5. The three uncertain tests remain visible. The benchmark passes
   `ulid.new` to an external benchmark fixture without a captured
   invocation. Two single-component API tests use external mock setup
   with a provider spec. The full head also configures a side effect
   from `providers.DEFAULT.new`. The old spec's observation of the
   added member is unresolved. No runtime test outcomes are claimed.

## Observed rankings

Both CodeImpact engines use the [same settings](freeze.json), score and
stable-ID tie-break. There are **zero changed test picks, scores or typed
witnesses between engines**. Independent runs of both engines produced
the same stable digest for each scope. The [receipt](first-result.json)
stores each identical report once and maps both revisions to it.

The full pair has 14 direct edits with head-only evidence, five direct
edits with before and after ranges, and 192 conservative paths supported
in both revisions. Production-only has 199 conservative paths in both
revisions. Neither input has a resolved-call, fixture or mixed-revision
witness. The graph may still contain calls outside the selected paths.

| Universe | Selected | TP | FP | FN | TN | Uncertain selected / missed | Classified precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged in either view | 192/192 | 5 | 184 | 0 | 0 | 3 / 0 | 5/189 | 5/5 |
| Full head | 211/211 | 18 | 190 | 0 | 0 | 3 / 0 | 18/208 | 18/18 |
| Production-only head | 199/199 | 8 | 188 | 0 | 0 | 3 / 0 | 8/196 | 8/8 |

| K | Unchanged precision, recall | Full-head precision, recall | Production-only precision, recall |
| ---: | --- | --- | --- |
| 1 | Undefined, 0/5 | 1/1, 1/18 | Undefined, 0/8 |
| 3 | 0/2, 0/5 | 2/3, 2/18 | 0/2, 0/8 |
| 5 | 0/3, 0/5 | 4/5, 4/18 | 0/3, 0/8 |
| 10 | 0/7, 0/5 | 8/10, 8/18 | 2/7, 2/8 |

The [rank tables](BUDGETS.md) identify every pick and affected miss.
All unchanged picks have conservative evidence. The leading
`tests/benchmarks/test_creation.py::test_ulid_new` is uncertain, so
classified precision is undefined at one slot. Its score-40 module edge
covers 12–16 and its import is at 9 in both revisions. The two following
tests pass standard UUID generators to the benchmark. All ten full-head
picks instead use direct changed-test evidence, led by the new
`tests/test_api_api.py::test_api_new_calls_provider_new` at score 90.
The two production-only hits at ranks 7 and 8 are the old mock tests
removed from the full pair. Their evidence is conservative.

The focal caller and bypass have separate module edges at 127–131 and
64–69, followed by the same import at line 13 to `ulid/__init__.py::<module>`
in both revisions. No call edge enters `Api.new` in either index. The
resolver developed on shortuuid [stops at eight source files](../../src/codeimpact/local_receivers.py#L506-L532)
and requires a unittest method with a loop and a direct length assertion.
ULID exceeds that limit even at base. Its callers are module-level pytest
functions with qualified aliases, including module-valued parameters. The
analyzer never binds this test's `api` parameter to the two modules.
Its fallback cannot distinguish invocation from an interface check.

**Next accuracy step.** Start with the simpler, fixture-free
`tests/test_bugs.py::test_github_issue_452` at unchanged rank 107.
Prove the explicit package re-export from `api.new` through
`default.new` to the captured method, including the provider argument,
before handling the module-valued fixture. Use `test_github_issue_58`
as the static decoder bypass. Retain fallback for ambiguous imports
and measure any first-pick improvement on the frozen drafts. This sample
should serve as regression data if it informs that work.

## Reproduce

Run `make evaluate-real-bound-alias` offline. It validates all input,
review and engine pins, both Git trees, source ranges, discovery and typed
revision evidence. It runs both engines on both pairs and compares the
complete result with the first receipt before writing
`reports/real-bound-alias-v1.json`. Stable report digests omit only
`stats.elapsed_ms`. Use `.venv/bin/python -m scripts.evaluate_real_bound_alias --reverse`
to reverse the order of files in both snapshots.

To independently check the entire exclusion history, supply bare Git
object stores containing the pinned tips named `ulid.git` and
`blinker.git` in one directory. Run
`.venv/bin/python -m scripts.evaluate_real_bound_alias --mirrors /path/to/directory`.
This verifies the cutoffs, first parents and changed paths of all 200
pairs. The eligibility rationales are source judgments recorded in the
ledger. The normal gate requires neither mirrors nor network access.
