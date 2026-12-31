# Path closure v1 · runner settings diagnostic

[Reader](../../scripts/runner_settings.py) · [Tests](../../tests/test_runner_settings.py) · [Route audit](ROUTES.md) · [Study rules](POLICIES.md)

**170 of the 560 supported changes come with captured runner configuration. For 96 of them the
reader understands every relevant setting and finds it equal in both revisions.** In 72 at least
one setting stays open, two change a relevant setting, and 390 have no captured configuration.

This is a diagnostic. It withdraws nothing and changes no label. Every configuration retain of the
earlier milestones stays in force, even where the reader says `supported`.

## Status of the 560 changes

| Status | Changes | 24-project panel | Meaning |
| --- | ---: | ---: | --- |
| `supported` | 96 | 16 | Every relevant setting is understood and equal in both revisions. |
| `unsupported` | 72 | 8 | At least one setting is open. |
| `changed` | 2 | 0 | Everything is understood, and a relevant setting differs. |
| `missing` | 390 | 0 | At least one revision has no captured configuration. |

* The status is decided in the order missing, unsupported, changed, supported.
* 78 of the 96 have no runner section in any root file. Ten use `pyproject.toml`, five `pytest.ini`,
  two `setup.cfg` and one `tox.ini`. 18 have textual differences that cannot matter, such as a
  new version number.
* The two changes are `life_tables`, which adds a `setup.py` with a project name and a module, and
  `horizon_333`, which adds a requirement on pytest.
* The open panel projects are 025, 026, 038, 132, 162, 232, 276 and 352.
* `horizon_082` stays unavailable and is not one of the 560.

## Interface

```python
from scripts.runner_settings import compare, inventory

base = inventory(texts, tree)  # one revision: text by path, and the complete Git tree
settings = compare(base, head)  # status, reason, facts, open, changes, differences, names
```

* `texts` is `review_data` of the capture plus **the Python files of the root folder**. A capture
  keeps Python files with the sources, so the caller adds them for both revisions. A `setup.py`
  that the tree lists without its text gives `missing`.
* `tree` is `revisions[side]["receipt"]["tree"]`. Every text has to match its blob in that tree.
* A fact names its revision, file, key, value and one-based line. `open` lists every setting that
  nothing can vouch for, and `reason` is the first of them.
* `names` holds the import names that the project declares as its own. An outside dependency with
  such a name has to be refused. In `meridian_300` a test imports `k3ut`. No captured file has that
  module name, but `pyproject.toml` maps it to the root folder.
* Raw `review_data` is no substitute for an inventory. It would turn 32 open changes into
  supported ones.

## What an inventory guarantees

* The tree is the complete recursive listing of the pinned commit, and it is not truncated. Only
  the tree can prove that a file does not exist.
* A capture holds text for ordinary root files with these names: `pytest.ini`, `tox.ini`,
  `pyproject.toml`, `setup.cfg`, `requirements.txt`, `requirements-dev.txt`,
  `requirements-test.txt`, `Pipfile`, `.python-version`, `NOTICE` and `NOTICE.txt`. Some captures
  also hold test data, which the reader ignores.
* It never holds text for `.pytest.ini`, `pytest.toml`, `.pytest.toml`, a symbolic link or a nested
  runner file. If the tree lists one that pytest could read, it is open.
* An empty inventory is a positive fact: the root has no runner section. An empty plain mapping
  proves nothing and gives `missing`. Defaults are never assumed for text that was not captured.
* In all 170 captures the trees are complete, every text matches its blob, and no root runner file
  or `setup.py` lacks its text.

## What is supported

pytest uses the first file with a runner section, in the order `pytest.toml`, `.pytest.toml`,
`pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini`, `setup.cfg`. The reader does the same. A
later file may repeat the first one and may not contradict it.

| Treatment | Settings |
| --- | --- |
| Read exactly. A difference is `changed`. | `python_files`, `python_classes`, `python_functions`, `--import-mode`, `pythonpath` with `.` or `src`, `-p no:` for `cacheprovider`, `doctest` and `warnings`, `asyncio_mode` and its loop scopes, requirements on pytest and seven known plugins, project name, package and module mappings, build backend |
| Recorded, never compared | active runner file, ignored runner files, packaging commands |
| Harmless. May differ, and the difference is recorded. | output, colors, verbosity, time limits, strictness, markers, coverage paths, reports, `testpaths`, `norecursedirs`, `minversion`, selection by `-k`, `-m`, `--ignore` or `--deselect`, log formats, warning filters that do not raise |
| Open, because it can start, stop or replace code | `usefixtures`, Django and environment settings, log levels, warning filters that raise or import their category, doctest collection, `-p` with a plugin name, `--pyargs`, `-c`, `--rootdir`, `--confcutdir`, `--noconftest`, process options such as `-n`, random order, fixed arguments, entry points such as `pytest11`, build hooks |
| Open, because the text does not settle it | unknown options and plugins, uncaptured lists of requirements, `pytest.toml` and `[tool.pytest]`, which only pytest 9 reads, a pytest pin below 6 with an active `pyproject.toml`, a runner section in the wrong file, two files that contradict each other, repeated keys, text that does not parse, control characters, more than 32,768 characters |

