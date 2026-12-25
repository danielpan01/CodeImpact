# Inspect module decisions locally

Use Python 3.12 and the development environment at the repository root.
On a new installation run `make setup-python` once. The following
commands use the local, pinned comparisons without a running web
service or a network request. Paths and line numbers are relative to
the source captures. The comparison is a static draft, so keep the
full suite as the release check.

## Try two nearby tests

```sh
make compare-scope CASE=backoff_giveup FILTER=removed
make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate
make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate_max_time
```

The first explanation keeps the old one-hop witness visible, identifies
the parameterized sibling, and lists production declarations and possible
reads from each revision. The second stops on a local class. Even if the
draft says unaffected, that uncertainty keeps the recommendation.

```sh
make compare-scope CASE=cachetools_locked CANDIDATE=body BUDGET=10
make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::NoneWrapperTest.test_decorator
make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::DecoratorTestMixin.test_decorator_typed
make explain-scope CASE=humanize_private TEST=tests/test_time.py::test_date_and_delta
```

The disabled wrapper chooses the first branch before the locked
implementation could be defined. The typed key is outside the supported
key contract. Humanize preserves the longer module path and also shows
the direct call prefix. Only the latter changes the evidence.

## Audit a population or a single budget

```sh
make compare-scope GROUP=regression FILTER=removed
make compare-scope GROUP=stage-b FILTER=unaffected
make compare-scope GROUP=fresh REFERENCE=shipped BUDGET=5
make compare-scope CASE=polite_headers FILTER=unaffected
make explain-scope CASE=polite_headers TEST=tests/test_cache.py::test_expires_caps_a_longer_local_ttl FORMAT=json
mkdir -p reports
make compare-scope GROUP=all FORMAT=json > reports/module-scope-comparison.json
```

- `REFERENCE` accepts `http` (the frozen HTTP combined engine, default)
  or `shipped`. `CANDIDATE` accepts `combined` (default), `body` or
  `companion`. All comparisons are against the same source and labels.
- `POOL` defaults to `unchanged`. Use `whole_head` to include directly
  edited tests. `BUDGET` accepts `1`, `3`, `5`, `10` and `all`
  (default). Ranks are one-based in the chosen pool. Changing a cutoff
  does not change the decision to retain or remove a test.
- `FILTER` accepts `all`, `removed`, `retained`, `unaffected`,
  `missed`, `entered` or `displaced`. It controls only displayed rows.
  Counts, picks and misses still use every eligible definition.
- `GROUP` accepts a population such as `regression`, `derived`,
  `stage-a`, `stage-b`, `fresh` or `all`. It replaces `CASE`.
  Group budgets apply to each case independently.
- `FORMAT=json` emits a deterministic local CLI record. The old
  dashboard reader continues to use its own HTTP comparison format.
  No viewer or production API changes are required.

In explanation JSON, `original` records the HTTP witness. `decision`
includes the proposed source proof when available, the final action
and the first reported blocker. `paths.before` and `paths.after` are
the reachable subgraphs in caller-to-dependency direction, including
alternate edges and cycles. Each site gives caller start, caller end,
target start and target end, inclusive. A missing route in the static
graph cannot exclude dynamic behavior. For the older HTTP comparison
use `make explain-impact` with the same historical case and test ID.

## Verify from source

```sh
make audit-accuracy
make evaluate-http-dispatch
make evaluate-module-scope
PYTHONHASHSEED=73 make evaluate-module-scope SCOPE_FLAGS="--reverse --cold --verify-only"
make profile-scope
make benchmark-scope
```

The replay verifies the old implementation and measurement pins, new
source and candidate manifests, the first fresh result, raw resource
trials and complete assembled report. It writes only under `reports/`
unless `--verify-only` is supplied. A standalone benchmark prints
new timings without overwriting any decision. See [protocol](RELEASE.md),
[measured cost](PERFORMANCE.md) and [source verification](screen/TRACE.md).

## Read the result

A star marks a pick under the chosen cutoff. A dash means no rank
in that arm. The action always describes what the slice did to
the HTTP recommendation, even when comparing ranks to shipped.
`inherited` indicates an earlier exclusion. `repair` changes evidence
only. For a directly edited definition, the explanation switches to
whole head and reports both the requested and displayed pool.
The terminal view summarizes the witness, the reason and the checked
ranges. JSON includes all reachable edges and the underlying proposal.
A rejected proposal can still contain useful partial proof data.

The evaluator writes two local files under `reports/`. The complete
`module-scope-v1.json` holds the graph, source facts, measurements and
decision. In `module-scope-picks-v1.json`, look up
`cases[case_id][pool][cutoff]`. The cutoff is a string including `all`.
`scores` holds picks, misses and denominators for five arms.
`comparisons["http-combined"]` and the five other pairings expose
entrants, displaced tests and actual removals among the old picks.
An ID falling below K can remain recommended. Use `all` to see which
recommendations disappeared. The CLI's `removed` always uses that
uncapped comparison, and `removed_at_budget` covers only dropped picks.
The `uncapped_precision_win` flag is independent of the selected cutoff.

The [post-measurement safety review](SAFETY.md) is separate from the
original proposal. Replay refuses to certify any original exclusion
that would fail the additional checks. It never rewrites the first result.

## Try the guarded experiment on source strings

Run the following from the repository root in the CodeImpact development
environment. Only CodeImpact is imported. The two snapshot dictionaries
hold Python text. The example demonstrates the narrower body check, with
one test observing a binding and another entering the changed definition.

```python
from codeimpact.models import AnalysisRequest
from scripts.scope_safety import Experiment
from scripts.transfer_reference import settings

files = {
    "api.py": "def compute(x): return x + 1\n",
    "test_api.py": (
        "from api import compute\n"
        "def test_name(): assert callable(compute)\n"
        "def test_call(): assert compute(1) == 2\n"
    ),
}
pair = AnalysisRequest(
    base={"files": files},
    head={"files": files | {"api.py": "def compute(x): return x + 2\n"}},
)
run = Experiment()
report = run.analyze(pair, **settings()[0])
run.validate()
print(run.orders["combined"])
print(run.ledger["test_api.py::test_name"]["reason"])
```

The combined order is `['test_api.py::test_call']`. The `test_name`
decision says that only the stable binding is inspected. Use
`run.orders["body"]`, `run.orders["companion"]` and `run.orders["http"]`
to inspect the other projections. These are experimental orders.
Validate before using a result and keep the complete suite as the
merge check.
