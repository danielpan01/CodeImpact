"""Source, settings and prediction seals. Lossless deltas against the semantic study."""

import hashlib
import json
from itertools import product

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    benchmark_lifecycle_flow as benchmark,
)
from scripts import (
    benchmark_scope,
)
from scripts import (
    lifecycle_inputs as inputs,
)
from scripts import (
    lifecycle_metrics as m,
)
from scripts.lifecycle_inputs import DATA, parent
from scripts.lifecycle_ir import LIMITS
from scripts.scope_study import ROOT, checked, digest, serialize


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def exclusive(path, data):
    blob = serialize(data)
    with path.open("xb") as f:
        f.write(blob)
    return sha(blob)


def inventory(paths):
    files = sorted(paths)
    require(files and not any(p.is_symlink() for p in files), "Invalid inventory")
    return {str(p.relative_to(ROOT)): digest(p) for p in files if p.is_file()}


def manifest():
    inputs.study.seals(parent.FREEZE, parent.SOURCE)
    opts, identity = inputs.semantic_inputs.settings()
    return dict(
        version=1,
        baseline="4dc7b45b66a23b34038825b17d8e2267433e8625",
        files=inventory(
            [
                *(ROOT / "scripts").glob("lifecycle_*.py"),
                ROOT / "scripts/benchmark_lifecycle_flow.py",
                ROOT / "scripts/audit_lifecycle_flow.py",
                ROOT / "scripts/evaluate_semantic_flow.py",
                DATA / "RELEASE.md",
                DATA / "CONTRACTS.md",
                *(DATA / "driver").rglob("*"),
            ]
        ),
        settings=opts,
        identity=identity,
        references=list(m.REFERENCES),
        engines=list(m.ARMS),
        budgets=list(m.LIMITS),
        pools=list(m.POOLS),
        limits=LIMITS,
        resources=benchmark.LIMITS,
        parent=dict(
            freeze=parent.FREEZE,
            source=parent.SOURCE,
            first=parent.FIRST,
            report=parent.REPORT,
            matrix=parent.MATRIX,
            fresh=parent.FRESH,
            resources=parent.RESOURCES,
        ),
    )


def sources():
    return inventory((DATA / "screen").rglob("*"))


def seals(freeze, source):
    require(
        checked(DATA, "freeze.json", freeze) == serialize(manifest()),
        "Lifecycle implementation drift",
    )
    require(checked(DATA, "sources.json", source) == serialize(sources()), "Source or review drift")


def observation(freeze, source, **opts):
    seals(freeze, source)
    return dict(
        version=1,
        review="draft",
        independent_review="pending",
        freeze=freeze,
        source=source,
        cases=inputs.fresh(**opts),
    )


def validate_case(c):
    old = c["prior"]
    require(
        set(c["orders"]) == set(m.ARMS) and set(c["witnesses"]) == set(c["orders"]["combined"]),
        "Detached selection",
    )
    require(set(c["labels"].values()) <= set(m.prior.LABELS), "Unknown label")
    for order in c["orders"].values():
        require(
            set(order) <= c["labels"].keys() and len(order) == len(set(order)),
            "Rank or identity drift",
        )
    lost = old["witnesses"].keys() - c["witnesses"].keys()
    require(
        lost
        == c["withheld"].keys()
        == {s for s, n in c["lifecycle"].items() if n["action"] == "remove"},
        "Unaccounted removal",
    )
    for s in lost:
        w = old["witnesses"][s]
        require(
            w == c["withheld"][s]
            and w["kind"] == "conservative"
            and w["path_revision"] == "both"
            and s not in c["direct"],
            "Unverified removal",
        )
    for sid, w in c["witnesses"].items():
        action = c["lifecycle"].get(sid, {}).get("action")
        prior = old["witnesses"].get(sid)
        if action in {"add", "upgrade"}:
            require(
                sid not in c["direct"]
                and w["kind"] == "resolved"
                and (
                    action == "add"
                    and prior is None
                    or action == "upgrade"
                    and prior is not None
                    and prior["kind"] == "conservative"
                ),
                "Improper entry or upgrade",
            )
        elif not prior:
            require(
                action == "retain"
                and c["lifecycle"][sid]["kind"] == "fields"
                and w["kind"] == "conservative"
                and w == old.get("withheld", {}).get(sid),
                "Unsupported restoration",
            )
        else:
            require(
                w == prior or w | {"score": prior["score"]} == prior,
                "Unrecorded path change",
            )
    for sid, row in c["lifecycle"].items():
        require(
            sid in c["labels"] and row["action"] in ("retain", "add", "upgrade", "remove"),
            "Unsupported decision",
        )
        if row["action"] == "retain":
            continue
        require(
            row["before"]["target"] == row["after"]["target"]
            and any(
                change["symbol"] == row["before"]["target"] and change["status"] == "modified"
                for change in c["changes"]
            ),
            "Incorrect provider",
        )
        for side in ("before", "after"):
            seq = row[side]["steps"]
            require(
                seq[0]["symbol"] == sid
                and seq[-1]["symbol"] == row[side]["target"]
                and seq[-1]["kind"] == "operation",
                "Wrong test or edit",
            )
        if sid not in lost:
            w = c["witnesses"][sid]
            require(
                w["path_revision"] == "both"
                and w["evidence_path"] == [sid, row["before"]["target"]]
                and len(w["evidence_edges"]) == 1
                and c["edges"][w["evidence_edges"][0]][:3] == [sid, "call", row["after"]["target"]],
                "Detached projected edge",
            )


