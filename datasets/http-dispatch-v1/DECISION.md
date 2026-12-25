# Release decision

**Retain the successor as a reproducible offline experiment.** Keep the
production recommendation algorithm and both public report schemas as
they are. The dashboard and offline inspection tools are independently
reviewable. Any future production integration requires a new decision.

The [predeclared rules](RELEASE.md) and [frozen manifest](freeze.json)
precede inspection of Stage B. The [first result](first-result.json)
records the decision in full. The broad regression message in that
receipt is explained by two weaker witnesses, with no protected
membership losses or decreases in affected pick counts.

| Criterion | Finding |
| --- | --- |
| One genuine gain over all four references on the same blind case, pool and K or uncapped | **Failed.** No such point across 6 × 2 × 5 comparisons. The original 243/243 unchanged hits leave no uncapped gain available. Some fixed budgets still have room. |
| No lost affected, uncertain or unclassified selections | Passed for full membership. See [fixed-budget displacements](EXCHANGES.md) for individual changes below a cutoff. |
| No protected affected-count regression | Passed for every reference, pool and budget. |
| No weaker resolved witness | **Blocked.** Two observations relative to shipped. No additional weakening relative to transfer. |
| Valid paths and exclusions | Reconstructed the candidate graph and source sites for each case. Seven isolated bilateral exclusions. No new exclusion on B. |
| Resource limits | **Failed.** Two time ceilings exceeded. All RSS checks passed. See [raw measurements](resources.json). |
| Offline safety and scope | No new production runtime or benchmark-specific lookup. The inference boundary receives source, driver metadata and settings. Review labels and operation judgments enter only after the order is fixed. |
| Determinism and compatibility | See [recorded commands and hashes](COMMANDS.md) and the [validation record](../../docs/VALIDATION.md). Neither can override the other failures. |

## Inherited evidence difference

In both `humanize_private` and its derived `init_companions` projection,
the shipped engine reports `tests/test_time.py::test_date_and_delta`
with a direct call to `src/humanize/time.py::_date_and_delta`. The
original test calls at 70 and 73 survive in the graph. The earlier
offline engines append a module-initialization hop, giving conservative
priority 40 instead of 83. The combined experiment inherits that path.
The [older source review](../initialization-impact-v1/TRACE.md)
describes the unchanged executable body. The single underlying test is
draft unaffected. The frozen check still counts both observations.
No protection was narrowed after the fact.

## Remaining work

1. Investigate classifying initialization, registration and body edits
   separately. On B, 129 of the 130 unnecessary recommendations end at
   modules. Scrape.do exceptions and Politeclient rate limiting alone
   account for 80. A package or module path by itself cannot justify
   a negative. Require both revisions, independent paths and controls
   with eager side effects before withholding anything.
2. Keep operation labels separate. Prove source-owned retry drivers
   through a wider range of fixtures and adapters only with explicit
   external contracts. Preserve the cold replay and compare new work
   against these now-public controls and a newly reserved sample.
3. Profile work on out-of-scope projects and unchanged modules before
   trying new fast paths. Do not cache candidate results or cut out
   independent source validation. Test budgets with headroom so that
   changing the identity of already affected picks cannot be mistaken
   for a gain.
