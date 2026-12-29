# Which argument stopped the call?

This offline [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon)
study checks two decisions. Can a test get past registration and reach
an edited wrapper? Can CodeImpact justify excluding a test because an
earlier call stops before the edit?

## Try the five examples

From the project root, run the [comparison](../scripts/evaluate_call_binding.py#L77)
on authored source. It needs no captured repositories or credentials.

```sh
.venv/bin/python -m scripts.evaluate_call_binding --examples
```

Start with `omitted` and `expanded`. Both tests supply a factory.
The registration method defaults to `scope=Scope` and then calls
`scope(factory=factory)`. The [earlier check](../scripts/horizon_delivery.py#L347)
represented the imported constructor with the string `'default'`.
It screened explicit keyword names. Unpacking a dictionary let an
ordinary string pass that check.

| Example | Earlier decision | What the new evidence shows |
| --- | --- | --- |
| `omitted` | Add the wrapper test | Keep it. The declaration at `shop/store.py:6` supplies the imported constructor. |
| `expanded` | Add the same test | Withhold it. The outer call binds successfully. The value in `options` at `test_storage.py:5` arrives via `**options` at line 6. Calling that string would stop registration. |
| `mixed` | Exclude the test. The old binder reports the extra positional input first. | Keep the exclusion. In `dispatch('bad', 'extra', wrong=1)` the first rejection is `wrong=1` at `test_book.py:5`, columns 27–34. The function body is never entered. |
| `guard` | Exclude the test | Keep the exclusion. The local value `'bad'` fills `mode`. The first guard at `book.py:3` raises inside the function. |
| `valid` | Retain the resolved test | Retain it. Changing the local to `'ok'` lets the call reach the edit. There is no withdrawal to check. |

The output shows the selection before and after this check. For an
existing exclusion, `keep` preserves that exclusion. A veto on an addition
means its evidence is insufficient. It leaves the dependency unknown.

## How the evidence works

1. The [producer](../scripts/call_binding.py#L68) records the call,
   declaration and parameter spans in each revision. Inputs distinguish
   the receiver, positional and named arguments, unpacked values and
   defaults. Each successful binding maps a parameter to an input index.
   A failure identifies the rejected input or the first missing required
   parameter in declaration order. Spans use one-based lines and
   zero-based, end-exclusive byte columns.
2. The [checker](../scripts/call_binding_check.py#L54) verifies the
   two source captures and the earlier claim, then locates each call
   and target in a fresh parse. It constructs a local signature and
   binds integer indices. No target function, argument expression,
   iterator or descriptor runs. It compares the complete reconstructed
   evidence, including both commit IDs, with the proposal.
3. For valid, fully evaluated operands, duplicate keys during mapping
   assembly precede parameter binding. The checker tries keyword prefixes
   with the positional slots filled up to capacity, then checks excess
   positional and missing required inputs. This reproduces the relevant
   [CPython 3.12 order](https://github.com/python/cpython/blob/v3.12.0/Python/ceval.c#L1263-L1374).
   An apparent bad keyword cannot rule out an edit reached while
   [evaluating another argument](https://docs.python.org/3.12/reference/expressions.html#calls).
4. A guard requires successful binding and a known string outside its
   allowed tuple. For registration and its optional context manager,
   the [provider check](../scripts/call_binding_check.py#L156) requires
   the actual default expression, an earlier relative import, no prior
   class member hiding it, and the same storage initializer as the
   authenticated path. This deliberately withholds uncertain providers
   even when a particular branch might never invoke them.

The original [package](PACKAGE_SAFETY.md), [private-name](PRIVATE_NAMES.md)
and [field](FIELD_OWNERSHIP.md) checks still apply. The checker depends
on the parent for graph closure, setup, possible routes and the accepted
call grammar. It independently verifies the argument evidence for the
selected calls. It cannot originate a recommendation or exclusion.

## Regression controls and historical evidence

The [original probe matrix](PACKAGE_SAFETY.md#probe-matrix) records
the Atlas collision and all six Horizon probes, including the starred
literal discrepancy. Their inherited outcomes are unchanged. The
following controls exercise the additional checks.

| Control | Earlier behavior | Candidate decision and remaining limit |
| --- | --- | --- |
| [Direct keyword](../tests/test_call_binding.py#L332) and [inline expansion](../tests/test_call_binding.py#L13) | A direct string already blocks the path. The expanded form passes. | Neither form supports an addition. Dynamic mappings remain unsupported. |
| [Changed default, shadowing and renaming](../tests/test_call_binding.py#L129) | A string default on just one side, or an earlier method named `Scope`, can pass. | Withhold either case. An empty mapping preserves the real default. A class, method and local rename preserves the decision. |
| [Competing errors](../tests/test_call_binding.py#L60) and [first rejection](../tests/test_call_binding.py#L168) | The older verifier needs only a binding error. | Reconstruct the first conflict and its location. Dynamic inputs, ambiguous expansions and open signatures cannot prove rejection. |
| [Argument calls](../tests/test_call_binding.py#L207) | The parent retains a test containing `wrong=0, mode=edited()`. | Retain the original path. The enclosing call gives no evidence that evaluation of `edited()` was skipped. |
| [Missing or altered evidence](../tests/test_call_binding.py#L222) | The verified parent has already excluded the dispatcher test or added the wrapper test. | Restore an unproved exclusion between its original neighbors with its original category. Withhold an unproved addition. A success flag cannot rescue altered evidence. |

The [replay](../scripts/evaluate_call_binding.py#L138) enumerates surviving
Horizon dispatch exclusions and registration-based callable additions
across the authenticated Meridian report. It revalidates the two affected
input pairs from source. The six decisions cover seven calls per revision.

| Captured source | Bilateral evidence | Result |
| --- | --- | --- |
| [atlas_keys](../datasets/atlas-v1/screen/atlas_keys.json) · `tests/test_convert_keys.py:66` | `parse_keys(data, types='snake')` at `animal_case/convert.py:47` rejects keyword `type` at columns 54–66. | Keep the resolved-path exclusion. |
| [atlas_keys](../datasets/horizon-v1/WITHDRAWALS.md#animal-case--two-resolved-paths) · `tests/test_convert_keys.py:80` | The string `'invalid'` binds to `types`. The guard at lines 55–56 raises before the edited expressions at 25 and 44. | Keep the second exclusion. Neither result predicts whether a test passes. |
| [atlas_inject](../datasets/atlas-v1/screen/atlas_inject.json) · `tests/test_injector.py:10,23,37,73,80` | Four calls to `provide` and the context test's additional call to `override` use the defaults at `diana/injector.py:20–21,53`. They resolve to the import at line 5. | Keep all four wrapper recommendations. |

The supported slice allows at most 32 parameters, 32 argument expressions
and 32 supplied inputs per call. Earlier limits can be tighter. The
binding tests cover keyword-only slots and simple literal expansions.
The dispatcher grammar still excludes unpacking. Positional-only and
variadic signatures, arbitrary forwarding and effectful argument
evaluation remain outside this check.

**Roadmap 85 remains open.** The [validation record](VALIDATION.md#call-binding-and-first-rejection)
separates these checks from the Case owner and Constructor flow results.
Indirect source inspection, broader runner evidence on both revisions,
layout eligibility, other exclusion families and the full resource gates
still need review. The [Horizon veto](../datasets/horizon-v1/REVIEW.md)
and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
stand. This experiment changes no production selection, scores, reports
or dashboard behavior.
