# Can the fixture reach the edit without trusting the external constructor?

Run the two views of the same [Prism capture](../datasets/prism-v1/screen/prism_157.json)
from the project root. Both read the archived sources as data. Neither
requires ROS, network access or a saved Meridian report.

```sh
.venv/bin/python -m scripts.evaluate_fixture_activation --trace
.venv/bin/python -m scripts.evaluate_external_activation --trace
```

The [first trace](FIXTURE_ACTIVATION.md) explains how `test_topic_relays`
could reach the changed `input_topic` expression. It assumes, among other
things, that an external base class preserves the instance's fields and
methods. The second trace asks how far the captured source supports that
explanation once we drop that assumption.

## Where the explanations diverge

The same lines appear in both revisions.

| File | Line | What a reviewer can check |
| --- | ---: | --- |
| `tests/test_static_analysis.py` | 174 | The test requests `topic_relays.launch.py`. |
| `tests/fixtures/topic_relays.launch.py` | 7 | The fixture asks for a fresh `LaunchBuilder`. |
| `clingwrap/launch_builder.py` | 3, 50 | The module imports `LaunchDescription` from `launch` and uses it as the base of `LaunchBuilder`. |
| `clingwrap/launch_builder.py` | 54–56 | The initializer assigns `self` to `self._action_list` and calls `super().__init__()` on that instance. |
| `tests/fixtures/topic_relays.launch.py` | 10 | The fixture needs `topic_relay` to resolve to the expected method on the returned instance. |

The capture lacks the implementation of `launch.LaunchDescription`.
Even if its initializer returns normally, it could have set an instance
attribute named `topic_relay` or changed the container state used by the
method. The capture cannot show whether either change occurred. Allocation and
attribute access could also depend on the base class. The diagnostic at
line 56 describes the source of the handoff, without claiming the program
reached that line.

The review therefore **withholds this route**. The other six requests
remain unproved. The earlier conditional explanation stays visible.
Neither finding establishes that a test fails, passes or can be skipped.
Verifying the base would require evidence about allocation, lookup and
initialization for the dependency version used in each revision. The later
calls and the context manager would still need their own checks.

## Try changing what the dependency receives

```sh
.venv/bin/python -m scripts.evaluate_external_activation --examples
.venv/bin/pytest --no-cov tests/test_external_activation.py
```

The [examples](../scripts/evaluate_external_activation.py) share a small
fixture that calls `Palette.send`. That method invokes a nested function
whose dictionary changes from `"ink": color` to `"ink": "cyan"`. Look at
`tests["test_palette.py::test_red"]` under each example.

| Example | Result | Reason |
| --- | --- | --- |
| `local` | `local` | The two project files explain construction and dispatch. |
| `import-only` | `conditional` | The import must succeed even though the function is unused. |
| `scalar` | `conditional` | The outside function receives an integer. |
| `direct`, `indirect` | `withheld` | The outside function receives the instance directly or through a chain of field reads. |
| `overwritten` | `conditional` | The field holds an integer by the time the outside function reads it. |
| `method-replaced` | `unproved` | The constructor assigns to the method name. |
| `external-base` | `withheld` | Construction depends on a base outside the capture. |

Each side lists its assumptions in `needs`. Every route assumes isolated
test entry (`collection`) and ordinary file loading (`loader`).
`dependency` names the root whose import and initialization must succeed
without disturbing project bindings. For supported outside calls,
`isolation` rules out callbacks and changes to unpassed project state.
Each `external` entry names a call that must return normally. A blocked
record describes only the prefix under review. It never grants an
assumption that permits preserving an exposed instance.

## What is independent

The [producer](../scripts/external_activation.py) follows assignments
forward. The [checker](../scripts/external_activation_check.py) resolves
each read backwards to the last preceding write, then repeats from
that write's position. For example, after `self.x = self`,
`self.y = self.x` and `self.x = 0`, a call with `self.y` still passes the
instance. A later write cannot undo an earlier handoff.

The passes use separate receiver and argument reconstructions. Neither
reads the previous activation verdict or its application-specific digest
allowlist. They share the [source restrictions](../scripts/external_activation_contract.py),
[fixture identity checks](FIXTURE_IDENTITY.md), syntax helpers and
[runner verification](RUNNER_EVIDENCE.md). Agreement verifies the recorded
source reasoning within those limits. It cannot verify installed software.

* Both revisions must have the same test source, fixture inventory and
  requests, with at most 32 requests and stable reviewed settings.
* A positive result requires an ordinary class without bases in a
  two-file package with an explicit export. The fixture constructs it
  and calls its first method, optionally returning the same instance.
  Unknown startup code, hooks and ambiguous imports stop the proof.
* Up to eight single-name absolute imports can introduce outside
  bindings. A captured root, including under `src/`, cannot supply one.
  The review excludes standard library and pytest names from this rule.
  A constructor can have at most 16 statements. Calls take at most eight
  positional arguments. Only bounded integer, boolean and `None` values
  can cross the boundary and allow the proof to continue. Even a string
  could identify a callback or path.
* The method must directly invoke its zero-argument nested function.
  The verifier compares up to 16 unique ordered dictionary keys and
  selects the first changed value expression under the same owner.
  Values must be literals or bound scalar parameters. Locations use
  one-based lines and zero-based UTF-8 byte offsets with exclusive ends.
* Every test record, including a negative result, must match its
  reconstruction and runner link. Missing prerequisites or disagreement
  produce `unverified` for the review. A `verified` review can contain
  zero supported operations.

The [validation record](VALIDATION.md#external-dependency-assumptions-and-independent-activation-verification)
covers the historical replay, limits of the loader survey and checks
against the inherited orders. This offline report makes no selection
or withdrawal decisions.
