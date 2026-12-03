# Fresh real-repository evaluation v6

V6 measures CodeImpact at merged revision `060547c3375a999eb4bc8d582cff9883f7c39ef5`
on six source changes from XMLtodict, python-dotenv, and tokenize-rt.
All three repositories are new to the measured v1–v5 samples. Those earlier
datasets remain regression gates. The v6 run uses the reference engine's
default analysis, discovery, and scoring.

```sh
make evaluate-real-v6
```

The offline replay writes `reports/real-v6-evaluation.json` with exact test IDs,
typed evidence and revision ranges. It checks the first report and discrepancy
baseline after validating the captured Git trees, blobs, licenses, and draft
labels. Its only excluded report field is analysis elapsed time.
[Source and selection records](../datasets/real-v6/README.md) · [Engine hashes](../datasets/real-v6/analyzer.json) · [Frozen inputs](../datasets/real-v6/frozen-inputs.json) · [First measurement](../datasets/real-v6/first-run.json) · [Discrepancy baseline](../datasets/real-v6/baseline.json)

## First measurement

TP, FP, FN, and TN are agreement with the frozen source-based draft labels.
Uncertain definitions are tracked separately. The six cases have 399 discovered
head definitions and 379 discovered base definitions, with zero outside
discovery on either side. A parametrized definition contributes one ID.
The counts treat each change and definition as a pair. Nearby commits can
include the same test. Independent label review is pending.

| Case | Selected / discovered | TP | FP | FN | TN | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 59 / 102 | 5 | 53 | 0 | 43 | 1 / 1 |
| XMLtodict rejects entity declarations | 58 / 101 | 3 | 54 | 0 | 43 | 1 / 1 |
| python-dotenv disables loading by environment flag | 40 / 75 | 5 | 33 | 0 | 30 | 2 / 7 |
| python-dotenv detects interactive shells | 31 / 70 | 10 | 21 | 0 | 36 | 0 / 3 |
| tokenize-rt handles template-string middle tokens | 26 / 26 | 1 | 25 | 0 | 0 | 0 / 0 |
| tokenize-rt preserves named Unicode escapes | 25 / 25 | 3 | 22 | 0 | 0 | 0 / 0 |
| **Overall** | **239 / 399** | **27** | **208** | **0** | **152** | **4 / 12** |

| Case | Resolved call | Conservative module/import | Changed test |
| --- | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 55 | 0 | 4 |
| XMLtodict rejects entity declarations | 55 | 0 | 3 |
| python-dotenv disables loading by environment flag | 0 | 35 | 5 |
| python-dotenv detects interactive shells | 0 | 21 | 10 |
| tokenize-rt handles template-string middle tokens | 18 | 7 | 1 |
| tokenize-rt preserves named Unicode escapes | 17 | 6 | 2 |
| **Overall** | **145** | **69** | **25** |

Precision is **27/235 (11.49%)**, and recall is **27/27 (100%)** within this
frozen sample. Twenty-five of the 27 draft true positives are changed or
added test definitions. The two unchanged ones have resolved evidence.
The four selected uncertain definitions include the two XML streaming memory
cases and two python-dotenv cases whose relevant runtime environment is
unproved. Eight uncertain definitions are unselected. This is a purposive
static sample with no upstream test executions.
[Source-only labels and rationales](../datasets/real-v6/REVIEW.md)

## Where precision breaks down

- **XMLtodict contributes 107 of the 208 draft false positives.** All 107
  have resolved paths ending at `xmltodict.py::parse`. For example,
  `test_simple` uses an ordinary element with text, and
  `test_disable_entities_false_returns_xmlbomb` explicitly bypasses the edited
  handler setup. The call edge is valid in both cases. It establishes entry to
  `parse` while leaving the behavior of its edited declaration handlers open.
- **python-dotenv contributes 54 false positives, all conservative.** The
  flag change sends 27 of them through the changed test module and six
  through the production module. The interactive change sends all 21
  through the production module. Explicit-file `dotenv_values` calls and
  `find_dotenv(usecwd=True)` are source-visible controls that avoid the
  edited behavior.
- **tokenize-rt selects all 51 definitions across its two cases.** Of its
  47 draft false positives, 34 resolve to `src_to_tokens` and 13 use
  changed-test-module fallback. Ordinary source and empty f-string fixtures
  avoid the changed middle-token behavior. Offset defaults have no path
  through the tokenizer.

## XML declaration-handler reachability

`make evaluate-real-v6-xml-declaration` replays the same inputs with
`xml-declaration-v1`. The command checks the preserved reference replay,
source hashes, the successor report hash, and every exact recommendation
delta. The full successor report lists retained IDs and their revision-specific
evidence. [Successor receipt](../datasets/real-v6-successors/xml-declaration-v1.json)
· [Source preservation receipt](../benchmarks/xml-declaration-v1-preservation.json)

In both snapshots of each case, `xmltodict.py::parse` begins at line 199.
The entity-policy change replaces the guarded assignments at lines 356–360
with the expanded declaration callbacks at lines 356–373. The DOCTYPE
change replaces that expanded setup with the smaller block at lines
356–360. Each edit is wholly inside `if disable_entities`. The function's
signature, normal element and text registration, optional comment handler,
and input dispatch are unchanged within each pair.
[Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)
· [DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)

