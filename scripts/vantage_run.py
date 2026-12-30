"""Freeze, predict, replay and compare one sealed prospective panel.

`freeze` pins the source pack, all drafts, the settings and all code. `predict` reserves the first
observation and journals each case. `replay` repeats every case in another process state and
compares the bytes. `compare` is the only step that joins labels to orders. `why` explains one test
from the journal and the pinned sources. The PHASE of the sealed panel is datasets/vantage-v1/first.

export PYTHONHASHSEED=11
python -m scripts.vantage_run freeze PHASE [--pack FOLDER]
    ... predict PHASE [--reason TEXT]
    ... replay PHASE OUTPUT --mode MODE
    ... compare PHASE OUTPUT --replays FOLDER
    ... why PHASE CASE TEST_ID
"""

import argparse
import ast
import json
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
from pathlib import Path
from typing import Any, NamedTuple

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_horizon, runner_settings, semantic_inputs
from scripts import operation_contract as contract
from scripts import phase_manifest as phase
from scripts import policy_study as policy
from scripts import review_metrics as m
from scripts import vantage_arms as arms

Record = dict[str, Any]
Mode = tuple[str, bool, bool]

VERSION = "vantage-run-v1"
ROOT = arms.ROOT
SIDES = arms.SIDES
PANEL = "vantage-v1"
AUTHORED = "authored"
NEW = tuple(arm for arm in policy.POLICIES if arm != "parent")
MAIN = ("shipped", "meridian", arms.OWNER, arms.CONSTRUCTOR, arms.LOGGING, arms.PARENT)
PLAIN = (arms.PARENT, "additions", "cuts", "combined")
ADAPTER = "reports/vantage-v1/adapter/adapter.json"
PHASE = "datasets/vantage-v1/first"
DEVELOPMENT = "reports/policy_study.json"
SEALED = "datasets/path-closure-v1/receipt.json"
DOCUMENTS = (
    "datasets/meridian-v1/RELEASE.md",
    "datasets/operation-reach-v1/CONTRACT.md",
    "datasets/path-closure-v1/POLICIES.md",
)
# The method and its checkers. A module that nothing imports yet is pinned as well.
METHOD = ("operation_*.py", "reach_check*.py", "avoid_check*.py")
MODES: dict[str, Mode] = {
    f"{seed}-{'reverse' if reverse else 'forward'}-{'cold' if cold else 'prepared'}": (
        seed,
        reverse,
        cold,
    )
    for seed, reverse, cold in evaluate_horizon.MODES
}
FIRST = "11-forward-prepared"
DRAFTS = ("first", "second", "adjudicated")
SIZE = dict(projects=24, strata=2, each=12)
# A crash is a defect of the method. It must not look like a test without a proof.
CRASHES = ("internal ", "undecided: the checker stopped with ")
# One authored change. The freeze sends it through a worker to learn which files a worker reads.
EXAMPLE = dict(
    base={
        "pier.py": "def toll(boats):\n    return boats * 2\n",
        "test_pier.py": "from pier import toll\n\n\ndef test_toll():\n    assert toll(0) == 0\n",
    },
    head={
        "pier.py": "def toll(boats):\n    return boats * 3\n",
        "test_pier.py": "from pier import toll\n\n\ndef test_toll():\n    assert toll(0) == 0\n",
    },
)
SCORING = dict(
    pools=m.POOLS,
    cuts=m.CUTS,
    primary=dict(against=arms.PARENT, pool="unchanged", cut="all", draft="first"),
    drafts=DRAFTS,
    draws=dict(primary=policy.Effort().primary, exploratory=policy.Effort().wide),
    panel=SIZE,
    modes=list(MODES),
    missing_arm="The change is left out for every arm, and then no condition can pass.",
)


# Packs


class Pack(NamedTuple):
    """The files of one panel. No label passes through here."""

    name: str
    captures: dict[str, str]
    reviews: list[str]
    inputs: list[str]
    overlap: Record


def authored(folder: str, root: Path = ROOT) -> Pack:
    """A rehearsal: `cases/*.json` in the shape of a capture, and `reviews.json` with the labels."""
    files = sorted((root / folder / "cases").iterdir())
    captures = {p.stem: p.relative_to(root).as_posix() for p in files}
    return Pack(AUTHORED, captures, [f"{folder}/reviews.json"], [], {})


def vantage() -> Pack:
    """The sealed panel after its own checks. They read the drafts, but only their digests leave."""
    from scripts import horizon_capture, horizon_screen
    from scripts import vantage_screen as screen

    screen.verify()
    folder = screen.DATA.relative_to(ROOT).as_posix()
    cases, files = screen.blind_cases(), [*screen.sealed_files(), "freeze.json"]
    captures = {cid: f"{folder}/{cid}.json" for cid in sorted(cases)}
    plain = (*screen.PLAN, "blind.json", "layout.json", "freeze.json")
    source = {f"{folder}/{name}" for name in plain}
    everything = {f"{folder}/{name}" for name in files}

    def stable(keys: Iterable[str]) -> list[str]:
        """The pack compares commits by itself. They would add thousands of keys here."""
        return sorted(key for key in keys if not key.startswith("tip:"))

    def operation(key: tuple[str, ...]) -> str:
        return phase.sha(phase.encode(key))

    pins, projects, operations = screen.sampling.projects(), {}, {}
    for cid, name in captures.items():
        saved = json.loads(phase.content(ROOT, name))
        projects[cid] = stable(horizon_capture.pin_keys(pins[int(cid.rpartition("_")[2]) - 1]))
        operations[cid] = [operation(horizon_screen.operation_key(saved, cases[cid]["operation"]))]
    seen = screen.sampling.published_keys() | screen.sampling.inherited_matches()
    overlap = dict(
        project=dict(current=projects, earlier=stable(seen)),
        operation=dict(current=operations, earlier=[*map(operation, screen.earlier_operations())]),
    )
    reviews = sorted(everything - source - set(captures.values()))
    return Pack(PANEL, captures, reviews, sorted(source), overlap)


