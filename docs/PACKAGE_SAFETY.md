# When an import replaces a constructor

**Offline safety study for [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon).**
An import in a class body can change what another file receives from a
package. Both Meridian passes accepted a call through a class that had
already been replaced by a module. The candidate withholds that new
recommendation. Moving the import into an uncalled method preserves the
class and the recommendation. Neither case changes production selection.

## Try the pair

From the project root with the development environment installed, run

```sh
.venv/bin/python -m scripts.evaluate_package_safety --examples
```

This uses two authored source pairs and synthetic revision records. It
requires no historical report. The program reads Python as data and
compares the verified Meridian order with the candidate order. The
`writes` field shows only the head revision's writes to `Shelf`. Step
numbers refer to the full import timeline, starting at zero.

| Step | Source | What changes in the eager case |
| --- | --- | --- |
| 6 | `shop/__init__.py:1` | The package exports `shop/store.py::Shelf`. |
| 11 | `shop/hooks/__init__.py:2` | Loading `shop.aux` requests `shop.hooks.leaf`. Its parent initializer defines `Loader`. The class body imports `shop.Shelf`, which publishes the child module on `shop` and replaces the class. |
| 21 | `conftest.py:2` | The fixture file imports `shop/Shelf.py::<module>`. Its `Shelf()` on line 4 no longer supports the claimed constructor path. |

In the deferred control, step 17 gives the consumer the original class.
The fixture and decorator can still support the path to the edited
wrapper. Withholding an unsupported path leaves dependency **unknown**.
It does not establish that the test is unaffected.

## What changed

The [forward pass](../scripts/package_safety.py) extends the frozen
timeline with whole import requests and ordinary class suites. Explicit
aliases belong to the local scope. Successful child loads publish on the
parent package, including while another file is waiting for its import.
The first alias of a from-list reads the provider after all requested
children have loaded. Each write identifies the revision, step, target
scope, source file, span, old value and new value.

