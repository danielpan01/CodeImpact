"""Time the operation proofs on the inherited workloads and show where their cost arises.

The protocol and limits come from the Meridian release: a new process per sample, one validating
warm-up, 18 cyclic rotations and their reversals, hash seed 11, no filtering. The timed interval
ends with the decisions. Independent checks and signatures follow and are reported separately.
Decisions come from `operation_arms`. Only the combined arm has to stay within the limits, against
each of the three references. The other two new arms show which half of it costs what.

A run is a study phase. Its folder pins all code and inputs before the first process starts, and
its journal keeps every raw sample in the order of arrival, also when the run is interrupted.

PYTHONHASHSEED=11 python -m scripts.benchmark_operation run FOLDER
    ... verify FOLDER | smoke [WORKLOAD ...] | profile [CASE ...]
"""

import argparse
import ast
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from math import isfinite
from pathlib import Path
from time import perf_counter_ns, process_time_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_meridian, policy_study
from scripts.benchmark_atlas import LIMITS, MEASURES, ROOT, _load, _stats, inputs, peak
from scripts.benchmark_meridian import time_pass, valid
from scripts.scope_study import checked, serialize

VERSION = "operation-resources-v1"
# The method of milestone 94, then the arms of `operation_arms` with the tests that each one needs.
# Additions try every test outside the order. Cuts try every recommendation. Combined tries both.
REFERENCES = ("shipped", "meridian", "inherited")
NEW = ("additions", "cuts", "combined")
OWN = ("inherited", *NEW)
ARMS = (*REFERENCES, *NEW)
ROTATIONS = 18
EXTRA_PEAK = 12 * 2**20
STUDY = "reports/fixture-runner-v1.json"
RECEIPT = "datasets/fixture-runner-v1/receipt.json"
HISTORY = "datasets/meridian-v1/resources.json"
PINS = {
    RECEIPT: "845a31d1ee48857e41d730eaeca2700225db922589bdb447eddfe9dc1ce225f4",
    STUDY: "910188cfda7c1c1c67e373d39a24671f28519377b5aea832eff9555161ec5806",
    HISTORY: "d6dfd45508c393f286fb41178f2cb5708e3c97e91095d3767ab45b1696edaa60",
}
SIDES = ("base", "head")
UNCHECKED = dict.fromkeys(("reach", "avoid"), lambda base, head, record: None)
UNTRIED = dict(record=None, open=[["reach", "not tried by this arm"]])

# The twelve projects with the most search steps on the frozen engine, each with its most expensive
# development change, and the three release workloads. Traitlets is no development change.
HEAVY = (
    "aioretry_policy",
    "arg_timezone",
    "atlas_padding",
    "helper_lexer",
    "init_guard",
    "maps_quota",
    "polite_headers",
    "riprova_timeout",
    "scope_color",
    "scope_image",
    "scrapedo_hooks",
    "sem_bookmarks",
    "sem_head",
    "sem_messages",
    "traitlets",
)


# Decisions


def load():
    """Import what the decisions need. A worker does this before its clock starts."""
    from scripts import (  # noqa: F401
        atlas_engine,
        evaluate_constructor_flow,
        evaluate_fixture_runner,
        evaluate_logging_delivery,
        horizon_engine,
        meridian_engine,
        meridian_runtime,
        prism_engine,
    )


def inherited(engine, pair, opts):
    """Milestone 94 on live inputs. Its last three steps usually read their parent from a report."""
    from scripts import (
        atlas_engine,
        evaluate_constructor_flow,
        evaluate_fixture_runner,
        evaluate_logging_delivery,
        horizon_engine,
        meridian_engine,
        prism_engine,
    )

    engine.analyze(pair, **opts)
    parent, tests = inputs(engine)
    known = (pair, parent, tests)
    atlas = atlas_engine.infer(*known, cold=True)
    horizon = horizon_engine.infer(*known, atlas, cold=True)
    prism = prism_engine.infer(*known, atlas, cold=True, previous=horizon)
    meridian = meridian_engine.infer(*known, atlas, cold=True, previous=horizon, prism=prism)
    graph = dict(
        orders=dict(combined=parent.order),
        categories=dict(combined=parent.evidence),
        changes=parent.changes,
        edges=parent.edges,
        decisions=parent.proof,
        prior_exclusions=[(None, sid) for sid in parent.veto],
        witnesses=parent.witnesses,
    )
    below = horizon | dict(labels=dict.fromkeys(tests), reference=atlas | dict(reference=graph))
    direct = sorted({c["symbol"] for c in parent.changes} & set(tests))
    case = meridian | dict(direct=direct, reference=prism | dict(reference=below))
    _, built = evaluate_constructor_flow.apply(pair, case, {})
    prior = dict(retained=case["orders"]["combined"], withdrawn=[], claims=built)
    queue, logged, _ = evaluate_logging_delivery.propose(pair, case, prior, {})
    queue += sorted(logged)
    ran, _ = evaluate_fixture_runner.additions(pair, case, queue, {})
    return dict(
        known=known,
        steps=(atlas, horizon, prism, meridian),
        claims=dict(constructor=built, logging=logged, runner=ran),
        case=case,
        tests=tests,
        queue=queue + sorted(ran),
    )


