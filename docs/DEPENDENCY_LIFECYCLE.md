# Which dependency implementation did the fixture use?

Run this from the repository root with the development environment ready.

```sh
.venv/bin/python -m scripts.evaluate_dependency_lifecycle --trace
```

The trace reads a [sealed Python capture](../datasets/prism-v1/screen/prism_157.json)
and one [archived package declaration](../datasets/dependency-lifecycle-v1/prism_157.package.xml#L14).
It works offline. It never imports the target, installs ROS or runs a build.

## What we can establish for Prism 157

The [earlier review](EXTERNAL_ACTIVATION.md) stopped at a call to the
external initializer. The new review ties the import to a declaration
in both Git trees. Line 14 of `package.xml` lists `launch` without a
version. The version near the top of that file belongs to `clingwrap`.
The package declaration alone cannot identify which Python implementation
of `launch.LaunchDescription` would have loaded.

| Step | Evidence in both revisions | Remaining question |
| --- | --- | --- |
| Publication | `clingwrap/launch_builder.py` imports `LaunchDescription` at line 3 and names it as the base at 50. | Which source published the class? |
| Allocation | The fixture constructs `LaunchBuilder` at line 7. | Could the parent or metaclass replace the allocated object? |
| Initialization | Line 55 stores `self` in `_action_list`. Line 56 calls `super().__init__()`. | Could the parent change that field or shadow a method? |
| Later use | Line 57 names `declare_bool_arg`, which names `declare_arg` at 85. Line 80 contains `self._action_list.add_action(...)`. | What object does the field hold then, and which implementation supplies `add_action`? |
| Dispatch | The fixture requests `topic_relay` at line 10. | Does lookup still reach the method that contains the edit? |

The later sites are a reading guide. The checker follows names in the
source and records their positions. It does not assume that execution
reached them or that the original field still points to the instance.
For example, line 80 also constructs a launch argument before invoking
`add_action`. Confirming the parent initializer would leave that work
and other calls to check.

The result remains **withheld**. The [original conditional explanation](FIXTURE_ACTIVATION.md)
still shows how the test could reach `input_topic`. No archived test
was added, removed or reranked.

## Try a case with selected source

```sh
.venv/bin/python -m scripts.evaluate_dependency_lifecycle --examples
.venv/bin/pytest --no-cov tests/test_dependency_lifecycle.py
```

In `export`, inspect `tests["test_palette.py::test_red"]`. The authored
project imports `Surface` from `pigment`. A separate source record
supplies the package initializer and `surface.py`. The checker follows
the explicit re-export, confirms ordinary allocation and inspects three
writes in order. The child stores its own instance in `link`, the parent
writes an integer to `code`, and the child sets `ready`. The fixture
can still call `send`. That method invokes `render`, whose `ink` entry
changes from a parameter bound to `"red"` to the literal `"cyan"`.

| Example | Review outcome | Why |
| --- | --- | --- |
| `module`, `export` | `conditional` | Both selected sources support the changed operand under the recorded assumptions. |
| `missing`, `one-sided` | `withheld` | One or both revisions lack a selected implementation. |
| `field-conflict` | `withheld` | The parent writes to the child's earlier field. |
| `method-shadow` | `withheld` | An instance attribute replaces the requested method. |
| `callback` | `withheld` | The parent passes the instance to an unsupported call. |
| `stale` | `unverified` | The head source changed after its expected hash was recorded. |

A verified record reports what the two source passes could establish.
It can contain no supported operations. `out-of-scope` means the preceding
review did not identify an external base on either side. `unproved` means
both sides passed the lifecycle checks but lacked an aligned edit.

## Where trust enters

The [checker](../scripts/dependency_lifecycle_check.py) first rechecks
the [fixture](FIXTURE_IDENTITY.md), [runner](RUNNER_EVIDENCE.md) and
[external boundary](EXTERNAL_ACTIVATION.md). A caller supplying a dependency
must provide a separate expected record per revision. Each record binds
the side, original runner identity, import root, distribution name, exact
three-part version and a map of source paths to SHA-256 hashes. Paths are
keys in a source map. They never become filesystem requests.

The [producer](../scripts/dependency_lifecycle.py) sees the supplied
text and has no access to the expected bindings. The verifier rejects
missing, altered, swapped and extra material. Matching digests establish
agreement with the supplied expectation. Only an independent record of
the actual environment could establish which provider the runner used.
The [example generator](../scripts/evaluate_dependency_lifecycle.py)
creates synthetic expectations solely for authored controls. The archive
replay supplies none. There is no collection of installed packages.

For a positive result, both sides still assume isolated test entry, standard
file loading and resolution to the specified provider. A result does not
establish whether an assertion fails or a test can safely be skipped.

## Limits of this review

* The [shared rules](../scripts/dependency_lifecycle_contract.py) accept a
  single module or a package initializer with one direct relative
  re-export. Each dependency file is limited to 8 KiB and 512 AST nodes.
  The parent must be a plain class with a `pass` body or one initializer.
  Custom allocation, descriptors, decorators and additional bases stop
  the proof.
* The child uses a single explicit zero-argument `super().__init__()`
  in a simple two-file project package. Both initializers have at most
  16 statements each. The accepted writes use bounded literal values.
  The child can also store the receiver. The review conservatively
  withholds a parent write to a field already set by the child.
* The producer splits the constructor at the handoff. The verifier
  walks the statements in order and inserts the parent's effects at
  the matching call. They independently recover the first invocation
  and changed dictionary value using the preceding binders. The
  diagnostic search follows at most three calls and allows at most
  64 methods, 64 candidate calls and 64 routes. It never creates
  dependency edges.
* The passes share syntax limits, manifest matching and hash formats.
  The local manifest must match the reviewed bytes and the Git blob in
  each verified tree. Only a literal dependency line in this document
  is recognized. No XML schema, processing instruction or entity is
  resolved. The [validation record](VALIDATION.md#dependency-provenance-and-lifecycle-verification)
  describes the checks and coverage limits.

## Source attribution

The unmodified manifest is from Spark-Autonomy/clingwrap under
[Apache-2.0](https://github.com/Spark-Autonomy/clingwrap/blob/6312442cee698b5c790aba698fe2fafff5da0271/LICENSE).
The sealed Prism capture includes the license text in each revision
receipt. [Base manifest](https://github.com/Spark-Autonomy/clingwrap/blob/2225b43eaeafad4fb26d7bc309bfd3f840233335/package.xml#L14)
and [head manifest](https://github.com/Spark-Autonomy/clingwrap/blob/6312442cee698b5c790aba698fe2fafff5da0271/package.xml#L14)
share Git blob `add69956912e32246b0d4c05d4b088dafd83580e`.
