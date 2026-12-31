# Generated scenarios

A campaign of authored programs that looks for wrong claims of the [two proofs](CONTRACT.md). It is part of the
development of the method. It says how often a claim is wrong on programs of this grammar, not on real projects.

[Model](../../scripts/scenario_model.py) · [Campaign](../../scripts/scenario_run.py) ·
[Receipt](scenarios.json), written by [scenario_receipt.py](../../scripts/scenario_receipt.py) ·
[Tests](../../tests/test_scenarios.py) · [Known limits](LIMITS.md) ·
[Rewritten programs](REWRITES.md), a second campaign that changes the text of a program and keeps its meaning

## What a scenario is

A scenario picks one value for every dimension of its family, such as how the test gets hold of a function, how the
arguments bind, which handler takes an exception and where the edit is. A builder writes this choice down twice:

* as **event records**, for example "call, raise ValueError, handler for LookupError, edit 0",
* as **Python text** of a small project, once for the base and once for the head.

The expected answer comes from the records alone, by the decision table at the top of `scenario_model.py`: *confirmed*,
*conditional*, *avoided*, or *undecided* when neither proof is allowed. The producer and the checkers see only the
text. The text is parsed and never run. Two scenarios with the same normalized records count once.

**What this separates.** The model imports no producer and no checker, a test holds that, and the expected answers stay
the same when the producer is replaced by a stub. Its author did not read the producer. So an error in the code of the
producer cannot reach the expected answers.

**What it does not separate.** Producer, checkers and model were written by agents of one model family from one
contract. A wrong idea of Python that all of them share stays invisible. A disagreement was therefore settled by a
fixed statement of our own on Python 3.9, 3.10, 3.12, 3.13 and 3.14, and the model was wrong in part of the cases:
among others about releases that it took as independent of each other, about `asyncio.get_event_loop()`, about
`[a] < [b]`, which asks `__eq__` first, and about which edit comes first on a machine that cannot exist.

The campaign also found a gap in the contract itself, after both sides were written. `asyncio.get_event_loop()` fails
in a plain test on newer releases. The text did not say whether a claim about the code behind it needs an entry when
nothing can take the error. The [contract](CONTRACT.md) answers that now at the end of section 4.

## Counts

*Reach* and *Avoidance* count claims of the producer. *Unverified* are claims that a checker refused or could not
answer. *Wrong* are claims that the model rules out, whatever the checkers said.

<!-- table families -->

| Family | What varies | Generated | Distinct | Reach | Avoidance | No claim | Unverified | Timed out | Crashed | Wrong |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `exception` | binding, error and handler policy | 15,323 | 6,873 | 3,278 | 2,852 | 743 | 70 | 0 | 0 | 0 |
| `implicit` | special methods that an operator or a built-in function calls | 9,110 | 6,560 | 517 | 4,250 | 1,793 | 105 | 0 | 0 | 0 |
| `wide` | every two values of twelve dimensions | 6,943 | 5,915 | 854 | 1,489 | 3,572 | 164 | 0 | 0 | 0 |
| `stage` | layout, owner, marks and setup | 7,304 | 5,562 | 2,904 | 327 | 2,331 | 30 | 0 | 0 | 0 |
| `flow` | one or two steps before the change | 6,669 | 3,988 | 1,834 | 1,512 | 642 | 35 | 0 | 0 | 0 |
| `guard` | optional modules, names and features of a release | 3,888 | 3,888 | 1,313 | 569 | 2,006 | 150 | 0 | 0 | 65 |
| `resolution` | inheritance with up to five classes | 2,395 | 2,063 | 1,196 | 867 | 0 | 0 | 0 | 0 | 0 |
| `change` | form of the edit | 2,016 | 1,740 | 968 | 559 | 213 | 2 | 0 | 0 | 0 |
| `order` | two changes in one test | 2,116 | 1,373 | 1,250 | 67 | 56 | 1 | 0 | 0 | 0 |
| `patch` | patches and the moment when they are active | 1,288 | 1,288 | 660 | 558 | 70 | 148 | 0 | 0 | 0 |
| `access` | way to the changed callable | 1,290 | 928 | 547 | 231 | 150 | 16 | 0 | 0 | 0 |
| `value` | values that decide a branch | 864 | 864 | 399 | 396 | 69 | 132 | 0 | 0 | 120 |
| `loop` | event loops | 961 | 809 | 601 | 127 | 81 | 450 | 0 | 0 | 446 |
| `rows` | parameter rows | 634 | 441 | 358 | 15 | 68 | 0 | 0 | 0 | 0 |
| `outside` | outside code and callbacks | 432 | 404 | 219 | 31 | 154 | 14 | 0 | 0 | 0 |
| `startup` | changes that run during import | 220 | 220 | 50 | 146 | 24 | 8 | 0 | 0 | 0 |
| `scope` | scopes of a name | 30 | 29 | 14 | 15 | 0 | 2 | 0 | 0 | 0 |
| **all** |  | 61,483 | 42,945 | 16,962 | 14,011 | 11,972 | 1,327 | 0 | 0 | 631 |

