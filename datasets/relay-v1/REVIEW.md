# Which edit did the trace reach?

This is a second look at the [original Compass discrepancies](../compass-fresh-v1/FIRST_ERRORS.md).
It leaves the draft judgments and all recommendations intact. Human review is
pending. The [nominations](targets.json) refine the original intervals using
the [source rationales](../compass-fresh-v1/screen/annotations.json). They
are development review data, unavailable to the selection rules. Coordinates
are one-based lines and zero-based UTF-8 byte offsets, end exclusive.

## Two earlier assignments in TorchCRF

[Source pair](../compass-fresh-v1/screen/compass_013.json) · [First evidence](../compass-fresh-v1/first/compass_013.json)

The nominated denominator operation is the right side of the assignment to
`mask_t` at 159, base columns 21–63 and head 21–38. The base chooses a CUDA
transfer or the original tensor. The head calls `mask_t.to(device)`. Starting
the conditional does not establish that the CUDA arm ran. Setup supplies a
three-step sequence. Reaching the assignment still requires the external
tensor operations to succeed and the loop at 152 to iterate.

| Unchanged caller in tests/test_crf.py | First proof | Review |
|---|---|---|
| `TestCRF.test_compute_log_likelihood` | Call at 66 enters `CRF._compute_denominator_log_likelihood`. The base boundary 142:8 pairs with head 141:8–25, `device = h.device`. | Related. Recheck the size and mask operations before attributing the later transfer. The numerator call at 72 is another reason to inspect the test. |
| `TestCRF.test_forward` | The call at 57 enters `CRF.forward`. One trace takes the numerator at 49 via 204–206 to `_calc_trans_score_for_num_llh`, base boundary 242:8 to head 241:8–25. Another reaches the earlier denominator assignment above. | Different on the first trace, related on the second. Neither certifies 159. Check the earlier numerator effects and the assumed device before crediting the target. |

Both drafts say affected. Independent review should record whether the
three-step input and ordinary CPU assumptions suffice to establish the later
operation. The current receipts stop at the earlier edits.

## A schema dependency in SQLow

[Source pair](../compass-fresh-v1/screen/compass_036.json) · [First evidence](../compass-fresh-v1/first/compass_036.json)

The nominated production decision in `src/sqlow/__init__.py::Value.load`
begins at 61:17 in both revisions. A float field skips it. A nonempty row and
an applicable field are needed. The old membership comparison ends at column
43 and the new Boolean equality ends at 35. The head assignment at 62 is a
strictly stronger claim.

All three traces start in the session autouse fixture `after_tests`. Despite
its name and comment, this ordinary fixture runs during setup. The call at
base 31 and head 33 enters the lambda, which expands `**fields` before calling
`create_table`. Its changed binding is in **tests/test_create_table.py**,
base 6–11 and head 6–12. The head adds `is_good: bool` to the schema. The
binding originates at module initialization. The read happens during fixture
setup. All three arrivals are different from the production operation.

| Unchanged caller in that file | Other source evidence | Question for independent review |
|---|---|---|
| `test_all` | Reads all at 73 / 76. It inserts nothing and expects a prior row. The fixture drops the table once per session. | Is an empty table a defensible control under the agreed invocation? Does the companion schema itself invalidate the control? Draft unaffected, eligibility disputed. |
| `test_delete` | Inserts at 83 / 86, then reads at 86 / 89 before the count assertion or deletion. | Does the inserted row survive until this read? Review transaction and schema assumptions independently of the expected count of two. Draft affected. |
| `test_delete_all` | Inserts at 103 / 106 and reads at 106 / 109 before clearing and reading again. | Confirm the first nonempty result and resulting field types. The later empty read alone cannot certify conversion. Draft affected. |

The list comprehension at base 323 and head 325 calls `Value.load` once per
row. The separate `tests/test_sqlow.py` controls `test_rename` and `test_all`
also warrant review. They assume existing records. A populated database can
change the production judgment. No row existence is inferred from a test
assertion, no database was opened, and no case was removed.

## Eight additional nominations

| Case | Chosen operation | Evidence boundary |
|---|---|---|
| fastdtw | Range bound at 45, base columns 57–63 to head 51–70 | The first iterable is evaluated outside the comprehension body. This says nothing about either same-line index. |
| Logic-Bot | Attribute read at 17:27–39 in `move_forward` | Both sequence and Twitter traces read the operand to length. |
| sorting | First inserted assignment at head 24:4–19 | The base evidence is the paired boundary at 24:4, never execution of the missing statement. |
| alphabet-detector | First assignment at head 44:8–78 | Base boundary 44:8. This is separate from the subsequent use of the local. |
| vimeo-dl | Pattern list in `_validate_url`, 197–202 to 199–206 | All three traces start the list. None proves a match or a successful download. |

For each judgment record reviewer, date, test ID, base and head operation,
runner and state assumptions, assessment of companion edits, agreement or
disagreement with the frozen draft, and rationale in a separate file.
Use the independent [blind view](../compass-fresh-v1/README.md) before
consulting the saved trace. A different arrival cannot establish avoidance.
