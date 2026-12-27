"""Immutable inputs, reusable authenticated parents, and canonical offline receipts."""

from collections import Counter

from codeimpact.real_evaluate import require
from scripts import atlas_diagnostic, atlas_screen, benchmark_atlas, semantic_inputs
from scripts import atlas_metrics as metrics
from scripts import atlas_study as study
from scripts import evaluate_safe_runner as previous
from scripts.atlas_inputs import DATA
from scripts.lifecycle_ir import LIMITS
from scripts.lifecycle_receipt import inventory, sha
from scripts.scope_study import ROOT, checked, digest, serialize


def manifest():
    opts, identity = semantic_inputs.settings()
    pins = previous.pins()
    previous.r.seals(pins["freeze"])
    return dict(
        version="atlas-v1",
        baseline=digest(DATA / "baseline.json"),
        previous=pins,
        source=atlas_screen.FREEZE,
        files=inventory((DATA / "screen").rglob("*")),
        implementation=inventory(
            [
                *(ROOT / "scripts").glob("atlas_*.py"),
                *(
                    ROOT / "scripts" / s
                    for s in (
                        "benchmark_atlas.py",
                        "evaluate_atlas.py",
                        "audit_atlas.py",
                        "evaluate_safe_runner.py",
                    )
                ),
                *(DATA / s for s in ("RELEASE.md", "CONTRACTS.md", "contracts.json", "PLUGIN.md")),
                *(DATA / "plugin").rglob("*"),
            ]
        ),
        settings=opts,
        identity=identity,
        references=list(study.REFERENCES),
        options=list(metrics.OPTIONS),
        pairs=[list(v) for v in metrics.PAIRS],
        pools=list(metrics.POOLS),
        budgets=list(metrics.LIMITS),
        bounds=LIMITS,
        resources=benchmark_atlas.LIMITS,
        rotations=len(benchmark_atlas.schedule()) - 1,
        bootstrap=[metrics.SEED, metrics.DRAWS],
    )


def seals(freeze):
    require(
        checked(DATA, "freeze.json", freeze) == serialize(manifest()),
        "Atlas source or protocol drift",
    )


def observe(freeze, **opts):
    seals(freeze)
    return dict(
        version="atlas-v1",
        freeze=freeze,
        review="draft",
        independent_human_review="pending",
        source=atlas_screen.FREEZE,
        cases=study.prospective(**opts),
    )


def first():
    frozen = digest(DATA / "freeze.json")
    seals(frozen)
    output = DATA / "fresh-first.json"
    with output.open("xb") as stream:
        stream.write(serialize(observe(frozen)))
    return digest(output)


def audit(cases, matrix):
    records = {}
    dispositions = Counter()
    for cid, c in sorted(cases.items()):
        key = matrix[cid]
        sides = {}
        before = c["reference"]
        require(
            not set(c["direct"])
            & {s for s, r in c["decisions"].items() if r["action"] == "exclude"},
            "Excluded a directly edited test",
        )
        require(
            c["inputs_sha256"] == before["inputs_sha256"]
            and c["labels"] == before["labels"]
            and c["direct"] == before["direct"],
            "Detached case",
        )
        for ref in study.REFERENCES:
            source = "combined" if ref == "safe_runner" else ref
            require(
                c["orders"][ref] == before["orders"][source]
                and c["categories"][ref] == before["categories"][source],
                "Historical comparator drift",
            )
        for s, r in sorted(c["decisions"].items()):
            status = r["action"]
            dispositions[(r["kind"], status, c["labels"][s])] += 1
            sides[s] = dict(
                action=status,
                kind=r["kind"],
                reason=r["reason"],
                label=c["labels"][s],
                assumptions=r.get("assumptions", []),
                original=before["witnesses"].get(s),
            )
        changed = {}
        for arm in metrics.DECISIONS:
            d = key["differences"]["whole_head"]["all"].get("safe_runner/" + arm)
            if d:
                changed[arm] = d
        records[cid] = dict(
            repository=c["repository"],
            invalidated=c["invalid"],
            obligations=sides,
            changes=changed,
            inherited_direct_omissions=sorted(set(c["direct"]) - set(c["orders"]["safe_runner"])),
            remaining_conservative=sorted(
                s for s, t in c["categories"]["combined"].items() if t == "conservative"
            ),
            missed=metrics.view(key, "combined")["missed_affected"],
            false_positives=metrics.view(key, "combined")["unnecessary_picks"],
        )
    return dict(counts={"/".join(k): v for k, v in sorted(dispositions.items())}, cases=records)


def assemble(development, first):
    fresh = first["cases"]
    require(
        len(development) == 460
        and development.keys().isdisjoint(fresh)
        and first["review"] == "draft"
        and first["independent_human_review"] == "pending"
        and len(fresh) == len({v["repository"].casefold() for v in fresh.values()})
        and not {v["repository"].casefold() for v in fresh.values()}
        & {v["repository"].casefold() for v in development.values()},
        "Population overlap or review drift",
    )
    cases = development | fresh
    matrix = {cid: metrics.cells(c) for cid, c in sorted(cases.items())}
    gates = {arm: metrics.gate(cases, matrix, set(fresh), arm, None) for arm in metrics.DECISIONS}
    report = dict(
        version="atlas-v1",
        source=first["source"],
        freeze=first["freeze"],
        previous=previous.pins()["report"],
        review="draft",
        independent_human_review="pending",
        fresh=sorted(fresh),
        first=sha(serialize(first)),
        cases=cases,
        pre_resource_decisions=gates,
    )
    return dict(
        report=report,
        matrix=matrix,
        summary=metrics.summary(cases, set(fresh), matrix),
        audit=audit(cases, matrix),
        inventory=atlas_diagnostic.generate(),
    )
