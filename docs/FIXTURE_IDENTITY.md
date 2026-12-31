# Which file does the test request?

Seven tests pass the same name, `test_launch`, to Python's file loader.
Each test supplies a different path. A lookup by that shared name could
give every test the same fixture. A lookup by the graph key would treat
`topic_relays.launch.py` as a file named `launch.py` in a directory named
`topic_relays`. The capture contains no such directory.

## Run the walkthrough

From the repository root, use the development environment and the
[sealed source capture](../datasets/prism-v1/screen/prism_157.json).
The command needs no network, installed target project or saved report.

```sh
.venv/bin/python -m scripts.evaluate_fixture_identity --trace
```

Find `test_topic_relays` in the output for each commit. The following
sites are in `tests/test_static_analysis.py` except for the last row.

| Source line | What the source establishes |
| ---: | --- |
| 174 | The test passes the literal `"topic_relays.launch.py"` to the path helper and its result to the loader helper. |
| 19–20 | The helper uses the test file's parent and the literal directory `fixtures`. |
| 34–36 | The spec receives `test_launch` and that path. A missing spec or loader takes a raising branch. |
| 38–39 | The spec creates a module. Its loader receives that same object. |
| 42 | The helper requests `generate_launch_description()` on that object. |
| 6 | The matching definition is in `tests/fixtures/topic_relays.launch.py`. |

The other six tests bind to six other files. In particular,
`test_included_launch_files` at line 242 asks for `include_test.launch.py`.
The eighth sibling, `include_target.launch.py`, has **no direct request**
among these seven calls. The inventory retains its definition and digest.
An indirect load remains possible.

The result identifies the source behind the request if the test starts,
the standard loader is available and initialization succeeds. A reviewer
following the changed relay code still needs to check the constructor,
receiver and method call inside the fixture. The existing draft miss
stays visible in the [validation record](VALIDATION.md#path-loaded-files-and-fixture-identity-verification).

## How to use the evidence

The extension stays outside the production analyzer. Given a validated
`AnalysisRequest` named `pair`, a local review can use the following code.

```python
from scripts import fixture_identity, fixture_identity_check

receipt = fixture_identity.propose(pair)
result = fixture_identity_check.verify(pair, receipt)
if result["status"] == "path-verified":
    for side, revision in result["revisions"].items():
        for test, request in revision["requests"].items():
            owner = revision["files"][request["path"]]
            print(side, test, request["call"], owner["entry"], owner["definition"])
```

| Result | Permitted interpretation |
| --- | --- |
| `eligible` | Ordinary [layout verification](LAYOUT_ELIGIBILITY.md) passed. No extra path inference ran on this layout. |
| `path-verified` | Both snapshots support the specific file requests. Keep the files outside the ordinary module index. |
| `incompatible` | The original layout problems still apply. The result includes their paths. |
| `unverified` | The input or proof is missing, stale or inconsistent. Discard the proposed links. |

Only the original ordinary layout check can authorize ordinary graph
construction. There is no analysis of a reduced file tree. None of the
new results supplies a recommendation, removal, score or empty queue.

The [producer](../scripts/fixture_identity.py) starts at each test's
first statement, follows the literal through the two helpers and joins
the path from the caller's physical parent. The
[checker](../scripts/fixture_identity_check.py) locates the unique
`exec_module` call first. It traces the object and loader back to the
same spec, reconstructs the path helper and matches each requested leaf
against the physical directory. It rebuilds both sides from source.
The passes share [syntax bounds](../scripts/fixture_identity_syntax.py)
and the entry definition check. They can share an incorrect assumption.

Each side binds the entire source map, including unrequested files.
A request has the test's stable ID, the outer call and literal spans,
and the captured path. Shared builder and loader spans are local to
that revision. A file has a SHA-256 digest of its UTF-8 text, an entry
symbol and a definition span. Lines start at one. Columns are zero-based
UTF-8 byte offsets with exclusive ends. The offline `changes` list
compares request targets by test, retaining the old and new values.
Even a comment can change a file digest. Such a difference alone says
nothing about semantic impact.

## Boundaries and controls

* Both revisions must have only dotted-filename layout issues. The
  supported shape has one test module, two single-argument helpers and
  one adjacent fixture directory. All siblings must have the same
  two-part stem pattern, such as `red.data.py` and `blue.data.py`,
  and a single plain zero-argument entry after optional imports.
  Ordinary competitors, other layout conflicts, ambiguous bindings and
  unverified loader steps keep the original rejection.
* The syntax pass uses the existing limits of 32 files, 150,000
  characters and 30,000 AST nodes per revision. It reads text as data.
  The [historical comparison](../scripts/evaluate_fixture_identity.py)
  also rechecks the captured revisions, file contents and configuration.
* Paths are exact repository-relative POSIX strings. The model assumes
  ordinary `__file__`, `pathlib` and `importlib.util` behavior, a faithful
  source tree and no outside mutation of those bindings. It cannot
  validate runtime search paths, filesystem aliases, external import
  hooks, plugin effects, arbitrary computed paths or execution of the
  requested function.

Run the [controls](../tests/test_fixture_identity.py) and the seven
examples separately from the historical replay.

```sh
.venv/bin/pytest --no-cov tests/test_fixture_identity.py
.venv/bin/python -m scripts.evaluate_fixture_identity --examples
```

In `retargeted`, two tests ask for the blue file in the head. Only
the red test changes target. In `different-object`, the loader receives
another object. Neither side can certify the pair on its own.
