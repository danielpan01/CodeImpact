# Does the fixture reach the edited expression?

A test requests a file, the file creates a builder, and the builder
defines a nested function. That function has two call sites. Which one
can explain why the test deserves review?

## Try the trace

From the repository root with the development environment installed, run

```sh
.venv/bin/python -m scripts.evaluate_fixture_activation --trace
```

This command reads the [sealed Prism capture](../datasets/prism-v1/screen/prism_157.json).
It needs no network, ROS installation or saved Meridian report.
The recorded sources remain data.

The [file identity check](FIXTURE_IDENTITY.md) found seven direct
requests and eight files. This follow-up finds one **conditional**
route from `test_topic_relays` to a changed expression in both
revisions. The table follows the order of execution under the stated
assumptions. Lines after the first two rows refer to
`clingwrap/launch_builder.py`.

| Step | Base line | Head line | Source evidence |
| --- | ---: | ---: | --- |
| Request | 174 | 174 | In `tests/test_static_analysis.py`, the path reaches the loader at 39 and the entry call at 42. |
| Construct and call | 7, 10 | 7, 10 | In `tests/fixtures/topic_relays.launch.py`, the same local receives a fresh `LaunchBuilder` and calls `topic_relay`. |
| Bind | 276 | 276 | The first call binds `from_` to `"/input/camera"`, `to` to `"/output/camera"` and `lazy` to `True`. |
| Define | 288 | 288 | The method creates the `create_node` closure. Its body has yet to run. |
| Choose a branch | 296 | 304 | The context property reads the initial `None` value. The true-branch call at 297 or 305 is skipped. |
| Enter | 299 | 307 | The context manager sets up an empty container and suspends at line 204. |
| Invoke | 300 | 308 | The body of the `with` statement calls the closure. |
| Read | 293 | 294 | While building the `parameters` dictionary, `input_topic` reads the parameter in the base and the literal `"in"` in the head. |

This is an argument evaluation inside the closure. It precedes entry
into `composable_node`. The evidence ends there. It makes no prediction
about what a ROS node would do, the outcome of an assertion or whether
the test fails. The later throttle and second relay calls would each
require their own analysis of the intervening operations.

## What the two passes check

The [producer](../scripts/fixture_activation.py) follows each literal
request to its own fixture. It resolves the imported package, explicit
class export, first construction and first use of the fresh receiver.
It uses the [argument binder](CALL_BINDING.md) to retain the declaration,
argument sources and default values. It then enumerates dictionary
operands in order in each revision.

The [checker](../scripts/fixture_activation_check.py) reopens both
source maps. It works from the method receiver back to the assignment
and import, reconstructs the arguments separately, and checks the
invocation inside the selected suite. It aligns dictionary keys and
compares the syntax of successive values. The first different value
must have the same lexical owner and key in both revisions. A literal
or bound parameter is required. Source spans use one-based lines and
zero-based UTF-8 byte columns with exclusive ends.

Both passes use the same [scope and assumptions](../scripts/fixture_activation_contract.py).
They share the earlier file verifier, syntax limits and review of
external initialization. Agreement cannot establish that a shared
assumption holds at runtime. The [runner checks](RUNNER_EVIDENCE.md)
bind each proposed claim to its test and both captured revisions.
Verification also reconstructs the candidate set, so dropping a claim
or supplying a fresh link to altered evidence fails the comparison.

## Scope of the conditional result

* The review requires an unchanged test file and stable fixture
  inventory, at most 32 requests and the preceding [syntax limits](FIXTURE_IDENTITY.md#boundaries-and-controls).
  It assumes isolated test entry and ordinary file loading. It accepts
  empty supplemental settings or the reviewed formatter configuration.
* The small structural case accepts a passive two-file package with
  a direct export, implicit construction and one ordinary method.
  The method defines a zero-argument closure and returns its call.
  The closure returns a dictionary. A test using this pattern needs
  no application-specific source digest.
* The ROS case uses two reviewed source digests. Each covers the
  complete provider inventory after replacing exactly the candidate
  dictionary's source span with `{}`. The other method and the new
  remappings remain covered. The dictionary itself is checked from
  source, including key order, duplicates, earlier operands and
  bindings. There are at most 16 entries. A different constructor,
  package export, tracker, guard, context manager or unrelated
  provider edit requires a new review.
* For this capture, the constructor leaves the class's container
  default intact and creates a fresh tracking object. The tracker's
  namespace stack starts empty. Recording the relay appends a record
  without entering a container. The initial container guard passes,
  and its tracker accepts the first entry before the yield. This
  reasoning depends on the reviewed source, ordinary standard library
  behavior, successful ROS imports, normal external call returns and
  an external base that preserves tracked state and method lookup.

## Inspect the controls

```sh
.venv/bin/python -m scripts.evaluate_fixture_activation --examples
.venv/bin/pytest --no-cov tests/test_fixture_activation.py
```

In `activated`, the red test calls the closure on its own receiver.
In `declared-only`, the head returns the function object without
invoking it. The remaining controls change the receiver, reject the
arguments, preserve the expression or switch the requested file.

A `verified` result holds conditional candidates and a list of unproved
tests. A `no-proof` result means that the supported search found no
bilateral witness. Missing prerequisites or disagreement produce
`unverified`. None of these results authorizes a withdrawal or changes
the ordinary layout decision. The [validation record](VALIDATION.md#fixture-activation-and-operation-evidence-verification)
keeps the inherited orders separate from this experiment.
