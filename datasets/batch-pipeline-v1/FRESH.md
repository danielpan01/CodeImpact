# First fresh result

**No new affected selections and no reduction in draft false positives.**
On each fresh case the [first receipt](fresh-first.json) records the
same order for shipped, async, policy, transfer, HTTP, scope, package,
batch and combined. Removing the one direct edit before applying the
cutoff preserves that tie. At 1, 3, 5, 10 and all, neither candidate
gains, displaces or loses any ID against any reference in either pool.
The [release rule](RELEASE.md) requires a strict fresh affected-count
gain. That condition fails.

The [predeclared screen](screen/PROTOCOL.md) covered 80 projects and
3,580 pairs. The [ledger](screen/search.json) preserves all 51 leads,
45 review exclusions and four stops after a project qualified.
Both selections crossed wildcard exports. One also exercised an edited
first-match predicate. Both occupied wildcard slots under group precedence.
**No fixture-backed batch case qualified.** The subtitle samples used
a suffix outside the pinned allowlist. Other leads lacked eligible
fixture delivery, a permitted input or a supported path. The result
leaves transfer of the new batch proof untested. Cucco is development data.

The [source traces](screen/TRACE.md) and [draft judgments](screen/annotations.json)
cover 81 head definitions, including 19 affected and 62 unaffected.
None is uncertain or unclassified. The judgments describe source reach
under the recorded assumptions. Independent human review is pending.
No analyzed project ran.

## Split Folders · eight unchanged misses

The [change](screen/batch_split.json) relaxes the required-count guard
in `splitfolders/split.py::split_class_dir_fixed` at lines 249–252.
All nine orders are empty. Both pools miss every affected test and
select none of the ten controls. Precision is undefined.

**First missing edge.** The receipt records the test module import at
`tests/test_split.py:7` and the package star import at
`splitfolders/__init__.py:3`. All eight callers have only their
enclosing module edge. None has a call edge to `splitfolders/split.py::fixed`.
The downstream call from `fixed` at 130–138 to the changed helper at
243–270 is already present on both sides. The import edges alone do
not establish that a test calls the exported function. The edit is
inside the helper, one call beyond the export. The batch proof also
requires a modified method, while this is a module-level function.

| Missed stable ID | Call to `fixed` on both sides |
| --- | ---: |
| `tests/test_split.py::test_split_fixed` | 126 |
| `tests/test_split.py::test_split_fixed_simple` | 140 |
| `tests/test_split.py::test_split_fixed_simple_2` | 154 |
| `tests/test_split.py::test_split_fixed_oversample` | 168 |
| `tests/test_split.py::test_split_fixed_oversample_unbalanced` | 183 |
| `tests/test_split.py::test_split_fixed_limit_test` | 192 |
| `tests/test_split.py::test_split_fixed_prefix` | 224 |
| `tests/test_split.py::test_split_fixed_oversample_prefix` | 243 |

