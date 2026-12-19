# When can an annotation edit affect a test?

Changing `def identity(x: int): return x` to use `str` leaves
`identity(1)` with the same binding and return value. Python does not
enforce either hint at the call. A test reading
`identity.__annotations__["x"]` observes the edit. So can a decorator
that inspects the function before the first test runs.

[Package metadata](../../pyproject.toml) requires Python 3.12 or newer.
The [local pin](../../.python-version) and [CI](../../.github/workflows/ci.yml)
use 3.12. The table checks language rules through 3.15 against Python's
references. These are source judgments. No upstream code ran, and the
analyzer's interpreter version cannot establish an upstream runtime.

## When values become observable

| Mode in the defining module | What happens to a function annotation | Consequence for source review |
| --- | --- | --- |
| [3.12](https://docs.python.org/3.12/reference/compound_stmts.html#function-definitions) and [3.13](https://docs.python.org/3.13/reference/compound_stmts.html#function-definitions), default | Executing the definition evaluates the expressions. | A top-level `def f(x: register()): ...` can mutate state during import. An unbound name can prevent import. Either effect can reach a test without a call to the function. |
| [3.14](https://docs.python.org/3.14/reference/compound_stmts.html#annotations) and [3.15](https://docs.python.org/3.15/reference/compound_stmts.html#annotations), default | Evaluation is deferred. Reading a plain function's [`__annotations__`](https://docs.python.org/3.14/reference/datamodel.html#function.__annotations__) can invoke `__annotate__` and [cache the resulting mapping](https://peps.python.org/pep-0649/#annotate-and-annotations). | A later binding can change the result. Reading one key can first evaluate the entire mapping. A decorator can trigger this during import. |
| All four, with `from __future__ import annotations` | The function exposes strings, including for a bare type name. [Python retains this mode in 3.15](https://docs.python.org/3.15/reference/compound_stmts.html#annotations). | A direct read can observe changed text. Resolving those strings can execute code or raise later. A change to the future import also affects other declarations. |

## Which uses matter

* [`inspect.signature`](https://docs.python.org/3.12/library/inspect.html#inspect.signature)
  exposes parameter and return annotations and can follow a wrapped
  function. [Since 3.14](https://docs.python.org/3.14/library/inspect.html#inspect.signature)
  it requests values by default. The default `eval_str=False` leaves
  strings alone but still permits evaluation of deferred expressions.
* [`inspect.get_annotations`](https://docs.python.org/3.12/library/inspect.html#inspect.get_annotations)
  returns a fresh mapping. In [3.14](https://docs.python.org/3.14/library/inspect.html#inspect.get_annotations)
  it aliases [`annotationlib.get_annotations`](https://docs.python.org/3.14/library/annotationlib.html#annotationlib.get_annotations).
  Requesting string evaluation or resolving forward references with
  [`typing.get_type_hints`](https://docs.python.org/3.14/library/typing.html#typing.get_type_hints)
  can raise. The analyzer never invokes these helpers on captured source.
* [`singledispatch` registration](https://docs.python.org/3.14/library/functools.html#functools.singledispatch)
  can choose an implementation from a parameter annotation. Validation,
  helpers, aliases and reflective access can also consume metadata. Even
  an unchanged function body can read its own annotations.
  Class namespaces, closures and generic parameters introduce additional
  [scope and timing rules](https://docs.python.org/3.14/reference/executionmodel.html#annotation-scopes).

## Assumptions behind an ordinary call

Check each revision separately. The source must support the same
argument binding and executable behavior, harmless definition and
initialization, and a caller path free of metadata consumers. A bare
builtin name requires its ordinary binding, including at a later read.
Unknown setup, lookup, dispatch or independent changes keep their
existing evidence. A call edge alone establishes none of these exclusions.

Assume standard builtins and library behavior, normal eager imports
of the captured modules, and isolated delivery of the indicated test
with its source-visible setup. Exclude external import hooks,
[lazy import overrides](https://docs.python.org/3.15/reference/simple_stmts.html#lazy-imports),
runtime patching, cross-test mutation and external plugins that interpret
annotations. A possible failure in the changed definition itself must
still be considered. A source dependency makes no prediction about
whether an assertion will fail.
