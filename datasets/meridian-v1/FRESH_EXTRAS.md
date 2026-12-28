# Meridian v1 prospective review of extra and uncertain picks

[First observation](fresh-first.json) · [All 49 IDs and their evidence](fresh-extras.json) · [Primary draft](screen/annotations.json) · [Frozen guard](../../scripts/meridian_cut.py) · [Development audit](EXTRAS.md)

**No prospective withdrawal.** All 24 projects missed at least one guard
entry condition. The 47 draft unaffected picks came from seven projects.
Two of those projects contributed 28 extras. Both selected uncertainties
were in one of them. The most common problem was a test sharing a module
with an edit that its own work appeared to bypass.

## Frozen observation

These are the combined selections after removing directly edited tests.
The shipped, Prism combined, Meridian cuts and Meridian combined orders
and categories agree in every case. The first source draft is the scoring
reference. Human review is pending. The study ran no upstream code.

| Uncapped evidence | Draft affected | Draft unaffected | Uncertain | Projects with extras |
| --- | ---: | ---: | ---: | ---: |
| Resolved calls | 8 | 7 | 0 | 2 |
| Conservative path to a production module | 16 | 17 | 0 | 4 |
| Conservative path to the test's own module | 4 | 23 | 2 | 3 |
| All picks | 28 | 47 | 2 | 7 |

The two conservative subgroups use the endpoint of the recorded witness.
One path can coexist with other dependencies. Projects overlap between
rows. The 77 picks include two unknowns that occupy review slots and stay
outside classified precision, **28/75 (37.33%)**.

| Slots per project | General affected / extra / uncertain | Enriched affected / extra / uncertain | Pooled affected / extra / uncertain |
| --- | ---: | ---: | ---: |
| 1 | 9 / 0 / 0 | 3 / 3 / 0 | 12 / 3 / 0 |
| 3 | 16 / 2 / 0 | 5 / 9 / 0 | 21 / 11 / 0 |
| 5 | 19 / 6 / 0 | 5 / 15 / 0 | 24 / 21 / 0 |
| 10 | 19 / 14 / 0 | 6 / 21 / 2 | 25 / 35 / 2 |
| All | 21 / 20 / 0 | 7 / 27 / 2 | 28 / 47 / 2 |

## Post-observation diagnosis

The following checks reconstruct eligibility and inspect the captured
sources after observation. They supply no new predictions, corrections
or measured gains.

1. The [outer review](../../scripts/meridian_engine.py) protects earlier
   decisions. In 038, 046 and 352 the predecessor recorded a configuration
   retain for unverified pyproject settings on both sides. That protects
   29 extras and two uncertainties. These rows have no Meridian stop text.
2. Across the panel, 35 unchanged picks in 11 projects enter the outer
   removable set. Among them, 18 are extras in four projects. All 18 have
   the generic diagnostic `No closed two-sided guard and runner proof`.
   This message also covers early returns.
3. The guard needs two or three Python files in each revision and two
   or four changed symbols. Seventeen projects fail both counts, six fail
   only file count and one fails only symbol count. That last case, 300,
   has three files, three changes and no picks. **No project reaches
   individual guard proposals.**
4. Even within the outer set, the rule requires resolved calls. Only 15
   picks across seven projects have that evidence. Seven are extras in
   two projects. For each of those seven the recorded graph also has
   edges outside the guard's permitted set in both revisions. This is
   a separate source and graph check, never a recorded rejection reason.

| Project | Extra / uncertain | Python files per side | Changed symbols | Resolved extras | First affected rank among unchanged |
| --- | ---: | ---: | ---: | ---: | ---: |
| [038 · django-integration](screen/meridian_038.json) | 1 / 0 | 13 | 6 | 0 | 1 |
| [046 · panen-tweet](screen/meridian_046.json) | 14 / 0 | 9 | 5 | 0 | 1 |
| [159 · funapi](screen/meridian_159.json) | 5 / 0 | 6 | 2 | 4 | 1 |
| [246 · strf_hint](screen/meridian_246.json) | 4 / 0 | 5 | 6 | 0 | 3 |
| [273 · Mockend](screen/meridian_273.json) | 8 / 0 | 6 | 18 | 3 | 8 |
| [276 · cutest](screen/meridian_276.json) | 1 / 0 | 11 | 3 | 0 | 1 |
| [352 · memori](screen/meridian_352.json) | 14 / 2 | 8 | 6 | 0 | 11 |

### Where a resolved call stops short

**159.** Four tests enter `generate_api` and then `_process_config`.
The edit changes argument passing at `src/funapi/generate/core.py` 65–72.
The callers at `tests/test_smoke.py` 225 and 233 supply neither source or
both sources, reaching the raises at 48 and 46 respectively. The other two
depend on codec rejection at 50–53 or an active loader patch at test lines
248–255. These require separate assumptions. Local imports and calls to
`GenerateApiError` add graph edges. The immediate `if not config_path`
chooses a loader and has an else arm. It cannot establish numeric rejection.
Two affected callers reach the same edited function. A fifth extra checks
the package export for callability at 42–46 through an import path.

