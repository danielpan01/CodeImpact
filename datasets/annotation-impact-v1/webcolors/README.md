# Webcolors source audit and derived inputs

The HTML and hex normalization callers depend on the string operations in
`normalize_hex` or `name_to_hex`. Neither implementation changed. The head
adds real metadata. Under ordinary unittest delivery none of the 36 tests
observes that metadata. By contrast, the RGB conversion test reaches a
changed implementation **and** reads a replaced record class.

## Derivation

The [captured pair](../../evidence-priority-v1/case.json) contains
[base 00a25ab](https://github.com/ubernostrum/webcolors/tree/00a25ab738a7c0f1c1fec6b12e68a0f833afe123)
and [head 7881a2f](https://github.com/ubernostrum/webcolors/commit/7881a2f9df95f1c45dd0e48902022777add7f67b).
See the [original license and attribution](../../evidence-priority-v1/LICENSE).
The [derivation](../../../scripts/annotation_webcolors.py) calls the
original gate's input validator for hashes, history, discovery, labels
and source traces. The two projections exist in memory only. Both compare
the original base with one derived head. Neither is an upstream revision.

| Input | Ten-file bytes | SHA-256 of UTF-8 `src/webcolors.py` |
| --- | ---: | --- |
| Base | 62,280 | `88bd08241c89d8cf36987000641c2620283dca741334b8666af8c0f87d8f7ce9` |
| Full head | 62,863 | `69a06987637771a6f96176952298c448cdc42d985ec60d4ebbd986bb1732c996` |
| Annotations | 62,354 | `c078d1be468b2bb84ebfbb99b4bcf6d2baa3f978498845a2e7f9279442f87949` |
| Remainder | 62,789 | `f95061e6c0257c919d3b54ab9f47b9b4b2855d7e37c53054747b2965e346d89a` |

The other nine files are identical on all sides. Their per-file hashes
stay in the Git receipt. Exchange just the first line of each paired
range below, including its original spacing. Annotations uses the base
line numbers throughout (838 lines) and the five head headers. Remainder
uses the head line numbers throughout (839 lines) and the five base
headers. No other line changes. Production references below use
base / head ranges. The same test ranges apply in every view.

| Function | Base / annotations | Head / remainder | Binding in both | Head metadata |
| --- | --- | --- | --- | --- |
| `normalize_hex` | 313–326 | 315–328 | `hex_value` | `str → str` |
| `_normalize_integer_rgb` | 329–335 | 331–337 | `value` | `int → int` |
| `name_to_hex` | 374–401 | 376–403 | `name, spec=CSS3` | `str, str → str` |
| `hex_to_name` | 426–452 | 428–454 | `hex_value, spec=CSS3` | `str, str → str` |
| `_percent_to_integer` | 569–575 | 570–576 | `percent` | `str → int` |

All five are unique, synchronous, top-level definitions with positional
or keyword parameters. No decorators, type parameters, variadics,
positional-only or keyword-only parameters. Only the two shown defaults
exist. They capture the same string from line 34. The gate removes only
the immediate regular parameter annotations and return annotation in
these five ASTs. Each function then compares equal across revisions,
including docstring, default expressions and complete body. The gate
compares the erased module trees to their respective source revisions
and reruns the discovery audit for each derived tree.

### Which other changes remain?

Of 22 top-level functions one (`_reversedict` at 20–26) is untouched.
Two still differ after ignoring annotations. The value split and numeric
conversion in `_normalize_percent_rgb` at 353–354 / 355–356 now reassign
`value`. The integer conversion in `hex_to_rgb` at 461–463 / 463–464
now nests normalization and uses `int_value`. Both stay in the remainder.

The other 14 changed functions have unchanged bodies and at least one
annotation whose name has a new or different binding. Lines 11–14 on
both sides retain `re`, `string` and `struct`, drop `collections` and
add `NamedTuple`, `Tuple` and `Union` from `typing`. Lines 44, 46, 48 /
43–47 replace the factories for `IntegerRGB`, `PercentRGB` and
`HTML5SimpleColor`. Lines 49–50 in the head introduce `IntTuple` and
`PercentTuple`. Copying these other headers onto the base would refer to
absent names or different class objects. A projection of **all** changed
headers onto the base is unavailable. The five-function projection
requires no companion import, alias, factory or changed default.
Remainder keeps every companion and all other headers intact.

## Definition, import and use

Every measured test imports the module, at line 15 in
`tests/test_conformance.py`, line 7 in `tests/test_conversion.py` and
line 3 in both `tests/test_normalization.py` and `tests/test_html5.py`.
There is no future annotations import. With
[eager evaluation](https://docs.python.org/3.12/reference/compound_stmts.html#function-definitions)
the five edited definitions perform new name loads at import. Each
resolves to the standard `str` or `int` builtin, with no rebinding or
additional call. With
[deferred evaluation](https://docs.python.org/3.14/reference/compound_stmts.html#annotations)
the five expressions need no evaluation on an ordinary call. None
registers a decorator or runtime validator. Full and remainder also
execute the changed imports, record factories and alias expressions.
These independent initialization changes justify keeping conservative
import evidence even for a caller whose specific operation is unchanged.

The draft question is whether a delivered test executes a changed
operation or consumes changed data. Shared successful initialization
alone does not count. This assumes standard imports and builtins,
normal unittest invocation, enabled assertions, no external plugins
that inspect production annotations, and no monkey-patching. A failure
to import could block every test. The captured tox matrix includes
Python 3.5–3.8. No compatibility or runtime result is asserted for
those versions or the analyzer's interpreter.

The source review covered every use of the five function objects.
Production code calls them directly at 344 / 346, 410 / 412, 441 / 443,
461 / 463 and 492 / 493. At 588–590 / 589–591 the record builder
consumes [`map`](https://docs.python.org/3.12/library/functions.html#map)
with `_percent_to_integer`. Tests also pass functions to
[`assertRaises`](https://docs.python.org/3.12/library/unittest.html#unittest.TestCase.assertRaises)
at normalization line 36 and conversion lines 39, 42–44, 57–59, 215
and 228–230. The local converter table at conversion lines 412–418
calls `hex_to_name` through the loop variable. These uses invoke
functions without inspecting their annotations. No captured test,
setup, module initialization or helper reads those annotations,
dispatches on them or passes the five functions to an unknown consumer.
The two release-only test files outside discovery have no competing
consumer either. The build and docs scripts do not import this module.

## Specific traces

* **HTML conformance** at `tests/test_conformance.py` 212–220 loops
  over 16 literal pairs at 35–52. Line 219 enters `normalize_hex`.
  Line 220 enters `name_to_hex` with the default CSS3 specification.
  For the first row, `#000000` stays unchanged and `Black` becomes
  `black`. Lines 386–401 / 388–403 check the unchanged specifications
  at 31–41 and read the same CSS3 table at 108–256 / 110–258.
  Both calls execute unchanged operations. Neither reads metadata or a
  replaced class. The [published rank 5](../../evidence-priority-v1/RANKS.md)
  cites the valid call at 220.
* **Valid hex normalization** at `tests/test_normalization.py` 13–27
  sends the four rows at 19–24 through line 27. The regex compiled
  at 29 is unchanged. Lines 318–326 / 320–328 match six or three
  digits, double only the short inputs and return lowercase text.
  No other operation changed along this path. Published rank 11.
* **Invalid hex normalization** at 29–36 of the same file passes
  `normalize_hex` to `assertRaises` at 36. Each value at 34 fails the
  same regex and reaches `ValueError` at 319–322 / 321–324. The
  callback reads no annotations or changed class. Published rank 36
  has conservative module/import evidence. The source trace of a
  callback does not establish a resolved graph edge.
* **Positive control** at `tests/test_conversion.py` 61–75 calls
  `hex_to_rgb` at 73 with `#fff`, `#ffffff`, `#000080`. Even the first
  row enters the modified conversion at 455–463 / 457–464. Line 74
  separately uses the replaced `IntegerRGB` type at 44 / 43. Both
  impacts survive in remainder. Neither survives in annotations.
  The inner call to `normalize_hex` observes only its string result.

## Derived source drafts

The [original 36 stable IDs and source spans](../../evidence-priority-v1/labels.json)
index all three views. The full comparison uses its original classification
and rationale unchanged. In **annotations**, all 36 are draft unaffected.
The only changes are the five headers audited above, and none of the
direct, callback or downstream uses observes the metadata. The RGB record
types, percent and hex arithmetic, and all inputs are exactly the base
versions. There is no affected denominator for recall.

In **remainder**, 24 are affected and 12 unaffected. The following
source review of the remaining operations groups tests by file
and inclusive test definition ranges. Every row in the original roster
belongs to exactly one group. Each range in a list denotes a separate
test. Independent human review remains pending for all views.

| `tests/` file | Ranges | Draft | Source basis in remainder |
| --- | --- | --- | --- |
| test_conformance.py | 212–220 | Unaffected | HTML lookup and regex only, as above. |
| test_conformance.py | 222–229 | Affected | SVG calls `name_to_rgb`, which calls the edited `hex_to_rgb` at 410 / 412. |
| test_conversion.py | 17–29, 31–44, 46–59, 188–199, 201–215, 217–230 | Unaffected | Forward and reverse table lookups and errors at 386–401 / 388–403 and 439–452 / 441–454 use unchanged data. |
| test_conversion.py | 61–75, 77–91, 232–246, 248–262 | Affected | Direct or forwarded conversion through 472 / 473, 410 / 412 or 419 / 421 reaches the edited `hex_to_rgb`. |
| test_conversion.py | 101–114, 116–129, 131–147, 149–161, 163–178, 365–418 | Affected | Integer inputs reach the replaced `IntegerRGB._make` at 344 / 346 through 492 / 493, 501 / 502 or 531 / 532, including the spelling loop's second converter. |
| test_conversion.py | 272–284, 286–304, 306–324, 326–338, 340–355 | Affected | Percent triplets reach 367 / 369 and the changed split at 353–354 / 355–356 before a possible name error. |
| test_html5.py | 12–25, 44–59, 61–81, 83–90, 92–101 | Affected | Replaced record construction at 649 / 650, 735 / 736 or 838 / 839, or directly at test lines 54–55. |
| test_html5.py | 27–42, 103–110 | Unaffected | Invalid inputs exit before construction at 617–635 / 618–636 or 686–703 / 687–704. |
| test_normalization.py | 13–27, 29–36, 38–46 | Unaffected | Regex and exception traces above or unchanged clipping at 335 / 337. |
| test_normalization.py | 48–64, 66–82, 84–99 | Affected | Replaced integer builder at 344 / 346 or changed percent conversion at 353–354 / 355–356. |
