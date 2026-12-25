# Why the fresh selections stayed unchanged

[First result](fresh-first.json) · [Source traces](screen/TRACE.md) ·
[Draft labels](screen/annotations.json) · [Local inspection](GUIDE.md)

All eight recorded orders agree within each of the five cases. The shipped,
HTTP and combined reports also have the same digest within each case.
Across the full head, 19 of 27 draft-affected definitions were selected,
including both direct edits. The other 13 selections were draft-unaffected.
All four uncertain definitions remained unselected. The eight misses were
already absent from the shipped and HTTP orders at **unlimited** budget.
No exclusion or rank change caused them.

This audit follows the saved `edges` from caller to dependency, separately
for each revision, counting each reachable edge ID once. Across all 21
errors, every such edge is a module or import edge. The tables use
one-based inclusive source lines. A single location applies on both
sides. The judgments are static drafts pending independent review.

## Five Persian calls lose the package binding

Each test has just one outgoing edge, to its test module. Line 3 imports
`persian`. The graph follows both wildcard imports at
`persian/__init__.py:1–2`, including the second route through
`persian/deprecation.py:17–18`. Each test reaches five edges in each
revision. The sole changed endpoint is `persian/persian.py::<module>`.
The first missing edge is the call from the test to the converter.

| Stable test ID | Call line | Converter in `persian/persian.py` | Mapping starts, base → head | Call to `_multiple_replace`, base → head |
| --- | ---: | --- | ---: | ---: |
| `tests/test_persian.py::TestEnglish.test_convert_english_numbers` | 9 | `convert_en_numbers` | 22 → 22 | 35 → 36 |
| `tests/test_persian.py::TestEnglish.test_convert_english_chars` | 13 | `convert_en_characters` | 45 → 46 | 79 → 81 |
| `tests/test_persian.py::TestArabic.test_convert_arabic_numbers` | 24 | `convert_ar_numbers` | 88 → 90 | 100 → 103 |
| `tests/test_persian.py::TestArabic.test_convert_arabic_chars` | 28 | `convert_ar_characters` | 134 → 138 | 145 → 150 |
| `tests/test_persian.py::TestPersian.test_convert_fa_numbers` | 33 | `convert_fa_numbers` | 112 → 115 | 125 → 129 |

All five converter-to-helper calls **are** in the graph. The missing
package binding disconnects those calls from the tests. The same module
route is available to the URL and spacing controls, which bypass the
edited conversions.

## Three image probes lose two links

Each test enters its module, which imports `filetype` on line 8.
`filetype/__init__.py:5–7` uses wildcard exports. The 29 reachable edges
per revision include the import at `filetype/types/__init__.py:10`.
They reach the changed image module, with no route to `Jxl.match`.

| Stable test ID | Missing package call | Evidence for reaching `filetype/types/image.py:71` |
| --- | --- | --- |
| `tests/test_filetype.py::TestFileTypeMIME.test_guess_video_invalid` | `guess_mime` at 90 | Literal at 89 begins `00 00 00 00` and has 16 bytes |
| `tests/test_types.py::TestFileType.test_guess_avif` | `guess` at 54 | Pinned AVIF signature starts `00 00 00 20` |
| `tests/test_types.py::TestFileType.test_guess_heic` | `guess` at 48 | Pinned HEIC signature starts `00 00 00 18` |

