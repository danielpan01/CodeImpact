# Fixed-budget ranking benchmark v1

At ten tests per change, CodeImpact's combined ranking found **19 of 38** draft-affected unchanged tests. It used 22 of the 30 available slots. Resolved-only found nine with ten picks. The twelve additional conservative picks contained ten draft-affected and two draft-unaffected tests. No resolved pick was displaced at any measured budget.

## Sample and source labels

The protocol fixed the search order, cutoff, eligibility, budgets and stopping rule before measurement. The search considered first-parent changes through December 31, 2024. The decision ledger has 113 entries: eight through the selected pyproject-hooks change, 100 for add-trailing-comma, two through the strip-tags change and three through the seed-isort-config change. Mechanical path/count screening read up to the declared 100 commits per repository; eligibility and selection stopped at the first qualifying change. The final two reserve repositories were unnecessary. No selected change was replaced. [Protocol](../datasets/fixed-budget-v1/PROTOCOL.md) · [Cutoff heads and decision ledger](../datasets/fixed-budget-v1/search.json)

| Repository and selected change | Base → head | Supported Python files, base/head | Head tests | Direct edits | Unchanged affected / unaffected / uncertain |
| --- | --- | ---: | ---: | ---: | ---: |
| pypa/pyproject-hooks, remove the child script directory from backend import lookup | `60a72a08` → `7e0dbe47` | 23/23 | 29 | 1 | 21 / 5 / 2 |
| simonw/strip-tags, open CLI input in binary mode | `479d73ac` → `85e2f16d` | 6/6 | 3 | 1 | 1 / 1 / 0 |
| asottile/seed-isort-config, preserve indentation when rewriting config | `8e958de9` → `c3dda8d6` | 4/4 | 26 | 3 | 16 / 7 / 0 |

The inputs contain raw Git commit objects, full recursive tree inventories, all supported Python source, per-file SHA-256 hashes and the root licenses (MIT, Apache-2.0 and MIT respectively). The strip-tags parameter YAML and pyproject-hooks sample backend configuration are included as source-review data. The gate verifies blob identities and complete supported snapshots against the Git trees. Each pair has its exact first parent. [pyproject-hooks capture](../datasets/fixed-budget-v1/hook_search_path.json) · [strip-tags capture](../datasets/fixed-budget-v1/cli_binary_input.json) · [seed-isort-config capture](../datasets/fixed-budget-v1/isort_indentation.json)

Discovery found 56 base definitions and 58 head definitions, including two new tests and three modified tests. The source inventory found zero outside-policy test-shaped definitions, zero unparseable files and zero base-only tests. All 58 head definitions have a source rationale and revision spans. Affected labels refer to the dependency exercised, including a lookup or conversion on which an assertion depends. The 53 unchanged definitions form the common ranking universe. Independent review is pending. No upstream code was run. [Frozen source drafts](../datasets/fixed-budget-v1/labels.json) · [Engine, settings and input hashes](../datasets/fixed-budget-v1/freeze.json)

## Reading the ranking

Each change gets its own K slots. The combined list uses the current score, descending, with ascending stable test ID for ties. The two filtered lists preserve this order. A resolved path must reach a changed definition via calls or fixture injection and calls, with every edge supported in the same revision. A conservative path uses the retained module/import witness. The validator rebuilds the two source indexes and checks edge kinds, direction, revision evidence and ranges. Mixed-revision paths have their own category and can appear only in combined. Direct edits are checked from the source spans and reported separately.

Precision uses affected / classified picks. Recall uses affected picks / **all** draft-affected unchanged definitions, including those without any recommendation. Each fraction in the table shows precision followed by recall. An empty classified list has undefined precision; the JSON stores a null value and the zero denominator. Uncertain picks consume slots and are excluded from classified precision.

| K per change | Combined precision · recall | Resolved precision · recall | Conservative precision · recall | Unused slots, combined / resolved / conservative |
| ---: | --- | --- | --- | ---: |
| 1 | 2/3 · 2/38 | 0/1 · 0/38 | 2/3 · 2/38 | 0 / 2 / 0 |
| 3 | 6/8 · 6/38 | 2/3 · 2/38 | 4/8 · 4/38 | 1 / 6 / 1 |
| 5 | 10/12 · 10/38 | 4/5 · 4/38 | 6/10 · 6/38 | 3 / 10 / 5 |
| 10 | 19/22 · 19/38 | 9/10 · 9/38 | 10/15 · 10/38 | 8 / 20 / 15 |

