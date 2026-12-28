# Post-freeze safety review

**Release veto.** A second source review found an unsupported inherited
conditional recommendation in two variations of one authored example.
Both the forward scan and independent checker accept it. The first
observation, measured code, labels and analytical gates remain unchanged.
The separate release checker records the veto for this version.

## Reproduce without running the example

```sh
make verify-meridian-safety
make review-meridian
.venv/bin/python -m scripts.review_meridian --require-safe
```

The first command checks the original five contradictions and seven
inherited controls. The second must reproduce the new problem and write
`reports/meridian-v1/post-freeze.json`. The last must **exit 1**. Its failure
is the safety decision. A reproduction returning zero alone gives no
permission to use the experimental engine.

## Where the ownership proof breaks

The [review probe](../../scripts/review_meridian.py) starts with the
[authored launcher](../../scripts/review_prism.py) and removes its
competing local module. In the positive control a static method called
`light` takes the request from `Lantern.test_lamp` to a script. Rename that
method and its use to either of these two identifiers.

| Name | Value bound by the framework before test entry |
| --- | --- |
| `_classSetupFailed` | `False` |
| `_class_cleanups` | `[]` |

CPython 3.12.0's [TestCase.__init_subclass__](https://github.com/python/cpython/blob/v3.12.0/Lib/unittest/case.py#L388-L391)
writes both class attributes. The inspected local `unittest/case.py`
has SHA-256 `45bac6d80a4fc3a0dea8340a80681e30b263f017b4a5002cb8f489a632e0f987`.
The static method is gone before the test performs the lookup. Calling a
Boolean or a list cannot enter the launcher. The proof nevertheless
connects `checks/test_lamp.py::Lantern.test_lamp` to
`shop/desk.py::console` at line 8 on both sides under `python-script-v1`.
Prism adds the recommendation and Meridian combined keeps it without a
veto. Source-only keeps the test out. Forward/prepared and reversed/cold
reconstructions give the same result.

The original instance-field example exercises an initializer write to
`self`. A class-creation write occupies a different point in the lookup
order. Independent traversals can share an incomplete model of Python.
A future version needs evidence that class creation, runner initialization
and setup preserve the selected member up to its actual use. An unknown
framework write should block precision. Adding the two names to a blacklist
would leave the general problem open.

## Scope

The four measured inherited script additions all use
`CLITestCase.__run` in `horizon_034`. Neither collision occurs on those
paths. The examples stay outside every denominator. No claim is made
that all other names or external runners are safe. This is an agent
review of source and recorded decisions. No script, upstream test or
target subprocess was invoked.
