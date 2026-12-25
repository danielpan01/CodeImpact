# Valideer dispatch and collection

**All 52 draft false positives stay selected.** The new diagnostic traces
three unchanged callers through the exported parser. One reaches both
edits. Two stop at an earlier factory. Neither outcome changes a rank,
an edge or a recommendation. All ten affected unchanged definitions
and the direct edit remain selected.

The [capture](../batch-pipeline-v1/screen/batch_factory.json) and
[draft judgments](../batch-pipeline-v1/screen/annotations.json) are
development material. The traces assume the project's legacy dependency
environment, normal import and unittest behavior, and successful setup.
No target code ran. A single range applies to both revisions. Arrows
separate inclusive base and head ranges. Paths below start under
`valideer/`. Use the stable ID prefix
`valideer/tests/test_validators.py::TestValidator.` for every method
unless another class is named.

## From a test argument to the first successful factory

1. In `tests/test_validators.py`, line 8 imports the package as `V`.
   The two stars in `__init__.py:1–2` run in order. The explicit list
   at `base.py:7–11` exports `parse`. The list at `validators.py:9–15`
   excludes it, even though that module imports it on line 1.
   `TestValidator` at line 26 binds the resulting parser as a static
   method on line 28.
2. `test_condition` defines `is_odd` at 520–521. The first tuple at
   533 also builds an instance and reads methods from the local class
   at 524–531. The first loop value is the function itself. Lines
   534–536 pass it as `obj` to `self._testValidation` at
   958–975 → 969–986. Its first statement calls `self.parse(obj)` at
   960 → 971. The static binding forwards just that argument.
   `test_int` at 68–70 and `test_float` at 79–81 take the same helper
   path with a builtin class.
3. In `base.py::parse` at 60–165, default options skip 136–142.
   These arguments are neither validator instances nor validator
   subclasses at 146–149. The dictionary at 13 starts empty.
   Its metaclass writer at 210–215 uses declared names, and
   `register` at 191–195 takes a key. The captured declarations use
   string names. The registration test passes `"to_int"` at
   775 → 786. None of the three supplied objects is a registered key.
   The failed lookup at 152 enters the loop at 154–157.
4. The factory list starts empty at `base.py:14`. The decorator at
   198–206 inserts each function at **index zero** on 205. The base
   class at 218–269 exposes it through a static method at 269.
   `compat.py:25–32` reconstructs that class with the metaclass and
   copies its namespace. The provider imports the base at line 1.
   The eight decorators below use the inherited registration method.
   Their positions establish the order. At `base.py:155` the parser
   calls each factory with the original argument and breaks on the
   first non-None value at 156–157.

Each factory ID has prefix `valideer/validators.py::`. The table is
in **search order**. An unattempted factory contributes no call.

| Factory | Decorator | Guard | Local function | Builtin class |
| --- | ---: | ---: | --- | --- |
| `_ObjectFactory` | 712 | 721 | No dict | No dict |
| `_HeterogeneousSequenceFactory` | 551 | 557 | No tuple | No tuple |
| `_HomogeneousSequenceFactory` | 509 | 515 | No list | No list |
| `_PatternFactory` | 459 | 462 | No compiled pattern | No compiled pattern |
| `_TypeFactory` | 315 | 318 | No class | Accepts at 319 |
| `_ConditionFactory` | 232 | **235** | Accepts at 236 | Unattempted |
| `_NonNullableFactory` | 160 | 163 | Unattempted | Unattempted |
| `_NullableFactory` | 129 | 132 | Unattempted | Unattempted |

Line 429 supplies the compiled pattern type. For the local function,
the guard at 235 changes from routine recognition to a callable check
that excludes classes. The function passes both checks. The return
at 236 enters `Condition.__init__` at 204–208. Its own changed guard
at 205 likewise accepts the function. For the builtin classes,
`Type.__init__` at 299–303 stores the accepted type. Even though
a class is callable, dispatch has stopped before line 235.

## The independent test-module path

