# Can these paths share a module index?

A test imports `sale` from `shop.cart`. The graph finds
`shop/cart.py::sale`. What owns `shop`? With `shop/__init__.py` the
paths describe a package and child. With `shop.py` the graph still
records the same call, but the captured parent is an ordinary module.
Its name alone gives no proof that the child can load through it.

This [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon) experiment
checks file ownership before constructing a graph. It runs offline and
leaves the production analyzer, dashboard, ranking and report format
unchanged.

## Run the comparison

From the project root, run the [seven authored examples](../scripts/evaluate_layout_eligibility.py#L30).
They need no archive, credentials or network. Source stays inert.

```sh
.venv/bin/python -m scripts.evaluate_layout_eligibility --examples
```

| Example | Earlier behavior | Verified result |
| --- | --- | --- |
| `package` | The test calls `sale` in the child of a regular package. | Eligible. Both revisions support the same caller-to-provider path. |
| `module-parent` | The two graph keys are unique. The index records a [resolved call](../tests/test_layout_eligibility.py#L38) despite the plain parent `shop.py`. | Incompatible. Report the parent and the child it would have to contain. |
| `split-package` | The index links a child in `src/shop/` to a package declared in `shop/`. | Incompatible. The child lies outside the package directory. |
| `dotted-file` | `shop.cart.py` alone produces the graph key `shop.cart`. | Incompatible. The supposed child would need a directory boundary in place of the dot. |
| `duplicate` | Graph construction raises when both `shop.py` and `shop/__init__.py` own `shop`. | Incompatible. Preserve both paths in both revisions before indexing. |
| `moved` | `shop/cart.py` becomes `src/shop/cart.py`. | Eligible. Record the change of owner. The recommendation still cites the deleted definition and its original `before` path. |
| `empty` | Two empty snapshots have no recommendations. | Eligible. The result contains an empty order. |

An incompatible layout produces diagnostics without a report. Missing,
stale or inconsistent evidence produces `unverified` and also stops the
[offline review](../scripts/layout_eligibility_check.py#L94). Neither
outcome establishes that a test is unaffected.

## How ownership is checked

* The [producer](../scripts/layout_eligibility.py#L12) uses the
  [shipped module key](../src/codeimpact/analyzer.py#L100). It records
  every path, root and role per key. A prefix walk finds each key's
  nearest declared parent, including across directories with no
  initializer. A collision lists all competitors. No candidate wins
  by file order.
* The [independent checker](../scripts/layout_eligibility_check.py#L8)
  reconstructs the key from the filename and directory components. It
  maps an ordinary key back to the expected file, then walks upwards
  through the dotted prefixes and checks physical containment. The
  [earlier tuple representation](../scripts/prism_guard.py#L13) can
  distinguish paths such as `pkg.sub.py` and `pkg/sub.py` even though
  the graph gives both the same key. This checker uses the graph's
  identity boundary and never calls the producer.
* The comparison covers the complete inventory and a digest of the
  revision side and source map. Reversing input order or changing a
  display label has no effect. Swapping sides, removing a path or
  altering even a comment invalidates the old record. The separate
  [runner check](RUNNER_EVIDENCE.md) binds earlier membership changes
  to their stored commits and configuration.
* Owner changes record both paths. A missing side of an individual key
  represents a creation or deletion. A move does not merge symbol IDs
  or redirect a [deleted definition's witness](../tests/test_layout_eligibility.py#L198).

The preflight reads paths and hashes text without parsing Python.
It inherits the [snapshot bounds](../src/codeimpact/models.py#L12)
of 300 files per revision, 500 characters per path, 200,000 bytes
per file and 2,000,000 bytes per snapshot. A lone root initializer is
a marker. Keys with non-identifier components, such as a hyphenated
script, remain available for collision checks as `path-only` entries.
They provide no ordinary import proof.

## Coverage and residual risk

The [replay](../scripts/evaluate_layout_eligibility.py#L146) checks all
561 archived pairs, including the input omitted from the normal
comparison iterator. It admits 559. The two stops have different causes.

* [Horizon 082](../datasets/horizon-v1/INTERRUPTION.md#denominators-and-sensitivity)
  has two owners for `sockslib` on both sides. Its 12 reviewed tests
  remain outside all orders, as in the original study.
* [Prism 157](../datasets/prism-v1/screen/prism_157.json#L44) has
  eight files with names like `tests/fixtures/basic_node.launch.py`
  on each side. In the captured `tests/test_static_analysis.py`,
  lines 19–20 construct a fixture path and lines 34–38 load it under
  the separate name `test_launch`. The ordinary dotted graph key would
  imply a nonexistent directory. The stricter rule declines the whole
  pair. The earlier order was empty for seven tests including one
  draft affected test. That miss remains visible in the historical
  record. This is a coverage loss, with no measured accuracy gain.

The rule models the project root and conventional `src/` root. It does
not settle runtime search order, custom loaders, changes to a package's
search path, namespace installation, plugin behavior or whether a
particular call executes. The next design question is how to preserve
path-loaded files without assigning them ordinary import identities.
Any such change needs its own evidence and controls.

The [original probe matrix](PACKAGE_SAFETY.md#probe-matrix), [Horizon
veto](../datasets/horizon-v1/REVIEW.md) and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
still apply. **Roadmap 85 remains open** pending review of the remaining
earlier decisions, coverage tradeoffs and the full integrity and
resource gates. See [validation and compatibility](VALIDATION.md#layout-eligibility-and-module-identity-verification).