**Per change at K=10.** pyproject-hooks combined and conservative each picked nine affected tests out of ten, with recall 9/21. strip-tags picked one out of two, with recall 1/1. Both resolved lists were empty. In seed-isort-config the combined and resolved lists each picked nine out of ten, with recall 9/16; the three conservative picks were all unnecessary. With one change per repository, its per-repository result equals its per-change result.

**Fallback contribution.** At K=1, 3, 5 and 10, fallbacks added 2, 5, 7 and 12 picks respectively relative to resolved-only. They filled otherwise unused slots in the two repositories without resolved recommendations. The combined list at K=10 missed 19 draft-affected tests. Eight had no recommendation at any budget, and eleven ranked below the cutoff. Both uncertain definitions were outside every budget. The conservative witness for `test_setup_py` ranked below ten; `test_intree_backend_loaded_from_correct_backend_path` had no recommendation. All five direct edits were selected. The sample yielded zero mixed-revision witnesses and zero resolved fixture-injection witnesses. Several tests use pytest fixtures such as tmpdir or monkeypatch, but this sample does not measure recall for a changed dependency reached only during fixture setup.

## What the picks reveal

- In pyproject-hooks, the first pick, `tests/test_call_hooks.py::test__supported_features`, has evidence ending in its **own changed test module**. The draft labels it affected through the child process's backend lookup. Agreement on the ID gives no evidence that the analyzer resolved the subprocess. Eight affected definitions in unchanged `tests/test_hook_fallbacks.py` have no witness, including `test_get_requires_for_build_wheel`.
- In strip-tags, both candidates have the path through the test module to `strip_tags/cli.py::<module>`. Stable ID order puts the affected CLI test before the unaffected sibling that calls the library directly. K=1 therefore has perfect classified precision for this one change; K=3 already includes both tests.
- In seed-isort-config, score 90 puts `test_exclude` alongside direct callers of the edited `main`. Its temp directory has no settings file, so it creates one without consulting the edited setting expressions. The call edge is valid and the pick is unnecessary against the draft. At K=1 the stable-ID tie breaks in its favor.

## Offline replay and exact picks

Run `make evaluate-fixed-budget` from the CodeImpact root. It checks the source freeze, verifies every recommendation, compares the full result to the pinned measurement and writes `reports/fixed-budget-v1-evaluation.json`. CI runs the same gate. For reverse file and case order, use `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_fixed_budget --reverse`. Report digests exclude only `stats.elapsed_ms`.

The first-result JSON contains exact ordered IDs, affected, unnecessary and uncertain picks, misses, unused slots and ratio numerators/denominators in every budget. Its `cases` section retains all selected witnesses, ranges and scores, including direct edits. The `repositories` and `pooled` sections qualify IDs by case. The per-budget `delta_from_resolved` lists entering conservative/mixed picks and displaced resolved picks. For example:

```sh
jq '.cases.hook_search_path.budgets["10"]' reports/fixed-budget-v1-evaluation.json
jq '.pooled["5"].delta_from_resolved' reports/fixed-budget-v1-evaluation.json
```