The internal calls from `guess_mime` to `guess` and then to `match`
survive at `filetype/filetype.py:45,28`. The second gap is inside
`filetype/match.py:30–34`. The graph resolves `get_bytes` at 30 but
has no call edge from `matcher.match(buf)` at 33 to the registered
`Jxl.match`. The [ordered matcher trace](screen/TRACE.md#image-matcher-body)
shows why these inputs reach the changed fourth-byte comparison. Even
a call to `Jxl.match` alone would leave that question open. The raw JXL
fixture returns on the earlier `ff 0a` check.

Both missed groups expose the same distinction. The
[import reader](../../src/codeimpact/analyzer.py#L138-L151) records the
provider of a wildcard import and skips individual wildcard bindings.
The [propagation rule](../../src/codeimpact/selection.py#L119-L142)
separates deferred body edits from eager initialization. A route through
an aggregate module still needs a [possible reference](../../src/codeimpact/analyzer.py#L1005-L1013)
to an edited declaration. These saved import paths stop short of that
declaration. Both cases have empty HTTP witnesses and empty scope ledgers.
The [scope engine](../../scripts/scope_engine.py#L82-L99) reviews existing
recommendations only.

## Why Colorlog keeps 13 false positives

Ranks below use the whole head. The two added methods occupy ranks 1–2.
Rank 3 is the unchanged positive
`colorlog/tests/test_colorlog.py::TestLevelFormatter.test_level_formatter`
at 91–101 → 92–102. It passes `LevelFormatter` explicitly. All 13 false
positives have six reachable edges per side and a conservative witness
valid on both sides.

| Rank | Stable test ID | Base lines → head lines | Source route |
| ---: | --- | --- | --- |
| 4 | `colorlog/tests/test_colorlog.py::test_braces_style` | 78–81 → 79–82 | Default |
| 5 | `colorlog/tests/test_colorlog.py::test_colored_formatter` | 11–12 → 12–13 | Default |
| 6 | `colorlog/tests/test_colorlog.py::test_custom_colors` | 15–19 → 16–20 | Default |
| 7 | `colorlog/tests/test_colorlog.py::test_no_reset` | 26–32 → 27–33 | Default |
| 8 | `colorlog/tests/test_colorlog.py::test_percent_style` | 72–75 → 73–76 | Default |
| 9 | `colorlog/tests/test_colorlog.py::test_reset` | 22–23 → 23–24 | Default |
| 10 | `colorlog/tests/test_colorlog.py::test_secondary_colors` | 35–60 → 36–61 | Default |
| 11 | `colorlog/tests/test_colorlog.py::test_some_secondary_colors` | 63–69 → 64–70 | Default |
| 12 | `colorlog/tests/test_colorlog.py::test_template_style` | 84–87 → 85–88 | Default |
| 13 | `colorlog/tests/test_colorlog.py::test_ttycolorlog` | 104–110 → 128–134 | TTY alias |
| 14 | `colorlog/tests/test_colorlog.py::test_ttycolorlog_notty` | 113–119 → 137–143 | TTY alias |
| 15 | `colorlog/tests/test_example.py::test_example` | 1–10 | Local import |
| 16 | `colorlog/tests/test_wrappers.py::test_colorlog_basicConfig` | 16–18 | Wrapper |

**Ranks 4–14.** Each score-50 witness ends after one hop at
`colorlog/tests/test_colorlog.py::<module>` (1–136 → 1–160). The head
adds a logging import at 3 and methods at 104–111 and 113–125. The
unchanged positive at rank 3 shares this witness. The decisive source
difference is the argument consumed by `colorlog/tests/conftest.py:68–70`.
The first nine controls use the default `ColoredFormatter`. The last two
use its alias at `colorlog/formatter.py:239 → 251`. The fixture's returned
function constructs the selected class at 70. No edge connects these
tests to that choice. The [companion check](../../scripts/scope_companion.py#L469-L481)
stops on the captured conftest with the recorded reason
`Fixture or driver shadowing`. This is a guard against unproved setup,
without a finding that a name was actually shadowed.

**Ranks 15–16.** Both witnesses end at `colorlog/formatter.py::<module>`
(1–239 → 1–251) via `colorlog/__init__.py:6–11`. The example's local
import at 3 gives a two-hop witness scoring 40. Line 7 constructs
`ColoredFormatter`. The wrapper test first enters its test module and
then follows the import at 5, for three hops scoring 30. Line 17 calls
`basicConfig`, whose nested helper chooses `ColoredFormatter` at
`colorlog/wrappers.py:61`. Neither path qualifies for the one-hop
companion check. The [production check](../../scripts/scope_body.py#L171-L178)
also declines a captured conftest. The [recorded diagnosis](../../scripts/scope_engine.py#L60-L79)
is `Test registration changed alongside production code.` It describes
the mixed edit. Neither selected path establishes a call to the edited
`LevelFormatter` methods.

## Inspect the saved evidence

Use the [comparison guide](GUIDE.md) to inspect `paths.before` and
`paths.after` separately from the chosen `original` witness. For Colorlog,
compare the rank-3 and rank-5 arguments before relying on their identical
scores. For either missed package, start at the test's first outgoing
edge and check which declaration, if any, the reachable imports identify.

```sh
make compare-scope GROUP=fresh FILTER=missed
make compare-scope CASE=scope_color POOL=whole_head FILTER=unaffected
make explain-scope CASE=scope_color TEST=colorlog/tests/test_colorlog.py::TestLevelFormatter.test_level_formatter FORMAT=json
make explain-scope CASE=scope_color TEST=colorlog/tests/test_colorlog.py::test_colored_formatter FORMAT=json
```
