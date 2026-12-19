# AnyTree picks, misses and paths

Each number denotes the exact test ID at that whole-head rank in the
directory below. Ranges include both endpoints. The unchanged view filters
direct edits before spending the budget. Scores and ID order stay fixed.
Both views include every eligible recommendation. At each listed cutoff
all picks are draft affected. Uncertain, unreviewed and unused slots are
zero at every cutoff. The [first result](first-result.json) provides full
ID arrays, revision ranges, edge text and evidence paths by ID.

| View | K | Picks in order | Missed affected IDs | Misses | Precision | Recall |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| Unchanged | 1 | 1 | 2–3, 9–10, 14, 20–22, 27–28, 30, 34–36, 38–39, 42–46, 48–49, 51–53, 55–61, 63–163 | 134 | 1/1 | 1/135 |
| Unchanged | 3 | 1–3 | 9–10, 14, 20–22, 27–28, 30, 34–36, 38–39, 42–46, 48–49, 51–53, 55–61, 63–163 | 132 | 3/3 | 3/135 |
| Unchanged | 5 | 1–3, 9–10 | 14, 20–22, 27–28, 30, 34–36, 38–39, 42–46, 48–49, 51–53, 55–61, 63–163 | 130 | 5/5 | 5/135 |
| Unchanged | 10 | 1–3, 9–10, 14, 20–22, 27 | 28, 30, 34–36, 38–39, 42–46, 48–49, 51–53, 55–61, 63–163 | 125 | 10/10 | 10/135 |
| Whole head | 1 | 1 | 2–49, 51–53, 55–61, 63–163 | 159 | 1/1 | 1/160 |
| Whole head | 3 | 1–3 | 4–49, 51–53, 55–61, 63–163 | 157 | 3/3 | 3/160 |
| Whole head | 5 | 1–5 | 6–49, 51–53, 55–61, 63–163 | 155 | 5/5 | 5/160 |
| Whole head | 10 | 1–10 | 11–49, 51–53, 55–61, 63–163 | 150 | 10/10 | 10/160 |

## Complete order and retained witnesses

The test in the ID column starts each path. Each arrow gives the edge
kind and its target. Every edge has both before and after evidence.
A direct edit has a one-node path. A dash in the unchanged column marks
a directly edited definition. Labels come from the [frozen drafts](labels.json).

