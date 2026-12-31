# Which write did the method read?

Run the [offline demo](../scripts/evaluate_object_mutation.py) from the
repository root.

```sh
.venv/bin/python -m scripts.evaluate_object_mutation --demo
```

The [constructor review](EXTERNAL_CONSTRUCTOR.md) tracked where a
returned object came from. This review asks which object a method call
selects, what it changes and which write supplies a later read.

## Change an object through a second name

The caller receives a `Swatch` whose `tone` starts as the string
`'False'`. It saves the object in a field and takes a local alias.

```python
def accept(self, item):
    self.current = item
    alias = self.current
    alias.paint(color="teal")
    self.link.set_ink(self.current.read())
```

The separately pinned class supplies these methods.

```python
def paint(self, *, color="teal"):
    self.tone = color
    return self

def read(self):
    return self.tone
```

In the first example, the read through `self.current` sees the write
through `alias`. These are the zero-based events for the head revision
of `test_palette.py::test_red`.

| Event | Evidence |
| --- | --- |
| 41 and 43 | The initializer receives a fresh object, then writes its original `tone`. |
| 49–50 | The project stores object 41 in `current`. The local `alias` refers to the same allocation. |
| 51–53 | The lookup selects `pigment.py::Swatch.paint` on object 41 before evaluating and binding `color`. |
| 54 | The method writes `'teal'` to object 41. Its predecessor is write 43. |
| 56 | The method returns the receiver. The record links the invocation to its mutation. |
| 58–61 | `read` selects the same object through the project field. Its result points to write 54. |
| 64 | The setter stores `'teal'` in the project's `ink` field. |

The base revision reads `self.ink` in a dictionary. The head uses the
literal `"cyan"` there. The demo focuses on the field history leading
up to that expression. A conditional path to the edit does not predict
an assertion failure.

## Rebind the alias

In the second example the caller inserts this line before `paint`.

```python
alias = ink.Swatch("other", tone="False")
```

The two objects start with equal tones. The local name now points to
object 54. `self.current` still refers to object 41. Event numbers are
local to one example, request and revision.

| Head revision | Receiver of `paint` | Receiver of `read` | Write used by `read` | Value stored in `ink` |
| --- | --- | --- | --- | --- |
| `alias` | 41 | 41 | 54, method write | `'teal'` |
| `rebind` | 54 | 41 | 43, initializer write | `'False'` |

The third example stores `None` in `alias.paint`. The same object's
instance field shadows its method. The subsequent lookup through
`self.current` stops before any arguments or method body are evaluated.
The [regressions](../tests/test_object_mutation.py) also cover a
different order. If an argument shadows a method **after lookup**, the
already selected method still runs. The next lookup sees the new field.

## Inspect the two revisions of Prism 157

```sh
.venv/bin/python -m scripts.evaluate_object_mutation --trace
```

In the [archived source](../datasets/prism-v1/screen/prism_157.json),
`clingwrap/launch_builder.py` contains three separate pieces of evidence.

* Line 55 assigns `self` to `self._action_list`. The unbound parent
  initializer at 56 could replace that field. The receiver and selected
  method for `self._action_list.add_action(...)` at 80 remain unknown.
* Line 57 would store the second [external result](EXTERNAL_CONSTRUCTOR.md)
  in `_use_sim_time`. Line 64 uses this field on the right of an assignment
  into `parameters`. The property at 69 returns the field. The source
  locations do not establish the field's value at either read.
* In the separate `namespace` method, line 124 saves `_action_list` as
  `previous_action_list` and 125 replaces the field. A `yield` at 130
  separates these statements from the call through the saved name at
  135 and the assignment back at 138. The method may never run or resume.

These locations appear under `alias_sites` with status `syntax-only`.
They establish no execution order across methods. Both revisions keep
the earlier empty event list and all seven requests remain withheld.

## Verify the history

```sh
.venv/bin/python -m scripts.evaluate_object_mutation --examples
.venv/bin/pytest --no-cov tests/test_object_mutation.py
```

Follow `alias` → `tests` → `test_palette.py::test_red` → `head` →
`events`. The `alias` record preserves the old binding and the new
source. `object-mutation` identifies the receiver, field, predecessor
and new value. `method-return` lists mutations during the invocation,
including nested calls. On a scalar read, `object_write` identifies the
assignment that supplied the value.

The [forward pass](../scripts/object_mutation.py) keeps an independent
field table per allocation. The [checker](../scripts/object_mutation_check.py)
revalidates the earlier receipt and dependency pins, looks up the
method in the pinned declarations and searches backward by allocation
and field. It rebuilds the alias bindings in each method frame. The
two passes share [syntax limits and the archive inventory](../scripts/object_mutation_contract.py).

## Limits

The fixture parent and returned class must be distinct declarations.
Two package exports of one class do not meet this condition.
The pinned class may add up to eight plain methods with up to eight
straight-line statements each. The review tracks direct object aliases,
scalar field writes, ordinary bound calls and returns, including calls
on returned objects. The existing limits of six active or pending calls
and 96 events per revision and request apply. Dynamic hooks, descriptors,
arbitrary factories, object-valued mutation of the returned object's
fields and open callbacks remain outside this model.

This study assumes isolated test entry. It makes no claim about state
shared across tests or files. No analyzed code runs. Production ranking,
the public schema and the dashboard stay unchanged. The
[validation record](VALIDATION.md#returned-object-method-dispatch-alias-tracking-and-mutation-verification)
documents the checks and historical comparison.
