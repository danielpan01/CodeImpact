# Which object received the assignment?

**An offline safety check for [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon).**
A test can construct the right object and still read a field from a
different one. This study checks the assignments behind a decorator
registration and the evidence used to treat two fields as separate.

## Try the two calls

Run this command in the CodeImpact development environment. It uses
authored source as data and needs no historical reports or credentials.

```sh
.venv/bin/python -m scripts.evaluate_field_ownership --examples
```

Both tests call `s.provide(feature)` before the decorator that leads to
the edited wrapper. The constructor uses `this` for its instance.
Line 4 of `shop/store.py` writes `this.providers = {}`. The first field
read in the registration method is `self.providers` at line 7.

| Method parameters on line 6, abbreviated | Object passed by the method call | Meaning of `self.providers` | Earlier order → candidate |
| --- | --- | --- | --- |
| `provide(self, feature, …)` | `self` | The map initialized on line 4 | Keep `test_storage.py::test_case` |
| `provide(other, feature, …, self=None)` | `other` | A lookup on `None` before the decorator can run | Withhold the addition |

In the output, `first_access.write` is the span of the reaching assignment
target in the first case and `null` in the second. The check follows the
[first positional argument of a bound method](https://docs.python.org/3.12/tutorial/classes.html#method-objects).
The names `this` and `self` can refer to the same object in different
methods. Conversely, a parameter named `self` can receive a default value.

The [earlier registration check](../scripts/horizon_delivery.py#L285)
established an empty pair of maps and matched the syntax of the read.
It did not establish which parameter received the instance. Meridian,
the package check and the private-name check all retained the unsupported
path in this [regression](../tests/test_field_ownership.py#L13). A veto
here leaves the test's dependency unknown. It cannot prove the test safe
to skip.

## When a field and method share a name

A second [control](../tests/test_field_ownership.py#L154) assigns
`this.run = job` in `Base.__init__` and defines `Task.run`. Both
Meridian passes labeled the field separate whether `Task` was independent
or inherited from `Base`. With inheritance, the assignment happens on
the new `Task` instance. An instance field can take precedence over
[an ordinary method](https://docs.python.org/3.12/reference/datamodel.html#invoking-descriptors).

The candidate requires a distinct, plain root for a competing method
owner. A direct or indirect subclass fails this check. The conservative
rule can also veto unrelated derived classes when separation is uncertain.
A [withdrawal control](../tests/test_field_ownership.py#L201) demonstrates
restoration of the original evidence category and position between two
surviving tests. It demonstrates a missing premise for exclusion. It
does not establish that the edited annotation affects the test.

## Evidence and boundaries

* The [producer](../scripts/field_ownership.py) follows the receiver from
  allocation through registration. It records the constructor parameter,
  method parameter, call site and fields initialized with fresh maps.
  An item assignment changes map contents and preserves the field's
  original assignment. Sites are listed in source order. A conditional
  site does not imply a loop ran.
* The [checker](../scripts/field_ownership_check.py) independently parses
  the two revisions, locates the call and declaration, and works back
  from each field use to one initializer write. It rechecks the original
  claim, the two commit and source records, and the complete proposed
  evidence. Missing writes, repeated assignments, altered spans or a
  single invalid revision defeat the proof.
* The [historical replay](../scripts/evaluate_field_ownership.py#L122)
  takes only surviving decorator registrations and recorded separate-field
  obligations from the authenticated Meridian report. The [package](PACKAGE_SAFETY.md)
  and [private-name](PRIVATE_NAMES.md) checks run before this layer.
  Existing vetoes take precedence. A rejected addition disappears.
  A rejected withdrawal restores its earlier witness.

| Historical evidence | What the new pass checked | Result |
| --- | --- | --- |
| `atlas_inject` | Four calls at `tests/test_injector.py` lines 10, 23, 37 and 73 use maps owned by the injector. The assignment to `Scope.factory` at `diana/scopes.py:11` belongs to a different object from the method at `diana/injector.py:77`. | Four additions retained |
| `tomli_load` | `tests/test_data.py:14` copies an argument to `MissingFile.path`. The holder is distinct from the path it stores. The existing annotation and observation checks still apply. | Thirteen withdrawals retained |

This supplements [constructor admission](../datasets/constructor-flow-v1/README.md),
which finds paths to edits inside constructors. It reviews field use on
existing paths and does not grant new recommendations. See the
[validation record](VALIDATION.md#field-ownership-and-assignment-tracking)
for the combined comparison, historical controls and resource observations.

The scope is the existing two-map registration grammar and ordinary
constructor copies. Arbitrary alias chains, descriptors, custom attribute
lookup, complex inheritance and unrestricted reassignment remain outside
the proof. Roadmap 85 remains open for first rejected arguments, source
inspection, runner evidence and layout eligibility. The original
[probe matrix](PACKAGE_SAFETY.md#probe-matrix) and
[timing veto](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
stand. This work changes no shipped selection, graph, schema or dashboard.
