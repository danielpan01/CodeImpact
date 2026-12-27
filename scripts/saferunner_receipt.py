"""Frozen source, computation and provenance. Independent budget recomputation."""

import json
from collections import Counter, defaultdict
from itertools import product

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_safe_runner as benchmark
from scripts import benchmark_scope, lifecycle_receipt, safescreen_study, semantic_inputs
from scripts import saferunner_metrics as m
from scripts import saferunner_study as study
from scripts.audit_semantic_flow import projects
from scripts.lifecycle_ir import LIMITS
from scripts.lifecycle_receipt import inventory, sha
from scripts.saferunner_signature import signature
from scripts.saferunner_study import DATA, previous
from scripts.scope_study import ROOT, checked, digest, serialize

PAIRS = tuple((ref, "combined") for ref in m.REFERENCES) + (
    ("lifecycle", "safety"),
    ("lifecycle", "configuration"),
)


def manifest():
    opts, identity = semantic_inputs.settings()
    pins = previous.pins()
    lifecycle_receipt.seals(pins["freeze"], pins["source"])
    return dict(
        version=1,
        baseline="849aef146bb73c9217dfca6099f2a693cc16e8dc",
        implementation=inventory(
            [
                *(ROOT / "scripts").glob("safe*.py"),
                ROOT / "scripts/evaluate_lifecycle_flow.py",
                ROOT / "scripts/benchmark_safe_runner.py",
                ROOT / "scripts/evaluate_safe_runner.py",
                DATA / "RELEASE.md",
                DATA / "CONFIG.md",
                DATA / "SETUP.md",
                DATA / "SAFETY.md",
                *(DATA / "unittest").rglob("*"),
                *(DATA / "pytest").rglob("*"),
            ]
        ),
        previous=pins,
        source=safescreen_study.FREEZE,
        files=inventory((DATA / "screen").rglob("*")),
        references=list(m.REFERENCES),
        candidates=list(m.CANDIDATES),
        pools=list(m.POOLS),
        budgets=list(m.LIMITS),
        settings=opts,
        identity=identity,
        limits=LIMITS,
        resources=benchmark.LIMITS,
        rotations=len(benchmark.schedule()) - 1,
    )


def seals(freeze):
    require(
        checked(DATA, "freeze.json", freeze) == serialize(manifest()),
        "Engine, policy or source drift",
    )


def observe(freeze, **opts):
    seals(freeze)
    return dict(
        version=1,
        review="draft",
        independent_review="pending",
        freeze=freeze,
        source=safescreen_study.FREEZE,
        cases=study.fresh(**opts),
    )


def resources(pin, cases, *, large):
    trial = json.loads(checked(DATA, "resources.json", pin))
    earlier = json.loads(checked(previous.DATA, "resources.json", previous.pins()["resources"]))
    results = benchmark.assess(trial["cases"])
    require(
        results == trial["results"]
        and trial["seed"] == 11
        and trial["arms"] == list(benchmark.ARMS)
        and trial["python"].startswith("3.12."),
        "Trial drift",
    )
    for cid, case in trial["cases"].items():
        old = earlier["cases"][cid]
        refs = old["hashes"].copy()
        refs["lifecycle"] = refs.pop("combined")
        stamp = case["hashes"]["combined"]
        require(
            case["hashes"] == refs | dict(combined=stamp)
            and stamp["parent"] == refs["lifecycle"]
            and old["input_sha256"] == case["input_sha256"],
            "Benchmark boundary drift",
        )
        if cid in cases:
            require(stamp == cases[cid]["combined"], "Trial and development disagree")
    if large:
        for cid, pair, opts, meta in benchmark_scope.workloads():
            record = trial["cases"][cid]
            require(
                record["input_sha256"] == canonical_hash(pair.model_dump(mode="json")),
                "Input drift",
            )
            if cid not in cases:
                e = study.saferunner_engine.Experiment(meta, cold=True)
                e.analyze(pair, **opts)
                e.validate()
                require(signature(e) == record["hashes"]["combined"], "Large replay drift")
    return results


def cells(c):
    ids, views, lookup, differences = {}, [], {}, {}
    for pool, k in product(m.POOLS, m.LIMITS):
        keys = lookup.setdefault(pool, {}).setdefault(k, {})
        for arm in m.ARMS:
            v = m.score(c, arm, pool, k)
            key = serialize(v)
            if key not in ids:
                ids[key] = len(views)
                views.append(v)
            keys[arm] = ids[key]
        changes = differences.setdefault(pool, {}).setdefault(k, {})
        for ref, arm in PAIRS:
            if keys[ref] == keys[arm] and all(
                c["categories"][ref][sid] == c["categories"][arm][sid]
                for sid in views[keys[ref]]["picks"]
            ):
                continue
            changes[ref + "/" + arm] = m.difference(
                c, ref, arm, views[keys[ref]], views[keys[arm]], k
            )
    return dict(views=views, lookup=lookup, differences=differences)