def facts(case, tests, queue, settings):
    """The inputs of `operation_arms`, from a live chain or from a saved change.

    Protection covers retain decisions, vetoes and earlier exclusions, as in the evaluators. Until
    December 30, before any official sample, this file passed the retain decisions alone.
    """
    kinds = case["categories"]["combined"]
    return dict(
        tests=sorted(tests),
        direct=case["direct"],
        parent=queue,
        evidence={sid: kinds.get(sid, "later study") for sid in queue},
        protected=policy_study.inherited(case),
        withdrawn=policy_study.excluded(case, queue),
        settings=settings,
    )


def recheck(engine, chain):
    """The inherited independent checks. Milestones 92 to 94 run theirs inside the decision."""
    from scripts import atlas_engine, horizon_engine, meridian_engine, prism_engine

    known, (atlas, horizon, prism, meridian) = chain["known"], chain["steps"]
    engine.validate()
    atlas_engine.verify(*known, atlas)
    horizon_engine.verify(*known, atlas, horizon)
    prism_engine.verify(*known, atlas, prism, previous=horizon, cold=True)
    meridian_engine.verify(*known, atlas, meridian, previous=horizon, prism=prism, cold=True)


def parts(given):
    """The tests that additions and cuts have to try."""
    todo, picks = set(given["tests"]) - set(given["direct"]), set(given["parent"])
    return dict(additions=todo - picks, cuts=todo & picks)


def propose(files, given, arm):
    """The claims that one arm needs, before any independent check."""
    from scripts import operation_arms

    split = parts(given)
    mine = split.get(arm, set().union(*split.values()))
    return operation_arms.study(*files, given, tests=mine, checks=UNCHECKED)


def settle(given, claims):
    """Outcomes and orders. Tests that the arm did not try stay as they are."""
    from scripts import operation_arms

    rest = set().union(*parts(given).values()) - claims.keys()
    return operation_arms.settle(given, claims | dict.fromkeys(rest, UNTRIED))


def checkers():
    """Both independent checkers, or None. Without them no claim may be used."""
    from scripts import operation_arms

    try:
        return operation_arms.checkers()
    except RuntimeError:
        return None


def audit(files, claims, checks):
    """Return (claims with every refusal, count per verdict)."""
    from scripts import operation_arms

    out, verdicts = dict(claims), Counter() if checks else Counter(unavailable=0)
    for sid, claim in claims.items():
        if claim["record"] is None:
            continue
        problem = "unavailable: no checker"
        if checks:
            problem = operation_arms.confirm(*files, claim["record"], checks)
        if problem is not None:
            out[sid] = claim | dict(refused=problem)
        verdicts["accepted" if problem is None else problem.partition(":")[0]] += 1
    return out, dict(verdicts)


# One observation


@contextmanager
def counted():
    """Count parses and evaluated states. Never active inside a timed interval."""
    from scripts import operation_bypass, operation_harness

    work = Counter()
    parse, trace = ast.parse, operation_harness.trace

    def parsing(source, *args, **kwargs):
        work["parses"] += 1
        work["parsed_bytes"] += len(source.encode() if isinstance(source, str) else source)
        return parse(source, *args, **kwargs)

    def tracing(*args, **kwargs):
        out = trace(*args, **kwargs)
        work["scripts"] += 1
        work["nodes"] += out.steps
        return out

    ast.parse = parsing
    operation_harness.trace = operation_bypass.trace = tracing
    try:
        yield work
    finally:
        ast.parse = parse
        operation_harness.trace = operation_bypass.trace = trace


