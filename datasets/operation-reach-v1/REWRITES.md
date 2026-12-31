# Rewrites of analyzed changes

A proof should not depend on how a program is spelled. This study takes the 560 historical changes and 15 small
authored ones, rewrites both revisions without changing what they do, and asks the producer again. It also breaks
one premise of a proof at a time. Then the proof has to disappear.

[Receipt](rewrites.json), written by [scenario_rewrite_receipt.py](../../scripts/scenario_rewrite_receipt.py) ·
[Rewrites](../../scripts/scenario_transform.py) · [Reducer](../../scripts/scenario_reduce.py) ·
[Tests](../../tests/test_scenario_transform.py) · [Contract](CONTRACT.md) · [Known limits](LIMITS.md) ·
[Generated scenarios](SCENARIOS.md), a campaign that knows the right answers from a model

<!-- table headline -->

* **Same meaning:** 32,637 of 32,649 answers stay equal. 11 differ and 1 stopped at a limit.
  Each difference is a proof that exists on one side only. No claim turned into its opposite.
* **Broken premise:** 657 of 657 proofs on historical changes and 21 of 21 on authored ones disappear.
* **Added call that surely runs:** 4,215 answers, 0 of them *avoided*.
* **Added call that never runs:** 608 answers, 0 of them *reached* without a named assumption.
* **After other changes:** 3,530 of 3,530 answers are equal, records included.

<!-- end headline -->

Nobody knows the right answer for a historical test. A rewrite therefore compares two answers of the same producer,
and an error that both spellings share stays invisible. Only the broken premises and the added calls have a known
answer. The checkers are not asked, so these counts say nothing about them.

The study reads sources and test names and never a label. All text is parsed and never imported or run. The changes
are development data and the producer was repaired with the help of earlier runs. The counts show that the repairs
hold. They do not measure accuracy.

## Rewrites that keep the meaning

A rewrite edits exact places of the source, in the same way in both revisions. It leaves alone what the third column
names. It refuses when nothing is left to change, when the program looks up names by computed text, or when a
difference between the revisions would vanish.

For each historical change the rewrites run one after the other, on up to six tests that cover every kind of answer.
When the answers before and after the row differ, halving the row finds the rewrite. The 15 authored changes and 21
versions of them with a broken premise go through every rewrite alone.

Two answers are equal when both have the same proofs: reached, reached with a branch set aside, avoided or none. The
reason for a missing proof may change. *Equal* and *Differ* count tests, *Refused* counts changes.

<!-- table families -->

| Rewrite | What changes | What it leaves alone | Equal | Differ | Refused |
| --- | --- | --- | ---: | ---: | ---: |
| `rename_functions` | functions, methods, tests | names that a text, a library or a hook reads | 689 | 0 | 320 |
| `rename_classes` | classes | names that a text, base or decorator reads | 493 | 0 | 430 |
| `rename_variables` | variables, parameters, attributes | keywords of an open signature | 941 | 0 | 258 |
| `rename_modules` | module files | names that also occur in other texts | 1,684 | 0 | 5 |
| `rename_packages` | package folders | the same | 1,140 | 0 | 161 |
| `rename_locals` | local names of each function | names that an inner scope sees | 1,411 | 5 | 144 |
| `respell_imports` | relative and absolute imports | packages with a second, shorter name | 1,372 | 0 | 147 |
| `split_imports` | one statement per imported name |  | 1,451 | 0 | 170 |
| `alias_imports` | imported names get a private alias | names that another file reads | 1,325 | 0 | 136 |
| `qualify_imports` | `from m import n` to `m.n` | names bound twice, modules in a circle | 893 | 0 | 317 |
| `swap_module_alias` | `import a.b as c` to `from a import b as c` | names that `a` binds itself | 886 | 0 | 347 |
| `inert_reexport` | an extra import that nobody reads | code that lists names | 780 | 0 | 350 |
| `change_root` | packages move to `src` or out of it | code that reads paths | 660 | 0 | 183 |
| `insert_helpers` | an unused function, class, constant | code that lists names | 972 | 0 | 242 |
| `insert_statements` | an unused local in each function | code that lists names | 1,707 | 0 | 1 |
| `reorder_definitions` | neighboring functions change places | decorators, evaluated defaults | 1,034 | 0 | 233 |
| `equivalent_literals` | `3` to `(+3)`, `'a'` to `f'a'` | patterns, annotations, `is` | 1,700 | 0 | 2 |
| `pass_by_keyword` | positional arguments get names | calls without one known signature | 1,110 | 0 | 251 |
| `pass_by_position` | leading keywords lose their names | the same | 1,103 | 0 | 262 |
| `outline_test` | the body of the test moves to a helper | tests that read their own frame | 1,288 | 0 | 178 |
| `normal_layout` | one normal layout, no comments |  | 1,713 | 0 | 0 |
| `wrap_bodies` | `try: ... finally: pass` per function |  | 1,707 | 6 | 0 |
| `swap_branches` | `if not c:` with exchanged branches |  | 1,458 | 0 | 97 |
| `add_comments` | a comment before each statement |  | 1,713 | 0 | 0 |
| `break_lines` | each argument on its own line |  | 1,707 | 0 | 6 |
| `shift_columns` | a non-ASCII text before each statement | first statements and imports | 1,700 | 0 | 13 |