`supported` does not mean default. A consumer has to honor the facts. `meridian_037` and
`sem_bookmarks` set `--import-mode=importlib`, for example.

`supported` rests on five assumptions that captured text cannot show. They are in `ASSUMPTIONS`.

* **Invocation.** pytest starts in the repository root with at most test paths as arguments. No
  `PYTEST_*` or `PYTHON*` variable is set, and no configuration file lies above the root.
* **Version.** The installed pytest and its plugins know every option they are given.
* **Plugins.** Every plugin that matters is declared in a captured root file under a name that
  starts or ends with pytest. Any other one leaves tests alone.
* **Source.** Tests import the captured source and not a separately built copy. A packaging command
  adds no startup file and no plugin unless `setup.py` or its helper says so.
* **Hooks.** `conftest.py` and `pytest_plugins` are Python code and belong to other checks.

## Packaging commands

`cmdclass` replaces steps of a package build. The studied command is pytest, which never reads it.
It cannot change an option, a plugin or the collected tests, so its names are recorded and never
compared. Two routes to the runner remain, and both stay open:

* a `test` command, whose class may start pytest with options that no file shows
* an installing command that adds a startup file or a `pytest11` plugin, if `setup.py` or its helper
  mentions one

The names have to be visible. That means constant keys, or a call without arguments to one function
in a captured root file whose returned keys are constant on every branch.

| Control | Text | Status |
| --- | --- | --- |
| Positive | `setup(cmdclass=tools.commands())`, and `tools.py` can only return `docs`, `sdist` and `upload` | `supported` |
| Negative | the same call, but one branch of the helper adds `test` | `unsupported` |
| Negative | the same call, but the text of `tools.py` was not passed | `unsupported` |

Six of the 170 changes set `cmdclass`. The rule makes `life_weights` and `meridian_273` supported.
`atlas_send` and `prism_238` replace `test`. `helper_lexer` and `life_tokens` stay open for other
settings. Compiled modules and a replaced distribution class are still open, because they can
change what a test imports or which commands exist.

## Evidence that would settle an open setting

`Changes` counts the changes with this setting. `Only` counts those where nothing else is open. Each
line names the smallest evidence that is enough for that setting on its own.

| Open setting | Changes | Only | Smallest sufficient evidence |
| --- | ---: | ---: | --- |
| A list of requirements is in the tree without captured text | 30 | 22 | The text of that blob. Its hash is already in the receipt. |
| A declared plugin is unknown | 26 | 5 | Pinned text of its entry point module, to show its hooks, automatic fixtures and imports |
| The project registers itself as a runner plugin | 11 | 1 | A trace of that module in the captured source, as for a `conftest.py` |
| An option is unknown | 7 | 0 | Pinned text of the plugin that defines it |
| Doctests are collected from modules or text files | 6 | 3 | Proof that importing every collected module avoids the edit |
| The project name is computed | 5 | 2 | One constant assignment of that name in the captured file |
| Django settings | 5 | 0 | Pinned text of pytest-django and of Django's startup, to show which project modules and fixtures they run |
| Build hook, such as compiled modules | 4 | 2 | Evidence that tests import the checkout, or that the hook writes no imported module |
| Another entry point, such as a flake8 extension | 4 | 4 | Proof that neither a test nor an outside call starts the host program |
| No single plain `setup()` call | 2 | 1 | The constant values behind that call |
| A log level | 2 | 1 | Proof that no reached log call formats a project object |
| A replaced `test` command | 2 | 0 | A record that the suite is started with pytest and not through `setup.py` |
| Warnings become errors | 2 | 0 | The known warnings on the path, and proof that their exceptions avoid the edit |
| A runner file in a folder above a test | 1 | 0 | Its text. The blob is in the tree. |
| Another import root in `pythonpath` | 1 | 0 | Proof that no captured module gets a second import name |
| A project module in `testpaths` | 1 | 1 | Proof that importing it avoids the edit |
| A fixed path in `addopts` | 1 | 0 | A check in the tree that it only names tests |
| An unknown build backend | 1 | 1 | Evidence that tests import the checkout |
| `[pytest]` in `setup.cfg` | 1 | 0 | The pinned pytest version. Old ones read the section, later ones refuse it. |
| Tests spread over processes | 1 | 0 | Pinned text of the plugin's protocol for one test |