def reviews(settings: Record, root: Path) -> dict[str, Record]:
    """Project, stratum and all drafts of every case. The freeze only checks that they fit."""
    if settings["pack"] == AUTHORED:
        found: dict[str, Record] = json.loads(phase.content(root, settings["reviews"][0]))
        return found
    from scripts import vantage_screen as screen

    notes, drafts = screen.checked()[1], screen.label_sets()
    return {
        cid: dict(
            family=json.loads(phase.content(root, name))["repository"],
            stratum=notes[cid]["population"],
            labels={draft: drafts[draft][cid] for draft in DRAFTS},
        )
        for cid, name in settings["captures"].items()
    }


def discovered(root: Path, name: str) -> set[str]:
    """The tests of one capture as every method will see them."""
    files = phase.captured(root, name)
    pair = AnalysisRequest.model_validate({side: dict(files=files[side]) for side in SIDES})
    return set(arms.edited(pair, semantic_inputs.settings()[0]["policy"]))


def joined(known: Mapping[str, Record], tests: Mapping[str, Iterable[str]]) -> None:
    """Refuse reviews that a comparison could not join with the tests of the methods."""
    require(known.keys() == tests.keys(), "The reviews cover other cases")
    blank = {cid: dict(direct=[], orders={"none": []}, protected=[]) for cid in tests}
    for draft in DRAFTS:
        for cid, case in table(blank, known, {"none": "none"}, draft)["cases"].items():
            same = case["labels"].keys() == set(tests[cid])
            require(same, f"{cid}: the {draft} draft has other tests")


# Freeze


def rules() -> tuple[arms.Decide, arms.Check]:
    """The operation method and its two blind checkers. It refuses to run without both of them."""
    from scripts import operation_arms

    return operation_arms.decide, partial(operation_arms.confirm, checks=operation_arms.checkers())


def example() -> Record:
    """One authored change with a complete receipt. It shows which files the methods read."""
    from scripts import check_prism

    pair = AnalysisRequest.model_validate({side: dict(files=EXAMPLE[side]) for side in SIDES})
    receipt = check_prism.authored_runner(pair)
    capture = dict(revisions=receipt["revisions"], review_data=receipt["extra"], license="MIT")
    return EXAMPLE | dict(capture=capture)


def development(root: Path) -> Record | None:
    """The benefit of each new arm in the full policy study of the sealed development facts.

    Both files have to be newer than the code behind them. A time only guards against a forgotten
    run. `scripts.evaluate_path_closure --verify` compares the content.
    """
    if not (root / DEVELOPMENT).exists() or not (root / SEALED).exists():
        return None
    texts = {name: phase.content(root, name) for name in (DEVELOPMENT, SEALED)}
    study, facts = json.loads(texts[DEVELOPMENT]), json.loads(texts[SEALED])["facts"]
    require(
        study["smoke"] is False and study["facts"] == facts,
        f"{DEVELOPMENT} is a short run or rests on other facts than {SEALED}. Build it again",
    )
    for name, module in ((SEALED, "scripts.operation_arms"), (DEVELOPMENT, "scripts.policy_study")):
        made = (root / name).stat().st_mtime_ns
        code = phase.closure(root, [module])[0]
        late = sorted(path for path in code if (root / path).stat().st_mtime_ns > made)
        require(not late, f"{name} is older than {', '.join(late[:3])}")
    benefit = {arm: row["benefit"] for arm, row in study["conditions"].items()}
    return dict(files={name: phase.sha(raw) for name, raw in texts.items()}, benefit=benefit)


def single(folder: Path, name: str, root: Path) -> None:
    """The sealed panel has one folder. In a second one, the first attempt would be new again."""
    fits = name != PANEL or folder.resolve() == (root / PHASE).resolve()
    require(fits, f"The sealed panel has one phase folder, {PHASE}")


