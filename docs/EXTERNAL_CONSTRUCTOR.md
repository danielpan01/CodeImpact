# Which object supplied the value?

Run the [two demonstrations](../scripts/evaluate_external_constructor.py)
from the repository root.

```sh
.venv/bin/python -m scripts.evaluate_external_constructor --demo
.venv/bin/python -m scripts.evaluate_external_constructor --trace
```

The first follows a class through a pinned package and into a field
read. The second shows what can be learned when the dependency has
no selected implementation. Both read Python source as data.

## Inspect a pinned constructor

The project in the first example imports `pigment` as `ink`. The
package re-exports `Swatch` from `surface.py`. The project calls the
class inside another call.

```python
def apply(self, *, copies=1, **options):
    self.accept(ink.Swatch("sample", copies=copies, **options))
    options["tone"] = "blue"

def accept(self, item):
    self.current = item
    self.link.set_ink(self.current.tone)
```

The [preceding review](SCALAR_CONVERSION.md) supplies the string
`'False'` as the value of `tone`. The constructor takes a positional
name and three keyword-only arguments.

```python
class Swatch:
    def __init__(self, name, *, tone, copies=1, paper="plain"):
        self.name = name
        self.tone = tone
        self.copies = copies
        self.paper = paper
```

The first demo uses the following zero-based event numbers in the
head revision of `test_palette.py::test_red`.

| Events | How to follow the evidence |
| --- | --- |
| 36–37 | Lookup selects `accept` before inspecting its argument. The class lookup connects `ink.Swatch` to `pigment/surface.py::Swatch`. |
| 38–40 | The caller supplies `"sample"` and `copies=2`. The expansion supplies `tone='False'` and `paper='linen'`. |
| 41 | The initializer receives a fresh implicit receiver. Its event number identifies this allocation within this request and revision. |
| 42–45 | Four assignments write the fields on object 41. Event 43 writes `tone`. |
| 46–49 | The class call returns the initialized object. `accept` receives that object and saves it in `current`. |
| 53 | The setter stores the string `'False'` in `ink`. The value links back to object 41 and its field write at 43. |

The changed dictionary expression reads `self.ink` in the base revision
and uses `"cyan"` in the head. The evidence describes a conditional
path to that edit. It cannot predict an assertion result.

### Two calls at one site

The `twice` example omits `copies` at the constructor, so the initializer
uses its own default of `1`. The same source expression runs twice in
the modeled sequence with equal arguments. The two objects have
different allocation events, 40 and 62. The first read points to write
42 and the second to write 64. A class name, source span or equal field
value alone cannot identify which object supplied a read.

The `missing` example leaves out the required `tone` argument. The
review records the rejected binding. It produces no returned object,
entry into `accept` or changed operation.

## Inspect the two archived calls

In both [Prism 157 revisions](../datasets/prism-v1/screen/prism_157.json),
`clingwrap/launch_builder.py` has two import aliases and two distinct
uses of external results. The trace expands the keyword dictionary for
readability. The source itself contains `**arg_kwargs`.

| Import and call | Conditional use of the result |
| --- | --- |
| Line 4 imports `actions` as `act`. Line 80 calls `act.DeclareLaunchArgument(name, **arg_kwargs)`. | Argument zero of `self._action_list.add_action`. The forwarded keywords are `default_value='False'` and `choices=['true', 'false', 'True', 'False']`. |
| Line 6 imports `substitutions` as `sub`. Line 81 calls `sub.LaunchConfiguration(name)`. | The return at line 81 passes through the return at 85 to the assignment to `self._use_sim_time` at 57. This expression receives only the name `'use_sim_time'`. |

The [manifest](../datasets/dependency-lifecycle-v1/prism_157.package.xml#L14)
declares `launch` without a version. An alias identifies an import path
but cannot establish whether the exported member is a class, factory or
another callable. There is no independently selected implementation for
the parent at line 56 either. These observations appear in
`external_calls` with status `import-only`. The binding and object
remain null and the execution event list remains empty.

## Check the evidence

```sh
.venv/bin/python -m scripts.evaluate_external_constructor --examples
.venv/bin/pytest --no-cov tests/test_external_constructor.py
```

Inspect `package` → `tests` → `test_palette.py::test_red` → `head`.
The `external` record names the caller's alias, public name, import
and export sites, class and initializer spans, and the hash of the
defining file. The [dependency binding](DEPENDENCY_LIFECYCLE.md)
covers the complete source map, distribution, version, revision and
runner identity. The authored controls generate synthetic pins. The
historical replay supplies none.

* The [forward pass](../scripts/external_constructor.py) builds the
  export mapping, applies the argument binder and updates a separate
  field table for each object.
* The [checker](../scripts/external_constructor_check.py) verifies the
  earlier evidence and expected pins. It resolves the export backward,
  binds the signature independently and searches backward between
  initialization and return for the last matching field write.
* Both use the [same source bounds and record format](../scripts/external_constructor_contract.py).
  A successful `initialize` identifies the implicit receiver in slot
  zero. Its location is the class expression. `object-return` records
  the result of calling the class. The initializer itself returns
  implicitly. `object_write` on a scalar read points to the assignment
  on that particular instance.

## Limits

This pass admits one additional plain class in the pinned parent's
module, optionally published through one explicit relative re-export.
It supports qualified calls and directly imported aliases in project
methods. The initializer accepts fixed and keyword-only parameters,
bounded scalar defaults and a fresh keyword capture. It may contain
up to eight simple statements that pass or assign scalar values to
its own fields. The existing six-call and 96-event bounds still apply.

Custom allocation, metaclasses, inheritance on the returned class,
decorators, arbitrary factories, callback effects and later mutation
of the returned object remain outside this review. Without sufficient
evidence the review withholds the operation. A changed source that no
longer matches its expected pin fails verification.

See the [validation record](VALIDATION.md#external-callable-identity-constructor-argument-binding-and-returned-object-provenance-verification)
for the historical checks. Production selection, ranking and reports
remain unchanged.
