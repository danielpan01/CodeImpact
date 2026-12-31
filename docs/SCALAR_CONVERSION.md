# Which value does the next call receive?

Run the two short demonstrations from the repository root.

```sh
.venv/bin/python -m scripts.evaluate_scalar_conversion --demo
.venv/bin/python -m scripts.evaluate_scalar_conversion --trace
```

## Follow a value through a conversion

The [authored example](../scripts/evaluate_scalar_conversion.py) passes
`False` into a method that updates a keyword dictionary.

```python
def route(self, value, **options):
    options["tone"] = str(self.pick(value))
    options["copies"] = 2
    self.apply(**options)
    self.saved = options["tone"]
```

In the first demo, look at events 22 through 30 of the head revision.
The numbers are zero-based and local to this revision.

| Event | Evidence |
| --- | --- |
| 22 | The bare name `str` resolves to `builtins.str` under the stated assumptions. Its lookup precedes evaluation of `self.pick(value)`. |
| 25–27 | `pick` receives the boolean `False`, writes it to `sample` and returns the value read back from that field. |
| 28–29 | The conversion takes the returned boolean and produces the five-character string `'False'`. The result has its own source span. |
| 30 and 33 | The write to `tone` points to conversion 29. The next expansion points back to write 30. |
| 47 | The setter receives and stores the string in `ink`. |

The demo then changes the expression in the head revision.

* `bool("False")` produces `True` because the string is nonempty.
* `str(bool(int("0")))` first produces integer `0`, then boolean
  `False`, then the string `'False'`. The lookups happen from the
  outside in and the conversions complete from the inside out.
* Adding a parameter named `str` prevents the first lookup from
  resolving to a built-in. The review stops before claiming anything
  about the nested call or the subsequent write.

In the supported examples the base dictionary reads `self.ink` while
the head uses `"cyan"`. The reported operation identifies that changed
expression under the recorded conditions. It does not predict a test
failure.

## Inspect the archived argument

For [Prism 157](../datasets/prism-v1/screen/prism_157.json), the
[previous review](KEYWORD_FORWARDING.md) established the order of two
keys and left a nested call unresolved. The new review asks what the
arguments would be **if the displayed methods received the calls and
the standard built-ins remained unchanged**.

In both revisions of `clingwrap/launch_builder.py`, line 57 supplies
`default_value=False`. The parameter at line 83 has the same default.
The explicit input wins, so the origin is line 57. At line 85,
`str(default_value)` would produce `'False'`. The separate keyword
dictionary created at line 79 would supply the following arguments
to the expression at line 80.

```python
act.DeclareLaunchArgument(
    "use_sim_time",
    default_value="False",
    choices=["true", "false", "True", "False"],
)
```

The trace prints a reconstruction of the arguments. The source uses
`**arg_kwargs`. The [unbound parent](DEPENDENCY_LIFECYCLE.md) at line
56 still prevents a claim that dispatch reaches this code. The external
call's effects are unknown. The archive stores this information under
`projection`, keeps the earlier `forwarding` record intact and leaves
`events` empty. All seven requests remain withheld.

## Inspect or challenge the evidence

```sh
.venv/bin/python -m scripts.evaluate_scalar_conversion --examples
.venv/bin/pytest --no-cov tests/test_scalar_conversion.py
```

In the JSON, follow `convert` → `tests` → `test_palette.py::test_red`
→ `head` → `events`. Each `conversion` links to the earlier `builtin`
lookup and records its argument location, input origin, input and
output types, and exact values. A consumer can follow `via` to the
conversion, `write` to a field assignment, or `entry` to a mapping
capture or update.

The [forward pass](../scripts/scalar_conversion.py) audits enclosing
bindings, follows calls and writes, and computes the conversion. The
[checker](../scripts/scalar_conversion_check.py) revalidates the
parent evidence, scans declarations and assignments separately, and
recomputes the result from bounded primitive values. For the archive
it uses the independent signature binder to recover the explicit
argument. Both share [syntax limits and record formats](../scripts/scalar_conversion_contract.py).
Canonical comparisons distinguish `False` from `0` even when ordinary
Python equality would accept the substitution.

## Scope and limits

* Only bare `str`, `bool` and `int` with one ordinary positional
  argument are eligible inside the modeled project methods. A method
  such as `self.str` uses ordinary receiver lookup. A parameter, a
  later local assignment, an import binding or a wildcard import can
  prevent built-in resolution. The analysis assumes stable module
  globals and standard built-ins.
* Values must be exact booleans, bounded integers, strings of at most
  256 characters or `None`. Integer magnitude is limited to 64 bits.
  String input to `int` requires ASCII digits and an optional leading
  sign. Whitespace, separators, other bases and `int(None)` receive no
  value. An unsupported expression makes no claim about a runtime error.
* User-defined conversion hooks, aliases, arbitrary objects and
  conversions inside external helpers remain outside this review.
  The [existing call bounds](CALL_EFFECTS.md) of six active or pending
  calls and 96 events per request and revision still apply.

No analyzed code runs. This offline evidence does not change the
production graph, scoring, public report or dashboard. See the
[validation record](VALIDATION.md#built-in-callable-resolution-scalar-conversion-and-argument-value-verification)
for the checks against earlier and parallel results.