The explicit `False` argument binds to the guard parameter in both revisions
of both cases. For the other removals, the captured input is one complete,
ordinary element tree. A fresh standard-library Expat parser has unchanged
element and text handlers installed before the guard. The input supplies no
unhandled markup or entity references, so assigning a default handler also
has no effect on entity expansion or delivery of these events. The fixed
string goes through the ordinary `Parse(..., True)` branch.
[Python Expat handler reference](https://docs.python.org/3/library/pyexpat.html)

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 59 → 53 / 102 | 5 | 53 → 47 | 0 | 43 → 49 | 1 / 1 |
| XMLtodict rejects entity declarations | 58 → 52 / 101 | 3 | 54 → 48 | 0 | 43 → 49 | 1 / 1 |
| **Overall** | **239 → 227 / 399** | **27** | **208 → 196** | **0** | **152 → 164** | **4 / 12** |

The same six IDs were removed from each case. Every ID has the prefix
`tests/test_xmltodict.py::`.

| Removed suffix | DOCTYPE call lines before → after | Entity policy call lines before → after | Proved bypass |
| --- | ---: | ---: | --- |
| `test_attrib` | 106 → 106 | 106 → 106 | An ordinary element with a literal attribute. |
| `test_attrib_and_cdata` | 118 → 118 | 118 → 118 | Ordinary element, attribute and character data. |
| `test_disable_entities_false_returns_xmlbomb` | 437 → 437 | 442 → 437 | Explicit false binds to the guard parameter and skips all edited registrations. |
| `test_list` | 102 → 102 | 102 → 102 | Repeated ordinary child elements. |
| `test_nested_semi_structured` | 127 → 127 | 127 → 127 | Nested ordinary element and text events. |
| `test_simple` | 21 → 21 | 21 → 21 | Ordinary element and character data. |

No recommendation was added or gained replacement evidence in the measured
sample. The two XML graphs retain all original call edges, including the
edges from the six removed IDs. The other four reports match the original
analyses. Across the sample, resolved recommendations go from 145 to 133.
The 69 conservative and 25 directly changed-test recommendations retain their
evidence. Precision against the draft source labels goes from 27/235 (11.49%)
to 27/223 (12.11%). Recall stays at 27/27.

The DOCTYPE case retains `test_disable_entities_allows_comments_by_default`
with its resolved path to `parse`, and the four draft-affected declaration tests
keep their changed-test evidence. The entity-policy case retains changed-test
evidence for `test_disable_entities_allows_comments_by_default`,
`test_disable_entities_true_rejects_external_dtd`, and
`test_disable_entities_true_rejects_xmlbomb`. Both
`test_streaming_memory_usage` recommendations retain their resolved evidence
and uncertain label. The entity-policy case also retains the custom parser
path in `test_disable_entities_true_attempts_external_dtd`. Independent label
review remains pending.

## XML boolean formatting options

`make evaluate-real-v6-xml-formatting` replays the same snapshots with
`xml-formatting-v1`. It checks both prior v6 replays and pins the
successor's report hash and complete recommendation delta.
[Successor receipt](../datasets/real-v6-successors/xml-formatting-v1.json)
· [Source preservation receipt](../benchmarks/xml-formatting-v1-preservation.json)

The SAX handler class has the same AST in the four pinned XMLtodict
snapshots. In each, `parse` forwards `**kwargs` to `_DictSAXHandler`
at line 337. The constructor stores `xml_attribs` and `force_cdata`
at lines 37 and 41. The start callback checks `xml_attribs` at line 87.
The false branch clears the local attribute result after the parser
has already delivered the element event. The end callback checks
`_should_force_cdata` at line 133. With an exact boolean, the helper
returns at lines 189–192, before its callable branch. Its result controls
whether to allocate a dictionary for text using the proved builtin
constructor. These options leave the Expat declaration handlers
unreachable for the same ordinary markup grammar.
[Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)
· [DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 53 → 50 / 102 | 5 | 47 → 44 | 0 | 49 → 52 | 1 / 1 |
| XMLtodict rejects entity declarations | 52 → 49 / 101 | 3 | 48 → 45 | 0 | 49 → 52 | 1 / 1 |
| **Overall** | **227 → 221 / 399** | **27** | **196 → 190** | **0** | **164 → 170** | **4 / 12** |

The same three IDs were removed from both cases. The prefix is
`tests/test_xmltodict.py::`, and each listed call line applies to both
revisions.

| Removed suffix | Call lines | Proved options |
| --- | --- | --- |
| `test_force_cdata` | 25 | `force_cdata=True` for ordinary element text. |
| `test_minimal` | 16, 17 | Default options on one call and `force_cdata=True` on the other. Both calls qualify independently. |
| `test_skip_attrib` | 110 | `xml_attribs=False` for one element with a literal attribute. |

All retained recommendations keep their exact scores and evidence. The
XML graphs preserve their call edges and the other four analyses match
their prior reports. Across all cases, resolved recommendations go
from 133 to 127. The 69 conservative and 25 directly changed-test
recommendations keep their evidence. Precision against the draft labels
goes from 27/223 (12.11%) to 27/217 (12.44%). Recall stays at 27/27.
Independent label review is pending.

## XML literal attribute prefix

`make evaluate-real-v6-xml-attr-prefix` replays the pinned snapshots with
`xml-attr-prefix-v1`. It verifies the three earlier replays and pins the
successor's report hash and exact recommendation delta.
[Successor receipt](../datasets/real-v6-successors/xml-attr-prefix-v1.json)
· [Source preservation receipt](../benchmarks/xml-attr-prefix-v1-preservation.json)

Both XMLtodict cases call `parse('<a href="xyz"/>', attr_prefix='!')`
at `tests/test_xmltodict.py:114` in both revisions. In each snapshot,
`parse` forwards the option to `_DictSAXHandler` at line 337. The
constructor stores it at line 39. After Expat delivers the ordinary start
event, the handler's namespace field is `None`, so the name helper returns
`href` unchanged. Line 90 constructs `!href`, the inactive postprocessor
leaves the key and value intact, and line 97 builds the local attribute
dictionary. No event in this literal input invokes the changed declaration
handlers.
[Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)
· [DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 50 → 49 / 102 | 5 | 44 → 43 | 0 | 52 → 53 | 1 / 1 |
| XMLtodict rejects entity declarations | 49 → 48 / 101 | 3 | 45 → 44 | 0 | 52 → 53 | 1 / 1 |
| **Overall** | **221 → 219 / 399** | **27** | **190 → 188** | **0** | **170 → 172** | **4 / 12** |

`tests/test_xmltodict.py::test_custom_attrib` is the only recommendation
removed from either case. The edge to `xmltodict.py::parse` is still
present at line 114 in both revisions. Every retained recommendation
keeps its exact score and evidence, including the comment and declaration
tests, uncertain streams, and custom parser cases. The four non-XML
analyses match their prior reports. Resolved recommendations fall from
127 to 125. Precision against the draft labels goes from 27/217 (12.44%)
to 27/215 (12.56%), and recall stays at 27/27. Independent label review
is pending.

The two XMLtodict cases retain 87 draft false positives. This slice
covers the literal `'!'` setting with ordinary, non-namespaced XML and
the verified source handler. Other prefixes and option combinations,
opaque or alternate callbacks, keyword expansion, streams, and
namespace-aware inputs remain outside this proof.


## XML literal text formatting

`make evaluate-real-v6-xml-text-formatting` runs `xml-text-formatting-v1`
against the frozen v6 snapshots. It verifies all earlier v6 replays and
pins the successor report hash and exact recommendation delta.
[Successor receipt](../datasets/real-v6-successors/xml-text-formatting-v1.json)
· [Source preservation receipt](../benchmarks/xml-text-formatting-v1-preservation.json)

In both cases and both revisions, `parse` forwards keyword arguments to
the fresh SAX handler at `xmltodict.py:337`. The constructor stores
`cdata_key` at line 40 and `cdata_separator` at line 42. For
`test_custom_cdata`, `force_cdata=True` selects the ordinary text wrapper
at line 133. Line 137 passes `'_CDATA_'` and the text to `push_data`,
which writes to the local dictionary at line 175. The verified dictionary
constructor is builtin and the postprocessor is inactive.

For `test_semi_structured`, the registered character callback accumulates
ordinary text in the handler's local list. End-element handling joins
that list at line 127. The call at line 122 uses the default empty
separator. The call at line 123 supplies a literal newline and qualifies
independently. Neither ordinary input supplies events that invoke the
edited declaration handlers.
[Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)
· [DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 49 → 47 / 102 | 5 | 43 → 41 | 0 | 53 → 55 | 1 / 1 |
| XMLtodict rejects entity declarations | 48 → 46 / 101 | 3 | 44 → 42 | 0 | 53 → 55 | 1 / 1 |
| **Overall** | **219 → 215 / 399** | **27** | **188 → 184** | **0** | **172 → 176** | **4 / 12** |

Both cases remove only `tests/test_xmltodict.py::test_custom_cdata` at
line 98 and `tests/test_xmltodict.py::test_semi_structured` at lines
122–123. All their call edges remain. Every retained recommendation keeps
its score and evidence, and the four non-XML reports match their prior
results. Resolved recommendations fall from 125 to 121. Precision against
the draft labels rises from 27/215 (12.56%) to 27/211 (12.80%), and recall
stays at 27/27. Independent label review is pending.

The two XMLtodict cases retain 83 draft false positives. The text rule
covers only these exact option values and combinations on the supported
ordinary callback route. Dynamic inputs, alternate formatting, custom
parsers and callbacks, and handler state the analyzer cannot prove keep
their available evidence.


## XML selective CDATA

`make evaluate-real-v6-xml-selective-cdata` runs `xml-selective-cdata-v1`
against the frozen v6 snapshots. It verifies all earlier v6 replays and
pins the successor report hash and exact recommendation delta.
[Successor receipt](../datasets/real-v6-successors/xml-selective-cdata-v1.json)
· [Source preservation receipt](../benchmarks/xml-selective-cdata-v1-preservation.json)

In both pinned cases and revisions, `parse` forwards the flag at
`xmltodict.py:337`, and the fresh handler stores it at line 41.
The end callback consults `_should_force_cdata` at line 133 only
to decide whether to allocate a dictionary for ordinary text.
`False` and `()` return at lines 189–190. `True` returns at
lines 191–192. Nonempty literal tuples compare the ordinary string
element name with exact strings at line 194. These values keep
execution out of the callable fallback and the literal XML cannot
reach the edited declaration handlers.
[Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)
· [DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)

| Removed test in `tests/test_xmltodict.py` | Call line in both revisions | Proved value |
| --- | ---: | --- |
| `test_selective_force_cdata_tuple` | 31 | `('b', 'd')` |
| `test_selective_force_cdata_single_element` | 41 | `('b',)` |
| `test_selective_force_cdata_empty_tuple` | 49 | `()` |
| `test_selective_force_cdata_nested_elements` | 71 | `('c',)` |
| `test_selective_force_cdata_with_attributes` | 79 | `('b',)` |
| `test_selective_force_cdata_backwards_compatibility` | 87, 92 | `True` and `False`, proved independently |

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 47 → 41 / 102 | 5 | 41 → 35 | 0 | 55 → 61 | 1 / 1 |
| XMLtodict rejects entity declarations | 46 → 40 / 101 | 3 | 42 → 36 | 0 | 55 → 61 | 1 / 1 |
| **Overall** | **215 → 203 / 399** | **27** | **184 → 172** | **0** | **176 → 188** | **4 / 12** |

The six IDs above are the only removals in each XMLtodict case. Each
previously had a both-revision recommendation path from the test to
`xmltodict.py::parse`. `test_selective_force_cdata_callable` remains
selected with its both-revision edge at line 61. Retained recommendations
keep their scores and evidence, and all call edges remain. The four non-XML
reports match their earlier results. Resolved recommendations fall
from 121 to 109. Precision against draft labels rises from 27/211
(12.80%) to 27/199 (13.57%), and recall stays at 27/27. Independent
label review is pending.

The XMLtodict cases retain 71 draft false positives. The proof covers
only the verified ordinary handler and the supported literal forms.
Unknown or mixed-type names, alternate XML input or parser bindings,
custom callbacks, and combined formatting overrides keep their
available evidence.

## XML test-local CDATA callback

`make evaluate-real-v6-xml-cdata-callback` replays the frozen v6 inputs
and predecessors, then checks the exact delta and report hash against
`xml-cdata-callback-v1`. The predecessor reproduced from merged `main`
at `7759650` and matched the archived report byte for byte.
[Successor receipt](../datasets/real-v6-successors/xml-cdata-callback-v1.json)
· [Source preservation receipt](../benchmarks/xml-cdata-callback-v1-preservation.json)

In both revisions of each XMLtodict case,
`tests/test_xmltodict.py::test_selective_force_cdata_callable` defines
`should_force_cdata(path, key, value)` at line 58. Line 59 returns
`key in ["b", "d"]`, and line 61 is the callback's only use. The
test passes it directly as `force_cdata` with ordinary literal XML.
The fresh handler receives the option at `xmltodict.py:337` and
stores it at line 41. The name helper returns Expat's exact string
at lines 53–54 because the namespace table is `None`. The end
callback passes that name to the helper at line 133. The membership
attempt at line 194 on the plain function raises builtin `TypeError`.
The handler then invokes the function at line 196.
The function reads only the element name. Membership in the fresh
literal list returns a boolean, which only controls local text wrapping.
The edited declaration handlers remain unreachable through that parse.
[DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)
· [Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 41 → 40 / 102 | 5 | 35 → 34 | 0 | 61 → 62 | 1 / 1 |
| XMLtodict rejects entity declarations | 40 → 39 / 101 | 3 | 36 → 35 | 0 | 61 → 62 | 1 / 1 |
| **Overall** | **203 → 201 / 399** | **27** | **172 → 170** | **0** | **188 → 190** | **4 / 12** |

The callback test is the only removal in each case. Its previous
both-revision recommendation ended at `xmltodict.py::parse`. The call
edge at line 61 remains in both revisions. All retained scores and
evidence, independent paths, direct changed-test evidence, and the
four non-XML analyses match the predecessor. Resolved recommendations
fall from 109 to 107. Precision against draft labels rises from
27/199 (13.57%) to 27/197 (13.71%), and recall stays at 27/27.
Independent label review is pending.

The XMLtodict cases retain 69 draft false positives. The callback rule
covers one unconditional test-local definition with a plain signature
and a bounded literal list of exact strings. Builtin string equality
also covers entries such as an empty string or a string with a colon.
Captures, other uses of the function, custom parser options, and
unproved handler behavior keep their evidence. One unsupported input
keeps the recommendation even if another parse uses the same callback
on supported XML.

## XML test-local postprocessors

`make evaluate-real-v6-xml-postprocessor` checks the exact recommendation
delta and report hash against `xml-postprocessor-v1`. The predecessor
reproduced from merged `main` at `d9e1b49` with 201 selections.
[Successor receipt](../datasets/real-v6-successors/xml-postprocessor-v1.json)
· [Source preservation receipt](../benchmarks/xml-postprocessor-v1-preservation.json)

The three tests and the relevant handler methods match in both revisions
of each XMLtodict case. Each test passes its only local three-argument
function directly as `postprocessor`. The fresh handler receives the
keyword at `xmltodict.py:337–338` and stores it at line 43. The attribute
loop at lines 89–97 passes string values under `@`-prefixed keys and
builds a builtin dictionary from the returned entries. The end handler
at lines 128–140 supplies stripped text, `None`, or the locally built
dictionary to `push_data`. At lines 157–164, the callback's tuple supplies
the insertion key and value, or `None` leaves the item alone.
[DOCTYPE change](https://github.com/martinblech/xmltodict/commit/25b61a41f580cfc211df07c5fbbf603bd8eb5a5f)
· [Entity policy change](https://github.com/martinblech/xmltodict/commit/c986d2d37a93d45fcc059b09063d9d9c45a655ec)

| Removed recommendation in `tests/test_xmltodict.py` | Parse line | Callback inputs on the pinned route |
| --- | ---: | --- |
| `test_postprocessor` | 196 | Element `b` receives strings `"1"`, `"2"`, and `"x"`. The root `a` receives the locally built dictionary. The callback renames converted entries and returns the original pair for the failed conversions. |
| `test_postprocessor_attribute` | 205 | The attribute site receives `("@b", "1")`. The root `a` receives the locally built dictionary. The attribute is converted and the root passes through. |
| `test_postprocessor_skip` | 215 | Each `b` is a bare decimal text leaf. The callback converts `"1"`, `"2"`, and `"3"` and skips integer `3`. The root dictionary reaches the unchanged-pair return without conversion. |

| Case | Selected before → after | TP | FP before → after | FN | TN before → after | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XMLtodict allows DOCTYPE without entities | 40 → 37 / 102 | 5 | 34 → 31 | 0 | 62 → 65 | 1 / 1 |
| XMLtodict rejects entity declarations | 39 → 36 / 101 | 3 | 35 → 32 | 0 | 62 → 65 | 1 / 1 |
| **Overall** | **201 → 195 / 399** | **27** | **170 → 164** | **0** | **190 → 196** | **4 / 12** |

These are the only six removals. Each previously used a both-revision
resolved path to `xmltodict.py::parse`. The call edges, stable IDs,
retained scores and evidence, and the four non-XML analyses match
the predecessor. Resolved recommendations fell from 107 to 101.
Draft precision rose from 27/197 (13.71%) to 27/191 (14.14%), and draft
recall stayed at 27/27. Independent label review is pending.

The XMLtodict cases retain 63 draft false positives. The new proof
covers just these two local callback shapes with default formatting
and ordinary parsed input. An unknown parse input or handler, a custom
conversion, or even a second unproved call prevents the exclusion.

## Dotenv explicit current-directory search

`make evaluate-real-v6-dotenv-usecwd` pins the new rule independently.
The predecessor reproduced from merged `main` at `22dab85`.
[Successor receipt](../datasets/real-v6-successors/dotenv-usecwd-v1.json)
· [Source preservation receipt](../benchmarks/dotenv-usecwd-v1-preservation.json)

The unchanged initializer's relative import at
`src/dotenv/__init__.py:3` points to `src/dotenv/main.py:276`.
The module's source edit is confined to the nested `_is_interactive`
body, which gains the `sys.ps1` and `sys.ps2` checks. The guard at base
line 298 and head line 300 tests `usecwd` first in both revisions.
Once the public call reaches this implementation with literal `True`,
the nested helper is unreachable. Directory lookup continues through
`os.getcwd` and the source-defined `_walk_to_root`.
[Pinned interactive-detection change](https://github.com/theskumar/python-dotenv/commit/8411987b9301f716245074872afa30646e9b9eb7)

| Frozen candidate in `tests/test_main.py` | Call line | Result |
| --- | ---: | --- |
| `test_find_dotenv_found` | 233 | Retained |
| `test_find_dotenv_no_file_no_raise` | 222 | Retained |
| `test_find_dotenv_no_file_raise` | 215 | Retained |

The three test bodies use `tmp_path` and the same unchanged helper at
line 191 to create a directory tree. They change directories, and the
found case writes literal bytes. The raise case wraps its sole call in
`pytest.raises(IOError)`. The captured conftest registers `cli` and
`dotenv_path` without making them autouse or replacing `tmp_path`.
Closed examples assembled from these test and implementation bodies
prove the dispatch and remove the corresponding conservative paths.

The complete frozen module also imports `sh` eagerly at test line 9,
and conftest imports `click.testing` at line 2. The captured snapshots
contain neither dependency. Both pinned CI workflows run tox, whose
test environments specify `sh >= 2.0.2, <3` and unpinned Click.
There is no source proof for the effects of those imports during
collection. The full package initialization also falls outside the
closed profile, which does not model the parser and variable modules'
eager setup. The fallback therefore remains on its original
both-revision path through the test module and package initializer
to `src/dotenv/main.py::<module>`.
[Base tox configuration](https://github.com/theskumar/python-dotenv/blob/01f899733de664cda0550207067eb36a1795062f/tox.ini)
· [Head tox configuration](https://github.com/theskumar/python-dotenv/blob/8411987b9301f716245074872afa30646e9b9eb7/tox.ini)

The successor removes **none of the three frozen candidates**. All six
v6 analyses, stable IDs, scores, and evidence match the predecessor.
The interactive case stays at **31/70**, with **10 draft true
positives**, **21 false positives**, **zero false negatives**,
and **36 true negatives**. The aggregate stays at **195/399** with
**27 draft true positives**, **164 false positives**, **zero false
negatives**, **196 true negatives**, and **four selected uncertain
definitions**. `dotenv_values` and the loading-flag case remain outside
this proof. Independent label review is pending.

## Tokenizer middle-token reachability

The predecessor replay reproduced on merged `main` at `46e0847`.
The separately pinned `make evaluate-real-v6-tokenize-middle` retains the
same 195 of 399 recommendations, with 27 draft true positives, 164 false
positives, zero false negatives, 196 true negatives, and four selected
uncertain definitions. The four non-tokenize cases match the predecessor
analyses in full.
[Successor receipt](../datasets/real-v6-successors/tokenize-middle-v1.json)
· [Source preservation receipt](../benchmarks/tokenize-middle-v1-preservation.json)

Each candidate calls the explicitly imported `tokenize_rt.py::src_to_tokens`.
Both revisions construct and rewind a fresh `io.StringIO`, then pass its
`readline` to `tokenize.generate_tokens`. The branch reads
`tokenize.tok_name[tok_type]`. The template-string pair broadens its guard
from `FSTRING_MIDDLE` to include `TSTRING_MIDDLE`. In the named-escape pair,
the guard stays on `FSTRING_MIDDLE` and the body gains a call to
`curly_escape`. These numeric literals lack a quoted string. Text-only
inspection with CPython 3.12.0 and 3.14.7 found no middle tokens in 24
case-revision inputs per version, including the adjacent no-left-whitespace
control. The formatted-string and named-escape controls produced
`FSTRING_MIDDLE` on both versions. The template-string control produced
`TSTRING_MIDDLE` on 3.14.7.
[Template-string revision](https://github.com/asottile/tokenize-rt/commit/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0)
· [Named-escape revision](https://github.com/asottile/tokenize-rt/commit/32e62360acc5f0eb311ce0197ecfd57875f90066)

All twelve rows below stay selected. For each listed ID in both cases,
the prior two-node path ended at `tokenize_rt.py::src_to_tokens`. The new
two-node path ends at `tests/tokenize_rt_test.py::<module>`. Both paths
have evidence in both revisions. The reason changes from resolved call
to conservative module/import dependency, so the existing scoring
formula changes each score from 90 to 50. The call edge remains.

| ID suffix in `tests/tokenize_rt_test.py` | Template-string call line, base/head | Named-escape call line, base/head |
| --- | --- | --- |
| `test_src_to_tokens_simple` | 51 / 51 | 50 / 51 |
| `test_src_to_tokens_no_eol_eof` | 149 / 149 | 148 / 149 |
| `test_src_to_tokens_escaped_nl` | 68 / 68 | 67 / 68 |
| `test_src_to_tokens_escaped_nl_windows` | 105 / 105 | 104 / 105 |
| `test_src_to_tokens_implicit_continue` | 126 / 126 | 125 / 126 |
| `test_src_to_tokens_escaped_nl_no_left_ws` | 87 / 87 | 86 / 87 |

In the template-string pair, adding the version-marked test changes the
test-module fingerprint. The reachability proof covers the existing test
calls and leaves the separate registration contribution in place. In the
named-escape pair, the added explicit import and parametrized test also
change the test module. The new `NAMED_UNICODE_RE` initializer adds an
independent production-module path. The literal regex initializer does
not rebind the stream or tokenizer, and the only converter call to
`curly_escape` is guarded. The production module and direct helper
callers still contribute evidence independently. The new template-string
test and the two new named-escape tests keep their direct changed-test
evidence. All other recommendation records and all graph edges match.

| Case | Selected | Resolved before → after | Conservative before → after | Changed tests |
| --- | ---: | ---: | ---: | ---: |
| `tokenize_rt_tstrings` | 26/26 | 18 → 12 | 7 → 13 | 1 |
| `tokenize_rt_unicode_escapes` | 25/25 | 17 → 11 | 6 → 12 | 2 |

Unproved call inputs and collection effects remain conservative.
A separate audit of test-module registration and import contributions
would be needed to justify removing any of these twelve selections.
The draft labels are unchanged and independent review is pending.

## Additive pytest registration

The middle-token replay reproduced **195/399** on clean merged `main`
at `60c7d3f`. The separate
`make evaluate-real-v6-pytest-registration` successor selects
**189/399**, with **27 draft true positives**, **158 false positives**,
**zero false negatives**, **202 true negatives**, and **four selected
uncertain definitions**. The four non-tokenize cases match in full.
[Successor receipt](../datasets/real-v6-successors/pytest-registration-v1.json)
· [Source preservation receipt](../benchmarks/pytest-registration-v1-preservation.json)

The template-string test module adds one definition at head line 206.
Its mark at line 205 is the built-in `pytest.mark.skipif`, applied
to that definition with a standard `sys.version_info` comparison.
The other top-level statements and the existing numeric tests retain
their original bindings and order. In production, the only change
is in the existing converter body. The previous two-revision proof
already established that the numeric inputs bypass that branch, so
the production aggregate path adds no independent evidence.
[Template-string revision](https://github.com/asottile/tokenize-rt/commit/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0)

The named-escape test module adds a direct `curly_escape` import at
head line 9, an unmarked test at line 205, and a test at line 378
with four literal two-column rows in its mark at line 369. The
unchanged import at head line 8 already loads the same production
module. The added import resolves to a plain function at production
line 53 and binds a fresh name. The parameter names match the new
test's whole signature and require no fixtures. Production separately
adds the `NAMED_UNICODE_RE` initializer at line 50. The literal
inputs cannot reach the changed helper through the guarded converter
branch, so those call paths stay excluded. An explicit helper caller
still qualifies through its own path. The eager production-module
change continues to support the conservative import path.
[Named-escape revision](https://github.com/asottile/tokenize-rt/commit/32e62360acc5f0eb311ce0197ecfd57875f90066)

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_src_to_tokens_simple` | Removed | Rerouted |
| `test_src_to_tokens_no_eol_eof` | Removed | Rerouted |
| `test_src_to_tokens_escaped_nl` | Removed | Rerouted |
| `test_src_to_tokens_escaped_nl_windows` | Removed | Rerouted |
| `test_src_to_tokens_implicit_continue` | Removed | Rerouted |
| `test_src_to_tokens_escaped_nl_no_left_ws` | Removed | Rerouted |

All six rerouted records keep both-revision evidence. The destination
extends from `tests/tokenize_rt_test.py::<module>` along its existing
import edge to `tokenize_rt.py::<module>`. Their scores move from 50
to 40 under the existing scoring formula. None of the twelve keeps its
prior evidence path. The template-string case goes from 26/26 to
20/26 selected (1 draft true positive and 19 false positives).
The named-escape case stays at 25/25 (3 draft true positives and
22 false positives). All graph edges and all other recommendation
records, including the three new tests' direct evidence, match.

The proof is limited to ordinary source-visible collection on the
verified tokenizer route. Module-wide marks, fixtures and collection
hooks, rebinding, unproved imports, and dynamic marks or rows preserve
fallback. The named-escape production initialization path remains a
separate precision question. Independent label review is pending.

## Isolated named-escape regex initialization

The registration replay reproduced on clean merged `main` at
`474c987`. The separately pinned `make evaluate-real-v6-regex-initializer`
successor selects **183/399**, down from 189/399, with **27 draft true
positives**, **152 false positives**, **zero false negatives**, **208
true negatives**, and **four selected uncertain definitions**. Only
`tokenize_rt_unicode_escapes` changes. Its result is **19/25**
selected, with 3 draft true positives, 16 false positives, and
6 true negatives.
[Successor receipt](../datasets/real-v6-successors/regex-initializer-v1.json)
· [Source preservation receipt](../benchmarks/regex-initializer-v1-preservation.json)

The complete production diff adds the fresh `NAMED_UNICODE_RE`
assignment at head line 50, adds `curly_escape` at line 53, and
changes the converter branch at head lines 113–117. The previous
branch directly doubled braces. The new branch calls the helper
only for a middle token containing braces. The helper reads the
compiled object once, as the receiver of `split` at line 54. The
added import in the test module at line 9 binds the helper from the
already loaded library. The constructor, stream, tokenization, and
all other module statements match.
[Pinned named-escape change](https://github.com/asottile/tokenize-rt/commit/32e62360acc5f0eb311ce0197ecfd57875f90066)

The preceding, unshadowed `re` import supplies the compiler for
the exact literal with no flags or expanded arguments. The proof
checks for competing bindings, extra readers, reflective access,
and any other production diff. Compilation can populate the standard
library's internal cache. The proved numeric routes bypass the helper
and do not inspect that cache or the new module binding. The named
escape, formatted-string, and standalone helper tests have other
paths and retain their evidence. The snapshots were parsed as data.
[Standard regex compilation and caching](https://docs.python.org/3.14/library/re.html#re.compile)

The prior path for each ID below was the test, its test module, and
the production module. All six recommendations were removed. No
recommendations were added or rerouted, and every retained record
kept its score and evidence. Changed symbols, graph edges, IDs, and
direct changed-test precedence match the predecessor.

| ID suffix in `tests/tokenize_rt_test.py` | Successor result |
| --- | --- |
| `test_src_to_tokens_simple` | Removed |
| `test_src_to_tokens_no_eol_eof` | Removed |
| `test_src_to_tokens_escaped_nl` | Removed |
| `test_src_to_tokens_escaped_nl_windows` | Removed |
| `test_src_to_tokens_implicit_continue` | Removed |
| `test_src_to_tokens_escaped_nl_no_left_ws` | Removed |

This proof covers one audited initializer, the sole guarded production
consumer, and calls whose numeric input and collection are already
proved. Unknown effects retain fallback. Independent label review
remains pending.

## Unchanged Token and Offset operations

The regex-initializer replay reproduced **183/399** on clean merged
`main` at `c5721db`. The separately pinned
`make evaluate-real-v6-token-operations` successor selects **177/399**
with **27 draft true positives**, **146 false positives**, **zero false
negatives**, **214 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-operations-v1.json)
· [Source preservation receipt](../benchmarks/token-operations-v1-preservation.json)

Both test modules explicitly import `Offset` and `Token` from
`tokenize_rt.py`. The imports are at lines 12 and 17 in the template
pair and named-escape head, and at lines 11 and 16 in the named-escape
base. The exact class declarations begin at production lines 28 and
33 in all four snapshots. Both use the same unshadowed standard-library
`NamedTuple` import. The closed library audit also verifies the builtin
`property` binding. Neither class declaration changes.
[Pinned template-string change](https://github.com/asottile/tokenize-rt/commit/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0)
· [Pinned named-escape change](https://github.com/asottile/tokenize-rt/commit/32e62360acc5f0eb311ce0197ecfd57875f90066)

| ID suffix in `tests/tokenize_rt_test.py` | Operation in both revisions | Template-string case | Named-escape case |
| --- | --- | --- | --- |
| `test_offset_default_values` | Compare `Offset()` to an exact `Offset` with both defaults set explicitly to `None` | Removed | Removed |
| `test_token_offset` | Build `Token('NAME', 'x', line=1, utf8_byte_offset=2)`. Read the two stored fields through `Token.offset` and compare its returned `Offset` to an exact `Offset` | Removed | Removed |
| `test_token_matches` | Build the same exact `Token`. Check `matches` with the literal name and source pairs `('NAME', 'x')`, `('OP', 'x')`, `('NAME', 'y')`, and `('OP', ':')` | Removed | Removed |

The property at production lines 39–41 constructs `Offset` directly.
The method at lines 43–44 only compares the stored strings to its
keyword arguments. Construction, tuple equality, and those member calls
stay within the unchanged definitions. The previously verified additions
to test registration leave these test bodies and imports unchanged.

The template-string production change is confined to the converter
body, which none of the supported operations calls. For the named-escape
case, the existing initializer proof also isolates the regex binding,
helper, and guarded converter body. The tuple operations use neither
the helper nor the cache populated by its regex initializer. A control
with another production edit retains the production-module path. A control
that calls the new helper directly retains the after-only call path.

All six originally scored 50 and cited their test module in both
revisions. The template-string case moves from 20/26 to 17/26
selected, with 1 draft true positive and 16 false positives. The
named-escape case moves from 19/25 to 16/25, with 3 draft true
positives and 13 false positives. No recommendations rerouted.
All retained recommendation records, source ranges, and graph edges
match the predecessor. The draft labels remain unchanged.

## Unchanged tokenizer regex helpers

The Token and Offset replay reproduced **177/399** on clean merged
`main` at `ddb76b0`. The separately pinned
`make evaluate-real-v6-regex-helpers` successor selects **171/399**,
with **27 draft true positives**, **140 false positives**, **zero false
negatives**, **220 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/regex-helpers-v1.json)
· [Source preservation receipt](../benchmarks/regex-helpers-v1-preservation.json)

Both partition tests directly import `_re_partition` from
`tokenize_rt.py`. It starts at production line 61 in the template-string
pair and named-escape head, and at line 51 in the named-escape base.
The test compiles one audited literal through the preceding standard
`re` import, with no flags, and passes the native pattern directly
to `search` on `'abc'`. For `'b'`, the match span is 1–2 and the
helper yields `('a', 'b', 'c')` from the three slices. For `'z'`,
the search misses and the helper yields `('abc', '', '')`.
[Python regex search and match spans](https://docs.python.org/3.14/library/re.html#re.Pattern.search)

The parameterized test directly imports `parse_string_literal`.
Its body starts at production line 140 in the template pair and
named-escape head, and at line 128 in the named-escape base. In
all four snapshots it reads the unchanged `_string_re` at line 47,
bound by the same standard compiler to the anchored prefix pattern
with `re.DOTALL`. The direct pytest mark binds both parameters for
each row. The test passes the spelling to the matcher as text.
The uppercase `F` row and the triple-quoted row therefore use the
same textual group split as the other two rows.

| Source parameter | Verified expected tuple |
| --- | --- |
| `'""'` | `('', '""')` |
| `'u"foo"'` | `('u', '"foo"')` |
| `'F"hi"'` | `('F', '"hi"')` |
| `'r"""x"""'` | `('r', '"""x"""')` |

The registration proof isolates the added tests and import in both
cases. The template-string production edit stays inside the converter
body. The named-escape proof separately isolates the added regex and
the guarded helper. The verified test bodies call neither converter
nor helper. The partition compile may populate the standard cache, but
the test and its helper use only the resulting text and span values.
The parser uses an already compiled pattern and compares group strings.
Neither test shape inspects cache state or regex object identity.
[Python regex compilation and caching](https://docs.python.org/3.14/library/re.html#re.compile)

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_re_partition_match` | Removed | Removed |
| `test_re_partition_no_match` | Removed | Removed |
| `test_parse_string_literal` | Removed | Removed |

All six previously scored 50 with both-revision test-module evidence.
The template-string case moves from 17/26 to 14/26 selected, with
1 draft true positive and 13 false positives. The named-escape case
moves from 16/25 to 13/25, with 3 draft true positives and 10 false
positives. No recommendations rerouted. All retained recommendation
records, changed symbols, graph edges, and source ranges match the
predecessor. Independent production initialization and additional
calls remain eligible when present. Draft labels remain unchanged.

## Fresh token lists and unchanged helpers

The regex-helper replay reproduced **171/399** on clean merged
`main` at `aea13f2`. The separately pinned
`make evaluate-real-v6-token-pipelines` successor selects **165/399**,
with **27 draft true positives**, **134 false positives**, **zero false
negatives**, **226 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-pipelines-v1.json)
· [Source preservation receipt](../benchmarks/token-pipelines-v1-preservation.json)

The three tests directly import `src_to_tokens` and their consumer from
`tokenize_rt.py`. Each converter call passes a literal or a proved pytest
parameter through the existing `StringIO` and `generate_tokens` proof.
The converter allocates a new list and appends exact `Token` instances.
The test bodies bind and consume that list locally, with each use checked
in both revisions. The reverse helper is at production line 133 in
the template pair and named-escape head, and at line 121 in the
named-escape base. The string-part helper starts at line 147 and
line 135 respectively. Both bodies match their predecessors.
[Python tokenizer API and token coordinates](https://docs.python.org/3.9/library/tokenize.html#tokenize.generate_tokens)

For `x = 5\n`, the converter inserts two `UNIMPORTANT_WS` entries
between the `NAME`, `OP`, and `NUMBER` tokens. The `NEWLINE` is at
offset 5 and the `ENDMARKER` is at line 2, offset 0. Unshadowed
`reversed`, `range`, and `len` yield the list's indices from 6 to 0.
The test checks the first yield with `next` and all six remaining
entries with `list`, including each literal token and offset.

At index zero the search only examines the first token. `print` yields
`NAME` with depth zero, so the search breaks and returns `()`. The
direct pytest table supplies three spellings of ordinary literals.
Each yields one initial `STRING`, so the search appends 0 and returns
`(0,)`. None of these inputs reaches a middle token or the new
named-escape helper. Captured inputs were inspected as source text.
[Python ordinary string and bytes grammar](https://docs.python.org/3.14/reference/lexical_analysis.html#formal-grammar)
· [Python middle-token definitions](https://docs.python.org/3.14/library/token.html#token.FSTRING_MIDDLE)

| Source text passed to the converter | First token | Verified search result |
| --- | --- | --- |
| `print` | `NAME` | `()` |
| `""` | `STRING` | `(0,)` |
| `b''` | `STRING` | `(0,)` |
| `r'''.'''` | `STRING` | `(0,)` |

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_reversed_enumerate` | Removed | Removed |
| `test_rfind_string_parts_not_a_string` | Removed | Removed |
| `test_rfind_string_parts_only_literal` | Removed | Removed |

Each candidate previously scored 90 with a both-revision call path
to `tokenize_rt.py::src_to_tokens`. The registration audit separately
isolates added tests and imports. The template case also proves the
production edit is confined to the converter's body. The named-escape
case requires the separate initializer proof for the compiled regex
and its sole guarded consumer. The template case moves from 14/26 to
11/26 selections with 1 draft true positive and 10 false positives.
The named-escape case moves from 13/25 to 10/25 with 3 draft true
positives and 7 false positives. All six candidates are removed,
with no reroutes or additions. All retained evidence records, source
ranges, changed symbols, and graph edges match the predecessor.
Independent paths remain eligible. The labels remain drafts.

## Parenthesized strings and call boundaries

The token-pipeline replay reproduced **165/399** on clean merged
`main` at `911ec7d`. The separately pinned
`make evaluate-real-v6-token-string-parts` selects **161/399**, with
**27 draft true positives**, **130 false positives**, **zero false
negatives**, **230 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-string-parts-v1.json)
· [Source preservation receipt](../benchmarks/token-string-parts-v1-preservation.json)

All four snapshots contain the same two parameter tables and the same
helper body. The closed converter produces a fresh list. The starting
index points to the final closing parenthesis before the implicit
newline and end marker. The scan tracks depth and skips whitespace
inserted between lexemes. The preceding non-space token matters once
the scan closes the candidate group and returns to depth zero.
[Python tokenizer API](https://docs.python.org/3.14/library/tokenize.html#tokenize.generate_tokens)

| Source text | Start | Backward trace | Result |
| --- | ---: | --- | --- |
| `("foo")` | 2 | Depth 1, string at 1, no preceding token | `(1,)` |
| `((("foo")))` | 6 | Depth 3, string at 3, no preceding token after all three opens | `(3,)` |
| `a + ("foo")` | 6 | Depth 1, string at 5, skip the space and stop at `+` | `(5,)` |
| `a or ("foo")` | 6 | Depth 1, string at 5, skip the space and stop at keyword `or` | `(5,)` |
| `x(1, "foo")` | 6 | Depth 1, string at 5, skip the space and reject at the comma | `()` |
| `x ("foo")` | 4 | Depth 1, string at 3, skip the space and reject the ordinary name `x` | `()` |
| `x[0]("foo")` | 6 | Depth 1, string at 5, reject the preceding `]` | `()` |
| `x(0)("foo")` | 6 | Depth 1, string at 5, reject the preceding `)` | `()` |

For the two name checks, the source-owned helper reads the direct
standard `keyword` import at production line 5. The binding must be
unshadowed and unrebound in both revisions. Standard `kwlist` contains
`or` and excludes `x`. This proof uses only the eight audited spellings.
Formatted and template strings, computed or mismatched parameters,
invalid indices, list mutation or escape, and other calls keep the
converter path. Captured source was read as data.
[Python 3.9 reserved words](https://docs.python.org/3.9/reference/lexical_analysis.html#keywords)
· [Python 3.14 reserved words](https://docs.python.org/3.14/reference/lexical_analysis.html#keywords)
· [Standard keyword list](https://docs.python.org/3.14/library/keyword.html#keyword.kwlist)

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_rfind_string_parts_parenthesized` | Removed | Removed |
| `test_rfind_string_parts_end_of_call_looks_like_string` | Removed | Removed |

Each removed recommendation scored 90 with a both-revision call path
to `tokenize_rt.py::src_to_tokens`. The template case moves from 11/26 to
9/26 selections, including 1 draft true positive and 8 false positives.
The named-escape case moves from 10/25 to 8/25, including 3 draft true
positives and 5 false positives. The existing registration and
initializer checks independently exclude the other module paths.
The delta is four removals, zero additions, and zero reroutes. Graph
edges, stable IDs, retained evidence, and direct changed-test precedence
are preserved.
The labels remain drafts.

## Adjacent and multiline ordinary strings

The string-part replay reproduced **161/399** on clean merged
`main` at `95ded01`. The separately pinned
`make evaluate-real-v6-token-adjacent-strings` selects **157/399**, with
**27 draft true positives**, **126 false positives**, **zero false
negatives**, **234 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-adjacent-strings-v1.json)
· [Source preservation receipt](../benchmarks/token-adjacent-strings-v1-preservation.json)

All four snapshots supply the same four rows to the unchanged
`rfind_string_parts`. The exact `src_to_tokens` binding produces a
fresh list. Ordinary adjacent literal spellings stay separate at
tokenization. The implicit continuation rows produce `NL` tokens and
converter-inserted gaps where the next string is indented.
[Python adjacent string literals](https://docs.python.org/3.9/reference/lexical_analysis.html#string-literal-concatenation)
· [Implicit continuation](https://docs.python.org/3.14/reference/lexical_analysis.html#implicit-line-joining)
· [Non-terminating newline tokens](https://docs.python.org/3.14/library/token.html#token.NL)

| Source text | Start | Backward trace | Result |
| --- | ---: | --- | --- |
| `"foo" "bar"` | 2 | Collect both strings and skip the gap at 1 | `(0, 2)` |
| `"""foo""" "bar"` | 2 | The triple-quoted spelling occupies one token at 0. Skip the gap at 1. | `(0, 2)` |
| `(\n    "foo"\n    "bar"\n)` | 8 | Start at the closing parenthesis, collect at 6 and 3, skip `NL` at 7, 4, and 1 and gaps at 5 and 2, then unwind depth at 0 | `(3, 6)` |
| `print(\n    "foo"\n    "bar"\n)` | 7 | Start at the second string and collect at 7 and 4. Skip `NL` at 5 and 2 and gaps at 6 and 3. The opening parenthesis at 1 stops the depth-zero scan, before the name at 0. | `(4, 7)` |

The separate assertion converts `x = """\n  y\n""".format(1)\n`.
It compares all twelve exact `Token` values. The span of the ordinary
triple-quoted string ends at line 3, column 3. The converter resets
the offset to the UTF-8 byte length of that line's consumed prefix,
which is three ASCII quotes. The dot follows on line 3 at byte 3.
Subsequent fields come from the exact ASCII bytes and the final LF.

| Token | Text | Line | UTF-8 byte offset |
| --- | --- | ---: | ---: |
| `NAME` | `x` | 1 | 0 |
| `UNIMPORTANT_WS` | One space | 1 | 1 |
| `OP` | `=` | 1 | 2 |
| `UNIMPORTANT_WS` | One space | 1 | 3 |
| `STRING` | `"""\n  y\n"""` | 1 | 4 |
| `OP` | `.` | 3 | 3 |
| `NAME` | `format` | 3 | 4 |
| `OP` | `(` | 3 | 10 |
| `NUMBER` | `1` | 3 | 11 |
| `OP` | `)` | 3 | 12 |
| `NEWLINE` | `\n` | 3 | 13 |
| `ENDMARKER` | Empty string | 4 | 0 |

Text-only tokenization on CPython 3.12.0 and 3.14.7 agreed on all
five inputs in each revision. Each audited stream uses ordinary
`STRING` tokens and bypasses both middle-token edits and the guarded
named-escape helper. The rule is confined to these five source spellings
and the matching assertions. Unsupported starts, computed or interpolated
text, escaped joins, unknown bindings, and extra uses preserve evidence.

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_rfind_string_parts_multiple_tokens` | Removed | Removed |
| `test_src_to_tokens_multiline_string` | Removed | Removed |

Each removed recommendation scored 90 and followed a both-revision
path to `tokenize_rt.py::src_to_tokens`. The existing registration
and initializer checks independently exclude the module paths for
these candidates. The template case goes from 9/26 to 7/26 selections
with 1 draft true positive and 6 false positives. The named-escape
case goes from 8/25 to 6/25 with 3 draft true positives and 3 false
positives. The delta is four removals, zero additions, and zero reroutes.
Graph edges, stable IDs, retained evidence, and direct changed-test
precedence are preserved. The labels remain drafts.

## Version-gated f-string tokenization

The adjacent-string replay reproduced **157/399** on clean merged
`main` at `e2c5f94`. The separately pinned
`make evaluate-real-v6-token-versioned-fstrings` selects **153/399**,
with **27 draft true positives**, **122 false positives**, **zero false
negatives**, **238 true negatives**, and **four selected uncertain
definitions**. The four other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-versioned-fstrings-v1.json)
· [Source preservation receipt](../benchmarks/token-versioned-fstrings-v1-preservation.json)

The proof checks the exact `sys.version_info >= (3, 12)` guard and a
direct, unshadowed `sys` import. For `f''` the older branch sees a
`STRING` at index zero, so `rfind_string_parts` collects it and returns
`(0,)`. The newer branch sees `FSTRING_START` at byte 0 and
`FSTRING_END` at byte 2. Index zero therefore ends the search with
`()`. Neither branch emits a middle token. Both versions finish with
the empty `NEWLINE` on line 1 at byte 3 and the end marker on line 2
at byte 0.
[F-string tokenization in Python 3.12](https://peps.python.org/pep-0701/#changes-to-the-tokenize-module)

For the two escape cases in the template change, both revisions bind
the actual converter call to the same `curly_escape` implementation.
The rule checks the exact named-escape regex initializer and the
helper's split and replacement loop. The ordinary brace fragments
below split without a named capture, so they double their brace.
The named fragment splits around the complete capture and preserves
that text. The remaining middle fragments have neither brace and
bypass the call.

| Audited middle text | Restored text | Start byte | Raw end column | Adjusted end column |
| --- | --- | ---: | ---: | ---: |
| ` a {` | ` a {{` | 2 | 6 | 7 |
| One space in the brace case | One space | 7 | 8 | 8 |
| ` }` | ` }}` | 11 | 13 | 14 |
| ` c` | ` c` | 14 | 16 | 16 |
| ` \N{SNOWMAN}` | ` \N{SNOWMAN}` | 2 | 14 | 14 |
| One space in the named case | One space | 14 | 15 | 15 |

The brace case has its opener at byte 0, expression tokens `{`, `b`,
and `}` at 8, 9, and 10, closing quote at 16, and empty newline at 17.
The named case has its opener at byte 0, closing quote at 15, and
empty newline at 16. These offsets are on line 1. Both end markers
are on line 2 at byte 0. The older branch has one `STRING` with the
full original spelling at byte 0 and the same two tail records.
Each complete assertion matches the derived stream. Extending the
guard to template tokens leaves these specific f-string streams and
their restoration path equivalent.
[Template-string middle tokens](https://docs.python.org/3.14/library/token.html#token.TSTRING_MIDDLE)

Text-only audits on CPython 3.9.6, 3.12.0, and 3.14.7 scanned the
11 captured inputs on each interpreter. The two newer versions
agreed on raw token text and spans. The proof is confined to the
three audited spellings, the exact version guard, and the verified
bindings. Other forms, helper edits, shadowing, and independent
paths retain evidence.

| ID suffix in `tests/tokenize_rt_test.py` | Template-string case | Named-escape case |
| --- | --- | --- |
| `test_rfind_string_parts_py312_plus` | Removed | Removed |
| `test_src_to_tokens_fstring_with_escapes` | Removed | Retained with the same converter path |
| `test_src_to_tokens_fstring_with_named_escapes` | Removed | Retained as a directly added test |
| `test_src_to_tokens_tstring_with_escapes` | Retained as a directly added test | Outside this case |

The removed recommendations scored 90 and followed a both-revision
path to `tokenize_rt.py::src_to_tokens`. The Unicode case changes the
brace-restoration path by adding `curly_escape` and its regex. Its
named-escape test keeps its after-only direct evidence. The new
template-string test also keeps after-only direct evidence.
Separate registration and initialization proofs cover the dropped
module paths. The template case goes from 7/26 to 4/26 with one draft
true positive and three false positives. The named-escape case goes
from 6/25 to 5/25 with three draft true positives and two false
positives. The delta is four removals, zero additions, and zero
reroutes. Graph edges and all retained evidence match the predecessor.

## Unchanged tokenizer CLI test

The version-gated replay reproduced **153/399** on clean merged `main`
at `1037775`. The separately pinned `make evaluate-real-v6-token-cli`
successor selects **151/399**, with **27 draft true positives**,
**120 false positives**, **zero false negatives**, **240 true
negatives**, and **four selected uncertain definitions**. The four
other case reports match in full.
[Successor receipt](../datasets/real-v6-successors/token-cli-v1.json)
· [Source preservation receipt](../benchmarks/token-cli-v1-preservation.json)

In both revisions of each tokenizer case, `test_main` uses pytest's
builtin `tmp_path` and `capsys` fixtures. The proof checks the complete
test body and parameters. The symbolic child `simple.py` receives one
write of `x = 5\n`. The singleton argument tuple passes the string
form of the same path. A standard parser binds the absolute path to
its one positional `filename` argument. The unchanged CLI opens
that same file in text mode and passes its full read to
`src_to_tokens`. On the supported successful path, writing and reading
use the same text encoding and recover the line feed. The proof works
with the file contents symbolically.
[Pytest temporary paths](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture)
· [Standard argument parsing](https://docs.python.org/3.12/library/argparse.html#the-parse-args-method)
· [Python text I/O](https://docs.python.org/3.12/library/functions.html#open)

The previously verified numeric token stream bypasses the edited
middle-token branches. The unchanged print loop formats each line,
byte offset, token kind, and builtin representation of its text.
The `capsys.readouterr()` assertion checks all seven newline-terminated
stdout lines.

```text
1:0 NAME 'x'
1:1 UNIMPORTANT_WS ' '
1:2 OP '='
1:3 UNIMPORTANT_WS ' '
1:4 NUMBER '5'
1:5 NEWLINE '\n'
2:0 ENDMARKER ''
```

The text-only audit on CPython 3.9.6, 3.12.0, and 3.14.7 matched
the captured assertion in each of the four revisions. The proof
requires the exact source, fixtures, argument, CLI body, and output.
Captured overrides, extra file operations, changed code, and
independent evidence retain recommendations.
[Pytest output capture](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)

Both removals are `tests/tokenize_rt_test.py::test_main`. Each
previously scored 80 with the both-revision path `test_main → main
→ src_to_tokens`. The template case drops from 4/26 to 3/26 selected
with one draft true positive and two false positives. The named-escape
case drops from 5/25 to 4/25 with three draft true positives and one
false positive. Separate registration and initialization proofs
account for the other module paths. The delta is two removals, zero
additions, and zero reroutes. Both original call edges and all
retained evidence match the predecessor.

## Unchanged brace escape assertions

`make evaluate-real-v6-token-cli` at `45a7efe1ed716756d8390436dd00d13d42daaf3e`
selects 151/399 tests. The separate `make evaluate-real-v6-token-curly-escape`
and its CI gate pin 150/399, with 27 draft true positives, 119 false positives,
zero false negatives, 241 true negatives, and four of 12 uncertain definitions
selected. The template-string case changes from 3/26 to 2/26 selected and from
two to one draft false positive. The named-escape case stays at 4/25, and
all five other case reports match the predecessor. The draft review status
is unchanged. [Successor receipt](../datasets/real-v6-successors/token-curly-escape-v1.json)
· [Source preservation receipt](../benchmarks/token-curly-escape-v1-preservation.json)

The sole removal is `tests/tokenize_rt_test.py::test_curly_escape` in
`tokenize_rt_tstrings`. It previously scored 50 with the both-revision
path `test_curly_escape → tests/tokenize_rt_test.py::<module>`. The
template change adds the guarded `test_src_to_tokens_tstring_with_escapes`
registration. The existing `curly_escape` import still binds to the same
source definition. In both revisions the verified `re.compile` initializer
captures the named escape and the helper doubles the braces in the
even-indexed text from the split. No captured code or regex runs during
analysis. The exact four input and result pairs are below.
[Base test](https://github.com/asottile/tokenize-rt/blob/ed9a32cc33e454dea90a7715663453b7070bb8cd/tests/tokenize_rt_test.py#L369-L379)
· [Head test](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/tests/tokenize_rt_test.py#L388-L398)
· [Head helper](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/tokenize_rt.py#L50-L58)
· [Python regex splitting](https://docs.python.org/3.12/library/re.html#re.split)

| Literal text | Modeled result |
| --- | --- |
| Empty string | Empty string |
| `{foo}` | `{{foo}}` |
| `\N{SNOWMAN}` | `\N{SNOWMAN}` |
| `\N{SNOWMAN} {bar}` | `\N{SNOWMAN} {{bar}}` |

The call edge to `curly_escape` remains in both revisions. There are zero
additions and zero reroutes. The directly added template-string test and
the directly added `test_curly_escape` in `tokenize_rt_unicode_escapes`
keep their after-only, score-90 evidence. Each retained recommendation and
its evidence remains identical. The total conservative paths fall from 57
to 56. Resolved call paths stay at 69 and direct changed-test paths stay at
25. Unknown or malformed rows, wrong expected text, fixture and import
overrides, changed helper or initializer code, and additional dependencies
keep evidence.

### Roundtrip file audit

In both cases, `test_roundtrip_tokenize` keeps its score-90 resolved path
to `src_to_tokens` in both revisions. Each row passes a relative filename
to builtin `open(filename)`. All four snapshots have the same three files
under `testing/resources/`. The tree records the same regular-file blob
for each path across all four revisions. `empty.py` is empty, `unicode_snowman.py`
contains an ordinary string with U+2603, and `backslash_continuation.py`
contains single and repeated explicit line continuations. The final
`tokens_to_src` helper joins the token text and the test compares it to
the full file read. [Template case provenance](../datasets/real-v6/provenance/tokenize_rt_tstrings.json)
· [Named-escape case provenance](../datasets/real-v6/provenance/tokenize_rt_unicode_escapes.json)

The captured Python files include no runner command that binds the working
directory. The provenance lists the workflow file by blob ID. To prove
the roundtrip path, analysis would need the exact invocation and working
directory from a pinned runner, or an explicit source anchor for the paths.
It would also need to rule out cwd changes by setup or plugins,
verify each filename resolves to the captured file, and prove builtin
`open` and text decoding, including the snowman. The pytest `rootdir`
determines collection IDs and storage paths. Relative `open` resolves from
the process working directory. With that binding proved, analysis could
check exact tokenization and reconstruction for each captured resource.
[Pytest root directory](https://docs.pytest.org/en/stable/reference/customize.html#initialization-determining-rootdir-and-configfile)
· [Python file opening](https://docs.python.org/3.12/library/functions.html#open)

## Roundtrip runner audit

`make evaluate-real-v6-token-curly-escape` reproduced the reference on
merged commit `fd2fd87efaf4e379cea94daafd965243bb907ab7`. The new offline
`make evaluate-real-v6-token-roundtrip` and CI gate pin the audit and
require the entire predecessor report to match. Both roundtrip tests keep
their score-90, both-revision path from `tests/tokenize_rt_test.py::test_roundtrip_tokenize`
to `tokenize_rt.py::src_to_tokens`. The delta is zero removals, additions,
and reroutes. V6 still selects **150/399**, with **27 draft true positives,
119 false positives, zero false negatives**, and four of 12 uncertain
definitions selected. The default analysis and historical receipts are
unchanged. [Runner audit receipt](../datasets/real-v6-audits/token-roundtrip-v1.json)

### What the retrieved source establishes

| Case | Base and head commits | Caller workflow Git blob in both trees | Delegate tag and commit observed during audit |
| --- | --- | --- | --- |
| `tokenize_rt_tstrings` | `ed9a32cc33e454dea90a7715663453b7070bb8cd`, `2cb9c40dd1b7dc3942b45f8675ebba49149afbc0` | `300d188c11a427c0f88da8de1ac317ab029ecc46` | `v1.8.1` → `a24cbd9649beb9074bb3f36a598632264eda0803` |
| `tokenize_rt_unicode_escapes` | `75de5c5c84e105531bd2702fae81ba973e40d830`, `32e62360acc5f0eb311ce0197ecfd57875f90066` | `8e1eb8dd4787ca69378a3435bf7c980981c5df3e` | `v1.7.0` → `e71ae5622d513fd14cb1d4c28c6b3e3daa1a97c7` |

The caller workflows cover pushes, tags, and pull requests. The audited
delegate files run a matrix on Linux and Windows. Each delegates checkout
to `fast-checkout` at its own tag. The retrieved action defaults to the
caller repository, `github.sha`, and path `.`. Its helper fetches the
requested ref and checks it out in that path. With the documented Actions
defaults, the action and the subsequent `tox -e` step start at
`GITHUB_WORKSPACE`. For a pull request, `github.sha` can be the generated
merge commit, so the checkout still has to be matched to the captured
revision. [Template caller](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/.github/workflows/main.yml)
· [Named-escape caller](https://github.com/asottile/tokenize-rt/blob/32e62360acc5f0eb311ce0197ecfd57875f90066/.github/workflows/main.yml)
· [v1.8.1 delegate snapshot](https://github.com/asottile/workflows/blob/a24cbd9649beb9074bb3f36a598632264eda0803/.github/workflows/tox.yml)
· [v1.7.0 delegate snapshot](https://github.com/asottile/workflows/blob/e71ae5622d513fd14cb1d4c28c6b3e3daa1a97c7/.github/workflows/tox.yml)
· [Checkout action and helper](https://github.com/asottile/workflows/tree/a24cbd9649beb9074bb3f36a598632264eda0803/.github/actions/fast-checkout)
· [Workspace default](https://docs.github.com/en/actions/reference/workflows-and-actions/variables#default-environment-variables)
· [Pull request event SHA](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request)

The final merge of PR #201 is `07ad77b23e3e102f92ee1a97ad4d3e283d1c398e`
and has the template head's tree `6f2d8567eab37865f730f28a6376d1bbe670a1a4`.
The final merge of PR #192 is `3686bae7ade95e9feb14bb9eb97a4f23e06fba8d`
and has the named-escape head's tree `abbdaaacfd1b558af0e969fd8ae70829c1d7d843`.
The public Actions-run and check-run queries also returned zero entries
for those two merge commits. [Template merge](https://github.com/asottile/tokenize-rt/commit/07ad77b23e3e102f92ee1a97ad4d3e283d1c398e)
· [Named-escape merge](https://github.com/asottile/tokenize-rt/commit/3686bae7ade95e9feb14bb9eb97a4f23e06fba8d)

All four trees have the same `tox.ini` blob
`5370c9485451439199ab7ab9ba30c95d9a046275`. It declares
`coverage run -m pytest {posargs:tests}` without a command-directory
override. For the audited no-argument delegation, that gives
`coverage run -m pytest tests`. The documented tox 4.23.2 default runs
commands from the tox project root. The retrieved delegate installs tox
without a version pin, so those docs describe a possible route. The
trees have no local pre-test action, `conftest.py`, or pytest configuration
section. `tests/__init__.py` is empty. `setup.cfg` configures the
`covdefaults` coverage plugin, and `requirements-dev.txt` leaves
`coverage` and `pytest` unpinned and puts only a lower bound on
`covdefaults`. Pytest's computed root directory still cannot certify
the working directory at the read. [Pinned tox config](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/tox.ini)
· [Pinned setup config](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/setup.cfg)
· [Pinned requirements](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/requirements-dev.txt)
· [Tox command directory](https://tox.wiki/en/4.23.2/config.html#change_dir)
· [Pytest plugin loading](https://docs.pytest.org/en/stable/how-to/plugins.html)

The receipt records both Git blob IDs and SHA-256 for the caller, delegate,
checkout action and helper, tox, setup, requirements, and resource bytes.
The retrieved caller bytes matched the frozen tree entries. The observed
delegate and checkout bytes matched their retrieved commit tree entries.
Source was inspected as data. The tag lookups establish the commits
observed during the audit. Public Actions-run and check-run queries for
the four exact snapshot SHAs each returned zero entries. A run record for
the matching checkout would still need to establish the event, resolved
workflow and action commits, tool versions and plugin setup, effective
command directory, and default encoding. [Tag reference semantics](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows#calling-a-reusable-workflow)
· [Workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-repository)
· [Check runs API](https://docs.github.com/en/rest/checks/runs#list-check-runs-for-a-git-reference)

### File binding and remaining limit

Conditional on a read from the matching checkout root, all three literal
pathnames identify regular-file blobs with identical bytes in the four
captured trees. Their Git IDs and SHA-256 digests were checked against the
frozen receipts. The captured bytes decode as UTF-8 and contain empty
source, an ordinary snowman string, and explicit line continuations,
respectively. The unchanged `tokens_to_src` implementation joins `tok.src`
in order. Its assertion compares the result to the process's complete
text-mode read. A separate text-only audit ran the standard-library lexer
on the verified UTF-8 bytes. Its model filled the gaps between token
positions and preserved the five escaped newlines in `backslash_continuation.py`.
The joined token text matched each input exactly, and neither middle-token
kind appeared. All 12 revision and file pairs matched on each of CPython
3.9.6, 3.12.0, and 3.14.7. The historical relative filename and default
encoding at the read remain unbound, so the replay preserves both
recommendations and all graph edges and evidence.
[Captured template test](https://github.com/asottile/tokenize-rt/blob/2cb9c40dd1b7dc3942b45f8675ebba49149afbc0/tests/tokenize_rt_test.py#L244-L256)
· [Python text-mode reads](https://docs.python.org/3.12/library/functions.html#open)

## Dotenv explicit file and stream audit

Both reference commands reproduced from merged `main` at
`a42aa74ca00ed977c3e2b28d75e553348c952914`. The new offline
`make evaluate-real-v6-dotenv-values` CI gate pins the full reference
report and a separate production-only diagnostic. The loading-flag case
still selects **40/75**, with **5 draft true positives, 33 false positives,
zero false negatives, and 30 true negatives**. Twenty-seven draft false
positives still end at `tests/test_main.py::<module>`. This slice audits
two of them. The aggregate stays at **150/399**, with **119 draft false
positives and zero false negatives**. There are zero removals, additions,
and reroutes. Both candidates keep their original score-50 fallback,
including the evidence edge in each revision.
[Pinned audit and exact records](../datasets/real-v6-audits/dotenv-values-v1.json)

| Candidate in `tests/test_main.py` | Call line base → head | Argument on the source-visible route |
| --- | --- | --- |
| `test_dotenv_values_file` | 344 → 468 | Writes `a=b` to the fixture file and passes its `Path` as `dotenv_path`. |
| `test_dotenv_values_file_stream` | 396 → 520 | Writes the same literal, enters `Path.open()` and passes the text stream as `stream=f`. |

In both revisions the fixture at `tests/conftest.py:13` joins `.env`
to `tmp_path`, initializes the empty file and yields its path. The
separate `cli` fixture has no autouse marker and is unused by both tests.
The relative import at `src/dotenv/__init__.py:3` explicitly re-exports
`dotenv_values` from `src/dotenv/main.py:367` at base and `:373` at head.
With those bindings, either explicit argument bypasses the `find_dotenv`
branch. `dotenv_values` uses `DotEnv(...).dict()` and parses the provided
file or stream. The new `_load_dotenv_disabled()` check belongs to
`load_dotenv`, which this route never calls.
[Fixture](https://github.com/theskumar/python-dotenv/blob/c715d19fb88e81f04cf3506a3c2c2812621d1b46/tests/conftest.py#L1-L16)
· [Re-export](https://github.com/theskumar/python-dotenv/blob/c715d19fb88e81f04cf3506a3c2c2812621d1b46/src/dotenv/__init__.py#L1-L4)
· [Production change](https://github.com/theskumar/python-dotenv/commit/c715d19fb88e81f04cf3506a3c2c2812621d1b46)

### Test registration and production initialization

The test-module diff adds exactly five definitions. The two disabled
tests add 11 literal `flag_value` rows each. The two enabled tests add 12
each. Their `pytest.mark.parametrize` decorators leave `dotenv_path` as
a fixture argument. The fifth definition uses
`@mock.patch.dict(os.environ, {}, clear=True)`. With the standard binding,
it registers a wrapper that patches the environment during that test and
restores it on exit. All five definitions keep after-only changed-test
evidence. The visible definitions do not change the candidate bodies or
the fixture. [Added registrations](https://github.com/theskumar/python-dotenv/blob/c715d19fb88e81f04cf3506a3c2c2812621d1b46/tests/test_main.py#L248-L369)
· [Pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
· [Standard `patch.dict`](https://docs.python.org/3.12/library/unittest.mock.html#patch-dict)

Both test modules eagerly import `sh` at line 9 and both conftests
import `click.testing` at line 2, before registering fixtures. The
snapshots omit both dependencies. The identical, blob-verified tox
configuration allows a range of `sh` versions and leaves Click, pytest,
and pytest-cov unpinned. The source does not establish the effects of
these imports on the decorator and fixture bindings at collection. This
blocks removal of the test-module fallback for either candidate.
[Pinned test workflow](https://github.com/theskumar/python-dotenv/blob/c715d19fb88e81f04cf3506a3c2c2812621d1b46/.github/workflows/test.yml)
· [Pinned tox configuration](https://github.com/theskumar/python-dotenv/blob/c715d19fb88e81f04cf3506a3c2c2812621d1b46/tox.ini)

The graph separately records `tests/test_main.py → src/dotenv/__init__.py
→ src/dotenv/main.py` imports in both revisions. The diagnostic replaces
only the head test module with the base text and keeps the production
edit. It finds no eligible recommendation for either candidate. A control
with a separate `load_dotenv` call does retain that production evidence.
Package initialization still includes `logging.getLogger`, the parser's
eager regex setup, the variables module's regex and classes, and the
evaluation of `DotEnv` and its method decorator. The diagnostic measures
selector eligibility and leaves those initialization effects unproved.
Any later narrowing needs a verified import and collection context as
well as the source-bound explicit arguments. The live analyzer and
earlier receipts, reports, and draft labels are unchanged.

## Batched offline replay

Run `make evaluate-real-v6-suite` to verify the reference, all 19
successors, and both audits. The suite checks the profile order against
the receipt sequence before analysis. Each full profile runs once and
passes its verified report to the next profile's predecessor check.
The suite uses the existing source, receipt, provenance, evidence, and
discrepancy validators. Each output is a copy, so a later predecessor
check sees the original verified report.

The roundtrip audit checks its pinned receipt and the full brace-escape
report digest. The dotenv values audit checks its pinned receipt and
the full roundtrip report digest, then reruns the existing production-only
analysis and checks both candidate paths. The resulting report retains
both audit records. The final result is **150/399 selected**, with
119 draft false positives, zero false negatives, and four uncertain
selections.

The suite reports each result and writes the existing 22 filenames in
`reports/`. A failed check exits nonzero before a dependent stage runs.
The standalone commands remain available for individual replays. To
write a suite run to a separate directory, use
`.venv/bin/python -m codeimpact.v6_suite --output-dir reports/v6-repeat`.
[Timing and verification](VALIDATION.md#batched-v6-offline-gate)
