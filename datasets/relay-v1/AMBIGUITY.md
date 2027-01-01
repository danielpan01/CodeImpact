# Relay identity review on history and Vantage

**318 of 341 ambiguous test results have a reproducible structural obstacle.**
For the remaining 23, a separate trace reproduced 14 refusals during
proof checking and nine during call-chain verification. All 341 keep
their prior recommendations and ambiguous status. No operation was nominated for
these historical comparisons. A successful address match alone could not
establish agreement with a reviewer's intended edit.

The [identity producer](../../scripts/relay_identity.py) proposes a pair
of addresses from the inherited test's arrival record. Each address includes
kind, owning symbol and span. The [independent checker](../../scripts/relay_identity_check.py)
requires one common edit for the pair under **both** tie policies of its
own aligner. It also validates each source route and requires independent
reach and call-chain evidence.

## Where correspondence fails

Each count is a change and head-test ID. The 311 historical results come
from 68 changes, the 30 Vantage results from seven. Grouping within each
change by the sets of distinct observed addresses on the two sides leaves
just 79 and 12 groups respectively. A single shared issue can affect many
tests. None of these counts estimates selection errors or attainable gains.

| First observable structural obstacle | History | Vantage | Of those, both checker alignments pair all observed addresses |
|---|---:|---:|---:|
| Multiple producer addresses for one edit | 128 | 2 | 121 |
| Arrival address absent from producer marks | 6 | 0 | 0 |
| More than one AST route at a span | 39 | 13 | 51 |
| Producer pair lacks independent link | 44 | 2 | 0 |
| Source validation rejects the owner | 84 | 0 | 84 |
| Structural checks pass, general reach checker refuses | 1 | 13 | 14 |
| Structural checks and reach pass, witness check fails | 9 | 0 | 9 |
| Total | 311 | 30 | 279 |

The order is diagnostic. First check producer pairing, then syntax routes,
independent links and source validation. The actual verifier may stop
earlier during proof replay. Five historical results in the first row also
have a route collision. No result is counted twice in the table.

**What the two alignments settle.** Compare each distinct recorded base
address with each distinct recorded head address, counting shared checker
edit IDs *within* one alignment. Ignore chain multiplicity only for this
comparison. Early and late tie choices gave identical link counts in all
341 results. For 253 historical and 26 Vantage results both give a
one-to-one pairing on the observed addresses, with one shared edit per
pair. This includes one result with two pairs, `toolops_retry` /
`test_file_cache_edge_cases`. Other unobserved addresses can belong to
the very same edit. A unique observed link gives no guarantee that either
syntax route or the caller's execution path is unique.

Both alignments give zero links in the other 58 historical and four
Vantage results. In 61 of these, neither recorded side matches a checker
form. In `init-read_guard`, only the head assignment matches. The full
ordered inventories of edit forms differ between tie choices in just 21
results, all in `rtry_context`. Neither policy links their recorded import
bindings. Switching tie preference alone resolves none of this population.

## Representative evidence

Coordinates use one-based lines and zero-based UTF-8 byte columns with
exclusive ends. Paths below are inside the corresponding source captures.

* **Several statements share an edit.** `backoff_limits` contributes 47
  results. For `test_on_exception` in `tests/python35/test_backoff_async.py`,
  the producer groups three base addresses with four head addresses in
  `backoff/_decorator.py::on_exception.decorate`. The observed assignment
  at base 163:8–41 and nonlocal declaration at head 155:8–58 share a checker
  edit. That does not establish statement-level correspondence across the
  entire group. In `vantage_339` / `test_retail_exact_raw_units` the
  producer groups one assignment with three statements. The checker
  identifies smaller operands on line 63 of `insightnexus/analytics.py`.
* **Address kind differs.** All six missing producer marks are recorded
  bindings. In `dagflow_jitter` / `test_key_canonicalises_values`, the
  checker lists the same spans as operations in `src/dagflow/task.py::task.wrap`
  at base 145:18–98 and head 155:18–160:13. In `toolops_retry` /
  `test_mcp_definition_conversion`, a binding pair instead coincides
  with a gap at base 293:8 and an operation at head 337:8–66 of
  `toolops/decorators.py`. Treating all kinds as interchangeable could
  mistake a use of an edited binding for execution of its initializer.
* **Coincident spans.** Of the 52 route collisions assigned to this row,
  51 involve a call and its enclosing expression statement. Both occupy
  base 124:12–44 of `src/config/abc.py` for `vantage_308` /
  `TestConfig.test_load_from_dict`. The other collision in
  `transfer-exit-setup` is a zero-width boundary at base 11:16 in
  `tests/test_client.py`. It is both the end of a function body and a
  module boundary. These imply different execution phases.