On the panel, an uncaptured list of requirements is all that keeps 025, 232 and 276 open. In 026 it
is the declared pytest-django. A capture that also keeps every list of requirements settles the
first three, unless such a list names an unknown plugin.

## Inherited protection on the 560 changes

A configuration retain of Safe Runner or a later study protects 271 selected unchanged tests in 39
changes. The older lifecycle study also stopped at runner settings that it could not verify. With its
decisions the numbers are 359 tests in 47 changes. The table counts the 271.
By draft label 177 are affected, 74 unaffected and 20 uncertain. The [earlier
policy](../../scripts/safeconfig_policy.py) made these stops. It accepts very little text on
purpose and reports the first problem only.

| Recorded stop | Setting behind it | Changes | Affected | Unaffected | Uncertain |
| --- | --- | ---: | ---: | ---: | ---: |
| Unverified pyproject settings | Any table except `[tool.black]`. In all 21 a project or build table is enough. Ten also hold a runner section. | 21 | 89 | 47 | 3 |
| Unsupported addopts | Coverage options in `life_orders` and `recv_number`, `--pspec` in `safe_wait`, a fixed path with `--pep8` and `--flake8` in `meridian_162` | 4 | 5 | 3 | 6 |
| Unverified runner binding | A name in Python code: `PYTEST_RUNNER` in `arg_bencode`, `pytest11` in `horizon_174`, `pytest_args` in `prism_310` | 3 | 13 | 7 | 7 |
| Unsupported testpaths | Any value: `life_connector`, `recv_document`, `safe_urls` | 3 | 10 | 0 | 4 |
| Unsupported text or size | One character outside ASCII in `pyproject.toml`: `atlas_template`, `sem_fixtures` | 2 | 31 | 5 | 0 |
| Unsupported section | `[options.entry_points]` in `safe_encode` | 1 | 14 | 0 | 0 |
| Unsupported section | `[pytest]` in `setup.cfg` of `atlas_send` | 1 | 5 | 6 | 0 |
| Unsupported DJANGO_SETTINGS_MODULE | `safe_user` | 1 | 1 | 6 | 0 |
| Unverified runner extension | `tests/conftest.py` in `atlas_inject` | 1 | 6 | 0 | 0 |
| Unsupported or repeated option | A section name with a slash, `[bumpversion:file:poyo/__init__.py]`, in `helper_poyo` | 1 | 2 | 0 | 0 |
| Unsupported python_files | `atlas_endpoint` | 1 | 1 | 0 | 0 |
| **Total** | | **39** | **177** | **74** | **20** |

In 12 of the 39 changes the reader finds nothing open. They hold 56 affected, 25 unaffected and six
uncertain tests. A clean configuration is therefore no reason to drop a test. A withdrawal still
needs an avoidance proof.

`Tests` counts affected, unaffected and uncertain picks. The evidence table above says what would
settle each entry of the last column.