def freeze(folder: Path, pack: Pack, root: Path = ROOT) -> Record:
    """Pin everything that a prediction or a score rests on, before the first prediction.

    The harness is pinned too. What a later step would refuse has to be refused here. Reports are
    not part of the repository, so the manifest keeps what it needs of them and their digests.
    """
    single(folder, pack.name, root)
    proof = arms.proved(root / ADAPTER) if (root / ADAPTER).exists() else None
    require(proof or pack.name == AUTHORED, "Rebuild the historical orders before the freeze")
    study = development(root)
    require(study or pack.name == AUTHORED, f"Build {SEALED} and {DEVELOPMENT} before the freeze")
    known = reviews(pack._asdict() | dict(pack=pack.name), root)
    joined(known, {cid: discovered(root, name) for cid, name in pack.captures.items()})
    crew = Crew(FIRST, 1)
    trial = next(crew.map([example()]))
    require(not trial["unavailable"], f"The authored example failed: {trial['unavailable']}")
    method = {p for name in METHOD for p in (root / "scripts").glob(name)}
    inputs = {*pack.captures.values(), *pack.inputs, *DOCUMENTS, *crew.used}
    inputs |= {p.relative_to(root).as_posix() for p in method}
    if proof:
        inputs |= proof["data"].keys()
        proof = {k: proof[k] for k in ("matched", "refused", "records")}
        proof |= dict(sha256=phase.sha(phase.content(root, ADAPTER)))
    if study:
        inputs.add(SEALED)
    digest = phase.freeze(
        folder,
        dict(
            phase=pack.name,
            grammar=contract.VERSION,
            order=list(pack.captures),
            entries=["scripts.vantage_run"],
            inputs=sorted(inputs),
            sources={cid: phase.captured(root, name) for cid, name in pack.captures.items()},
            overlap=pack.overlap,
            reviews=pack.reviews,
            settings=dict(
                version=VERSION,
                pack=pack.name,
                captures=pack.captures,
                reviews=pack.reviews,
                adapter=proof,
                development=study,
                references=arms.REFERENCES,
                arms={
                    arm: rule._asdict() | dict(off=sorted(rule.off))
                    for arm, rule in policy.POLICIES.items()
                },
                analyzer=semantic_inputs.settings()[0],
                runner=runner_settings.ASSUMPTIONS,
                evidence=contract.ASSUMPTIONS,
                obligations=contract.OBLIGATIONS,
                mode=FIRST,
            ),
            resources=contract.LIMITS,
            scoring=SCORING,
        ),
        root,
    )
    return dict(
        state="frozen",
        manifest=digest,
        cases=len(pack.captures),
        adapter=told(proof),
        development=study["files"] if study else "Missing. That condition stays unavailable.",
    )


def told(proof: Mapping[str, Any] | None) -> str:
    """What the freeze knows about the generalized methods."""
    if not proof:
        return "Not compared with the historical orders. This blocks promotion."
    return (
        f"{proof['matched']} historical changes keep every order, id and rank in "
        f"{len(arms.REFERENCES)} arms. Refused as before: {', '.join(proof['refused'])}."
    )


# Predictions


def serve(reverse: bool, cold: bool) -> None:
    decide, check = rules()

    def answer(change: Record) -> Record:
        """An exhausted clock says nothing about the change, so it may not be recorded."""
        row = arms.apply(change, decide, check, reverse, cold)
        late = [why for why in row["unavailable"].values() if why.startswith("Slow: ")]
        require(not late, f"The machine is too slow for this attempt. {late[:1]}")
        return row

    arms.serve(answer)


class Crew:
    """Worker processes in one of the eight process states. A cold one answers a single case."""

    def __init__(self, mode: str, workers: int) -> None:
        self.seed, reverse, self.cold = MODES[mode]
        flags = ["--reverse"] * reverse + ["--cold"] * self.cold
        self.command = ("scripts.vantage_run", "serve", *flags)
        self.workers = workers
        self.used: set[str] = set()

    def once(self, change: Record) -> tuple[Record, set[str]]:
        with arms.Workers(1, *self.command, seed=self.seed) as pool:
            return pool.ask(change), pool.used

    def map(self, changes: Sequence[Record]) -> Iterator[Record]:
        if self.cold:
            with ThreadPoolExecutor(self.workers) as threads:
                for payload, used in threads.map(self.once, changes):
                    self.used |= used
                    yield payload
        else:
            with arms.Workers(self.workers, *self.command, seed=self.seed) as pool:
                self.used = pool.used
                yield from pool.map(changes)


def observe(manifest: Record, crew: Crew, root: Path) -> Iterator[tuple[str, Record, Record]]:
    """Every case in the frozen order with its inputs and its answer. Opens no review."""
    names = manifest["settings"]["captures"]
    changes = [
        arms.source(json.loads(phase.content(root, names[cid]))) for cid in manifest["order"]
    ]
    # Python looks here for the name of a source that does not parse. That is not a stray read.
    named = {path for change in changes for side in SIDES for path in change[side]}
    known = manifest["modules"].keys() | manifest["inputs"]["files"].keys()
    known |= named - manifest["reviews"]["files"].keys()
    answers = crew.map(changes)
    for cid, change, payload in zip(manifest["order"], changes, answers, strict=True):
        stray = sorted(crew.used - known)
        require(not stray, f"{cid}: read {stray[:3]}, which are labels or not frozen")
        yield cid, change, payload


def predict(folder: Path, reason: str | None = None, workers: int = 2, root: Path = ROOT) -> Record:
    """Record the first observation. An interrupted attempt stays, and its successor says why."""
    single(folder, phase.load(folder)[0]["settings"]["pack"], root)
    attempt = phase.reserve(folder, reason, root)
    crew = Crew(attempt.manifest["settings"]["mode"], workers)
    for cid, change, payload in observe(attempt.manifest, crew, root):
        phase.record(attempt, cid, payload, {side: change[side] for side in SIDES})
        print(f"{cid}: recorded", flush=True)
    return phase.status(folder, root)


def observation(order: Iterable[str], cases: Mapping[str, Any]) -> bytes:
    """The predictions alone, one line per case. The journal around them holds times."""
    return b"".join(phase.encode([cid, cases[cid]]) for cid in order)


def vacant(folder: Path, output: Path, *names: str) -> list[Path]:
    """New files outside the sealed phase. Refuse before any work is spent on them."""
    require(not output.is_symlink(), "Linked output folder")
    require(not output.resolve().is_relative_to(folder.resolve()), "The phase folder is sealed")
    paths = [output / name for name in names]
    for path in paths:
        require(not path.exists() and not path.is_symlink(), f"{path.name} exists already")
    output.mkdir(parents=True, exist_ok=True)
    return paths