def rehearse(data, arm, queue, claims):
    """Repeat the decision on reversed inputs, compare it and count the work."""
    from scripts import meridian_runtime

    pair = AnalysisRequest.model_validate(
        data["request"]
        | {
            side: dict(files=dict(reversed(data["request"][side]["files"].items())))
            for side in SIDES
        }
    )
    with counted() as before:
        engine = meridian_runtime.Experiment(data["metadata"], cold=True)
        again = inherited(engine, pair, data["opts"])
    require(again["queue"] == queue, "The inherited queue depends on the input order")
    work = dict(inherited={k: before[k] for k in ("parses", "parsed_bytes")})
    if arm in NEW:
        given = facts(again["case"], again["tests"], queue, data["settings"])
        with counted() as after:
            other = propose((pair.base.files, pair.head.files), given, arm)
        require(other == claims, "A claim depends on the input order")
        rows = settle(given, claims)["outcomes"]
        records = [c["record"] for c in claims.values() if c["record"]]
        reasons = Counter(c["open"][0][1] for c in claims.values() if not c["record"])
        work.update(
            operation=dict(after),
            tried=len(claims),
            proofs=dict(Counter(f"{r['claim']}: {r['tier']}" for r in records)),
            outcomes=dict(Counter(rows[sid]["outcome"] for sid in claims)),
            reasons=dict(sorted(reasons.items(), key=lambda x: (-x[1], x[0]))[:12]),
        )
    return work


def trial(arm, data):
    """The clock and the peak cover decisions only, as in the inherited workers.

    Their modules are imported before. Checkers load with the checks and count as verification.
    """
    from scripts import meridian_runtime

    load()
    if arm in NEW:
        from scripts import operation_arms  # noqa: F401
    pair = AnalysisRequest.model_validate(data["request"])
    files = pair.base.files, pair.head.files
    engine = meridian_runtime.Experiment(data["metadata"], cold=True)
    given, claims = {}, {}
    busy = process_time_ns()
    start = perf_counter_ns()
    chain = inherited(engine, pair, data["opts"])
    proposed = queue = chain["queue"]
    if arm in NEW:
        given = facts(chain["case"], chain["tests"], queue, data["settings"])
        claims = propose(files, given, arm)
        proposed = settle(given, claims)["orders"][arm]
    stop = perf_counter_ns()
    busy = process_time_ns() - busy
    rss = peak()
    pre = perf_counter_ns()
    recheck(engine, chain)
    accepted, verdicts = queue, {}
    if arm in NEW:
        sound, verdicts = audit(files, claims, checkers())
        accepted = settle(given, sound)["orders"][arm]
    post = perf_counter_ns()
    proofs = serialize([c["record"] for _, c in sorted(claims.items()) if c["record"]])
    report = serialize(dict(meridian=chain["steps"][-1], claims=chain["claims"], queue=accepted))
    split = parts(given) if arm in NEW else {}
    result = dict(
        meridian=benchmark_meridian.signature(chain["steps"][-1]),
        inherited=canonical_hash(queue),
        proposed=canonical_hash(proposed),
        accepted=canonical_hash(accepted),
        claims={
            name: canonical_hash({sid: claims[sid] for sid in sorted(tests)})
            for name, tests in split.items()
            if arm in (name, "combined")
        },
        verdicts=verdicts,
        report_bytes=len(report) + len(proofs),
        proof_bytes=len(proofs),
    )
    end = perf_counter_ns()
    verified = peak()
    if data["warmup"]:
        result["work"] = rehearse(data, arm, queue, claims)
    return result | dict(
        ns=stop - start,
        cpu_ns=busy,
        peak=rss,
        pid=os.getpid(),
        verification_ns=post - pre,
        signature_ns=end - post,
        end_to_end_ns=end - start,
        verified_peak=verified,
    )


@contextmanager
def bytecode():
    """Give all workers one empty bytecode cache, which the validating processes fill.

    Otherwise the modules without a cache are compiled in every process. That memory would count
    against the candidate alone.
    """
    names = ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")
    saved = {name: os.environ.pop(name, None) for name in names}
    with tempfile.TemporaryDirectory() as folder:
        os.environ["PYTHONPYCACHEPREFIX"] = folder
        try:
            yield
        finally:
            del os.environ["PYTHONPYCACHEPREFIX"]
            os.environ.update({name: v for name, v in saved.items() if v is not None})


def spawn(command, data):
    """Run one of the two hidden commands of this module in a new process."""
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_operation", *command],
            input=json.dumps(data, allow_nan=False),
            text=True,
            cwd=ROOT,
            timeout=1200,
        )
    )


def worker(arm, data):
    if arm in OWN:
        return spawn(["trial", arm], data)
    known = {k: data[k] for k in ("request", "opts", "metadata", "warmup")}
    return benchmark_meridian.worker("combined" if arm == "meridian" else arm, **known)


def fields(arm):
    """Processor time is context for a busy host. The gate reads elapsed time only."""
    more = () if arm == "shipped" else MEASURES
    return ("ns", "peak", "pid", *more, *(("cpu_ns",) if arm in OWN else ()))