| Whole | Unchanged | Score | Label | Test ID | Path from test |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 1 | 90 | affected | `tests/test_cachedsearch.py::test_find` | → call `tests/helper.py::assert_raises` |
| 2 | 2 | 90 | affected | `tests/test_cachedsearch.py::test_findall` | → call `tests/helper.py::assert_raises` |
| 3 | 3 | 90 | affected | `tests/test_cachedsearch.py::test_findall_by_attr` | → call `tests/helper.py::assert_raises` |
| 4 | — | 90 | affected | `tests/test_dictexporter.py::test_dict_exporter_mixin` | Direct edit |
| 5 | — | 90 | affected | `tests/test_dotexport.py::test_tree2` | Direct edit |
| 6 | — | 90 | affected | `tests/test_dotexporter.py::test_tree_custom` | Direct edit |
| 7 | — | 90 | affected | `tests/test_examples.py::test_stackoverflow` | Direct edit |
| 8 | — | 90 | affected | `tests/test_lightnode.py::test_ancestors` | Direct edit |
| 9 | 4 | 90 | affected | `tests/test_lightnode.py::test_children_setter` | → call `tests/helper.py::assert_raises` |
| 10 | 5 | 90 | affected | `tests/test_lightnode.py::test_children_setter_large` | → call `tests/helper.py::assert_raises` |
| 11 | — | 90 | affected | `tests/test_lightnode.py::test_descendants` | Direct edit |
| 12 | — | 90 | affected | `tests/test_lightnode.py::test_hookups` | Direct edit |
| 13 | — | 90 | affected | `tests/test_lightnode.py::test_leaves` | Direct edit |
| 14 | 6 | 90 | affected | `tests/test_lightnode.py::test_node_children_multiple` | → call `tests/helper.py::assert_raises` |
| 15 | — | 90 | affected | `tests/test_lightnode.py::test_parent_child` | Direct edit |
| 16 | — | 90 | affected | `tests/test_lightnode.py::test_recursion_detection` | Direct edit |
| 17 | — | 90 | affected | `tests/test_lightnode.py::test_siblings` | Direct edit |
| 18 | — | 90 | affected | `tests/test_mermaidexporter.py::test_tree_custom` | Direct edit |
| 19 | — | 90 | affected | `tests/test_node.py::test_ancestors` | Direct edit |
| 20 | 7 | 90 | affected | `tests/test_node.py::test_any_node_parent_error` | → call `tests/helper.py::assert_raises` |
| 21 | 8 | 90 | affected | `tests/test_node.py::test_children_setter` | → call `tests/helper.py::assert_raises` |
| 22 | 9 | 90 | affected | `tests/test_node.py::test_children_setter_large` | → call `tests/helper.py::assert_raises` |
| 23 | — | 90 | affected | `tests/test_node.py::test_descendants` | Direct edit |
| 24 | — | 90 | affected | `tests/test_node.py::test_eq_overwrite` | Direct edit |
| 25 | — | 90 | affected | `tests/test_node.py::test_hookups` | Direct edit |
| 26 | — | 90 | affected | `tests/test_node.py::test_leaves` | Direct edit |
| 27 | 10 | 90 | affected | `tests/test_node.py::test_node_children_multiple` | → call `tests/helper.py::assert_raises` |
| 28 | 11 | 90 | affected | `tests/test_node.py::test_node_children_type` | → call `tests/helper.py::assert_raises` |
| 29 | — | 90 | affected | `tests/test_node.py::test_node_kwargs` | Direct edit |
| 30 | 12 | 90 | affected | `tests/test_node.py::test_node_parent_error` | → call `tests/helper.py::assert_raises` |
| 31 | — | 90 | affected | `tests/test_node.py::test_parent_child` | Direct edit |
| 32 | — | 90 | affected | `tests/test_node.py::test_recursion_detection` | Direct edit |
| 33 | — | 90 | affected | `tests/test_node.py::test_siblings` | Direct edit |
| 34 | 13 | 90 | affected | `tests/test_node.py::test_tuple` | → call `tests/helper.py::assert_raises` |
| 35 | 14 | 90 | affected | `tests/test_node.py::test_tuple_as_children` | → call `tests/helper.py::assert_raises` |
| 36 | 15 | 90 | affected | `tests/test_node_attach_detach.py::test_children_setter` | → call `tests/helper.py::assert_raises` |
| 37 | — | 90 | affected | `tests/test_node_integrity.py::test_readonly_pre` | Direct edit |
| 38 | 16 | 90 | affected | `tests/test_node_sep.py::test_get` | → call `tests/helper.py::assert_raises` |
| 39 | 17 | 90 | affected | `tests/test_node_sep.py::test_glob` | → call `tests/helper.py::assert_raises` |
| 40 | — | 90 | affected | `tests/test_node_symlink.py::test_symlink` | Direct edit |
| 41 | — | 90 | affected | `tests/test_render.py::test_render` | Direct edit |
| 42 | 18 | 90 | affected | `tests/test_resolver.py::test_get` | → call `tests/helper.py::assert_raises` |
| 43 | 19 | 90 | affected | `tests/test_resolver.py::test_glob` | → call `tests/helper.py::assert_raises` |
| 44 | 20 | 90 | affected | `tests/test_search.py::test_find` | → call `tests/helper.py::assert_raises` |
| 45 | 21 | 90 | affected | `tests/test_search.py::test_findall` | → call `tests/helper.py::assert_raises` |
| 46 | 22 | 90 | affected | `tests/test_search.py::test_findall_by_attr` | → call `tests/helper.py::assert_raises` |
| 47 | — | 90 | affected | `tests/test_uniquedotexporter.py::test_tree_custom` | Direct edit |
| 48 | 23 | 90 | affected | `tests/test_walker.py::test_walker` | → call `tests/helper.py::assert_raises` |
| 49 | 24 | 83 | affected | `tests/test_dotexport.py::test_tree1` | → call `src/anytree/dotexport.py::RenderTreeGraph` |
| 50 | 25 | 83 | uncertain | `tests/test_dotexport.py::test_tree_png` | → call `src/anytree/dotexport.py::RenderTreeGraph` |
| 51 | 26 | 50 | affected | `tests/test_lightnode.py::test_depth` | → module `tests/test_lightnode.py::<module>` |
| 52 | 27 | 50 | affected | `tests/test_lightnode.py::test_is_root` | → module `tests/test_lightnode.py::<module>` |
| 53 | 28 | 50 | affected | `tests/test_lightnode.py::test_node_children_init` | → module `tests/test_lightnode.py::<module>` |
| 54 | 29 | 50 | unaffected | `tests/test_lightnode.py::test_parent` | → module `tests/test_lightnode.py::<module>` |
| 55 | 30 | 50 | affected | `tests/test_lightnode.py::test_root` | → module `tests/test_lightnode.py::<module>` |
| 56 | 31 | 50 | affected | `tests/test_node.py::test_any_node` | → module `tests/test_node.py::<module>` |
| 57 | 32 | 50 | affected | `tests/test_node.py::test_anyname` | → module `tests/test_node.py::<module>` |
| 58 | 33 | 50 | affected | `tests/test_node.py::test_anynode_children_init` | → module `tests/test_node.py::<module>` |
| 59 | 34 | 50 | affected | `tests/test_node.py::test_depth` | → module `tests/test_node.py::<module>` |
| 60 | 35 | 50 | affected | `tests/test_node.py::test_is_root` | → module `tests/test_node.py::<module>` |
| 61 | 36 | 50 | affected | `tests/test_node.py::test_node_children_init` | → module `tests/test_node.py::<module>` |
| 62 | 37 | 50 | unaffected | `tests/test_node.py::test_parent` | → module `tests/test_node.py::<module>` |
| 63 | 38 | 50 | affected | `tests/test_node.py::test_repr` | → module `tests/test_node.py::<module>` |
| 64 | 39 | 50 | affected | `tests/test_node.py::test_root` | → module `tests/test_node.py::<module>` |
| 65 | 40 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_ancestors__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 66 | 41 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_ancestors__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 67 | 42 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_children__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 68 | 43 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_children__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 69 | 44 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_depth__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 70 | 45 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_depth__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 71 | 46 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_is_leaf__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 72 | 47 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_is_leaf__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 73 | 48 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_is_root__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 74 | 49 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_is_root__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 75 | 50 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_iter_path_reverse__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 76 | 51 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_iter_path_reverse__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 77 | 52 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_leaves__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 78 | 53 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_leaves__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 79 | 54 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_parent__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 80 | 55 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_parent__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 81 | 56 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_path__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 82 | 57 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_path__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 83 | 58 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_root__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 84 | 59 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_root__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 85 | 60 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_siblings__child2b` | → module `tests/test_special_methods_access.py::<module>` |
| 86 | 61 | 50 | affected | `tests/test_special_methods_access.py::TestConsistency.test_siblings__root1` | → module `tests/test_special_methods_access.py::<module>` |
| 87 | 62 | 50 | affected | `tests/test_special_methods_access.py::TestMyMapping.test_iter` | → module `tests/test_special_methods_access.py::<module>` |
| 88 | 63 | 50 | affected | `tests/test_special_methods_access.py::TestMyMapping.test_len` | → module `tests/test_special_methods_access.py::<module>` |
| 89 | 64 | 41 | affected | `tests/test_cachedsearch.py::test_find_by_attr` | → call `src/anytree/cachedsearch.py::find_by_attr` → call `src/anytree/search.py::find_by_attr` → call `src/anytree/search.py::_find` → call `src/anytree/search.py::_findall` → call `src/anytree/search.py::CountError` |
| 90 | 65 | 40 | affected | `tests/test_dictexporter.py::test_dict_exporter` | → module `tests/test_dictexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 91 | 66 | 40 | affected | `tests/test_dictexporter.py::test_dict_exporter_filter` | → module `tests/test_dictexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 92 | 67 | 40 | affected | `tests/test_dictexporter.py::test_dict_exporter_node` | → module `tests/test_dictexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 93 | 68 | 40 | affected | `tests/test_dictimporter.py::test_dict_importer` | → module `tests/test_dictimporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 94 | 69 | 40 | affected | `tests/test_dictimporter.py::test_dict_importer_node` | → module `tests/test_dictimporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 95 | 70 | 40 | affected | `tests/test_dotexporter.py::test_esc` | → module `tests/test_dotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 96 | 71 | 40 | affected | `tests/test_dotexporter.py::test_tree` | → module `tests/test_dotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 97 | 72 | 40 | affected | `tests/test_dotexporter.py::test_tree_filter` | → module `tests/test_dotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 98 | 73 | 40 | affected | `tests/test_dotexporter.py::test_tree_maxlevel` | → module `tests/test_dotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 99 | 74 | 40 | affected | `tests/test_dotexporter.py::test_tree_stop` | → module `tests/test_dotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 100 | 75 | 40 | affected | `tests/test_iterators.py::test_levelgrouporder` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 101 | 76 | 40 | affected | `tests/test_iterators.py::test_levelorder` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 102 | 77 | 40 | affected | `tests/test_iterators.py::test_levelordergroup` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 103 | 78 | 40 | affected | `tests/test_iterators.py::test_postorder` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 104 | 79 | 40 | affected | `tests/test_iterators.py::test_preorder` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 105 | 80 | 40 | affected | `tests/test_iterators.py::test_zigzaggroup` | → module `tests/test_iterators.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 106 | 81 | 40 | affected | `tests/test_jsonexporter.py::test_json_exporter` | → module `tests/test_jsonexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 107 | 82 | 40 | affected | `tests/test_lightnode.py::test_detach_children` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 108 | 83 | 40 | affected | `tests/test_lightnode.py::test_height` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 109 | 84 | 40 | affected | `tests/test_lightnode.py::test_is_leaf` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 110 | 85 | 40 | affected | `tests/test_lightnode.py::test_post_order_iter` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 111 | 86 | 40 | affected | `tests/test_lightnode.py::test_pre_order_iter` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 112 | 87 | 40 | affected | `tests/test_lightnode.py::test_size` | → module `tests/test_lightnode.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 113 | 88 | 40 | affected | `tests/test_mermaidexporter.py::test_tree` | → module `tests/test_mermaidexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 114 | 89 | 40 | affected | `tests/test_mermaidexporter.py::test_tree_filter` | → module `tests/test_mermaidexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 115 | 90 | 40 | affected | `tests/test_mermaidexporter.py::test_tree_maxlevel` | → module `tests/test_mermaidexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 116 | 91 | 40 | affected | `tests/test_mermaidexporter.py::test_tree_stop` | → module `tests/test_mermaidexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 117 | 92 | 40 | affected | `tests/test_node.py::test_detach_children` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 118 | 93 | 40 | affected | `tests/test_node.py::test_height` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 119 | 94 | 40 | affected | `tests/test_node.py::test_is_leaf` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 120 | 95 | 40 | affected | `tests/test_node.py::test_post_order_iter` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 121 | 96 | 40 | affected | `tests/test_node.py::test_pre_order_iter` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 122 | 97 | 40 | affected | `tests/test_node.py::test_size` | → module `tests/test_node.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 123 | 98 | 40 | affected | `tests/test_node_attach_detach.py::test_detach_children` | → module `tests/test_node_attach_detach.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 124 | 99 | 40 | affected | `tests/test_node_attach_detach.py::test_parent_child` | → module `tests/test_node_attach_detach.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 125 | 100 | 40 | affected | `tests/test_node_sep.py::test_render` | → module `tests/test_node_sep.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 126 | 101 | 40 | affected | `tests/test_pickle.py::test_pickle` | → module `tests/test_pickle.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 127 | 102 | 40 | affected | `tests/test_render.py::test_asciistyle` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 128 | 103 | 40 | affected | `tests/test_render.py::test_by_attr` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 129 | 104 | 40 | affected | `tests/test_render.py::test_controundstyle` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 130 | 105 | 40 | affected | `tests/test_render.py::test_contstyle` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 131 | 106 | 40 | affected | `tests/test_render.py::test_doublestyle` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 132 | 107 | 40 | affected | `tests/test_render.py::test_maxlevel` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 133 | 108 | 40 | affected | `tests/test_render.py::test_render_repr` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 134 | 109 | 40 | affected | `tests/test_render.py::test_render_str` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 135 | 110 | 40 | affected | `tests/test_render.py::test_repr` | → module `tests/test_render.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 136 | 111 | 40 | affected | `tests/test_resolver.py::test_enum` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 137 | 112 | 40 | affected | `tests/test_resolver.py::test_get_relaxed` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 138 | 113 | 40 | affected | `tests/test_resolver.py::test_glob_cache` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 139 | 114 | 40 | affected | `tests/test_resolver.py::test_glob_consistency` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 140 | 115 | 40 | affected | `tests/test_resolver.py::test_glob_consistency_relax` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 141 | 116 | 40 | affected | `tests/test_resolver.py::test_glob_relaxed` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 142 | 117 | 40 | affected | `tests/test_resolver.py::test_ignorecase` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 143 | 118 | 40 | affected | `tests/test_resolver.py::test_same_name` | → module `tests/test_resolver.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 144 | 119 | 40 | affected | `tests/test_search.py::test_enum` | → module `tests/test_search.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 145 | 120 | 40 | affected | `tests/test_search.py::test_find_by_attr` | → module `tests/test_search.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 146 | 121 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_children__setter__child2b` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 147 | 122 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_children__setter__root1` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 148 | 123 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_descendants__child2b` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 149 | 124 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_descendants__root1` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 150 | 125 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_height__child2b` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 151 | 126 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_height__root1` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 152 | 127 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_parent__setter__child2b` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 153 | 128 | 40 | affected | `tests/test_special_methods_access.py::TestConsistency.test_parent__setter__root1` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 154 | 129 | 40 | affected | `tests/test_special_methods_access.py::TestMyMapping.test_getitem` | → module `tests/test_special_methods_access.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 155 | 130 | 40 | affected | `tests/test_uniquedotexporter.py::test_esc` | → module `tests/test_uniquedotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 156 | 131 | 40 | affected | `tests/test_uniquedotexporter.py::test_tree` | → module `tests/test_uniquedotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 157 | 132 | 40 | affected | `tests/test_uniquedotexporter.py::test_tree_filter` | → module `tests/test_uniquedotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 158 | 133 | 40 | affected | `tests/test_uniquedotexporter.py::test_tree_maxlevel` | → module `tests/test_uniquedotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 159 | 134 | 40 | affected | `tests/test_uniquedotexporter.py::test_tree_stop` | → module `tests/test_uniquedotexporter.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 160 | 135 | 40 | affected | `tests/test_util.py::test_commonancestors` | → module `tests/test_util.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 161 | 136 | 40 | affected | `tests/test_util.py::test_leftsibling` | → module `tests/test_util.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 162 | 137 | 40 | affected | `tests/test_util.py::test_rightsibling` | → module `tests/test_util.py::<module>` → import `src/anytree/__init__.py::<module>` |
| 163 | 138 | 37 | affected | `tests/test_jsonimporter.py::test_json_importer` | → module `tests/test_jsonimporter.py::<module>` → import `src/anytree/exporter/__init__.py::<module>` |
