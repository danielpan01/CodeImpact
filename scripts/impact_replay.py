"""Paired offline comparisons. No annotations are passed to the engine or ranker."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import http_dispatch as engine
from scripts import http_response_controls, impact_metrics, impact_sources
from scripts.evaluate_annotation_impact import source_records
from scripts.impact_audit import DATA, budget, first, history, result, transfer, transfer_corpus
from scripts.transfer_replay import run_case
from scripts.transfer_scores import LIMITS, POOLS, delta

A_FIRST = "e89e0d0d82aa12a3ec5277ca12449b8232205395b765914e0f0fddd1bfe544af"
ARM = {"transfer": "successor"}
TAGS = {
    "constructor": {"setup"},
    "response": {"response"},
    "exits": {"ledger"},
    "ranking": set(),
    "dependency": {"setup", "response", "ledger"},
}
TAGS["combined"] = TAGS["dependency"]


def controls():
    for name, (pair, labels, meta) in http_response_controls.examples().items():
        yield ("response-" + name, "response-control", pair, source_records(pair, labels), meta)


def sources(stage, opts):
    if stage == "history":
        original = first()["cases"]
        for item in history(opts):
            case = original[item[0]]
            yield item, case["repository"], case["population"], case
    elif stage == "controls":
        for item in controls():
            yield item, "response examples", item[1], None
    else:
        rows, _ = impact_sources.sample(stage, opts)
        earlier = {}
        if stage == "a":
            require(budget.file_hash(DATA / "stage-a-first.json") == A_FIRST, "Stage A pin drift")
            earlier = budget.read(DATA, "stage-a-first.json")["cases"]
            require(rows.keys() == earlier.keys(), "Stage A changed")
        for item, repo, _ in rows.values():
            yield item, repo, "stage-" + stage, earlier.get(item[0])


def arm(data, name):
    return result(data, ARM.get(name, name))


def reference_rows(item, opts, implementation, repo, original, cold):
    if original is None or cold:
        data = run_case(item, opts, implementation, repo, arms=("successor",))
        if original is None:
            if item[1] == "fresh":
                data["trace"] = budget.read(DATA / "screen/group-b", item[0] + ".json")["trace"]
            return data
        for name in impact_metrics.REFERENCES:
            require(
                arm(data, name) == arm(original, name),
                "Cold reference drift " + item[0] + " " + name,
            )
    return original


def ablate(run, baseline, holdout):
    """Each slice is a projection of independent, read-only facts on a single parent."""
    raw = run.previous
    prior = arm(baseline, "transfer")
    require(
        budget.stable_digest(raw) == prior["report_sha256"]
        and engine.witnesses(raw) == prior["witnesses"],
        "Transfer report drift",
    )
    orders = {
        n: arm(baseline, n)["pools"]["whole_head"]["all"]["picks"]
        for n in impact_metrics.REFERENCES
    }
    updates = {}
    extra = {}
    digests = {}
    for name in ("combined",) if holdout else TAGS:
        tags = TAGS[name]
        setup = run.setup if "setup" in tags else {}
        response = run.response if "response" in tags else {}
        exits = run.ledger if "ledger" in tags else {}
        if name in ("dependency", "combined"):
            report = run.report
        else:
            report, _ = engine.changes(raw, setup, response, exits)
        witnesses = engine.witnesses(report)
        diff = {s: w for s, w in witnesses.items() if prior["witnesses"].get(s) != w}
        removed = sorted(prior["witnesses"].keys() - witnesses.keys())
        require(
            removed == sorted(s for s, r in exits.items() if r["withheld"]),
            "Removal without exit proof",
        )
        if diff or removed:
            updates[name] = dict(changed=diff, removed=removed)
        if diff:
            edges = {k for w in diff.values() for k in w["evidence_edges"]}
            for e in report.edges:
                if e.id in edges:
                    edge = e.model_dump(mode="json")
                    require(extra.setdefault(e.id, edge) == edge, "Inconsistent overlay")
            require(edges <= extra.keys(), "Unverified path")
        digests[name] = (
            budget.stable_digest(report) if report is not raw else prior["report_sha256"]
        )
        orders[name] = impact_metrics.order(
            witnesses, run.parent.proof | setup, response, rank=name in {"combined", "ranking"}
        )
    require(orders["combined"] == run.order, "Order drift")
    weaker = []
    current = engine.witnesses(run.report)
    for name in impact_metrics.REFERENCES:
        for sid, row in arm(baseline, name)["witnesses"].items():
            if (
                row["kind"] in ("resolved", "direct")
                and sid in current
                and current[sid]["kind"] not in ("resolved", "direct")
            ):
                weaker.append([name, sid])
    return dict(
        orders=orders,
        updates=updates,
        edges=extra,
        report_sha256=digests,
        setup=run.setup,
        response=run.response,
        ledger=run.ledger,
        weaker=sorted(weaker),
        unsupported=run.unsupported,
    )


def comparisons(case):
    """Sparse deltas. Exact picks are prefixes of the immutable per-arm orders."""
    changes = []
    for pool in POOLS:
        for k in LIMITS:
            after = impact_metrics.score(case, "combined", pool, k)
            for name in impact_metrics.REFERENCES:
                before = impact_metrics.score(case, name, pool, k)
                if before["picks"] != after["picks"]:
                    changes.append(
                        dict(pool=pool, budget=k, reference=name, **delta(before, after))
                    )
    return changes


def measure_case(
    item, repo, population, original, opts, implementation, *, reverse=False, cold=False
):
    cid, _, pair, records, metadata = item
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    baseline = reference_rows(item, opts, implementation, repo, original, cold)
    require(
        baseline["inputs_sha256"] == canonical_hash(pair.model_dump(mode="json"))
        and baseline["repository"] == repo
        and baseline["labels"] == {k: v["label"] or "unclassified" for k, v in records.items()}
        and sorted(s for s, v in records.items() if v["direct_edit"]) == baseline["direct"],
        f"Conflicting case data {cid}",
    )
    run = engine.Experiment(metadata)
    run.analyze(pair, **opts)
    run.validate()
    row = ablate(run, baseline, population == "stage-b")
    row.update(
        population=population,
        repository=repo,
        labels=baseline["labels"],
        direct=baseline["direct"],
        inputs_sha256=baseline["inputs_sha256"],
        source_files=[len(pair.base.files), len(pair.head.files)],
    )
    if original is None:
        row["baseline"] = baseline
    row["comparisons"] = comparisons(row)
    return row


def stage(group, *, reverse=False, cold=False):
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for item, repo, population, original in sources(group, opts):
        require(item[0] not in cases, "Duplicate case")
        cases[item[0]] = measure_case(
            item, repo, population, original, opts, identity, reverse=reverse, cold=cold
        )
    return cases


def annotations(stage):
    if stage == "history":
        return budget.read(DATA, "operations.json")["cases"]
    if stage == "controls":
        return {}
    path = DATA / "screen" / ("group-" + stage)
    return {
        cid: [
            dict(
                operation=r["operation"],
                base=r["base"],
                head=r["head"],
                reach=[r["reaches"]],
                bypass=[r["bypasses"]],
            )
        ]
        for cid, r in budget.read(path, "operations.json")["cases"].items()
    }


def bypassed(case, op, sid, evidence):
    if op["base"] is None and sid in case["ledger"]:
        row = case["ledger"][sid]
        call = row["after"]
        source, lo, hi = op["head"]
        return (
            row["withheld"]
            and source == call["constructor"][0]
            and call["exception"][2] < lo <= hi <= call["constructor"][2]
        )
    if not evidence or evidence["after"]["outcome"] != "bypass":
        return False

    # A return from some loop is insufficient. Link the skipped delay to
    # the very same source-owned dispatch and both reviewed operation sites.
    def same_loop(peer, name, key):
        left, right = evidence[name]["operations"], peer[name]["operations"]
        return (
            op[key]
            and right.get("delay") == op[key]
            and "return" in left
            and all(
                k in left and left[k] == right.get(k)
                for k in ("decision", "loop", "send", "partial", "exhaustion")
            )
        )

    return any(
        same_loop(peer, "before", "base") and same_loop(peer, "after", "head")
        for peer in case["response"].values()
    )


def operations(case, rows):
    """Measure only annotated sites, without transferring a setup hit to a later action."""
    checks = []
    for op in rows:
        for label in ("reach", "bypass"):
            for sid in op[label]:
                require(sid in case["labels"], "Unknown operation subject")
                evidence = case["response"].get(sid) or case["setup"].get(sid)
                reached = bool(evidence) and all(
                    op[k] is None or op[k] in evidence[s]["operations"].values()
                    for k, s in (("base", "before"), ("head", "after"))
                )
                missed = not reached and bypassed(case, op, sid, evidence)
                outcome = "reached" if reached else "bypassed" if missed else "unknown"
                ranks = {}
                for name, order in case["orders"].items():
                    unchanged = [s for s in order if s not in case["direct"]]
                    ranks[name] = [
                        ids.index(sid) + 1 if sid in ids else None for ids in (order, unchanged)
                    ]
                checks.append(
                    dict(
                        test=sid,
                        label=label,
                        proof=outcome,
                        operation=op["operation"],
                        base=op["base"],
                        head=op["head"],
                        ranks=ranks,
                    )
                )
    return checks


def annotated(group, **kwargs):
    cases = stage(group, **kwargs)
    for cid, rows in annotations(group).items():
        cases[cid]["operations"] = operations(cases[cid], rows)
    return cases
