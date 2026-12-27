# Entry to a literal in TestCase.setUp

The [runner assumptions](CONFIG.md) include ordinary unittest discovery.
This additional scenario assumes CPython 3.12.0 and the external package
mock 5.1.0. It does not assert that a captured installation used those
versions. Both sources are pinned as inert text in [unittest](unittest/).

| Source and attribution | Lines | SHA-256 |
| --- | --- | --- |
| [CPython case.py](https://github.com/python/cpython/blob/v3.12.0/Lib/unittest/case.py), [PSF license](unittest/LICENSE-cpython) | 399–424, 441–454, 585–632, 689–690 | `45bac6d80a4fc3a0dea8340a80681e30b263f017b4a5002cb8f489a632e0f987` |
| [mock.py](https://github.com/testing-cabal/mock/blob/5.1.0/mock/mock.py), [Michael Foord and the mock team](unittest/LICENSE-mock) | 1473–1507, 1621–1693, 1773–1862 | `4e2a39b5ea866c252b368cb23ba13a2a3a056e26ad0e9344c23b88ef027f8e2f` |

The [setup check](../../scripts/saferunner_setup.py) requires a plain synchronous
unittest method and its own class's setup. It supports at most one intermediate
base. The [import surface](../../scripts/saferunner_imports.py) admits bounded,
passive packages with simple constants and ordinary classes, selected standard
imports, logger creation and the Python 3 branch of one urllib compatibility
idiom. Unknown imports, dynamic classes, decorators, hooks, colliding instance
fields and unresolved fixtures stop this route. Assume normal test collection,
standard libraries, filesystem path construction, logger and mock operations,
no external instrumentation or side effects from other tests and no resource
failures. No source-defined callback is inferred from the environment.

An optional preceding field assignment can call a helper with one literal
patch path, an omitted replacement defaulting to None and no keyword options.
It constructs a mock. A literal membership test against empty keywords is
false. Even the dead assignment must not bind another local. The following
steps patch an existing attribute on an already imported module, register
stop without calling it and start the patch. The proof ends at evaluation
of the changed literal passed to an independently resolved method. The
expression uses 1-based lines and zero-based exclusive UTF-8 end columns.
Neither that method's result nor the subsequent test body is implied.
Only the bilateral replay and graph check license a projection.