| Change | Tests | Recorded stop | Open now |
| --- | --- | --- | --- |
| arg_config | 6 / 0 / 0 | Unverified pyproject settings | nothing |
| atlas_inject | 6 / 0 / 0 | Unverified runner extension at tests/conftest.py | nothing |
| helper_poyo | 2 / 0 / 0 | Unsupported or repeated option at line 9 | nothing |
| horizon_339 | 3 / 5 / 0 | Unverified pyproject settings | nothing |
| life_orders | 2 / 3 / 6 | Unsupported addopts at line 2 | nothing |
| life_timers | 1 / 0 / 0 | Unverified pyproject settings | nothing |
| meridian_046 | 4 / 14 / 0 | Unverified pyproject settings | nothing |
| pkg_normality | 5 / 0 / 0 | Unverified pyproject settings | nothing |
| recv_document | 1 / 0 / 0 | Unsupported testpaths at line 14 | nothing |
| recv_number | 1 / 0 / 0 | Unsupported addopts at line 41 | nothing |
| safe_register | 6 / 0 / 0 | Unverified pyproject settings | nothing |
| sem_parser | 19 / 3 / 0 | Unverified pyproject settings | nothing |
| arg_bencode | 0 / 1 / 6 | Unverified runner binding at setup.py:8 | `pytest-datafixtures`, `pytest-responsemock` |
| atlas_endpoint | 1 / 0 / 0 | Unsupported python_files at line 17 | `pytest-travis-fold`, `--doctest-modules`, `--doctest-glob`, `test-requirements.txt` |
| atlas_freezer | 4 / 0 / 0 | Unverified pyproject settings | `pytest11` entry point |
| atlas_join | 2 / 2 / 0 | Unverified pyproject settings | `flake8.extension` entry point |
| atlas_matrix | 3 / 0 / 0 | Unverified pyproject settings | compiled modules |
| atlas_send | 5 / 6 / 0 | Unsupported section [pytest] in setup.cfg | `[pytest]`, `pytest-cache`, `pytest-flakes`, `pytest-pep8`, replaced `test` command |
| atlas_template | 9 / 0 / 0 | Unsupported text or size in pyproject.toml | `pytest11` entry point, `pytest-deadfixtures` |
| horizon_037 | 4 / 1 / 0 | Unverified pyproject settings | `pytest-black`, `pytest-isort`, `pytest-mypy`, `--doctest-modules`, `--doctest-glob`, `--pylava`, `--mypy`, `--black`, `--isort`, `docs/requirements.txt` |
| horizon_048 | 7 / 1 / 1 | Unverified pyproject settings | `example/requirements.txt` |
| horizon_096 | 2 / 0 / 0 | Unverified pyproject settings | `flask.commands` entry point |
| horizon_137 | 2 / 0 / 0 | Unverified pyproject settings | `--doctest-modules` |
| horizon_174 | 13 / 2 / 1 | Unverified runner binding at setup.py:65 | `pytest-ranking`, `pytest11` entry point |
| horizon_189 | 2 / 0 / 0 | Unverified pyproject settings | `pytest11` entry point, `tests/pytest.ini` |
| horizon_297 | 2 / 0 / 0 | Unverified pyproject settings | `pytest11` entry point, `requirements.in`, `pytest-test-groups` |
| life_connector | 7 / 0 / 4 | Unsupported testpaths at line 2 | `requirements/base.txt`, `requirements/dev.txt` |
| life_device | 1 / 5 / 0 | Unverified pyproject settings | `pytest-freezer`, `pythonpath` |
| life_representation | 8 / 1 / 0 | Unverified pyproject settings | `--doctest-glob`, `--doctest-modules` |
| meridian_038 | 5 / 1 / 0 | Unverified pyproject settings | `DJANGO_SETTINGS_MODULE`, `pytest-django` |
| meridian_162 | 1 / 0 / 0 | Unsupported addopts at line 2 | `tests/` in `addopts`, `--pep8`, `--flake8`, `pytest-pycodestyle`, `pytest-pep8`, `pytest-flake8` |
| meridian_352 | 1 / 14 / 2 | Unverified pyproject settings | `pytest-pycodestyle`, `--pycodestyle` |
| prism_310 | 0 / 4 / 0 | Unverified runner binding at parcyl.py:543; Unverified runner binding at parcyl.py:544 | `requirements/dev.txt`, `requirements/test.txt` |
| safe_encode | 14 / 0 / 0 | Unsupported section [options.entry_points] in setup.cfg | `log_level`, `pytest11` entry point |
| safe_urls | 2 / 0 / 0 | Unsupported testpaths at line 2 | `global.setup-hooks`, `doc-requirements.txt`, `test-requirements.txt` |
| safe_user | 1 / 6 / 0 | Unsupported DJANGO_SETTINGS_MODULE at line 2 | `DJANGO_SETTINGS_MODULE`, `pytest-django`, computed project name |
| safe_wait | 1 / 0 / 0 | Unsupported addopts at line 2 | `--pspec`, `pspec_format`, `pytest-pspec` |
| sem_fixtures | 22 / 5 / 0 | Unsupported text or size in pyproject.toml | `pytest11` entry point, `pytest-github-actions-annotate-failures` |
| sem_task | 2 / 0 / 0 | Unverified pyproject settings | `testpaths` |

## The three protected panel projects

These projects hold the 29 protected extras and the two uncertain picks. All three stopped at
`Unverified pyproject settings` in both revisions, before any runner setting was read.

| Project | Unaffected | Uncertain | Affected | What triggered the stop in `pyproject.toml` | Reader |
| --- | ---: | ---: | ---: | --- | --- |
| 038 | 1 | 0 | 5 | `[build-system]` line 1, `[project]` line 5 | `unsupported` |
| 046 | 14 | 0 | 4 | `[build-system]` line 1, `[project]` lines 5, 34 and 39, package discovery line 42, runner section line 47 | `supported` |
| 352 | 14 | 2 | 1 | `[project]` lines 1 and 16, `[build-system]` line 24, setuptools lines 28 and 31, runner section line 38, coverage lines 45 and 49 | `unsupported` |

