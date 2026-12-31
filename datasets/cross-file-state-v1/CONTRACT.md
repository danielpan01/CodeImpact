# Cross-file state v1 · contract

[Proof contract](../operation-reach-v1/CONTRACT.md) · [Metaclass extension](../metaclass-flow-v1/CONTRACT.md) ·
[Protection resolution](../protection-resolution-v1/CONTRACT.md) · [Runner settings](../path-closure-v1/SETTINGS.md)

This text was fixed on December 30, 2026, before the new method decided about any test. Known at that time: the 82
decisions of milestone 98 that rest on an avoidance proof, the source of the test files in the eight projects where such
a test has a second test module, and the diagnosis of milestone 99 (ten tests of one project would leave). All labels
are drafts. Nothing here can count as a measurement on unseen projects.

## 1. The question

An avoidance proof follows one test from fresh modules and shows that it finishes without the change. It looks at the
other tests of the same file. It assumes that every other file of the run leaves the state that the test reads as it
found it. This study asks when that can be shown. A proof with such evidence is called **isolated**.

An isolated proof is needed twice:

* **Audit.** A withdrawal of milestones 96 to 98 without isolation is no longer supported. The successor puts the test
  back at its old place with its old evidence. The sealed studies stay as they are.
* **Resolution.** Milestone 99 keeps a test when its file is not the only test module. Isolation can take the place of
  the section "Other files of the same run" of that contract. Every other condition of it stays.

## 2. Inputs

| Input | Content |
| --- | --- |
| `base`, `head` | Captured Python files of each revision, text by path |
| `capture` | `dict(base=..., head=...)`, each side `dict(texts=..., tree=...)`: captured root files and the complete Git tree |
| `proof` | The accepted avoidance record of the test, as `metaclass_avoid_check.check(base, head, proof)` accepts it |

Labels, project names, change names, counts and saved verdicts are never an input.

## 3. The run

The decision is about the plain command `pytest` in the root folder: one process, any order of the files, any order of
the tests, and any part of the files that contains the test. No order is assumed to be the good one.

* The settings have the status `supported` and are equal in both revisions. `python_files` gives the patterns, by
  default `test_*.py` and `*_test.py`. A pattern with a slash is a refusal.
* A **test module** is a captured Python file whose name matches a pattern. `testpaths` and `norecursedirs` leave none
  out. So the list can be too long and never too short. A file with another name, such as `test.py`, is no test module.
* The **collected files** are all test modules, every `conftest.py`, and every `__init__.py` in a folder above one of
  them. Every entry of the Git tree that is one of these has to be captured, and the text of every collected or loaded
  file has to match its blob.
* The **collection** is every captured module that is initialized once all collected files are imported.
* The **neighbors** of a test are the collected files that the proof does not already load.

## 4. Shared state

State is shared when an object that exists before the test, or a name in it, can look different afterwards. A **place**
is one such object with one name:

* a name in a captured module, an attribute of a captured class or function, an attribute of an older instance
* the items of an older list, dictionary, set or iterator
* an entry of a cache, a registry, a `singledispatch` table, or the virtual subclasses of an abstract class
* an attribute of an outside object that captured code replaces, such as `requests.get`

Two names of one object are one place. `from lib import TABLE` and `lib.TABLE` share the items, but they are two names.
A new binding of one of them does not change the other one.

Not shared: an object that a test makes and that no place above can lead to. Files, the network, the clock, the
environment and the results of outside code need no isolation, because the proof already allows every result of an
outside operation.

## 5. What the proof reads

All places that the test looks up in any row and on any path of either revision: in its fixtures, setup, body, teardown
and cleanups, in the project code below them, and in modules that it loads late. The places that a neighbor's own
reliability rests on count too, see section 8.

## 6. Writes

A **write** is an assignment, a deletion, a change of items, a registration or a filled cache on a place, however it is
spelled: `global`, `setattr`, `vars()`, `__dict__`, a patch, an alias, a parameter, a method on `self` or `cls`, a class
decorator, `__init_subclass__`, `__set_name__` or a metaclass. When the name is not known, every name counts. When the
object is not known, every object with that name counts.

For each neighbor and each revision, the answer is one of these.