def summarize(cases, fresh, matrix):
    groups = defaultdict(list)
    repos = defaultdict(list)
    for cid, c in sorted(projects(cases).items()):
        panel = "fresh" if cid in fresh else "development"
        groups[panel].append(cid)
        if panel == "development" and cid != "sem_collection":
            groups["excluding_plugin"].append(cid)
        if cid.startswith("life_"):
            groups["previous28"].append(cid)
        if c["population"] not in {"authored", "derived", "control", "response-control"}:
            repos[panel + "/" + c["repository"]].append(cid)

    def rollup(grouping, arms):
        totals = {}
        for group, subset in sorted(grouping.items()):
            summary = totals[group] = dict(cases=subset, budgets={})
            for pool, k, arm in product(m.POOLS, m.LIMITS, arms):
                values = []
                for cid in subset:
                    record = matrix[cid]
                    values.append(record["views"][record["lookup"][pool][k][arm]])
                s = m.stats.aggregate(values)
                for key in ("uncertain", "unclassified"):
                    s[key + "_omitted"] = s[key] - s[key + "_selected"]
                s["reduction"] = m.stats.ratio(s["eligible"] - s["selected"], s["eligible"])
                summary["budgets"].setdefault(pool, {}).setdefault(k, {})[arm] = s
        return totals

    return dict(
        panels=rollup(groups, m.ARMS),
        repositories=rollup(repos, ("shipped", "semantic", "lifecycle", *m.CANDIDATES)),
    )


def audit(cases):
    audit = {}
    for cid, c in sorted(cases.items()):
        orders = c["orders"]
        before, after = orders["lifecycle"], orders["combined"]
        a, b = set(before), set(after)
        ranks = {sid: i for i, sid in enumerate(after, 1)}
        unresolved = {}
        for sid, label in sorted(c["labels"].items()):
            if label == "affected" and sid not in b:
                row = c["decisions"].get(sid, {})
                unresolved[sid] = row.get(
                    "reason", "No new inference. See predecessor certificate."
                )
        audit[cid] = dict(
            added=[s for s in after if s not in a],
            removed=[s for s in before if s not in b],
            moved={s: [i, ranks[s]] for i, s in enumerate(before, 1) if s in b and i != ranks[s]},
            protected=[s for s in before if c["labels"][s] != "unaffected"],
            status=dict(Counter(c["labels"][s] for s in b)),
            unresolved=unresolved,
            evidence={
                s: [c["categories"]["lifecycle"][s], c["categories"]["combined"][s]]
                for s in sorted(a & b)
                if c["categories"]["lifecycle"][s] != c["categories"]["combined"][s]
            },
            path_gate={
                s: dict(
                    eligible=policy["allowed"],
                    decision=c["decisions"][s]["action"],
                    reason=c["decisions"][s]["reason"],
                )
                for s in sorted(c["decisions"])
                if (policy := c["policies"].get(s.partition("::")[0])) is not None
            },
        )
    return audit


def assemble(development, first, pin, *, large=False):
    fresh = first["cases"]
    require(
        len(development) == 454
        and development.keys().isdisjoint(fresh)
        and first["review"] == "draft"
        and first["independent_review"] == "pending",
        "Cohort drift",
    )
    cases = development | fresh
    results = resources(pin, cases, large=large)
    decision = m.decision(cases, set(fresh), all(v["passed"] for v in results.values()))
    report = dict(
        version=1,
        freeze=first["freeze"],
        source=first["source"],
        previous=previous.pins()["report"],
        review="draft",
        independent_review="pending",
        fresh_sha256=sha(serialize(first)),
        resource_sha256=pin,
        resources=results,
        fresh=sorted(fresh),
        cases=cases,
        decision=decision,
    )
    matrix = {cid: cells(c) for cid, c in sorted(cases.items())}
    return dict(
        report=report, matrix=matrix, audit=audit(cases), summary=summarize(cases, fresh, matrix)
    )


def first():
    freeze = digest(DATA / "freeze.json")
    seals(freeze)
    with (DATA / "fresh-first.json").open("xb") as stream:
        stream.write(serialize(observe(freeze, reverse=False, cold=False)))
    return digest(DATA / "fresh-first.json")
