# Protection resolution v1 · contract

[Study](README.md) · [Proof contract](../operation-reach-v1/CONTRACT.md) ·
[Metaclass extension](../metaclass-flow-v1/CONTRACT.md) · [Runner settings](../path-closure-v1/SETTINGS.md)

This text was fixed on December 30, 2026, before the new method was measured. The parts marked as additions in sections 5
and 6 came after the first draft run, because an adversary had found programs in which the first text withdraws a test
that can reach the change. The first draft withdrew ten tests, all labeled unaffected. The additions only keep more.

The diagnostic arm `protected-cuts` of milestone 96 was already known: 29 protected tests of the history have a proof and
supported settings, and none of them has the label affected. The stops of the older policy in the one project that can
qualify were known as well. So the history cannot confirm these rules. It can only show harm.

## 1. The question

An older study decided to keep a test, and every later study respected that. The test stays selected although a
checked proof shows that it finishes without the change. When may the later proof win?

Only when the older study kept the test because it could not read the runner configuration, and when every part of that
doubt is settled now. An older study that kept a test for any other reason stays in force.

## 2. Inputs

A decision is about one unchanged test of one change. It reads nothing but this.

| Input | Content |
| --- | --- |
| `base`, `head` | Captured Python files of each revision, text by path |
| `capture` | `dict(base=..., head=...)`. Each side is `None` or `dict(texts=..., tree=...)`: the captured root files with the Python files of the root folder, and the complete Git tree listing |
| `levels` | The saved decisions of the older studies by study name, see section 3 |
| `test` | Stable test ID, `path.py::Class.name` or `path.py::name` |
| `claims` | `dict(sealed=..., extended=...)`. What milestones 95 to 97 and the method of milestone 98 say about the test |

A claim is `dict(record=<record or None>, open=[[obligation, reason], ...])`. A claim whose checker did not confirm the
record also has `refused=<reason>`. Labels, project names, case names and counts are never an input.

## 3. Reasons of older studies

`levels` maps `meridian`, `prism`, `horizon`, `atlas`, `safe-runner` and `lifecycle` to a mapping. Any other name is an
error. Each mapping can hold these keys. A missing key is empty.

* `decisions` and `lifecycle`: rows by test ID with `action`, `kind` and `reason`. Rows below the key `lifecycle` belong
  to the lifecycle study, whatever level holds them. A row with the action `retain` protects the test. A row with
  `restore` is a refused withdrawal and protects it too, whatever its kind. `remove` and `exclude` are withdrawals.
* `vetoes`: a list, or a mapping with test IDs as keys. The IDs in it are protected.
* `prior_exclusions`: pairs of a reference and a test ID. The test is protected.

Every protection belongs to exactly one category. The first match counts.

| Category | Study and kind | Reason |
| --- | --- | --- |
| `runner configuration` | `safe-runner`, `configuration` | any |
| `runner configuration` | `lifecycle`, `dependencies` | exactly `Unverified test runner configuration` |
| `resource exhaustion` | any | contains `limit` in any letter case |
| `collection` | `lifecycle`, `driver` | any |
| `fixtures` | any | contains `fixture` in any letter case |
| `callbacks` | any | contains `callback`, `deferred`, `enclosure`, `Wrapper` or `delivery` |
| `imports` | any | contains `import`, `External test dependency` or `Competing provider` |
| `ambiguous binding` | any | contains `binding`, `singleton` or `one-sided` |
| `dynamic behavior` | any | contains `Dynamic`, `external stream`, `Nonliteral` or `annotation` |
| `unmatched change` | any | contains `Unmatched`, `unmatched`, `Changed signature` or `Independent source change` |
| `withdrawal refused` | a veto, a prior exclusion or the action `restore` | |
| `unclassified` | anything else | |

A test can be reconsidered when it has at least one protection and **all** of them are `runner configuration`. One
protection of any other category keeps the test, also when the proof seems to answer it.

## 4. Every stop of the older configuration policy

[`safeconfig_policy.py`](../../scripts/safeconfig_policy.py) made the `safe-runner` decisions. It saved the first
problem of each revision and stopped there. Later problems of the same files were never recorded. A decision therefore
derives **all** stops of that policy for both revisions, and each one has to be settled by one of these rules. A stop
that no rule settles keeps the test.

| Rule | Stops | Settled when |
| --- | --- | --- |
| `text` | Any stop about the text, the size, a section or an option of a root file with the name `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini` or `setup.cfg`, and `Competing runner configurations` | The settings hold by section 5 |
| `extension` | `Unverified runner extension` at a `conftest.py` | That file is plain, see below, in both revisions |
| `binding` | `Unverified runner binding` at a file | The file is no test module, no `__init__.py` above one, no `conftest.py` and no file of the root folder. No record of section 6 lists it below `loaded`. Every word that stops the policy there stands inside the body of a function |
| none | The tree listing, the Git mode, missing or detached text, a limit of files, characters or nodes, a nested configuration file, a file or folder with the name `pytest` or `_pytest`, a star import, a write, `raise`, `assert`, `lambda`, `skip` and the like while a test module is collected or in its setup methods, the name or the folder of the test file | never |

A **plain** `conftest.py` holds nothing but these statements at its top level: a docstring, `import` and `from` imports
without a star, and functions. A function has no decorator, or one that is `pytest.fixture` or `fixture` imported from
`pytest`, bare or called with constant `scope`, `name`, `params` or `ids`. `autouse` is not plain, whatever its value.
No name in the file, no string and no attribute starts with `pytest_` or `collect_ignore` or is one of the words that
stop the policy (`RUNNER_MUTATION` and `modules`). Parameter defaults and annotations are constants or names. Every
`conftest.py` of the snapshot has to be plain, wherever it stands. The proof of section 6 still follows its fixtures.

