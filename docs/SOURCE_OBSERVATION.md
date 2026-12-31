# Can a test see the edited source?

An annotation can change a test even when the test never calls the edited
function. In this [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon)
example, a helper raises an exception. The test uses the traceback to read
the helper's whole file, including an annotation on a different function.

## Try the three observations

Run the [offline comparison](../scripts/evaluate_source_observation.py#L74)
from the project root. It uses authored snapshots and needs no historical
reports, network access or credentials.

```sh
.venv/bin/python -m scripts.evaluate_source_observation --examples
```

In `src/books/io.py`, the typing import and the annotation on `save`
change from `BinaryIO` to `IO` and `IO[bytes]`. The unchanged `snapshot`
helper in the same file raises `ValueError('marker')`. The example test
in `tests/test_work.py` reads as follows.

```python
with pytest.raises(ValueError) as caught:
    inventory.snapshot()
trace = caught.traceback
entry = trace[-1]
code = entry.frame.code
text = str(code.fullsource)
assert 'BinaryIO' in text
```

Pytest's [traceback entries](https://github.com/pytest-dev/pytest/blob/9.2.0/src/_pytest/_code/code.py#L359-L380)
follow the captured call sequence. Its [fullsource property](https://github.com/pytest-dev/pytest/blob/9.2.0/src/_pytest/_code/code.py#L97-L102)
can retrieve the entire file for a code object. Reading that property
requires no explicit file operation in the test. In the example, the
previous checks missed this route and removed the test's conservative
import path in all three variants.

| Variant | Test observation | Candidate decision |
| --- | --- | --- |
| `provider` | Index `-1` selects the helper at `src/books/io.py:5`. The file contains `BinaryIO` on base and lacks it on head. | Restore `tests/test_work.py::test_case` with its earlier conservative evidence. |
| `caller` | Index `0` selects the unchanged caller at `tests/test_work.py:5`. Its own assertion contains the literal on both sides. | Keep the exclusion. The source being inspected is unchanged. |
| `message` | The test checks `'marker' in str(caught.value)`. The helper raises the same literal exception in both revisions. | Keep the exclusion. The assertion observes exception text. |

The example's `contains_BinaryIO` field illustrates the difference using
the supplied snapshots. The verifier ignores the search term. Any
supported read of the edited file defeats this exclusion, even when
the particular assertion might still pass. Restoring the recommendation
leaves the effect on the test unknown.

## What the verifier checks

* The [earlier withdrawal](../scripts/horizon_annotations.py#L450)
  established that the annotation was postponed. The [file checks](../scripts/prism_effects.py#L297)
  account for explicit reads and several reflection APIs. A traceback
  property can expose source without any of those names or a path write.
* The [producer](../scripts/source_observation.py#L82) follows a direct
  package import and re-export to a helper that immediately raises. It
  records the caller and provider symbols and spans. It then follows the
  capture, each assignment and load, the selected entry and the values
  delivered to the assertion. Source positions use one-based lines and
  zero-based, end-exclusive UTF-8 byte columns.
* The [independent checker](../scripts/source_observation_check.py#L192)
  starts at the assertion, finds the preceding assignments in reverse
  order and resolves the helper from its declaration back through the
  package. Both sides need a valid original withdrawal, authenticated
  source and commit records and complete matching evidence. Each pass
  builds its own inventory once per source pair. Verifying one test
  cannot consume a possible reader for the next test.
* A separate [message check](../scripts/source_observation_check.py#L10)
  links `str(local.exception)` in an adjacent assertion to the preceding
  `with self.assertRaises(...) as local` in the same block. Reusing a name
  in a later block creates a new binding. The records describe syntax.
  They do not claim the test ran or the exception message was correct.
* The [projection](../scripts/source_observation_check.py#L338) can only
  revisit withdrawals supplied by its verified parent. An edited-file
  observation or an incomplete proof restores the original category and
  relative position. The reason distinguishes a source read from a
  failure to verify. No new exclusion or positive path is inferred.

## Controls and remaining risk

The [original probe matrix](PACKAGE_SAFETY.md#probe-matrix) covers the
Atlas collision and six Horizon probes. Their inherited results stand,
including the explicit source reader at `src/books/io.py:5`. Meridian's
[cached path control](../scripts/review_prism.py#L21) also still restores
the recommendation. These additional checks isolate the indirect route.

| Evidence | Earlier result or risk | Check and limit |
| --- | --- | --- |
| [Direct and aliased frame reads](../tests/test_source_observation.py#L13) | A source property can bypass the file-operation inventory. | Restore the provider read. The two caller indices, two provider indices and renamed identifiers preserve file identity. |
| [Overwrites and competing readers](../tests/test_source_observation.py#L132) | A variable name or an unverified frame index cannot establish a unique file. | Restore on dynamic selection, conflicting writes, a helper escape, an unsupported formatter or another unresolved reader. This may retain unrelated tests. |
| [Exception text](../tests/test_source_observation.py#L202) | One local name can refer to several captures. | Recover the adjacent binding even inside a loop. Reject an intervening write, mismatched capture or unverified conversion. |
| [Separate file data](../tests/test_source_observation.py#L256) | Blanket rejection of file reads would lose supported exclusions. | Keep a verified data read. A missing reader site defeats its certificate. File provenance still depends on the inherited ordinary-filesystem assumptions. |
| [Changed evidence](../tests/test_source_observation.py#L294) | A forged success flag, missing side or moved span could conceal observation. | Rebuild the evidence from both snapshots. [Isolated and batched checks](../tests/test_source_observation.py#L432) agree and damaged evidence affects only its own decision. |

The traceback proof supports one ordinary test, a single synchronous
`pytest.raises` block, a direct zero-argument helper and a literal
`ValueError`, `TypeError` or `RuntimeError`. It allows up to 12 local
assignments, 16 expression levels, 48 trace steps and 64 observation
sites per revision. It assumes normal pytest behavior, stable source
availability and no external interference. It cannot rule out every
indirect reader, custom loader, exception formatter or plugin.

## Historical scope

The [replay](../scripts/evaluate_source_observation.py#L120) enumerates
all surviving postponed-annotation withdrawals from the authenticated
Meridian report. It revalidates the two relevant input pairs and applies
the earlier [field checks](FIELD_OWNERSHIP.md) where required. The
[original case review](../datasets/horizon-v1/WITHDRAWALS.md#tomli-and-tomli-w--fourteen-conservative-paths)
lists every test. Counts below are per revision and count each source
site once across the tests in that pair.

| Pair and changed lines | Observation inventory | Result |
| --- | --- | --- |
| [tomli_load](../datasets/postponed-imports-v1/tomli_load.json) · `src/tomli/_parser.py:10,57` | Seven file-operation sites, including fixture and temporary data. Seven conversions in `tests/test_error.py` use captures on lines 12, 16, 22, 26, 33, 38 and 53. | Keep 13 exclusions. |
| [tomli_io](../datasets/annotation-impact-v1/holdout/tomli_io.json) · `src/tomli_w/_writer.py:8,30` | Five file-operation sites, including the temporary write and read at `tests/test_write_file.py:7,9`. Two `pytest.raises` blocks in `tests/test_invalid.py` bind no exception information. | Keep one exclusion. |

See [validation and compatibility](VALIDATION.md#indirect-source-inspection-and-observation-tracking)
for exact commands, measurements and the separate Fixture runner replay.
The evidence addresses one observation family on two related development
projects. **Roadmap 85 stays open.** Broader checks on runner records
in both revisions, layout eligibility and the full integrity and resource
gates remain outstanding. The [Horizon release veto](../datasets/horizon-v1/REVIEW.md)
and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
remain in force. The production analyzer, ranking, dashboard and public
report format are unchanged.
