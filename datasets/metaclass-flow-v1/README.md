# Metaclass flow v1 · milestone 98

**Offline development replay.** The operation method of milestones 95 and 96 stopped at every class that a
metaclass of the project builds. This study follows such a class statement: the namespace of the body, the code
of the metaclass, the finished class and its registries. It asks the extended method only about the nine
changes whose source defines or names a metaclass.

<!-- table headline -->

Vantage, unchanged tests, no budget. The combined order selects 89 of 96 draft affected tests, before 74, and 68 unaffected ones, before 68.

<!-- end headline -->

**Nothing here measures new projects.** The 24 Vantage projects were opened on December 30, 2026, and their missed
tests led to this method. They are development data now, like the 560 older changes. The
[first result](../vantage-v1/README.md) on them stays as it was. All labels are source judgments drafted by agents,
and human review is pending. Production selection is unchanged. Keep the full test suite as the gate.

[Contract](CONTRACT.md) · [All budgets and test IDs](DETAILS.md) ·
[Evaluator](../../scripts/evaluate_metaclass_flow.py) · [Recount](../../scripts/recount_metaclass_flow.py) ·
[Tests](../../tests/test_evaluate_metaclass_flow.py)

## What is added

* The metaclass runs as code. Its `__new__` and `__init__` get the class name, the bases and the namespace in the
  order in which Python passes them.
* The finished class has the attributes that the metaclass left in the namespace. `__set_name__` and
  `__init_subclass__` run after that.
* Properties and methods of the metaclass work on the class object, and `__call__` of the metaclass runs when the
  class is called.
* A registry that the metaclass fills is ordinary project state. A later loop reads what was stored.

Two separately written checkers read the source again, one for arrivals and one for avoidances. Each proof goes to the
checker of its kind. Only a proof that producer and checker share is used.

## What is refused

