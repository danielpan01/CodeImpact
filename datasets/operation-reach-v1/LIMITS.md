# Known limits of the proofs

The producer was frozen on December 30, 2026 before any prediction on the
[new projects](../vantage-v1/README.md). Everything below was found by reviewers, generated programs or the
second implementation, and was left as it is. A repair after the freeze would have changed the method that the
prospective study measures.

## Wrong claims of the producer

Each line is a small authored program that reviewers, generated scenarios or metamorphic pairs brought up. Only the two
kinds of missing entries at the end of the table also occur in the 560 changes, in four records each, which the
second implementation refuses. The rows with `avoided` matter most, because a wrong avoidance could withdraw an
affected test. `lib.touched()` holds the change.

| Producer says | Python does | Program |
| --- | --- | --- |
| avoided | reaches | `isinstance(list[int], type)` is False, the change is in the `else` branch |
| avoided | reaches | `len[0]`, `type('A', (int, str), {})` or `print('a', sep=1)` raises TypeError and the handler has the change |
| avoided | reaches | a library call with operands that it refuses, such as `repr(1, 2)`, `typing.List[1, 2]`, `isinstance([], typing.List[int])`, `os.environ['a'] = None` or `print(1, file=1)`. The handler has the change |
| avoided | reaches | a class that lists `typing.Protocol` is called, or an attribute of a frozen data class is deleted. The handler has the change |
| avoided | reaches | a class statement that always raises: a required data class field after a default, two enum members under `enum.unique` with one value, an enum name assigned twice, a subclass of an enum with members, `class A(bool)`. The handler has the change |
| avoided | reaches | `bool(obj)` where `__len__` returns a negative number. The handler has the change |
| avoided | reaches | the annotation of a data class field is a module name that the change turns from `int` into `typing.ClassVar[int]` or `dataclasses.InitVar[int]` |
| avoided | reaches | `asyncio.run(...)` or `run_until_complete` inside a coroutine test. The change is in `except RuntimeError` |
| avoided | can reach | `asyncio.get_event_loop()` in a plain test, or after an earlier `asyncio.run`. The change is in `except RuntimeError` |
| avoided | can reach | `hasattr(obj, 'x')` where `x` is a property that reads a missing attribute of an outside object |
| avoided | can reach | `list(obj)` where `__len__` returns an undecided value and `__length_hint__` has the change |
| either | the other branch runs | `functools.partial(functools.partial(f, 1), 2).args == (1, 2)` is true, since Python merges the two |
| avoided | reaches | after `logging.setLoggerClass(Own)` a branch asks for the type of `logging.getLogger('new')` |
| avoided | can reach | another row or test of the file calls `Sized.register(int)`, replaces `json.JSONDecoder.decode`, changes `return_value` of a shared mock, puts its own object into `sys.modules`, writes through `work.__globals__`, sets an attribute of a named tuple class, or fills a list that only a thread reads. The branch depends on it |
| avoided | can reach | the `teardown_class` hook of another test class, or a function among the parameter values of another test, changes what the branch reads |
| avoided | can reach | captured code changed the state of a library before: `decimal.getcontext().prec`, `urllib.parse.uses_relative`, `json.JSONEncoder.item_separator`, or `locale.setlocale` ahead of `strftime('%b')` |
| either | the other branch runs | `Crane.__name__ = 'Lift'` or `error.add_note('a')` runs before a branch that reads the name or `__notes__` |
| avoided | reaches | `hasattr(obj, '__dict__')` for a class with `__slots__`, or a cleared `__abstractmethods__` before the class is called. The same holds for an abstract method that is assigned after the class statement, which leaves the class abstract |
| avoided | reaches | `codecs.lookup('utf_8_sig')`, a codec name with two underscores, is taken for an unknown one |
| reached | the other branch can run | `monkeypatch.setattr(outer, 'hook', own)` or a `mock.patch` puts a captured function into an outside module. A later outside call runs it, and it changes what the branch reads |
| either | the other branch can run | outside code received a function that writes an attribute through `type.__setattr__`, `builtins.setattr`, a renamed `setattr`, `functools.partial(setattr, ...)` or a name that is read from another object, or that starts a `mock.patch`. The branch depends on that attribute |
| avoided | depends on the release | `{slice(1): 1}`, `bool(NotImplemented)`, `copy.copy(itertools.count())`, `parse_qs('a=1;b=2')`, or two equal data classes that hold the same object, since 3.13 calls its `__eq__`. `isinstance(1, Union[int, str])` fails before 3.10 and `1 in Color` before 3.12, with the change in `except TypeError` |
| either | depends on the release | a `functools.partial` as a class attribute that is called on an instance, an unhashable default of a data class inside a `try`, `__doc__` with indented lines, a static method called in its class body, `os.environ \| {}`, `''.replace('', 'x', 1)`, `hasattr(re, 'TEMPLATE')`, `with object():` |
| avoided | depends on the platform | `os.path.__name__`, the type name of `pathlib.Path('a')`, and the name `copyright` in a Python that runs without `site` |
| reached | raises first | `isinstance([], list[int])`, `io.StringIO().write(b'a')`, `os.path.commonpath([])`, `PurePosixPath('a').with_suffix('b')` |
| reached | raises first | `Rank(1) < Card(2)` for two data classes with `order=True`, `Color.A.value = 2` for a member of an Enum |
| reached | raises first | `pytest.warns`, `assertWarns` or `assertLogs` around a block that warns or logs nothing |
| reached | raises first | `asyncio.run(...)` inside a coroutine test, `asyncio.get_running_loop()` in a plain test |
| reached | changes state first | `'a' * obj` where `__index__` of the object changes what is read next |
| reached | leans on more | a name that a release since 3.8 lacks, inside `contextlib.suppress(...)`. The record lacks its `dependency` entry |
| reached | leans on more | an attribute is written on the result of an outside call, such as `context.prec = 16`. The record lacks its `opaque` entry |
| reached | leans on more | inside `pytest.raises(Halt)` an outside call receives a function that raises `Halt`. That call may be the one that fails |

