# Which revisions support this recommendation?

A test can have the same source in two commits with different runner
inputs. Even if the whole tree is identical, a decision recorded for one
commit cannot stand in for a review of the other. This
[roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon) experiment
checks which revisions back a decision to add or exclude a test.

## Try it locally

Run the [six examples](../scripts/evaluate_runner_evidence.py#L69)
from the project root. They construct small, inert snapshots and Git
records in memory. They need no saved reports, credentials or network.

```sh
.venv/bin/python -m scripts.evaluate_runner_evidence --examples
```

Compare `cut` with `changed-head`. In both, a test looks at the
[unchanged caller's source](SOURCE_OBSERVATION.md#try-the-three-observations).
The second example changes only the head commit message and recomputes
the object ID. Both captures have valid trees. Only one matches the
original decision. The restored test keeps its conservative import
evidence. Its runtime outcome is unknown.

| Example | Earlier decision and evidence | Runner check |
| --- | --- | --- |
| `cut` | The caller read leaves `tests/test_work.py::test_case` excluded. Both commits match. | Keep the exclusion. |
| `changed-head` | The [observation pass accepts a fresh record](../tests/test_runner_evidence.py#L39) for the same files. | Restore the test. The recorded head identity differs. |
| `late-parent` | The [earlier checks](../tests/test_runner_evidence.py#L178) find a parent anywhere in the headers. The authored commit places it after the committer. | Restore the test even with matching recorded digests. The supported parent sequence must immediately follow the tree. |
| `fixture` | A fixture supplies the receiver of a decorator in `test_storage.py::test_case`. Both revisions support the original addition. | Keep the addition. |
| `null-fixture` | [Horizon, Prism and Meridian](../tests/test_runner_evidence.py#L17) keep that callable addition with two null revision records. | Withhold the addition. No evidence establishes the runner inputs. |
| `original-null` | The [Horizon source reader](../scripts/review_horizon.py#L176) loses its conservative recommendation with an envelope containing two null records. | Restore the original test directly at the Horizon boundary. The later Prism veto still stands. |

The [original probe matrix](PACKAGE_SAFETY.md#probe-matrix) covers the
Atlas collision and all six Horizon probes. This study addresses the
[missing runner records](../datasets/horizon-v1/REVIEW.md#additional-limits)
and extends the check to surviving additions. The
[earlier gate](../scripts/prism_engine.py#L24) required a capture for
withdrawals and driver claims but did not require one for every inherited
callable. The checks here establish an evidence requirement. None of
these examples establishes a new runtime failure or accuracy gain.

## How verification works

1. The [adapter](../scripts/evaluate_runner_evidence.py#L103) reads
   the authenticated report and compares the Safe runner and Meridian
   combined orders. Each membership change needs one originating
   decision. Its [saved identities](../scripts/horizon_engine.py#L220)
   cover the side, complete Python map, supplemental map and revision
   record. These expected identities come from the verified parent,
   outside the evidence producer.
2. The [producer](../scripts/runner_evidence.py#L14) uses the earlier
   [runner inventory](../scripts/prism_effects.py#L15) and reads the
   raw commit from the beginning. It records half-open byte ranges for
   the tree, ordered parents, author, committer, optional signature
   header and message. Each file record identifies its path, role,
   Git blob and byte length. A separate link binds each test ID and
   its exact original claim to both revisions.
3. The [checker](../scripts/runner_evidence_check.py#L66) uses the
   separate [runner consumer](../scripts/prism_guard.py#L214).
   Both rely on the project's [recursive Git tree validation](../src/codeimpact/real_evaluate.py#L164).
   The checker reconstructs the expected header prefix and message
   suffix, checks the intervening metadata, and recovers each named
   input from its bytes. It checks the first head parent against the
   base commit and compares both captures with the original identities.
   It never calls the producer or consumes a success flag.
4. The [order check](../scripts/runner_evidence_check.py#L118) derives
   its obligations from the verified orders. A bad shared capture
   invalidates every change relying on it. A missing individual link
   [affects only its own decision](../tests/test_runner_evidence.py#L383).
   An unsupported addition disappears. An unsupported exclusion regains
   its original evidence category and position relative to other survivors.
   The check cannot create an addition, make a new exclusion or reverse
   an earlier veto.

## Scope and limits

The [existing runner contract](../datasets/prism-v1/CONTRACTS.md#observations-and-withdrawal)
covers both raw commits, tree entries, license and supported Python
files. The extra inventory includes every supplied supplemental file
and requires `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `setup.cfg`
and `tox.ini` wherever present. A captured empty configuration has a
[verifiable blob](../tests/test_runner_evidence.py#L253). Missing data
cannot substitute for that blob. The evidence distinguishes
`conftest.py` from other Python files. Entries named `pytest.toml` or
`.pytest.toml` fall outside this contract and stop the check.

The supported format permits up to 16 distinct ordered parents and
131,072 base64 characters per raw commit. Each side allows 16 extra
files of at most 32,768 bytes each and 131,072 bytes in total. Tree
entry order inside a sealed receipt remains part of the recorded
identity. Python and supplemental map insertion order is irrelevant.

Signature contents are opaque. Object consistency cannot authenticate a
publisher. Verifying a captured configuration does not establish which
plugins were installed, which command a person ran or whether collection
succeeded. Earlier source and runner assumptions still apply. This
study covers membership changes after Safe runner. It does not reprove
every decision already present in that baseline.

See [validation and compatibility](VALIDATION.md#runner-evidence-and-revision-verification)
for the historical cases and separate checks through Fixture runner.
**Roadmap 85 remains open.** Layout eligibility, broader coverage of
earlier decisions, and full integrity and resource gates still need
review. The [Horizon rejection](../datasets/horizon-v1/REVIEW.md)
and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
stand. Production ranking, reports, CI advice and dashboard behavior
are unchanged.
