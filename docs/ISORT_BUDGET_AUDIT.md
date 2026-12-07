# Why test_exclude retains seed-isort-config’s first slot

Both revisions support the call from `test_exclude` to the edited `main`. The normal fresh-directory route creates a settings file without reading either settings regex. The capture does not establish that the directory is still free of settings files at the lookup. The test's asserted return code and final file contents can also be produced by the rewrite. The audit therefore retains the score of 90 and the frozen draft-unaffected label. Independent label review remains pending.

## Two-revision trace

The base is `8e958de97ef37a46a00940790a8c979e0d7122ad` and the head is `c3dda8d6f319156aa507e8db4466637ee1e0b144`. Production line numbers below are identical in both. The audit read captured text and ASTs without executing the upstream tests, Git helper, regexes or application. [Pinned source, file hashes and license](../datasets/fixed-budget-v1/isort_indentation.json)

| Source | Base / head lines | What the source establishes |
| --- | --- | --- |
| Test imports and collection | `tests/seed_isort_config_test.py` 1–10 in both, decorated regex tests 13–47 / 13–57, new test at head 391–401 | Collection imports both compiled patterns and `main`. The decorator rows change and the new indentation test writes a tab-indented TOML setting with CRLF. The two audited tests have unchanged bodies and request `tmpdir`. The four-file Python capture has no local conftest implementation of that fixture. |
| `test_exclude` | Test file 290–299 / 300–309 | Enters `tmpdir.as_cwd()`, writes `f.py` with `import cfgv` and `g.py` with invalid syntax, calls `_make_git()`, then calls `main(('--exclude', '^g.py$'))` at 296 / 306. It expects 1 and reads `[settings]\nknown_third_party = cfgv\n` from `.isort.cfg`. |
| Existing-file control | Test file 91–101 / 101–111 | Writes `[settings]\nknown_third_party=\n` to `.isort.cfg`, plus two Python files, invokes the same helper and calls `main(())` at 98 / 108. The expected file contains `known_third_party=cfgv,pre_commit`, preserving the lack of spaces. |
| Git setup and argument binding | Test file 86–88 / 96–98, production 80–109 | The helper launches `git init .` and `git add .` using the inherited environment. Both calls to `main` default the settings directory to `.`. It launches `git ls-files -- '*.py'` with only three pathspec variables removed, decodes the output and applies the CLI exclusion regex. The candidate's `g.py` is filtered before AST parsing on the intended listing. This CLI regex is separate from the two edited settings regexes. |
| Import classification before the file lookup | Production 10–11, 28–48, 51–61, 111–112 | The visitor opens surviving files and calls the externally imported `classify_import(name, self.appdirs)` for top-level imports. Its implementation is outside the capture. |
| Changed initialization | Production 4, 17–25 | On module import, both standard-library `re.compile` calls use `re.M`. Head captures leading horizontal whitespace in `THIRD_PARTY_RE` and accepts leading whitespace in `KNOWN_OTHER_RE`. The latter still has two capture groups. Initializing these patterns occurs before either test's file-existence branch. Neither test directly inspects the regex objects. |
| Existing settings | Production 114–142 | The loop tries `.editorconfig`, `.isort.cfg`, `setup.cfg`, `tox.ini`, then `pyproject.toml`. An existing file leads to `KNOWN_OTHER_RE.finditer` at 129 and `THIRD_PARTY_RE.search` at 132. A match reaches the edited replacement expression at 134 and the substitution at 135. Head copies the new indentation group and shifts the old whitespace and CR group references by one. The existing-file control supplies a matching unindented line. With that setup preserved, the rewrite returns 1 and yields its asserted text in both revisions. |
| New settings | Production 143–170 | If all five paths are absent, the loop completes. A second existence check at 146 chooses append or create. On creation, lines 151–153 build the complete file directly and 168–170 write it and return 1. No matcher or replacement from lines 129–135 runs on this route. |