# Protocol


def schedule():
    rows = [ARMS[i % len(ARMS) :] + ARMS[: i % len(ARMS)] for i in range(ROTATIONS)]
    return [ARMS, *rows, *(row[::-1] for row in rows)]


def workloads(names=tuple(LIMITS)):
    """The inherited inputs. None of them has a captured runner configuration."""
    from scripts import benchmark_scope

    for cid, pair, opts, meta in benchmark_scope.workloads():
        if cid in names:
            request = pair.model_dump(mode="json")
            settings = dict.fromkeys(SIDES)
            yield cid, dict(request=request, opts=opts, metadata=meta, settings=settings)


def pinned():
    return {name: checked(ROOT, name, digest) for name, digest in PINS.items()}


def expected():
    """Earlier signatures per workload and, where it was studied, the milestone 94 queue."""
    saved = pinned()
    history = json.loads(saved[HISTORY])["cases"]
    study = json.loads(saved[STUDY])
    require(json.loads(saved[RECEIPT])["sha256"] == PINS[STUDY], "Detached study")
    out = {}
    for cid in LIMITS:
        case = study["cases"].get(cid)
        out[cid] = dict(
            input_sha256=history[cid]["input_sha256"],
            shipped=history[cid]["hashes"]["shipped"],
            meridian=history[cid]["hashes"]["combined"],
            queue=case and canonical_hash(case["retained"] + sorted(case["claims"])),
        )
    return out


def compare(data, results, wanted):
    """Every arm has to repeat what the earlier studies recorded for this workload."""
    require(canonical_hash(data["request"]) == wanted["input_sha256"], "Changed workload")
    for arm in ("shipped", "meridian"):
        require(results[arm] == wanted[arm], f"Changed decisions: {arm}")
    for arm in OWN:
        row = results[arm]
        require(
            row["meridian"] == wanted["meridian"]["meridian"]
            and row["inherited"] == results["inherited"]["proposed"]
            and row["inherited"] == (wanted["queue"] or row["inherited"]),
            f"Detached queue: {arm}",
        )
    for arm in ("additions", "cuts"):
        require(
            results[arm]["claims"] == {arm: results["combined"]["claims"][arm]},
            f"A claim depends on the other tests of the arm: {arm}",
        )


def rotation(data, row, warmup):
    """Observe one row of the schedule. Nothing is repeated, dropped or replaced."""
    out = dict(load=[_load()], samples={}, stamps={})
    if warmup:
        out.update(results={}, work={})
    for position, arm in enumerate(row):
        result = worker(arm, data | dict(warmup=warmup))
        out["samples"][arm] = {k: result.pop(k) for k in fields(arm)} | dict(position=position)
        if warmup:
            out["results"][arm] = result
            if arm in OWN:
                out["work"][arm] = result.pop("work")
        out["stamps"][arm] = canonical_hash(result)
    out["load"].append(_load())
    return out


def validate(rows):
    """Refuse a sample set that is incomplete, reordered, reused or not a set of cold processes."""
    plan = schedule()
    require(len(rows) == len(plan), "Missing rotation")
    seen = set()
    for i, (row, order) in enumerate(zip(rows, plan, strict=True)):
        tables = {"samples", "stamps"} if i else {"samples", "stamps", "results"}
        require(
            row.keys() == {"load", *tables} | (set() if i else {"work"})
            and all(row[k].keys() == set(ARMS) for k in tables)
            and row["stamps"] == rows[0]["stamps"],
            f"Rotation {i}: missing arm or changed decision",
        )
        require(
            len(row["load"]) == 2
            and all(
                valid(x["time_ns"])
                and len(x["load"]) == 3
                and all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in x["load"])
                for x in row["load"]
            ),
            f"Rotation {i}: no host context",
        )
        for position, arm in enumerate(order):
            s = row["samples"][arm]
            require(
                s.keys() == {"position", *fields(arm)}
                and type(s["position"]) is int
                and s["position"] == position
                and all(valid(s[k]) for k in fields(arm))
                and s["pid"] not in seen,
                f"Rotation {i}: invalid sample of {arm}",
            )
            seen.add(s["pid"])
            require(
                arm == "shipped"
                or s["verified_peak"] >= s["peak"]
                and s["end_to_end_ns"] >= s["ns"] + s["verification_ns"] + s["signature_ns"],
                f"Rotation {i}: inconsistent interval of {arm}",
            )
    require(
        rows[0]["work"].keys() == set(OWN)
        and rows[0]["stamps"] == {a: canonical_hash(r) for a, r in rows[0]["results"].items()},
        "Detached warm-up",
    )