The second implementation has to agree before a claim is used. It refuses every program of this table.
`tests/test_operation_known_errors.py` holds one program for each entry, 84 in all, and checks both sides. The table
therefore shows what the second implementation adds, and that defects of this size stayed in the first one after
several rounds of review. An error that both share would look like an accepted claim.

### Wrong avoidance claims that both implementations accept

Milestone 98 found these on December 30, 2026, after all studies up to 97 were sealed. The second implementation does
not stop them. Both sides had the same wrong idea of a rule of Python. `tests/test_operation_shared_errors.py` holds a
program for each line.

| Python does | Program |
| --- | --- |
| reaches | A class attribute has `__set__` and no `__get__`, as many validators do, and stores the value in `obj.__dict__`. Both sides read the validator object, Python reads the stored value |
| can reach | An outside object or an outside property stands in the class, and the instance stores the same name. The object may answer first |
| reaches | A `mock.PropertyMock` replaces a class attribute that the instance also stores |
| reaches | An assignment to a descriptor that has only `__delete__`, or to `Box.__dict__['size']`, raises. The handler has the change |
| reaches | `mock.patch.object` sets a name that has no slot, or a member of an enumeration, and raises. The handler has the change |
| reaches | `Box.__class__ is not type` for a class that derives from `abc.ABC`, or `type(Box) is abc.ABCMeta` with `metaclass=abc.ABCMeta` |

The list comes from about 500 programs written to find such errors, so there may be more. The first and the last line
also give a wrong reach claim when the condition is turned around.