The [prior receipt](../batch-pipeline-v1/fresh-first.json) retains a
single conservative edge from each unchanged selection to
`valideer/tests/test_validators.py::<module>`. Line 3 adds a
`wraps` import. The class body also registers the new
`test_condition_partial` method at head 550–559. **The first missing
fact for all 52 controls is isolation of this change in module
initialization and test registration.** The parser analysis does not
prove that collection, test setup or inherited methods are unaffected.
A bypass for one input cannot clear that independent path. No
exclusion or substitute call path is authorized.

Shared setup at 30–45 assigns a property policy, resets type names
and parses a composite object. `validators.py:721–732` strips property
key markers before classifying their values. The values here use
named schemas, existing validators and earlier factories. In contrast,
the subclass overrides setup at 985–1000 → 996–1011. Its value
`"+number"` at 989 → 1000 passes the edited guard before a prefix
factory accepts it. That difference matters even when the methods
have the same unqualified name. The other subclass at 978–980 →
989–991 supplies a distinct parser binding. Inherited executions are
outside the indexed set of direct definitions.

## Affected definitions

The following source review covers every affected judgment. Only the
`test_condition` row below receives a new machine trace. The other
two machine traces are the type controls.

| Method | Base → head | Source route to the edit |
| --- | --- | --- |
| `test_condition_partial` | Added 550–559 | Direct edit. At 554–557 the new test supplies a wrapped partial and directly constructs a condition. |
| `OptionalPropertiesTestValidator.test_required_properties_global` | 1002–1010 → 1013–1021 | Its own setup passes the prefixed schema value above. |
| `test_adapts` | 657–706 → 668–717 | The decorator supplies two `+string` values at 661 → 672. Sequence parsing visits the guard before the prefix factory. |
| `test_allof` | 498–509 | The lambda at 506 is a schema. The composite parses each component at `validators.py:51`. |
| `test_chainof` | 511–517 | Explicit construction at 513 enters the changed constructor directly. |
| `test_condition` | 519–548 | The first local function reaches 235 and 205. Later direct constructor uses at 547–548 are independent. |
| `test_error_message_json_type_names` | 929–956 → 940–967 | The schema value `?string` at 940 → 951 passes the guard. |
| `test_nonnullable` | 483–491 | The prefixed schemas at 488 reach 235 before prefix handling. |
| `test_nullable` | 441–448 | Lines 442 and 446 contain prefixed schema values. |
| `test_nullable_with_default_object_property` | 458–481 | The value `?integer` at 463 reaches the object parser via 471. |
| `test_schema_errors` | 754–764 → 765–775 | The first unknown scalar at 756 → 767 reaches the changed check before rejection. |

## The 52 retained controls

These groupings describe the source judgments for both revisions.
Each has the independent registration blocker above. The diagnostic
makes no claim that every input of a method was enumerated.

### Adapters, decorators and defaults · 9

`AdaptBy` and `AdaptTo` take callable arguments at
`validators.py:239–286`. Their resulting instances take the existing
validator branch. The decorator paths at `base.py:272–324` parse
ordinary parameter or return schemas. The callable default at test
line 454 goes into `Nullable`'s default slot at `validators.py:107`.
The registration at 775 → 786 stores an existing adapter by name.

| Test method | Base lines | Head lines |
| --- | ---: | ---: |
| `test_accepts` | 599–627 | 610–638 |
| `test_adapt_by` | 566–573 | 577–584 |
| `test_adapt_to` | 575–586 | 586–597 |
| `test_adapts_kwargs` | 720–732 | 731–743 |
| `test_adapts_varargs` | 708–718 | 719–729 |
| `test_adapts_varargs_kwargs` | 734–752 | 745–763 |
| `test_nullable_with_default` | 450–456 | 450–456 |
| `test_register` | 773–780 | 784–791 |
| `test_returns` | 629–655 | 640–666 |

### Mappings, properties and composites · 20

The mapping constructor parses keys and values at
`validators.py:573–580`. The object factory at 721–732 splits
property names and the constructor at 645–655 parses the values.
A leading sign on a property **key** does not introduce a prefixed
schema value. The two complex tests also reuse shared setup.