The first stop of each revision has to be the recorded one. If the saved reason of `safe-runner` cannot be derived again
from the source, the provenance is unclear and the test stays.

## 5. The settings

* Both sides of `capture` are there, the tree listing is complete, and every captured text matches its blob.
* The [settings contract](../path-closure-v1/SETTINGS.md#what-is-supported) gives the status `supported`: every relevant
  setting is understood and equal in both revisions. `missing`, `unsupported` and `changed` keep the test.
* The proofs follow pytest without options. So no setting may change how a test is imported or started: no
  `--import-mode`, no `pythonpath`, no `-p`, no `asyncio_mode` and no loop scope. This is stricter than milestone 96.
* The path, the classes and the function of the test match `python_files`, `python_classes` and `python_functions` in
  both revisions. Without a setting these are `test_*.py` and `*_test.py`, `Test` and `test`. A class that derives from
  `unittest.TestCase` needs no matching name. A name that cannot be judged keeps the test.
* No assumption of the record names a package that the project may provide itself.
* `norecursedirs` has no pattern with a slash, and no pattern matches a folder above the test. (Addition.)
* The decision is about the plain command `pytest` in the root folder. No captured root file that is not Python may
  describe another start of the tests. It holds none of `PYTEST_`, `PYTHONPATH`, `--import-mode`, `--rootdir`,
  `--confcutdir`, `--override-ini`, `--pyargs`, `--cov`, the separate options `-p`, `-c` and `-o`, and in any letter case none of
  the words `tox`, `testenv`, `nox`, `poe`, `taskipy`, `pixi`, `hatch.env`, `hatch.envs` and `pdm.scripts`. (Addition.)
  The text of CI workflows and of a Makefile is not captured. What they start remains an assumption.
* No entry of either tree has a file name that matches `test*.txt`. pytest runs such a file as a doctest without any
  setting. (Addition.)

## 6. The proof

* Both claims have a record with `claim` equal to `avoid` for this test, and neither one has `refused` or an open
  obligation.
* Each record names the digests of both snapshots.
* The checker of milestone 96 accepts the sealed record, and the corrected checker of milestone 98 accepts the record of
  the extended method. Both are asked again. A saved verdict is no evidence.
* A reach record of any method about this test keeps it, also one that a checker refused.
* A search that stopped with an internal error keeps the test, even when the other search has a proof. Nobody knows what
  the stopped search would have found. PR 187 has the same rule for the evaluator of milestone 96.

### Hidden starts and names (addition)

The adversary found two more ways in which the proofs miss code. Both conditions hold in both revisions.

* No `__init__.py` above the test file, no `conftest.py` and not the test file itself binds the name `setup`,
  `teardown`, `setup_package` or `teardown_package` as a function at any depth. Older versions of pytest call them.
* A module has one possible file. For every Python file that a record lists below `loaded`, no other captured path of the
  same revision equals it after some leading folders of one of the two are removed. `shop/till.py` and
  `core/shop/till.py` are such a pair, because a package setting can move the import root. A `conftest.py`, a
  `setup.py` and an `__init__.py` of the root folder do not count as the shorter path of a pair.

### Other files of the same run (addition)

The proofs of the earlier milestones assume that other test files leave captured modules as they found them. An older
study that kept a test had no such assumption, so a withdrawal may not lean on it either. pytest imports every test
module, every `__init__.py` above one and every `conftest.py` before the first test, and all tests share one process. So
these two conditions hold in both revisions.

* The file of the test is the only test module. No other captured Python file has the name of a test file (`test_*.py`,
  `*_test.py` or `test.py`) or matches the configured `python_files`.
* Both records list every `__init__.py` above the test file and every `conftest.py` below `loaded`, so the proof ran
  them.

A diagnosis outside the rule leaves this section out. It shows what would happen if other test files changed nothing. No
withdrawal rests on it.

State that other tests of the same file leave behind is part of the proof already. What an installed package keeps
remains an assumption, as in all proofs of this line.

## 7. The decision

The producer [`protection_resolution.py`](../../scripts/protection_resolution.py) proposes. The checker
[`protection_check.py`](../../scripts/protection_check.py) starts again from the inputs of section 2. It gets no verdict,
category, eligibility or status from the producer. It may accept less than this contract allows and never more.

| Function | Result |
| --- | --- |
| `protection_resolution.decide(base, head, capture, levels, test, claims)` | `dict(eligible=bool, protections=[...], obligations=[[name, state, detail], ...])` in a fixed order. `eligible` is true when every obligation is `settled` |
| `protection_check.check(base, head, capture, levels, test, claims)` | `None` when it confirms the withdrawal. Otherwise one string that starts with `refused: ` or `undecided: ` |

A test leaves the order only when `eligible` is true and `check` returns `None`. An exception, a malformed input, a
limit or a disagreement keeps it with its place, category and evidence. Such an end is counted and never hidden.

## 8. What stays the same

The new order is the combined order of milestone 98 without the withdrawn tests. No other test moves. No test is added.
Edited tests are never asked. The shipped analyzer, its scores and all sealed studies stay as they are.

## 9. When the method can be recommended

All of these have to hold on the history and on Vantage: no affected or uncertain test is withdrawn, no budget of any
change has fewer affected picks, every withdrawal has a confirmed proof and settled obligations, no result depends on
the hash seed, the order of the files or the number of workers, and unaffected tests leave in at least two independent
projects. A gain in one project is a lead and no result.
