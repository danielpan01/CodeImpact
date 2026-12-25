# Run and inspect the comparison

Use the project root and Python 3.12. Node 24 is the CI frontend
runtime. A fresh environment needs the project's dependencies once.
None of these commands installs dependencies of the analyzed projects.

```sh
make setup
make check-fast
make dev
```

Open [the dashboard](http://127.0.0.1:5173/). Choose **Load demo**,
limit the list to **Top 1**, switch back to **All ranks**, open a test,
inspect **Before** and **After** and follow **Open changed code**.
Use **Back to test** to recover context. A limit controls review only.
Keep the complete test suite as the release gate.

## Five minutes with the evidence

In another terminal, run the following from the project root. The CLI
reads local pinned results. It does not call GitHub or require a server.

```sh
make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged
make explain-impact CASE=httpx_retry_sleep TEST=tests/test_transport.py::test_async_failed_request ENGINE=combined
make explain-impact CASE=httpx_retry_sleep TEST=tests/test_transport.py::test_async_successful_request ENGINE=combined
make explain-impact CASE=httpx_retry_sleep TEST=tests/test_retry.py::test_retry_validation_negative_total ENGINE=combined FORMAT=json
make explain-impact CASE=aiohttp_methods TEST=tests/test_client.py::test_add_trace_request_ctx ENGINE=combined
make compare-impact GROUP=regression POOL=unchanged BUDGET=all
make compare-impact GROUP=stage-b POOL=whole_head BUDGET=5 FORMAT=json
mkdir -p reports
make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged FORMAT=json > reports/httpx-comparison.json
```

1. Compare the two async tests. The failed request reaches the delay.
   The successful one returns before it, but still reaches changed
   construction. Compare ranks separately from affected counts.
2. In the validation example read the removed witness, incoming keyword
   and ordered guards under `detail.evidence.ledger`. The constructor
   call remains real even though it cannot reach the edited assignment.
3. The aiohttp example has no recommendation in either list. Read
   the first unproved call. When no query reaches a specific point,
   the CLI explicitly reports that its location is unknown.
4. Open [Compare experiments](http://127.0.0.1:5173/?compare),
   choose **Open comparison**, select `reports/httpx-comparison.json`
   and search for `test_async_failed_request`. Expand the old and new
   paths. See [desktop and mobile workflows](../../docs/DASHBOARD_REVIEW.md).
   The local viewer accepts only the single-case comparison format.
   The offline verifier independently checks provenance.

## How to read a result

Use `CASE` with an exact case ID, `TEST` with the complete stable ID,
`BUDGET` with 1, 3, 5, 10 or `all` and `POOL` with `whole_head` or
`unchanged`. The default case is `httpx_retry_sleep`. The default
comparison uses transfer and combined at five unchanged picks.
`FORMAT=json` returns deterministic machine-readable output.
`GROUP` selects either a population or repository for aggregate scores
across available arms. Supported populations are `authored`, `control`,
`derived`, `regression`, `group-a`, `group-b`, `response-control`,
`stage-a` and `stage-b`.

| Engine | Meaning |
| --- | --- |
| shipped | Unchanged production implementation |
| async | Frozen async dispatch |
| policy | Frozen retry policy |
| transfer | Frozen policy transfer successor |
| constructor, response, exits | Only that new inference slice over transfer |
| dependency | All three inference slices with ordinary score ordering |
| ranking | New ordering on transfer evidence alone |
| combined | All three slices and new ordering |

Stage B exposes only the four references and combined. Outside the
budget, a rank still indicates a recommendation. A missing rank means no
recommendation. Each comparison lists every eligible test, including
draft misses. Entering or leaving a budget differs from entering or
leaving the full list. A requested directly edited test is explained in
the whole-head view. Scores are review heuristics. The `tier` field
precedes the ordinary score when experimental ranking is enabled.
`operation_review` records the independent draft labels and the frozen
combined proof only, identified by `proof_engine`. Read each engine's
own `operations` and `evidence` for its capabilities.

## Reproduce the experiment

```sh
make audit-accuracy
PYTHONHASHSEED=11 make evaluate-http-dispatch
PYTHONHASHSEED=11 make evaluate-http-dispatch IMPACT_FLAGS=--reverse
PYTHONHASHSEED=73 make evaluate-http-dispatch
PYTHONHASHSEED=73 make evaluate-http-dispatch IMPACT_FLAGS="--reverse --cold"
make profile-impact
make benchmark-impact
make check
make verify-pilot
cd web
npm run format:check
npm run build
npm run test:e2e
npm run quality:container -- visual
npm run quality:container -- a11y
```

The new gate verifies the [freeze](freeze.json) and immutable results.
Normal replay uses validated reference receipts for history and Stage A,
reruns the candidate on every case and recomputes all four references on
new response controls and Stage B. Cold mode also reruns the four older
reference analyses, checking all scores, witnesses, pools and report
digests. Each mode validates source data, new graph proofs, the removal
ledger, metrics and the original resource decision. The standalone
benchmark generates fresh measurements. It never rewrites the gate.
Run sequentially when saving the same report. Add `--verify-only` to compare in memory without writing a report. The output under
`reports/` can be regenerated. Never refresh a historical pin to make
a failure pass.
