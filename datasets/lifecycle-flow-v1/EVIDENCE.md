# From source to a reviewable decision

## What is stable

The public analyzer, server and report models are unchanged. The successor
runs in a Python process started from the repository root. It holds
revision-local syntax, a request-local binding table and per-test expansion
state. It produces orders and evidence. Only the measurement code sees
judgments. No label, case ID, repository name, expected success or score
threshold chooses an inference rule.

1. [Load and authenticate](../../scripts/lifecycle_inputs.py) the complete
   supported source pair and any supporting data. Check the previous report's
   inputs, exact order, witnesses, edges and digest. Preserve its ledger. Recheck eager headers before honoring typed exclusions.
2. [Index](../../scripts/lifecycle_ir.py) the two revisions independently.
   A local or package alias must identify an ordinary source definition
   and must have existed at the use site. An unresolved binding can stop
   a proof. It can never exclude a recommendation on its own.
3. Resolve [provider visibility](../../scripts/lifecycle_fixtures.py)
   and [execution](../../scripts/lifecycle_flow.py) separately. Every
   transaction starts with fresh object identities. Follow the bounded
   grammar in [the contract](CONTRACTS.md). The [decision overlay](../../scripts/lifecycle_engine.py)
   only considers unchanged tests missing from the parent or selected by
   a conservative fallback, with explicit predecessor vetoes.
4. Require bilateral, source-located proof. A graph edge is a projection
   of a certificate, so it has to agree with the full step log and with a
   new inference from the request. Graph validation alone cannot establish
   that a framework option, closure or branch was taken. A removal also
   requires original bilateral fallback evidence and a closed bypass.
5. [Score](../../scripts/lifecycle_metrics.py) the full order. Apply the
   population first, then the budget. [Store](../../scripts/lifecycle_receipt.py)
   only the development differences from the semantic study. Require exact
   lossless round trips. The new panel stores full observations. An
   older engine with missing evidence keeps its rank and an explicit gap.
6. [Export](../../scripts/export_lifecycle_comparison.py) a bounded, read-only
   projection. The [TypeScript reader](../../web/src/lifecycle-comparison.ts)
   rechecks identities, transitions, driver conditions and membership.
   It does not accept the file itself as independent proof of provenance.

## Counterexamples that changed the implementation

| Failed assumption | Correction and regression |
| --- | --- |
| A fixture body and its returned value have the same effects | Require explicit invocation, preserve distinct captured arguments, reject overwritten cells, empty generators and generator tests. [Fixture tests](../../tests/test_lifecycle_flow.py) |
| Any successful lookup means the test body runs | Check skipped or custom runners, autouse setup, eager module and class statements, async invocation, unavailable imports and predecessor exceptions. [Independent controls](../../tests/test_lifecycle_safety.py) |
| Caching an ancestor makes its lookup free | Include the height of a cached lineage in the remaining depth check. An overlong chain declines with both insertion orders. [Budget controls](../../tests/test_lifecycle_flow.py) |
| An attribute or import alias is stable under local shadowing | Reject competing setup names, local imports that can leak singletons, generator matchers and invalid context managers. [Isolation controls](../../tests/test_lifecycle_identity_review.py) |
| Any generic annotation validates descriptor selection | Reject shadowed typing constructs, invalid forward references and ambiguous declarations at inference. Bind the allocator to the actual field. [Field controls](../../tests/test_lifecycle_fields_review.py) |
| A terminal module proves a bypass | Check all uses, imports, registration, setup and alternative paths. An extra call or one-sided dependency vetoes removal. [Membership controls](../../tests/test_lifecycle_membership.py) |
| Plugin registration suffices | Check actual arguments, a supported enabled parameter row, exact controller selection and an independently pinned framework contract. [Driver controls](../../tests/test_lifecycle_driver.py) |
| A changed score means different evidence | Preserve a previous operation category if only fan-in changed. Reject a substituted precise path or a witness with no decision. [Receipt controls](../../tests/test_lifecycle_receipt.py) |
| Two graph edges on different sides imply a complete path | Compute alternative closures on the base and head separately. Retain mixed historical evidence as mixed. [Inventory test](../../tests/test_lifecycle_inventory.py) |
| Control projections are independent repositories | Keep them in the case totals and remove synthetic or derived observations from project macro and project omission calculations. [Audit](../../scripts/audit_lifecycle_flow.py) |