**273.** Three direct `validate_path` calls move from 231, 248 and 261
to 275, 292 and 305. Their dictionaries cover every component or allow
the interactive return at `mockend/__init__.py` 32. The missing-key
return changes at 34 inside a loop. A version-module import adds another
dependency. Five more extras end at the changed test module. Their request
paths exist and the handler exits or skips interactive pagination at
65–100. The affected `test_invalid_path` at unchanged rank eight relies
on isolated configuration. A proof must account for that mutable state,
the changed handler, the added import and changes to test classes.

Both projects suggest examining how inputs bypass an edited operation.
Only one supplies the two-source check and only one the segment loop.
Neither illustrates a successful prospective use of the frozen rule.

### Where a module path covers several behaviors

* **038.** A form without tokens reaches the rejection at
  `mosparo_django/fields.py` 88–94 before the call at 96. Proving the
  effective form data and client setup is necessary. Five affected tests
  share this production-module endpoint. A new sibling also requests a
  mock fixture.
* **046.** The package changes its version at line 29 and re-exports the
  scraper at 33. All 18 tests point to that package. Four affected callers
  can reach the changed driver setup. Three extras patch setup itself
  (`test_basic.py` 120 and `test_new_features.py` 41 and 88). Four use a
  supplied mock driver, three exercise initial state and four use separate
  helpers. Patching the downstream driver constructor still allows setup
  to run. A check must distinguish the receiver and exact patch lifetime
  and cover metadata, fixture and packaging effects.
* **246.** The changed parametrization at `tests/test_recognizer.py`
  181–182 shares a module with four helper tests. Calling a splitter or
  span finder does not invoke its caller. The affected test at 166–171
  enters the changed loop. Both the production import and the sibling's
  collection effects remain open.
* **276.** `test/test_smoke.py` 28–32 passes a decorated function's
  initially empty calls list to the runner. In isolation the loop at
  `src/cutest/__init__.py` 366–378 has no suite to run. Two affected
  siblings initialize a model or suite first. A shared process may carry
  registration state across tests.
* **352.** An eager import and a sibling stage test change in the test
  module. Fourteen extras exercise paths, files, wrapper metadata or key
  remapping. The affected pipeline at rank 11 reaches stage execution.
  Both the new result reset and a changed hash comparison need coverage.

The [second draft](screen/second.json) agrees on all 47 extras. In 352 it
calls the nested decorated function at head 518–520 unaffected and
`test_hashable` affected. [Adjudication](screen/adjudication.json)
keeps the former unaffected and the latter uncertain. The nested ID lacks
an independent entry in the primary draft. Dynamic module loads and hash
assertions precede the stage calls at 511 and 513. Both remain uncertain
at unchanged ranks nine and ten for primary scoring.

### Implications for further study

Across all seven projects, **43 extras and both uncertainties share their
recorded endpoint with 16 distinct affected picks**. All 23 test-module
extras also have a production-module route in both graphs. Discarding the
test-module witness alone leaves those routes open. Discarding every pick
with that endpoint would lose affected controls. An independent study
could test collection isolation together with production reach, preserving
competing observations and runner uncertainty. The 28 extras in 046 and
352 represent two projects with different causes. Neither concentration
nor post-observation bypass hypotheses establish a replicated precision
gain.

## Inspect the audit

In [fresh-extras.json](fresh-extras.json), `panel` gives the case conditions,
outer sets and unchanged picks for all 24 projects. `cases` contains the
seven detailed audits keyed by case and stable test ID. Each record joins
its original witness, whole and unchanged ranks, draft judgments, recorded
diagnostic, first blocker, route and affected controls at the same endpoint.
The route and shared review list supporting ranges as path, base, head.
Ranges are inclusive. Null marks a one-sided addition.

The per-revision forward walk in `alternatives` includes the winning path.
Look up edge IDs in the case's `edges` table for caller, kind, dependency,
base sites and head sites. Graph reach records a possible dependency.
It cannot establish that a changed operation runs. The following read-only
check verifies the inventory against the first observation from the repo root.

```sh
python3 - <<'PY'
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

root = Path("datasets/meridian-v1")
audit = json.loads((root / "fresh-extras.json").read_bytes())
raw = (root / "fresh-first.json").read_bytes()
assert sha256(raw).hexdigest() == audit["original_sha256"]
cases = json.loads(raw)["cases"]
assert cases.keys() == audit["panel"].keys() and len(cases) == 24
counts = Counter()
for key, case in cases.items():
    picked = [s for s in case["orders"]["combined"] if s not in case["direct"]]
    rows = audit["cases"].get(key, {}).get("records", {})
    assert set(rows) == {s for s in picked if case["labels"][s] != "affected"}
    old = case["reference"]["reference"]["reference"]["reference"]
    for rank, sid in enumerate(picked, 1):
        w = old["witnesses"][sid]
        kind = w["kind"]
        if kind == "conservative":
            same = w["evidence_path"][-1].split("::")[0] == sid.split("::")[0]
            kind = "test module" if same else "production module"
        counts[case["labels"][sid] + " / " + kind] += 1
        if sid in rows:
            row = rows[sid]
            assert row["witness"] == w and row["rank"]["unchanged"] == rank
            assert row["label"] == case["labels"][sid] and row["category"] == kind
            assert row["recorded_diagnostic"] == case["unsupported"].get(sid)
assert counts == audit["counts"]
print(dict(counts))
PY
```
