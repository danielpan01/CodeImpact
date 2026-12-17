# Inherited reads during instance construction

**The first unchanged pick changes from an unaffected container test to
`TestApplication.test_aliases`.** At ten slots the successor recovers
10/40 draft-affected unchanged tests, up from 2/40. Including the new
logger test gives 10/41, up from 3/41. The two lists still contain the
same tests when uncapped. This is a regression result on Traitlets,
which informed the rule. The source labels are drafts, independent review
is pending and runtime outcomes are unmeasured.

Run `make evaluate-construction-members` offline. The gate checks the
[engine transition](../../benchmarks/construction-members-v1-preservation.json),
[original inputs](../real-inherited-members-v1/freeze.json),
[labels](../real-inherited-members-v1/labels.json) and
[first measurement](../real-inherited-members-v1/first-result.json).
It reruns the original and current engines against the same full change
and independently validates both graphs. It requires every prior edge
and all unaffected witnesses to survive, and compares the new result
with [successor.json](successor.json). The output is
`reports/construction-members-v1.json`. For reversed snapshot order use
`.venv/bin/python -m scripts.evaluate_construction_members --reverse`.

The original gates remain `make evaluate-real-inherited-members` and
`make evaluate-inherited-members`. Their historical analyzer is the
byte-identical [archived entry point](../../scripts/frozen_v8/inherited_members_analyzer.py).
[Cacheout](../inherited-members-v1/README.md) measures an explicit
`inspect.getmembers` test with a potentially stopping assertion. It
remains a separate regression.

## Two independent traces

