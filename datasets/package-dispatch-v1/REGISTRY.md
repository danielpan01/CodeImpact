# Reaching the edited byte comparison

The [Filetype development pair](../module-scope-v1/screen/scope_image.json)
goes from `0c7f219ea20a50b636c4a279af8694b0edf8419c` to
[`3eae5cedad2dc65076a501a9374abafb1d700602`](https://github.com/h2non/filetype.py/commit/3eae5cedad2dc65076a501a9374abafb1d700602).
Of 32 callers identified by the offline public export resolver, three have
a proof that they evaluate the first edited comparison in both revisions.
The same inclusive line numbers apply on both sides.

| Unchanged test | Input and public call | First four bytes, hex | Fourth byte equals 0 before / 12 after |
| --- | --- | --- | --- |
| `tests/test_filetype.py::TestFileTypeMIME.test_guess_video_invalid` | 16-byte literal at 89, `guess_mime` at 90 | `00 00 00 00` | true / false |
| `tests/test_types.py::TestFileType.test_guess_avif` | fixture directory at 11, `guess` at 54 | `00 00 00 20` | false / false |
| `tests/test_types.py::TestFileType.test_guess_heic` | fixture directory at 11, `guess` at 48 | `00 00 00 18` | false / false |

The last two tests demonstrate why reaching an edited operation and
changing a result are distinct. None of these proofs predicts a failure.

## From the public call to the predicate

1. The [export resolver](../../scripts/package_exports.py) supplies the
   definition and call site for each revision. The package initializer
   re-exports functions at `filetype/__init__.py:5–7`. In `filetype/filetype.py`,
   `guess_mime` calls `guess` at 45. The nonempty argument passes the
   guard at 28 and reaches `match`.
2. At `filetype/match.py:12,16`, the default parameter captures the
   imported registry. The conversion at 30 follows `filetype/utils.py:60–61`
   and 28–42 for the bytearray, or 63–64 and 13–25 for a file path.
   Line 10 caps the read at 8192 bytes.
3. `filetype/types/__init__.py:121` concatenates seven groups into an
   82-element list. Lines 10 and 15–20 bind the module and construct
   the first five receivers. `filetype/match.py:32–34` tries them in
   order and returns the first match. In `filetype/types/image.py`,
   Dwg at 372–373 and Xcf at 388–390 reject the prefixes, then Jpeg
   at 22–26 rejects their first byte.
4. Jpx at 40–48 requires more than 50 bytes. The literal is shorter.
   The captured headers alone leave this length test open. On the
   longer branch their fourth bytes rule out the required 12 at 46.
   Both possibilities therefore continue.
5. Jxl at 62–80 skips the raw codestream branch at 64–66 and passes the
   length and first three byte checks at 67–70. All three inputs reach
   the changed fourth-byte comparison at 71. The proof ends there.

The JPEG literal at `tests/test_filetype.py:22–23` matches Jpeg before
Jxl. The raw JXL fixture at `tests/test_types.py:36` starts with `ff 0a`,
so it enters Jxl and skips line 71. Missing M4A, MP4 and MOV prefixes
remain unresolved. A JPX prefix compatible with a match on the longer
branch also leaves the earlier outcome unresolved.

## Evidence and limits

[Source binding](../../scripts/package_registry_source.py) reuses the
analyzer's import decoding and lexical binding audit. It accepts single
definitions, explicit registry imports, tuple groups of direct
constructors, a list built by ordered concatenation and a first-match
loop. Constructors may be inert or pass two literal class attributes
through a bounded chain of initializers to private fields. Rebinding,
module effects, unsupported setup, dynamic constructors and registry
mutation block the proof. The model assumes a normal isolated test
invocation with standard builtins and library behavior, the captured
package on the import path and the recorded fixture files available.
It cannot account for external plugins or state left by other runs.

The [interpreter](../../scripts/package_registry.py) requires a single
modified method and checks the whole syntax tree after normalizing only
literal right-hand bytes of corresponding indexed comparisons. All
other files must agree. It reads a literal or looks up the exact source
path in the caller-supplied, pinned `fixture_signatures` for each side.
Those 24-byte notes date from the [earlier capture](../module-scope-v1/screen/TRACE.md).
The matching Git blob IDs in both receipts are
`f3a841bae5f857d75c8ea510f2c0a7027d0f03ef` for `tests/fixtures/sample.avif`
and `6add8be92e2f50c82bae540b7f03142f87937efa` for `tests/fixtures/sample.heic`.
Authenticating the capture is the replay driver's responsibility. A prefix
alone cannot verify a whole Git blob. The interpreter reads no fixture
files and never imports or executes captured Python.

Each revision records input provenance, calls, registry construction,
iteration order through the stopping point, initializer and method
locations, and individual checks. A null check result means either
truth value is possible. A check marked `certain: false` is conditional
on an earlier guard. The edited comparison must be certain. A blocker
on either side withholds the route. A negative decision alone never
removes an existing recommendation.

Bounds per revision include 48 files, 150,000 source characters, 25,000
visited syntax nodes, 160 callers, 512 constructor entries, 128 ordered
receivers per registry and eight levels of inheritance. A route permits
four function bodies through the loop, 8192 input literal bytes, a
65,536-byte read cap, 512 Boolean expression visits and 96 checks per
matcher. Exceeding a bound leaves the proof open.

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_package_registry.py`.
The [controls](../../tests/test_package_registry.py) use a separately
authored package and the historical development pair. They include
different receiver and method names, reordered registries, hidden
shadowing, mutations, unavailable bytes and one-sided changes.