def crowded(load, processors):
    """More runnable work than half of the processors would disturb a one-process benchmark."""
    return load > processors / 2


def assess(cases, processors):
    """Apply the unchanged limits to raw integers. Only displayed values are rounded."""
    require(cases.keys() == LIMITS.keys(), "Different workload set")
    results = {}
    for cid, limit in LIMITS.items():
        rows = cases[cid]
        validate(rows)
        samples = {arm: [r["samples"][arm] for r in rows[1:]] for arm in ARMS}
        latency = {arm: sorted(s["ns"] for s in v) for arm, v in samples.items()}
        peaks = {arm: max(s["peak"] for s in v) for arm, v in samples.items()}
        twice = {arm: v[ROTATIONS - 1] + v[ROTATIONS] for arm, v in latency.items()}
        checks = {
            arm: dict(
                time=time_pass(twice["combined"], twice[arm], limit),
                memory=peaks["combined"] <= peaks[arm] + EXTRA_PEAK,
            )
            for arm in REFERENCES
        }
        first = rows[0]["results"]
        verified = all(first[arm]["verdicts"].keys() <= {"accepted"} for arm in NEW)
        loads = [x["load"][0] for r in rows for x in r["load"]]
        results[cid] = dict(
            limit_percent=limit,
            checks=checks,
            within_limits=all(all(c.values()) for c in checks.values()),
            verified=verified,
            passed=verified and all(all(c.values()) for c in checks.values()),
            latency_ns={arm: _stats(v) for arm, v in latency.items()},
            first_ns={arm: s["ns"] for arm, s in rows[0]["samples"].items()},
            overhead_percent={a: 100 * (twice["combined"] / twice[a] - 1) for a in REFERENCES},
            peak_bytes=peaks,
            delta_bytes={arm: peaks["combined"] - peaks[arm] for arm in REFERENCES},
            stages={
                arm: {
                    k: _stats(s[k] for s in samples[arm])
                    for k in fields(arm)
                    if k not in ("ns", "peak", "pid")
                }
                for arm in ARMS
            },
            decisions={arm: first[arm] for arm in OWN},
            work=rows[0]["work"],
            load=dict(maximum=max(loads), crowded=crowded(max(loads), processors)),
        )
    return results


# Phase


def snapshots(data):
    return {side: data["request"][side]["files"] for side in SIDES}


def freeze(folder, work):
    from scripts import phase_manifest
    from scripts.operation_contract import VERSION as grammar

    order = [f"{cid}/{i:02}" for cid in work for i in range(len(schedule()))]
    plan = dict(
        phase=VERSION,
        grammar=grammar,
        order=order,
        entries=["scripts.benchmark_operation"],
        inputs=list(PINS),
        sources={name: snapshots(work[name.partition("/")[0]]) for name in order},
        overlap={},
        reviews=[],
        settings=dict(
            processors=os.cpu_count(),
            bytecode="one private cache for all arms, filled by the validating processes",
            workloads={
                cid: {k: w[k] for k in ("opts", "metadata", "settings")} for cid, w in work.items()
            },
        ),
        resources=dict(increase_percent=LIMITS, extra_peak_bytes=EXTRA_PEAK),
        scoring=dict(
            candidate="combined",
            references=REFERENCES,
            schedule=schedule(),
            rule="median time and maximum peak against every reference, all samples kept",
        ),
    )
    return phase_manifest.freeze(folder, plan, ROOT)


def run(folder):
    """The first official observation. It does not start where it could not count."""
    from scripts import phase_manifest

    processors, load = os.cpu_count(), os.getloadavg()[0]
    require(not crowded(load, processors), f"Busy host: load {load:.1f}, {processors} processors")
    require(checkers() is not None, "A blind checker is missing, so no claim could count")
    wanted = expected()
    work = dict(workloads())
    freeze(folder, work)
    attempt = phase_manifest.reserve(folder, root=ROOT)
    with bytecode():
        for cid, data in work.items():
            for i, row in enumerate(schedule()):
                seen = rotation(data, row, warmup=not i)
                phase_manifest.record(attempt, f"{cid}/{i:02}", seen, snapshots(data))
                if not i:
                    compare(data, seen["results"], wanted[cid])
                print(cid, i, "of", 2 * ROTATIONS, file=sys.stderr, flush=True)
    return summary(folder)[0]


