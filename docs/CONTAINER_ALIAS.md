# What comes back when a reference is restored?

Run the [offline demo](../scripts/evaluate_container_alias.py) from the
repository root.

```sh
.venv/bin/python -m scripts.evaluate_container_alias --demo
```

The [previous review](OBJECT_MUTATION.md) followed a returned object
through a local alias. Now two names refer to the same dictionary. What
does the last line read after we replace an entry and put it back?

```python
def accept(self, item):
    box = {"active": item}
    mirror = box
    saved = mirror["active"]
    original = saved.tone
    box["active"] = ink.Swatch("other", tone="False")
    saved.paint()
    mirror["active"] = saved
    self.link.set_ink(box["active"].read())
```

Both objects start with the string `'False'` in `tone`. The default
`paint()` sets it to `'teal'`. The local `saved` keeps the original
object alive while the dictionary holds a different one. The local
`original` holds the earlier scalar.

## Three ways to finish

The demo varies what happens just after `saved.paint()`. Follow the
head revision of `test_palette.py::test_red`. Numbers are zero-based
event positions within that example and revision.

| Action | Object read | Write supplying `tone` | Result |
| --- | --- | --- | --- |
| Leave the replacement in place | 58 | 60, replacement initializer | `'False'` |
| Put `saved` back through `mirror` | 41 | 67, mutation through `saved` | `'teal'` |
| Also assign `saved.tone = original` before putting it back | 41 | 70, explicit field restoration | `'False'` |

The first and last reads agree on the string. They depend on different
objects and writes. In the middle case, event 70 restores the dictionary
entry. Event 72 reads the entry through `box`. The method still sees
the field write at 67.

In the fourth example, assigning `None` to `saved.read` shadows the
method. Restoring the reference exposes that change to `box`. The
review stops at the lookup and withholds the operation. It publishes
no final state for this incomplete path.

## Inspect the evidence

```sh
.venv/bin/python -m scripts.evaluate_container_alias --examples
.venv/bin/pytest --no-cov tests/test_container_alias.py
```

Follow `restored` → `tests` → `test_palette.py::test_red` → `head`.
Each `observations` record compares a location from the first time it
holds a returned object to the point where the terminal expression
is inspected. A location is a container allocation and key, or a field
of the fixture instance. Only histories with at least one container
holding a returned object receive this extra review.

* `history` lists binding events at that location. `reference` is
  `retained` if the original object stayed there, `replaced` if another
  value occupies it, and `restored` if it left and came back.
* `fields` tracks the original object's scalar fields even while it is
  displaced. `initial`, `changed_at` and `last` point to the starting
  write, first differing write and final write. A newly added field has
  no initial write.
* `state` is `preserved` if no tracked value changed, `restored` if all
  changes were reversed and `changed` if any difference remains. The
  comparison distinguishes `False`, `0` and `'False'`.

The [forward pass](../scripts/container_alias.py) updates a table for
each container. The [checker](../scripts/container_alias_check.py)
revalidates the preceding proof, finds each slot's most recent write
by searching backward and reconstructs field histories by allocation.
Changing a claim and recomputing its link cannot supply a missing write.

## Inspect an interrupted path

```sh
.venv/bin/python -m scripts.evaluate_container_alias --trace
```

In both [Prism 157 snapshots](../datasets/prism-v1/screen/prism_157.json),
`clingwrap/launch_builder.py` contains two distinct patterns.

* At lines 61–65, `_add_sim_time` creates a dictionary if `parameters`
  is `None`, writes `"use_sim_time"` and returns `parameters`. Lines 97,
  161, 209 and 253 assign the call result back to the name passed in.
  Those spellings alone establish neither the input's type nor who else
  could observe the write.
* In `namespace`, lines 124–125 save and replace `_action_list`.
  A call at 128 precedes the `yield` at 130. Calls at 133 and 135
  precede the assignment back at 138. That assignment is outside
  `finally`. An exception or a generator that never resumes can prevent it.

The earlier parent call at 56 remains unresolved. `container_sites`
records syntax only. The verifier leaves sharing, resumption and
restoration unknown. All seven requests remain withheld.

## Scope

The [syntax limits](../scripts/container_alias_contract.py) allow flat
list and dictionary literals holding previously returned objects. Lists
use fixed, nonnegative integer positions. Dictionaries use distinct
literal string keys of 1–64 characters. Each container has at most
eight entries. Earlier keyword captures keep their own expansion rules.
The inherited six-call and 96-event budgets still apply.

The comparison concerns one isolated request in one revision and the
prefix ending at the inspected expression. It does not prove cleanup
on exceptions, generator resumption, absence of other aliases or state
isolation between test files. No target code runs. Production rankings,
public reports and the dashboard stay unchanged. See the
[validation record](VALIDATION.md#container-held-aliases-mutation-visibility-and-state-restoration-verification).
