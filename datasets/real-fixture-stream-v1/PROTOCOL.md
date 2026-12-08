# Fresh text-stream fixture search

Before inspecting candidate recommendations, freeze the comparison at merged CodeImpact `fe41ed575b40658564ebb97a3e0b6579d7aa26ea` and the archived pre-stream analyzer from `2b571d89ff84f1b503de710bb29e69b71086191c`. Use the first qualifying pair, even if neither engine supports its syntax. Keep analyzer behavior and scoring fixed.

Search these public parser repositories in this order. They have no measured case in the earlier CodeImpact datasets.

1. matiasb/python-unidiff
2. eyeseast/python-frontmatter
3. sciunto-org/python-bibtexparser
4. DiffSK/configobj
5. wwkimball/yamlpath
6. tox-dev/iniconfig

Use the first-parent history of the default branch as of 2024-12-31 23:59:59 UTC, newest first. Inspect up to 80 non-root pairs per repository, at most 480 total. In each head, inventory local test support for in-memory text streams first, including StringIO variants, source-owned streams, module-local fixtures, unittest setup, and named local test helpers. A helper that supplies the stream to the parser itself or returns it to the consuming test qualifies. A test that creates and calls everything inline, without requesting or invoking a distinct local setup/provider, does not. A source-visible provider in a shared test support module qualifies if its binding and data are explicit.

Follow the test-derived path back to the changed constructor, parser or a parser helper it invokes. Require a functional production edit on that path, within at most two production modules, a discoverable unchanged test that reaches the edited branch and a discoverable unchanged test with a source-backed bypass. Accept literal inputs or regular captured fixture data, alternative stream types, provider factories, class setup, and parametrization. Require the decisive inputs and dispatch in each revision. Exclude output-only streams, external configuration needed to identify the input, and directly edited tests as sole positives. Companion edits are allowed and measured separately. An unchanged body that takes the edited operation qualifies regardless of whether its asserted value changes.

Require full supported Python snapshots within the normal analyzer limits, a reusable MIT, BSD or Apache license, and at most 100 discovered head definitions so every test can receive a source rationale. Pin complete trees, exact commits, hashes and auxiliary evidence. Never check out, run or import upstream code. Record exclusions and stop at the first qualifying pair or the declared budget. Freeze all discovered head labels, spans and changed-test status before ranking; keep uncertainty explicit. Use the existing unchanged-test universe, score/ID order and budgets 1, 3, 5 and 10. Compare full, production-only and (if present) test-only results. Preserve the first measurements. No independent review is arranged.

Source-search correction before any candidate ranking: the sixth repository URL returned 404. The iniconfig distribution lists pytest-dev/iniconfig as its homepage. Use that owner in the same position with the same cutoff, budget and eligibility.

Freshness correction during source verification, before any candidate ranking: the corrected sixth owner matches the existing v8 cases `ini_path_protocol` and `ini_parser_extraction`. Exclude that repository from the fresh denominator. Keep the already inspected pairs as historical controls. No reserve repository was predeclared. [Existing v8 selection](../real-v8/selection.json)
