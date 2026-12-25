# Module scope source review

[Protocol](PROTOCOL.md) · [Pinned frame](frame.json) · [Ledger](search.json)
· [Draft annotations](annotations.json) · [Source manifest](freeze.json)

The frame and rules were locked before source inspection. All 14 pins
were available. The scan retained 495 first-parent pairs. Of 22 leads,
11 received manual source review, six failed and five qualified. Later
leads were skipped according to the kind and repository limits. The
854 distinct commits in the bounded fetch had no intersection between
repositories or with the recorded IDs in the baseline. The older Persian
names itmard/Persian and rezakamalifard/Persian were also checked.
Each operation is owned by its project. Even the two logging projects
edit different behavior, one changing the logger level and the other
dispatching a record inside a formatter.

Each case includes both complete supported Python trees, raw and
structured commit metadata, recursive tree and blob identities, hashes,
license text, configuration and discovery receipts. Each test definition
is one unit even when parametrized. Line ranges are inclusive. The five
operation judgments and the three explicit bypasses are distinct from
the full dependency labels. A changed setup can affect a test without
changing any asserted value. These are draft static judgments by one
agent, pending independent review. No target code was executed.

| Change | Kind | Discovered | Direct | Other affected | Unaffected | Uncertain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [scope_persian](scope_persian.json) | body | 7 → 7 | 0 | 5 | 2 | 0 |
| [scope_case](scope_case.json) | initialization | 9 → 9 | 0 | 9 | 0 | 0 |
| [scope_color](scope_color.json) | body | 31 → 33 | 2 | 1 | 30 | 0 |
| [scope_currency](scope_currency.json) | initialization | 7 → 7 | 0 | 7 | 0 | 0 |
| [scope_image](scope_image.json) | body | 43 → 43 | 0 | 3 | 36 | 4 |

## [Persian converter bodies](https://github.com/rezkam/persian/commit/ae9188c5aec4aad804774b30b0f55f536f357bf3)

Both revisions export functions through `persian/__init__.py:1–2`.
The deprecation module imports the same conversion bindings. In
`tests/test_persian.py:7–9` the English-number call reaches
`persian/persian.py:22–34`. Construction of a dictionary becomes
construction of an ordered tuple. All five converter tests then reach
the helper at 183–184 → 189–191. The URL call at test lines 16–18
uses only `urllib.parse.unquote` at 173 → 178. The spaces call at
35–37 uses two independent regular expressions. Neither dispatches
through an edited function.

## [Case converter logger](https://github.com/chrisdoherty4/python-case-converter/commit/3def2a557afe42da801b945464bbee7fe23a94c3)

The package initializer imports `caseconverter/caseconverter.py`. Lines
6–12 set the module logger to DEBUG → INFO and add a handler. The
relative import at `caseconverter/caseconverter_test.py:2` refers to
this same module. Test lines 35–36 pass the first mixed-case input
from line 9 to `camelcase`. Line 404 constructs Camel and calls the
shared conversion method at 194. It attempts debug logging at 212,
using the changed threshold. Cobol and Macro also delegate for their
mixed-case examples at test lines 43 and 77, despite a separate
uppercase shortcut at 374–379. Assume ordinary logging with no
external level override.

## [Formatter method bodies](https://github.com/borntyping/python-colorlog/commit/6d05e0601850a294e78b9da951d3d2bbe55220e8)

At `colorlog/tests/test_colorlog.py:92–102` the unchanged test supplies
LevelFormatter and all five levels. In `colorlog/tests/conftest.py`,
lines 68–70 construct it, 72–80 attach the handler and 45–51 start
with a DEBUG record. In `colorlog/formatter.py`, construction of the
mapping at 229–231 → 235–237 is followed by new default setup at
240–242. Record dispatch at 234 → 245 looks up DEBUG. The default
argument is evaluated even though the level is listed. In contrast,
test lines 12–13 use the default ColoredFormatter. The TTY alias,
configurations, wrappers, exports and escape-code helpers omit both
changed methods. The captured INI explicitly selects ColoredFormatter.
The two new tests are direct edits. The fixture named test_logger and a
conditional test_formatException remain outside current discovery.

## [Currency registry](https://github.com/arshadkazmi42/currency-symbols/commit/b6e1243cdd4dfa5b53a172c946148b2c76d2a953)

The binding at `currency_symbols/_constants.py:3–193 → 3–194` gains
XNO on line 182. The test module imports the public class and the
dictionary at lines 5–6. At 54 → 55 the decorator sorts all keys for
parametrization. The test queries the same binding via
`currency_symbols/currency_symbols.py:4,23`. Three further tests visit
all keys or items. The companion test-data assignment adds XNO to
KNOWN_SYMBOLS, leaving the test declaration unchanged. The two fixed
lookup controls do not query XNO. They still register the edited
dictionary at collection and use it at invocation. Their dependency
labels describe that setup, with no claim that their lookup results
change.

## [Image matcher body](https://github.com/h2non/filetype.py/commit/3eae5cedad2dc65076a501a9374abafb1d700602)

The literal at `tests/test_filetype.py:88–91` has 16 bytes and starts
with four zeroes. In `filetype/filetype.py:45,28` it reaches the
matcher loop at `filetype/match.py:30–34`. Bytearray handling at
`filetype/utils.py:60–61` preserves every byte. The order in
`filetype/types/__init__.py:15–20,121` tries Dwg, Xcf, Jpeg, Jpx,
then Jxl. The first three signatures fail. Jpx requires more than
50 bytes. In `filetype/types/image.py:64–71` the raw codestream test
fails, length exceeds eleven and the first three bytes are zero. Both
revisions compare the fourth byte. The expected value changes from
zero to twelve. The JPEG literal in test lines 21–26 matches at
`image.py:23–26` before Jxl. The JXL file itself starts ff 0a and
bypasses the changed comparison.

The stored 24-byte signature notes supplement the Git IDs for selected
non-Python fixtures. The optional mirror replay rechecks them. No binary
fixture enters the analysis request. AVIF and HEIC headers also reach
line 71 even though the comparison fails. The M4A, MOV and MP4 inputs
were not reviewed. Four definitions relying on them remain uncertain.
The benchmark labels assume normal delivery of the supplied callable.

## Verification

From the repository root run the offline validation with
`.venv/bin/python -m scripts.scope_screen`. To recheck every ledger
pair and reconstruct the captures from the original bare objects, add
`--mirrors PATH` with stores named m01.git through m14.git. Both modes
use local data only.