| Class | Meaning | Good |
| --- | --- | --- |
| A `none` | Nothing in it writes a place | yes |
| B `unrelated` | It writes places, and the proof reads none of them | yes |
| C `restored` | It writes a place that the proof reads, and section 7 shows that the old value comes back | yes |
| D `changed` | Such a place can stay changed | no |
| E `unknown` | Nobody can tell | no |

Everything that the neighbor can start counts: its import, its tests with all rows, the fixtures and hooks around them
from every `conftest.py` above, and the project code below. A neighbor may be judged by names alone, without following
it. Then every function that a mentioned name can lead to counts, whether it runs or not.

## 7. Restoration

A place is restored when all of this holds in both revisions:

* The neighbor test is followed on every row and path to its end, and afterwards the place holds the same object with
  the same content as before.
* **Faults.** Between the first write and the end, every statement that can fail is allowed to fail, once with an
  ordinary exception and once with one that only `finally`, a bare `except` or `except BaseException` catches. Fixture
  code, setup and teardown count as well. The place is still restored on each of these paths.
* Only these statements cannot fail: `pass`, `global`, `nonlocal`, `break`, `continue`, a `return` or an assignment
  whose value is a name, a constant or a dotted name of a captured module or class, when its target is a plain name or
  an attribute of a captured module or class without `__setattr__`, descriptor or metaclass hook.
* The restoring tools of the libraries count as whole steps: `monkeypatch`, and `unittest.mock.patch`, `patch.object`,
  `patch.dict` and `patch.multiple` as a decorator or in a `with`. Entering one can fail before it writes. A patch that
  is started by hand needs its `stop` on every path of the fault model.
* A `with` statement, a teardown function or a `yield` fixture is no evidence by its form. What it runs is followed.
* A fixture with a wider scope than one function counts as active for the rest of the run. So a place that it changes is
  class D, whatever its teardown does.

## 8. Every order

The proofs start from fresh state. The step from one neighbor to a whole run is this argument. Let K be the places that
the proof reads. Each test of the run, also each other test of the same file, has to be in one of two groups:

1. By names alone, it writes no place of K.
2. It was followed, and it restores K on every path. Then the places that this test reads join K.

This is repeated until K stops growing. Then, by induction over any sequence of tests, every test of group 2 and the
test itself start with K as it was after the import. A test that is in no group makes the answer D or E.

**Imports.** They come before the first test, in any order.

* The import of a neighbor, and of any module that only neighbors load, writes no place of another module that the proof
  reads or that its modules read while they are imported.
* A module that the proof loads writes no such place of another module at import time either, unless both files are in
  the same package chain, because a neighbor can change the order.
* Every import cycle among the collected modules contains a package `__init__.py` above all other members. Otherwise
  another first import can give another result.
* The collection finishes. A file that raises, reads standard input or skips itself is E.
* No module of the collection has two possible files.

## 9. Outside code

Outside packages can have effects. The proof of the test already allows any result of the distributions among its
assumptions and any effect of their import on themselves. So:

* A neighbor uses no distribution outside of the standard library that the proof does not list as `dependency`. `pytest`
  itself is allowed.
* An object of K that a neighbor hands to outside code counts as changed, unless the operation is documented to leave it
  alone.
* Captured code that outside code can keep and start later is E when the proof has any outside operation or the code
  writes a place of K.
* These are E wherever a neighbor can start them: threads, processes and event loop callbacks that can outlive the test,
  signal handlers, trace and profile functions, `importlib.reload`, changes of `sys.modules`, `sys.path`,
  `sys.meta_path`, `sys.path_hooks` or `builtins`, `gc`, `ctypes`, `exec`, `eval` and `compile`, and replaced standard
  library attributes that outlive the test.
* What an installed package keeps for itself remains an assumption, as in all proofs of this line.

## 10. Limits

At most 64 test modules, 400 neighbor tests and 400 collected modules per revision. One neighbor test may use 48 paths
and 20,000 steps, and 64 fault points. The argument of section 8 may take 6 rounds. A decision may use 5,000,000 steps.
A limit is class E. Limits are not tuned for a project.

## 11. The evidence

The producer [`cross_file_state.py`](../../scripts/cross_file_state.py) writes one record for each isolated proof.

