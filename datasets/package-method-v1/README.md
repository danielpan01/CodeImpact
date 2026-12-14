# Fixture-free calls through a package re-export

**An affected test now takes the first slot.** On both inputs,
`tests/test_bugs.py::test_github_issue_452` rises from 107th to first
among the 192 unchanged definitions. The same proof moves issue 463
from 108th to second. The decoder in issue 58 keeps its score-40 fallback
and rank 109. No recommendation was added or removed.

ULID is now regression data. These are static dependencies against
[source drafts](../real-bound-alias-v1/labels.json). Independent review
remains pending. The earlier [multi-file comparison](../real-bound-alias-v1/README.md)
preserves the search, license, snapshots, source hashes and first measurement.
The production-only head uses all eight production edits and the old tests.

[Exact budget picks and misses](BUDGETS.md) · [Successor receipt](successor.json) ·
[Engine transition](../../benchmarks/package-method-v1-preservation.json)

## What changed in the ranking

The two inputs have the same unchanged-test results at every budget.
Unknown outcomes consume a slot. Only classified picks enter precision.
All five affected drafts count toward recall. No slots are unused.

| K | Prior precision | Current precision | Prior recall | Current recall | Uncertain now | Unnecessary now |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Undefined | 1/1 | 0/5 | 1/5 | 0 | 0 |
| 3 | 0/2 | 2/2 | 0/5 | 2/5 | 1 | 0 |
| 5 | 0/3 | 2/4 | 0/5 | 2/5 | 1 | 2 |
| 10 | 0/7 | 2/7 | 0/5 | 2/5 | 3 | 5 |

The previous first pick was the uncertain benchmark callback
`tests/benchmarks/test_creation.py::test_ulid_new`. It moves to rank 3.
At ten slots the two incoming tests displace the unaffected
`test_create_randomness_bytes_returns_ulid_instance` and
`test_create_randomness_float_returns_ulid_instance` in
`tests/test_api_package.py`. Three affected tests remain outside the budget.

| Unchanged rank | Missed ID | Remaining link |
| ---: | --- | --- |
| 55 | `tests/test_api_package.py::test_new_returns_ulid_instance` | The module-valued fixture supplies the receiver at line 131. |
| 65 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | The same fixture supplies the receiver for generation at line 139 before identity parsing. |
| 151 | `tests/test_providers_package.py::test_package_has_dunder_all` | This reads the changed provider export list, a data dependency. |

The fallback still selects every unchanged test without a cap. Both engines
have 5 TP, 184 FP, 0 FN, 0 TN and three selected uncertainties for
classified precision 5/189 and recall 5/5. Among the ten current picks,
the fallback includes two standard UUID benchmarks, the API name-list
check and two invalid construction arguments as unnecessary picks. The
benchmark callback and two mock-dependent setup paths remain uncertain.

### Including directly edited definitions

| Scope | Issue 452 | Issue 463 | Issue 58 | Uncapped TP / FP / FN / TN | Uncertain selected |
| --- | ---: | ---: | ---: | --- | ---: |
| Full head, 211 selected | 126 → 20 | 127 → 21 | 128 → 128 | 18 / 190 / 0 / 0 | 3 |
| Production only, 199 selected | 109 → 1 | 110 → 2 | 111 → 111 | 8 / 188 / 0 / 0 | 3 |

On the full head, 19 directly added or modified tests score 90.
Their precedence leaves all four budgets unchanged, led by
`tests/test_api_api.py::test_api_new_calls_provider_new`. The full top ten
cover 8/18 affected drafts. On the production-only head, issue 452 takes
first place. Ten slots now cover 4/8 instead of 2/8. That list also
includes two old mock tests that the upstream change removed. See
[all four budgets for each head](BUDGETS.md) for the exact IDs.

## Source proof

Both revisions were inspected as data. The links below refer to the
[base](https://github.com/ahawker/ulid/tree/b85fda2a71100e1729a6a77c0e937885602ca2f7)
and [head](https://github.com/ahawker/ulid/tree/c111067b72b38d105f4cda991d29d65a77ce0d03)
frozen in [case.json](../real-bound-alias-v1/case.json). The binding
and call-site lines are shared unless specified.

1. [The import at 12](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/test_bugs.py#L7-L12)
   binds the child package `api`. The root initializer at 10 loads
   `.api` and imports its provider modules. The added microsecond import
   at head leaves the child binding intact. Line 19 on the root exports a
   different name in the root namespace. These callers use the child.
2. [The child initializer at 7 and 16](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/__init__.py#L7-L16)
   loads `.default` and copies `default.new`. In
   [default.py at 7–19](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/default.py#L7-L19)
   the relative imports identify the sibling implementation module and
   the parent package's providers. The assignment at 10 constructs
   `api.Api(providers.DEFAULT)`. The plain constructor at 42–49 stores
   that exact argument in `self.provider`. There is no replacement
   constructor, lookup hook or instance write to `new`. Line 19 captures
   the instance and ordinary method together.
3. [Provider construction at 8–13](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/__init__.py#L8-L13)
   creates `DEFAULT` from `default.Provider()` at 11. Its
   [concrete class](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/default.py#L13-L36)
   implements the two abstract operations. The other provider constructors
   store the reference without replacing it. Their API instances are
   distinct. The clock selection, constant constructors, type declarations,
   re-exports and test collection are included in the initialization audit.
4. At [base 51–63](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/api/api.py#L51-L63)
   the bound method asks for timestamp and randomness directly.
   At [head 51–62](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/api.py#L51-L62)
   it asks for the pair through `self.provider.new()`. The default class
   inherits [Provider.new at 20–29](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/base.py#L20-L29).
   This explains the source dependency for this instance. The graph
   stops at the changed `Api.new`. Other instances can have different providers.
5. [Issue 452 at 49 and issue 463 at 60](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_bugs.py#L43-L61)
   call the saved method without arguments. In the first test the argument
   runs before `copy.deepcopy` can use its result. The second assigns it
   directly. The subsequent assertions do not supply the evidence.
   [Issue 58 at 25](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_bugs.py#L15-L26)
   calls the static decoder on a supplied string. Its decoder at base
   237–248 and head 236–247 decodes Base32 and constructs a model without
   generating a timestamp or randomness pair.

## Evidence and replay

Both changed explanations previously ended at `ulid/__init__.py::<module>`
through `tests/test_bugs.py::<module>` and the import at 12. They now use
one `call` edge each to `ulid/api/api.py::Api.new` with the exact invocation
and method ranges above. The two distinct callers give each score 82
under the existing formula. Stable ID breaks the tie. Issue 58 retains
its original two-hop path. The full graph keeps all 676 earlier edges
and the projection keeps all 645. Each gains only those two calls.
The only cleared warnings are the unresolved `api.new` calls at 49 and
60. The separate `copy.deepcopy` diagnostic remains.

Run `make evaluate-real-bound-alias` for the frozen comparison and
`make evaluate-package-method` for the successor. The latter checks both
original engines, the archive and transition hashes, each old graph edge,
the exact caller and target spans, and all selections and budget rows.
It writes `reports/package-method-v1.json` only after matching the
[successor](successor.json). Use
`.venv/bin/python -m scripts.evaluate_package_method --reverse` for
reversed file order. See the [architecture](../../docs/ARCHITECTURE.md#package-re-exports-of-bound-methods)
for supported shapes and limits.