| Test method | Base lines | Head lines |
| --- | ---: | ---: |
| `test_adapt_missing_property` | 289–291 | 289–291 |
| `test_adapt_ordered_dict_mapping` | 558–564 | 569–575 |
| `test_adapt_ordered_dict_object` | 550–556 | 561–567 |
| `test_additional_properties_parse_parameter` | 322–342 | 322–342 |
| `test_additional_properties_schema` | 313–320 | 313–320 |
| `test_complex_adaptation` | 830–871 | 841–882 |
| `test_complex_validation` | 782–828 | 793–839 |
| `test_error_message` | 890–902 | 901–913 |
| `test_error_message_custom_repr_value` | 912–927 | 923–938 |
| `test_ignore_optional_property_errors_parse_parameter` | 221–248 | 221–248 |
| `test_mapping` | 146–155 | 146–155 |
| `test_nested_parsing` | 386–421 | 386–421 |
| `test_no_additional_properties` | 293–301 | 293–301 |
| `test_object` | 157–166 | 157–166 |
| `test_parsing_additional_properties` | 344–384 | 344–384 |
| `test_parsing_ignore_optional_property_errors` | 250–287 | 250–287 |
| `test_parsing_required_properties` | 193–219 | 193–219 |
| `test_remove_additional_properties` | 303–311 | 303–311 |
| `test_required_properties_global` | 168–176 | 168–176 |
| `test_required_properties_parse_parameter` | 178–191 | 178–191 |

### Types, patterns and sequences · 20

Named and prebuilt validators take the earlier branches at
`base.py:146–160`. The pattern, list and tuple tests have earlier
accepting guards at `validators.py:462,515,557`. Their nested schemas
do not supply a bare predicate. The two direct builtin controls are
the traced type bypasses at 318–319.

| Test method | Base lines | Head lines |
| --- | ---: | ---: |
| `test_anyof` | 493–496 | 493–496 |
| `test_boolean` | 54–58 | 54–58 |
| `test_enum` | 423–433 | 423–433 |
| `test_enum_class` | 435–439 | 435–439 |
| `test_float` | 78–81 | 78–81 |
| `test_fraction` | 588–592 | 599–603 |
| `test_heterogeneous_sequence` | 127–134 | 127–134 |
| `test_homogeneous_sequence` | 118–125 | 118–125 |
| `test_int` | 66–70 | 66–70 |
| `test_integer` | 60–64 | 60–64 |
| `test_none` | 47–52 | 47–52 |
| `test_number` | 72–76 | 72–76 |
| `test_pattern` | 99–102 | 99–102 |
| `test_range` | 104–116 | 104–116 |
| `test_reject_types` | 594–597 | 605–608 |
| `test_sequence_max_length` | 141–144 | 141–144 |
| `test_sequence_min_length` | 136–139 | 136–139 |
| `test_string` | 83–87 | 83–87 |
| `test_string_max_length` | 94–97 | 94–97 |
| `test_string_min_length` | 89–92 | 89–92 |

### Error objects, names and abstract validation · 3

The exception checks use `base.py:22–57`. The local named validator
and the abstract validation method use `base.py:218–263`. Neither
route introduces a bare callable schema.

| Test method | Base lines | Head lines |
| --- | ---: | ---: |
| `test_error_properties` | 904–910 | 915–921 |
| `test_humanized_names` | 873–888 | 884–899 |
| `test_not_implemented_validation` | 766–771 | 777–782 |

## Reproduction and limits

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_helper_factory.py`.
The [diagnostic](../../scripts/helper_factory.py) takes the source
pair and candidate stable IDs. It reads no labels, repository names,
history or caller scores. Before parsing it checks for a wildcard
initializer, a static test binding and the insertion and class-check
syntax. Each revision is bounded to 32 files, 150,000 source characters
and 20,000 syntax nodes. The call accepts up to 128 IDs in eight
test classes. Inheritance is limited to six local classes and the
search supports the eight observed guard forms. Both sides require
an unchanged test, one matching helper, exported parser, accepted
factory and constructor. A missing or ambiguous side yields no
bilateral diagnostic.

The [focused controls](../../tests/test_helper_factory.py) include
renaming, reordered registration, shadowing, changed named keys,
mutated factories, unsupported tuple elements, aliases, alternate
constructors and a one-sided direct edit. This is a bounded source
account of the initial registry and first supported input. Dynamic
plugins, external mutations and arbitrary test execution order remain
outside it. It supplies no negative inference for independent paths.
