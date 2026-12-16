# ULID fixture receiver audit

**Both old tests call the real `Api.new` if ordinary fixture setup completes.**
The mock supplies the provider. The caller constructs a fresh API object.
In the production-only head the provider mock has no explicit configuration
for the new operation. Source establishes entry to the changed method but
cannot establish the result of the mock call, unpacking or assertions.

[Audit receipt](audit.json) · [Captured source and metadata](../real-bound-alias-v1/case.json) ·
[Frozen labels](../real-bound-alias-v1/labels.json) ·
[Predecessor budgets](../export-equality-v1/BUDGETS.md)

ULID is regression data. Labels are source drafts pending independent
review. Runtime outcomes are unmeasured. The audit reads the capture as
data and does not change the graph, scores or recommendations.

## Three source combinations

The two projections share the same base. The isolated head applies only
the eight production edits. The full head changes tests as well.

| Snapshot | Production | Tests | Explicit provider mock children |
| --- | --- | --- | --- |
| Shared base | `b85fda2a71100e1729a6a77c0e937885602ca2f7` | Base | `timestamp`, `randomness` |
| Production-only head | `c111067b72b38d105f4cda991d29d65a77ce0d03` | Base | `timestamp`, `randomness` |
| Full upstream head | Same head | Head | `new`, `timestamp`, `randomness` |

### Receiver and first dispatch

