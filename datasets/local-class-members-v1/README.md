# Eager inherited reads from test-local class statements

**Five Traitlets tests gain a specific data dependency. Neither target
returns to the top ten.** Among unchanged tests the two targets stay
22nd and 23rd. Both previously scored 50 through their test module.
They still score 50 through the new member. The first twenty unchanged
picks are already draft-affected. Stable ID order puts the unaffected
`test_append_extend` first among the next three tied tests.

This is a regression measurement. Traitlets informed both proofs.
We reused the [same frozen source and drafts](../real-inherited-members-v1/README.md).
Every discovered test has a draft label. Independent review is pending.
No captured source was executed and no runtime outcome was measured.

## Replay

Run `make evaluate-local-class-members` offline. The gate verifies the
[engine transition](../../benchmarks/local-class-members-v1-preservation.json)
and uses the [archived analyzer](../../scripts/frozen_v8/construction_members_analyzer.py)
from `094e7bae3487fbcc8c296fe687613b0e96f3ff8d` and the current engine
with identical inputs and settings. It checks the predecessor report
digest against the [construction receipt](../construction-members-v1/successor.json),
validates each graph against its own indexes and requires every old edge
to survive. It verifies the two-sided earlier reads and the head-only
lookup, compares every recommendation, rank and budget, and checks the
[successor receipt](successor.json) before writing
`reports/local-class-members-v1.json`.

Use `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_local_class_members --reverse`
for the reversed file order. The two historical Traitlets gates remain
`make evaluate-real-inherited-members` and `make evaluate-construction-members`.

## What executing the class statement proves