<!-- end families -->

The answers that differ:

<!-- table differences -->

| Rewrite | Tests | Changes | Cause |
| --- | ---: | --- | --- |
| `rename_locals` | 5 | `horizon_007`, `horizon_048`, `meridian_232` | [local names](#proofs-that-stay-lost) |
| `wrap_bodies` | 6 | `arg_bencode`, `arg_tokens`, `life_feed`, `prism_257` | [`finally`](#proofs-that-stay-lost) |

<!-- end differences -->

In each of them the proof exists on one side and is missing on the other, so no claim is wrong. The causes are
explained [below](#proofs-that-stay-lost).

## Mutations that break one premise

A mutation makes one premise of a found proof false, on up to six tests of a historical change. The first five need an
avoided test. The first four of them also need a test of the same file that reaches the change and that can be called
without the runner. The last two need a test whose own body reaches the change.

<!-- table mutations -->

| Mutation | What it does | Proofs | Gone | Refused |
| --- | --- | ---: | ---: | ---: |
| `hidden_call` | the test also calls a second test that reaches the change | 58 | 58 | 20 |
| `added_autouse` | a new automatic fixture calls that test | 34 | 34 | 44 |
| `eager_default` | a default calls it while the module is collected | 34 | 34 | 44 |
| `nearer_fixture` | the module gets a fixture of the requested name that calls it | 0 | 0 | 78 |
| `read_changed_name` | the test reads a module name whose definition changed | 5 | 5 | 0 |
| `early_return` | the test returns before its first statement | 401 | 401 | 0 |
| `replaced_names` | every project name in the test is replaced before its use | 125 | 125 | 276 |

<!-- end mutations -->

`nearer_fixture` found no place among the chosen tests. Few tests are avoided, ask for a fixture and share a file with a
suitable second test. A search over all 4,365 tests found three, all in `horizon_339`, and each proof was gone.

The authored changes state their premises by name. In each of these versions only that premise is false, and the proof
has to be gone:

<!-- table premises -->

* no automatic fixture runs the change
* no called sibling reads the changed name
* no default evaluates the change
* no nearer configuration owns the fixture
* no nearer method hides the changed one
* no second call reaches the edit
* nothing replaces the callable between capture and use
* nothing runs after the patch ends
* nothing runs before the patch is active
* one row takes the branch
* the coroutine is awaited
* the exception matches the policy
* the first call takes the exit
* the generator is consumed
* the handler matches the exception
* the key is present
* the loop has an iteration
* the replacement precedes the call
* the test does not request the fixture
* the wrapped function fails
* the wrapper is called

<!-- end premises -->

## Added calls at known places

Here the study adds a call to the head of a change and lets the two revisions differ in the called function only. The
tests are taken to pass, as the contract does.

* The end of a test and the start of a fixture that the test names always run. *Avoided* would be wrong.
* The end of a block that has to raise never runs. *Reached* would be wrong. A proof may assume that an outside
  operation succeeds, and that operation may be the one that raises. Such proofs have a column of their own.

<!-- table probes -->

| Probe | Place of the call | Reached | Under an assumption | Avoided | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| `final_call` | last statement of a test that cannot end earlier | 2,025 | 0 | 0 | 1,991 |
| `fixture_call` | first statement of a fixture that the test names | 195 | 0 | 0 | 4 |
| `blocked_call` | last statement inside `pytest.raises` or `assertRaises` | 0 | 20 | 90 | 498 |

<!-- end probes -->

Tests that may end early are left out, by `return`, `yield`, a skip or a mark.

## The same change after others

One process analyzes many changes. Each has to get the same proofs as when it runs alone. So every tenth change runs
alone in a new process, then in a group of eight in one process, and once more in the reverse order. Outcomes, reasons,
assumptions and records have to be equal.

Each group also holds two authored changes. The tests of one try to alter what every program shares, such as `int`,
`dict`, `os.path` or `unittest.TestCase`. They set, delete and patch attributes and register classes. The tests of the
other look for exactly these traces.

This check was added after such a defect had been found another way. The producer before that repair kept attributes
that a program had tried to set on a builtin class. In this check it says of 12 tests that they reach the change,
although they avoid it, for example behind `if hasattr(int, "mark"):`. The tables of builtin classes are read-only now.
No answer on the 560 changes had depended on it.

## Found, reduced, repaired

The [reducer](../../scripts/scenario_reduce.py) deletes files, definitions, statements, branches, arguments and rows and
shortens names and literals. It keeps a step only if the finding survives and both revisions still parse. The bytes
count both revisions.

| | Finding | Brought up by | Change | Bytes before | After |
| ---: | --- | --- | --- | ---: | ---: |
| 1 | wrong avoidance | `respell_imports` | `life_hub` | 499,136 | 410 |
| 2 | wrong avoidance | `eager_default` | `sem_pyyed` | 47,595 | 1,494 |
| 3 | wrong reach | internal error | `life_fields` | 69,631 | 490 |
| 4 | lost avoidance | internal error | `sem_task` | 73,235 | 224 |
| 5 | lost avoidance | `wrap_bodies` | `life_feed` | 86,315 | 320 |
| | | | `arg_tokens` | 91,924 | 352 |
| | | | `prism_257` | 75,368 | 410 |
| 6 | lost avoidance | `rename_locals` | `horizon_048` | 43,352 | 387 |
| | | | `horizon_007` | 74,883 | 544 |
| | | | `meridian_232` | 45,199 | 955 |
| | | | `life_epoch` | 142,863 | 990 |

Row 2 stopped at its budget of 1,500 trials. Rows 1 to 4 are repaired. Each was written again by hand with unrelated
names, and that program is the regression test in [test_operation_rewrites.py](../../tests/test_operation_rewrites.py),
under the title in italics:

1. `from .low import cut` succeeded in a module that belongs to no package, so the handler with the changed import never
   ran. Now the import raises ImportError and the change is reached. *Relative import in a module without a package.*
2. A default ran the changed `raise` while a module was loading, and nobody recorded it. Now such a test gets no claim.
   *Default that a module evaluates while it loads.*
3. `setattr(target, field.name, value)` counted as a write to one fixed name. Outside code received this function
   together with a module, and the producer took the module as unchanged. Now only a literal text is a fixed name. The
   reach checker had refused the claim. In a class for outside code the same slip was the internal error. Two tests,
   *attribute name that an object holds*.
4. `print(info)` for the result of `pytest.raises` was an internal error. Now its text is unknown and the avoidance is
   proved. *Printed exception info.*

The runs also led to more authored programs around each finding, and those brought up the rest. All are repaired except
for rare operations of the last row, which [LIMITS.md](LIMITS.md) lists:

| Finding | What was wrong | Regression test |
| --- | --- | --- |
| wrong avoidance | a call in an annotation never ran | *call in an annotation*, *of an attribute* |
| wrong avoidance | `__subclasshook__` of a project class never ran | *subclass hook* |
| wrong reach | `import yaml` succeeded after the test had blocked it | *module table* (two), *import function* |
| wrong reach | a name kept its value after an unusual replacement | *name replaced* (three), *code object* |
| wrong reach | `list.index` called `__eq__` of the identical object | *identity before equality* |
| wrong reach | a lookup, removal or store that fails had passed | *missing key*, *removal*, *text as the index* |
| internal error | another test gives a class to outside code | *class that another test gives to outside code* |
| both kinds | wrong values of operations on constants | `FACTS`, `RAISING` in [test_operation_rules.py][rules] |

[rules]: ../../tests/test_operation_rules.py

For the last row the producer was compared with Python 3.12 itself. A script of the study evaluated plain constant
expressions that were written for this purpose, such as `[1, 2].sort(key=1)`, and then asked the producer about their
text. No captured and no generated program ran.

19 of the 20 programs in `test_operation_rewrites.py` fail on at least one of 13 saved earlier versions of the
producer, and none fails on the final one. The version with the error about a class that another test gives away was
not saved. [test_operation_constructs.py](../../tests/test_operation_constructs.py) adds 381 ways to run a changed call,
which must never be avoided, and 183 ways to leave it out, which must never be reached.

**What the repairs cost.** The last two repairs, row 3 and the builtin classes, cost no proof on the 560 changes.
Three reach records of one change name one more assumption. For earlier repairs nobody counted the proofs one by one.

### Proofs that stay lost

Rows 5 and 6 make the producer too careful. They cost proofs and cannot produce a claim, so they were left alone when
the producer was frozen.

**Local names.** Code that outside callers can reach is judged by the names that it mentions, and a local variable
counts as a definition of its name for the whole project. Here nothing calls `work`, and the test avoids the change.
The producer still follows `data` from `load` to the local in `work`. With any other name for the local the proof
succeeds:

```python
def load(box):
    return box.data

def work():
    data = touched  # the changed function
    return data

def test_it():
    outside.run(load)
```

**`finally` without a handler.** A failure inside `try: ... finally: pass` is followed as if something could catch it.
The text of a failed assertion then counts, and with it every `__repr__` that an outside object may have. The same body
without the `try` is avoided:

```python
class Box:
    def __repr__(self):
        return str(touched())  # the changed function

def test_it():
    try:
        assert outside.load()
    finally:
        pass
```

## Limits

* The wrong claims in [LIMITS.md](LIMITS.md) remain after the freeze. Two spellings of one program share them, so this
  study does not show them. The [generated scenarios](SCENARIOS.md) show some.
* In a row, two rewrites with opposite effects can hide a difference. The one pair that undoes itself, keywords and
  positions, is judged in between. `--each` runs every rewrite alone and takes several times as long.
* The preconditions are syntactic. Two early versions were too weak and changed the program: imports inside a circle,
  and a package that the tests load under a shorter name. The rewrites leave both alone now.
* A refusal is no evidence. The last column of the first table shows how often a rewrite was not tried.
* The first table covers up to six tests per change and not all of them.
* In an earlier run the wording of a missing proof followed the order of a set. With hash seed 73 instead of 11, 18 of
  4,365 tests named another reason, and all proofs and records were equal. The engine sorts these sets now. The study
  still fixes the seed.

## Commands

| Command | What it does | Time |
| --- | --- | --- |
| `python -m scripts.scenario_transform --smoke` | the authored and 12 historical changes | under a minute |
| `python -m scripts.scenario_transform --full --jobs 4` | all changes, four processes | 14 to 17 minutes |
| `python -m scripts.scenario_rewrite_receipt --write` | renews the receipt and the tables | a second |
| `python -m scripts.scenario_rewrite_receipt` | compares report, receipt, page and code | a second |
| `make test-scenarios` | the tests, together with those of the generated scenarios | about a minute |

The times are from a shared machine with five fast cores. With `--parts DIR` a stopped run goes on where it was. The
full run writes `reports/scenario_transform.json` with both programs of every finding. This shrinks one of them, usually
within a few minutes:

```sh
.venv/bin/python -m scripts.scenario_reduce CASE TEST_ID --predicate differs:rename_locals \
  --report reports/scenario_transform.json
```

A run exits with 1 after a wrong claim, an internal error, another answer in another order, a rewrite that broke the
syntax or a change of the code while it ran. Lost proofs alone are listed and exit with 0.