def replay(folder: Path, output: Path, mode: str, workers: int = 2, root: Path = ROOT) -> Record:
    """Predict every case again from the frozen files and compare the bytes."""
    seen, manifest = phase.verify(folder, root), phase.load(folder)[0]
    (target,) = vacant(folder, output, f"{mode}.jsonl")
    again = {cid: row for cid, _, row in observe(manifest, Crew(mode, workers), root)}
    raw = observation(manifest["order"], again)
    phase.create(target, raw)
    first = observation(manifest["order"], seen["cases"])
    found = arms.difference(seen["cases"], json.loads(phase.encode(again)))
    return dict(mode=mode, same=raw == first, first=phase.sha(first), again=phase.sha(raw)) | (
        dict(problem=found or "Another spelling") if raw != first else {}
    )


# Scores


def table(
    cases: Mapping[str, Record], known: Mapping[str, Record], names: Mapping[str, str], draft: str
) -> m.Table:
    """Join finished orders with one draft. `names` maps each shown name to its frozen arm."""
    rows = {
        cid: dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels=known[cid]["labels"][draft],
            direct=row["direct"],
            orders={shown: row["orders"][arm] for shown, arm in names.items()},
            protected=row["protected"],
        )
        for cid, row in cases.items()
    }
    return m.validate(dict(version=1, arms=list(names), cases=rows))


def picks(row: Record, arm: str) -> dict[str, str]:
    """Evidence by test, in the order of one arm."""
    return {sid: row["evidence"][arm][sid] for sid in row["orders"][arm]}


def evidence(cases: Mapping[str, Record]) -> tuple[Record, Record]:
    """What the policy arms read about each case, as it was when they were built."""
    steps = {cid: row["trail"][arms.OPERATION] for cid, row in cases.items()}
    return {c: s["source"] for c, s in steps.items()}, {c: s["facts"] for c, s in steps.items()}


def groups(whole: m.Table) -> dict[str, m.Table]:
    """The pooled panel and each stratum by its own name."""
    strata = sorted({case["stratum"] for case in whole["cases"].values()})
    return {"pooled": whole} | {name: m.subset(whole, {name}) for name in strata}


def macro(whole: m.Table, arm: str, pool: str, cut: m.Cut) -> Record:
    """Mean rate per project over the projects that define it."""
    rows = [m.counts(case, arm, pool, cut) for case in whole["cases"].values()]
    rated = [m.rates(row["tp"], row["fp"], row["fn"]) for row in rows]
    found = {rate: [v for r in rated if (v := r[rate]["value"]) is not None] for rate in m.RATES}
    return {
        rate: dict(value=m.mean(values), defined=len(values), undefined=len(rows) - len(values))
        for rate, values in found.items()
    }


def scores(whole: m.Table) -> Record:
    """Counts, macro rates, order metrics and empty queues of every arm in each group."""
    found: Record = {}
    for name, part in groups(whole).items():
        found[name] = m.population(part, None, None, 0, 0)
        for arm, row in found[name]["arms"].items():
            row["macro"] = {
                pool: {cut: macro(part, arm, pool, cut) for cut in m.CUTS} for pool in m.POOLS
            }
            row["empty"] = {
                pool: [cid for cid, case in part["cases"].items() if not m.queue(case, arm, pool)]
                for pool in m.POOLS
            }
    return found


def projects(whole: m.Table) -> Record:
    """Counts of every arm for each project, so that no average can hide one."""
    return {
        cid: dict(family=case["family"], stratum=case["stratum"])
        | {
            arm: {pool: {cut: m.counts(case, arm, pool, cut) for cut in m.CUTS} for pool in m.POOLS}
            for arm in whole["arms"]
        }
        for cid, case in whole["cases"].items()
    }


def reached(effect: m.Table, arm: str) -> Record:
    """Projects whose first affected pick in any slot comes from this arm, or is lost by it."""
    found: Record = {}
    for pool in m.POOLS:
        rows = policy.first_ranks(effect, pool)
        family = {cid: effect["cases"][cid]["family"] for cid in rows}
        found[pool] = dict(
            newly=sorted(
                family[c] for c, r in rows.items() if r["parent"] is None and r[arm] is not None
            ),
            lost=sorted(
                family[c] for c, r in rows.items() if r["parent"] is not None and r[arm] is None
            ),
        )
    return found


def drawn(part: m.Table, arm: str, effort: policy.Effort) -> Record:
    """Differences to milestone 94: paired draws, one project left out and project shares."""
    return policy.sensitivity(part, arm) | policy.resample((part, arm, effort))


def redrafted(cases: Mapping[str, Record], known: Mapping[str, Record], names: Record) -> Record:
    """The same orders under every draft. Only the first one feeds a primary score."""
    found: Record = {}
    for draft in DRAFTS:
        whole = table(cases, known, names, draft)
        found[draft] = {
            arm: {
                pool: {
                    cut: m.totals(whole, arm, pool, cut)
                    | dict(
                        difference=m.gaps(
                            m.add(m.vectors(whole, "parent", arm, pool, cut).values())
                        )
                    )
                    for cut in m.CUTS
                }
                for pool in m.POOLS
            }
            for arm in names
        }
    return found


# Release conditions


def gate(holds: bool | None, why: str, found: Any = ()) -> Record:
    status = {True: "pass", False: "fail", None: "unavailable"}[holds]
    return dict(status=status, why=why, found=found)


def strict(whole: m.Table, arm: str, references: Iterable[str]) -> list[list[Any]]:
    """Points where the arm has more affected picks than every reference has at that point."""
    found = []
    for (cid, case), (pool, cut) in product(whole["cases"].items(), policy.POINTS):
        most = max(m.counts(case, name, pool, cut)["tp"] for name in references)
        if (now := m.counts(case, arm, pool, cut)["tp"]) > most:
            found.append([cid, pool, cut, most, now])
    return found


