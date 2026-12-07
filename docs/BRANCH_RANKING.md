# Branch-sensitive ranking on python-decouple

The archived predecessor at `aef41f9` and merged main at `2faa853` chose the same tests, scores and evidence. At one slot both chose `tests/test_env.py::test_env_bool_false`. Its required fixture enters the edited branch. The first test that explicitly asserts the space-preserving results from that branch ranked tenth. With only the production edit present, neither analyzer recommended any test.

## Selection and source evidence

The protocol admitted branch inputs established by source, including inputs outside the authored literal-mapping rule. It stopped at the first qualifying pair. The ledger contains 33 first-parent pairs from fuzzyfinder, 89 from mccabe and 18 from python-decouple. We corrected python-decouple’s declared owner from jazzband to HBNetwork before measurement. Mechanical history inspection reached the fourth repository while resolving the URL. No change from that repository entered the sample. [Protocol](../datasets/branch-ranking-v1/PROTOCOL.md) · [Revision-by-revision ledger](../datasets/branch-ranking-v1/search.json)

The MIT-licensed capture contains all nine supported Python files in each revision, the raw commits, both complete Git trees, license text, and auxiliary fixture files verified against Git blobs. Discovery found 46 definitions per revision, zero outside policy and zero unparseable files. Source labels and spans cover all 46. The labels credit reachability during required fixture setup, including module-scoped setup shared by several tests. A test can therefore be affected even if its assertion returns the same value. The 13 affected and 33 unaffected labels are drafts with independent review pending. None was labeled uncertain. [Capture and provenance](../datasets/branch-ranking-v1/case.json) · [Source rationales](../datasets/branch-ranking-v1/labels.json) · [Premeasurement freeze](../datasets/branch-ranking-v1/freeze.json)

| Path in both revisions | Evidence at the decision |
| --- | --- |
| Production edit | In `decouple.py:127–140`, the constructor splits file lines on the first equals sign and strips outer whitespace. Line 138 checks for matching end quotes on a string of length at least two. Only line 139 changes, from stripping every leading/trailing quote character to removing exactly one character at each end. |
| Branch taken | `test_env_support_space` at base lines 113–116 and head lines 117–120 requests `config`. Its module-scoped fixture at base 50–53 and head 54–57 patches the module’s open function with a stream containing the entire literal `ENVFILE`. Lines 36–37 contain single- and double-quoted space-prefixed values. Both enter the edit and give `' text'` in each revision. The head also adds four quote combinations to the shared input and assertions to `test_env_with_quote`. |
| Branch bypassed | `test_autoconfig_search_path` at lines 66–69 anchors its directory to the test module’s `__file__`. In a clean captured tree `AutoConfig` tries `settings.ini` then `.env` (lines 160–176). Only the latter exists in `tests/autoconfig/env/custom-path`. Lines 186–194 and 202–206 instantiate `RepositoryEnv` before the key lookup. The complete file is the single line `KEY=CUSTOMPATH`. Its value fails the quote guard in both revisions. |
| Rule boundary | The merged rule requires one source function with a literal-key membership test and an assignment in each arm on the same fresh dictionary. Here the changed expression slices a string after a compound length and endpoint check inside a file-reading constructor loop. Neither constructor satisfies the rule’s initial structural check. |

The source review assumes ordinary fixture injection, the captured checkout layout and the stream specified by the test double. It establishes static dependency paths and does not measure execution counts or runtime failures. Both complete upstream revisions can be located using the pinned commits. [Base source](https://github.com/HBNetwork/python-decouple/blob/a3f3081de2032f97ec009eb142f4a92fc84869ac/decouple.py#L127-L140) · [Head source](https://github.com/HBNetwork/python-decouple/blob/51bb2e034ab54fb0deda2d1fca702c312abdd230/decouple.py#L127-L140)

## Picks and misses

Both engines received the same 45 unchanged definitions, of which 12 were affected. The directly edited `tests/test_env.py::test_env_with_quote` was selected with score 90 and reported separately. The following IDs, in rank order, all have the prefix `tests/test_env.py::`. All 12 have score 50 and the same both-revision evidence type. Their stable IDs break the tie.

| Rank | Definition | Rank | Definition |
| ---: | --- | ---: | --- |
| 1 | `test_env_bool_false` | 7 | `test_env_no_interpolation` |
| 2 | `test_env_bool_true` | 8 | `test_env_os_environ` |
| 3 | `test_env_comment` | 9 | `test_env_percent_not_escaped` |
| 4 | `test_env_default_none` | 10 | `test_env_support_space` |
| 5 | `test_env_empty` | 11 | `test_env_undefined` |
| 6 | `test_env_empty_string_means_false` | 12 | `test_env_undefined_but_present_in_os_environ` |

| Slots | Combined and conservative picks | Missed affected IDs by rank | Precision | Recall |
| ---: | --- | --- | ---: | ---: |
| 1 | 1 | 2–12 | 1/1 | 1/12 |
| 3 | 1–3 | 4–12 | 3/3 | 3/12 |
| 5 | 1–5 | 6–12 | 5/5 | 5/12 |
| 10 | 1–10 | 11–12 | 10/10 | 10/12 |

All picks were draft-affected, with zero uncertain picks or unused slots in these two lists. The resolved-only list left every slot unused, missed all 12 at every budget, and had undefined precision. At unlimited budget the full pair selected all 13 affected definitions and none of the 33 unaffected. Across engines there were zero additions, removals, displacements, score changes or witness changes. [First result with exact IDs, per-budget misses and typed evidence](../datasets/branch-ranking-v1/first-result.json)

## What the fallback contributes

For each unchanged selection the retained path ends at `tests/test_env.py::<module>`. Holding production at base and applying just the companion test edit reproduces all 13 witnesses exactly. Holding tests at base and applying just the production edit produces zero selections. Each isolated report uses the frozen source pair for the other files and is validated against its own before/after indexes. The graph shows two missing links. The positive test has only an edge to its module and no fixture-injection edge to the local `config` fixture. The fixture has call edges to the `Config` and `RepositoryEnv` class nodes, but the latter has no edge to its edited constructor. The bypass test has a call edge to `AutoConfig`, without a resolved constructor-to-quote-guard path. These diagnostics explain why the combined precision alone cannot establish that the analyzer distinguished both branches.

The seed-isort-config ambiguity control still gives the first slot to `test_exclude` at score 90. Its setup delegates to Git before the file-existence decision. The historical audit also records independent module evidence. Its three-case rankings and the authored creation/rewrite results replay separately. [Settings and isort controls](FIXED_BUDGET_RANKING.md#controlled-settings-file-creation-and-rewrite)

Run `make evaluate-branch-ranking` offline. The gate checks frozen inputs and engine hashes, Git provenance, discovery, labels and spans, every retained witness, both isolated edits and the complete first measurement. The next accuracy experiment should target the production-only miss: resolve a module-local, directly requested fixture through its source-visible stream and constructor, with an empty stream and an unquoted stream as bypass controls. Require a same-revision path to the edited operation and measure whether that path improves the first slot on separate data.
