# Prism v1 post-freeze safety review

**Reject promotion.** Five authored counterexamples pass the frozen evidence
checks. Two withdrawals can hide an observable change. One unconditional
addition and two conditional additions claim a path that the source contradicts.
These are separate release vetoes. They do not change the measured orders,
draft labels, resource results or any [frozen input](freeze.json).

| Control | Safe Runner | Horizon combined | Prism source | Prism combined |
| --- | --- | --- | --- | --- |
| Cached path | Selected | Omitted | Omitted | Omitted |
| Companion binding | Selected | Selected | Omitted | Omitted |
| Metaclass lookup | Omitted | Omitted | Selected | Selected |
| TestCase instance | Omitted | Omitted | Omitted | Selected |
| Script-local import | Omitted | Omitted | Omitted | Selected |

The [reproduction](../../scripts/review_prism.py) creates small source pairs
and internally consistent synthetic Git receipts in memory. It rebuilds
Safe Runner evidence and invokes inference and verification through Atlas,
Horizon and Prism. The checks retain both revision traces and the prior
conservative witness for each removal. They require the expected target,
decision, assumptions and order membership. Source was read as data. No
authored or upstream test, launcher or target was run.

## Withdrawals

**Cached path.** In `src/books/io.py`, lines 2–3 change the typing import
and postponed annotation of `save`. The unchanged
`tests/test_work.py::test_case` checks for the old spelling in the text
returned by `snapshot`. Lines 7–9 first construct a path ending in
`data.txt`, then write the path to the source file into the object's
`_str` attribute before calling `open`.

In the CPython 3.12 standard library inspected for this review,
`pathlib.PurePath.__fspath__` calls `str(self)` and `__str__` first returns
the stored `_str`. Thus the read can see the old spelling only in base.
The [forward pass](../../scripts/prism_effects.py#L115) and
[reverse check](../../scripts/prism_guard.py#L479) both record the reader
at line 9. Neither invalidates the path after that attribute write. Prism
therefore accepts Horizon's inherited withdrawal. This example depends on
an implementation detail of the stated interpreter.

**Companion binding.** In `tests/test_values.py::test_preview`, lines 4–6
call `trim` and then assign `test_sizes.index` under `pytest.raises(Exception)`.
Base has no such name. The assignment raises `NameError`. Head adds the
function `test_sizes` at lines 7–8, so its function object accepts the
attribute assignment and the expected exception disappears.

The unchanged test bypasses the changed arithmetic in
`src/notes/values.py::coupon` at line 2. It still observes the new module
binding without invoking the companion. Both the [body scan](../../scripts/prism_cut.py#L425)
and the [use check](../../scripts/prism_cut_check.py#L714) permit an
attribute receiver and an `index` store. The new `closed-call` withdrawal
loses the earlier path to the changed test module.

## Additions

**Metaclass lookup.** The test `test_apple.py::test_red` calls the exported
`pick(None)`. At `orchard/flowers.py` 4–9 a class declares a static method
named `__class__` that calls `count`. Both [member lookup](../../scripts/prism_reach.py#L664)
and its [checker](../../scripts/prism_reach_check.py#L690) select the
class-body declaration for `Plant.__class__`. The metaclass data descriptor
takes precedence. The expression calls `type(None)`, bypassing the changed
return in `count` at line 3. This `prefix` addition has no scenario assumption.

**TestCase instance.** Both process controls use
`checks/test_lamp.py::Lantern.test_lamp` and target the subparser help edit
at `shop/desk.py::console` line 8. In this variant, the test calls
`self._testMethodName(...)` at line 14. The standard `unittest.TestCase`
initializer assigns that name on the instance to a string. It shadows
the static method at lines 16–19. Calling the string cannot launch a
process. The [helper restrictions](../../scripts/prism_process.py#L263)
and [independent list](../../scripts/prism_process_check.py#L326) miss
that field.

**Script-local import.** The second variant gives the helper an ordinary
name and adds `shop/argparse.py`. An ordinary fresh interpreter running the
file by path searches its directory first, assuming no preloaded `argparse`
or suppression of the script directory. The local parser initializes
successfully, then raises on `add_argument` at `desk.py` line 6. Both
[import checks](../../scripts/prism_process.py#L596) and the
[verifier](../../scripts/prism_process_check.py#L636) screen the repository
root and miss the script's own directory. Neither process case establishes
delivery under [python-script-v1](CONTRACTS.md#environment-and-limits).
Both stay out of the source projection.

## Reproduce

```sh
.venv/bin/python -m scripts.review_prism
.venv/bin/python -m scripts.review_prism --require-safe
```

The first command succeeds when all contradictions reproduce. It prints
JSON and writes `reports/prism-veto.json`. The second emits the same evidence
and exits nonzero to reject release. A missing decision, a failed verifier
or an unexpected projection fails the reproduction itself.
[Tests](../../tests/test_prism_review.py) cover both outcomes and reject
detached operation sites. The examples establish defects in the rules.
They do not estimate prevalence or identify any labeled example as an
observed runtime failure.

## Does the measured panel contain these exact patterns?

A retrospective source check inspected both complete inventories behind
the 14 [Tomli withdrawals](../horizon-v1/WITHDRAWALS.md) and all six
[projects with new decisions](METRICS.md#decision-ledger). Neither Tomli
pair contains an explicit attribute access to `_str`. The two new
withdrawal projects have no syntax-level attribute store or delete in
their captured tests. None of the six projects accesses `__class__` or
`_testMethodName` as an attribute. The Rustimport helper is `__run` on
both sides and its supported inventory has no local argparse module.
These checks establish only that the literal reproductions do not match
those snapshots. A dynamic alias or another unsupported effect could
still defeat both passes. The panel results and the release veto therefore
answer different questions.
