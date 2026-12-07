# Branch ranking source search

Use the first qualifying change, then stop. Search these public repositories in order.

1. amjith/fuzzyfinder
2. PyCQA/mccabe
3. jazzband/python-decouple
4. matthewwithanm/python-markdownify

For each repository pin the tip of default-branch first-parent history at or before 2024-12-31 23:59:59 UTC. Examine at most 100 non-root revision pairs, newest first, with at most 400 pairs overall. Compare the head to its exact first parent, including for merges. Exclude metadata-only, formatting-only and test-only changes. Require a functional edit to a single source-owned function, confined to an existing conditional arm or an added conditional around a special case. Companion test changes are eligible. Exclude module initialization, registration, shared signature changes and independent functional production edits.

Require complete supported Python snapshots within CodeImpact limits, an MIT, BSD or Apache license, and at most 80 discovered head definitions with unique IDs. Require at least two unchanged, discoverable test definitions with source-backed inputs on opposite sides of the changed decision. A literal passed to an unchanged wrapper or a value constructed from captured setup is eligible when its flow to the branch can be traced. A matching input for a newly introduced special case must be identifiable in both revisions. Exclude external or ambiguous state at the decision. Accept any source syntax that satisfies these conditions.

Inventory all discovered definitions in both revisions. Label all head definitions from the captured sources, record base/head spans and keep uncertainty explicit. Direct test edits are listed separately from the unchanged-test budget. Freeze source, provenance, ledger and labels before either ranking. Preserve the first measurement, including errors. Use the existing fixed-budget order, methods, unchanged-test universe and budgets 1, 3, 5 and 10. Compare the archived predecessor with main at 2faa8532320266c0023bb54549ddd2d2ca0dba7b. Keep seed-isort-config as a separate ambiguity control.

Premeasurement correction: the declared third URL returned repository not found. The public project named python-decouple is HBNetwork/python-decouple. Use that canonical owner in position three with the original cutoff and budget. The fourth repository had been mechanically screened while resolving the URL. Its rankings were never inspected and it is eligible for selection only after position three. No candidate analyzer results had been viewed at the correction.
