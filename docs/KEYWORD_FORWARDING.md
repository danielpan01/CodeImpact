# Which keywords reach the next call?

Run this offline from the repository root.

```sh
.venv/bin/python -m scripts.evaluate_keyword_forwarding --demo
```

The [example](../scripts/evaluate_keyword_forwarding.py) follows `tone`
from the first call to the field read by `render`. It also shows why two
ways of supplying the same key have different outcomes.

## Follow one dictionary through three calls

```python
def route(self, value, **options):
    options["tone"] = self.pick(value)
    options["copies"] = 2
    self.apply(**options)
    self.saved = options["tone"]

def apply(self, *, copies=1, **options):
    self.link.set_ink(ink.note(self, **options))
    options["tone"] = "blue"
```

In the first history, the caller supplies `"red"` as `value` and two
keywords, `tone="grey"` and `paper="linen"`. Read the bracketed event
numbers in the demo to follow the head revision.

| Event | What the verifier can establish |
| --- | --- |
| 20 | `route` collects `tone` and `paper` into a fresh `options` dictionary. |
| 27–28 | The first write replaces `tone` in place. The next appends `copies`. |
| 30 | Expansion supplies `tone="red"`, `paper="linen"` and `copies=2`, in that order. |
| 31–32 | `apply` binds `copies` to its keyword-only parameter. Its new `options` contains only `tone` and `paper`. |
| 36–37 | The separately pinned `note` function collects those two keys in its own `attrs` dictionary. |
| 44–46 | The selected setter stores `"red"`. Changing `tone` to `"blue"` inside `apply` leaves `route`'s entry at `"red"`. |

In the base revision, the final dictionary expression reads the `ink`
field. The head uses `"cyan"` instead. This is a **conditional** path
to a changed expression under the recorded collection, loader and
dependency assumptions. It does not predict an assertion failure.

## Overwriting a key and repeating a keyword

| Expression | Result |
| --- | --- |
| `self.apply(**options)` | The setter receives `"red"`. |
| `self.apply(**{**options, "tone": "violet"})` | Building a new dictionary replaces `tone` while preserving its position. The setter receives `"violet"`. |
| `self.apply(tone="violet", **options, later=self.pick("never"))` | The expansion encounters a second `tone`. The later argument and the body of `apply` are skipped. |

The timing matters. In `f(**options, tone=g(), extra=h())`, both named
values in the group following the expansion are evaluated before that
group merges with the earlier keywords. A conflict at this merge differs
from a positional and keyword argument binding to the same parameter.
The latter is checked after the argument expressions finish. The
[regression tests](../tests/test_keyword_forwarding.py) include a
separately written Python example of the merge boundary.

## Inspect the archived case

```sh
.venv/bin/python -m scripts.evaluate_keyword_forwarding --trace
```

The [Prism 157 capture](../datasets/prism-v1/screen/prism_157.json)
contains two parameters named `arg_kwargs` in `clingwrap/launch_builder.py`.
The [previous trace](CALL_EFFECTS.md) located their expansions. This
review checks which keys each would hold **if the calls reached the
displayed definitions**.

1. Line 57 passes `default_value=False`. The definition at 83 has a
   named `default_value` parameter, leaving its `**arg_kwargs` empty.
2. Line 84 writes `choices` with four strings in the captured order,
   `["true", "false", "True", "False"]`.
3. Line 85 supplies `default_value=str(default_value)` separately and
   expands `choices`. The source identifies the expression. Its result
   remains unknown.
4. The definition at 79 collects `default_value` followed by `choices`
   into a second dictionary. Line 80 would expand both keys into the
   nested call to `act.DeclareLaunchArgument`.

The earlier call to `super().__init__()` at line 56 still lacks a
[pinned parent implementation](DEPENDENCY_LIFECYCLE.md). These records
appear under `forwarding`. The resolved `events` list stays empty and
`test_topic_relays` remains withheld. The trace establishes neither
dispatch nor the behavior of the external launch functions.

## Check the evidence

```sh
.venv/bin/python -m scripts.evaluate_keyword_forwarding --examples
.venv/bin/pytest --no-cov tests/test_keyword_forwarding.py
```

Look under `forward` → `tests` → `test_palette.py::test_red` → `head`.
All event indexes are zero-based within one revision.

* `capture` records a fresh parameter dictionary and the incoming
  argument or expansion for each entry. A `set-key` points to the
  capture and the preceding write, if any. A read identifies the
  mapping, key and event that supplied its value.
* `item` and `unpack` describe dictionary construction. `expand`
  snapshots the ordered entries visible at that call site. `duplicate`
  records the first conflicting key and both sources. `reject` records
  a failure during signature binding.
* The [forward pass](../scripts/keyword_forwarding.py) updates
  dictionaries as it visits statements. The [checker](../scripts/keyword_forwarding_check.py)
  reconstructs each view from the capture and earlier writes. It uses
  first insertion for order and the latest write for value. It also
  rechecks the [nested calls](CALL_EFFECTS.md) and the earlier records.
  The two passes share [syntax limits and the conditional archive description](../scripts/keyword_forwarding_contract.py).

## Limits

The model tracks fresh keyword dictionaries in straight-line project
methods, including direct assignments, literal-key reads and bounded
dictionary displays. An authenticated external helper may read its own
keyword dictionary. Mapping mutation in that helper, passing a dictionary
as an ordinary value, arbitrary mapping objects, dynamic keys and
positional unpacking are outside this check. The initial fixture call
still requires literal inputs. Dictionary displays have at most three
nested levels. The limit is eight entries per mapping and eight explicit
or expanded arguments per call, excluding the bound receiver.

All analyzed text stays inert. This is an offline review. The
[validation record](VALIDATION.md#keyword-expansion-argument-forwarding-and-mapping-state-verification)
reports the historical comparison and limits on any accuracy claim.
