# Caller investigation before selection

The [sealed egormkn/run-in-subdirectory pair](../meridian-v1/screen/meridian_271.json)
compares `c119991c59f9a0ef181f320213601403ad485f13` with
`c2fa7bfcbf82b2c7b4154bdc05ea97389c4b660c`. Logging delivery selected
none of the eight unchanged IDs. The [Meridian review](../meridian-v1/FRESH_MISSES.md)
records the first common stop. Its selector did not admit the dotted local
owner. In the outer function the first difference is a nested declaration,
with two separate try blocks before it. The graph's call to the helper
alone does not prove that the comprehension gets a first token.

## Callers and the first additional obligation

The common first caller obligation is to resolve the requested fixture to
the exact nested function it returns and prove actual invocation. The
module is `tests/test_run_in_subdirectory.py` in both revisions. Each row
identifies the next necessary fact and the call site.

| Test definition | Lines | Call | Required fact |
| --- | ---: | ---: | --- |
| `test_runs_command_in_current_directory` | 71–77 | 74 | cwd at 15–18 changed to the supplied temporary directory. The alias at 73 preserves all three tokens. |
| `test_allows_passing_command_as_the_first_positional_argument` | 80–85 | 83 | The singleton list at 82 contains the joined words. Splitting its first string restores the executable and flags. |
| `test_executable_is_searched_in_path` | 89–94 | 92 | The marker at 88 replaces the identity lookup with a path-producing lambda. The first token becomes /usr/bin/prettier. No system lookup is needed. |
| `test_uses_arguments_from_sys_argv_by_default` | 97–102 | 100 | The patch at 99 must still be active when the omitted argument takes the slice at 44. |
| `test_prints_help` | 105–110 | 107 | The -h token at 106 reaches the help branch at 55–57. The changed operation is unreachable on this route. |
| `test_runs_command_in_specified_directory` | 113–121 | 118 | Creation at 114–115 must establish exactly the directory forwarded at 117. |
| `test_runs_command_in_directory_at_specified_level` | 124–132 | 129 | The last argument at 127 is below two established components. The selected parent at 101 is web/client. The final file need not exist. |
| `test_propagates_return_code_from_subprocess` | 135–140 | 138 | The fixture at 42–44 supplies a nonempty list containing false. The callback and eventual return code are beyond the edit. |

## Common route in both revisions

* The test import at 12 uses the literal Poetry source mapping and
  `src/run_in_subdirectory/__init__.py` lines 1–3, which re-export the
  production function. The package entry script is never invoked.
* Lines 47–48 request request, which, capsys, monkeypatch and
  command_that_returns_with_nonzero_code. The lookup fixture at 21–30
  installs an identity function or the closest marker argument on
  shutil.which. The runner returns fn at 68. The fixture dependency
  graph is distinct from execution of fn at 49–66.
* Invocation constructs Result at 50 using the inert dataclass declaration
  at 33–39. It defines the callback at 52–56, installs it at 58 and
  forwards the supplied arguments at 60. The production function is a
  module binding. The inner functions capture their lexical variables.
* In `src/run_in_subdirectory/run_in_subdirectory.py`, main at 42
  selects argv at 43–44 and builds a parser at 46. The actual option
  processing uses getopt at 53. No argparse parse_args call enforces
  the help parser's required option group. Check command presence and
  splitting at 79–84, level requirements at 86, directory resolution
  at 93–101, directory status at 106 and the patched lookup at 110–115.
* The local definition at 117–124 → 117–125 is called by the first
  comprehension element at 126 → 127. At 118 the right side changes
  from `Path(arg).resolve()` to `Path(arg)`. Construction spans columns
  [19,28) in both revisions and the full right sides span [19,38) and
  [19,28). Stop at construction before any resolution, existence check
  or process launch.

The source supplies the declarations, literal arguments, patches and
branch conditions. Successful isolated pytest setup, ordinary import
and standard library behavior, a usable current directory and successful
temporary directory creation are explicit conditions. No host filesystem,
executable or subprocess observation can establish these paths.
