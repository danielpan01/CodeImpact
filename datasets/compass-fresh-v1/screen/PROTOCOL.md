# Compass v1 · prospective capture and source review

Written before searching GitHub. All known earlier changes, including Vantage, belong to development. The source reviewer has no predictions. This protocol allows source collection and draft labeling while the method is developed separately. The first prediction must wait for both the source and method seals.

## Sampling frame

Use Horizon's public GitHub GraphQL metadata query. Take the first 60 results per term from public, nonfork, unarchived Python repositories, MIT, 12–260 KiB, 1–1500 stars, sorted by stars. Require at least 21 commits and one to three test files under test or tests as in Horizon. Three attempts. Search in this order, completing each step, stopping at 240 distinct eligible pins or the end.

1. Search each word in the list below as a single term, in order, without a date filter.
2. Repeat with a 2017–2022 creation filter.
3. Repeat with a 2023–2026 creation filter.

Terms (space-delimited, in order)

    parser formatter validator normalize convert converter serializer deserialize decorator
    config settings dataclass metaclass singleton factory plugin pytest fixture registry
    json yaml csv toml markdown datetime timezone duration strings slugify html trees
    matrix math graph search sort toolkit package pythonic utility unit unittest testing
    alphabet numeral number transliteration regex inflection distance random pagination
    color css ascii units bytes names paths filesystem datetime logging retry mock
    parsing interval sequence sample queue stack table text list enum schema models
    url unicode phonetic matcher encoding comparison formatting validation caching cache

Skip a repeated term in each step. In query and hit order, block Vantage's inherited keys, earliest and legacy receipts, published intersections with the unavailable private inventory, all Vantage metadata pins and captured histories, and earlier pins in this panel. Compare numeric ID, case-folded full name, basename and tip. Unobservable renames, detached forks, older history and the unpublished part of the private inventory remain limitations. Freeze metadata and the frame before fetching objects. Sort remaining distinct pins by SHA-256 of UTF-8 `compass-fresh-v1/` plus decimal GitHub ID, take up to 240. Assign odd ranks to general and even ranks to enriched. Both come from the same topic frame. This is a convenience sample biased towards small, tested utilities.

## Objects and screening

Use only the bounded Horizon HTTPS transport and package screen, with depth 41, three attempts, bare private stores, fsck, no hooks, no checkout, no process from upstream code. Retain failures and mechanical exclusions. Stop each history at the root, 40 first-parent pairs or four leads. Exclude any known overlap of captured revisions including bounded side history, or a repeated bilateral executable operation. Apply inherited Git tree, supported Python, encoding, source, license, AST, discovery and module identity limits, including at most 18 discovered definitions per revision. Check MIT notices and attribution in both revisions. Require every supported Python source, the root runner and package configuration and relevant text requirements files, at most 16 non-Python texts, 32 KiB each and 128 KiB per side. Exclude unsupported or missing inputs, truncation, sensitive material, unclear licensing or changes requiring uncaptured external state. Keep revision IDs, parentage, complete trees, inputs, SHA-256s, URLs and licenses. Do not run, install, import or check out target code.

## Eligibility and stopping rule

Read in frame and pair order. Choose the first qualifying pair per project until six projects per stratum or exhaustion. Keep skipped and excluded leads with reasons. Reject competing module owners, prose-only edits, unmatched executable changes and eligibility dependent on a live service, credentials or unverified scheduling. Require at least one unchanged test that reaches a changed operation in both revisions and one independent unchanged test that bypasses all material edits in both. Both operations must differ syntactically in the same named function or method body. Check entry, earlier exits, imports, setup, teardown, collection and independent paths.

General has no additional mechanism requirement. Enriched requires a project metaclass, project fixture, shared mutable project state or explicit project object construction on a reaching or bypass path. Use the first applicable family with capacity, in that order, at most four per family. Record the mechanism and source basis. A shortfall stays visible. No predictions may influence this search, and cases never change in response to outcomes.

## Source review

Read every discovered head test. Record both definition spans, exact edited operation ranges and the rationale. Directly changed head definitions count as affected. Otherwise a test is affected if one supported row reaches a changed operation, unaffected when all relevant paths bypass every edit, and uncertain when the source does not settle this. Distinguish execution from import of an unused definition. Assume an isolated ordinary invocation with compatible declared dependencies and successful ordinary environmental prerequisites, documenting additional assumptions. Reaching the operation does not imply a failure. Review status is draft by agents, human review pending. Primary labels come from the admitting reviewer. If a second reviewer is available, give only the sealed source and coordinates, preserve the separate judgments and disagreements, and keep primary scores on the original labels.

The source pack and judgments must be frozen along with all candidate methods, references, settings and decision rules before prediction. Retain the first observation, failures and abstentions. Never tune on the panel during this cycle. Score the strata separately and pooled with population filtering before each per-change cutoff (1, 3, 5, 10 and full) for whole head and unchanged. Uncertain and unclassified picks consume budget outside classified denominators. The primary contrast is unchanged uncapped against milestone 100. Keep all safety, performance and independent-project gates.