def repeats(replays: Path | None, first: bytes) -> Record:
    """Compare the saved bytes of all eight process states with the first observation."""
    found = dict.fromkeys(MODES, "missing")
    for mode in MODES if replays else ():
        path = Path(replays or "", f"{mode}.jsonl")
        if path.is_file() and not path.is_symlink():
            found[mode] = "same" if path.read_bytes() == first else "differs"
    seen = set(found.values())
    holds = False if "differs" in seen else None if "missing" in seen else True
    return gate(holds, "The predictions are equal in eight independent process states.", found)


def verdicts(
    seen: Record, settings: Record, known: Record, whole: m.Table, effect: m.Table
) -> Record:
    """Every inherited release condition for each new arm. A failed or missing one blocks it."""
    cases, references = seen["cases"], settings["references"]
    sources, facts = evidence(cases)
    steps = {cid: row["trail"][arms.OPERATION] for cid, row in cases.items()}
    frames: dict[str, policy.Frame] = {
        cid: dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels=known[cid]["labels"]["first"],
            references={arm: picks(row, arm) for arm in references},
            excluded=steps[cid]["withdrawn"],
        )
        for cid, row in cases.items()
    }
    found = policy.conditions(sources, frames, facts, effect)
    size: Record = Counter(case["stratum"] for case in whole["cases"].values())
    families = {case["family"] for case in whole["cases"].values()}
    need = SIZE
    problems = [[c, "audit", row["audit"]] for c, row in cases.items() if row["audit"] != "passed"]
    problems += [
        [cid, *row]
        for cid, step in steps.items()
        for row in step["refused"]
        if not row[2].startswith("undecided") or row[2].startswith(CRASHES)
    ]
    problems += [
        [cid, "producer", sid, why]
        for cid, step in steps.items()
        for sid, row in step["outcomes"].items()
        for _, why in row.get("open", ())
        if why.startswith(CRASHES)
    ]
    adapter, study = settings["adapter"], settings["development"]
    for arm, row in found.items():
        points = strict(whole, arm, references)
        won = policy.gains(effect, arm)
        row |= {
            "baseline": gate(
                bool(adapter) or None,
                "The generalized adapter keeps every historical order on its original scope.",
                adapter or {},
            ),
            "new panel": gate(
                settings["pack"] == PANEL
                and len(families) >= need["projects"]
                and len(size) == need["strata"]
                and min(size.values()) >= need["each"],
                "At least 24 new projects, 12 in each stratum.",
                dict(size),
            ),
            "strict gain": gate(
                bool(points),
                "More affected picks than every reference at one common change, pool and K.",
                points,
            ),
            "replication": gate(
                max(map(len, won.values())) > 1,
                "The same kind of uncapped gain on two unrelated projects of this panel.",
                won,
            ),
            "checked proofs": gate(
                not problems,
                "Second implementations confirm the evidence behind every arm.",
                problems,
            ),
            "first observation": gate(
                seen["first"], "The first attempt finished without interruption.", seen["reasons"]
            ),
            "development": (study["benefit"].get(arm) if study else None)
            or gate(None, "No development study was frozen with this phase."),
        }
    return found


def compare(
    folder: Path,
    output: Path,
    replays: Path | None = None,
    root: Path = ROOT,
    effort: policy.Effort | None = None,
) -> Record:
    """Open the labels, score the sealed observation and write both result files once."""
    seen, manifest = phase.verify(folder, root), phase.load(folder)[0]
    data, text = vacant(folder, output, "comparison.json", "comparison.md")
    settings, known = manifest["settings"], reviews(manifest["settings"], root)
    joined(known, {cid: row["tests"] for cid, row in seen["cases"].items()})
    cases = {cid: row for cid, row in seen["cases"].items() if not row["unavailable"]}
    require(bool(cases), "No change has every arm")
    left = {
        cid: dict(arms=row["unavailable"], labels=Counter(known[cid]["labels"]["first"].values()))
        for cid, row in seen["cases"].items()
        if cid not in cases
    }
    names = {"parent": arms.PARENT} | {arm: arm for arm in NEW}
    whole = table(cases, known, {arm: arm for arm in (*settings["references"], *NEW)}, "first")
    effect = table(cases, known, names, "first")
    sources, facts = evidence(cases)
    found = verdicts(seen | dict(cases=cases), settings, known, whole, effect)
    again = repeats(replays, observation(manifest["order"], seen["cases"]))
    for row in found.values():
        row["determinism"] = again
        if left:
            # Nothing is known about these changes, so their absence must not let a condition pass.
            passed = [name for name, entry in row.items() if entry["status"] == "pass"]
            row.update({name: row[name] | dict(status="unavailable") for name in passed})
    result = dict(
        version=VERSION,
        pack=settings["pack"],
        manifest=seen["manifest"],
        head=seen["head"],
        attempt=dict(number=seen["attempt"], first=seen["first"], reasons=seen["reasons"]),
        adapter=told(settings["adapter"]),
        review=dict(primary="first draft", independent="agent", human="pending"),
        left_out=left,
        scores=scores(whole),
        projects=projects(whole),
        conditions=found,
        moves=policy.movements(sources, facts, effect),
        first_ranks={pool: policy.first_ranks(effect, pool) for pool in m.POOLS},
        reached={arm: reached(effect, arm) for arm in NEW},
        coverage=policy.coverage(sources, facts),
        differences={
            name: {arm: drawn(part, arm, effort or policy.Effort()) for arm in NEW}
            for name, part in groups(effect).items()
        },
        drafts=redrafted(cases, known, names),
    )
    phase.create(data, phase.encode(result))
    phase.create(text, render(result).encode())
    return result


