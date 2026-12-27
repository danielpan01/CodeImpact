# Atlas v1 supplemental safety review

**Keep the exclusion rule offline.** A post-freeze authored example reaches
the edit in both snapshots. The predecessor correctly recommends its test.
Atlas removes it and accepts the certificate, even after the second graph
traversal. This blocks promotion independently of the frozen metrics and
timing checks. The original decisions, code, labels and measurements stand.

This is a source-based engineering review by a separate Codex workstream.
Independent human adjudication remains pending. All examples are read as data.
No example package was imported and no target test was run.

## Reproduce

From the repository root, after the pinned Atlas evaluation has materialized
the report, run

```sh
.venv/bin/python -m pytest --no-cov tests/test_atlas_review.py
.venv/bin/python -m scripts.review_atlas
.venv/bin/python -m scripts.review_atlas --require-safe
```

The last command intentionally exits 1 on the supplemental release veto.
The [review script](../../scripts/review_atlas.py) authenticates the report
through the existing evaluator. It compares each recorded exclusion with
both snapshots, checking the request digest before accepting the join.
It also runs the authored pair through the real Safe Runner and Atlas engines
and their validators. The [eight review tests](../../tests/test_atlas_review.py)
cover the accepted defect, aliases, either revision, missing or wildcard
imports, detached inputs and an authenticated historical control. These tests
check that the review detects the defect. Passing them cannot clear Atlas v1.

## How the exclusion fails

The following facts hold independently on both sides of the authored pair.

1. `market/__init__.py:1` wildcard-imports `market.compute`. That sibling
   defines a function named `apps` at lines 1–2. The package initially binds
   `apps` to that function.
2. Line 2 wildcard-imports `market.apps`. Loading this child module also
   binds it as the parent package's `apps` attribute. Its wildcard export
   supplies `submit`, leaving the new module binding in place.
3. `tests/test_volume.py:2` imports `apps as count`. In
   `Parcel.test_many`, line 5 stores that module in `entry` via
   `[count][0]`. Line 6 calls `entry.submit(1)(2)`.
4. `market/apps.py:1–4` constructs and returns `label`. The second call
   enters its body at line 3. The return expression changes from 11 to 18.
   This is an explicit source path into the changed expression. The example
   asserts no measured runtime behavior.

Safe Runner's score-34 conservative path is
`tests/test_volume.py::Parcel.test_many` →
`tests/test_volume.py::<module>` → `market/apps.py::<module>`
on both sides. Atlas instead cites `market/compute.py::apps` in both
certificates. Its combined order is empty.

* [The export builder](../../scripts/atlas_isolation.py#L177) gathers
  wildcard declarations and misses the implicit package write.
  [Test imports](../../scripts/atlas_isolation.py#L298) therefore appear
  to come from the unchanged sibling.
* [Graph closure](../../scripts/atlas_engine.py#L74) reaches the module
  alone. The local value flow through the list is missing from that graph.
  Traversing the same graph again cannot detect that absent edge.
* [The structural verifier](../../scripts/atlas_verifier.py#L177)
  checks the nested owner, operation site and explicit imports. The imported
  name `apps` differs from `submit`, so this check succeeds. Cold inference
  repeats the same incorrect binding assumption.

## Exposure of the recorded exclusions

All nine development withdrawals occur in one
[pinned capture](../lifecycle-flow-v1/screen/life_hashing.json),
`life_hashing` from `rayanht/paprika`. The prospective panel has no Atlas
exclusions. The authenticated request digest for this development case is
`18c343b348dbe771c6232c4e0fc0664b285268609265dc418b7afdf3aef37e67`.

| Revision | Commit | Edited expression in `paprika/oo.py::equals_and_hashcode.__hash__` |
| --- | --- | --- |
| Base | `ec8265a7bc70c6bb42aec023dff378d5db654962` | Line 86 |
| Head | `643b91df39d6d766d049378a197f68f3fc81912e` | Lines 86–87 |

Both package initializers import `benchmark`, `oo`, `utility` and
`error_handling` in that order at lines 1–4. These are also the complete
flat child module names. None equals a package name imported by the two
test files. The audit compares the original imported names before aliasing
against all child names, conservatively ignoring import order.

| Test module and class | Imported package names on both sides | Base / head collisions |
| --- | --- | --- |
| `tests/test_error_handling.py::ErrorHandlingTestCases` | Line 3 imports `catch`, `silent_catch` from the package. Their definitions are in `paprika/error_handling.py` at lines 9 and 5. | 0 / 0 |
| `tests/test_utility.py::UtilityTestCases` | Line 4 imports `sleep_after`, `sleep_before`, `repeat` from the package. Their definitions are in `paprika/utility.py` at lines 29, 42 and 16. | 0 / 0 |

The affected review inventory consists of those two class prefixes and
the following method names.

| ErrorHandlingTestCases | UtilityTestCases |
| --- | --- |
| `test_catch_catches` | `test_repeat` |
| `test_catch_catches_multiple` | `test_sleep_after` |
| `test_catch_doesnt_catch_unspecified` | `test_sleep_before` |
| `test_catch_uses_handler` | |
| `test_silent_catch_catches` | |
| `test_silent_catch_catches_multiple` | |

**Zero of nine** encounter this specific collision on either side.
This observation addresses one defect only. In particular, the certificate
stores a single representative function per provider path even when a
module imports several names. The supplemental check reads all original
import names directly from each test module.

## Requirements for a successor

1. Veto an exclusion if a requested package name overlaps any child module
   on either side. A more selective implementation would need to prove
   effective binding order including implicit child writes, prior loads,
   import cycles, aliases and subsequent assignments.
2. Record each requested symbol, its provider and the relevant package
   binding events. Independently reconstruct those identities from source,
   stopping on any ambiguous or unsupported state. Keep the graph veto.
3. Include this example and independently named variants with reordered
   imports, multiple names from one sibling and a collision in only one
   revision. The successor must retain the affected recommendation before
   re-evaluation under a separate freeze and fresh release review.