1. The [base test module](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/test_api_api.py#L7-L73)
   serves both sides of the isolated pair. The timestamp test at 58–64
   requests `mock_api`. The randomness test at 67–73 also requests
   `mocker` for `ANY` at 73. Their first executable statements at
   62 and 71 are each `mock_api.new()`. Neither test rebinds or patches
   the receiver. The checks at 64 and 73 come after dispatch.
2. Line 7 imports pytest. Under ordinary pytest lookup, the sole local
   function-scoped fixture at 24–29 requests the local function-scoped
   `mock_provider` at 13–21. Neither test is marked or parametrized.
   The sole [conftest](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/tests/conftest.py#L7-L337)
   has no competing registration, autouse replacement or source of
   `mocker`. The full head's separate `tests/test_providers_microsecond.py:47–54`
   patches clock functions inside a different fixture. It is outside these
   requests.
3. Line 10 imports `Api` directly from `ulid.api.api`. The receiver is
   constructed at 29 with `return Api(mock_provider)`. During ordinary
   package initialization, `ulid/__init__.py:10` loads API modules,
   `ulid/api/__init__.py:7` loads default, and `ulid/api/default.py:7–10`
   loads providers and the implementation and creates a separate singleton.
   The fixture never takes the package's saved `new` alias. The existing
   [initialization and fixture audit](../module-fixture-v1/README.md)
   covers the additional head module and both collection inventories.
4. In [base](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/ulid/api/api.py#L38-L63)
   and [head](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/api/api.py#L38-L62)
   the class at 38 has no base, metaclass option or decorator. Neither
   class body (38–260 and 38–259) overrides allocation or attribute
   lookup. The only constructor statement at 49 stores `self.provider`.
   No statement installs an instance attribute named `new`, exposes
   the receiver to the provider or redirects method lookup. The ordinary
   function at 51 binds to that instance. This proof stops at entry to
   `ulid/api/api.py::Api.new` in each revision.

### Provider and plugin boundary

The captured `tox.ini:1–6,15–20` includes Python 3.5–3.8. The captured
`Makefile:7–13` installs test requirements and targets tests excluding
benchmarks. The offline benchmark retains its own discovery population.
[Requirements at 9–15](https://github.com/ahawker/ulid/blob/b85fda2a71100e1729a6a77c0e937885602ca2f7/requirements/test.txt#L9-L15)
specify pytest 6.0.1 and pytest-mock 3.3.1 for that matrix in both
revisions. Neither the installed environment nor the plugin implementation
is in the capture. The audit assumes ordinary fixture delivery and normal
setup. It cannot prove plugin loading, successful creation of a spec mock,
absence of external patches or how a mock implements an attribute.

- **Shared base.** The import at test line 9 supplies `providers`.
  `ulid/providers/__init__.py:8–11` binds `Provider = base.Provider`
  and constructs `DEFAULT = default.Provider()`. Line 18 requests
  `mocker.Mock(spec=providers.Provider)`. The base spec at
  `ulid/providers/base.py:12–37` declares timestamp and randomness.
  Lines 19–20 configure child mocks with side effects pointing at the
  default methods in `ulid/providers/default.py:18–25,27–36`. Passing a
  bound method as a side effect does not itself run it. Base `Api.new:61–63`
  calls timestamp, then randomness with that value, then constructs a ULID
  if both return suitable values.
- **Production-only head.** Line 18 now passes the changed spec. Its
  [new method at 20–29](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/ulid/providers/base.py#L16-L29)
  would call timestamp and randomness on a real provider. The old fixture
  still configures only the two component mocks. At `Api.new:61` the
  receiver asks `self.provider.new()` for a pair. A spec alone supplies
  no source proof of delegation to that implementation. Do not infer that
  the component calls, unpacking, ULID construction at 62, or the old
  assertions succeed or fail.
- **Full head.** The [new fixture and replacement test](https://github.com/ahawker/ulid/blob/c111067b72b38d105f4cda991d29d65a77ce0d03/tests/test_api_api.py#L13-L66)
  add `provider.new = mocker.Mock(side_effect=providers.DEFAULT.new)` at
  19. The default class at 13–36 inherits the pair method. If the mock
  forwards, that method uses the real default receiver and its component
  methods. The API fixture at 25–30 still constructs a real instance.
  The replacement test at 59–66 calls it at 64 and checks the new mock
  at 66. This setup is absent from the isolated projection.

## What the analyzer actually records

All three IDs below have the prefix `tests/test_api_api.py::`. Ranks
are one-based across each projection's whole head. All three definitions
are excluded from the 192 common unchanged tests because the upstream
pair removes two and adds one.

| Test | Projection | Rank | Score | Chosen evidence |
| --- | --- | ---: | ---: | --- |
| `test_api_new_calls_provider_randomness` | Production only | 13 | 40 | Both revisions, module then import |
| `test_api_new_calls_provider_timestamp` | Production only | 14 | 40 | Both revisions, module then import |
| `test_api_new_calls_provider_new` | Full | 1 | 90 | After only, direct edit with zero edges |

The two score-40 witnesses start at 67–73 and 58–64 respectively,
lead to `tests/test_api_api.py::<module>` (1–93), then take the line 9
import to `ulid/__init__.py::<module>` (1–35). The separate graph edge
`tests/test_api_api.py::mock_api → ulid/api/api.py::Api` records the
constructor at 29 on both isolated sides and at 29 → 30 upstream.
Neither old test has a fixture edge or a call edge to the edited method.
The two removed tests have only before-side module edges in the full
pair and no head rank. The replacement's after-side module edge loses
to direct-edit evidence.

Six higher scores and six earlier score-40 IDs precede randomness.
The score tie puts randomness before timestamp. Both are budget misses
at every audited cutoff. The [receipt](audit.json) lists every pick,
miss and uncertainty at K = 1, 3, 5 and 10, plus edge IDs and both
source ranges. Precision excludes uncertain picks. Recall counts all
draft-affected definitions in that projection.

| K | Production-only precision | Recall | Full precision | Recall |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/8 | 1/1 | 1/18 |
| 3 | 3/3 | 3/8 | 2/3 | 2/18 |
| 5 | 5/5 | 5/8 | 4/5 | 4/18 |
| 10 | 6/9 | 6/8 | 8/10 | 8/18 |

The production-only tenth-slot cutoff includes one uncertain benchmark,
two unnecessary UUID benchmarks and the unnecessary method inventory.
Without a cap the analyzer selects 199/199 (8 affected, 188 unaffected,
3 uncertain) and 211/211 upstream (18 affected, 190 unaffected, 3 uncertain).
Neither has an uncapped miss. The two component-only tests remain
uncertain because mock spec inspection and setup effects are external.

## Follow-up and replay

A bounded resolver could follow a unique local function-scoped fixture
whose sole return constructs an explicitly imported ordinary class.
Verify the provider fixture's binding, the constructor's single inert
store, immediate method lookup and the unmodified test parameter in
the same revision. Allow the extra `mocker` parameter only where it
cannot intervene before the call. Keep the constructor and fallback
edges. Anchor a typed call at 62 or 71 to the real method. Stop before
provider delegation and retain the directly edited replacement's precedence.

Negative controls should include competing or indirect fixtures, an
overridden constructor or lookup, a shadowing instance attribute, class
patches, test-local rebinding, ambiguous setup, a method that only reads a
component, and proof in just one revision. A test that touches only the
mock must never inherit another test's call. Measure any improvement
separately without changing these labels or this audit.

Run `make evaluate-ulid-mock-api` offline. The gate checks the original
capture, the equality engine and report hashes, both rankings, and the
source traces independently. It writes `reports/ulid-mock-api-v1.json`
after matching the pinned receipt. To reverse input order, run
`PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_ulid_mock_api --reverse`.
