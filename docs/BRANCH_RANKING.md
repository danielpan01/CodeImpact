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

Run `make evaluate-branch-ranking` offline. The gate checks frozen inputs and engine hashes, Git provenance, discovery, labels and spans, every retained witness, both isolated edits and the complete first measurement. The production-only miss motivated the follow-up audit below.

## Can the production-only edit reach the space assertion?

**The capture establishes the intended data flow. It leaves the implementation of the context manager that installs the stream unresolved in both revisions.** The audit therefore recovered zero IDs and added zero evidence paths. The original engines and measurement remain the reference. The following ranges are inclusive.

| Step | Base → head evidence | What the source establishes |
| --- | --- | --- |
| Fixture request | `tests/test_env.py:113–116` → `117–120`; fixture at 50–53 → 54–57 | The undecorated test has one required parameter, `config`. The only same-module provider of that name is a parameterless function decorated with `@pytest.fixture(scope='module')`. The similarly named fixture in `tests/test_ini.py:40–43` belongs to its own module. The captured tree has no conftest or pytest plugin registration that overrides this request. Under conventional pytest collection, all 13 requesters share the prepared object. |
| Patched name and lifetime | `tests/test_env.py:4–15`, 52–53 → 56–57; `decouple.py:6,130` in both | The patch target is the literal module attribute `decouple.open`, originally imported from `io`. The fixture constructs `StringIO(ENVFILE)` before entering the context and supplies it as `return_value`, with `create=True`. The stream name binds to `io.StringIO` on Python 3 and `io.BytesIO` on the Python 2 path. If entry installs the expected replacement, the nested constructor and its file iteration run inside the context. Normal context exit precedes returning the finished Config to pytest. No patch needs to outlive setup. |
| Construction | `tests/test_env.py:6,53` → `:6,57`; `decouple.py:44–51,93–101,123–146` | Both called names are explicit imports from the captured module. On the definitions shown, `RepositoryEnv → RepositoryEmpty → object` has ordinary construction, no custom metaclass or allocator, and a direct `RepositoryEnv.__init__`. It receives `'.env'` and the default UTF-8 encoding. Only after it returns does `Config.__init__` store the repository. The graph records the calls from the fixture to both **class** nodes in each revision. A class-node edge alone does not certify execution of line 139. |
| Decision and result | `tests/test_env.py:36–37`; `decouple.py:127–140` | Setup reads the whole stream, splits each eligible line at the first equals sign and trims whitespace before testing the endpoints. Both quote delimiters surround a leading space plus `text`. Base strips quote characters, head slices one character from each end, and both produce `' text'`. The unquoted `IgnoreSpace` row yields `'text'`. Input selection precedes the later environment/key lookup at lines 68–84. |