def compact(c):
    parent = c["prior"]
    return dict(
        lifecycle=c["lifecycle"],
        population=c["population"],
        combined=c["combined"],
        orders={
            a: c["orders"][a]
            for a in m.SUCCESSORS
            if c["orders"][a] != parent["orders"]["combined"]
        },
        edges={k: v for k, v in c["edges"].items() if parent["edges"].get(k) != v},
        witnesses={s: v for s, v in c["witnesses"].items() if parent["witnesses"].get(s) != v},
        withheld=sorted(c["withheld"]),
    )


def restore(p, old):
    orders = {a: old["orders"][a] for a in m.REFERENCES[:-1]}
    orders["semantic"] = old["orders"]["combined"]
    orders.update({a: p["orders"].get(a, orders["semantic"]) for a in m.SUCCESSORS})
    keys = (
        "repository",
        "labels",
        "direct",
        "inputs_sha256",
        "changes",
        "revisions",
        "operation",
        "kind",
        "mechanisms",
        "delivery",
    )
    kept = {s: w for s, w in old["witnesses"].items() if s not in p["withheld"]}
    return {k: old[k] for k in keys if k in old} | dict(
        prior=old,
        population=p["population"],
        orders=orders,
        combined=p["combined"],
        lifecycle=p["lifecycle"],
        edges=old["edges"] | p["edges"],
        witnesses=kept | p["witnesses"],
        withheld={s: old["witnesses"][s] for s in p["withheld"]},
    )


def resources(pin, cases, *, large):
    trial = json.loads(checked(DATA, "resources.json", pin))
    first = json.loads(checked(parent.DATA, "resources.json", parent.RESOURCES))
    results = benchmark.assess(trial["cases"])
    require(
        results == trial["results"]
        and trial["seed"] == 11
        and trial["arms"] == list(benchmark.ARMS)
        and trial["python"].startswith("3.12."),
        "Resource policy drift",
    )
    for k, v in trial["cases"].items():
        old = first["cases"][k]
        expected = old["hashes"].copy()
        expected["semantic"] = expected.pop("combined")
        require(
            expected | dict(combined=v["hashes"]["combined"]) == v["hashes"]
            and v["input_sha256"] == old["input_sha256"]
            and v["hashes"]["combined"]["parent"] == expected["semantic"],
            "Workload or reference drift",
        )
        if k in cases:
            require(cases[k]["combined"] == v["hashes"]["combined"], "Candidate drift")
    if large:
        for cid, pair, opts, meta in benchmark_scope.workloads():
            case = trial["cases"][cid]
            require(
                case["input_sha256"] == canonical_hash(pair.model_dump(mode="json")),
                "Wrong benchmark",
            )
            if cid not in cases:
                engine = inputs.lifecycle_engine.Experiment(meta, cold=True)
                engine.analyze(pair, **opts)
                engine.validate()
                require(
                    inputs.signature(engine) == case["hashes"]["combined"], "Large workload drift"
                )
    return results


def assemble(history, fresh, resource_pin, *, large=False):
    require(
        len(history) == 426
        and history.keys().isdisjoint(fresh["cases"])
        and fresh["review"] == "draft"
        and fresh["independent_review"] == "pending",
        "Membership or status drift",
    )
    cases = history | fresh["cases"]
    for c in cases.values():
        validate_case(c)
    results = resources(resource_pin, cases, large=large)
    return dict(
        version=1,
        review="draft",
        independent_review="pending",
        parent=parent.REPORT,
        cases=cases,
        freeze=fresh["freeze"],
        source=fresh["source"],
        fresh_sha256=sha(serialize(fresh)),
        resource_sha256=resource_pin,
        resources=results,
        decision=m.decision(cases, all(v["passed"] for v in results.values())),
    )


def pack(report):
    deltas = {}
    for cid, c in report["cases"].items():
        if c["population"] in m.prior.FRESH:
            continue
        delta = compact(c)
        require(serialize(restore(delta, c["prior"])) == serialize(c), "Lossy delta " + cid)
        deltas[cid] = delta
    return {k: v for k, v in report.items() if k != "cases"} | dict(
        report=sha(serialize(report)),
        development=deltas,
    )


def matrix(report):
    output = {}
    for cid, c in sorted(report["cases"].items()):
        ids = {}
        views = []
        lookup = {}
        for pool, k, arm in product(m.POOLS, m.LIMITS, m.ARMS):
            v = m.score(c, arm, pool, k, verify=True)
            encoded = serialize(v)
            if encoded not in ids:
                ids[encoded] = len(views)
                views.append(v)
            lookup.setdefault(pool, {}).setdefault(k, {})[arm] = ids[encoded]
        output[cid] = dict(views=views, lookup=lookup)
    return dict(version=1, source=sha(serialize(report)), cases=output)