Accepting these tables would not have released a test. The earlier policy has further stops behind
the first one.

* **046.** Hidden stops: every option of `pytest.ini` in lines 2 to 7, `__import__` in
  `panen_tweet/cli.py` line 81, and `tests/conftest.py`. The reader takes `pytest.ini` as the active
  file, and the ignored section says the same. No configuration evidence is missing. What remains is
  a proof about code. `tests/conftest.py` has four plain fixtures, no hook and no automatic fixture,
  and it imports the package whose `__version__` also changes.
* **352.** Hidden stops: the section name `[pylint."MESSAGES CONTROL"]` in `setup.cfg` line 6,
  `__dict__` in `memori/helpers.py` line 325, and `importlib` in `memori/stage.py` and in the test
  module. One plugin is open: `pytest-pycodestyle` in the `dev` list of `pyproject.toml` line 17,
  with its option `--pycodestyle` in line 39. The smallest evidence is the pinned text of that
  plugin, showing that its collection hook and its items only read files. The project sets a lower
  bound and no exact version, so the text has to come with a version assumption.
* **038.** Hidden stop and open setting are the same: `DJANGO_SETTINGS_MODULE` in `pytest.ini` line
  2, with `pytest-django` in `pyproject.toml` line 43 and `tox.ini` line 11. The smallest evidence
  is the pinned text of pytest-django and of Django's startup. The captured half already holds. The
  settings module, its packages and the application package neither define nor import the edited
  `mosparo_django/fields.py`.

## Limits

* 25 of the 96 supported changes have a lock file in the tree that no capture holds, and four have a
  `.coveragerc`. A plugin that only a lock file names is not seen. The plugin assumption covers it.
* Some packages register a runner plugin under another name, `anyio` for example. The same
  assumption covers them.
* CI workflows, Makefiles and tox commands can start pytest with more options. They are not read as
  options. 56 of the 96 have a workflow.
* The statements about known plugins were compared with installed source for pytest-cov and
  pytest-xdist. For the other five they rest on documented behavior.
* A command class that the project imports from its own package is not opened.

## Checks

| Check | Result |
| --- | --- |
| Authored tests. Each fact has a normal, an ambiguous and a corrupted text, and is supplied, changed and removed. | 283 pass |
| Defects planted in the reader, one at a time | the tests find all 147 |
| Comparison with the installed pytest 9.2.0 and iniconfig 2.3.1, parsing only | the reader accepts nothing that they read differently |
| Damaged captured texts and random helper functions | 26,605 pairs end in a status, none in an exception |

The comparison covers 187 captured and 49,723 generated INI texts, the lines of 187 captured and
28,298 generated TOML texts, 276 combinations of files, 20,000 argument lists and 5,760 warning
filters. The reader is stricter in 767 INI texts and 79 argument lists. It starts no test and no
project. Only the first check is part of the repository:

```sh
.venv/bin/python -m pytest --no-cov -q -p no:cacheprovider tests/test_runner_settings.py
```

The counts in this document come from the authenticated loaders. Labels were joined after every
status existed. This prints the status counts, the evidence table and four panel projects:

```python
import warnings
from collections import Counter, defaultdict
from itertools import chain

from scripts import meridian_inputs, meridian_screen, prism_inputs, semantic_inputs
from scripts.runner_settings import compare, inventory

warnings.simplefilter("ignore", SyntaxWarning)
rows, reasons = {}, defaultdict(set)
sources = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
for item, note, extra in sources:
    if prism_inputs.unavailable(item, note):
        continue
    sides, capture = [None, None], extra.get("capture") or {}
    if capture.get("revisions"):
        for i, side in enumerate(("base", "head")):
            files = getattr(item[2], side).files
            root = {p: text for p, text in files.items() if "/" not in p and p.endswith(".py")}
            tree = capture["revisions"][side]["receipt"]["tree"]
            sides[i] = inventory(capture["review_data"][side] | root, tree)
    row = rows[item[0]] = compare(*sides)
    for fact in row.open:
        reasons[fact.note.split(": ")[0]].add(item[0])
print(dict(Counter(row.status for row in rows.values())))
for note, cases in sorted(reasons.items(), key=lambda x: (-len(x[1]), x[0])):
    alone = [c for c in cases if len({f.note.split(": ")[0] for f in rows[c].open}) == 1]
    print(len(cases), len(alone), note)
for cid in ("meridian_038", "meridian_046", "meridian_273", "meridian_352"):
    print(cid, rows[cid].status, sorted({str(f).partition(" ")[2] for f in rows[cid].open}))
```