* **The independent grammar locates another part of the edit.**
  `rtry_context` / `TestTimeout.test_custom_exception` names complete
  import statements at base 7:0–37 and head 6:0–40 of
  `tests/test_timeout.py`. The checker lists binding points at 7:23 and
  6:17. For `life_plot` / `test_ascii_fallback` the receipt names a test
  expression inside line 252 of `tplot/figure.py`, while the checker
  identifies a larger block and boundary. In `resilient_delay` the
  binding is an annotated assignment. The verifier's narrow allowance
  for a plain single-name assignment and its exact right side does not
  cover annotated assignments.
* **The declared owner differs from lexical evaluation scope.**
  `maps_quota` accounts for 82 results. The default in
  `googlemaps/client.py` at base 55:36–38 and head 57:36–38 belongs to
  `Client.__init__` in the receipt. Its expression is evaluated during
  construction of the class, so the AST route gives scope `Client`. In
  `guard-default` the corresponding scopes are `_step` and the module.
  In `prism_318` the mark names `Forge.__init__.<lambda>` but the
  verifier drops anonymous scope components before comparing owners.
  All 84 have unique checker links. A future model could record the
  declaration owner and evaluation scope separately and verify both.

## Why 23 structurally compatible records still fail

The original [Relay verifier](../../scripts/relay_identity_check.py)
rejected all 23 again on the archived sources and proof records. The
following checks distinguish the first refusal on each trace. They
describe the behavior of the static interpreters. No captured tests ran.

| Case and head definition | Count | First refusal |
|---|---:|---|
| `vantage_061`, the 13 ambiguous `test_Command_*` definitions in `tests/test_abcmd.py` | 13 | General reach checker reports a binding on the base side |
| `life_representation` / `test_basic_repr_direct_binding` | 1 | General reach checker cannot bound dynamic name changes |
| `policy-{arity,opaque,raises}` / `test_attempt` | 3 | All base witnesses excluded after exceptions |
| `transfer-dispatch-{arity,mutated,partial_duplicate,raises,unknown_policy}` / `test_attempt` | 5 | All base witnesses excluded after exceptions |
| `prism_159` / `Testl3wtransformerMethods.test_empty` | 1 | Base callback call site has a different span |

**Checker choice explains 14 proof refusals.** Relay calls the
[general reach checker](../../scripts/reach_check.py) even when the receipt
was issued under the [metaclass extension](../../scripts/metaclass_reach_check.py).
For the 13 Vantage tests the receipt describes an operation in
`abcmd/__init__.py::MetaCommand.__new__` at base 173:48–57. The general
checker reports a binding at exactly those coordinates. Its chain ends
at the test, omitting the class construction step into `__new__`.
For example, the receipt for `test_Command_caches_templated_functions`
includes the class definition at `tests/test_abcmd.py` 225:4–229:16.
The other ambiguous test in this change, `test_error_handler_decorator`,
was already counted under missing independent links.

The historical `life_representation` claim names the call at
`tests/test_basic.py` 46:18–41 into `EasyRepr.__call__` and the operation
at `easyrepr/descriptor.py` 85:22–29. The general checker stops with
`undecided: outside code runs a function that changes names by their text`.
The historical metaclass checker accepted all 14 original reach records
in a separate comparison. This isolates a coverage gap between the two
checkers. The extension's success does not establish that the complete
Relay witness check would pass.

**An arrival before a later exception explains eight witness refusals.**
All eight retry controls record the base gap at `again/retry.py` 120:16
and head assignment at 122:16–52 inside `perform`. The general checker
examined two scripts on each side per test. All 32 recorded the matching
event and exact chain before ending in a modeled uncaught exception.
[The original comparison](../../scripts/reach_check_compare.py) considers
recorded events before deciding whether to set the script aside. It
accepted all eight proofs. Relay's `witnessed` skips every script marked
`aside` before matching events. Its two base scripts per test therefore
contribute zero witnesses. The required set is nonempty and the check
returns false before inspecting the head witnesses. Counting such a
script would require a decision about the contract for events retained
on exceptional paths.

**The remaining refusal is a callback span.** In `prism_159` the base
gap in `L3wTransformer.text_to_sequence` at 144:8 agrees, as do the
callers and callees. In `l3wtransformer/l3wtransformer.py` the receipt
uses the inner `map(...)` at 174:19–175:52 as the lambda call site.
The checker's event uses the outer `list(map(...))` at 174:14–175:53.
The general checker permits nested spans in the same statement. The
stricter Relay chain digest differs, leaving no matching event on the
single base script.