The [contract](CONTRACT.md#4-what-is-refused) has the full list. The main cases are a metaclass with `__prepare__` or
its own attribute access, a metaclass that derives from an outside class other than `abc.ABCMeta`, a second class
from one statement, and a class that also has an outside base with unknown behavior. Then no claim is made and the
earlier decision stands.

[Section 7](CONTRACT.md#7-errors-of-the-parent-that-are-not-repeated) lists the errors of the parent method that the
extension does not repeat.

## Which changes are asked

A change is asked when a captured class in either revision derives from `type` or `abc.ABCMeta`, or when a class
statement has `metaclass=`. In one of the nine changes, `vantage_109`, the only such statement names `ABCMeta` itself.
This is read from the syntax tree. No project, test or case name plays a part.

<!-- table scope -->

| Change | Project | Population | Classes |
| --- | --- | --- | --- |
| `atlas_wrapped` | paulroujansky/pydeco | history | `pydeco/decorator.py::MC`, `pydeco/decorator.py::Wrapper` |
| `batch_factory` | podio/valideer | history | `valideer/base.py::_MetaValidator` |
| `control-metaclass` | historical examples | history | `src/ink/reader.py::Problem` |
| `life_representation` | chrisbouchard/easyrepr | history | `easyrepr/descriptor.py::EasyRepr`, `easyrepr/descriptor.py::_EasyReprBootstrap` |
| `recv_document` | chireiden/python-ass | history | `ass/data.py::_WithFieldMeta`, `ass/line.py::_Line` |
| `vantage_061` | modulus-sa/abcmd | vantage | `abcmd/__init__.py::Command`, `abcmd/__init__.py::MetaCommand` |
| `vantage_109` | ntamas/aio-usb-hotplug | vantage | `src/aio_usb_hotplug/backends/base.py::USBBusScannerBackend` |
| `vantage_308` | clayman083/config | vantage | `src/config/abc.py::BaseConfig`, `src/config/abc.py::Config` |
| `vantage_341` | scolby33/easy_config | vantage | `src/easy_config/__init__.py::EasyConfig`, `src/easy_config/__init__.py::_InheritDataclassForConfig` |

<!-- end scope -->

Every other change keeps its sealed answer in every order. Inside the changes above an earlier proof also stays in
use, with one exception. If one method finds a proof that a test arrives at the change and the other one that it does
not, neither proof is used, even when a checker refuses one of the two. That did not happen here.

## Comparison with the sealed answers

The extension also corrects some errors of the earlier method in programs without a metaclass. So one run asked it
about all 584 changes and compared its proofs with the sealed ones. This is a measurement. No order uses its result.

<!-- table regression -->

| What | Number |
| --- | ---: |
| changes asked | 584 |
| changes that define or name a metaclass | 9 |
| tests asked | 4,248 |
| sealed proofs compared | 1,222 |
| sealed proofs that the extended method repeats | 1,221 |
| sealed proofs that it does not repeat | 1 |
| of these, after an internal stop | 0 |
| unproved tests with another open obligation | 10 |
| no proof any more, arrival, affected | 1 |

<!-- end regression -->

These sealed proofs are not repeated in the same form. They still stand in every order, and the reason shows why the
corrected method does not support them. An internal stop is a defect or a limit of the new code and says nothing about
the sealed proof. [DETAILS.md](DETAILS.md#new-proofs-in-other-changes) lists proofs that only the corrected method
gives.

<!-- table departures -->

| Change | Test | Proof | Departure | Label | Reason |
| --- | --- | --- | --- | --- | --- |
| `safe_wait` | `tests/test_aioevents.py::TestWorker.test_should_call_handler_with_consumed_event_in_another_loop` | arrival | no proof any more | affected | paths: class attribute that may be a descriptor |

<!-- end departures -->

## Results

U and X are uncertain and unclassified picks. The parent is the milestone 94 order. The lines marked milestone 96
show the combined order before this study. For Vantage that is the sealed first order of milestone 97.

### Vantage, development, unchanged tests, no budget

<!-- table vantage-unchanged -->

| Order | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 144 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| `combined`, milestone 96 | 142 | 74 | 68 | 22 | 86 | 0 | 0 | 52.11% | 77.08% | 62.18% |
| `additions` | 160 | 89 | 71 | 7 | 83 | 0 | 0 | 55.62% | 92.71% | 69.53% |
| `cuts` | 141 | 73 | 68 | 23 | 86 | 0 | 0 | 51.77% | 76.04% | 61.60% |
| `combined` | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| `unconditional` | 156 | 88 | 68 | 8 | 86 | 0 | 0 | 56.41% | 91.67% | 69.84% |

<!-- end vantage-unchanged -->

### Vantage, development, whole head, no budget

<!-- table vantage-whole-head -->

| Order | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 168 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| `combined`, milestone 96 | 166 | 98 | 68 | 22 | 86 | 0 | 0 | 59.04% | 81.67% | 68.53% |
| `additions` | 184 | 113 | 71 | 7 | 83 | 0 | 0 | 61.41% | 94.17% | 74.34% |
| `cuts` | 165 | 97 | 68 | 23 | 86 | 0 | 0 | 58.79% | 80.83% | 68.07% |
| `combined` | 181 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| `unconditional` | 180 | 112 | 68 | 8 | 86 | 0 | 0 | 62.22% | 93.33% | 74.67% |

<!-- end vantage-whole-head -->

### Vantage under a budget, unchanged tests

Each cell counts affected, unaffected and unknown picks.

<!-- table vantage-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| `parent` | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| `additions`, milestone 96 | 15 / 8 / 0 | 37 / 25 / 0 | 55 / 38 / 0 | 73 / 61 / 0 | 74 / 71 / 0 |
| `additions` | 15 / 8 / 0 | 38 / 25 / 0 | 59 / 38 / 0 | 83 / 61 / 0 | 89 / 71 / 0 |
| `cuts`, milestone 96 | 16 / 7 / 0 | 37 / 23 / 0 | 54 / 35 / 0 | 72 / 58 / 0 | 73 / 68 / 0 |
| `cuts` | 16 / 7 / 0 | 37 / 23 / 0 | 54 / 35 / 0 | 72 / 58 / 0 | 73 / 68 / 0 |
| `combined`, milestone 96 | 16 / 7 / 0 | 37 / 23 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |
| `combined` | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |
| `ranking`, milestone 96 | 16 / 7 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| `ranking` | 17 / 6 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| `combined-ranking`, milestone 96 | 16 / 7 / 0 | 38 / 22 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |
| `combined-ranking` | 17 / 6 / 0 | 40 / 21 / 0 | 60 / 34 / 0 | 84 / 57 / 0 | 89 / 68 / 0 |
| `unconditional`, milestone 96 | 16 / 7 / 0 | 37 / 23 / 0 | 54 / 35 / 0 | 72 / 58 / 0 | 73 / 68 / 0 |
| `unconditional` | 16 / 7 / 0 | 38 / 23 / 0 | 58 / 35 / 0 | 82 / 58 / 0 | 88 / 68 / 0 |

<!-- end vantage-unchanged-budgets -->

### Vantage with the second label draft, unchanged tests

<!-- table second-unchanged -->

| Order | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 144 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| `combined`, milestone 96 | 142 | 80 | 62 | 22 | 86 | 0 | 0 | 56.34% | 78.43% | 65.57% |
| `additions` | 160 | 95 | 65 | 7 | 83 | 0 | 0 | 59.38% | 93.14% | 72.52% |
| `cuts` | 141 | 79 | 62 | 23 | 86 | 0 | 0 | 56.03% | 77.45% | 65.02% |
| `combined` | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| `unconditional` | 156 | 94 | 62 | 8 | 86 | 0 | 0 | 60.26% | 92.16% | 72.87% |

<!-- end second-unchanged -->

### Differences on Vantage

Points on unchanged tests without a budget, from 2,000 paired draws of projects with seed 438. The last column leaves
out one project at a time. More draws do not make 24 known projects representative.

<!-- table draws -->

| Order | Against | Rate | Points | 95% of draws | One project left out |
| --- | --- | --- | ---: | ---: | ---: |
| `additions` | milestone 96 | precision | +4.59 | +0.00 to +12.72 | +0.68 to +5.19 |
| `additions` | milestone 96 | recall | +15.62 | +0.00 to +39.39 | +2.44 to +17.24 |
| `additions` | milestone 94 | precision | +4.93 | +0.00 to +13.10 | +1.02 to +5.57 |
| `additions` | milestone 94 | recall | +16.67 | +0.00 to +39.82 | +3.66 to +18.39 |
| `cuts` | milestone 96 | precision | +0.00 | +0.00 to +0.00 | +0.00 to +0.00 |
| `cuts` | milestone 96 | recall | +0.00 | +0.00 to +0.00 | +0.00 to +0.00 |
| `cuts` | milestone 94 | precision | +1.08 | +0.00 to +4.29 | +0.00 to +1.33 |
| `cuts` | milestone 94 | recall | +0.00 | +0.00 to +0.00 | +0.00 to +0.00 |
| `combined` | milestone 96 | precision | +4.58 | +0.00 to +12.65 | +0.67 to +5.18 |
| `combined` | milestone 96 | recall | +15.62 | +0.00 to +39.39 | +2.44 to +17.24 |
| `combined` | milestone 94 | precision | +5.99 | +0.32 to +14.67 | +2.11 to +6.67 |
| `combined` | milestone 94 | recall | +16.67 | +0.00 to +39.82 | +3.66 to +18.39 |

<!-- end draws -->

### Meridian panel, unchanged tests, no budget

<!-- table panel-unchanged -->

| Order | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `combined`, milestone 96 | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `additions` | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |
| `cuts` | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `combined` | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `unconditional` | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |

<!-- end panel-unchanged -->

### All 560 changes, unchanged tests, no budget

<!-- table history-unchanged -->

| Order | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `combined`, milestone 96 | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `additions` | 2,658 | 1,471 | 770 | 57 | 1,351 | 417 | 0 | 65.64% | 96.27% | 78.06% |
| `cuts` | 2,610 | 1,447 | 750 | 81 | 1,371 | 413 | 0 | 65.86% | 94.70% | 77.69% |
| `combined` | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `unconditional` | 2,653 | 1,466 | 770 | 62 | 1,351 | 417 | 0 | 65.56% | 95.94% | 77.90% |

<!-- end history-unchanged -->

The panel is part of the 560 changes. Vantage is not, and the two are never added up.

## Tests that moved

Changes to the combined order against milestone 96. The label is the first draft, and the second one where it
differs.

<!-- table moved -->

| Change | Test | Effect | Label | Tier | Assumptions |
| --- | --- | --- | --- | --- | --- |
| `vantage_061` | `tests/test_abcmd.py::test_Command_caches_templated_functions` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_calls_handle_error_on_subprocess_error` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_creates_callables_and_proper_naming` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_dont_run_prevents_calling_run` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_init_arguments` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_instantiated_more_times` | added | affected | confirmed | dependency: pytest, opaque: method.items, plugin: pytest-mock |
| `vantage_061` | `tests/test_abcmd.py::test_Command_run` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_run_templates` | added | affected | confirmed | dependency: pytest, opaque: method.items, plugin: pytest-mock |
| `vantage_061` | `tests/test_abcmd.py::test_Command_runs_run_before_and_run_after_if_they_are_defined` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_stops_if_handle_error_returns_False` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_subclassing_keeps_templates_from_all_parent_classes` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_Command_subclassing_with_overwriting_templates_as_methods_and_calling_super` | added | affected | confirmed | dependency: pytest, opaque: method.items |
| `vantage_061` | `tests/test_abcmd.py::test_error_handler_decorator` | added | affected | confirmed | dependency: pytest |
| `vantage_308` | `tests/config_test.py::TestConfigInheritance.test_inherit_fields_from_base` | added | affected | confirmed | dependency: pytest, dependency: ujson, opaque: builtins.iter, opaque: method.__delitem__, opaque: method.items |
| `vantage_308` | `tests/config_test.py::TestConfigWithNested.test_set_defaults` | added | affected | confirmed | dependency: pytest, dependency: ujson, opaque: builtins.iter, opaque: method.__delitem__, opaque: method.items |

<!-- end moved -->

New proofs that move no test in the combined order:

<!-- table quiet -->

| Change | Proof | Outcome | Label | Tests |
| --- | --- | --- | --- | ---: |
| `life_representation` | reach | reached | affected | 1 |
| `vantage_061` | reach | reached | affected | 1 |
| `vantage_308` | reach | reached | affected | 4 |

<!-- end quiet -->

Projects by unchanged tests without a budget. Helped means a new affected pick or a removed unaffected one. Harmed
means the opposite.

<!-- table projects -->

| Population | Order | Helped | Harmed |
| --- | --- | --- | --- |
| All 560 changes | `additions` | none | none |
| All 560 changes | `cuts` | none | none |
| All 560 changes | `combined` | none | none |
| Meridian panel | `additions` | none | none |
| Meridian panel | `cuts` | none | none |
| Meridian panel | `combined` | none | none |
| Vantage, development | `additions` | clayman083/config, modulus-sa/abcmd | none |
| Vantage, development | `cuts` | none | none |
| Vantage, development | `combined` | clayman083/config, modulus-sa/abcmd | none |

<!-- end projects -->

No protected test leaves any order. The evaluator and the recount both stop if one does.

## What is still wrong in these changes

Unchanged tests that the combined order misses or selects against the first draft, with the first open obligation.
[DETAILS.md](DETAILS.md#tests-that-are-still-wrong) names each test with all its reasons.

<!-- table remaining -->

| Change | Now | Label | Obligation | First reason | Tests |
| --- | --- | --- | --- | --- | ---: |
| `atlas_wrapped` | selected | unaffected | paths | dynamic namespace | 5 |
| `batch_factory` | selected | unaffected | paths | dynamic namespace | 52 |
| `life_representation` | selected | unaffected | callbacks | easyrepr/descriptor.py::EasyRepr.__call__#1 through EasyRepr via test discovery | 1 |
| `vantage_061` | selected | unaffected | paths | dynamic call arguments | 1 |
| `vantage_341` | selected | unaffected | paths | dynamic call arguments | 1 |

<!-- end remaining -->

Proofs that a checker did not confirm. No order uses them.

<!-- table refused -->

| Change | Proof | Test | Answer of the checker |
| --- | --- | --- | --- |
| `vantage_341` | reach | `tests/test_easy_config.py::test_load_environment` | disagrees: the assumption dependency distutils is missing |

<!-- end refused -->

## How the method was checked

* **Authored programs.** 527 small programs with a known answer, 313 of them written to mislead the producer. It
  proves every claim that the first table requires. It makes a wrong claim about two programs, as the sealed method
  does, and the checkers refuse both.
* **Generated programs.** 8,050 programs from a grammar, compared with a model that replays each choice. 6,383 claims,
  no wrong one. 69 true avoidances stay unproved, all after a deleted class attribute. The checkers also refused all
  3,375 false records.
* **Altered records.** The fields of two valid records of an authored project were changed one at a time. The checkers
  accepted no copy with a false claim.
* **Two searches for wrong claims.** An agent without a part in the code wrote 409 programs against the producer, and a
  second one 101 more after the first measurements. Several wrong claims had passed both sides, because the contract or
  a rule of the sealed method was wrong. The contract, the producer and the checkers were corrected before the study
  was sealed.
* **All 584 changes.** Earlier complete runs lost 47, 34 and 3 sealed proofs to defects of the new code. These are
  repaired.

All answers come from the language reference and from knowledge of CPython. Nothing was run to confirm them.

**Errors of the sealed method.** The two searches showed six kinds of wrong avoidance that producer and checker of
milestones 95 to 97 both accept, also without a metaclass. The [known
limits](../operation-reach-v1/LIMITS.md#wrong-avoidance-claims-that-both-implementations-accept) list them. The
comparison above shows what they mean for the measured results: no withdrawal depends on them.

## Cost

On 12 older changes, up to 12 tests each, the extended producer needs 9% more processor time than the sealed one, by
the median of three rounds in alternating order. The study uses it for the nine changes above alone. The
[resource limits](../operation-reach-v1/PERFORMANCE.md) that the sealed method misses were not measured again. On the
Traitlets workload of that study every search now stops at a call of `globals()` instead of the metaclass.

## Limits

* Nine of 584 changes define or name a metaclass, so this study says little about how often the method helps.
* All 15 new tests come from two projects, 13 from `vantage_061` and 2 from `vantage_308`. Without the first one the
  recall on Vantage rises by 2.4 points and the precision by 0.7. No unaffected pick is removed anywhere.
* Errors that producer and checker share can still exist. An independent review of about 100 more programs, just before
  the study was sealed, found one more kind. It is repaired here and stays in the sealed method.
* The method was written after the labels of these tests were known. Only other projects can show transfer.
* Two unaffected tests on Vantage stopped at a metaclass before. Both stay selected, because each now stops at
  a call whose arguments are not known.
* In `vantage_341` one arrival proof is refused. `distutils` left the standard library with Python 3.12, and the record
  does not name it as an assumption.
* Names that newer Python releases add to a namespace are not modeled, as the contract says.
* Both label drafts and all code come from the same kind of author and can share an error.
* A proof says that an edited operation starts, or that no followed path starts one. It does not say that a test
  fails.

## Reproduce

```sh
make test-metaclass-flow
make evaluate-metaclass-flow
make verify-metaclass-flow
make metaclass-scenarios-smoke
```

`evaluate-metaclass-flow` compares the run with the [receipt](receipt.json) and writes `reports/metaclass-flow.json`.
`verify-metaclass-flow` runs the tests, repeats the study with two hash seeds in forward and reversed file order,
and recounts every total. `python -m scripts.evaluate_metaclass_flow --verify --all` also repeats the comparison with
the sealed answers. The [original receipt](first-receipt.json) preserves the first run byte for byte.

The [PR #187 integration receipt](pre-31216-receipt.json) differs only in `program.closure`, the digest of the evaluator and its
local dependencies. The first run preceded the PR #187 fix for a failure in the path avoidance search.
Of the 588 source files in that digest, only `scripts/evaluate_path_closure.py` changed. The original receipt
still pins the same report, predictions, parent data, methods, comparison rows and totals. A regression test
pins the first receipt and checks that the integration receipt changes only that dependency digest.

The [Python compatibility receipt](receipt.json) updates the digest of
`scripts/metaclass_avoid_check_machine.py` and the enclosing `program.closure`.
The report and all decisions remain sealed against the same measurements.