**Where the proof stops.** Even granting an initially empty pytest directory, successful process exit gives no filesystem postcondition for the inherited Git environment. For example, Git supports configured hooks on index writes. The source also gives no filesystem effect contract for the external classifier before line 114. Neither snapshot records the directory contents at that point. If a settings file then contained `[settings]\nknown_third_party = old\n`, both versions could rewrite it to exactly the candidate’s expected bytes and return 1. This is a counterexample to inferring the route from the assertion. No hook, mutation, or runtime failure was observed. A fresh-directory fixture with a source-controlled runner and classifier, or a checked filesystem precondition immediately before the settings scan, would make a stronger benchmark control. [Git hook contract](https://git-scm.com/docs/githooks#_post_index_change)

The parameter table for `test_integration_no_section` at base 211–249 / head 221–259 exercises three distinct filesystem setups: no settings file, an existing `.isort.cfg` without the key, and an existing `setup.cfg` without the key. Only the first would skip every settings regex call on the intended setup. The other two show why reaching the loop’s `else` does not by itself prove that no settings file was inspected.

## Independent evidence

`make evaluate-fixed-budget-isort-audit` first replays the complete original benchmark, including its engine and input hashes and all recommendation evidence. It then analyzes three diagnostic variants with just the indicated text changed. These isolate independent witnesses that the highest-ranked path in the full report hides. The variants are derived controls, separate from the measured upstream pair. Each path below is validated in both revisions for **both** audited definitions. [Pinned audit receipt](../datasets/fixed-budget-isort-audit-v1/receipt.json)

| Source delta | Retained witness from each test | Score |
| --- | --- | ---: |
| Full real change, or production replacement at 134 alone | Test → `seed_isort_config.py::main` | 90 |
| Production regex initializers at 21 and 24 alone | Test → `main` → production module | 40 |
| Test-file changes alone | Test → its own module | 50 |

The complete graph also contains the call to `_make_git` and the test module’s import of the production module. A function-level call proves entry into `main`; it does not establish execution of line 134. Conversely, a proved creation route by itself would still leave the two independent module witnesses to assess. The production analyzer, scores and frozen evidence all reproduce the original report.

## Fixed-budget outcome

Each repository gets its own budget. `test_exclude` and `test_integration_isort_cfg` tie at 90. Stable ID ordering places them first and fourth respectively among the unchanged seed-isort-config tests. Across all three rankings and all four budgets the audit added, removed and displaced zero picks. No resolved pick was displaced by a conservative pick either. The exact IDs and draft-affected misses for the combined ranking are given below. Each row uses the prefix of its repository's numbered list up to K or exhaustion. For strip-tags and pyproject-hooks the conservative list equals the combined list and the resolved list is empty. For seed-isort-config the resolved list equals the combined list. Its conservative list, in order, is `test_list_third_party_imports`, `test_third_party_imports_not_top_level`, `test_third_party_imports_pkg`, all under `tests/seed_isort_config_test.py` and all draft-unaffected. The replay also emits full IDs, misses, unused slots and displacement sets for each ranking at every budget. [Frozen rankings](../datasets/fixed-budget-v1/first-result.json)

### simonw/strip-tags

| Index | Unchanged test ID | Draft label |
| ---: | --- | --- |
| 1 | `tests/test_strip_tags.py::test_strip_cli` | affected |
| 2 | `tests/test_strip_tags.py::test_strip_lib` | unaffected |

| K | Picks in order | Missed affected | Displaced |
| ---: | --- | --- | --- |
| 1 | 1 | None | None |
| 3 | 1, 2 | None | None |
| 5 | 1, 2 | None | None |
| 10 | 1, 2 | None | None |

### pypa/pyproject-hooks

| Index | Unchanged test ID | Draft label |
| ---: | --- | --- |
| 1 | `tests/test_call_hooks.py::test__supported_features` | affected |
| 2 | `tests/test_call_hooks.py::test_build_editable` | affected |
| 3 | `tests/test_call_hooks.py::test_build_sdist` | affected |
| 4 | `tests/test_call_hooks.py::test_build_sdist_unsupported` | affected |
| 5 | `tests/test_call_hooks.py::test_build_wheel` | affected |
| 6 | `tests/test_call_hooks.py::test_build_wheel_relpath` | affected |
| 7 | `tests/test_call_hooks.py::test_custom_python_executable` | unaffected |
| 8 | `tests/test_call_hooks.py::test_get_requires_for_build_editable` | affected |
| 9 | `tests/test_call_hooks.py::test_get_requires_for_build_sdist` | affected |
| 10 | `tests/test_call_hooks.py::test_get_requires_for_build_wheel` | affected |
| 11 | `tests/test_call_hooks.py::test_missing_backend_gives_exception` | affected |
| 12 | `tests/test_call_hooks.py::test_prepare_metadata_for_build_editable` | affected |
| 13 | `tests/test_call_hooks.py::test_prepare_metadata_for_build_wheel` | affected |
| 14 | `tests/test_call_hooks.py::test_runner_replaced_on_exception` | affected |
| 15 | `tests/test_hook_fallbacks.py::test_get_requires_for_build_editable` | affected |
| 16 | `tests/test_hook_fallbacks.py::test_get_requires_for_build_sdist` | affected |
| 17 | `tests/test_hook_fallbacks.py::test_get_requires_for_build_wheel` | affected |
| 18 | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable` | affected |
| 19 | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable_missing_build_editable` | affected |
| 20 | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable_no_fallback` | affected |
| 21 | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_wheel` | affected |
| 22 | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_wheel_no_fallback` | affected |

| K | Picks in order | Missed affected | Displaced |
| ---: | --- | --- | --- |
| 1 | 1 | 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 | None |
| 3 | 1, 2, 3 | 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 | None |
| 5 | 1, 2, 3, 4, 5 | 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 | None |
| 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 | None |

### asottile/seed-isort-config

| Index | Unchanged test ID | Draft label |
| ---: | --- | --- |
| 1 | `tests/seed_isort_config_test.py::test_exclude` | unaffected |
| 2 | `tests/seed_isort_config_test.py::test_integration_editorconfig` | affected |
| 3 | `tests/seed_isort_config_test.py::test_integration_extra_file` | affected |
| 4 | `tests/seed_isort_config_test.py::test_integration_isort_cfg` | affected |
| 5 | `tests/seed_isort_config_test.py::test_integration_known_packages` | affected |
| 6 | `tests/seed_isort_config_test.py::test_integration_known_packages_pyproject_toml` | affected |
| 7 | `tests/seed_isort_config_test.py::test_integration_multiple_config_files_exist` | affected |
| 8 | `tests/seed_isort_config_test.py::test_integration_no_section` | affected |
| 9 | `tests/seed_isort_config_test.py::test_integration_non_isort_cfg` | affected |
| 10 | `tests/seed_isort_config_test.py::test_integration_pyproject_toml` | affected |
| 11 | `tests/seed_isort_config_test.py::test_integration_git_literal_pathspecs_1` | affected |
| 12 | `tests/seed_isort_config_test.py::test_integration_git_noglob_pathspecs` | affected |
| 13 | `tests/seed_isort_config_test.py::test_newlines_preserved` | affected |
| 14 | `tests/seed_isort_config_test.py::test_output_file_changed` | affected |
| 15 | `tests/seed_isort_config_test.py::test_removing_file_after_git_add` | affected |
| 16 | `tests/seed_isort_config_test.py::test_returns_zero_no_changes` | affected |
| 17 | `tests/seed_isort_config_test.py::test_returns_zero_no_changes_pyproject_toml` | affected |

| K | Picks in order | Missed affected | Displaced |
| ---: | --- | --- | --- |
| 1 | 1 | 2, 3, 11, 12, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17 | None |
| 3 | 1, 2, 3 | 11, 12, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17 | None |
| 5 | 1, 2, 3, 4, 5 | 11, 12, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17 | None |
| 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 11, 12, 13, 14, 15, 16, 17 | None |

Pooled combined picks recover 2/38, 6/38, 10/38 and 19/38 draft-affected definitions at K=1, 3, 5 and 10. Classified precision is 2/3, 6/8, 10/12 and 19/22. Independent review is pending. These figures describe selection against the source labels.
