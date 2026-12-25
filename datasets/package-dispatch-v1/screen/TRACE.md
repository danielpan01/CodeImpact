# Package dispatch source judgments

Read the [plan](PROTOCOL.md), [frame](frame.json), [ledger](search.json)
and [draft labels](annotations.json) alongside the captures below.
These judgments use source only. They describe execution paths inferred
under normal project setup, without any observation of test outcomes.
Independent human review is pending.

The 20 pinned repositories yielded 704 adjacent pairs. All pins were
available. Five histories reached root and three reached the four-lead
limit. The other twelve stopped at 40 pairs. The 1,269 reachable commits
in the depth-41 bare stores were disjoint across projects and did not
match the earlier recorded revision IDs checked against the baseline.
Catalog metadata used for discovery can predate the frame. The checks
are against earlier repository samples and search frames.

The mechanical screen excluded 685 pairs and retained 19 leads. Review
excluded 12, accepted three and stopped on four later leads for already
represented projects. Diffs were available in batches. Only the first
qualifying lead per project was eligible. No wildcard re-export qualified.
All three edits lie behind explicit package exports. One also edits the
body of a loop dispatching ordered rules and takes the registry slot by
precedence. It cannot establish transfer to a modified handler reached
through a first-match registry.

| Capture | Python files per side | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: |
| [Normality](pkg_normality.json) | 15 | 6 | 20 | 0 |
| [Cucco](pkg_cucco.json) | 13 | 3 | 18 | 2 |
| [Python Scriptures](pkg_references.json) | 7 | 7 | 7 | 0 |

All 63 discovered definitions are unchanged, including their decorators.
There are no unclassified definitions. Each operation below has exactly
one positive and one negative witness. Other definitions have case-level
labels only. Ranges are inclusive and one-based. Each capture includes
the complete supported Python source, discovery and raw Git receipts,
source SHA-256 values, license text on both sides and review inputs.
The non-Python review inputs stay out of analysis.

## Normality

[Upstream edit](https://github.com/pudo/normality/commit/c2168a3206997455c549dd833f45086cd6ee6530)
under MIT. In both revisions, `tests/test_normality.py:3,30–32` imports
and calls `ascii_text` through `normality/__init__.py:13`. The literal
contains non-ASCII letters. On a cold cache, lines 61–64 of
`normality/transliteration.py` route to the helper at 67–72. With ICU
available and returning a string as intended, the condition at **70–71**
changes polarity. Reaching the condition does not require an encoding
fallback. The stringification examples at 62–65 of that same test file
exercise a separate export with no transliteration.

The slug example at test line 43 contains U+02BC. Its Lm category
survives the slug table at `normality/constants.py:46–71` and reaches
`normality/slugify.py:33`. ASCII filename examples instead return at
`transliteration.py:63`. Initialization of ICU objects is unchanged.

## Cucco

[Upstream edit](https://github.com/davidmogar/cucco/commit/972390f97f9b8dfa910aa512370f287ccfda9ad9)
under MIT. In both revisions `tests/test_cucco.py:13` obtains `Cucco`
through `cucco/__init__.py:9`. Setup at 31–32 uses the default config.
The first normalization example in the retained `tests/test_cases.json`
supplies no overrides to lines 34–36. The list at `cucco/config.py:10–15`
is bound at line 32. The parser at `cucco/cucco.py:79–82` yields
`replace_punctuation` first. Lines 129–130 enter the loop body at
**131 → 131–134**. The head wraps the rule lookup and call in an
exception handler. Entry into the changed dispatch operation establishes
the witness even if the handler never catches an exception. The control
at `tests/test_cucco.py:38–40` calls the individual accent helper directly.

The retained batch line inputs establish calls at `cucco/batch.py:93–94`
through the local fixture and file processing. The two watcher tests
remain uncertain because external callbacks may observe a missing or
empty file depending on scheduling. No callback delivery is assumed.

## Python Scriptures

[Upstream edit](https://github.com/davisd/python-scriptures/commit/f83df2fdd25f076efc41dc8cd2aaf32ac508ba47)
under BSD-3-Clause. The formatting test at
`scriptures/tests/test_formatting.py:17–27` passes a John 1:1 example
to the file-local helper at 5–11. It invokes the formatter from
`scriptures/__init__.py:3–4` after normalization. The assignment in
`scriptures/references.py` at **51–52** now unpacks five values.
The normalization control at `scriptures/tests/test_normalization.py:12–21`
uses the same first input. Its helper at 5–6 ends at the shared
normalizer. The normalizer never calls the formatter.

## Replay

Use `python -m scripts.package_screen` for offline verification.
For source replay add `--mirrors DIR` with bare stores `p01.git`
through `p20.git` in frame order, each containing the specified tip
and its first 40 first-parent ancestors or the root. The optional
replay regenerates the mechanical decisions and captures. It does
not regenerate human judgments or execute the captured projects.
