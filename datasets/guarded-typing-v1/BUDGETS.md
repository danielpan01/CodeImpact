# Per-case precision and recall

Each cell shows **precision · recall** as exact fractions. A dash means a
zero denominator. Precision counts only affected and unaffected selections.
Uncertain picks still use slots. Recall divides affected picks by all
draft positives in that pool. Unused slots add no picks. The
[first result](first-result.json) includes the ranked IDs, uncertain
picks, missed positives and exact evidence.

Both test pools coincide except in Termcolor. Its unchanged pool
omits the two directly edited tests. A shared row means identical
metrics, even if the ranking or witness changed. Counts across
controls and projections are dependent and should not be pooled.

| Case | Pool | Engine | K=1 | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- | --- | --- |
| `humanize_annotation` | both | both | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `humanize_companions` | both | both | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 2/10 · 2/12 |
| `humanize_private` | both | both | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 2/10 · 2/12 |
| `termcolor_rgb` | whole head | both | 1/1 · 1/4 | 2/2 · 2/4 | 2/3 · 2/4 | 4/5 · 4/4 |
| `termcolor_rgb` | unchanged | both | — · 0/2 | 0/1 · 0/2 | 1/2 · 1/2 | 2/3 · 2/2 |
| `tomli_future` | both | both | 1/1 · 1/20 | 3/3 · 3/20 | 5/5 · 5/20 | 10/10 · 10/20 |
| `tomli_io` | both | both | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `tomli_load` | both | both | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `tomli_mapping` | both | both | 1/1 · 1/21 | 3/3 · 3/21 | 5/5 · 5/21 | 9/10 · 9/21 |
| `tomli_module` | both | both | 0/1 · 0/1 | 0/3 · 0/1 | 0/5 · 0/1 | 1/10 · 1/1 |
| `guard-alias_read` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-base_eager` | both | both | — · — | — · — | — · — | — · — |
| `guard-base_shadow` | both | both | — · — | — · — | — · — | — · — |
| `guard-body` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-decorator` | both | both | — · — | — · — | — · — | — · — |
| `guard-default` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-direct` | both | baseline | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-direct` | both | candidate | — · — | — · — | — · — | — · — |
| `guard-escape` | both | both | — · — | — · — | — · — | — · — |
| `guard-export` | both | both | — · — | — · — | — · — | — · — |
| `guard-head_eager` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-head_shadow` | both | both | — · — | — · — | — · — | — · — |
| `guard-hint_at_import` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-initializer` | both | both | — · — | — · — | — · — | — · — |
| `guard-local_typing` | both | both | — · — | — · — | — · — | — · — |
| `guard-mixed` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-mutated` | both | both | — · — | — · — | — · — | — · — |
| `guard-ordinary` | both | baseline | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-ordinary` | both | candidate | — · — | — · — | — · — | — · — |
| `guard-readers` | both | baseline | 1/1 · 1/5 | 2/3 · 2/5 | 4/5 · 4/5 | 5/6 · 5/5 |
| `guard-readers` | both | candidate | 1/1 · 1/5 | 3/3 · 3/5 | 5/5 · 5/5 | 5/5 · 5/5 |
| `guard-real_guard` | both | both | — · — | — · — | — · — | — · — |
| `guard-rebound` | both | both | — · — | — · — | — · — | — · — |
| `guard-runtime` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-runtime_class` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-shadowed` | both | both | — · — | — · — | — · — | — · — |
| `guard-standard` | both | baseline | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-standard` | both | candidate | — · — | — · — | — · — | — · — |
| `guard-string_hint` | both | both | — · — | — · — | — · — | — · — |
| `guard-wildcard` | both | both | — · — | — · — | — · — | — · — |
| `control-alias` | both | both | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-alias_again` | both | both | — · — | — · — | — · — | — · — |
| `control-alias_dunder` | both | both | — · — | — · — | — · — | — · — |
| `control-alias_module` | both | both | — · — | — · — | — · — | — · — |
| `control-annotation_string` | both | both | 1/1 · 1/1 | 1/3 · 1/1 | 1/4 · 1/1 | 1/4 · 1/1 |
| `control-arbitrary_program` | both | both | — · — | — · — | — · — | — · — |
| `control-binding_use` | both | both | — · — | — · — | — · — | — · — |
| `control-bridge_reader` | both | both | — · — | — · — | — · — | — · — |
| `control-changed_assignment` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-changed_body` | both | both | — · 0/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-changed_sibling` | both | both | — · 0/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-class_alias` | both | both | — · — | — · — | — · — | — · — |
| `control-class_effect` | both | both | — · — | — · — | — · — | — · — |
| `control-cycle` | both | both | — · — | — · — | — · — | — · — |
| `control-decorated` | both | both | — · — | — · — | — · — | — · — |
| `control-different_type` | both | both | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-duplicate_source` | both | both | — · — | — · — | — · — | — · — |
| `control-duplicate_write` | both | both | — · — | — · — | — · — | — · — |
| `control-dynamic_default` | both | both | — · — | — · — | — · — | — · — |
| `control-early_module` | both | both | — · — | — · — | — · — | — · — |
| `control-exception_hook` | both | both | — · — | — · — | — · — | — · — |
| `control-external_reader` | both | both | — · — | — · — | — · — | — · — |
| `control-extra_import` | both | both | — · — | — · — | — · — | — · — |
| `control-helper_touches` | both | both | — · — | — · — | — · — | — · — |
| `control-hook_shadow` | both | both | — · — | — · — | — · — | — · — |
| `control-import_star` | both | both | — · — | — · — | — · — | — · — |
| `control-indirect_init` | both | both | — · — | — · — | — · — | — · — |
| `control-leaf_init` | both | both | — · — | — · — | — · — | — · — |
| `control-leak` | both | both | — · — | — · — | — · — | — · — |
| `control-metaclass` | both | both | — · — | — · — | — · — | — · — |
| `control-method_shadow` | both | both | 0/1 · — | 0/2 · — | 0/2 · — | 0/2 · — |
| `control-missing_binding` | both | both | — · — | — · — | — · — | — · — |
| `control-missing_sibling` | both | both | — · — | — · — | — · — | — · — |
| `control-mixed_helper` | both | both | — · — | — · — | — · — | — · — |
| `control-mode` | both | both | — · — | — · — | — · — | — · — |
| `control-module_mutation` | both | both | — · — | — · — | — · — | — · — |
| `control-name_shadow` | both | both | — · — | — · — | — · — | — · — |
| `control-new_bridge` | both | both | — · — | — · — | — · — | — · — |
| `control-new_rebind` | both | both | — · — | — · — | — · — | — · — |
| `control-old_bridge` | both | both | — · — | — · — | — · — | — · — |
| `control-old_rebind` | both | both | — · — | — · — | — · — | — · — |
| `control-only_assignment` | both | both | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-opaque` | both | both | — · — | — · — | — · — | — · — |
| `control-ordinary` | both | both | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-other_origin` | both | both | — · — | — · — | — · — | — · — |
| `control-package_reader` | both | both | — · — | — · — | — · — | — · — |
| `control-plugin` | both | both | — · — | — · — | — · — | — · — |
| `control-readers` | both | both | 1/1 · 1/5 | 3/3 · 3/5 | 4/5 · 4/5 | 5/8 · 5/5 |
| `control-rebind` | both | both | — · — | — · — | — · — | — · — |
| `control-reflect` | both | both | — · — | — · — | — · — | — · — |
| `control-renamed` | both | both | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-shadow_base` | both | both | — · — | — · — | — · — | — · — |
| `control-shadow_package` | both | both | — · — | — · — | — · — | — · — |
| `control-shadow_typing` | both | both | — · — | — · — | — · — | — · — |
| `control-shadow_value_error` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_ancestor` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_builder` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_decorator` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_default` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_global` | both | both | — · — | — · — | — · — | — · — |
| `control-sibling_shadow` | both | both | — · — | — · — | — · — | — · — |
| `control-star` | both | both | — · — | — · — | — · — | — · — |
| `control-star_leaf` | both | both | — · — | — · — | — · — | — · — |
| `control-string_reader` | both | both | — · — | — · — | — · — | — · — |
| `control-syntax_error` | both | both | — · — | — · — | — · — | — · — |
| `control-target_shadow` | both | both | — · — | — · — | — · — | — · — |
| `control-test_alias_exports` | both | both | — · — | — · — | — · — | — · — |
| `control-test_hook` | both | both | — · — | — · — | — · — | — · — |
| `control-unbound_default` | both | both | — · — | — · — | — · — | — · — |
| `control-undeclared` | both | both | — · — | — · — | — · — | — · — |
| `control-wrong_relative` | both | both | — · — | — · — | — · — | — · — |
| `control-wrong_target` | both | both | — · — | — · — | — · — | — · — |
| `control-wrong_value` | both | both | — · — | — · — | — · — | — · — |
