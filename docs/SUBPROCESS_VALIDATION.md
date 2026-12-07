# Fresh subprocess validation search

**No change qualified for a fresh ranking measurement.** Across 12 previously unmeasured repositories, the search found an unchanged Autoflake test that launches the intended script and a separate in-process bypass. The edit's head has 169 discovered tests, above the predeclared 150-definition source-review budget. We preserved that exclusion. There are no fresh picks, missed IDs, scores, uncertain labels, or precision and recall measurements at budgets 1, 3, 5 or 10. The frozen three-case benchmark reproduced at the start.

CodeImpact main was `870e59e1f0b319d387e5101882b33b1b6c03e215`. The initial search covered eight repositories. After it yielded no case, a second protocol recorded four **different** repositories before their source was inspected, using the same cutoff, history budget and admission criteria. Codex performed the source screening. No candidate recommendations were inspected and no new source labels were drafted or independently reviewed. [Initial protocol](../datasets/subprocess-validation/PROTOCOL.md) · [Reserve protocol](../datasets/subprocess-validation/RESERVE.md) · [Pinned source and decision ledger](../datasets/subprocess-validation/search.json)

## What the search found

Each row below refers to the default branch's first-parent cutoff through December 31, 2024 UTC. For four repositories we checked the latest 120 first-parent pairs. Of 480 pairs, 299 did not edit the traced files. Of the remaining 181, **132 exceeded the review budget and 49 had duplicate discovered test IDs**. The ledger records the individual head and parent, touched paths, counts or exact conflicting ID, and the blob identity, line range and SHA-256 of each cited source span.

| Order | Repository | Cutoff | Launch evidence and disposition |
| ---: | --- | --- | --- |
| 1 | PyCQA/eradicate (requested as myint/eradicate) | `5e9eb21` | In `test_eradicate.py:550–561` the adjacent literals produce the single argument `-meradicate`. The filename passed next is the input. The module origin is unbound. |
| 2 | PyCQA/mccabe | `60cf21c` | Tests call the imported complexity checker. Passing `"mccabe.py"` to `get_module_complexity` reads that file as input. |
| 3 | PyCQA/autoflake | `910f22d` | The test module constructs an absolute script argument from its own location. All 25 heads editing `autoflake.py` had 166–169 discovered definitions. See the two-revision trace below. |
| 4 | mgedmin/check-manifest | `ee3b409` | The suite lives in `tests.py`, outside current discovery. Its subprocess helper also accepts external tool commands. |
| 5 | PyCQA/pycodestyle | `368d9dc` | `ShellTestCase` replaces the current streams and argv and calls `pycodestyle._main()` in process. |
| 6 | PyCQA/pyflakes | `d9e32c4` | `IntegrationTests` creates a temporary input and locates the extensionless `bin/pyflakes` from `pyflakes.__file__`. The script imports its entry point. The neighboring `TestMain` override invokes main in process. All 89 heads editing the traced files had 466–535 discovered definitions. The extensionless script would also need auxiliary review data. |
| 7 | nedbat/cog | `9c547bd` | CLI tests call `main` or `callable_main` in process. The writable-file path does use a shell, for `chmod`, `attrib` or `echo`. |
| 8 | kislyuk/argcomplete | `5700102` | Setup starts a shell through pexpect. Strings such as `python3 ./prog basic f` with a tab request interactive completion. There is no direct Python runner binding at that site. |
| 9 | myint/unify | `fb5414f` | Tests construct temporary inputs and call `unify._main` with explicit argv and stream objects. |
| 10 | PyCQA/docformatter | `eb1df34` | The cutoff fixture invokes the virtual environment's installed command, optionally through coverage. Historical fixtures did anchor `docformatter.py` to their own files. Of 61 traced edit heads, 49 had duplicate IDs and the other 12 had 262–275 definitions. |
| 11 | rstcheck/rstcheck | `eb2bff6` | The repository path locates inputs. CLI tests pass the application to Typer's in-process `CliRunner.invoke`. |
| 12 | jendrikseipp/vulture | `4ecc149` | The general runner uses `-m vulture`. A different test launches each whitelist file under a module-relative directory; glob results and an interpreter version guard determine which files participate. All six whitelist edit heads had 234–268 discovered definitions. |

## Closest source-backed launch

