# Reaching the Split Folders count comparison

The [development capture](../batch-pipeline-v1/screen/batch_split.json)
contains eight unchanged calls to `fixed` that reach the comparison at
`splitfolders/split.py:249` in both revisions. None of their possible
first classes is exactly at the requested count. **The comparison runs
in the source model, and its Boolean result stays the same for these
inputs.** The [earlier source judgments](../batch-pipeline-v1/screen/TRACE.md#split-folders)
describe reach. No test or analyzed package ran.

## Follow one call

Line numbers are one-based, inclusive and shared by both revisions.

1. At `tests/test_split.py:120–131`, the test constructs two disjoint
   paths relative to its own directory, removes prior output, then
   calls `fixed` at 126. The binding at 7 passes through the wildcard
   at `splitfolders/__init__.py:3`. The [caller analysis](../../scripts/helper_calls.py)
   resolves that function and binds its arguments, including defaults.
2. In `splitfolders/split.py:101–121`, the provider wraps an integer as a
   single count and permits one, two or three entries. A three-count
   request with oversampling exits before input validation. The call
   at 121 checks existence at 52, directory type at 58 and a nonempty
   class listing at 61–62. The helper at `splitfolders/utils.py:4–8`
   lists direct child directories.
3. The optional progress indicator at `splitfolders/split.py:123–124`
   leaves the arguments and iteration intact. The listing at 126
   feeds the loop at 128–139. The call to `split_class_dir_fixed`
   at 130–138 precedes the return and oversampling work at 144–172.
4. The helper at 243–270 prepares its items at 247. Listing at 219
   calls `splitfolders/utils.py:11–19`, which includes direct ordinary
   files and skips names starting with a dot. Grouping at 221–222 is
   conditional. Sorting at 224 and shuffling at 225 preserve length.
5. The comparison at 249 changes from `len(files) > sum(fixed)` to
   `len(files) >= sum(fixed)`. Its negation controls the error at
   249–252. Even an insufficient count reaches that comparison. The
   proof ends there, before the subsequent file operations.

## Counts for every possible first class

Both Git trees contain the same two direct class directories under each
input. All four are trees with mode `040000`. Under `tests/imgs` the
ordinary files have mode `100644` and number 11 in `cats` and 9 in
`dogs`. Under `tests/imgs_texts` the 10 and 8 ordinary files form
5 and 4 pairs respectively. The tree IDs in the capture are
`06d90d16bac6881d9273ae7b5d9b1564b58b78ef` before and
`7600cf7aeba1759957b429341888e26936f77c67` after.

| Call line in tests/test_split.py | Count argument | Oversample | Required | Available in cats / dogs | Comparison in both revisions, cats / dogs |
| --- | --- | --- | ---: | ---: | --- |
| 126 | `(2, 2)` | No | 4 | 11 / 9 | true / true |
| 140 | `(2,)` | No | 2 | 11 / 9 | true / true |
| 154 | `2` | No | 2 | 11 / 9 | true / true |
| 168 | `(2, 2)` | Yes | 4 | 11 / 9 | true / true |
| 183 | `(9, 1)` | Yes | 10 | 11 / 9 | true / false |
| 192 | `(3, 2, 2)` | No | 7 | 11 / 9 | true / true |
| 224 | `(1, 1)` | No | 2 | 5 / 4 pairs | true / true |
| 243 | `(1, 1)` | Yes | 2 | 5 / 4 pairs | true / true |

These are separate possibilities for the first iteration. The order of
the directories is unknown. At line 183 the test surrounds the call
with `pytest.raises`. If `dogs` is first, the guard can stop the loop
before `cats` is processed.

### Prefix proof

The grouping function at `splitfolders/split.py:175–210` starts with a
whole filename and shortens it one character at a time. The analysis
counts all nonempty prefixes. For each name, the longest prefix with
at least the requested number of members must have exactly that many,
including the name itself. Every member must independently select the
same prefix. This gives disjoint complete groups. Removing one completed
group leaves the decisions for the others intact, so the proof holds
regardless of file enumeration order.

For example, the two names ending in `unsplash copy.jpg` and
`unsplash copy.txt` in `cats` select a prefix ending in `copy.`.
The corresponding original pair selects a different prefix ending in
`unsplash.`. No image or text contents are needed. The proof records
class paths, modes, basenames, matched prefixes, groups, effective
counts and the comparison value for each class. Sorting those records
only makes the evidence deterministic.

## Controls and limits

The invalid call at `tests/test_split.py:19` uses the absent
`tests/imgsxx` path. The call at 31 uses `ratio`, which invokes a
different helper at `splitfolders/split.py:86–95`. The
[focused tests](../../tests/test_helper_guard.py) also include an
independent package with renamed functions, an exact equality boundary,
ambiguous imports, an early exit, changed grouping, a moved guard,
missing entries, invalid modes and an empty class. Any uncertain first
class withholds the whole proof.

The [provider check](../../scripts/helper_guard.py) assumes the caller
has authenticated the complete tree and bound the arguments. It assumes
an isolated POSIX tree matching Git names, standard library behavior and
normal operation of the optional progress reporter when present.
It uses the two revisions' source syntax, a binding audit and
identifier-consistent statement patterns. Only a change between strict
and inclusive comparison qualifies. Surrounding source must agree.
Preparation is local to one provider and revision. Calls separately
verify arguments, directory facts and any active prefix logic. The
uncached entry point rebuilds the source proof.

The bounds are 24 Python files, 100,000 source characters and 20,000
syntax nodes per revision, 2,048 Git entries, 512 characters per path,
32 classes, 128 visible files per class and 128 characters per visible
basename. Only tree and ordinary blob modes are accepted. Count arguments
are positive integers up to 1,000,000. Group widths range from two to
eight. Unsupported inputs return no new evidence.

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_helper_guard.py`.