The [base](https://github.com/ipython/traitlets/tree/e3b26fa31102cdba9ab23553de4f62bc97d352bb)
and [head](https://github.com/ipython/traitlets/tree/43f6761f43317c79c5d05a4bfdea0a014d086a36)
use the same metaclass code. Paths below are relative to `traitlets/`.
The analysis assumes ordinary imports and entry to each test.

| Link | Base | Head |
| --- | --- | --- |
| Explicit import of `SingletonConfigurable` in `config/tests/test_configurable.py` | 11–15 | 12–16 |
| `TestConfigContainers.test_config_default` | `SomeSingleton` 559–560 | 560–561 |
| `TestConfigContainers.test_config_default_deprecated` | `SomeSingleton` 583–584 | 584–585 |
| Parent chain in `config/configurable.py` | SingletonConfigurable 445 → LoggingConfigurable 429 → Configurable 39 | 472 → 432 → 42 |
| Class creators in `traitlets.py` | HasTraits 1056 uses MetaHasTraits 823, derived from MetaHasDescriptors 780 on HasDescriptors 1014 | Same |
| Eager lookup in `traitlets.py` | 818 → 219–236, including 229. The method is absent | 229 reads LoggingConfigurable._get_log_handler at `config/configurable.py` 458–469 |

Both local children have a single base, a `pass` body and no metaclass
override or decorator. No argument or later local binding shadows the
import. The deprecated test has only a docstring before its class.
Clearing the deprecation limiter, the warning context, later class
definitions and `SomeSingleton.instance` all follow the read.

1. Python selects the inherited `MetaHasTraits`. The chain has no custom
   namespace preparation or competing metaclass. In both revisions
   `MetaHasDescriptors.__new__` at 787–800 checks the new namespace.
   Its metadata contains no trait class for the deprecated conversion.
   Allocation proceeds through `type`, with no custom base
   `__init_subclass__` in this chain.
2. At 802–805 the inherited metaclass initializer delegates to `type`
   then calls `cls.setup_class(classdict)`. The winning implementation
   at 826–828 creates an empty default-generator map and delegates to
   807–820. The empty child contributes no local descriptor at 814–816.
   The call at 818 uses the module's own `getmembers(cls)`.
3. The helper fills a list before the loop at 818 can dispatch
   `subclass_init`. It uses builtin `dir` at 227 and builtin `getattr`
   at 229, catches only `AttributeError`, and has no predicate argument
   here. A different exception in an earlier lookup could stop the read.
   The metaclasses do not override directory order or attribute access.
4. In both walks ordinary metadata, special methods and
   `HasTraits._add_notifiers` at 1266 can be fetched without calling
   their bodies. The earlier `Configurable._config_changed` at base
   189–191 and head 192–194 is wrapped by `observe_compat` (861–889)
   and `observe('config')` (854–858). Class access gives the event
   descriptor itself at 979–982. There is no instance observer setup.
   `_defining_class` at 297–298 / 300–301 binds an ordinary classmethod.
   `_find_my_config` at 122 / 125 is a plain function. No earlier
   descriptor needs an instance or invokes application code.
5. In head the next relevant key is `_get_log_handler`. The eager helper
   fetches that ordinary function before any filter at 819. No call to
   the function, logger access or successful assertion is inferred.
   The new validator, default and log trait sort later. Base never lists
   this key. An earlier read of an unchanged member is pinned on both
   sides to distinguish the base walk from a missing proof.

The two `module` sites for each new dependency are the initiating class
header and the actual `getattr` at 229. The helper edge is shared. Only
a complete local proof earns a test its own edge. Shared import-time
class creation alone earns no credit. The [instance walk](../construction-members-v1/README.md)
at 1048 is separate and all its prior edges remain intact.

## Ranking and controls

All five changed witnesses originally pointed to
`config/tests/test_configurable.py::<module>` on both sides. All now
point to the added method in head. The other 120 selected tests keep
their witnesses. Parentheses in the table indicate the local class.

| Test in `config/tests/test_configurable.py` | Base → head site | Unchanged rank before → after | Whole-head rank before → after |
| --- | --- | ---: | ---: |
| TestConfigContainers.test_config_default (SomeSingleton) | 559 → 560 | 22 → 22 | 23 → 23 |
| TestConfigContainers.test_config_default_deprecated (SomeSingleton) | 583 → 584 | 23 → 23 | 24 → 24 |
| TestLoggingConfigurable.test_parent_logger (Parent) | 338 → 339 | 46 → 46 | 47 → 47 |
| TestSingletonConfigurable.test_inheritance (Bar) | 323 → 324 | 53 → 53 | 54 → 54 |
| TestSingletonConfigurable.test_instance (Foo) | 315 → 316 | 54 → 54 | 55 → 55 |

`Parent` in the logging test directly inherits `LoggingConfigurable`.
`Bar` and `Foo` use the singleton chain above. Only the first
unconditional empty class qualifies. For example,
`test_parent_not_logging_configurable` first defines a child of
`Configurable` at 353 / 354. Its second class is outside this proof.

The sibling control `TestConfigContainers.test_append_extend` at
498–503 / 499–504 constructs `Config` then `Containers`. The latter
inherits directly from `Configurable` at 457 / 458. No local class
statement reaches the logging branch. It keeps its two-sided test-module
fallback, score 50, unchanged rank 21 and whole-head rank 22.

The 2,012 original edges survive. Of 44 additional data edges, 38 are
shared across revisions. The six head-only edges are the five initiating
statements and the common lookup. Scoring still gives one data hop
`50 - 10 + min(10, fan_in)`. The existing twenty instance readers
already saturate this bonus. Ties use stable test ID. The newly added
`TestLogger.test_logger_adapter` stays first at score 90 on the whole
head. `TestApplication.test_aliases` still leads the unchanged pool.

| K | Precision in both pools | Unchanged recall | Misses | Whole-head recall | Misses | Displacements in either |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/40 | 39 | 1/41 | 40 | 0 |
| 3 | 3/3 | 3/40 | 37 | 3/41 | 38 | 0 |
| 5 | 5/5 | 5/40 | 35 | 5/41 | 36 | 0 |
| 10 | 10/10 | 10/40 | 30 | 10/41 | 31 | 0 |

[Every pick and missed ID](BUDGETS.md) · [Exact evidence and ranks](successor.json)

Uncapped, both engines select 124/281 unchanged tests, precision 40/116
and recall 40/40. On the whole head they select 125/282, precision
41/117 and recall 41/41. Both pools retain 76 draft false positives,
zero false negatives, 157 true negatives and all eight uncertain
selections. No uncertain test enters a measured budget.

The [authored regressions](../../tests/test_local_class_members.py)
also exercise removals, shared import work, earlier interruption and a
sibling outside the branch. Small layouts require an explicit passive
metaclass protocol and an eager list builder. The more complex Traitlets
path reuses the two complete audited AST contexts for class creation
and descriptor behavior. Unknown contexts or changes to earlier
descriptor semantics block that proof. Transfer to other complex
metaclasses remains unmeasured.