def summary(folder):
    """Return (report, raw rows per workload) of one complete and unchanged phase."""
    from scripts import phase_manifest

    seen = phase_manifest.verify(folder, ROOT)
    manifest, _ = phase_manifest.load(folder)
    require(
        manifest["phase"] == VERSION
        and manifest["interpreter"]["hash_seed"] == "11"
        and manifest["resources"] == dict(increase_percent=LIMITS, extra_peak_bytes=EXTRA_PEAK)
        and manifest["scoring"]["schedule"] == [list(row) for row in schedule()],
        "Different protocol",
    )
    cases = {cid: [] for cid in LIMITS}
    for name, row in seen["cases"].items():
        cases[name.partition("/")[0]].append(row)
    results = assess(cases, manifest["settings"]["processors"])
    return dict(
        {k: seen[k] for k in ("phase", "manifest", "attempt", "first", "reasons", "head")},
        cases=results,
        passed=all(r["passed"] for r in results.values()),
    ), cases


def verify(folder):
    """Recompute the summary, then repeat one validating process per arm of this study."""
    report, cases = summary(folder)
    wanted = expected()
    for cid, data in workloads():
        first = cases[cid][0]
        compare(data, first["results"], wanted[cid])
        for arm in OWN:
            again = worker(arm, data | dict(warmup=True))
            require(again["work"] == first["work"][arm], f"Work differs: {cid} {arm}")
            body = {k: v for k, v in again.items() if k not in (*fields(arm), "work")}
            require(body == first["results"][arm], f"Cold replay differs: {cid} {arm}")
    return report


def smoke(names):
    """One warm-up and one timed row per workload. Shows that it runs, says nothing about limits.

    Prints every workload as soon as it is done.
    """
    wanted, names = expected(), names or tuple(LIMITS)
    for cid, data in workloads(names):
        with bytecode():
            rows = [rotation(data, ARMS, warmup=True), rotation(data, ARMS[::-1], warmup=False)]
        compare(data, rows[0]["results"], wanted[cid])
        require(rows[0]["stamps"] == rows[1]["stamps"], "Changed decision")
        seen = dict(
            load=[x["load"][0] for r in rows for x in r["load"]],
            samples=[r["samples"] for r in rows],
            decisions={arm: rows[0]["results"][arm] for arm in OWN},
            work=rows[0]["work"],
        )
        print(json.dumps({cid: seen}, sort_keys=True), flush=True)
    return dict(phase="smoke, not a measurement", cases=list(names))


