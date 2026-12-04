# Fresh-repository evaluation v8

The first v8 measurement covers four changes across three previously unused
MIT-licensed repositories. Two changes left the test tree intact and two
changed production and test source together. V7 serves as regression data
because it informed analyzer development. Pathvalidate was also excluded.
The protocol specifies the repository order, cutoff, eligibility criteria
and stopping rule. The ledger records the revisions inspected and the reasons
for selection or exclusion. [Protocol](../datasets/real-v8/PROTOCOL.md) ·
[Selection ledger](../datasets/real-v8/selection.json)

The freeze binds the complete supported Python snapshots, both Git trees,
license text, source hashes, discovery inventory, engine identities and
source-only review pack. All 129 head test definitions have a source rationale:
63 affected, 63 unaffected and three uncertain. The discovery audit found 129
test-shaped definitions in each revision across the four changes, zero outside
discovery and zero unparseable Python files. Parameter rows count together
as one test definition. Labels are drafts and independent review is pending.
[Frozen inputs](../datasets/real-v8/freeze.json) ·
[Source-only review pack](../datasets/real-v8/REVIEW.md)

## Engine and baseline results

The replay evaluates both frozen analyzer configurations and the existing
one-hop changed-module baseline. The latter selects tests in changed files
and tests whose modules explicitly import a changed production module. The
earlier analyzer configuration disables the guarded-write rule. Running
the actual archived CodeImpact engine at `9064e24` independently reproduced
all four earlier report digests. The gate validates the evidence and revision
for each analyzer recommendation and compares the complete measurement to
the first result. [Engine hashes and settings](../datasets/real-v8/engines.json)

The two analyzer revisions produced identical selections and evidence in every
case. They share one row below. Counts are per test definition per change.
Uncertain columns give selected / unselected. Precision excludes uncertain
labels. The JSON receipt lists the selected and missed IDs for each method,
case, repository and change group. [First measurement](../datasets/real-v8/first-result.json)

| Scope | Method | Selected / discovered | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| classify_cached_key | Both analyzers | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| classify_cached_key | One-hop | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| identify_env_shebang | Both analyzers | 32/36 | 4 | 26 | 0 | 4 | 2/0 | 13.33% | 4/4 |
| identify_env_shebang | One-hop | 28/36 | 4 | 23 | 0 | 7 | 1/1 | 14.81% | 4/4 |
| ini_parser_extraction | Both analyzers | 24/24 | 23 | 1 | 0 | 0 | 0/0 | 95.83% | 23/23 |
| ini_parser_extraction | One-hop | 24/24 | 23 | 1 | 0 | 0 | 0/0 | 95.83% | 23/23 |
| ini_path_protocol | Both analyzers | 24/24 | 21 | 3 | 0 | 0 | 0/0 | 87.50% | 21/21 |
| ini_path_protocol | One-hop | 24/24 | 21 | 3 | 0 | 0 | 0/0 | 87.50% | 21/21 |

| Scope | Method | Selected / discovered | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| pytest-dev/iniconfig | Both analyzers | 48/48 | 44 | 4 | 0 | 0 | 0/0 | 91.67% | 44/44 |
| pytest-dev/iniconfig | One-hop | 48/48 | 44 | 4 | 0 | 0 | 0/0 | 91.67% | 44/44 |
| asottile/classify-imports | Both analyzers | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| asottile/classify-imports | One-hop | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| pre-commit/identify | Both analyzers | 32/36 | 4 | 26 | 0 | 4 | 2/0 | 13.33% | 4/4 |
| pre-commit/identify | One-hop | 28/36 | 4 | 23 | 0 | 7 | 1/1 | 14.81% | 4/4 |
| production-only | Both analyzers | 69/69 | 36 | 32 | 0 | 0 | 1/0 | 52.94% | 36/36 |
| production-only | One-hop | 69/69 | 36 | 32 | 0 | 0 | 1/0 | 52.94% | 36/36 |
| paired | Both analyzers | 56/60 | 27 | 27 | 0 | 4 | 2/0 | 50.00% | 27/27 |
| paired | One-hop | 52/60 | 27 | 24 | 0 | 7 | 1/1 | 52.94% | 27/27 |
| overall | Both analyzers | 125/129 | 63 | 59 | 0 | 4 | 3/0 | 51.64% | 63/63 |
| overall | One-hop | 121/129 | 63 | 56 | 0 | 7 | 2/1 | 52.94% | 63/63 |

The two analyzers selected all 69 tests on the production-only changes,
including 32 draft false positives. Broad selection therefore persisted even
when the test files were identical. The one-hop baseline selected four fewer
definitions overall, all in Identify's CLI tests: three draft false positives
and one uncertain test. All three methods selected all 63 affected tests.

## Largest error groups

**Classify-imports accounts for 29 of 59 analyzer false positives**, all
with conservative module/import evidence. The edit replaces a local key
descriptor with `functools.cached_property` on the two import record classes.
`test_import_import_key` exercises the edited descriptor directly.
`test_import_import_repr` reads the AST node's names to format the object and
does not read its key. Its recommendation follows the test module to the
production module. Two more false positives, `test_application_directories`
and `test_application_directory_case`, use `Settings` to classify temporary
directories. Their evidence passes through `Settings` to the module containing
the descriptors. [Case and source rationales](../datasets/real-v8/cases/classify_cached_key.json)

**Identify accounts for 26 false positives**, with 14 conservative explanations
and 12 resolved call paths. Both filename-only CLI tests pass the literal
`--filename-only` flag. The CLI chooses `tags_from_filename`; their
recommendations follow `main` and its module import to the changed shebang
parser's module. In contrast, `test_file_not_found` relies on a relative
path's absence and carries an uncertain label. Among the resolved paths,
`test_tags_from_path_directory` reaches a directory-mode early return before
shebang parsing. The call graph also contains the later call chain from
`tags_from_path` to `parse_shebang`. The affected executable-file test takes
that chain with an actual env shebang in its source fixture.
[Case and source rationales](../datasets/real-v8/cases/identify_env_shebang.json)

The two iniconfig changes account for four false positives. In the paired
extraction, `test_ParseError` constructs an exception and checks its string.
Its recommendation ends at the changed test module. For the production-only
path change, two false positives have module evidence. The third,
`test_tokenize`, has a resolved path through `parse_lines` to `ParseError`,
but its inputs are successful parse rows. [Path protocol](../datasets/real-v8/cases/ini_path_protocol.json) ·
[Parser extraction](../datasets/real-v8/cases/ini_parser_extraction.json)

## Next accuracy milestone

Start with Identify's two explicit filename-only CLI tests. Verify in both
revisions that the literal switch binds the callable to `tags_from_filename`,
that package initialization is independent of the shebang edit and that every
other path is accounted for. Use the executable env-shebang case as a positive
control and preserve the uncertain relative-path case. Pin any subsequent
improvement separately. Classify-imports descriptor consumers are a second
candidate. Once v8 guides a refinement, use a new sample to measure its
generalization. The four purposively selected changes and draft labels limit
how far the current precision and recall estimates can be applied.

## Offline replay

```sh
make evaluate-real-v8
PYTHONHASHSEED=173 .venv/bin/python -m scripts.evaluate_real_v8 --reverse
```

Both commands validate the frozen inputs, compare the recomputed result with
the pinned first measurement and write `reports/real-v8-evaluation.json`.
The second reverses the case order and each snapshot's file order. CI runs
the standard target alongside v6, v7 and the Schema validation gate.
