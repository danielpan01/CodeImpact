# Package dispatch v1

**Keep this experiment offline.** The two recall slices recover all eight
development misses. The first fresh comparison ties all six references.
No new slice produced a proof on the three fresh changes. The resource
checks pass, but the required fresh gain is absent. All labels describe
draft source judgments. Independent human review is pending. No analyzed
repository was checked out, installed, imported or executed.

[Inspect a test](GUIDE.md) · [All budgets](METRICS.md) ·
[First fresh comparison](FRESH.md) · [Raw trials](resources.json) ·
[Cost](PERFORMANCE.md) · [Commands and verification](COMMANDS.md)

## Development result

The parent is the [392-case scope release](../module-scope-v1/first-result.json)
at `c166c103339d0352fd7170f66490bfd911490ed3`. Its five earlier
fresh changes are now the **scope-sample** development population.
The 387 older cases retain all scope picks and ranks. The original
scope exclusions, safety vetoes and Humanize repairs remain in force.
The table covers just those five most recent development changes.
Each cell gives classified precision and recall, uncapped.

| Arm | Unchanged | Whole head | Draft FP | Newly resolved |
| --- | --- | --- | ---: | ---: |
| Shipped and each older reference | 17/30 · 17/25 | 19/32 · 19/27 | 13 | 0 |
| Exports | 22/35 · 22/25 | 24/37 · 24/27 | 13 | 5 |
| Registry | 20/33 · 20/25 | 22/35 · 22/27 | 13 | 3 |
| Formatter | 17/30 · 17/25 | 19/32 · 19/27 | 13 | 0 |
| Combined | 25/38 · 25/25 | 27/40 · 27/27 | 13 | 8 |

* [Persian](EXPORTS.md) recovers five static calls to edited converters.
  The second wildcard repeats four bindings to identical definitions.
  The URL and spacing controls still bypass the edits.
* [Filetype](REGISTRY.md) recovers the invalid-video literal, AVIF
  and HEIC. Of 32 bound calls, three reach the edited comparison, 16
  enter the method and skip that comparison, six stop at an earlier
  matcher, three have unknown byte inputs, three lack fixture prefixes
  and one has an unresolved earlier match. Eleven other definitions
  have no eligible direct call, including seven benchmark callbacks.
  The four uncertain IDs below keep that status and stay unselected.
* [Colorlog](FORMATTER.md) keeps the affected setup and both direct
  edits. The 14 setup diagnostics distinguish the explicit class
  from nine defaults, two TTY aliases, a local import and a wrapper.
  The last 13 remain draft false positives. Independent registration,
  import and shared logger paths prevent removal.

| Filetype uncertain definition | Missing fact |
| --- | --- |
| `tests/test_benchmark.py::test_infer_video_from_disk` | The callback is handed to a benchmark fixture. No proved direct invocation or pinned video prefix. |
| `tests/test_types.py::TestFileType.test_guess_m4a` | No pinned M4A prefix. |
| `tests/test_types.py::TestFileType.test_guess_mov` | No pinned MOV prefix. |
| `tests/test_types.py::TestFileType.test_guess_mp4` | No pinned MP4 prefix. |

The eight calls fill empty slots. They improve recall at every cutoff
on those two cases without displacing an existing selection. Classified
precision rises because all eight entrants are affected. There are
**zero false-positive removals** relative to scope. No inherited
witness was weakened, no protected uncapped pick disappeared and
no measured affected count fell. Older ordering differences still
produce 92 capped comparison cells with affected-ID substitutions
against shipped, async, policy or transfer. [The tables](METRICS.md)
distinguish those from new effects.

## Transfer and release

The [source-only protocol](screen/PROTOCOL.md) covered 704 adjacent
pairs in 20 projects. The three eligible changes contain 63 unchanged
definitions. Each arm selected exactly 14 affected, five unaffected
and zero uncertain definitions. The two Cucco batch tests remain
missed. Two watcher tests remain uncertain. No qualifying wildcard
or edited first-match predicate appeared. This sample cannot support
a general claim about either strategy.

The [decision rules](RELEASE.md) require a strict fresh affected-count
gain over every reference at a common case, pool and cutoff, together
with all safety and cost checks. The [candidate](freeze.json) and
[inputs](sources.json) were sealed separately. The [first fresh result](fresh-first.json)
was saved before assembling the [full report](first-result.json).
Later replays compare exact bytes and never replace the first observation.

The local commands use only the offline Python tooling. The existing
public report format, production analyzer, score order, dependency
direction, API and viewer remain unchanged.