The frozen first measurement is SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`. [First measurement with exact IDs](../datasets/fixed-budget-v1/first-result.json)

**Follow-up from the first measurement.** The audit below traces one missed pyproject-hooks definition through the default runner and named child hook, with the mocked runner as a bypass control. These three changes now serve as regression data. A separate fresh fixture-first sample is needed to estimate setup-only recall or fallback displacement where both lists compete for slots.

## Child-process audit of the wheel requirements fallback

The unchanged `tests/test_hook_fallbacks.py::test_get_requires_for_build_wheel` remains a draft-affected miss. The source fixes the requested runner, hook name and package resource name. Neither revision ties the resource handed to the child interpreter to the captured script bytes across the external test context. There is no complete same-revision witness and hence no successor ranking. The edited production definition is the child **`main`**. The child hook and `_build_backend` are unchanged.

The trace below uses base `60a72a084b1f6cf64aa4be49aa1e971511cc5659` and head `7e0dbe471dbf922097c30b315410f87f37217a01`. Single ranges apply to both revisions. Paths beginning with `_impl` or `_in_process` are relative to `src/pyproject_hooks/`. All files were inspected as data. [Pinned files, review data and Git trees](../datasets/fixed-budget-v1/hook_search_path.json)

| Step | Source and finding |
| --- | --- |
| Test setup | `tests/test_hook_fallbacks.py:1–12,15–26` imports `testpath.modified_env` before importing the caller. The plain test requests no fixtures. It passes literal `"pkg2"` to its own `get_hooks`, which reads the package's TOML in binary mode. The captured `tests/samples/pkg2/pyproject.toml:1–3` names `buildsys_minimal`. Its blob is verified as review data and is outside the analyzer's Python inputs. `tests/compat.py:3–8` uses stdlib tomllib on 3.11+ and external tomli otherwise. |
| Runner and payload | `src/pyproject_hooks/__init__.py:6–13` re-exports the caller. In `_impl.py:129–156`, omitting the optional arguments selects `default_subprocess_runner`, sets the absolute source directory, leaves the backend path unset and stores `sys.executable`. After construction the test enters `modified_env({"PYTHONPATH": BUILDSYS_PKGS})` and calls the method with an empty dictionary. Lines 182–198 pass the literal hook name and `{"config_settings": {}}` to `_call_hook`. |
| File and arguments | `_impl.py:28–35,378–398` writes `{"kwargs": {"config_settings": {}}}` to a fresh control directory and enters the script resource context. The command is `[python, abspath(str(script)), hook_name, td]`, with cwd set to the pkg2 source directory. Lines 8,70–83 bind stdlib `check_call`, copy the inherited environment and overlay the backend variable. Omitting the backend path adds no override for an already inherited `_PYPROJECT_HOOKS_BACKEND_PATH`. |
| Script identity | `_impl.py:11` imports the resource helper. In `_in_process/__init__.py:7–21`, both feature branches request `_in_process.py` relative to `__package__`. One uses `resources.path`, the other `resources.files(...).joinpath(...)` and `as_file`. The package has one candidate regular-file blob at that relative name in each tree, base `49c42033f41420416db32d0b3244aa7da01b46ab` and head `0645b0c2b94de54d18d9e00492749ebd1b4c1bda`. The absolute path is produced by the installed package's resource loader and may be temporary. The source contains no comparison of the resource with either blob. |
| Child initialization and edit | Given the captured script, `_in_process/_in_process.py:15–25` imports dependencies before dispatch or path cleanup. It defines the hook at 123–134, the whitelist at 331–341 and `main` at 344. The script guard at base 372–373 / head 379–380 calls `main`. Lines 344–350 check argument count and the literal hook against the whitelist. **Only head**, lines 352–356, computes the script directory and removes it from `sys.path` if present. Reaching the changed definition and taking the removal branch are distinct claims. The lookup of the named hook via `globals()` follows at base 351 / head 358. |
| Backend and return | Base 353–357 / head 360–364 read `input.json` and invoke the selected hook with its kwargs. The wheel hook calls `_build_backend` at 128. Lines 58–78 read the backend and optional finder path from the environment and import the module. If it is the captured `tests/samples/buildsys_pkgs/buildsys_minimal.py:1–36`, it supplies only `build_wheel` and `build_sdist`. The optional wheel-requirements attribute is absent, so lines 129–134 return `[]`. Base 369 / head 376 serialize the result. `_impl.py:398–410` extracts it and the test asserts `[]` at line 26. |

**Where proof stops.** The external context manager's entry occurs between caller construction and the method call. Its implementation and effects on the parent bindings and inherited environment are absent in both captures. Even on a normal return from entry, no captured loader or installation manifest binds the selected package resource to those Git bytes. The Nox session installs dependencies and the package before starting pytest (`noxfile.py:9–13`), but supplies no installed-resource attestation. Child startup and imports also precede the cleanup. These are gaps in the evidence; the audit observed no replacement or runtime failure. Evidence for the upstream package, its loader and the child invocation could close the boundary. The later backend import or assertion cannot establish which script ran earlier.

**Bypass control.** In `tests/test_call_hooks.py` at base 174–185 / head 175–186, `test_custom_python_executable` supplies a nonforwarding `Mock(autospec=default_subprocess_runner)` and `"some-python"`. It reinstalls the same mock with the context manager from `_impl.py:158–176`. The mock records the argv. The test expects the subsequent read of the missing output file to fail. It retains its independent score-50, both-revision test-module witness. The neighboring `test_runner_replaced_on_exception` uses `Mock(wraps=default_subprocess_runner)` for both runners (base 150–171 / head 151–172). Those mocks forward. Treating every override as a subprocess bypass would misclassify this control.

**Graph and budget outcome.** The target already calls its own `get_hooks` in the graph, and the child wheel hook already calls `_build_backend`. Neither edge connects the test to the edited child `main`. The child script edit, the path-pollution sample edit and the directly edited path-pollution test remain independently represented. The frozen case report digest is `773f7130c1b11bea3faeb0b9918d643aea95c1ea7fbcf81ed27ba311ff672a17`. At K=1/3/5/10, pyproject-hooks combined still finds 1/3/5/9 of its 21 unchanged draft-affected tests, respectively. It picks zero unnecessary tests at the first three budgets and one at ten (the nonforwarding mock). Resolved-only has zero picks. There were zero recovered, displaced or newly unnecessary IDs at every budget. [Exact picks and witnesses](../datasets/fixed-budget-v1/first-result.json)

## Controlled settings-file creation and rewrite

`make evaluate-settings-budget` compares the archived analyzer from `aef41f9216b983752548964e3d77315d696829fb` with the current analyzer on **one authored change**. Both tests and their source labels were frozen before the first measurement. Both call `write_settings` directly and model the directory as a fresh builtin dictionary from filenames to text. The base and head differ only at `settings.py:3`, which writes a different string when the file already exists. Independent review is pending. [Snapshot](../datasets/fixed-budget-settings-v1/snapshot.json) · [Label rationales](../datasets/fixed-budget-settings-v1/labels.json) · [Input freeze](../datasets/fixed-budget-settings-v1/freeze.json)

At `test_settings.py:5–7`, `test_create` constructs an empty dictionary, immediately passes it to the writer, then checks the value created. At lines 11–13, `test_rewrite` constructs a dictionary containing the filename and makes the same call. The lookup at `settings.py:2` is the writer's first operation. In both revisions the missing key takes the assignment at line 5, and the present key takes the assignment at line 3. The analyzer verifies both call bindings. All six graph edges, including the call evidence at lines 6 and 12, are identical across the two engine reports.

| K | Original picks in order | Original affected misses | Successor picks | Successor affected misses |
| ---: | --- | --- | --- | --- |
| 1 | `test_create` | `test_rewrite` | `test_rewrite` | None |
| 3 | `test_create`, `test_rewrite` | None | `test_rewrite` | None |
| 5 | `test_create`, `test_rewrite` | None | `test_rewrite` | None |
| 10 | `test_create`, `test_rewrite` | None | `test_rewrite` | None |

All IDs in the table belong to `test_settings.py`. Combined and resolved-only coincide. Conservative-only has zero picks and misses `test_rewrite` at every budget under both engines. Both original calls scored 82. The successor keeps the rewrite's exact score, path and revision evidence. At K=1, classified precision and recall each rise from 0/1 to 1/1. At the larger budgets precision rises from 1/2 to 1/1 and recall stays 1/1. The unused successor slots at K=1/3/5/10 are respectively 0/2/4/9. [Original measured rankings](../datasets/fixed-budget-settings-v1/first-result.json) · [Successor rankings and graph](../datasets/fixed-budget-settings-v1/successor.json)

The proof covers a direct imported writer in a closed, flat collection of plain tests. Each supported test builds its own mapping of at most 32 literal string pairs. The writer takes one positional argument, checks one literal string key, and assigns literal text to that key in each arm. The missing-key arm must agree across revisions. Dynamic inputs, setup hooks, an intervening call or mutation, repeated calls, and a changed creation arm retain the recommendation. A separate initialization edit in either module can still supply the test's winning witness.

The current analyzer also reproduced the full historical measurement for all three real repositories, including graph and evidence digests. In seed-isort-config, Git and an external import classifier intervene before the settings scan. Its first pick remains `test_exclude` at 90. The controlled improvement supplies no new real-repository precision or recall measurement. [Original source audit](ISORT_BUDGET_AUDIT.md)
