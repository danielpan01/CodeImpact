# First result on unused changes

**No fresh improvement.** On each change every arm produced the same
ordered list. The [sealed source judgments](screen/TRACE.md) predate
inference. The captures include both revisions, Python file inventories,
blob and source hashes, licenses, Git provenance and the operations
used to judge reach. These are draft source judgments. No project test
ran. Independent review is pending.

The fresh receipt uses each case ID as its repository grouping key.
The capture supplies the upstream identity. The public-call, registry,
formatter and new-proof maps are empty for all three cases. The tie
therefore gives no positive evidence of transfer for any slice.

| Case | Repository | Base → head | License |
| --- | --- | --- | --- |
| [pkg_normality](screen/pkg_normality.json) | pudo/normality | `999e3cf68ada5f543aa7212938e610aa9221d823` → `c2168a3206997455c549dd833f45086cd6ee6530` | MIT |
| [pkg_cucco](screen/pkg_cucco.json) | davidmogar/cucco | `b83d4420de01810230b95f94aff13c6b0ff86800` → `972390f97f9b8dfa910aa512370f287ccfda9ad9` | MIT |
| [pkg_references](screen/pkg_references.json) | davisd/python-scriptures | `5cc4feaed2053218855eae37869cfaa69225836c` → `f83df2fdd25f076efc41dc8cd2aaf32ac508ba47` | BSD-3-Clause |

The [frame](screen/frame.json) covered 20 pinned projects. Of 704
first-parent pairs, 685 failed mechanical screening. The [ledger](screen/search.json)
retains 19 leads, 12 review exclusions, three inclusions and four
unused leads from already represented projects. The [stop rule](screen/PROTOCOL.md)
produced two explicit exports and one ordered traversal. No qualifying
wildcard change appeared. The traversal edits a loop, leaving transfer
to an edited predicate in a first-match registry untested. No sample
was replaced.

## All ten arms, either pool

All 63 head definitions are unchanged. They include 16 affected,
45 unaffected and two uncertain. None is unclassified. Uncertain and
unclassified picks are zero for every budget. The two misses are the
same in both pools at full coverage of the recommendation lists.

| Budget per case | Classified precision | Recall | Draft FP | Saturated cases / 3 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 2/3 | 2/16 | 1 | 2 |
| 3 | 5/9 | 5/16 | 4 | 1 |
| 5 | 8/13 | 8/16 | 5 | 1 |
| 10 | 14/19 | 14/16 | 5 | 0 |
| All | 14/19 | 14/16 | 5 | — |

There were no new entrants, displacements, removals, ranking gains,
witness repairs, protected losses or case-level precision wins.
Aggregate classified precision is 73.68% and recall is 87.5% uncapped.
The [first fresh receipt](fresh-first.json) includes reference evidence,
orders, operation annotations and every draft label.

### Normality · 6/9 precision, 6/6 recall

Six source-affected definitions were already selected. The edited
conditional in the transliteration helper sits behind an exported
wrapper. Knowing the outer binding alone does not distinguish string
content, ICU availability and cache state. Three resolved calls remain
draft false positives because they bypass the edited path.

* `tests/test_normality.py::test_empty`
* `tests/test_paths.py::test_long_filename`
* `tests/test_paths.py::test_safe_filename`

### Cucco · 1/3 precision, 1/3 recall

`tests/test_cucco.py::TestCucco.test_normalize` keeps a conservative
recommendation. The edited operation is the dispatch loop in the
normalizer. The two missed callers need batch file processing and
the object supplied by setup. Neither has a direct edited package
function or a verified byte matcher.

* Missed — `tests/test_batch.py::TestConfig.test_process_file` and
  `tests/test_batch.py::TestConfig.test_process_files`.
* Uncertain, unselected — `tests/test_batch.py::TestConfig.test_watch`
  and `tests/test_batch.py::TestConfig.test_watch_recursive`. Scheduling
  leaves the callback input unresolved.
* Draft false positives — `tests/test_cucco.py::TestCucco.test_remove_accent_marks`
  and `tests/test_cucco.py::TestCucco.test_replace_symbols`. The tests
  call individual helpers.

### Python Scriptures · 7/7 precision, 7/7 recall

All seven affected formatting tests keep conservative recommendations.
The test-local helper normalizes the reference before invoking the
formatter through the package. A separate control stops at normalization.
The direct-call slice does not cross this intervening helper.
