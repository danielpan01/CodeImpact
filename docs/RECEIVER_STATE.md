# Which method runs after construction?

The question is easiest to see when two calls have exactly the same
spelling. In the first example, `self.link` still refers to the instance
created by the fixture. In the second, one assignment changes what the
next call can reach.

Run the demo offline from the repository root.

```sh
.venv/bin/python -m scripts.evaluate_receiver_state --demo
```

## Read the three histories

The [authored fixture](../scripts/evaluate_receiver_state.py) builds a
`Palette`, calls `brush.configure(color="red")` and then calls
`brush.send()`. Each bracketed number is a zero-based event in one
revision. Line numbers refer to the file of the caller.

| Event | What the first history establishes |
| --- | --- |
| 0–2 | The child stores the new instance in `link`. The selected parent initializer sets `code` to 0. |
| 3–7 | The child calls `prepare(initial=3)`. Through `link`, it calls the inherited `remember`. The write of 3 supersedes 0. The returned value becomes `seed`. |
| 8 | Construction finishes. The fixture now holds that same instance. |
| 9–11 | `configure` calls the inherited `set_ink` through the alias from event 0. The method sets `ink` to `"red"`. |
| 12–13 | `send` invokes its inner function `render`. The base reads `self.ink` and the head uses `"cyan"` for the same dictionary key. |

The result is **conditional** on the recorded collection, loader and
dependency assumptions. It locates a changed expression reached by the
fixture. It makes no prediction about assertion failure.

The other histories each change one assignment on the head.

* With `self.link = 0`, the next `self.link.set_ink(color)` stops at
  `different-receiver`. The saved instance is no longer in that field.
* With `self.send = None`, the ink write succeeds. When the fixture
  asks for `brush.send()`, the instance field hides the class method.
  The trace stops at `shadowed-method` before the inner function.

Both withhold the operation. A later repair cannot justify an earlier
lookup. A copy of an alias made before the reassignment can still
refer to the instance.

## Inspect an archived case

```sh
.venv/bin/python -m scripts.evaluate_receiver_state --trace
```

The [Prism 157 capture](../datasets/prism-v1/screen/prism_157.json)
has a real example of this distinction. In both revisions
`tests/fixtures/topic_relays.launch.py` constructs `LaunchBuilder` at
line 7 and asks for `topic_relay` at line 10. The latter has a definition
at line 276 of `clingwrap/launch_builder.py`. Reaching that definition
depends on what happened during construction.

1. Line 55 stores `self` in `_action_list`. Line 56 calls the parent.
   The [dependency review](DEPENDENCY_LIFECYCLE.md) found a declaration
   of `launch` without an implementation pinned to either revision.
   The receiver's identity after that call remains unknown.
2. Line 57 names `declare_bool_arg` (defined at 83). Its line 85 names
   `declare_arg` (defined at 79). These are source matches. The parent
   could have hidden either method with an instance attribute.
3. Line 80 would first look up `self._action_list.add_action`, then
   evaluate `act.DeclareLaunchArgument(name, **arg_kwargs)` before
   invoking the method. The annotation on line 51 cannot tell us what
   object is in the field. The two definitions in `clingwrap/action_list.py`
   belong to the `ActionList` protocol at line 7 and `ActionListImpl` at
   line 21. Neither identifies a method on `LaunchBuilder`.

The result is **withheld** on both revisions. The source locations
appear in `lookups` and the resolved `events` list stays empty.
The [earlier conditional explanation](FIXTURE_ACTIVATION.md) still
shows how the edit to `input_topic` could matter. This review adds
no edge or test selection. Even a pinned parent alone would leave
argument expansion, external calls and later construction steps to check.

## Inspect the evidence

```sh
.venv/bin/python -m scripts.evaluate_receiver_state --examples
.venv/bin/pytest --no-cov tests/test_receiver_state.py
```

Look in `inherited` → `tests` → `test_palette.py::test_red`. Each
revision has an allocation site, class owners, dependency binding and
ordered events. For example, `head.events[10].arguments.self.write`
points to event 0. A write index belongs to its own revision. A call
records the caller, lookup site, selected declaration, argument
positions, defaults and bound values. The paired `operation` identifies
the first changed value expression with matching target and key order.

| Control | Expected outcome |
| --- | --- |
| `local` | `local` under collection and loader assumptions |
| `inherited`, `package` | `conditional` with independently supplied module or explicit package bindings |
| `rebound`, `shadowed`, `rejected`, `callback`, `unbound` | `withheld` with a reason on the affected side |
| `unchanged` | `unproved` because there is no aligned expression edit |
| `stale` | `unverified` because the source differs from the expected binding |

The [forward pass](../scripts/receiver_state.py) carries current field
values and a child-first method table. The [checker](../scripts/receiver_state_check.py)
rechecks the earlier evidence, searches backward through writes,
looks up methods in the class declarations and reconstructs arguments
using the [separate call binder](CALL_BINDING.md). The two passes share
[syntax bounds and source locations](../scripts/receiver_state_contract.py).
They must agree on the complete record. A matching hash alone cannot
establish a method target. The controls create synthetic dependency
expectations. The archived review never manufactures an environment
from a dependency declaration.

## Scope

* One fresh allocation, one explicit project re-export, one plain
  project class with an initializer, and at most one plain external
  base. Its initializer may make bounded scalar writes to fields the
  child has not already set. The first fixture call needs a method
  declared on the project class and literal arguments.
* Up to eight fixture calls, six active helper calls, 96 events per
  revision and request, and 16 distinct dictionary keys. The final
  method must directly invoke its zero-argument inner function.
* The review handles simple parameters, scalar defaults, receiver
  aliases, direct field assignments and straight-line helper returns.
  Unmodeled effects, branches, descriptors, callbacks, recursion and
  open argument expansion cannot justify an operation. A generic
  `unsupported` result makes no claim about how far execution got.
* All analyzed text stays data. This is an offline experiment, separate
  from the production analyzer, report schema and ranking policy. See
  the [validation results](VALIDATION.md#post-constructor-call-resolution-and-receiver-state-verification)
  for the archive comparison and limits on what it demonstrates.
