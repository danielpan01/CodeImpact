# Case owner v1 · milestone 91

**Offline safety correction.** Both [Meridian counterexamples](../meridian-v1/REVIEW.md)
lose their unsupported script recommendation. All four measured script
recommendations survive. Historical selections and ranks are identical.
This study establishes no measured accuracy gain.

[Receipt](receipt.json) · [Producer](../../scripts/case_owner.py) · [Checker](../../scripts/case_owner_check.py) · [Tests](../../tests/test_case_owner.py) · [Replay](../../scripts/evaluate_case_owner.py)

## Why a declared method can disappear

Meridian examined descriptors and instance fields but missed the time
between finishing the class body and constructing a test instance.
A base class can write attributes onto the newly created class. Both
frozen passes accepted the same invalid launch even though the static
method no longer occupied its name.

In the [authored probe](../../scripts/review_meridian.py) the test is
`checks/test_lamp.py::Lantern.test_lamp`. Line 14 tries to call a static
helper declared at lines 17–19. The intended script reaches
`shop/desk.py::console` at line 8 under `python-script-v1`.
The following results apply independently in base and head.

| Helper spelling | Winning binding at the call | Meridian combined | Case owner v1 |
| --- | --- | --- | --- |
| `light` | Static method on `Lantern` | Selected | Retained |
| `_classSetupFailed` | Class write of `False` at line 390 | Selected | Withdrawn |
| `_class_cleanups` | Class write of an empty list at line 391 | Selected | Withdrawn |

These are three authored variations of one stable test ID, outside all
accuracy denominators. Source-only Meridian already omitted the test.
The unchanged [CPython 3.12.0 capture](../safe-runner-v1/unittest/case.py.txt#L388-L424)
and its [license](../safe-runner-v1/unittest/LICENSE-cpython) supply the
framework facts. The capture is checked against the SHA-256 in the receipt
and parsed as data. No host or target implementation is imported to
establish the behavior.

## Decision and independent evidence

1. Start with the authenticated Meridian combined order. Only surviving
   Prism `script` additions are eligible. The frozen parent already
   establishes runner provenance, the first launch, argument vector,
   changed operation and absence of an earlier selection.
2. In each revision bind the class to the earlier base declaration or
   explicit unittest import. Apply class statements in order. After each
   body, apply the nearest **parent** creation hook to the new class.
   A class's own hook first applies when a subclass is created.
3. For a fresh instance, check initialization and the prefix of
   `TestCase.run` through setup, stopping before `_callTestMethod`.
   The selected function, static method and class method descriptors
   permit instance shadowing. A read of the command vector on the class
   skips instance stores. The diagnostic lookup describes ownership at
   body entry under successful setup. It does not establish delivery.
4. Require the exact test, helper and vector declarations in both
   revisions. Check private-name rewriting on attribute and local
   lookups. A class reference can change spelling inside its own static
   method. Two distinct local spellings can also occupy one slot.
   An unknown owner or any conflicting write declines just the conditional
   addition. A direct edit, independent resolved call or conservative
   selection continues to use its original evidence.
5. The checker replays the earlier process certificate from the changed
   operation. It resolves the base from the original import nodes, searches
   instance writes backwards, then searches the class hierarchy from the
   receiver outwards. It inspects assignment targets independently of the
   producer's store scan. It reconstructs every phase and compares the
   complete receipt, including revision identities, sites, prior claim
   digest, order and evidence categories. Missing or altered certificates
   fail verification.

The [syntax contract](../../scripts/case_owner_contract.py) admits one
local inheritance chain of up to six classes and plain descriptors.
The diagnostic accepts simple one-argument hooks with direct literal
writes. Conditional initialization, unknown decorators, custom attribute
access, multiple inheritance, unsupported framework overrides, local
unittest shadows and unresolved effects stop precision. The check also
rejects setup that replaces a runner method. Limits per revision are
32 files, 150,000 source characters, 10,000 AST nodes in the selected
module, 128 module bindings and 128 statements per class. The launcher's
nonliteral vector and annotations require the inherited process proof.
There is no general execution model for imports, class mutation, other
runners, arbitrary test prefixes or method-body edits.

## Historical replay

The replay authenticates Meridian's sealed report and reopens source
and runner receipts for every applicable script. All other rows pass
through with order and categories verified against that report.

| Existing group | Pairs | Retained whole head | Of those, unchanged | Added | Withdrawn |
| --- | ---: | ---: | ---: | ---: | ---: |
| Meridian development | 536 | 2,755 | 2,527 | 0 | 0 |
| Previously observed Meridian panel | 24 | 94 | 77 | 0 | 0 |
| Total | 560 | 2,849 | 2,604 | 0 | 0 |

Counts refer to case and test pairs. The duplicate module layout in
`horizon_082` and its 12 labels remain separate. All 561 observations
are development material. There was no new sampling or relabeling.
Draft judgments still await human review.

The four additions come from [mityax/rustimport, horizon_034](../horizon-v1/screen/horizon_034.json),
from `2066158a9678554b9f08e4f3fed96028d69a88b2` to
`d7bb8430b9c165605618691a9e14c23885ad3d4c`. All are draft affected.

| Stable test ID in original rank order | Call line in both revisions | First arguments |
| --- | ---: | --- |
| `tests/test_cli.py::CLITestCase.test_build_all` | 93 | `new singlefile_a.rs` |
| `tests/test_cli.py::CLITestCase.test_crate` | 42 | `new crate_a` |
| `tests/test_cli.py::CLITestCase.test_debug_and_release_builds` | 123 | `new singlefile.rs` |
| `tests/test_cli.py::CLITestCase.test_singlefile` | 25 | `new singlefile.rs` |

On both sides `self.__run` resolves to `_CLITestCase__run` at lines
144–149. The static helper reads `CLITestCase.POPEN_BASE` from line 18
at the launch on lines 145–148. Under the inherited temporary directory
and interpreter assumptions, the guard at line 197 of
`rustimport/__main__.py` enters `_run_from_commandline`. It registers
the changed help at lines 98–101 **before** argument parsing, even for
`new`. No file, subprocess, upstream test or framework code was run
to establish these paths.

## Reproduce locally

From the project root with the CodeImpact development environment installed,
run the following commands. The existing Make dependencies reconstruct
the historical report offline if necessary.

```sh
make review-meridian
make evaluate-case-owner
make verify-case-owner
```

The first command reproduces Meridian's original veto. The second writes
`reports/case-owner-v1.json` after validating the [receipt](receipt.json).
The last runs the focused tests and checks both insertion orders under
hash seeds 11 and 73 in four independent processes. To inspect a retained
and a withdrawn lookup in the resulting local report, run

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

report = json.loads(Path("reports/case-owner-v1.json").read_bytes())
for row in (report["cases"]["horizon_034"], report["authored"]["_class_cleanups"]):
    for sid, check in row["checks"].items():
        print(sid, "retained" if check["retained"] else "withdrawn")
        for side in ("base", "head"):
            helper = check[side]["helper"]
            print(side, helper["key"], helper["writer"], helper["site"])
PY
```

The original safety decision, missing prospective gain and timing veto
remain in force. This separate correction does not enable production
selection. For milestone 92, measure admission of the [24 method-body
misses across five projects](../meridian-v1/FRESH_MISSES.md) before
attempting to trace callers. A surviving method alone establishes no
path to an edited operation.