```text
{"version": "cross-file-state-v1",
 "test": "<stable test ID>",
 "proof": "<sha256 of the avoidance record as sorted compact JSON>",
 "base": SIDE, "head": SIDE}

SIDE = {"source":     "<digest of the snapshot, as in the avoidance record>",
        "patterns":   ["*_test.py", "test_*.py"],
        "collected":  ["<path>", ...],
        "collection": ["<path>", ...],
        "neighbors":  [{"path": "<path>", "effect": "none | unrelated | restored", "restored": ["<word>", ...]}, ...]}
```

All lists are sorted and have no duplicates. `collected` and `collection` follow section 3. `neighbors` has every
collected file apart from those in the `loaded` list of the proof. `restored` holds the last name of each relevant place
that is written and put back, for `lib.FLAG` the word `FLAG`, for the items of a container the name that the code uses
for it. It is empty unless the effect is `restored`. A test of the proof's own file or a fixture of a loaded
`conftest.py` that needs restoration is a refusal.

The checker [`cross_file_check.py`](../../scripts/cross_file_check.py) gets the inputs of section 2 and the record. It
derives the collected files, the collection, the reads, the writes and the restoration again from the source. It does
not use the producer or its engine. It refuses a record with a missing or an additional file, another digest, an
unsorted list, an unknown key, a relevant write that the record does not name, a `restored` word that nothing in the
neighbor writes, or an effect that does not fit. `none` and `unrelated` may be exchanged. It may accept less than this
contract allows and never more.

| Function | Result |
| --- | --- |
| `cross_file_state.Session(base, head, capture)` | Shared facts of one change |
| `Session.study(proof)` | `dict(record=<record or None>, effects={side: {path: class}}, open=[[side, path, class, reason], ...])` |
| `cross_file_check.check(base, head, capture, proof, record)` | `None` when it confirms. Otherwise a text that starts with `refused: ` or `undecided: ` |

Only the value `None` confirms. An empty text, another type, an exception or a limit keeps the test.

## 12. The decision

The parent is the order `combined` of milestone 98.

* A test that milestones 96 to 98 withdrew stays out only when its proof is isolated: the producer gives a record and
  the checker confirms it. Otherwise it returns to the place that it has in the order before the withdrawals.
* A protected test leaves when every obligation of milestone 99 is settled except `other test modules` and `collected
  files`, when the checker of milestone 99 confirms everything but these two, and when both its proofs are isolated.
* No other test moves, and none is added. Edited tests are never asked.

The arm `audited` has the first change only. The arm `isolated` has both. The question is also asked about all other
accepted avoidance proofs of the 584 changes. That is a diagnosis and changes no order.

## 13. When the method can be recommended

All of this has to hold for the history and for Vantage:

* no withdrawal of a test that is labeled affected or uncertain, in either draft
* no budget 1, 3, 5, 10 or unlimited of any change has fewer affected picks than milestone 98
* every withdrawal has a record that the checker confirms, in both revisions
* no result depends on the hash seed, the order of the input or the number of workers
* unaffected tests that milestone 98 still selects leave in at least two independent projects

A restored test can push another one below a budget. If that costs an affected pick, both numbers are reported and the
method is not recommended. A gain in one project is a lead and no result.

## 14. Additions of the attack phase

These rules came later on December 30, 2026. A helper that saw only sections 1 to 13 had written programs that try to
get a wrong record, and the producer had been tried on the sources of the projects in the second paragraph. No checker
had confirmed a record of a real project, and no label had been compared. All rules but the last two only refuse more.

* **Restoring tools** count as whole steps only where they bring the old state back. These do not: `monkeypatch` on an
  attribute that an instance has from its class, `delitem` of a key that is not the last one, and a patch of a computed
  attribute, of an object with its own `__setattr__`, or of a dictionary with its own methods. A flat copy or
  `patch.dict` does not restore what lies deeper.
* **The runner.** E are `pytest_plugins`, a runner hook in the `conftest.py` of a neighbor, `request` beyond its own
  test, the fixtures `pytestconfig`, `pytester`, `testdir`, `session`, `config` and `mocker`, a mark condition in a
  text, and row names from a function that is not captured. A captured one counts as code of the collection. A write in
  `runTest` or in a hook with the bare name `setup` or `teardown` is D or E, because no path shows it. A fixture with
  another public name, and one that `usefixtures` asks for, counts for every test of the file.
