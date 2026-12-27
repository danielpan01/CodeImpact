# Retry preparation and independent reconstruction

The [frozen lifecycle trial](../lifecycle-flow-v1/PERFORMANCE.md) exceeded the shipped medians by 25.151% on python-aioretry and 20.303% on Riprova. The caps remain 25% and 20%. Changes below apply only to the offline successor.

## What the profile motivated

The initial cold developer profile showed that both workloads spent most of analysis inside the shipped analyzer. On python-aioretry the remainder included the policy proof and a second transfer pass over the same caller. On Riprova it included the version isolation scan and async dispatch. The frozen isolation implementation already shares unchanged syntax where eligible, reducing a 50-scan inventory to 27 scans. We kept those checks intact. The short lifecycle proposal phase was a poor optimization target.

The [preparation layer](../../scripts/safeperf_engine.py) intervenes only beneath the offline package experiment for source changes eligible for the inherited retry contracts. It creates request-local objects without changing any class, module or process setting globally. The production analyzer, prior implementations, selection rules, edge constructors, scoring and historical receipts remain intact.

* For the async contract, two accepted caller headers require `AsyncRetrier`. The other requires `functools`. An ASCII source missing both cannot match any of the three headers. Non-ASCII source always proceeds to the parser because identifiers can normalize during parsing. Apply this check independently to both revisions and narrow only the transient candidate list passed to the existing bilateral resolver. Keep the full list when it exceeds the caller cap. Every graph upgrade still applies to the original report. This filter cannot remove a recommendation.
* For the policy and transfer contracts, accept the shared scope only for one caller module with a passive namespace in each revision. The same reserved-name and clock checks apply. Imports needing the special sys or functools transformation go through the original routines. Each side builds a separate read-only names mapping and its own provider facts. The two proof stages consume these within a single analysis. Both still trace each relevant invocation and verify all required graph evidence. Preparation falls back to the historical path when either side fails.
* Validation reruns the frozen bilateral functions on the pre-upgrade report for **all** original candidates, including those absent from the prepared proof. It reconstructs the provider independently. It then runs the inherited graph validation and isolation replay. Signatures, proofs and bypasses must agree. No source index survives the request. The focused regressions also alter source, exceed a cap, switch syntax modes, reuse an engine and remove proof records after inference.

## First developer diagnostic

Run the following from the project root.

```sh
.venv/bin/pytest --no-cov tests/test_safeperf_engine.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.safeperf_profile
```

The [first profile](proof-profile.json) records the exact request hashes, stable output signatures, instrumented function counts, inclusive time, own time and individual CPU samples. Measurements used Python 3.12.0 and overlapped historical evaluation jobs. The comparison isolates the inherited lifecycle engine with and without retry preparation. Both use `cold=True`, new analysis objects, separate revisions and validation. The diagnostic runs in **one** process. Each configuration has an instrumented pass followed by four uninstrumented observations alternating which configuration runs first. Existing runtime and analyzer-owned pattern caches may be warm. Inclusive profiling times overlap. Do not sum nested functions or attribute all differences in total parsing counts to the optimization.

| Workload | Caller scope calls | Full analysis CPU median, ms | Full validation CPU median, ms | Stable signatures |
| --- | --- | --- | --- | --- |
| python-aioretry | 4 → 2 | 110.776 → 107.302 | 57.437 → 77.170 | equal |
| Riprova | 12 → 4 | 294.453 → 287.174 | 521.895 → 603.163 | equal |

For python-aioretry, the instrumented policy caller scope fell from 5.695 to 2.585 ms. Both runs still traced 15 policy calls and 16 transfer calls. For Riprova, the eligibility check took 0.177 ms and the caller scope fell from 14.144 to 6.135 ms. Both runs traced 24 async calls. The version inventory still ran 27 scans in analysis and 50 during validation. The additional instrumented bilateral reconstruction alone took 46.028 ms on python-aioretry and 36.268 ms on Riprova.

The measured trade-off is fewer candidate-scope checks and more independent validation. The combined analysis and validation cost increased in this diagnostic. These CPU observations cannot establish a release speedup. Only the first quiet-host fresh-process wall-clock and peak RSS trial determines the resource gate.