In the base stream exactly two rows pass the guard. The captured head adds two more passing rows, `KeyHasTwoSingleQuote` and `KeyHasTwoDoubleQuote`, and two mismatched-quote rows that bypass it. For the two new passing inputs, stripping would give `Y`; slicing preserves the inner single or double quotes. This comparison uses literal data. On the **production-only projection**, both sides use the base test file and its two passing rows. [Base test and fixture](https://github.com/HBNetwork/python-decouple/blob/a3f3081de2032f97ec009eb142f4a92fc84869ac/tests/test_env.py#L18-L116) · [Head test and fixture](https://github.com/HBNetwork/python-decouple/blob/51bb2e034ab54fb0deda2d1fca702c312abdd230/tests/test_env.py#L18-L138)

### Where the evidence stops

The test imports `patch` from the external `mock` package. Neither supported snapshot contains that implementation. Both copies of `requirements.txt:1–3` pin `mock==2.0.0`, `pytest==3.2.0` and `tox==2.7.0`. Both copies of `tox.ini:4–8` independently request bare `mock` and `pytest` and run `py.test`. Travis invokes tox for Python 2.7 and 3.6. The head adds a workflow invoking tox for Python 2.7 and 3.7. Neither test workflow installs the requirements file or supplies a resolved environment manifest. The release workflow publishes distributions. A version written in the development requirements cannot identify the implementation loaded by these test commands. [Pinned requirements](https://github.com/HBNetwork/python-decouple/blob/51bb2e034ab54fb0deda2d1fca702c312abdd230/requirements.txt) · [Tox environment](https://github.com/HBNetwork/python-decouple/blob/51bb2e034ab54fb0deda2d1fca702c312abdd230/tox.ini) · [Head test workflow](https://github.com/HBNetwork/python-decouple/blob/51bb2e034ab54fb0deda2d1fca702c312abdd230/.github/workflows/main.yml)

The supplied string identifies the **intended** target, but the constructor's global name lookup depends on external entry installing a callable on that same module object. Its call must yield the exact fresh stream whose context entry and iteration expose those rows. `create=True` and the `return_value` keyword describe the request; neither implements it. The pinned source does not establish those effects or which pytest implementation collected the local scoped fixture. Even granting ordinary fixture injection and exact constructor dispatch, the patch boundary alone breaks the same-revision proof. Using the machine's installed packages would provide evidence about a different environment.

### Controls and exact ranking outcome

- **Captured bypass.** `test_autoconfig_search_path` explicitly anchors its search to the test module. The regular file `custom-path/.env` contains only `KEY=CUSTOMPATH`. It supplies one unquoted value and zero passing rows. Both engines leave the test unselected. The separate default-encoding test at `tests/test_autoconfig.py:91–99` requests an empty read from external `mock_open`; that request has the same external evidence limitation.
- **Authored controls, excluded from metrics.** Substituting an empty or unquoted stream in the production-only pair yields zero passing rows under the independent data check. Replacing the patch import with an unknown adapter or the fixture decorator with a dynamically chosen decorator supplies no same-revision witness. Both bypass and target remain unselected in all four variants. These negative controls do not demonstrate positive analyzer recall. Run `.venv/bin/pytest -o addopts=-q tests/test_decouple_stream_audit.py` for the two revision traces, graph check and four variants.
- **Production-only pair.** Selected IDs, newly recovered IDs and recommendation paths are all empty. The 12 unchanged affected IDs in the [rank table](#picks-and-misses), plus `tests/test_env.py::test_env_with_quote` (unchanged in this projection), all request the fixture and remain unselected. The two class calls are partial graph evidence. The graph has neither the fixture edge from the target nor an edge from the class node to the edited initializer.
- **Full pair.** Picks and misses are identical for both engines. With one slot, rank 1 is picked and ranks 2–12 are missed. With three, ranks 1–3 are picked and 4–12 are missed. With five, ranks 1–5 are picked and 6–12 are missed. With ten, ranks 1–10 are picked and 11–12 are missed. All 12 unchanged witnesses end at the test module with score 50 and revision `both`; the test-only edit independently reproduces each. The directly edited quote test keeps score 90 outside the budgets. There are no uncertain selections or displacements. [Exact IDs, scores and revision evidence](../datasets/branch-ranking-v1/first-result.json)

A fresh positive benchmark should supply the replacement through a source-owned provider whose entry and restoration are captured, or pin the actual test environment and include the relevant patch implementation. It should exercise both a quote-producing and a bypassing input through the same constructor before testing a new resolver.

## Authored direct stream-to-constructor benchmark

`make evaluate-fixture-stream-budget` compares the engine archived at `2b571d89ff84f1b503de710bb29e69b71086191c` with the fixture-stream successor. All four tests, their local fixtures, and their labels were frozen before measuring the original ranking. The paired sources differ on one line in the constructor’s matching-quote arm. This is an authored reachability benchmark. The labels express source dependencies and the sources are analyzed as data. [Frozen pair](../datasets/fixture-stream-budget-v1/snapshot.json) · [Four labels and rationales](../datasets/fixture-stream-budget-v1/labels.json)

| Unchanged definition in `test_records.py` | Source at the branch | Label | Predecessor → successor |
| --- | --- | --- | --- |
| `test_quoted` | The fixture calls `Record(StringIO('""tea""'))`. Reading the fresh stream yields two quotes at each end. Stripping the delimiter gives `tea`; slicing a single pair gives `"tea"`. | Affected | Missed → first pick, score 70 |
| `test_empty` | The zero-length string fails the length check before indexing. | Unaffected | Unselected in both |
| `test_plain` | The endpoints of `tea` fail the quote check. | Unaffected | Unselected in both |
| `test_variable` | A pytest verbosity option chooses between quoted and unquoted values. The pair supplies no option value. | Uncertain | Unselected in both |

In each revision the witness starts at `test_records.py:34`. The typed fixture edge identifies the declaration at lines 6–8. The constructor invocation at line 8 supplies a call edge to `records.py:2–6`. Line 5 checks the quote pair and line 6 performs the edited assignment. Both revisions independently support the whole path. The successor adds these two edges and keeps all 15 existing edges, including the original fixture-to-class call. [Original picks and graph](../datasets/fixture-stream-budget-v1/first-result.json) · [Successor picks and graph](../datasets/fixture-stream-budget-v1/successor.json)

| Slots | Original picks / affected misses | Successor picks / affected misses | Unused slots, original → successor |
| ---: | --- | --- | --- |
| 1 | None / `test_quoted` | `test_quoted` / none | 1 → 0 |
| 3 | None / `test_quoted` | `test_quoted` / none | 3 → 2 |
| 5 | None / `test_quoted` | `test_quoted` / none | 5 → 4 |
| 10 | None / `test_quoted` | `test_quoted` / none | 10 → 9 |

The combined and resolved-only lists have identical outcomes. Recall rises from 0/1 to 1/1 at every budget. Original precision is undefined with zero picks; successor precision is 1/1. The conservative-only lists stay empty for both engines. No test was displaced.

**Real-repository control.** The successor also replays python-decouple with the working engine and compares the complete result with its frozen counterpart, including the graph digest, witnesses, rankings, and both isolated edits. There are zero real recoveries or displacements. The production-only projection still selects nothing. The full pair still selects 12 unchanged tests at score 50 and the directly edited test at score 90. The companion test-only edit independently supplies every retained witness. A source-visible binding to a fresh stream was available only in the authored case.