<!-- end families -->

Thirteen families are products that are written out in full: `access`, `change`, `flow`, `guard`, `implicit`, `loop`,
`outside`, `patch`, `resolution`, `rows`, `scope`, `startup` and `value`. `order` puts every two places of an edit into
one test, for six fixed contexts. The other three are too large for that and are covered as follows.

<!-- table coverage -->

| Target | Combinations | Excluded | Open |
| --- | ---: | ---: | ---: |
| two values of different dimensions | 58,402 | 999 | 0 |
| binding × error × policy | 12,936 | 672 | 0 |
| layout × owner × marks × setup | 11,440 | 4,136 | 0 |

<!-- end coverage -->

Every value of the grammar appears, and no target is left open. An excluded combination cannot be written. Of the 999
excluded pairs, 940 name a place of the edit that the other value does not have, such as an edit in the handler of a
policy without a handler. 47 put a `setUp` method into a plain function or the like, 8 let an argument fail in a call
without one, and 4 need a package file in a layout without it. The products exclude the same combinations.

## Wrong claims of the producer

<!-- table wrong -->

| Cause | False avoidance | False reach | Entry missing | Refused | Accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| calls to `asyncio` with or without a running loop | 96 | 333 | 17 | 446 | 0 |
| a class statement or a call that always raises | 33 | 33 | 0 | 66 | 0 |
| an answer that depends on the release of Python | 24 | 21 | 3 | 48 | 0 |
| two equal data classes that hold the same object | 3 | 3 | 0 | 6 | 0 |
| a newer feature without its `dependency` entry | 0 | 0 | 65 | 65 | 0 |

<!-- end wrong -->

*Refused* and *Accepted* are the answers of the two checkers. The smallest programs follow. The change is in the named
handler or branch unless the row says otherwise.

| Cause | Program | Producer says |
| --- | --- | --- |
| event loop | `asyncio.run(go())` in a coroutine test, `except RuntimeError:` | avoided |
| event loop | `asyncio.get_event_loop()` in a plain test, `except RuntimeError:` | avoided |
| event loop | the line after `asyncio.get_running_loop()` in a plain test, with a handler that returns | reached |
| always raises | a data class with a required field after a default, `except TypeError:` | avoided |
| always raises | `class A(bool)`, `bool(obj)` with a negative `__len__`, `enum.unique` on two equal values | avoided |
| release | `with object():` and `except AttributeError:`, since 3.11 it is TypeError | avoided |
| release | `"".replace("", "x", 1) == "x"`, only since 3.9 | either |
| same object | `Box(x) == Box(x)` for a data class. Since 3.13 this calls `x.__eq__` | avoided |
| entry missing | `with contextlib.suppress(AttributeError): a = "x".removeprefix("x")`, then the change | reached |

The producer was frozen when these counts were made, so none of them is repaired. [LIMITS.md](LIMITS.md) lists more
programs of this kind, also those that were found by hand.

**The refusals are no independent estimate.** Both checkers were corrected until shortly before this run, partly with
the results of earlier runs of the same scenarios. A complete run one hour before this one still accepted 9 of the wrong
claims, all for lack of an entry, and 17 of the false records below. Programs outside this grammar can still pass both
sides. LIMITS.md names some.

A second group is true for CPython but not granted by the contract. `[*obj]`, `list(obj)`, `tuple(obj)` and
`items.extend(obj)` ask `obj.__len__` for the expected size. No arrival may lean on that.

<!-- table hints -->

The producer claims 30 arrivals of this kind. The checker refused 30 and accepted 0.

<!-- end hints -->

### False records

The checkers should not depend on the producer being right. So a scenario that is not avoided gets an avoidance record
that is complete and false. The producer describes a twin of the program whose only change is in an unused function, and
the record then names the real pair. Scenarios whose twin the producer cannot follow to its end get none.

