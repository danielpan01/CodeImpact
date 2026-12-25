# First fresh result

**No affected ID was recovered or lost against any reference.** In the
[first receipt](fresh-first.json) all 11 arms return the same ordered IDs
on each of the four cases. This holds for `helper`, `factory` and
`combined` against `shipped`, `async`, `policy`, `transfer`, `http`,
`scope`, `package` and `batch`. Removing the one direct edit preserves
the ties at 1, 3, 5, 10 and all recommendations. No case, pool and
budget clears the required fresh gain.

| Pool, all recommendations | Affected found | Missed | Unaffected recommended | Uncertain recommended |
| --- | ---: | ---: | ---: | ---: |
| `whole_head` | 39 of 49 | 10 | 6 | 0 of 3 |
| `unchanged` | 38 of 48 | 10 | 6 | 0 of 3 |

The [screen](screen/TRACE.md) retained two exported-helper cases and
two file pipelines from 80 pins and 3,386 pairs. It excluded one project
with shared history. The [ledger](screen/search.json) preserves the
exclusions and quota stops. The [100 draft labels](screen/annotations.json)
count discovered definitions, including nested ones. Independent review
is pending. Affected means a direct edit or source-supported reach.
These judgments make no claim about execution or test failures.

## Exported helpers

### Partial JSON Parser exposed all ten misses

[This case](screen/helper_partial.json) returned an empty list in both pools.
The first missing call differs across three groups.

* **Star import of the package API.** The missed IDs are
  `tests/test_examples.py::test_arr`, `tests/test_examples.py::test_error`,
  `tests/test_examples.py::test_num`, `tests/test_examples.py::test_obj`,
  `tests/test_examples.py::test_singletons` and
  `tests/test_examples.py::test_str`. The example module imports the
  package and the options module at lines 10–11. None of those six
  definitions has a call edge to `parse_json`. Inside the library,
  `parse_json → ensure_json` is present, but the calls from
  `ensure_json` to the fixers and from `fix_fast` to `_fix` are absent.
  The draft traces identify which concrete inputs delegate to `_fix`.
* **The re-exported fixer.** `tests/test_examples.py::test_fix`
  calls `fix("[")` at line 99. The package initializer explicitly
  imports `fix` from `core.complete` at line 2. The graph contains
  both module imports and the internal calls
  `fix → _fix → complete_any → skip_blank`, but no test-to-`fix` call.
  The opening bracket also takes `complete_arr` to `skip_blank` at
  index one, exercising the edited exception handling at
  `core/complete.py:32–36` on both sides. For
  `tests/test_examples.py::test_consistency` and
  `tests/test_examples.py::test_consistencies`, the graph gets as far as
  `consistent` at lines 134 and 141. Its call to `fix` at 117 is missing.
* **Timed callback.** `tests/test_performance.py::test_complete_json_faster`
  imports the package export at line 8 and passes a lambda calling
  `fix(json_string, 0)` to `timeit` at line 24. The only outgoing call
  recorded for that definition is to `deep_json` in its decorator.

The module imports supplied no retained fallback here. The receipt has
no added witness or exclusion explaining an internal rule choice. The
edge gaps above are observable without inferring a particular rejection
reason. The fixed bypass `tests/test_examples.py::test_fix_fast` truncates
before `_fix` and was absent. The generated-input judgments
`tests/test_hypotheses.py::test_fine_json`,
`tests/test_hypotheses.py::test_partial_json` and
`tests/test_performance.py::test_incomplete_json_faster` remain uncertain
and unselected.

### Crossplane retained all 35 affected definitions

[Crossplane](screen/helper_lexer.json) contributes the only direct edit,
`tests/test_parse.py::test_non_unicode`, first in `whole_head`. Of the 34
unchanged recommendations, ten use resolved calls through
`compare_parsed_and_built → parse → lex`. The other 24 use conservative
module and import paths. There are no false positives here.

The operation witness `tests/test_parse.py::test_config_with_comments`
ranks 27th in `whole_head` and 26th in `unchanged`. Source passes the
pinned configuration path to the re-exported `parse` at line 492.
`crossplane/parser.py:219` creates the generator. The loop at line 78
pulls the first token, entering the changed open at `lexer.py:148`.
The graph contains `parse → lex` but lacks the test-to-`parse` call.
The retained witness goes through the test module and package initializer
to the lexer **module**. It does not establish generator consumption.
The independent control `tests/test_parse.py::test_combine_parsed_missing_values`
passes dictionaries straight to the combiner and was absent. This case
tests a helper at file opening, before any record-dependent decision.

## File pipelines and all six false positives

**[Poyo](screen/helper_poyo.json) has four false positives.** The
pytest fixture reads the parametrized YAML file at
`tests/test_parser.py:9–13`. The first distinguishing fact is whether
the file contains a multiline block scalar. Only
`tests/test_parser.py::test_parse_multiline_string` and
`tests/test_parser.py::test_parse_string` reach the comprehension variable
rename at `src/poyo/parser.py:231`. They rank second and third in both
pools. None of the following samples can select that callback.

| Unaffected ID | Input |
| --- | --- |
| `tests/test_parser.py::test_parse_list_objects` | `list-objects.yml` |
| `tests/test_parser.py::test_parse_string_lists` | `lists.yml` |
| `tests/test_parser.py::test_parse_string_no_newline` | `no-newline.yml` |
| `tests/test_parser.py::test_parse_string_no_newline_list` | `no-newline-list.yml` |

All six witnesses take the same conservative route through the test
module and `poyo/__init__.py` to the parser module. No call connects
those tests to `parse_string`, and the graph lacks the rule callback
from `find_match` to `parse_multiline_str`. The first pick is the
object-list false positive. The predeclared list control ranks fourth.

**[Readsql](screen/helper_readsql.json) has two false positives.**
The nested `tests/test_files.py::test_read_file_wrap.test_read_file`
and outer `tests/test_files.py::test_read_file_wrap` rank first and
third in both pools. They share one source path. The helper passes the
pinned SQL file to `read_file`, where the loop over pinned substitution
rules at base lines 32–33 becomes a call to `read` at head line 32.
The receipt resolves the calls into `read_file`. The separate string
control `tests/test_strings.py::test_distinct` enters `read` directly
and was absent.

The false positives are
`tests/test_files.py::test_read_python_multifile_wrap.test_read_python_multifile`
and `tests/test_files.py::test_read_python_multifile_wrap`, second and
fourth. Their calls to the edited `command_line_file` resolve correctly.
The first distinguishing fact is the two `.py` paths. Both take the
unchanged first branch before the revised SQL dispatch. The second fact
is `nothing=True`, which also bypasses the write branch. Function entry
alone cannot distinguish these paths.

The sample therefore exercises two different forms of data delivery
and two different paths through package exports. The retained paths
show why a correct recommendation can still lack operation-level
evidence. No new helper or factory witness in the receipt changed any
of these outcomes.
