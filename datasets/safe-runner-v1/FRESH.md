# Prospective observation

**All 16 orders tie on every project.** The [first measurement](fresh-first.json)
has SHA-256 `19ecdf6a09ccec8f2a2e062f2801aa0cd762f979c8958266107de3e9af7e71b5`.
The [implementation and source seal](freeze.json) preceded prediction.
No change was selected or replaced using results. No model changes were
made after this measurement.

The [protocol](screen/PROTOCOL.md), [exclusions and attribution](screen/TRACE.md)
and [source judgments](screen/annotations.json) cover a configuration-enriched
sample. The six-project quota filled from the first 36 ordered projects.
All six use pytest.ini. No selected project exercised the particular
reporting, logging or directory configuration accepted in development.
Transfer of those supported options and the setup prefix is **untested**.
The observations do show the limits of the current eligibility model.

All 65 definitions are unchanged. The two pools therefore have the same
counts. Each budget applies separately to each change. There were no
entrants, removals, displacements or accuracy gains against any reference.

| Budget | TP | FP | FN | TN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 1 | 23 | 38 | 2/3 | 2/25 | 14.29% |
| 3 | 3 | 3 | 22 | 36 | 3/6 | 3/25 | 19.35% |
| 5 | 3 | 5 | 22 | 34 | 3/8 | 3/25 | 18.18% |
| 10 | 4 | 6 | 21 | 33 | 4/10 | 4/25 | 22.86% |
| All | 4 | 6 | 21 | 33 | 4/10 | 4/25 | 22.86% |

Every cutoff leaves one uncertain test unselected. No test is unclassified.
Draft classifications describe source reach under stated prerequisites.
They have no independent human adjudication and do not predict failures.

## Repository results and first missing facts

| Project | TP / FP / FN / TN | Reason for the tie |
| --- | --- | --- |
| [pytest-automock](screen/safe_encode.json) | 0 / 0 / 14 / 1 | The setup entry point and coverage options exceed the contract. Resolving plugin activation would still require proxy construction, lock order and the post-yield path. |
| [apiman](screen/safe_register.json) | 0 / 0 / 6 / 2 | Unverified pyproject settings and extra pytest flags. Importing the Flask example can construct an application and register the route before any test makes a request. |
| [pytest-image-diff](screen/safe_color.json) | 0 / 0 / 1 / 16 | The older driver guard stops before this runner expansion. Custom file patterns, doctest collection, a plugin fixture and an image round trip precede conversion. |
| [git-url-parse](screen/safe_urls.json) | 2 / 0 / 0 / 3 | Existing picks survive. The new path check declines testpaths and conftest delivery. |
| [django-rest-firebase-auth](screen/safe_user.json) | 1 / 6 / 0 / 6 | Django runner settings and custom collection patterns remain outside the contract. No bypass of storage, imports or patch effects was established. |
| [aioevents](screen/safe_wait.json) | 1 / 0 / 0 / 5 | The plugin option --pspec is unsupported. The signal case remains uncertain because scheduling is unverified. |

See [all exact picks and omissions](CHANGES.md). The largest two groups
account for 20 of the 21 misses. A future study should separate plugin
activation from ordinary configuration and model import-time construction
independently. Treat this panel as development only in that study.