<!-- table false records -->

The campaign built 19,454 false avoidance records. The checker refused 19,454 and accepted 0.

<!-- end false records -->

## Found, reduced, repaired

Defects of the producer that this campaign brought up on December 29 and 30, before the freeze. *Avoided* and *reached*
are the old, wrong answers. In a test id, `rules`, `semantics`, `reach`, `targets` and `delivery` stand for
`tests/test_operation_NAME.py`. A row without a unit test is held by its scenarios only.

| Row | Smallest program | Was | Now | Regression test |
| ---: | --- | --- | --- | --- |
| 1 | `try: import yaml`, `except ImportError:` with the change. Also `fcntl`, `tomllib`, `from math import cbrt`, `suppress(ImportError)` | avoided | both outcomes are followed | `rules[B48-absent-module]`, `rules[raises-module-of-one-release]`, `rules[name-released]`, `semantics[failed-import-under-a-manager]`. None for platform modules and `except ModuleNotFoundError` |
| 2 | `hasattr(str, "removeprefix")`, `try: {} \| {}` with `except TypeError:` | avoided | both outcomes are followed | `rules::test_an_attribute_of_a_later_release_may_be_missing`, `rules::test_a_form_of_a_later_release_may_fail` |
| 3 | `sum([0.1] * 10) == 1.0`, true since 3.12 | avoided | no claim | `rules::test_a_condition_across_releases` |
| 4 | `@classmethod` above `@property`, runs from 3.9 to 3.12 | avoided | no claim | `rules[property-below-a-class-method]` |
| 5 | `isinstance(obj, HasSize)`, a protocol with a data member reads the property until 3.11 | avoided | no claim | `rules[protocol-that-reads-a-property]` |
| 6 | `raise TimeoutError` passes `except asyncio.TimeoutError:` until 3.10 | avoided | no claim | `rules::test_timeouts_became_one_class` |
| 7 | `[*obj]` asks `obj.__len__` | avoided | reached, see above | `semantics[starred-object-gives-a-length]` |
| 8 | `{**obj}`, `items.insert(obj, 1)`, `dict.fromkeys([obj])`, `[1] += obj` run a special method | avoided | followed, or no claim | `rules[dict-display-unpack-mapping]`, `rules::test_special_method_of_an_operand`, `semantics[reflected-addition-before-an-extension]` |
| 9 | `"%s" % obj` for a class with `__rmod__` runs `__str__` | avoided | reached | `semantics[text-formats-before-a-reflected-operator]` |
| 10 | `{}.pop(obj, 1)`, `tuple(obj)` without `__iter__` and `[obj] == [obj]` ask no method of `obj` | reached | avoided, or no claim | `rules[pop-of-an-empty-dict]`, `rules::test_a_length_does_not_make_an_object_iterable`, `semantics[list-equality-by-identity]`, `semantics[membership-by-identity]` |
| 11 | the change adds `__iter__`, the code asks `isinstance(obj, Iterable)` | avoided | no claim | `rules::test_an_abstract_class_looks_for_methods` |
| 12 | `self.size = 4` counted as a read of the class attribute `size` | reached | avoided | `reach[class-default-behind-an-instance-value]` |
| 13 | a function is defined twice and only the first definition changed | reached | avoided | `targets[hidden definition: app.run()]` |
| 14 | an added method was reported at the end of its class | wrong place | right place | `targets::test_a_missing_name_has_the_place_of_its_statement` |
| 15 | an empty module | crash | answered | `targets::test_an_empty_file_is_a_revision_like_any_other` |
| 16 | `pytest.param(1, marks=pytest.mark.skip)` in the `params` of a fixture, `xfail(run=False)` | reached | no claim | `delivery[fixture rows]`, `reach[expected-failure-that-does-not-run]` |
| 17 | a test marked `xfail` with a branch that raises before the change | conditional | no claim | `reach[failing-branch-of-a-test-that-may-fail]` |
| 18 | an undecided `skipif` on one parameter row | entry missing | entry listed | `delivery::test_an_undecided_skip_condition_is_an_assumption` |
| 19 | `try: assert undecided`, `except AssertionError: return`, then the change | reached | no claim | `semantics[undecided-assertion-may-fail]` |
| 20 | `monkeypatch.undo()`, or the end of `monkeypatch.context()`, then the call | avoided | reached | `delivery::test_a_test_that_meets_the_edit_is_never_cleared` |
| 21 | `pkg/core.py` beside `pkg/core/__init__.py`, or beside `src/pkg/core.py` | avoided | no claim | `reach[two-owners-of-one-module-name]` for two roots. None for the package |

