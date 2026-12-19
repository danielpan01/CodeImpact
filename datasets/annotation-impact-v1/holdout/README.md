# Four fresh changes from two repositories

The [protocol](PROTOCOL.md) was written before inspecting histories or
candidate source. A separate source review used no analyzer recommendations.
The [ledger](search.json) records the first-parent prefixes through the
stops. Bare Git object reads batched 77 and 111 pairs respectively. Of
the **54** pairs through the stops, 31 lacked an edit to a surviving
production file, 19 lacked a matching definition edit and all four leads
qualified. The other six repositories were never reached. No manual
exclusions or replacements. The three Tomli-W observations share tests
and history, so treat them as related observations.

| Pair | Base | Head and upstream change | Capture | Supported files per side | Python bytes, base → head |
| --- | --- | --- | --- | ---: | ---: |
| Tomli-W 21 | `9d939b57c45eb6b05b1afc7f0c92c030111587a5` | [deec36a6642fd88494f3185cf5721daa72e3f42d](https://github.com/hukkin/tomli-w/commit/deec36a6642fd88494f3185cf5721daa72e3f42d) | [Mapping](tomli_mapping.json) | 10 | 17,846 → 17,883 |
| Tomli-W 24 | `867b1836b5e28d410d7ffad0c7c017b2933e80a5` | [2d097810d5bc41d0fbea7686f385a80b2702f5d9](https://github.com/hukkin/tomli-w/commit/2d097810d5bc41d0fbea7686f385a80b2702f5d9) | [IO](tomli_io.json) | 10 | 17,851 → 17,846 |
| Tomli-W 33 | `d23addb902106fcf7af4c4b29d0c705896ef7974` | [285cc3a8a99af287e41537735a1434d2281c71fd](https://github.com/hukkin/tomli-w/commit/285cc3a8a99af287e41537735a1434d2281c71fd) | [Future annotations](tomli_future.json) | 10 | 17,023 → 17,013 |
| Termcolor 21 | `b2c165ab9ef8b045f153cdd30a9c089d68517986` | [beee6dd303eade2180af4fd64b27c6b45b2945b6](https://github.com/termcolor/termcolor/commit/beee6dd303eade2180af4fd64b27c6b45b2945b6) | [RGB](termcolor_rgb.json) | 4 | 17,121 → 18,954 |

Tomli-W copyright 2021 Taneli Hukkinen, [MIT](tomli-w.LICENSE).
Termcolor copyright 2008–2011 Volvox Development Team, [MIT](termcolor.LICENSE).
Each capture includes raw commits, recursive Git trees, all supported
Python sources, per-file SHA-256, both license receipts, discovery and
non-Python review inputs verified against the trees. Only source data
was inspected. No package code or upstream tests ran.

## Draft source labels

The [labels](labels.json) include the imported binding site, calls and
decorator-inclusive definition range on each side and a rationale for
every discovered test. Each definition counts once across parameter
rows. None were added, removed, outside discovery or left unreviewed.
Independent review is pending. Shared import alone does not imply use of
a changed binding. We count a changed operation reached during test
delivery, including actual consumption of changed annotation metadata
while creating a class used by the test. This says nothing about failures.

| Full change | Both-side definitions | Direct edits | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mapping | 22 | 0 | 21 | 1 | 0 |
| IO | 22 | 0 | 0 | 22 | 0 |
| Future annotations | 20 | 0 | 20 | 0 | 0 |
| RGB | 10 | 2 | 4 | 1 | 5 |

All three Tomli-W changes reach the first qualifying function through
`tests/test_write_file.py:1,4–9`. The ordinary `tmp_path` fixture and
binary file at lines 6–7 supply the destination. Line 8 passes a nonempty
dictionary and this file to `tomli_w.dump`. The package re-exports
`dump` and `dumps` at `__init__.py:4` in each revision. Only `_writer.py`
changed among Python files. The first two pairs use `src/tomli_w/` and
the third uses `tomli_w/`. No discovered test inspects either function's
annotations. The review assumes normal pytest delivery, writable temporary
files, default profiler iterations, enabled assertions and standard TOML
parsing of valid inputs. The profiler and round-trip examples include the
input bytes in `review_data`.

* **Mapping** changes `dump` at 29–34 and `dumps` at 37–39 from `dict`
  to `Mapping` in the first parameter. Both already import the ABC at 3
  and postpone annotations at 1. The loop at 33 and join at 39 advance
  `gen_table_chunks`. Its first item now uses the ABC in place of `dict`
  at 59 even for a string value. Further changed checks occur at 100 and
  base 190–192 / head 190–194. The empty document at
  `tests/test_style.py:24–25` alone skips all three. The signatures of
  `format_inline_table` and `is_suitable_inline_table` also change.
* **IO** retains postponement at 1. Line 8 imports `typing.IO` instead of
  `typing.BinaryIO`. Only the parameter at 30 uses it, in `IO[bytes]`.
  Under ordinary successful standard-library import neither binding has
  an independent consumer. The encode/write loop at 32–34 stays identical
  and every other test uses `dumps` at 37–39. The full pair has no draft
  positives. An isolated transplant of line 30 would lack its matching
  import for evaluated hints.
* **Future annotations** changes `dump` at 36–39 / 29–32, `dumps` at
  42–44 / 35–37 and `format_inline_array` at 130–142 / 123–135. Head
  1–8 switches annotation mode and imports. Base 5–15 supplies `Dict`,
  `Union` and other typing names. Local variable syntax changes at 60 / 53.
  The Python floor at `pyproject.toml:13` rises from 3.6 to 3.7. Crucially,
  every writer constructs `Opts` at 37 or 43 / 30 or 36. During import
  `NamedTuple` consumes its field annotation at 47–48 / 40–41. The same
  spelling now supplies a string instead of the builtin type. See
  [CPython 3.12](https://github.com/python/cpython/blob/v3.12.0/Lib/typing.py#L2502-L2537)
  and [3.13](https://github.com/python/cpython/blob/v3.13.0/Lib/typing.py#L2741-L2776)
  for field checks and [3.14](https://github.com/python/cpython/blob/v3.14.0/Lib/typing.py#L2718-L2746)
  for the deferred base class annotation lookup versus the head's eager
  mapping. This independent import effect accounts for all 20 positives.
  The field name stays fixed and the tests never inspect a function
  annotation.
* **RGB** changes `src/termcolor/termcolor.py:cprint` at 174–201 / 186–213
  to admit RGB tuples in the color annotations. Line 25 postpones both.
  `Iterable` and `Any` at 31–34 are unavailable at runtime for evaluated
  hints. No test requests them. The package at `src/termcolor/__init__.py:5`
  re-exports `cprint` to `tests/test_termcolor.py:7`. Lines 15–17 use
  nonempty tables, first yielding black, on_black and bold. The unchanged
  `test_sanity` loop at 39–49 calls `cprint` at 45, 47 and 49. The last
  forces formatting even without a terminal. Its nested `colored` call
  at 191 / 203 passes 103–104 and reaches the edited operations at
  158–163 / 162–175. Two parameterized tests change directly. Another
  unchanged positive uses nonempty FORCE_COLOR after setup clears
  conflicting environment variables. Five uncertainties depend on TERM
  or stdout, including empty-string parameter rows. The one bypass calls
  only `_can_do_colour`. The edited helper annotation at test lines 56–57
  and the `__main__.py` demo additions provide no further executed edit.

## Rechecking the history

The regular gate uses pinned files only. For an optional source replay,
point `mirrors` at local bare object stores named `tomli-w.git` and
`termcolor.git` with the declared tips. This rechecks both structural
batch sizes, the exact decision prefixes and all four source captures.

```sh
.venv/bin/python -c 'from pathlib import Path; from scripts.search_annotation_impact import inputs; print(len(list(inputs(mirrors=Path("/private/tmp/codeimpact-annotation-objects")))))'
```
