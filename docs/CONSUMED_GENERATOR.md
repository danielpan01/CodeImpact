# Consumed Bracex generator

**The K=1 pick changes from `TestBraces.test_bash_cases` to
`TestExpansionLimit.test_expansion_no_limit_iexpand`.** The latter moves
from rank 13 to 1 and score 40 to 71. The other 12 recommendations retain
their scores and exact witnesses. Both picks are draft-affected.
[Original measurement](../datasets/real-fresh-method-v1/first-result.json) · [Successor](../datasets/consumed-generator-v1/successor.json)

## What reaches the edit

The pinned change is `9619f81493ed234bd7cb5971caa6faf695c6d7a4` →
`b11a36d94ef94e77846f3bbb5bc2602073047f91`. In both revisions:

1. At `tests/test_brace.py:231`, the sole executable statement calls
   `self.assertEqual(len(list(bracex.iexpand('{1..11}', limit=0))), 11)`.
   A direct package import binds the qualified helper. An ordinary
   `unittest.TestCase` supplies the assertion; the method has no decorators,
   additional parameters or later local bindings. `list` consumes the
   returned generator. `len` is evaluated on the completed list.
2. The helper at lines 46–59 binds the exact string and zero limit, leaving
   `keep_escapes=False`. The bytes check takes its text arm. At line 56,
   `ExpandBrace(keep_escapes)` constructs the local class declared at 125.
   It inherits ordinary construction from `object`. The initializer at
   128–133 stores depth, expansion state and the Boolean escape setting.
   These stores leave the ordinary method descriptor visible. The inner call
   supplies the string to `expand`. The outer `for` requests the first pair
   from builtin `enumerate(..., 1)`, which advances that inner generator.
   The limit check inside the outer loop occurs after this step.
3. At lines 393–397, the method resets state and enters the nonempty arm.
   The fresh `StringIter` yields the opening brace. Inside `get_literals`
   and `get_sequence`, the numeric-range pattern matches `1..11` immediately
   before the closing brace. The unchanged integer converter takes positive
   endpoints, default step one and zero padding, then constructs the inclusive
   range. The range branch restores the expansion flag. The top-level
   `get_literals` returns an iterable. The base iterates that value directly
   at 398. The head stores it at 398 and passes the non-None guard at 399
   before iterating at 400. This establishes execution of the edited operation
   under ordinary successful test setup. The label records reachability;
   no runtime test failure or output change was observed.

The graph retains the test-to-helper and helper-to-constructor edges. It adds
one `call` from `bracex/__init__.py::iexpand` to
`bracex/__init__.py::ExpandBrace.expand`, with the call at line 56 in each
revision and target spans 390–412 (base) and 390–414 (head). The previous
chosen path ended with a conservative module edge from `iexpand`. That edge
remains available in the graph. [Both captured revisions](../datasets/real-fresh-method-v1/case.json)

## Proof boundary

The proof checks the consuming statement, import, helper, constructor binding,
method and iterator loop in each source index. It admits literal ranges from
`{1..1}` through `{1..99}` with their exact asserted counts and `limit=0`.
It verifies the production edit by folding the specific assignment and
non-None guard around a single loop back to direct iteration. It requires
equal restored method syntax across the two revisions and a fresh temporary.
Source ranges always come from the original trees.

As in the Parse format proof, syntax fingerprints bound inspection of complex
support code. The normalized package tree covers parser helpers, class creation,
imports, regex initialization and builtin bindings. A separate fingerprint
covers its captured metadata dependency, including version-object construction.
The consumer check admits a simple test module importing the package and
`unittest`, or the audited existing collection context with the consumer's
class removed. It checks that class separately, including bases, lifecycle,
sibling methods and bindings. The captured version-test module has its own
audit. Collection of the original parametrized peers assumes the same available
brace data and ordinary repository-root invocation as the frozen labels.
The setup script is outside the test import path. No captured code or regex
is executed by this rule.

A changed receiver, replaced method, unknown initializer, shadowed builtin,
empty or unconsumed input, or unsupported edit keeps existing evidence.
One test cannot acquire a witness solely because another test supplies the
shared helper edge. A before-only or after-only proof keeps that revision;
when the report's shared graph would overstate the proved revisions the
stronger path is declined. Changed tests and independent resolved constructor
paths keep their existing precedence. The recognizer is specific to the audited
range-expansion implementation. General generator protocols, arbitrary loops
and opaque package initialization remain open.

## Exact budget comparison

The identifiers below abbreviate only the common `tests/test_brace.py::`
prefix. Their numbers describe the frozen **original** order. The successor
order is 13 followed by 1–12. The graph's stable test IDs are unchanged.

| ID | Test |
| ---: | --- |
| 1 | TestBraces.test_bash_cases |
| 2 | TestBraces.test_dollar_expand |
| 3 | TestBraces.test_empty_expand |
| 4 | TestBraces.test_internal_errors |
| 5 | TestBraces.test_negative_incr_expand |
| 6 | TestBraces.test_nested_expand |
| 7 | TestBraces.test_order_expand |
| 8 | TestBraces.test_pad_expand |
| 9 | TestBraces.test_sequence_expand |
| 10 | TestExpansionLimit.test_expansion_limt_expand |
| 11 | TestExpansionLimit.test_expansion_limt_iexpand |
| 12 | TestExpansionLimit.test_expansion_no_limit_expand |
| 13 | TestExpansionLimit.test_expansion_no_limit_iexpand |

| K | Original picks | Successor picks, in order | Original missed | Successor missed | Recall for both |
| ---: | --- | --- | --- | --- | ---: |
| 1 | 1 | 13 | 2–13 | 1–12 | 1/13 |
| 3 | 1–3 | 13, 1, 2 | 4–13 | 3–12 | 3/13 |
| 5 | 1–5 | 13, 1–4 | 6–13 | 5–12 | 5/13 |
| 10 | 1–10 | 13, 1–9 | 11–13 | 10–12 | 10/13 |

The resolved-only list gains ID 13 at every budget; the conservative-only list
now ranks IDs 1–12. Full selection stays at 13 of 17 with 13 draft TP, four TN,
zero FP/FN and zero uncertain. All four version-test bypasses remain unselected.
Every combined pick is affected at these budgets. The change improves the
explanation and changes which affected test runs first. This case now serves
as regression data. Its labels remain drafts pending independent review.

Run `make evaluate-consumed-generator` for the successor and
`make evaluate-real-fresh-method` for both original frozen engines. The
successor checks every retained graph edge and also replays all seven historical
literal-parser projections on the candidate, including python-bibtexparser's
uncaptured import. [Source preservation](../benchmarks/consumed-generator-v1-preservation.json)