**Effect on the measured results.** The extension of milestone 98 [follows Python in these
places](../metaclass-flow-v1/CONTRACT.md#7-errors-of-the-parent-that-are-not-repeated). It answered all 584 changes
again, the 560 older ones and the 24 Vantage projects. Of the 1,222 accepted proofs, 1,221 came back with the same
record. The other one is a reach proof in `safe_wait` for a test with the label affected. There a class of the project
holds a `janus.Queue`, so the case is the second line of the table: the queue would have to be a descriptor to change
the result. No withdrawal rests on any line of the table.

### Wrong reach claims that both implementations accept

Reviewers searched for programs that pass both sides. These are left. In the first three lines an operation raises,
and the claim is about the code after it.

* A name that the standard library lacks, such as `json.nope`, or that a newer release removed, such as
  `collections.Mapping`. Outside a `try` both sides take such a name as present, without an assumption.
* `random.choice([])`, `random.randint(2, 1)`, `math.factorial(-1)`, `time.sleep(-1)`, `os.listdir(1.5)` and
  `os.environ['A'] = 1`. The record names `external` or `opaque`, and that assumption is false here.
* `object.__new__(decimal.Decimal)`, or the same for a subclass of `datetime.datetime`.
* `hasattr(collections.Counter(), 'total')` is taken as true without a `dependency` entry. The name came with 3.10.
* `hasattr(Mock(spec=function), '__name__')` is taken as false, and it is true.
* After `logging.setLoggerClass(Own)` the type of `logging.getLogger('new')` is still taken as `Logger`.
* A change behind `try: 1 in Color` with `except TypeError: return`. A plain Enum raises there until Python 3.11.
* A change behind `try: isinstance(1, typing.Union[int, str])` with `except TypeError: return`. This raises until
  Python 3.9. In both cases the record lacks its `dependency` entry.

The list comes from samples, so there may be more.

### Records that the second implementation does not confirm

On the 560 changes the producer has 1,009 reach records and 241 avoidance records. The second implementation confirms
992 and 212 of them. For 8 reach records it comes to another result: the record lacks an entry, or a branch without
that entry passes the change. In 9 and 29 cases it met something that it does not decide, which says nothing about the
claim. All of them are left out.

| Reason | Reach | Avoidance |
| --- | ---: | ---: |
| another test of the file may leave another state | 0 | 18 |
| a construct that the second implementation does not decide | 2 | 6 |
| the record lacks an entry | 7 | 0 |
| outside code can run a captured function that was placed in it | 5 | 0 |
| a limit of the search | 2 | 2 |
| outside code may have changed a mock | 0 | 2 |
| another branch passes without the change | 1 | 0 |
| nothing in the source drives a coroutine test | 0 | 1 |

## Proofs that are given up on purpose

A refusal is no error. It only leaves the earlier decision alone. These rules cost the most proofs on the history:

* **Classes made at run time.** A metaclass that rewrites the namespace of a class, or code that walks `vars(cls)`,
  ends the search. 52 extra picks of one change depend on it.
* **Open-ended loops that carry state.** A loop over an undecided number of items may change what a later round
  reads. Two affected panel tests in `meridian_027` stay unproved for this reason.
* **State left by other tests of the same file.** An avoidance has to hold after any other test or parameter row of
  the file. A test that nobody can follow to its end is judged by the names it writes. Handlers, signals, timers and
  threads that a test leaves behind count as well.
* **Coroutine tests without a visible runner.** A plugin that runs them is not captured, so they support no claim.
* **Finalizers.** Code in `__del__` runs at a moment that Python does not fix. Only finalizers without a lasting
  effect are followed.
* **Changed files on one side.** A module that exists in one revision only can be found under several names. A test
  that loads it is never withdrawn.

## Errors that both implementations could share

The [contract](CONTRACT.md) is the only thing that both sides read, together with the constants in
`scripts/operation_contract.py`. An error in the contract passes both. These statements of the contract are
assumptions about the world and were not derived from a captured source:

* Outside code does not rebind attributes of captured classes, modules or functions by itself.
* Another collected test file leaves the state of the captured modules as it found it.
* An installed package keeps nothing that another test gave it.
* An outside class decorator returns the class that it received.
* A line that only moved is no change, and neither is a comment. A test that compares a line number can still depend on
  it: `e.__traceback__.tb_lineno`, the text of `traceback.format_exc()`, `lineno` of a warning or of a log record. Both
  sides accept an avoidance there. None of the avoidance proofs on the 560 changes belongs to such a test.
* A list of clocks, path functions and constructors never fails inside an expected failure.
* Both sides use Python's own parser, so a file that this Python version reads differently than the project's would
  mislead both.
* The two implementations were written at the same time, by separate agents of one model family. Their disagreements on
  the 560 changes and on authored programs were settled one by one. The text of the contract decided each of them and
  grew on the way. So the checker shares no code with the producer, but it is no independent review of the contract,
  and a high share of accepted records on the history is partly the result of this work.