## Reproduction and limits

This diagnostic used the existing development preview with SHA-256
`3d6368cc6a1c4350eccf81bcb872eabedb399a2079565522235597635dfdd912`.
It checked each stored proof digest and both source-map hashes against
the archived records. The structural pass ran in one process with no
proof replay. The follow-up replayed only the 23 structurally compatible
records in isolation. Neither pass used the new prospective panel, made
predictions, changed labels or executed captured source.

The following condensed structural check uses the ordinary development
report path after replay. Run it with the project interpreter from the
repository root. It compares link multiplicities without assuming that
edit numbers are stable across alignments.

```python
import json
from collections import Counter
from pathlib import Path

from scripts import evaluate_metaclass_flow as meta, reach_check as rc
from scripts import relay_identity as ri, relay_identity_check as check
from scripts.operation_record import digest
from scripts.relay_site import SIDES, address

def cases(path):
    return json.loads(Path(path).read_bytes())["cases"]

old = cases("reports/metaclass-flow.json")
report = cases("reports/relay/report.json")
wanted = {k: {s: v["record"]["proof"] for s, v in row["identities"].items()
              if v["record"]["finding"] == "ambiguous"} for k, row in report.items()}
wanted = {k: v for k, v in wanted.items() if v}

def classify(cat, opts, rec, checks, seen, coverage):
    loc = [sorted({address(a) for a in rec[k]["arrivals"]}) for k in SIDES]
    edges = [{(x, y): n for x in loc[0] for y in loc[1]
              if (n := len(check.links(a, (x, y))))} for a in checks]
    assert edges[0] == edges[1]
    coverage["paired" if edges[0] else "no link"] += 1
    if edges[0]:
        assert all(n == 1 for n in edges[0].values())
        assert all(sorted(p[i] for p in edges[0]) == loc[i] for i in range(2))
    out = cat.describe(rec)
    if out["finding"] == "ambiguous":
        for i in range(2):
            for x in loc[i]:
                if not cat.by_address[i, x]:
                    return "multiple marks" if x in seen[i] else "missing mark"
                assert len(cat.by_address[i, x]) == 1
        assert any(len(cat.index[i, x[1].partition("::")[0]][x[2]]) > 1
                   for i in range(2) for x in loc[i]
                   if (i, x[1].partition("::")[0]) in cat.index)
        return "route collision"
    if not edges[0]:
        return "missing checker link"
    for row in out["arrivals"]:
        for i, k in enumerate(SIDES):
            if not check.validate_site(cat.files[i], row[k], rec["test"],
                                       revision=cat.revisions[i], **opts):
                return "source validation"
    return "trace separately"

for get in (meta.history, meta.vantage):
    count, coverage = Counter(), Counter()
    for cid, c in get(set(wanted), False)[0].items():
        row = report[cid]
        prior = row["prior"]
        opts = dict(test_files={s.partition("::")[0] for s in prior["discovered"]},
                    direct=prior["direct"])
        cat = ri.Catalog(c.base, c.head, **opts)
        assert list(cat.revisions) == row["sources"]
        seen = [{(m.kind, m.symbol, m.span) for m in ri.marks(side)}
                for side in ri.alignment.align(c.base, c.head)]
        checks = [rc.aligned(rc.frozen(c.base), rc.frozen(c.head), late)
                  for late in (False, True)]
        if checks[0].places() != checks[1].places():
            coverage["different inventories"] += len(wanted[cid])
        claims = c.former | old[cid].get("claims", {})
        for sid, sha in wanted[cid].items():
            rec = claims[sid]["record"]
            assert digest(rec) == sha and rec["test"] == sid
            count[classify(cat, opts, rec, checks, seen, coverage)] += 1
    print(get.__name__, count, coverage)
```

For `trace separately` only, the follow-up called
`check.verify(c.base, c.head, rec, None, cat.describe(rec), **opts)`
with the original limits. An isolated Python trace recorded the return
values of `rc.check` and `check.witnessed`, the script ends and events
at `rc.follow`, and the outstanding witness set. The nine reach successes
returned false at `witnessed` line 199 for missing witnesses (eight)
or line 196 for a script lacking an exact match (one). The other 14
returned a refusal from `rc.check` before reaching `witnessed`. For those
14 only, `scripts.metaclass_reach_check.check(c.base, c.head, rec)`
provided the separate historical comparison. No alternate checker or
relaxed match was used to revise a Relay result.
