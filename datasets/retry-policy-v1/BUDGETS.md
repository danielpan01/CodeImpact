# Draft precision and recall

Each entry gives classified precision · recall. Uncertain picks take
slots and stay out of both denominators. A dash means the denominator
is zero. Previous refers to async dispatch. Both pools include only
discovered tests. The unchanged pool excludes edited definitions.
Repeated views share sources. Identical metrics may have different
[ordered picks](PICKS.md). The [receipt](first-result.json) records
all per-test labels, missed IDs and evidence.

| Case | Pool | Engine | K=1 | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- | --- | --- |
| `aioretry_policy` | whole head | all | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 8/10 · 8/8 |
| `aioretry_policy` | unchanged | shipped, previous | 1/1 · 1/7 | 3/3 · 3/7 | 4/5 · 4/7 | 7/10 · 7/7 |
| `aioretry_policy` | unchanged | candidate | 1/1 · 1/7 | 3/3 · 3/7 | 5/5 · 5/7 | 7/10 · 7/7 |
| `backoff_giveup` | whole head | all | 1/1 · 1/32 | 3/3 · 3/32 | 5/5 · 5/32 | 10/10 · 10/32 |
| `backoff_giveup` | unchanged | all | 1/1 · 1/30 | 3/3 · 3/30 | 5/5 · 5/30 | 10/10 · 10/30 |
| `backoff_limits` | both | all | 1/1 · 1/50 | 3/3 · 3/50 | 5/5 · 5/50 | 10/10 · 10/50 |
| `cachetools_locked` | both | shipped | 1/1 · 1/10 | 3/3 · 3/10 | 5/5 · 5/10 | 8/10 · 8/10 |
| `cachetools_locked` | both | previous, candidate | 1/1 · 1/10 | 3/3 · 3/10 | 5/5 · 5/10 | 9/10 · 9/10 |
| `cell-async` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-async_isolated` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `cell-clock` | both | all | — · — | — · — | — · — | — · — |
| `cell-clock_unknown` | both | all | — · — | — · — | — · — | — · — |
| `cell-depleted` | both | all | — · — | — · — | — · — | — · — |
| `cell-escape` | both | all | — · — | — · — | — · — | — · — |
| `cell-hook` | both | all | — · — | — · — | — · — | — · — |
| `cell-independent` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-invalid_0` | both | all | — · — | — · — | — · — | — · — |
| `cell-invalid_1` | both | all | — · — | — · — | — · — | — · — |
| `cell-limit_rebound` | both | all | — · — | — · — | — · — | — · — |
| `cell-literal` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-once` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-opaque` | both | all | — · — | — · — | — · — | — · — |
| `cell-order` | both | all | — · — | — · — | — · — | — · — |
| `cell-pure` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-rebound` | both | all | — · — | — · — | — · — | — · — |
| `cell-separate` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-setup_only` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-sync_isolated` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-time` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `cell-too_many` | both | all | — · — | — · — | — · — | — · — |
| `cell-twice` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-alias` | both | all | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-alias_again` | both | all | — · — | — · — | — · — | — · — |
| `control-alias_dunder` | both | all | — · — | — · — | — · — | — · — |
| `control-alias_module` | both | all | — · — | — · — | — · — | — · — |
| `control-annotation_string` | both | all | 1/1 · 1/1 | 1/3 · 1/1 | 1/4 · 1/1 | 1/4 · 1/1 |
| `control-arbitrary_program` | both | all | — · — | — · — | — · — | — · — |
| `control-binding_use` | both | all | — · — | — · — | — · — | — · — |
| `control-bridge_reader` | both | all | — · — | — · — | — · — | — · — |
| `control-changed_assignment` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-changed_body` | both | all | — · 0/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-changed_sibling` | both | all | — · 0/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-class_alias` | both | all | — · — | — · — | — · — | — · — |
| `control-class_effect` | both | all | — · — | — · — | — · — | — · — |
| `control-cycle` | both | all | — · — | — · — | — · — | — · — |
| `control-decorated` | both | all | — · — | — · — | — · — | — · — |
| `control-different_type` | both | all | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-duplicate_source` | both | all | — · — | — · — | — · — | — · — |
| `control-duplicate_write` | both | all | — · — | — · — | — · — | — · — |
| `control-dynamic_default` | both | all | — · — | — · — | — · — | — · — |
| `control-early_module` | both | all | — · — | — · — | — · — | — · — |
| `control-exception_hook` | both | all | — · — | — · — | — · — | — · — |
| `control-external_reader` | both | all | — · — | — · — | — · — | — · — |
| `control-extra_import` | both | all | — · — | — · — | — · — | — · — |
| `control-helper_touches` | both | all | — · — | — · — | — · — | — · — |
| `control-hook_shadow` | both | all | — · — | — · — | — · — | — · — |
| `control-import_star` | both | all | — · — | — · — | — · — | — · — |
| `control-indirect_init` | both | all | — · — | — · — | — · — | — · — |
| `control-leaf_init` | both | all | — · — | — · — | — · — | — · — |
| `control-leak` | both | all | — · — | — · — | — · — | — · — |
| `control-metaclass` | both | all | — · — | — · — | — · — | — · — |
| `control-method_shadow` | both | all | 0/1 · — | 0/2 · — | 0/2 · — | 0/2 · — |
| `control-missing_binding` | both | all | — · — | — · — | — · — | — · — |
| `control-missing_sibling` | both | all | — · — | — · — | — · — | — · — |
| `control-mixed_helper` | both | all | — · — | — · — | — · — | — · — |
| `control-mode` | both | all | — · — | — · — | — · — | — · — |
| `control-module_mutation` | both | all | — · — | — · — | — · — | — · — |
| `control-name_shadow` | both | all | — · — | — · — | — · — | — · — |
| `control-new_bridge` | both | all | — · — | — · — | — · — | — · — |
| `control-new_rebind` | both | all | — · — | — · — | — · — | — · — |
| `control-old_bridge` | both | all | — · — | — · — | — · — | — · — |
| `control-old_rebind` | both | all | — · — | — · — | — · — | — · — |
| `control-only_assignment` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `control-opaque` | both | all | — · — | — · — | — · — | — · — |
| `control-ordinary` | both | all | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-other_origin` | both | all | — · — | — · — | — · — | — · — |
| `control-package_reader` | both | all | — · — | — · — | — · — | — · — |
| `control-plugin` | both | all | — · — | — · — | — · — | — · — |
| `control-readers` | both | all | 1/1 · 1/5 | 3/3 · 3/5 | 4/5 · 4/5 | 5/8 · 5/5 |
| `control-rebind` | both | all | — · — | — · — | — · — | — · — |
| `control-reflect` | both | all | — · — | — · — | — · — | — · — |
| `control-renamed` | both | all | 0/1 · — | 0/3 · — | 0/3 · — | 0/3 · — |
| `control-shadow_base` | both | all | — · — | — · — | — · — | — · — |
| `control-shadow_package` | both | all | — · — | — · — | — · — | — · — |
| `control-shadow_typing` | both | all | — · — | — · — | — · — | — · — |
| `control-shadow_value_error` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_ancestor` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_builder` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_decorator` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_default` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_global` | both | all | — · — | — · — | — · — | — · — |
| `control-sibling_shadow` | both | all | — · — | — · — | — · — | — · — |
| `control-star` | both | all | — · — | — · — | — · — | — · — |
| `control-star_leaf` | both | all | — · — | — · — | — · — | — · — |
| `control-string_reader` | both | all | — · — | — · — | — · — | — · — |
| `control-syntax_error` | both | all | — · — | — · — | — · — | — · — |
| `control-target_shadow` | both | all | — · — | — · — | — · — | — · — |
| `control-test_alias_exports` | both | all | — · — | — · — | — · — | — · — |
| `control-test_hook` | both | all | — · — | — · — | — · — | — · — |
| `control-unbound_default` | both | all | — · — | — · — | — · — | — · — |
| `control-undeclared` | both | all | — · — | — · — | — · — | — · — |
| `control-wrong_relative` | both | all | — · — | — · — | — · — | — · — |
| `control-wrong_target` | both | all | — · — | — · — | — · — | — · — |
| `control-wrong_value` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-alias` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-conditional` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-constructor` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `dispatch-created` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `dispatch-direct` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `dispatch-driver` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-flag` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-import` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-independent` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `dispatch-marked` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `dispatch-missing_0` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-missing_1` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-opaque` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-ordinary` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `dispatch-partial` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-receiver` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-timeout` | both | all | — · — | — · — | — · — | — · — |
| `dispatch-undriven` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `export-ambiguous` | both | all | — · — | — · — | — · — | — · — |
| `export-branch_change` | both | all | 1/1 · 1/2 | 2/3 · 2/2 | 2/3 · 2/2 | 2/3 · 2/2 |
| `export-companion` | both | all | 1/1 · 1/3 | 3/3 · 3/3 | 3/3 · 3/3 | 3/3 · 3/3 |
| `export-hook` | both | all | — · — | — · — | — · — | — · — |
| `export-input` | both | all | — · — | — · — | — · — | — · — |
| `export-intervals` | both | all | 1/1 · 1/2 | 2/3 · 2/2 | 2/3 · 2/2 | 2/3 · 2/2 |
| `export-late_binding` | both | all | — · — | — · — | — · — | — · — |
| `export-literal_return` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `export-local` | both | all | — · — | — · — | — · — | — · — |
| `export-missing_import` | both | all | — · — | — · — | — · — | — · — |
| `export-mutation` | both | all | — · — | — · — | — · — | — · — |
| `export-named_alias` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `export-only_after` | both | all | — · — | — · — | — · — | — · — |
| `export-only_before` | both | all | — · — | — · — | — · — | — · — |
| `export-other_call` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `export-package_alias` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `export-public` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `export-rebound` | both | all | — · — | — · — | — · — | — · — |
| `export-shadow` | both | all | — · — | — · — | — · — | — · — |
| `export-shadow_stdlib` | both | all | — · — | — · — | — · — | — · — |
| `export-sibling_effect` | both | all | — · — | — · — | — · — | — · — |
| `export-wildcard` | both | all | — · — | — · — | — · — | — · — |
| `guard-alias_read` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-base_eager` | both | all | — · — | — · — | — · — | — · — |
| `guard-base_shadow` | both | all | — · — | — · — | — · — | — · — |
| `guard-body` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-decorator` | both | all | — · — | — · — | — · — | — · — |
| `guard-default` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-direct` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-direct` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `guard-escape` | both | all | — · — | — · — | — · — | — · — |
| `guard-export` | both | all | — · — | — · — | — · — | — · — |
| `guard-head_eager` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-head_shadow` | both | all | — · — | — · — | — · — | — · — |
| `guard-hint_at_import` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-initializer` | both | all | — · — | — · — | — · — | — · — |
| `guard-local_typing` | both | all | — · — | — · — | — · — | — · — |
| `guard-mixed` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-mutated` | both | all | — · — | — · — | — · — | — · — |
| `guard-ordinary` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-ordinary` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `guard-readers` | both | shipped | 1/1 · 1/5 | 2/3 · 2/5 | 4/5 · 4/5 | 5/6 · 5/5 |
| `guard-readers` | both | previous, candidate | 1/1 · 1/5 | 3/3 · 3/5 | 5/5 · 5/5 | 5/5 · 5/5 |
| `guard-real_guard` | both | all | — · — | — · — | — · — | — · — |
| `guard-rebound` | both | all | — · — | — · — | — · — | — · — |
| `guard-runtime` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-runtime_class` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `guard-shadowed` | both | all | — · — | — · — | — · — | — · — |
| `guard-standard` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `guard-standard` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `guard-string_hint` | both | all | — · — | — · — | — · — | — · — |
| `guard-wildcard` | both | all | — · — | — · — | — · — | — · — |
| `humanize_annotation` | both | all | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `humanize_companions` | both | shipped | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 2/10 · 2/12 |
| `humanize_companions` | both | previous, candidate | 1/1 · 1/12 | 2/3 · 2/12 | 2/5 · 2/12 | 2/10 · 2/12 |
| `humanize_private` | both | shipped | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 2/10 · 2/12 |
| `humanize_private` | both | previous, candidate | 1/1 · 1/12 | 2/3 · 2/12 | 2/5 · 2/12 | 3/10 · 3/12 |
| `init-alias_escape` | both | all | — · — | — · — | — · — | — · — |
| `init-body` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-conflict` | both | all | — · — | — · — | — · — | — · — |
| `init-foreign_guard` | both | all | — · — | — · — | — · — | — · — |
| `init-format` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-hook` | both | all | — · — | — · — | — · — | — · — |
| `init-import_cache` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `init-import_cache` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `init-inert` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `init-inert` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `init-initializer` | both | all | — · — | — · — | — · — | — · — |
| `init-mode` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-mutation` | both | all | — · — | — · — | — · — | — · — |
| `init-namespace` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `init-namespace` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `init-new_client` | whole head | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-new_client` | unchanged | all | — · — | — · — | — · — | — · — |
| `init-new_effect` | both | all | — · — | — · — | — · — | — · — |
| `init-observer_at_setup` | both | all | — · — | — · — | — · — | — · — |
| `init-read_guard` | both | all | — · — | — · — | — · — | — · — |
| `init-read_state` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-rebound` | both | all | — · — | — · — | — · — | — · — |
| `init-reverse` | both | shipped | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `init-reverse` | both | previous, candidate | — · — | — · — | — · — | — · — |
| `init-shadow` | both | all | — · — | — · — | — · — | — · — |
| `init-state_only` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `init-true_guard` | both | all | — · — | — · — | — · — | — · — |
| `init-wildcard` | both | all | — · — | — · — | — · — | — · — |
| `init-wrong_order` | both | all | — · — | — · — | — · — | — · — |
| `init_companions` | both | shipped | 0/1 · 0/12 | 0/3 · 0/12 | 1/5 · 1/12 | 3/10 · 3/12 |
| `init_companions` | both | previous, candidate | 1/1 · 1/12 | 2/3 · 2/12 | 2/5 · 2/12 | 4/10 · 4/12 |
| `init_guard` | both | all | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `policy-ambiguous` | both | all | — · — | — · — | — · — | — · — |
| `policy-ambiguous_await` | both | all | — · — | — · — | — · — | — · — |
| `policy-arity` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-context` | both | all | — · — | — · — | — · — | — · — |
| `policy-coroutine` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-custom` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-direct` | whole head | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-direct` | unchanged | all | — · — | — · — | — · — | — · — |
| `policy-independent` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-inspect` | both | all | — · — | — · — | — · — | — · — |
| `policy-lookup` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `policy-missing_0` | both | all | — · — | — · — | — · — | — · — |
| `policy-missing_1` | both | all | — · — | — · — | — · — | — · — |
| `policy-opaque` | both | all | — · — | — · — | — · — | — · — |
| `policy-raises` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-rebound` | both | all | — · — | — · — | — · — | — · — |
| `policy-shadow` | both | all | — · — | — · — | — · — | — · — |
| `policy-success` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `policy-tuple` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `policy-undriven` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `policy-unknown_failure` | both | all | — · — | — · — | — · — | — · — |
| `retry-async` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-bound` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-broken_new` | both | all | — · — | — · — | — · — | — · — |
| `retry-broken_old` | both | all | — · — | — · — | — · — | — · — |
| `retry-choice` | both | all | — · — | — · — | — · — | — · — |
| `retry-decision_only` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-decorated` | both | all | — · — | — · — | — · — | — · — |
| `retry-dispatch_new` | both | all | — · — | — · — | — · — | — · — |
| `retry-dispatch_old` | both | all | — · — | — · — | — · — | — · — |
| `retry-early` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-edited` | whole head | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-edited` | unchanged | all | — · — | — · — | — · — | — · — |
| `retry-false` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-hook` | both | all | — · — | — · — | — · — | — · — |
| `retry-independent` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-limit` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-not_awaited` | both | all | — · — | — · — | — · — | — · — |
| `retry-opaque` | both | all | — · — | — · — | — · — | — · — |
| `retry-rebound` | both | all | — · — | — · — | — · — | — · — |
| `retry-setup` | both | shipped | — · 0/1 | — · 0/1 | — · 0/1 | — · 0/1 |
| `retry-setup` | both | previous, candidate | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `retry-shadow` | both | all | — · — | — · — | — · — | — · — |
| `retry-skip_decision` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `retry-timeout` | both | all | — · — | — · — | — · — | — · — |
| `retry-unbounded` | both | all | — · — | — · — | — · — | — · — |
| `retry-unknown` | both | all | — · — | — · — | — · — | — · — |
| `retry-wrong_sleep` | both | all | — · — | — · — | — · — | — · — |
| `riprova_timeout` | both | shipped | 0/1 · 0/9 | 2/3 · 2/9 | 2/5 · 2/9 | 6/10 · 6/9 |
| `riprova_timeout` | both | previous, candidate | 1/1 · 1/9 | 3/3 · 3/9 | 5/5 · 5/9 | 9/10 · 9/9 |
| `termcolor_rgb` | whole head | all | 1/1 · 1/4 | 2/2 · 2/4 | 2/3 · 2/4 | 4/5 · 4/4 |
| `termcolor_rgb` | unchanged | all | — · 0/2 | 0/1 · 0/2 | 1/2 · 1/2 | 2/3 · 2/2 |
| `tomli_future` | both | all | 1/1 · 1/20 | 3/3 · 3/20 | 5/5 · 5/20 | 10/10 · 10/20 |
| `tomli_io` | both | all | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `tomli_load` | both | all | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| `tomli_mapping` | both | all | 1/1 · 1/21 | 3/3 · 3/21 | 5/5 · 5/21 | 9/10 · 9/21 |
| `tomli_module` | both | all | 0/1 · 0/1 | 0/3 · 0/1 | 0/5 · 0/1 | 1/10 · 1/1 |
| `wrapper-base_only` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-callback` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-changed_contents` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-contents` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-created_only` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-disabled` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-escaped` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-factory_decorator` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-factory_rebound` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-head_only` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-hit` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `wrapper-independent` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `wrapper-input` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-lock` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-miss` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `wrapper-mutated_lock` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-named` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `wrapper-no_invocation_head` | whole head | all | — · — | — · — | — · — | — · — |
| `wrapper-no_invocation_head` | unchanged | all | — · — | — · — | — · — | — · — |
| `wrapper-opaque` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-other_key` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-package_hook` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-prefilled` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-reassigned` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-second_key` | both | all | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 | 1/1 · 1/1 |
| `wrapper-setup` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-shadow` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-skip` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-stdlib_shadow` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-unlocked` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-unrelated` | both | all | 0/1 · — | 0/1 · — | 0/1 · — | 0/1 · — |
| `wrapper-unsafe_lock` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-wildcard` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-wrong_cache` | both | all | — · — | — · — | — · — | — · — |
| `wrapper-wrong_return` | both | all | — · — | — · — | — · — | — · — |