The [independent pass](../scripts/package_safety_check.py#L25) rebuilds
the file index, import sequence and namespaces from the two snapshots.
It compares full event lists, locates the allocation and checks the final
binding against the source declaration. It independently checks raw
commit, tree, source and configuration records on both sides. Those
checks establish internal consistency, with no claim of signed provenance.

The [projection](../scripts/package_safety_check.py#L267) takes an already
verified parent order. A syntax scan on each side checks for imports
anywhere under a class, including uncalled methods. Where none exist,
the existing independent receiver check suffices for this particular
obligation. Otherwise the additional replay admits only a top-level
consumer, ordinary packages, direct imports, plain classes, simple
declarations and constant module stores. It treats the existing
`pytest.fixture` form as a framework assumption. It skips function
bodies during initialization. Conditional imports, partial modules,
unknown providers, wildcard requests in this replay, ambiguous paths
and exceeded limits all veto the claim. The new replay allows at most
32 files, 150,000 source characters, 30,000 syntax nodes and 1,024
events. The producer also inherits Prism's smaller write budget.

Flat-package withdrawals retain Horizon's separate closed wildcard
grammar and independently enumerated providers. An unsupported withdrawal
restores the prior evidence category and relative place among surviving
tests. An unsupported addition disappears. Neither action creates a new
evidence edge. This check covers explicit imports in class suites. Dynamic
imports, arbitrary initialization effects, custom loaders, collection
order across entry points and other runtime changes remain outside its
proof.

## Probe matrix

The historical results remain reproducible. [Meridian's check](../scripts/check_meridian.py#L70)
exercises the original seven controls in both input orders. The candidate
inherits these decisions. The last two rows exercise the additional check
directly. Authored controls never enter accuracy totals.

| Source and missing fact | Historical result | Candidate behavior | Residual risk |
| --- | --- | --- | --- |
| [Atlas child collision](../scripts/review_atlas.py#L19) · `market/__init__.py:2` publishes `apps` before `test_volume.py:2` binds `count`. | Atlas removes `Parcel.test_many` despite the call to `entry.submit(1)(2)`. | Retain the fallback. [Direct replay](../tests/test_package_safety.py#L202) also restores it between two survivors. | Nine earlier isolation cuts rely on the flat-package grammar. |
| [Private name](../scripts/review_horizon.py#L84) · `test_book.py:5–7` assigns the same key via `__role` and `_T__role`. | Horizon removes the resolved call using the first value. | Retain the resolved recommendation. | General name mangling, field owners and argument evaluation remain open. Two guard cuts relied on argument identity. |
| [Source reader](../scripts/review_horizon.py#L176) · `src/books/io.py:5` reads the file containing the edited text. | Horizon removes a fallback after checking annotation access alone. | Retain the fallback. | Fourteen earlier annotation cuts depend on observation limits. Indirect readers need separate evidence. |
| [Transitive child](../scripts/review_horizon.py#L201) · `shop/aux.py:1` causes a parent write. | Horizon adds a fixture call through a stale class. | Withhold the addition. | Runner and initializer effects can change which module loads first. |
| [From-list](../scripts/review_horizon.py#L228) · `test_sale.py:1` requests `calculate as cost, handler`. | Horizon saves the function before the handler imports the child. This was a loader discrepancy with no demonstrated withdrawal. | Bind `cost` to `shop/calculate.py::<module>`. | Wider wildcard and dynamic export behavior remains unsupported. |
| [Starred literal](../scripts/review_horizon.py#L244) · the checker must expand `check(*['track'])` consistently. | Horizon proposes a lookup, then rejects its own proof. | Keep the independently checked literal call. | This was a verifier failure. Arbitrary expansions and first rejected arguments remain open. |
| [Null receipts](../scripts/review_horizon.py#L39) · both runner records are absent inside a populated envelope. | The inner Horizon check allows a removal. | Retain the prior test. | Both sides must remain authenticated for every applicable claim. This test provides no general runner model. |
| [Nested initializer](../scripts/evaluate_package_safety.py#L56) · an eager class suite runs before the consumer binds `Shelf`. | Both Meridian passes accept `test_storage.py::test_case` in both examples. | [Withhold the eager addition and keep the deferred one](../tests/test_package_safety.py#L53), including renamed variants. | One authored family gives no estimate of prevalence. |
| [Class inside a later from-list member](../tests/test_package_safety.py#L77) · the handler's class imports `shop.calculate`. | The previous class-blind loader can retain the function. | The eager alias receives the module. The deferred alias receives the function. | This isolates binding order, without claiming a new end-to-end exclusion. |

## Historical boundary and decision

The [comparison](../scripts/evaluate_package_safety.py#L125) authenticates
the frozen Meridian report, locates every surviving combined callable
addition and Atlas isolation withdrawal, and revalidates the three
affected input pairs against Meridian before checking the candidate.
It rechecks six `atlas_inject` and five `atlas_processor` additions and
nine `life_hashing` withdrawals. All 20 retain their prior decisions.
The other 557 supported orders are carried through from the checked
report. All 2,849 combined entries across 560 cases retain their order.
The duplicate module identity in `horizon_082` remains unscorable.

The [16 Horizon withdrawals](../datasets/horizon-v1/WITHDRAWALS.md)
belong to other proof obligations. This study does not recertify them.
It also leaves the [TestCase work](../datasets/case-owner-v1/README.md)
and constructor analysis separate. The [validation record](VALIDATION.md#package-import-safety)
gives commands and measured costs.

**Keep roadmap 85 open.** Remaining questions include private names,
field owners, first rejected arguments, source inspection, bilateral
runner receipts and layout eligibility. The historical
[Atlas](../datasets/atlas-v1/REVIEW.md) and
[Horizon](../datasets/horizon-v1/REVIEW.md) vetoes stand. Meridian's
[python-aioretry median](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
exceeded its 25% limit at +26.232%. No full cold resource trial,
independent human adjudication or new prospective transfer panel was
performed here. No release, accuracy improvement or integration into
the shipped analyzer is claimed.
