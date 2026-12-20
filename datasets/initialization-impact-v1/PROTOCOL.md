# Initialization transfer study

Declared at `b1742f1a1e2214594fd57b46b1caf2902bd204d9` before
screening or measuring recommendations. Use the exact 44 [pins in
this order](../guarded-typing-v1/PROTOCOL.md). Read bare objects only.
Start from each last first-parent revision through 2025-12-31T23:59:59Z.
Take at most 200 consecutive first-parent pairs per project. Previously
screened but unmeasured changes are eligible. Exclude all measured changes.
Humanize and Tomli remain regressions.

Take the first qualifying pair in each of two strata. Scan in project
order then newest to oldest. Keep at most one pair per project. Finish
when both slots fill or the pins run out. Batch screening is permitted.
Retain decisions, including rejections. Do not extend the window to fill
a slot. Freeze the candidate before reviewing leads, then freeze
snapshots and source labels before the first comparison.

* **Inert guard.** Look for a top-level standard
  `from typing import TYPE_CHECKING` exchanged for a literal false
  assignment of the same name, either direction. Require an unchanged
  positive guard containing only imports, equal remaining module AST
  and a test calling an unchanged function of the module. Check for
  conflicting bindings, effects or observers of the change.
* **Observable state.** Look for a single changed, non-dunder, literal
  scalar or tuple assignment in an otherwise AST-identical production
  module. Require a direct read from a surviving module function and a
  test calling that function, with an input that can reach the read.
  Exclude version bookkeeping. This stratum protects a real dependency.
* For both, restrict to a single changed Python file. Allow qualified,
  aliased and re-exported calls from unchanged discovered tests. Review
  candidates in lexical path and definition order. Require both
  supported captures within limits, UTF-8 and parseable, unambiguous
  spans, 1–100 discovered tests per side and Git and license receipts
  for MIT, BSD-3-Clause or Apache-2.0. Review every head test, recording
  changed definitions, observed state, reached operations and namespace
  effects as affected. Mark unresolved observations uncertain. Importing
  a module alone does not count. Record removed tests too.

## Decision

Compare the successor against the shipped baseline and its immediate
guarded-typing predecessor separately. Only a fresh draft false positive
removed by the new rule earns credit. Preserve all affected and uncertain
selections and affected counts per case at 1, 3, 5 and 10 for whole head
and unchanged tests against both comparisons. Require valid evidence on
all paths. Preserve the first result, even for empty or unsuccessful transfer.

Measure one analysis in fresh processes with identical imports and
seed 11. After one warmup per arm use six balanced trials in all
permutations of shipped, previous and successor. On Humanize allow
20% incremental median overhead and 35% total versus shipped, including
the previous rule (previously 14.351%). On large nonqualifying Traitlets
allow 10% against both. Allow 12 MiB extra maximum process RSS against
each reference. Missing transfer or any failed gate keeps the rule offline.