def score_tables(result: Record) -> list[str]:
    """Uncapped counts of each group, every budget, and the mean per project."""
    lines: list[str] = []
    pooled = result["scores"]["pooled"]["arms"]
    for name, part in result["scores"].items():
        for pool in m.POOLS:
            rows = [
                {"arm": arm}
                | {key: row["cuts"][pool]["all"][key] for key in m.COUNTS}
                | {rate: m.percent(row["cuts"][pool]["all"][rate]) for rate in m.RATES}
                for arm, row in part["arms"].items()
                if arm in (*MAIN, *NEW)
            ]
            title = f"{name}, {pool.replace('_', ' ')}, uncapped, {part['families']} projects"
            lines += m.grid(title.capitalize(), rows)
    for pool in m.POOLS:
        lines += m.grid(
            f"Pooled, {pool.replace('_', ' ')}, TP / FP / unknown picks per budget",
            [
                {"arm": arm} | {f"K={cut}": policy.trio(row["cuts"][pool][cut]) for cut in m.CUTS}
                for arm, row in pooled.items()
            ],
        )
    return lines + m.grid(
        "Mean per project on unchanged tests, uncapped, with the projects that define it",
        [
            {"arm": arm}
            | {
                rate: f"{m.shown(v['value'])} ({v['defined']})"
                for rate, v in row["macro"]["unchanged"]["all"].items()
            }
            | {"empty queues": len(row["empty"]["unchanged"])}
            for arm, row in pooled.items()
            if arm in (*MAIN, *NEW)
        ],
    )


def project_tables(result: Record) -> list[str]:
    """Each project, both readings of its unknown labels, and where the first hit comes."""
    lines = m.grid(
        "Every project, unchanged and uncapped, TP / FP / unknown picks",
        [
            {"case": cid, "group": row["stratum"], "affected": count["tp"] + count["fn"]}
            | {arm: policy.trio(row[arm]["unchanged"]["all"]) for arm in ("shipped", *PLAIN)}
            for cid, row in result["projects"].items()
            for count in [row["shipped"]["unchanged"]["all"]]
        ],
    )
    pooled, reach = result["scores"]["pooled"]["arms"], result["reached"]
    unknown = {arm: pooled[arm]["cuts"]["unchanged"]["all"]["extremes"] for arm in (*MAIN, *NEW)}
    lines += m.grid(
        "Unknown labels read against the arm, then for it, unchanged and uncapped",
        [
            {"arm": arm}
            | {
                rate: " to ".join(
                    m.percent(row[way][rate]) for way in ("pessimistic", "optimistic")
                )
                for rate in m.RATES
            }
            for arm, row in unknown.items()
        ],
    )
    first = {arm: pooled[arm]["ranking"]["unchanged"]["first_affected_rank"] for arm in unknown}
    return lines + m.grid(
        "First affected pick on unchanged tests, and projects gained or lost to milestone 94",
        [
            {
                "arm": arm,
                "rank × changes": m.shown(row["value"]["ranks"]),
                "none picked": row["value"]["missed"],
            }
            | {
                name: ", ".join(reach[arm]["unchanged"][name]) or "none" if arm in reach else "—"
                for name in ("newly", "lost")
            }
            for arm, row in first.items()
        ],
    )


def sensitivity_tables(result: Record) -> list[str]:
    """Differences to milestone 94 under draws and left-out projects, their shares, other drafts."""
    rows = []
    for (name, found), arm in product(result["differences"].items(), NEW):
        first, wide = (found[arm][k]["unchanged"]["all"] for k in ("primary", "exploratory"))
        for rate in m.RATES:
            rows.append(
                {"group": name, "arm": arm, "rate": rate}
                | {"difference": m.points(first["observed"][rate])}
                | {f"{v['draws']} draws": policy.span(v["difference"][rate]) for v in (first, wide)}
                | {"one project out": policy.span(found[arm]["leave_one_out"]["all"][rate])}
            )
    lines = m.grid("Differences to milestone 94 in points, unchanged and uncapped", rows)
    lines += m.grid(
        "Largest project shares of the combined arm, unchanged and uncapped",
        [
            {"project": item["family"]} | {effect: m.percent(item[effect]) for effect in m.EFFECTS}
            for item in result["differences"]["pooled"]["combined"]["concentration"]["all"][:10]
        ],
    )
    return lines + m.grid(
        "The same uncapped counts under every draft, TP / FP / unknown picks",
        [
            {"arm": arm}
            | {
                draft: policy.trio(row[arm]["unchanged"]["all"])
                for draft, row in result["drafts"].items()
            }
            for arm in ("parent", *NEW)
        ],
    )


def condition_tables(result: Record) -> list[str]:
    """What the combined arm moves, and the status of every release condition."""
    lines = m.grid(
        "Tests that the combined arm adds or withdraws",
        [
            {key: row[key] for key in ("case", "id", "label", "why", "evidence")}
            for row in result["moves"]["combined"]["unchanged"]["all"]
        ],
    )
    verdict = result["conditions"]
    return lines + m.grid(
        "Release conditions",
        [
            {"condition": name} | {arm: verdict[arm][name]["status"] for arm in NEW}
            for name in verdict[NEW[0]]
        ],
    )