The [directory trace](screen/TRACE.md#split-folders) uses only names
and modes in the pinned trees to establish entry into the count check.
No image contents are needed. In the same test module, `test_wrong_input`
also calls `fixed` but stops at input validation. `test_split_ratio`
uses the same directory through another export and bypasses the helper.
Even a correct binding for `fixed` leaves the input guard to establish.

## Valideer · all affected tests already selected

The [capture](screen/batch_factory.json) changes both the callable
factory and constructor. The whole-head pool selects all 63 definitions,
including 11 affected. The unchanged pool selects all 62 remaining
definitions, including ten affected. **All 52 draft false positives
remain in both pools.** The first affected test in the whole-head
order is the added test. The first unchanged one is affected through
subclass setup.

### What the graph establishes

The unchanged witness `TestValidator.test_condition` passes a local
function to `self._testValidation` at line 534. Its outgoing edges in
the receipt cover local class construction and the enclosing module.
The call to the validation helper is missing. The helper also lacks a
resolved edge from `self.parse` at base 960 and head 971 to
`valideer/base.py::parse`. Inside the parser, the call at line 155
has no resolved edge to `valideer/validators.py::_ConditionFactory`.

The [source trace](screen/TRACE.md#valideer) separately establishes
the star-exported parser and reversed factory registration order.
Five earlier factories decline the function. The changed guard at
235–236 then runs. The control `TestValidator.test_int` stops at
the earlier type factory. This is an ordered callable factory search.
It does not exercise matching over a file signature.

The batch arm records no proof. The constructor edit accompanies a
change in a separate test file, outside the single-provider edit
accepted by the [loop proof](LOOP.md). Neither fresh case has any
recorded public-call, registry or new batch proof. There is no fresh
evidence repair to count separately from selection.

### Affected IDs retained in all orders

All Valideer IDs below use the prefix
`valideer/tests/test_validators.py::`. The direct edit has an
after-only witness. All ten other picks use a conservative edge to
the changed test module on both revisions. Their ranks do not establish
a precise path to the provider.

| Qualified name | Whole-head rank | Unchanged rank |
| --- | ---: | ---: |
| `TestValidator.test_condition_partial` | 1 | Direct edit excluded |
| `OptionalPropertiesTestValidator.test_required_properties_global` | 2 | 1 |
| `TestValidator.test_adapts` | 9 | 8 |
| `TestValidator.test_allof` | 15 | 14 |
| `TestValidator.test_chainof` | 18 | 17 |
| `TestValidator.test_condition` | 21 | 20 |
| `TestValidator.test_error_message_json_type_names` | 26 | 25 |
| `TestValidator.test_nonnullable` | 40 | 39 |
| `TestValidator.test_nullable` | 42 | 41 |
| `TestValidator.test_nullable_with_default_object_property` | 44 | 43 |
| `TestValidator.test_schema_errors` | 58 | 57 |

### Why the 52 draft false positives remain

**Shared first blocker.** All 52 retained witnesses are single
conservative edges to `valideer/tests/test_validators.py::<module>`.
The inherited ledger records the same reason for each. Registration
and fixture effects in that module could not be ruled out. A source
judgment that one schema bypasses the changed predicate does not
close that independent module path. Setup also matters. For example,
the subclass setup parses the prefixed value `+number` at head line 1000.
The identically named test on the base class skips that extra setup.

Use the prefix `valideer/tests/test_validators.py::TestValidator.`
for each method below. These groups describe the draft bypasses, while
the retention reason above applies to every group.

* **Adapters, decorators and defaults (9).** Adapter functions and
  default providers are supplied as arguments to existing validators.
  The schema inputs resolve without the changed callable factory.
  `test_accepts`, `test_adapt_by`, `test_adapt_to`, `test_adapts_kwargs`,
  `test_adapts_varargs`, `test_adapts_varargs_kwargs`,
  `test_nullable_with_default`, `test_register`, `test_returns`.
* **Mapping, property and composite inputs (20).** The object factory
  handles property keys at lines 724–727. A prefix in a key does not
  turn the value into a prefixed schema. The nested values here use
  existing validators, named schemas or earlier factories.
  `test_adapt_missing_property`, `test_adapt_ordered_dict_mapping`,
  `test_adapt_ordered_dict_object`, `test_additional_properties_parse_parameter`,
  `test_additional_properties_schema`, `test_complex_adaptation`,
  `test_complex_validation`, `test_error_message`,
  `test_error_message_custom_repr_value`,
  `test_ignore_optional_property_errors_parse_parameter`, `test_mapping`,
  `test_nested_parsing`, `test_no_additional_properties`, `test_object`,
  `test_parsing_additional_properties`, `test_parsing_ignore_optional_property_errors`,
  `test_parsing_required_properties`, `test_remove_additional_properties`,
  `test_required_properties_global`, `test_required_properties_parse_parameter`.
* **Types, patterns and sequences (20).** Named values and existing
  validators resolve before traversal. Class, pattern and sequence
  inputs have earlier accepting factories.
  `test_anyof`, `test_boolean`, `test_enum`, `test_enum_class`, `test_float`,
  `test_fraction`, `test_heterogeneous_sequence`, `test_homogeneous_sequence`,
  `test_int`, `test_integer`, `test_none`, `test_number`, `test_pattern`,
  `test_range`, `test_reject_types`, `test_sequence_max_length`,
  `test_sequence_min_length`, `test_string`, `test_string_max_length`,
  `test_string_min_length`.
* **Error objects and validator behavior (3).** These exercise errors,
  naming and an unimplemented validator, without adding a callable
  schema. `test_error_properties`, `test_humanized_names`,
  `test_not_implemented_validation`.
