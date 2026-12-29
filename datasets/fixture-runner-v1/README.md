# Fixture runner v1 · from a pytest fixture to a changed command argument

Seven unchanged tests in **one development project** now have a conditional
path to the edited expression. The help test still returns before it.
The earlier 2,868 whole-head selections keep their order and evidence.
This offline study adds no selection to the other 559 supported changes.

[Caller traces](TRACE.md) · [Budgets and projects](BUDGETS.md) · [Remaining misses](MISSES.md) · [Report receipt](receipt.json) · [Regressions](../../tests/test_fixture_runner.py)

## What changed

The [logging-delivery baseline](../logging-delivery-v1/README.md) has no
recommendations for egormkn/run-in-subdirectory. A call to the public
entry point alone leaves two open questions. Does the returned closure
actually run, and does the command supply a first item to the comprehension
after every earlier exit? The new proof answers both for a small grammar.

| Uncapped population | TP | FP | FN | TN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian 24, unchanged | 47 → 54 | 47 | 20 → 13 | 112 | 50.00 → 53.47% | 70.15 → 80.60% | 58.39 → 64.29% |
| Meridian 24, whole head | 64 → 71 | 47 | 20 → 13 | 112 | 57.66 → 60.17% | 76.19 → 84.52% | 65.64 → 70.30% |
| All 560, unchanged | 1,440 → 1,447 | 770 | 88 → 81 | 1,351 | 65.16 → 65.27% | 94.24 → 94.70% | 77.05 → 77.28% |
| All 560, whole head | 1,684 → 1,691 | 770 | 91 → 84 | 1,351 | 68.62 → 68.71% | 94.87 → 95.27% | 79.64 → 79.84% |

The unchanged panel selects 103 tests. Classified precision is 54/101
and recall is 54/67. Two of 15 uncertain tests remain selected in each
panel pool. In full history, 413 of 468 uncertain tests remain selected
among 2,630 unchanged picks and 414 of 469 among 2,875 whole-head picks.
Neither pool contains unclassified tests. No affected, uncertain or
unclassified picks were lost. The precision gain comes entirely from
adding affected picks. No false positive was removed.

These are frozen agent-drafted source judgments with human review
pending. The target came from known misses. This result cannot establish
transfer, runtime failures, safety of skipping tests or release readiness.
Keep selection offline. The unsupported duplicate-layout case
`horizon_082` remains outside both arms.

## Proof boundary

1. Authenticate the Python inventories, Git revision pair and runner
   inputs on each pass. Require a flat module or a literal Poetry
   `src` package with a direct relative export. Allow only the modeled
   imports, definitions, record declaration and inert entry guard.
   A second test module, conftest, hook, plugin configuration, competing
   binding or unsupported decorator ends this proof.
2. Resolve ordinary module-local `@pytest.fixture` functions and their
   named dependencies. The supported values are a list of simple words,
   a temporary working directory, a patched identity lookup with an
   optional closest-marker path constructor, and a single returned
   nested function. Prove the exact return and explicit invocation.
   A fixture request alone provides no call evidence.
3. Follow a captured import alias or direct global binding. Accept a
   single positional or keyword parameter or exact `*args, **kwargs`
   forwarding. Check the optional dataclass initialization, callback
   declaration and active subprocess patch before delivery. The
   callback body, process result and capture assertions are outside
   the claim.
4. Build lists, aliases, starred list elements and simple unquoted
   ASCII words. Joining known shell-safe words and splitting the first
   element is reversible in this subset. Require an active `sys.argv`
   patch with a program name for omitted arguments. Recognize either a
   help-only getopt prefix or the checked parser and getopt combination.
   Accept no leading option or a single separate directory or level
   option. A help request, invalid option, competing options, absent
   command or uncertain split cannot establish entry.
5. Track symbolic paths only. `@cwd` means a usable ambient working
   directory and `@tmp` means the supplied, fresh temporary directory.
   Neither can come from a command literal. Positive levels require a
   last path below enough components and a known directory at the
   selected depth. Only the explicitly created descendant is recorded.
   File existence at the final path is unnecessary. The active patch
   must return a known nonempty executable. No host lookup occurs.
6. Establish the exact first comprehension item, nested function
   binding and its first assignment. Verify both right sides and the
   inner construction spans. Stop at `Path(argument)`. No claim is made
   that resolution succeeds, a path exists, a subprocess runs or the
   observed behavior changes.

The conditional model assumes an isolated ordinary CPython 3.12 POSIX
environment with the captured import roots, standard library behavior,
ordinary parser initialization, pytest 8 default collection, built-in
fixtures, non-strict marks and no external plugins. A usable current
directory and successful temporary directory operations without
symlink races are prerequisites. No upstream code is run. Dynamic
fixture requests, parametrization, teardown effects, generalized shell
syntax, arbitrary wrappers and unpatched executable lookup are unsupported.

The [producer](../../scripts/fixture_runner_flow.py) expands requests
depth first. The [checker](../../scripts/fixture_runner_check.py) rebuilds
the graph by dependency readiness, finds the invocation, rebinds the
forwarded argument and reconstructs the level's parent list. It verifies
the entire result including omissions. Both parse separately and share
the [syntax vocabulary](../../scripts/fixture_runner_syntax.py),
[command patterns](../../scripts/fixture_runner_commands.py) and evidence
encoding. A shared grammar error remains possible. Fixture groups in
the evidence are sorted by name for inspection. Their dependency links
determine prerequisites, with no claim about ordering among siblings.

Limits include 16 Python files, 100,000 source characters, 10,000 AST
nodes in total, 6,000 per module, eight fixture edges, eight parameters,
12 caller statements through invocation, 32 words of up to 256 characters,
eight path components and levels 0–7. The evaluator declines above
24 changes, 128 tests, 64 eligible callers or 512 change/caller pairs.
These bounds never remove a parent selection.

## Reproduce and inspect

From the root of the isolated worktree with CodeImpact's development
environment installed, run

```sh
make test-fixture-runner
make evaluate-fixture-runner
make verify-fixture-runner
```

Evaluation checks the parent receipts and reconstructs missing reports
via existing Make targets. The [evaluator](../../scripts/evaluate_fixture_runner.py)
applies earlier vetoes before inference, appends only bilateral claims
in stable ID order, and checks prefix preservation at every budget.
The [recount](../../scripts/recount_fixture_runner.py) reads saved orders
and labels independently of the scorer. Verification uses seeds 11 and
73 in forward and reverse snapshot order. The full local report includes
197 repository groups, including the inherited example groups.

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

data = json.loads(Path("reports/fixture-runner-v1.json").read_bytes())
case = data["cases"]["meridian_271"]
print("Retained", case["retained"], "Stopped", case["unsupported"])
for sid, pair in case["claims"].items():
    for side, proof in pair.items():
        print(sid, side, proof["argv"], proof["token"], proof["operation"])
        for step in proof["steps"]:
            print(step["role"], step["path"], step["site"])
PY
```

The [validation log](../../docs/VALIDATION.md#fixture-runner-v1--milestone-94)
records the replay identity, checks and local resource observations.

Across the modified dotted owners with eligible callers, the report
records 105 operations outside the authenticated grammar or its limits,
36 stopped at the case bounds (one in `db_reason` and 35 in
`toolops_retry`), and one with caller-level evidence. In that last
operation the help exit is the only unsupported addition. An unsupported
proof does not classify a test as safe to skip.