def render(result: Record) -> str:
    """The compact tables. The JSON file has every arm, budget, project and moved test."""
    attempt = result["attempt"]
    state = (
        "The first attempt is complete."
        if attempt["first"]
        else (
            f"Attempt {attempt['number']}. Earlier attempts were interrupted: "
            + "; ".join(attempt["reasons"])
            + "."
        )
    )
    lines = [
        "# Prospective comparison",
        "",
        f"Pack `{result['pack']}` · manifest `{result['manifest']}` · head `{result['head']}`",
        "",
        f"{state} Draft source labels, first draft. Human review is pending.",
        "",
        f"Adapter: {result['adapter']}",
        "",
    ]
    lines += m.grid(
        "Changes that lack an arm. No arm is scored on them, and with one no condition can pass",
        [
            {"case": cid, "arms": len(row["arms"]), "labels": m.shown(row["labels"])}
            | {"first reason": next(iter(row["arms"].values()))}
            for cid, row in result["left_out"].items()
        ],
    )
    for tables in (score_tables, project_tables, sensitivity_tables, condition_tables):
        lines += tables(result)
    return "\n".join(lines)


# One test


def place(files: Mapping[str, str], path: str, first: int, last: int) -> str:
    """A range and its first source line."""
    text = files.get(path, "").splitlines()
    line = text[first - 1].strip() if 0 < first <= len(text) else ""
    where = f"{path}:{first}" + (f"–{last}" if last != first else "")
    return where + (f"  {line[:90]}" if line else "")


def recorded(files: Mapping[str, str], proof: Record) -> Iterator[str]:
    """The source steps of a saved proof. The inherited studies used three spellings."""
    for step in proof.get("steps", ()):
        site, symbol = step["site"], step.get("symbol", "")
        named = isinstance(site[0], str)
        path = site[0] if named else step.get("path") or symbol.partition("::")[0]
        first, last = (site[1], site[2]) if named else (site[0], site[2])
        text = step.get("detail") or step.get("role") or step.get("kind", "")
        yield f"{place(files, path, first, last)}  [{text}]"
    if "constructor" in proof:
        test, target = (proof[key].partition("::")[0] for key in ("test", "target"))
        for path, key in ((test, "call"), (target, "constructor"), (target, "operation")):
            yield f"{place(files, path, proof[key][0], proof[key][2])}  [{key}]"


def arrivals(files: Mapping[str, str], side: Record) -> Iterator[str]:
    """How one revision reaches the change, or what it runs without reaching it."""
    for entry in side.get("arrivals", ()):
        for caller, where, callee in entry["chain"]:
            if caller:
                path = caller.partition("::")[0]
                yield f"{place(files, path, where[0], where[2])}  [enters {callee}]"
        path, where = entry["symbol"].partition("::")[0], entry["span"]
        yield f"{place(files, path, where[0], where[2])}  [{entry['kind']} in {entry['symbol']}]"
    if "entered" in side:
        yield f"Runs to its end in {side['rows']} rows and {side['scripts']} branch scripts."
        yield f"Enters {', '.join(side['entered'])}."
        for entry in side["inert"]:
            path, where = entry["symbol"].partition("::")[0], entry["span"]
            yield f"{place(files, path, where[0], where[2])}  [changed, only binds a name]"


def moved(before: int | None, after: int | None) -> str:
    """What one arm did to the place of one test."""
    if before is None:
        return "stays out" if after is None else f"enters at {after}"
    if after is None:
        return f"leaves from {before}"
    return f"stays at {after}" if before == after else f"moves from {before} to {after}"


def why(folder: Path, cid: str, sid: str, root: Path = ROOT) -> str:
    """Why a test entered, stayed, moved or left. Uses no label."""
    seen, manifest = phase.verify(folder, root), phase.load(folder)[0]
    require(cid in seen["cases"], f"Unknown case {cid}")
    row = seen["cases"][cid]
    require(sid in row["tests"], f"{cid} has no test {sid}")
    files = phase.captured(root, manifest["settings"]["captures"][cid])
    path, _, name = sid.partition("::")
    lines = [f"{cid}  {sid}", ""]
    for side in SIDES:
        found = budget.definition_lines(ast.parse(files[side].get(path, "")), name)
        lines.append(f"{side}  {place(files[side], path, *found) if found else 'not defined'}")
    direct = sid in row["direct"]
    lines += ["", "Edited by the change." if direct else "Not edited by the change.", "", "Arms"]
    ranks = {arm: {s: i for i, s in enumerate(order, 1)} for arm, order in row["orders"].items()}
    before = dict(zip(MAIN[1:], MAIN, strict=False)) | dict.fromkeys(NEW, arms.PARENT)
    step = row["trail"].get(arms.OPERATION)
    for arm in (*MAIN, *NEW):
        if arm in row["unavailable"]:
            lines.append(f"  {arm:<22} unavailable: {row['unavailable'][arm]}")
            continue
        at, kind = ranks[arm].get(sid), row["evidence"][arm].get(sid)
        if at and step and arm in NEW:
            kind = policy.evidence(step["source"], step["facts"], policy.POLICIES[arm])[sid]
        shown = f"rank {at} of {len(ranks[arm])}, {kind}" if at else "not selected"
        old = ranks.get(before.get(arm, ""))
        lines.append(f"  {arm:<22} {shown}" + (f", {moved(old.get(sid), at)}" if old else ""))
    lines += small(row, sid) + reasons(row, sid, files)
    return "\n".join(lines)