The [base](https://github.com/ipython/traitlets/tree/e3b26fa31102cdba9ab23553de4f62bc97d352bb)
and [head](https://github.com/ipython/traitlets/tree/43f6761f43317c79c5d05a4bfdea0a014d086a36)
are read only as source. Paths below are relative to `traitlets/`.
[Full source audit](../real-inherited-members-v1/README.md#what-is-actually-read)

| Link | Base | Head |
| --- | --- | --- |
| First operation in `config/tests/test_application.py::TestApplication.test_aliases` | `MyApp()` at 341 | Same |
| Unshadowed local child and imported base | `MyApp` at 75, `Application` import at 33, definition in `config/application.py` at 118 | Same child and import, definition at 119 |
| Single inheritance in `config/configurable.py` | `SingletonConfigurable` 445 → `LoggingConfigurable` 429 → `Configurable` 39 | 472 → 432 → 42 |
| Allocation in `traitlets.py` | `HasTraits` 1056 → `HasDescriptors` 1014, inherited `__new__` 1018–1031 | Same |
| Setup on the fresh receiver | 1030 → `HasTraits.setup_instance` 1058–1066, then 1066 → `HasDescriptors.setup_instance` 1033–1053 | Same |
| Ordered lookup | `dir(cls)` 1043 and `getattr(cls, key)` 1048. No `_get_log_handler` in the lineage | The head walk reads `LoggingConfigurable._get_log_handler` at 458–469 |
| Separate class creation | `MetaHasDescriptors.setup_class` at 818 uses the local eager helper at 219–236 | It also fetches the new function at 229 during class creation. No test receives credit for this read. |

The metaclasses customize class creation but leave instance calling, class
lookup and directory ordering alone. The first test call has no arguments.
In both revisions `args[0]` at 1020 is the exact child, and 1021 removes
it. The next allocator after `HasDescriptors` at 1025 is `object.__new__`.
The identity guard calls that allocator with the class at 1027. There is
no receiver replacement before the call at 1030. The override initializes
three dictionaries and delegates on the same object. The base method
sets a boolean lock and obtains the class from `self.__class__` at 1042.

### Progress to the read

In each revision the audit covers the complete class context, including
attributes supplied during class creation. The eager list is assembled
before its descriptor filter. The later instance walk can instead invoke
`value.instance_init(self)` during each iteration.

* Ordinary class metadata, dunder methods, `_add_notifiers`,
  `_classes_inc_parents` and `_classes_with_config_traits` have no
  descriptor initializer to run. Class access to the event descriptor
  itself returns the handler at 979–982.
* On `MyApp`, the effective `_config_changed` comes from
  `config/application.py` at base 314–318 and head 321–325. At
  `traitlets.py` 854–858, `observe` constructs an observer for the
  literal name `config`. Its `instance_init` at 991–992 calls `observe`
  on the fresh instance. The nonempty string tuple survives
  `parse_notifier_name` at 184–206. Lines 1351–1353 and 1266–1277
  append the observer to an initially empty list. Registration does
  not invoke the logging callback. On the other logging receiver,
  `DeprecatedApp`, the ordinary overriding method at test line 673
  masks that descriptor.
* The following `_create_loader`, `_defining_class` (ordinary classmethod)
  and `_find_my_config` cause no instance callback. There is no prior
  assertion or early return. The loop catches a missing attribute.
  Base proceeds without the name. In head, 1048 fetches the new
  function **before** the descriptor filter at 1052. Fetching the
  function does not call it. No claim depends on later command parsing,
  the other constructions at 348 and 355, or the formatter at head 202.

The bypass `TestConfigContainers.test_append_extend` starts with a
`Config` at base 499/head 500. It constructs `Containers` at 502/503.
Its inheritance runs directly to `Configurable`, outside the logging
branch. Its original score-50 test-module witness remains intact.

## What the analyzer records

The [authored pair](../../tests/test_construction_members.py) exercises
a flat, passive layout with `object.__new__(cls)`, an immediate setup
call and a loop over the constructed class. The sibling uses the same
allocator and walk. No test-specific edge connects it to the new member.
Controls cover replacement allocation, reassignment, unproved imports,
method overrides, an earlier raising descriptor, a break, a preceding
call, builtin shadowing and removal. These are algorithm checks only.

The larger variadic protocol requires one of two audited AST contexts
for the entire snapshot. Those hashes bound the metaclasses, imports,
observer internals and initialization effects. The rule also resolves
the first unguarded no-argument construction, local bindings, effective
bases, allocator and both setup sites in each revision. It scans effective
names in order and stops at an unproved descriptor. A changed context
or earlier observer invalidates this proof. Arbitrary metaclasses,
descriptor callbacks and later test statements remain outside the rule.

The graph preserves 1,809 original edges. It adds 23 both-revision calls,
159 both-revision data edges and 21 head-only data edges. The latter
include the shared read at 1048 and 20 test-specific dependencies
(19 `MyApp` constructions and one `DeprecatedApp`). A further call,
`TestConfigurable.test_default` in `test_configurable.py` at base 106
and head 107, constructs `Configurable` directly. Its observer at
base 189–191 and head 192–194 registers the same literal name, but the
receiver lacks the logging subclass. Its dispatch edges supply no new
recommendation.

The shared setup calls are indexed after general reachability. A test
earns a `module` edge only through its own complete receiver proof.
The caller site is the construction, the evidence text cites 1048 and
the target range is 458–469. A separate edge from the walk records
1048 as the actual source location. The class-creation helper at 229
is absent from those paths.

For ranking, the existing inherited-data rule uses the test-specific
edge, with one data hop and 20 proved readers. Its score is
`50 - 10 + min(10, 20) = 50`. The previous two-hop import paths scored
40. The new witnesses tie the score-50 test-module fallbacks, and
`test_application.py` precedes `test_configurable.py` in stable ID
order. No call bonus or change in tie-breaking was applied. The added
`TestLogger.test_logger_adapter` retains direct precedence at 90.

## Measured results

| Scope | K | Affected picks before → after | Affected misses before → after | Displaced | Precision after | Recall after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged | 1 | 0 → 1 | 40 → 39 | 1 | 1/1 | 1/40 |
| Unchanged | 3 | 2 → 3 | 38 → 37 | 3 | 3/3 | 3/40 |
| Unchanged | 5 | 2 → 5 | 38 → 35 | 5 | 5/5 | 5/40 |
| Unchanged | 10 | 2 → 10 | 38 → 30 | 10 | 10/10 | 10/40 |
| Whole head | 1 | 1 → 1 | 40 → 40 | 0 | 1/1 | 1/41 |
| Whole head | 3 | 2 → 3 | 39 → 38 | 2 | 3/3 | 3/41 |
| Whole head | 5 | 3 → 5 | 38 → 36 | 4 | 5/5 | 5/41 |
| Whole head | 10 | 3 → 10 | 38 → 31 | 9 | 10/10 | 10/41 |

[Exact IDs, sites, ranks and missed sets](BUDGETS.md) ·
[All evidence and both rankings](successor.json)

Both ten-slot lists lose two affected tests, `test_config_default` and
`test_config_default_deprecated`. Each defines a local singleton subclass
and reaches the eager walk through class creation. That is a separate
candidate for a future proof. Neither loses its uncapped recommendation.

Uncapped selection remains 124/281 unchanged and 125/282 overall. Both
have 76 draft false positives, zero false negatives, 157 true negatives
and all eight uncertain tests selected. Classified precision remains
40/116 and 41/117 respectively, with recall 40/40 and 41/41. No
uncertain test is in any top ten. These numbers measure static source
dependencies on a development case. They do not measure test outcomes.
