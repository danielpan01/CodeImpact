# The binding that joins the two halves of the Persian graph

The [historical source pair](../module-scope-v1/screen/scope_persian.json)
has seven unchanged tests. Before this experiment each could reach the
changed module via its test module, package and imports. The internal
calls from converters to the replacement helper were present, but none
of the tests had an edge to its converter. The earlier [path audit](../module-scope-v1/FRESH.md#five-persian-calls-lose-the-package-binding)
records that failure and the exact stable IDs.

In both revisions line 3 of `tests/test_persian.py` binds the package.
Line 1 of `persian/__init__.py` imports the public names from
`persian/persian.py`. Line 2 imports public names from
`persian/deprecation.py`. Its lines 17–18 import the **same** four
English and Arabic functions. The second wildcard therefore rebinds
those names to the same objects. It leaves the Persian number converter
alone. Each recovered recommendation carries a direct call to the
edited converter, plus all contributing import sites on each side.

| Stable test ID | Call lines | Converter | Edit start, base → head | Helper call, base → head |
| --- | ---: | --- | --- | --- |
| `tests/test_persian.py::TestArabic.test_convert_arabic_chars` | 28 | `convert_ar_characters` | 134 → 138 | 145 → 150 |
| `tests/test_persian.py::TestArabic.test_convert_arabic_numbers` | 24 | `convert_ar_numbers` | 88 → 90 | 100 → 103 |
| `tests/test_persian.py::TestEnglish.test_convert_english_chars` | 13–14 | `convert_en_characters` | 45 → 46 | 79 → 81 |
| `tests/test_persian.py::TestEnglish.test_convert_english_numbers` | 9 | `convert_en_numbers` | 22 → 22 | 35 → 36 |
| `tests/test_persian.py::TestPersian.test_convert_fa_numbers` | 33 | `convert_fa_numbers` | 112 → 115 | 125 → 129 |

The conversion definitions in that same order span 128–145 → 132–150,
82–100 → 84–103, 38–79 → 39–81, 16–35 → 16–36 and 103–125 → 106–129.
The edited mapping and helper sites provide source context. The
automatic proof covers a static call into the changed function. It
makes no claim that a particular substitution succeeded. Line 18 of
`TestEnglish.test_decode_url` binds `decode_url` and lines 36–37 of
`TestPersian.test_remove_halfspace` bind `convert_fa_spaces`. Both
targets bypass the edits. Neither test acquires a recommendation.

## Rules and bounds

[The resolver](../../scripts/package_exports.py) creates a new module
map and syntax index per revision. It reuses the analyzer's import
decoding, scope audit, dotted-name parser and argument binder. The
supported client imports a top-level package or a function from it.
A package may forward a name through explicit aliases and wildcard
imports, including nested initializers. A literal list or tuple of
unique identifiers in `__all__` filters wildcard reads. Without that
list only names without a leading underscore pass. Explicit reads
ignore the literal filter. The walk follows statements in order,
requires a single final source identity and records equivalent writes.
A conflicting overwrite stops the proof even when its spelling looks
familiar. Re-entering an active provider, crossing an unknown wildcard,
conditional definitions, hooks, shadowing and dynamic writes can all
block resolution. Some unrelated writes also veto the bounded scan.

The receiver and callee must resolve independently on both sides.
A source range in one revision cannot establish the other. The
comparison requires an unchanged stable caller, matching ordered
targets, ordinary function definitions and a compatible argument shape.
Edited callers and removed IDs are left to their existing evidence.
The model assumes ordinary package loading and isolated source bindings.
It cannot establish that external imports succeeded or that another
runtime component never modified an object.

Limits are 32 files and 150,000 source characters per revision,
12,000 syntax nodes per inspected provider or client, 160 candidate
calls, six provider levels and 128 binding visits per call, and 96
literal export entries per list. No repository or test identifier
controls the rule. [Controls](../../tests/test_package_exports.py)
exercise equivalent and conflicting aliases, literal filters, mixed
revisions, deleted providers, mutation, cycles and shadowing.