**What the repairs cost.** Nobody counted the proofs before each repair, so a loss per repair is unknown. The table
shows what the frozen producer still proves in the scenarios of each form. The difference between the third and the
fourth column is given up, for this or for another reason.

<!-- table repaired -->

| Row above | Scenarios | A claim is right | Right claims given | Wrong claims |
| --- | ---: | ---: | ---: | ---: |
| 1 | 2,004 | 1,115 | 616 | 0 |
| 2 | 744 | 424 | 276 | 65 |
| 3 | 6 | 0 | 0 | 0 |
| 4 | 9 | 2 | 0 | 0 |
| 5 | 11 | 3 | 0 | 0 |
| 6 | 6 | 0 | 0 | 0 |
| 8 | 842 | 842 | 665 | 0 |
| 9 | 66 | 66 | 66 | 0 |
| 10 | 152 | 152 | 124 | 0 |
| 11 | 128 | 128 | 122 | 0 |
| 16 | 1,038 | 846 | 612 | 0 |
| 18 | 427 | 427 | 359 | 0 |
| 19 | 131 | 50 | 38 | 0 |
| 20 | 336 | 336 | 336 | 0 |
| 21 | 1,627 | 562 | 0 | 0 |

<!-- end repaired -->

## Right claims that the checkers refuse

Producer and model agree on these claims and a checker does not. A refusal is safe and leaves the earlier decision
alone, but the proof is lost.

<!-- table refused -->

| Claim | The checker says | Program | Claims |
| --- | --- | --- | ---: |
| avoidance | `undecided: base: outside code does not receive FILE` | a project function goes to `mock.patch` or `wraps=` | 148 |
| avoidance | `disagrees: base: binding at FILE N:N (run)` | a changed `def` or name in a branch that does not run during import | 82 |
| avoidance | `disagrees: base: the test enters FILE` | a callback for `atexit`, or `'{}'.format(obj)` | 80 |
| reach | `disagrees: a script ends without a changed operation` | a size hint, or an outside call before the change | 73 |
| avoidance | `disagrees: base: operation at FILE N:N (run)` | a file as context manager, or a handler behind one that took the error | 72 |
| reach | `disagrees: the assumption external runpy.run_module is missing` | `runpy` runs before the change | 41 |
| reach | `disagrees: base arrives at operation FILE [N, N, N, N]` | a changed fixture: the two sides name different parts of one edit | 29 |
| reach | `disagrees: every script ends in an uncaught exception` | a conversion with `__int__`, `__index__` or `__complex__` | 26 |
| avoidance | `disagrees: base: gap at FILE N:N (run)` | a file as context manager | 19 |
| reach | `disagrees: the assumption dependency dict.__class_getitem__ is missing` | a newer name that a claim takes for granted | 19 |
| reach | `undecided: aiter differs between releases` | `aiter` and `anext` under a handler | 17 |
| reach | `disagrees: the assumption baseline AssertionError is missing` | an undecided assertion before the change | 14 |
| both | 20 other answers |  | 76 |

<!-- end refused -->

## Commands

| Command | What it does | Time |
| --- | --- | --- |
| `make test-scenarios` | tests of the grammar, the model, the campaign, the rewrites and the corrupted records | about a minute |
| `make scenarios-smoke` | every value of the grammar, about 1,000 scenarios | 20 seconds for this campaign |
| `make scenarios-full` | all scenarios, three processes | about nine minutes for this campaign |
| `python -m scripts.scenario_receipt --write` | renews [scenarios.json](scenarios.json) and the tables of this page | 40 seconds |
| `python -m scripts.scenario_receipt` | compares report, receipt, page and the digests of the programs | 3 seconds |

The times are from a shared machine with five fast cores. A full run works in shards of 1,000 scenarios and goes on
where it was stopped. It ends after 20 minutes, a scenario after 10 seconds, and a process starts no further scenario
above 1.5 GB. `python -m scripts.scenario_run --show FAMILY CHOICE` prints one scenario with the expected answer. A run
exits with 1 when it finds wrong claims, whatever the checkers say. With the frozen producer both runs always do.
