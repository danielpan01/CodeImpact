# What happens while a call waits for its arguments?

Run this offline from the repository root.

```sh
.venv/bin/python -m scripts.evaluate_call_effects --demo
```

The [authored example](../scripts/evaluate_call_effects.py) follows one
line of a fixture's `configure` method.

```python
self.link.set_ink(ink.note(self, self.pick(color)))
```

The interesting assignment is inside `note`, in the separately supplied
`pigment.py` source. It sets `obj.set_ink = None`. Can the line above
still enter `set_ink`?

## The first call can run

Yes, under the stated loader and dependency assumptions. The call has
already selected the method by the time the assignment occurs. Read the
event numbers on the head in the first demo.

| Event | Evidence |
| --- | --- |
| 16 | `link` still identifies the fixture instance. Lookup selects `Surface.set_ink`. |
| 17–24 | Lookup selects the external function `pigment.note`. Its arguments capture the instance and the result of `self.pick(color)`. |
| 25–29 | `note` enters, writes `None` to `set_ink`, writes `"red"` to `last` and returns the value of `last`. |
| 30–32 | The returned value supplies `color`. The call enters the method selected at 16 and writes `"red"` to `ink`. |
| 33–35 | The next fixture call enters `send` and invokes `render`. For the same key, the base reads `self.ink` and the head uses the literal `"cyan"`. |

The operation is **conditional**. This establishes that a particular
changed expression is reachable in the modeled example. It cannot
tell us whether a test assertion will fail.

The next two histories show why the order matters.

* **Look it up again.** The first write to `ink` succeeds. A second
  `self.link.set_ink(color)` must perform a fresh lookup. The instance
  field now hides the method, so this path stops at `shadowed-method`.
* **Add a callback.** The provider writes `None` to `set_ink` and
  passes the receiver to `publish(obj)`. The model cannot bound what
  happens next. It records the earlier write and stops at `open-effect`.
  There is no completed effect or entry into the waiting method.

## Inspect a real unresolved case

```sh
.venv/bin/python -m scripts.evaluate_call_effects --trace
```

On both revisions of the [Prism 157 capture](../datasets/prism-v1/screen/prism_157.json),
the [previous review](RECEIVER_STATE.md) stopped at
`super().__init__()` in `clingwrap/launch_builder.py` line 56. The
[dependency evidence](DEPENDENCY_LIFECYCLE.md) does not establish which
implementation of `launch.LaunchDescription` the project used.

The trace shows **source order only** beyond that boundary.

* At line 85, lookup of `self.declare_arg` precedes the read of `name`,
  the nested `str(default_value)` and expansion of `**arg_kwargs`.
  The spelling `str` alone does not establish which callable runs.
* At line 80, `self._action_list.add_action` must be looked up before
  its argument `act.DeclareLaunchArgument(name, **arg_kwargs)`. Line 4
  imports `actions` from `launch` as `act`. The import gives a source
  reference. It supplies no implementation or guarantee about effects.

The trace therefore keeps both sequences in `plans` and leaves `events`
empty. `test_topic_relays` remains withheld. Proving the import alone
would still leave the parent state, expanded keywords, nested call,
outer method and later initialization to verify.

## Check the receipts

```sh
.venv/bin/python -m scripts.evaluate_call_effects --examples
.venv/bin/pytest --no-cov tests/test_call_effects.py
```

In `saved` → `tests` → `test_palette.py::test_red` → `head`, the
`module` identifies the import and provider path. The `binding` ties
the dependency files to the runner revision. Array indexes are
zero-based and local to that revision.

* `lookup` identifies a declaration and, for methods, the selected
  receiver. An `argument` stores its value at evaluation time. Each
  `via` points back to the call that supplied a result.
* A `call` links back to its lookup and stores the completed binding.
  If binding fails after argument evaluation, `reject` preserves the
  earlier effects and identifies the rejection. The callee never enters.
* An `effect` identifies a completed external function, all its writes
  in order, and its result. An empty write list applies only to that
  checked body and the tracked instance. No general purity is inferred.

The [producer](../scripts/call_effects.py) saves the target and evaluates
arguments in order. The [checker](../scripts/call_effects_check.py)
reconstructs the receiver by walking prior writes backward, binds
argument locations through the independent [signature checker](CALL_BINDING.md)
and checks each completed external call from its end back to entry.
For unresolved expressions it reconstructs the source plan with a stack.
The two passes share [declaration and syntax checks](../scripts/call_effects_contract.py).
Recomputing a hash cannot replace these source checks.

## Limits

The [receiver bounds](RECEIVER_STATE.md#scope) still apply. At most six
calls can be pending or active at once. Each accepts up to eight explicit
arguments. The first fixture call still requires literal inputs. Nested
calls are supported inside the subsequent straight-line methods and
later fixture calls.

An external function must be one of at most eight plain definitions in
the same pinned module as the parent, optionally published through an
explicit two-file package. Its source must account for its reads, writes
and return value. Further calls from that function, dynamic imports,
open argument expansion and unsupported expressions cannot establish an
operation. The examples supply synthetic bindings. The archive supplies
none. All project and dependency sources stay inert.

The [validation record](VALIDATION.md#nested-argument-evaluation-and-external-call-effect-verification)
covers replay, checks against the parallel work and remaining limits.
This experiment makes no changes to production selection or reporting.