def small(row: Record, sid: str) -> list[str]:
    """Small budgets that the test enters or leaves in a new arm, compared with milestone 94."""
    step, found = row["trail"].get(arms.OPERATION), []
    for arm, (pool, cut) in product(NEW if step else (), policy.POINTS):
        case: m.Case = dict(
            family="",
            stratum="",
            labels={},
            direct=row["direct"],
            orders={"parent": row["orders"][arms.PARENT], arm: row["orders"][arm]},
            protected=row["protected"],
        )
        for item in policy.traffic(step["source"], step["facts"], case, arm, pool, cut):
            if item["id"] == sid and cut != "all":
                crossed = ", ".join(f"{n} {name}" for name, n in item["crossed"].items())
                found.append(
                    f"  {arm}: {item['why']} at K={cut}, {pool.replace('_', ' ')}, "
                    f"rank {item['from'] or '—'} to {item['to'] or '—'}"
                    + (f", changing places with {crossed}" if crossed else "")
                )
    return ["", "Budgets", *found] if found else []


def reasons(row: Record, sid: str, files: Record) -> list[str]:
    """The saved evidence of every study that decided something about the test."""
    lines: list[str] = []

    def proof(title: str, sides: Mapping[str, Any], write: Any, assumed: Iterable[Any]) -> None:
        lines.extend(["", title])
        for side in SIDES:
            lines.append(f"  {side}")
            lines.extend(f"    {text}" for text in write(files[side], sides[side]))
        listed = [
            f"{a[0]}: {a[1]}. {contract.ASSUMPTIONS[a[0]]}" if isinstance(a, list) else str(a)
            for a in assumed
        ]
        lines.extend(["  Assumes", *(f"    {text}" for text in listed)] if listed else [])

    level = row["trail"].get("meridian")
    while level:
        if witness := level.get("production", {}).get(sid):
            lines += ["", f"Shipped evidence: {witness['reason']}, score {witness['score']}"]
            for edge in witness["evidence_edges"]:
                saved = level["production_edges"][edge]
                for side, key in zip(SIDES, ("before", "after"), strict=True):
                    for mark in saved[key][:1]:
                        spot = mark["location"]
                        where = place(files[side], spot["path"], spot["line"], spot["end_line"])
                        lines.append(f"  {side}  {where}  [{saved['kind']} {saved['target']}]")
        if saved := level.get("decisions", level.get("lifecycle", {})).get(sid):
            title = f"Inherited decision: {saved['action']}, {saved.get('reason') or saved['kind']}"
            if "before" in saved:
                sides = dict(base=saved["before"], head=saved["after"])
                proof(title, sides, recorded, saved.get("assumptions", ()))
            else:
                lines += ["", title]
        level = level.get("reference") or level.get("prior")
    for arm in (arms.CONSTRUCTOR, arms.LOGGING, arms.PARENT):
        if claim := row["trail"].get(arm, {}).get("claims", {}).get(sid):
            assumed = claim["base"].get("assumptions", ())
            proof(f"{arm} reaches the change", claim, recorded, assumed)
    if new := row["trail"].get(arms.OPERATION):
        for record in new["records"]:
            if record["test"] == sid:
                word = dict(reach="reaches", avoid="avoids")[record["claim"]]
                title = f"The operation proof {word} the change ({record['tier']})"
                proof(title, record, arrivals, record["assumptions"])
        told = new["outcomes"][sid]
        lines += ["", f"Operation method: {told['outcome']}. {told['reason']}"]
        lines += [f"  open {name}: {text}" for name, text in told.get("open", ())]
        lines += [f"  held by {name}: {text}" for name, text in told.get("holds", ())]
        if sid in new["withdrawn"]:
            lines.append("  An earlier study vetoed, withdrew or decided it. Nothing can add it.")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("freeze", "predict", "replay", "compare", "why"):
        action = actions.add_parser(name)
        action.add_argument("phase", type=Path)
        if name == "freeze":
            action.add_argument("--pack", help="authored rehearsal folder inside the repository")
        if name in ("replay", "compare"):
            action.add_argument("output", type=Path)
        if name in ("predict", "replay"):
            action.add_argument("--workers", type=int, choices=(1, 2), default=2)
        if name == "predict":
            action.add_argument("--reason", help="why the attempt before this one ended early")
        if name == "replay":
            action.add_argument("--mode", choices=MODES, required=True)
        if name == "compare":
            action.add_argument("--replays", type=Path)
        if name == "why":
            action.add_argument("case")
            action.add_argument("test")
    worker = actions.add_parser("serve")
    worker.add_argument("--reverse", action="store_true")
    worker.add_argument("--cold", action="store_true")
    args = parser.parse_args()
    if args.action == "serve":
        return serve(args.reverse, args.cold)
    try:
        if args.action == "why":
            print(why(args.phase, args.case, args.test))
            return
        if args.action == "freeze":
            out = freeze(args.phase, authored(args.pack) if args.pack else vantage())
        elif args.action == "predict":
            out = predict(args.phase, args.reason, args.workers)
        elif args.action == "replay":
            out = replay(args.phase, args.output, args.mode, args.workers)
        else:
            result = compare(args.phase, args.output, args.replays)
            out = {
                arm: Counter(row["status"] for row in found.values())
                for arm, found in result["conditions"].items()
            } | dict(adapter=result["adapter"], left_out=sorted(result["left_out"]))
    except (OSError, RuntimeError, SyntaxError, ValueError) as error:
        raise SystemExit(f"Refused: {error}") from None
    print(json.dumps(out, indent=2, ensure_ascii=False))
    raise SystemExit(1 if out.get("problem") else 0)


if __name__ == "__main__":
    main()