def table(report):
    """Markdown rows for a reader. The exact integers stay in the journal."""

    def ms(ns):
        return f"{ns / 1e6:,.1f}"

    def mib(n):
        return f"{n / 2**20:,.1f}"

    lines = [
        "| Workload | Against | Reference ms | Combined ms | Change | Limit | Extra MiB | Result |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for cid, r in report["cases"].items():
        for arm in REFERENCES:
            ok = all(r["checks"][arm].values())
            lines.append(
                f"| {cid} | {arm} | {ms(r['latency_ns'][arm]['median'])} "
                f"| {ms(r['latency_ns']['combined']['median'])} "
                f"| {r['overhead_percent'][arm]:+.1f}% | +{r['limit_percent']}% "
                f"| {mib(r['delta_bytes'][arm])} | {'pass' if ok else 'FAIL'} |"
            )
    lines += [
        "",
        "| Workload | Arm | Median ms | p90 | p95 | Maximum | Peak MiB | Checks ms | Report KB |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cid, r in report["cases"].items():
        for arm in ARMS:
            t = r["latency_ns"][arm]
            checks = r["stages"][arm].get("verification_ns")
            size = r["decisions"].get(arm, {}).get("report_bytes")
            lines.append(
                f"| {cid} | {arm} | {ms(t['median'])} | {ms(t['p90'])} | {ms(t['p95'])} "
                f"| {ms(t['maximum'])} | {mib(r['peak_bytes'][arm])} "
                f"| {ms(checks['median']) if checks else '-'} "
                f"| {f'{size / 1000:,.1f}' if size else '-'} |"
            )
    lines += [
        "",
        "| Workload | Arm | Tests tried | Parses | Scripts | Nodes | Proofs | Outcomes |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for cid, r in report["cases"].items():
        for arm in NEW:
            w = r["work"][arm]
            cells = [
                ", ".join(f"{k} {n}" for k, n in sorted(w[key].items())) or "none"
                for key in ("proofs", "outcomes")
            ]
            lines.append(
                f"| {cid} | {arm} | {w['tried']} "
                f"| {w['inherited']['parses']} + {w['operation']['parses']} "
                f"| {w['operation'].get('scripts', 0):,} | {w['operation'].get('nodes', 0):,} "
                f"| {cells[0]} | {cells[1]} |"
            )
    return "\n".join(lines)


# Profile


class Clock:
    """Processor time per stage. A nested stage takes its time away from the one around it."""

    def __init__(self, now=process_time_ns):
        self.now, self.spent, self.calls, self.open = now, Counter(), Counter(), []
        self.mark = now()

    def turn(self):
        now = self.now()
        if self.open:
            self.spent[self.open[-1]] += now - self.mark
        self.mark = now

    @contextmanager
    def stage(self, name):
        self.turn()
        self.open.append(name)
        self.calls[name] += 1
        try:
            yield
        finally:
            self.turn()
            self.open.pop()

    def wrap(self, name, fn):
        def inner(*args, **kwargs):
            with self.stage(name):
                return fn(*args, **kwargs)

        return inner


@contextmanager
def staged(clock):
    """Attribute the engine's time without changing it. All hooks are removed afterwards."""
    from scripts import operation_arms, operation_bypass, operation_engine, operation_harness

    repeats = Counter()
    seen = set()
    delivery, run = operation_harness.Delivery, operation_engine.Run
    trace, collect, choose = operation_harness.trace, delivery.collect, run.choose
    prefix = [0, 0]

    def tracing(*args, **kwargs):
        prefix[:] = 0, 0
        out = trace(*args, **kwargs)
        repeats["scripts"] += 1
        repeats["nodes"] += out.steps
        repeats["branch nodes"] += max(prefix[1] - prefix[0], 0)
        return out

    def collecting(self):
        """Initialize what the runner loads. Only the first time per file and mode is needed."""
        live = self.run
        key = id(live.world), self.path, live.wary, live.blind, frozenset(self.stale)
        start, steps = clock.now(), live.steps
        try:
            with clock.stage("startup"):
                return collect(self)
        finally:
            spent, prefix[0] = clock.now() - start, live.steps
            kind = "again" if key in seen else "first"
            seen.add(key)
            repeats[f"startup {kind} ns"] += spent
            repeats[f"startup {kind} nodes"] += live.steps - steps
            repeats[f"startup {kind}"] += 1

    def choosing(self, why):
        if len(self.taken) < len(self.script):
            prefix[1] = self.steps
        return choose(self, why)

    hooks = [
        (ast, "parse", clock.wrap("parsing", ast.parse)),
        (operation_harness, "align", clock.wrap("alignment", operation_harness.align)),
        (operation_harness, "World", clock.wrap("ownership", operation_harness.World)),
        (operation_bypass, "names", clock.wrap("ownership", operation_bypass.names)),
        (operation_bypass, "leak", clock.wrap("callbacks", operation_bypass.leak)),
        (operation_arms, "prove", clock.wrap("reach search", operation_arms.prove)),
        (operation_arms, "clear", clock.wrap("avoidance search", operation_arms.clear)),
        *[
            (operation_arms, name, clock.wrap("records", getattr(operation_arms, name)))
            for name in ("reach", "avoid", "digest", "mechanism")
        ],
        (operation_harness, "trace", tracing),
        (operation_bypass, "trace", tracing),
        (delivery, "collect", collecting),
        (run, "choose", choosing),
    ]
    saved = [(owner, name, getattr(owner, name)) for owner, name, _ in hooks]
    for owner, name, value in hooks:
        setattr(owner, name, value)
    try:
        yield repeats
    finally:
        for owner, name, value in saved:
            setattr(owner, name, value)


def dissect(data):
    """Stages of one historical case in a new process. Labels enter after the decisions."""
    from scripts.saferunner_metrics import score
    from scripts.transfer_scores import LIMITS as cuts
    from scripts.transfer_scores import POOLS

    checks = checkers()
    clock = Clock()
    start = perf_counter_ns()
    with clock.stage("loading"):
        pair = AnalysisRequest.model_validate(data["request"])
        files = pair.base.files, pair.head.files
    given = data["given"]
    with staged(clock) as repeats, clock.stage("decisions"):
        claims = propose(files, given, "combined")
        answer = settle(given, claims)
    with clock.stage("checking"):
        sound, verdicts = audit(files, claims, checks)
    orders = dict(
        before=given["parent"],
        proposed=answer["orders"]["combined"],
        after=settle(given, sound)["orders"]["combined"],
    )
    known = dict.fromkeys(set().union(*orders.values()), VERSION)
    study = dict(
        labels=data["labels"],
        direct=given["direct"],
        orders=orders,
        categories=dict.fromkeys(orders, known),
    )
    # A workload without labels has nothing to score, and its row then lacks the stage.
    if data["labels"] is not None:
        with clock.stage("scoring"):
            for pool in POOLS:
                for cut in cuts:
                    for arm in orders:
                        score(study, arm, pool, cut)
    records = [c["record"] for c in claims.values() if c["record"]]
    with clock.stage("serialization"):
        size = len(serialize(dict(queue=orders["after"], records=records)))
    wall, rss = perf_counter_ns() - start, peak()
    # An error in a hook would only appear as an open obligation, so compare with a plain run.
    require(claims == propose(files, given, "combined"), "The profile changed a decision")
    return dict(
        stages={k: dict(ns=v, calls=clock.calls[k]) for k, v in clock.spent.items()},
        wall_ns=wall,
        peak=rss,
        repeats=dict(repeats),
        records=len(records),
        outcomes=dict(Counter(answer["outcomes"][sid]["outcome"] for sid in claims)),
        verdicts=verdicts,
        report_bytes=size,
        source_bytes=sum(len(t.encode()) for f in files for t in f.values()),
        tried=len(claims),
    )


def live(names):
    """Release workloads outside the study: no labels, and the queue comes from the live chain."""
    from scripts import meridian_runtime

    load()
    wanted, start = expected(), process_time_ns()
    for cid, work in workloads():
        request = work["request"]
        require(canonical_hash(request) == wanted[cid]["input_sha256"], "Changed workload")
        spent = process_time_ns() - start
        if cid in names:
            engine = meridian_runtime.Experiment(work["metadata"], cold=True)
            chain = inherited(engine, AnalysisRequest.model_validate(request), work["opts"])
            given = facts(chain["case"], chain["tests"], chain["queue"], work["settings"])
            yield cid, dict(request=request, labels=None, given=given), spent
        start = process_time_ns()


def studied(names):
    """Authenticated snapshots, the saved milestone 94 queue and the draft labels of each case.

    Yields (case, input, processor time for reading and authenticating it).
    """
    from itertools import chain

    from scripts import (
        atlas_inputs,
        evaluate_meridian,
        meridian_inputs,
        meridian_screen,
        semantic_inputs,
    )

    frozen = evaluate_meridian.load()["cases"]
    policy_study.m.entire(frozen, ROOT / "datasets/lifecycle-flow-v1")
    study = json.loads(pinned()[STUDY])["cases"]
    left = set(names) & study.keys()
    others = tuple(sorted(set(names) - left))
    require(set(others) <= LIMITS.keys(), f"Unknown cases {sorted(set(others) - LIMITS.keys())}")
    if others:
        yield from live(others)
    items = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
    while left:
        start = process_time_ns()
        item, _, _ = next(items)
        cid = item[0]
        if cid not in left:
            continue
        left.remove(cid)
        case, saved = frozen[cid], study[cid]
        pair = atlas_inputs.source_identity(item, case, False)
        spent = process_time_ns() - start
        queue = saved["retained"] + sorted(saved["claims"])
        given = facts(case, case["labels"], queue, dict.fromkeys(SIDES))
        yield (
            cid,
            dict(request=pair.model_dump(mode="json"), labels=case["labels"], given=given),
            spent,
        )


def profile(names):
    """Print the stages of every case as soon as they are known, then the shares of the sum."""
    total, repeats = Counter(), Counter()
    for cid, data, spent in studied(names or HEAVY):
        with bytecode():
            row = spawn(["dissect"], data)
        row["stages"]["loading"]["ns"] += spent
        print(json.dumps({cid: row}, sort_keys=True), flush=True)
        total.update({k: v["ns"] for k, v in row["stages"].items()})
        repeats.update(row["repeats"])
    whole = sum(total.values())
    return dict(
        seconds={k: round(v / 1e9, 3) for k, v in total.most_common()},
        share={k: round(100 * v / whole, 1) for k, v in total.most_common()},
        repeats=dict(repeats),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "verify", "smoke", "profile", "trial", "dissect"))
    parser.add_argument("names", nargs="*", help="A phase folder, workloads or cases")
    args = parser.parse_args()
    require(
        os.environ.get("PYTHONHASHSEED") == "11" and sys.version_info[:2] == (3, 12),
        "Use Python 3.12 and hash seed 11",
    )
    if args.action in ("run", "verify"):
        require(len(args.names) == 1, "Name one folder")
        folder = Path(args.names[0]).absolute()
        report = run(folder) if args.action == "run" else verify(folder)
        print(table(report), file=sys.stderr)
    elif args.action == "trial":
        report = trial(args.names[0], json.load(sys.stdin))
    elif args.action == "dissect":
        report = dissect(json.load(sys.stdin))
    else:
        report = smoke(args.names) if args.action == "smoke" else profile(args.names)
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    raise SystemExit(0 if report.get("passed", True) else 1)


if __name__ == "__main__":
    main()