The Autoflake change adds a skip-file regex and a check in `fix_code`. Its first parent is `23cfe6fb386a3ac3c092262df09b20c388228123` and its head is `d90f8f4d3f0a0a62863dd9ae1e9504c3f356e1a6`. The following is a conditional source trace through normal setup, without running either revision. [Upstream diff](https://github.com/PyCQA/autoflake/commit/d90f8f4d3f0a0a62863dd9ae1e9504c3f356e1a6)

| Boundary | Base | Head |
| --- | --- | --- |
| Test and argv | `test_autoflake.py:23–32,2630–2650` | `test_autoflake.py:23–32,2673–2693` |
| Script entry and delegation | `autoflake.py:1581–1602` | `autoflake.py:1589–1610` |
| File selection and stdin dispatch | `autoflake.py:1531–1552` | `autoflake.py:1539–1560` |
| Read stdin and call `fix_code` | `autoflake.py:969–979` | `autoflake.py:977–987` |
| Change inside `fix_code` | `autoflake.py:891–908` | `autoflake.py:896–915` |

**Launch.** In each revision, `SystemTests.test_end_to_end_from_stdin` is an unchanged, plain unittest method. Its class has no custom setup. The module-level command starts with `sys.executable` and the absolute path to the sibling `autoflake.py`, built from the test file's directory. The method appends the two literal arguments `--remove-all` and `-`, uses stdlib `Popen` with stdin and stdout pipes, and passes a nonempty literal byte string to `communicate`. The embedded imports and print statement are child input data. Both sides assert the same output.

**Dispatch.** Both script guards call `main`, which supplies argv and standard streams to `_main`. The CLI has one long option matching `--remove-all`. On the normal stdin route, the single `-` goes to `_fix_file`, which reads the stream and calls `fix_code`. The base passes the nonempty-source guard. The head then searches that source for the new skip marker; this input has none and continues. `UnitTests.test_imports` at lines 39–40 in both test files is a body-level bypass: it reads `SAFE_IMPORTS` in the parent without launching a child or invoking `fix_code`. It still imports the production module, so the head's new module-level regex initialization is a distinct dependency. It would be incorrect to turn that bypass alone into a whole-change unaffected label. [Base source](https://github.com/PyCQA/autoflake/blob/23cfe6fb386a3ac3c092262df09b20c388228123/autoflake.py) · [Head test](https://github.com/PyCQA/autoflake/blob/d90f8f4d3f0a0a62863dd9ae1e9504c3f356e1a6/test_autoflake.py#L2673-L2693)

**Scope.** The anchored path identifies a repository file without consulting an installed console wrapper. A stronger whole-change dependency claim would also need to bound package initialization and configuration: the module imports external Pyflakes, and the CLI looks for configuration up the directory tree before processing stdin. The 169-definition head already fails the review budget. The example supplies no measured recovery and cannot establish that a new cross-process edge would improve a fixed-budget list.

## Reproduction and next accuracy step

`search.json` can be read without a network connection. The offline source verifier takes a directory of full **bare** mirrors named after the repository (for example `autoflake.git`). The ledger gives canonical repository names and pinned commits. This optional acquisition step populates an empty mirror directory once. It retrieves Git objects without creating working trees.

```sh
.venv/bin/python - <<'PYTHON'
import json
import subprocess
from pathlib import Path

root = Path("reports/subprocess-validation")
root.mkdir(parents=True, exist_ok=True)
ledger = json.loads(Path("datasets/subprocess-validation/search.json").read_bytes())
for row in ledger["repositories"]:
    name = row["repository"]
    mirror = root / (name.split("/")[1] + ".git")
    if not mirror.exists():
        subprocess.run(["git", "clone", "--bare", f"https://github.com/{name}.git", str(mirror)], check=True)
PYTHON
```

With those objects present, all three commands below run offline:

```sh
.venv/bin/python -m scripts.replay_subprocess_search reports/subprocess-validation
PYTHONHASHSEED=73 .venv/bin/python -m scripts.replay_subprocess_search reports/subprocess-validation --reverse
make evaluate-fixed-budget
```

The verifier checks the ledger, both protocols, 12 pinned tree identities, 39 source spans and all 480 history rows against the local objects. Reversing source and blob order exercises discovery at the same commits. The human-readable dispositions document source inspection; the verifier checks their inputs. Fresh precision and recall remain unmeasured. The published fixed-budget replay retains its original universe and measurements.

**Prioritize the known ranking error in seed-isort-config.** At K=1, its only combined pick is `tests/seed_isort_config_test.py::test_exclude`. It receives score 90 for a valid call to `main`, but the temporary-directory case creates a settings file and bypasses the edited expressions used when rewriting one. Audit that branch against an existing-file positive control, then compare exact budget picks and displacement. This offers a measured unnecessary pick and a source-visible path for the next accuracy test. Revisit subprocess resolution when a source-labeled case fits a prospectively funded review budget. [Frozen picks and witnesses](../datasets/fixed-budget-v1/first-result.json)