## What to inspect first

- In `sem_merchant`, the fixture in `tests/test_robokassa.py` 8–16 supplies
  `HashAlgorithm.md5`. The override in `client.py` 87–101 delegates
  explicitly through `super().__init__`. Setup constructs the state
  checker. The proof ends
  at the namespace assignment, even when later work is asynchronous.
- In `sem_head`, the setup-stored function receives actual list elements.
  The later occurrence requires an accepted preceding pair. The four
  unchanged callers reach the edited position comparison. That observation
  alone says nothing about whether the comparison result changes.
- In `sem_keys`, a failed integer conversion enters the handler before the
  attribute operation. The `key` attribute exists. This establishes entry
  into the protected lookup, without proving the added `AttributeError`
  handler ran. The inherited helper and its earlier assertions have
  to agree with the known input. In `sem_cron` a bad minute cannot prevent
  the earlier user guard. See [the file grammar](CRON.md).
- [The controller](driver/README.md) has its own assumptions and separate
  order. There is no proof of worker delivery or session completion.
- [Membership](MEMBERSHIP.md) separates equality, hashing, length, direct
  append and early rejection. [Field resolution](FIELDS.md) checks the
  allocating receiver. [Remaining blockers](DECISIONS.md) describe the
  unresolved setup, parser, terminal, logging and registration paths.

A visible trace is intentionally short. Inspect the complete ledger and
the original dependency path when a row appears surprising. A source line
can explain why analysis stopped without proving either reach or bypass.

## Restored fallbacks

The [Scrape.do capture](../http-dispatch-v1/screen/group-b/scrapedo_hooks.json)
contains a typed declaration in `src/scrape_do/client.py` on the head.
Line 61 assigns `SyncSessionValidator: TypeAlias = Callable[[ScrapeDoResponse], bool]`.
The parameter on line 749 uses `Optional[SyncSessionValidator]`. The
[stricter check](../../scripts/lifecycle_headers.py) admits earlier
unambiguous imported names and class declarations in this position.
It cannot establish this assigned alias. Its internal “Late type binding”
diagnostic describes that narrow grammar. The assignment actually precedes
the use. There is no evidence of a runtime error.

The base check passed. The head check failed. This cancels the parent
isolation exclusions before any lifecycle rule can run. The parent
observations stay unchanged. Every projection therefore restores the
42 original conservative receiver paths. All 42 are draft unaffected.
They cancel part of the gross gain from 61 other exclusions. The
[ledger](CHANGES.md#restored-conservative-picks-42) includes their original
receiver ranks and new ranks. For example, run

```sh
make explain-lifecycle-flow CASE=scrapedo_hooks CANDIDATE=source \
  TEST=tests/unit/models/test_browser_actions.py::TestBrowserActionSerialization.test_serialize_play_with_browser
```

Two frozen fields need context. `decision.restored` tests inherited
pre-semantic vetoes, so it does not count reversals of the parent study's
own isolation suppressions. The frozen evidence-category totals also
show these 42 as unavailable on 28 auxiliary arms, including source-only.
Those arms look up retained evidence on a parent that withheld it. The
combined projection correctly records all 42 as conservative. The
[review projection](../../scripts/compare_lifecycle_flow.py) shows the
successor path only after checking its receiver identity, bilateral
status, original withheld witness and edge-by-edge correspondence.
No order, selection, classification or pinned aggregate was revised.
This distinction matters when inspecting ablations or counting
explanation changes. Treat the additional noise as a regression.