* **What the runner looks at.** It asks modules, classes and row values for attributes and texts. So `__getattr__`,
  `__get__`, `__str__`, `__eq__` and their relatives in captured code, and properties of a test class, count as code of
  the collection. A method of a test class that replaces one of `unittest.TestCase`, such as `run`, is treated like
  `runTest`. A container of K as a row value is E.
* **Hidden spellings.** E are special names with an effect, such as `__globals__`, `__setattr__` and `__dict__`,
  `setattr` as a value, frames and lookups of modules and objects by other means, such as `resolve_name` and
  `getmodule`, code in a text that `timeit`, `runpy` or `doctest` runs, tests inside a test, `copyreg`, and logging
  handlers, filters and classes that captured code provides.
* **Handing on.** A module, class, function, container or older instance with a place of K that outside code receives is
  E, unless the call is on a short list of calls that only look at it.
* **In place.** `x += y` and its relatives change the object behind `x`. A shared iterator changes when it is read.
* **Late modules.** A module that the test loads after its start is E when a neighbor can load it during a test.
* **Imports.** A write of a neighbor on any place of a loaded module is D, also when the proof does not read it.
* **Settings.** `python_classes` and `python_functions` may only hold values that start with the default. The default
  then finds the same tests or more.
* **Clarified.** A lambda that only reads its own arguments with builtin operations is harmless whenever it starts. The
  first trial on the ten tests of the diagnosis showed the need for this rule.
* **Clarified.** `if __name__ == "__main__"` never runs in a test run.

## 15. Later additions

These came after a rehearsal of the whole evaluation on the same day. In it the producer was real and a stand-in took
the place of the checker, so its totals say nothing about the method, but they did use the labels. The producer and the
checker had also been tried on 13 projects. The first rule settles a question of scope. It keeps older withdrawals and
adds none. All others only refuse more. They come from programs of the attack, not from a project.

* **No neighbor.** When every collected file of both revisions is in the `loaded` lists of the proof, there is no other
  file, and the question of section 1 is empty. The older proof has compared the tests of its own file. The record then
  has to have the right digests, settings and lists, and nothing else is asked. With a neighbor in one revision,
  section 8 also covers the tests of the own file. The checker had read section 8 without this limit and declined 13
  older withdrawals because of their only test file.
* **Held callables.** A global name can hold a lambda, a partial call or a bound method. What it starts counts for every
  test that mentions the name. A bound method that can change a container of K is E.
* **Results.** A container of K is E when a function gives it back to outside code that keeps it or hands it on, such as
  a default factory, a mock or an attribute hook. The same holds for a container that an import gives to outside code.
* **By hand.** A call of `__enter__` or `__exit__` that is not on `self` or `super()` is E.
* **Loggers.** Captured code in the handlers or filters of a logger, or in place of one of its methods, is E. So is
  captured code in any container of an outside module.
* **Texts.** A text can import or start captured code. E are an import of a module that the import of the neighbor file
  does not load, by a statement inside a function or by a text in `import_module`, `importorskip`, `patch` or
  `monkeypatch`, an unknown text there, `dictConfig`, `fileConfig`, `get_type_hints`, `entry_points`, test loaders, and
  `pickle` and its relatives on anything but the direct result of `dumps`.
* **Fixtures on demand.** `request.getfixturevalue` is E for all but the fixtures of pytest itself. A fixture with a
  wider scope could keep a value that it computed under a patch.
* **Marks.** A `usefixtures` mark can come from a base class or through a star import. So a fixture that some collected
  or loaded file asks for in this way counts for every test.
* **Copies of a signature.** `autospec=` and `spec=` read every attribute of the original, so every property counts.
* **Texts that run.** An `eval_str` argument that is not `False` evaluates annotations. `importlib.resources` and
  `pkgutil.get_data` import the package that a text names. Profilers, debuggers and `runpy` run a text or a file. All
  are E.

Two full drafts with both real sides ran before the last three entries. The second of them withdrew five tests and
returned one.
