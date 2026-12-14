# ULID calls through a module-valued fixture

**Both fixture callers enter the first two slots.** On the full change and
the production-only projection the first four unchanged picks now reach
`ulid/api/api.py::Api.new`. The first pick stays draft-affected. Top-ten
recall rises from 2/5 to 4/5 against the same [source labels](../real-bound-alias-v1/labels.json).
All 192 unchanged definitions have labels. Independent review is pending.
ULID informed this change and serves as regression data.

[Exact picks and misses](BUDGETS.md) · [Successor receipt](successor.json) ·
[Engine transition](../../benchmarks/module-fixture-v1-preservation.json) ·
[Previous report](../package-method-v1/successor.json)

## Unchanged-test budgets

The two projections have identical results on this population. Precision
excludes uncertain picks, which still consume slots. Recall uses all five
draft-affected unchanged definitions. No slot is empty.

| K | Precision before | Precision now | Recall before | Recall now | Uncertain now | Unnecessary now |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/1 | 1/5 | 1/5 | 0 | 0 |
| 3 | 2/2 | 3/3 | 2/5 | 3/5 | 0 | 0 |
| 5 | 2/4 | 4/4 | 2/5 | 4/5 | 1 | 0 |
| 10 | 2/7 | 4/7 | 2/5 | 4/5 | 3 | 3 |

At one slot the new first pick replaces issue 452. At three slots issue 463
and an uncertain creation benchmark move out. At five slots the two UUID
benchmarks move out. At ten slots the two invalid-argument tests move out.
The [ranking tables](BUDGETS.md) give the complete IDs and original ranks.
The remaining top-ten false positives are two standard UUID benchmarks
and an interface check. The benchmark callback and two mock-dependent
tests remain uncertain. Without a cap the analyzer still selects all 192,
including 5 TP, 184 FP, 0 FN, 0 TN and three uncertain selections.

## Source proof

The [frozen pair](../real-bound-alias-v1/case.json) compares
`b85fda2a71100e1729a6a77c0e937885602ca2f7` and
`c111067b72b38d105f4cda991d29d65a77ce0d03`. The production projection
keeps the base tests with all eight production changes. All ranges below
apply in both revisions unless marked. The analyzer reads source as data.

1. In [tests/test_api_package.py at 11–39](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/test_api_package.py#L11-L39),
   the direct pytest import and the two unaliased module imports precede
   the module-scoped fixture. Its only parameter is `request`. Line 39
   returns the selected module via `request.param`. The two other fixtures
   have different names. The captured conftest and test headers supply no
   competing fixture, mark or setup hook. The root import at
   `ulid/__init__.py:10` loads both children of `ulid.api`, adding a
   separate microsecond module at head. The package export at
   `ulid/api/__init__.py:16` serves the fixture-free callers. Using that
   default export for both fixture rows would lose the second binding.
2. **Default row.** [default.py at 7–19](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/default.py#L7-L19)
   constructs `api.Api(providers.DEFAULT)` at 10 and saves `API.new` at
   19. `ulid/providers/__init__.py:11` constructs the ordinary default
   provider without arguments. Its class at `ulid/providers/default.py:13–36`
   implements timestamp and randomness.
3. **Monotonic row.** [monotonic.py at 7–19](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/monotonic.py#L7-L19)
   saves the same method on a distinct instance constructed with
   `providers.MONOTONIC`. The [provider module](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/__init__.py#L8-L15)
   wraps that exact earlier `DEFAULT` at base 12 and head 13.
   `ulid/providers/monotonic.py:17–21` stores it, a fresh lock and two
   initial values. Lines 23–30 delegate the timestamp. Lines 32–57
   handle randomness under the lock. The additional head provider at
   line 12 of the provider module stores its own reference in
   `ulid/providers/microsecond.py:18–19` without replacing either binding.
4. In both rows `Api.__init__` at 42–49 stores only `self.provider`.
   Ordinary method lookup captures `new` on the constructed receiver.
   [Base 51–63](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/api/api.py#L51-L63)
   asks the provider directly for timestamp and randomness.
   [Head 51–62](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/api.py#L51-L62)
   asks for the pair via `self.provider.new()`. Both rows inherit
   `ulid/providers/base.py:20–29` at head. The graph stops at the edited
   `Api.new`, with no downstream claim about arbitrary provider instances.
5. At [lines 127–142](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_package.py#L127-L142)
   each undecorated test takes just `api`. Line 131 calls `api.new()` as
   the first argument of `isinstance`. Line 139 assigns the call result
   before `api.parse(value)`. The latter call at 140 remains unresolved.
   Each test gains one direct typed call at the actual invocation, with
   independent before and after ranges. The fixture itself makes no call.

## Selection and preservation

Both callers previously used a score-40 path through their module and the
root import at line 13. Those edges remain available. Four distinct
callers now give each one-hop call score 84 under the existing formula.
Stable ID breaks ties. Issues 452 and 463 keep their exact typed evidence
at 49 and 60 and move from 82 to 84. The only cleared diagnostics concern
the invocations at 131 and 139. The full graph retains all 678 prior
edges and the production-only graph retains all 647. Each gains two.

The API package test at 64–69 inspects the module export list. It keeps
its fallback, moving from rank 57 to 58. Issue 58 still ranks 109.
The separate provider export-list reader at
`tests/test_providers_package.py:11–16` stays at 151 and is the only
affected unchanged draft outside ten slots. Its dependency is on the
list edited at `ulid/providers/__init__.py` base 14 and head 15.

Including every definition, the 19 direct edits still lead the full head.
Its top ten cover 8/18 affected drafts. The complete production-only
projection covers 4/8 at ten slots both before and after. The two newly
promoted tests displace the old affected timestamp and randomness tests at
that budget. The gain in unchanged-test recall therefore does not increase
either whole-head top-ten count.

Run `make evaluate-package-method` to verify the archived predecessor and
`make evaluate-module-fixture` to replay the successor. The new command
checks the source transition, input pins, typed paths, retained graph,
diagnostics and all budget results before writing
`reports/module-fixture-v1.json`. Use
`.venv/bin/python -m scripts.evaluate_module_fixture --reverse` to reverse
snapshot order. The [architecture](../../docs/ARCHITECTURE.md#module-valued-pytest-fixtures)
describes scope and assumptions.
