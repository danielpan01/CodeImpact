"""Prospective product study. The default command only recounts the sealed observations."""

import argparse
import json
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import depth_review_check, join_reach, join_reach_check, transfer_metrics
from scripts.evaluate_false_positives import project, stops
from scripts.transfer_panel import (
    DATA,
    ROOT,
    SIDES,
    digest,
    encode,
    exclusive,
    panel,
    read,
    sha,
)
from scripts.transfer_worker import ENGINE

FIRST = DATA / "first"
FREEZE = DATA / "freeze.json"
RECEIPT = DATA / "receipt.json"
WORKER = ROOT / "scripts/transfer_worker.py"


def source(case):
    capture = {k: case[k] for k in ("revisions", "review_data", "license")}
    return {s: case["inputs"][s]["files"] for s in SIDES} | {"capture": capture}


def worker(engine, action, files):
    require(action in ("dependencies", "first", "reverse"), "Unknown worker action")
    env = {k: v for k, v in os.environ.items() if k in {"PATH", "LANG", "TMPDIR", "SYSTEMROOT"}}
    env["PYTHONHASHSEED"] = "73" if action == "reverse" else "11"
    try:
        child = subprocess.run(
            [sys.executable, "-B", "-P", str(WORKER), action],
            cwd=engine,
            env=env,
            input=encode(files),
            capture_output=True,
            check=False,
            timeout=1200,
        )
    except subprocess.TimeoutExpired:
        return {"error": "worker timeout"}
    if child.returncode:
        return dict(error="worker failed", diagnostic=sha(child.stderr))
    try:
        return json.loads(child.stdout)
    except ValueError:
        return dict(error="unreadable result", diagnostic=sha(child.stdout))


def extension(pair, answer, obstacles):
    """Run the locked join rule and test the independent withdrawal prerequisites."""
    relay = answer["relay"]
    prior = relay["prior"]
    require(prior == answer["parent"]["decisions"], "Parent drift")
    require(prior["orders"]["combined"] == relay["orders"]["compass"], "Compass order drift")
    parent = relay["orders"]["combined"]
    require(parent == relay["orders"]["compass"] + sorted(relay["delivery"]), "Relay order drift")
    require(not set(parent).intersection(relay["withdrawn"]), "Earlier withdrawal reinstated")
    protected = set(prior["direct"]).union(
        prior["proofs"], prior["reach"], relay["delivery"], prior["vetos"], relay["withdrawn"]
    )
    protected.update(t for t in parent if prior["kinds"].get(t) != "conservative")
    limited = stops(prior | dict(obstacles=obstacles))
    orders = {k: relay["orders"][k] for k in ("shipped", "compass")}
    orders.update(relay=parent)
    claims = join_reach.propose(pair)
    if claims:
        join_reach_check.check(pair, claims)
        require(not claims.keys() & (protected | set(parent)), "Existing decision")
    literal = sorted(s for s, claim in claims.items() if not claim["inputs"]["example"])
    orders["literal"] = parent + literal
    orders["conditional"] = orders["literal"] + sorted(claims.keys() - set(literal))

    # Eligibility is a prerequisite to the independent check. Never replace
    # the original source bounds with a match on a filename or method name.
    keys = tuple(canonical_hash(pair[s]["files"]) for s in SIDES)
    audits = [a for a in depth_review_check.AUDITS.values() if a["pair"] == keys]
    withdrawals = {}
    if limited and audits:
        (audit,) = audits
        frame = dict(
            order=orders["shipped"],
            direct=prior["direct"],
            protected=sorted(protected),
            stops=limited,
            edits=sorted(audit["edits"]),
        )
        report = analyze(AnalysisRequest.model_validate(pair))
        withdrawals = project(pair, report, frame)["withdrawals"]
        require(withdrawals.keys() <= set(parent), "Withdrawal outside parent")
    orders["review"] = [s for s in orders["conditional"] if s not in withdrawals]
    return dict(
        orders=orders,
        direct=prior["direct"],
        protected=sorted(protected),
        depth_stops=limited,
        join_claims=len(claims),
        approved_withdrawals=len(withdrawals),
        audited_pair=bool(audits),
    )


def replay_one(case, raw):
    if "error" in raw:
        require("answer" not in raw and raw["error"], "Mixed or empty error")
        return dict(error=raw["error"])
    pair = case["inputs"]
    row = extension(pair, raw["answer"], raw["obstacles"])
    expected = case["discovery"]["head"]["discovered_ids"]
    require(sorted(expected) == raw["answer"]["relay"]["prior"]["discovered"], "Discovery drift")
    request = AnalysisRequest.model_validate(pair)
    report = analyze(request)
    validate_report(request, report)
    require(
        [r.symbol for r in report.recommendations] == row["orders"]["shipped"],
        "Production order drift",
    )
    return row


def freeze(engine):
    require(not FIRST.exists() and not RECEIPT.exists() and not FREEZE.exists(), "Already reserved")
    notes = panel()
    deps = worker(engine, "dependencies", {})
    require("sources" in deps, "Cannot authenticate Relay dependencies")
    sources = {name: data["sha256"] for name, data in deps["sources"].items()}
    for path in (WORKER, ROOT / "requirements-dev.lock", ROOT / "requirements-check.lock"):
        sources[str(path.relative_to(ROOT))] = digest(path)
    names = ["PROTOCOL.md", "frame.json", "metadata.json", "search.json", "review.json"]
    names.extend(cid + ".json" for cid in notes)
    exclusive(
        FREEZE,
        dict(
            version=1,
            engine=ENGINE,
            python=list(sys.version_info[:3]),
            inputs={name: digest(DATA / name) for name in names},
            order=sorted(notes),
            methods=sources,
            packages=deps["packages"],
            arms=transfer_metrics.ARMS,
            cuts=transfer_metrics.CUTS,
            pools=transfer_metrics.POOLS,
            seeds=[11, 73],
            timeout=1200,
        ),
    )
    print("Frozen", digest(FREEZE))


def validate():
    frozen = read(FREEZE)
    require(
        frozen["engine"] == ENGINE and frozen["python"][:2] == list(sys.version_info[:2]),
        "Engine or Python mismatch",
    )
    require(
        frozen["version"] == 1
        and frozen["seeds"] == [11, 73]
        and frozen["timeout"] == 1200
        and frozen["arms"] == list(transfer_metrics.ARMS)
        and frozen["pools"] == list(transfer_metrics.POOLS)
        and frozen["cuts"] == list(transfer_metrics.CUTS),
        "Scoring settings changed",
    )
    require(
        set(frozen["inputs"])
        == {
            "PROTOCOL.md",
            "frame.json",
            "metadata.json",
            "search.json",
            "review.json",
            *(cid + ".json" for cid in frozen["order"]),
        }
        and {
            "scripts/evaluate_product_transfer.py",
            "scripts/transfer_panel.py",
            "scripts/transfer_worker.py",
            "scripts/transfer_metrics.py",
            "scripts/join_reach.py",
            "scripts/depth_review_check.py",
            "src/codeimpact/analyzer.py",
        }
        <= frozen["methods"].keys(),
        "Incomplete freeze",
    )
    for folder, field in ((ROOT, "methods"), (DATA, "inputs")):
        for name, value in frozen[field].items():
            path = folder / name
            require(
                path.resolve() == path and path.is_relative_to(folder) and digest(path) == value,
                "Frozen file changed: " + name,
            )
    for package, version in frozen["packages"].items():
        if version != "absent":
            require(metadata.version(package) == version, "Package changed: " + package)
    notes = panel()
    require(sorted(notes) == frozen["order"], "Admission order drift")
    return notes


def observe(engine, order, *, resume=False):
    require(not RECEIPT.exists(), "Results already sealed")
    if not resume:
        FIRST.mkdir()
    require(FIRST.is_dir() and not FIRST.is_symlink(), "Missing journal")
    for cid in order:
        files = source(read(DATA / (cid + ".json")))
        result = FIRST / (cid + ".json")
        ticket = FIRST / (cid + ".started")
        seal = dict(freeze=digest(FREEZE), source=sha(encode(files)))
        if ticket.exists():
            require(resume and read(ticket) == seal, "Repeated or detached reservation")
            if not result.exists():
                exclusive(result, dict(error="interrupted after reservation"))
            continue
        require(not result.exists(), "Unreserved observation")
        exclusive(ticket, seal)
        raw = worker(engine, "first", files)
        exclusive(result, raw)
        print(cid, raw.get("error", "observed"), flush=True)


def recount(notes, engine=None):
    order = sorted(notes, reverse=bool(engine))
    records = {}
    require(
        FIRST.is_dir()
        and not FIRST.is_symlink()
        and all(p.is_file() and not p.is_symlink() for p in FIRST.iterdir()),
        "Unsafe journal",
    )
    require(
        {p.name for p in FIRST.iterdir()}
        == {cid + ext for cid in order for ext in (".json", ".started")},
        "Unexpected observation",
    )
    for cid in order:
        case = read(DATA / (cid + ".json"))
        files = source(case)
        require(
            read(FIRST / (cid + ".started"))
            == dict(freeze=digest(FREEZE), source=sha(encode(files))),
            "Detached reservation",
        )
        raw = read(FIRST / (cid + ".json"))
        if engine and "error" not in raw:
            require(raw == worker(engine, "reverse", files), "Cold replay drift: " + cid)
        records[cid] = replay_one(case, raw)
        if "error" not in records[cid]:
            direct = sorted(t for t, v in notes[cid]["labels"].items() if v["direct_edit"])
            require(records[cid]["direct"] == direct, "Direct edits changed")
    return dict(cases=records, groups=transfer_metrics.summarize(records, notes))


def receipt(result):
    return dict(
        freeze=digest(FREEZE),
        journal={p.name: digest(p) for p in FIRST.iterdir()},
        scores=sha(encode(result)),
    )


def demo(result):
    pooled = result["groups"]["pooled"]
    print(
        f"Product transfer • {pooled['completed']}/{pooled['admitted']} projects • unchanged tests"
    )
    print("Order          Hits   Extras  Misses  Uncertain picks")
    for arm in transfer_metrics.ARMS:
        score = pooled["scores"]["unchanged"]["all"][arm]["counts"]
        print(f"{arm:14}{score['tp']:4}{score['fp']:9}{score['fn']:8}{score['uncertain']:10}")
    print("Changed orders against Relay:", len(pooled["changed_orders"]))
    print("Projects with more hits:", len(pooled["recall_wins"]))
    print("Projects with fewer extras:", len(pooled["precision_wins"]))
    print("Source judgments only. Keep the full suite.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "mode",
        nargs="?",
        default="recount",
        choices=("freeze", "first", "resume", "verify", "recount"),
    )
    cli.add_argument("--engine", type=Path, help="Trusted CodeImpact checkout with frozen Relay")
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    if args.mode != "recount" and not args.engine:
        cli.error("Live commands need --engine")
    if args.mode == "freeze":
        freeze(args.engine)
        return
    notes = validate()
    if args.mode in ("recount", "verify"):
        sealed = read(RECEIPT)
        require(
            sealed["freeze"] == digest(FREEZE)
            and sealed["journal"] == {p.name: digest(p) for p in FIRST.iterdir()},
            "Different journal",
        )
    if args.mode in ("first", "resume"):
        observe(args.engine, sorted(notes), resume=args.mode == "resume")
    result = recount(notes, args.engine if args.mode == "verify" else None)
    if args.mode in ("first", "resume"):
        exclusive(RECEIPT, receipt(result))
    require(receipt(result) == read(RECEIPT), "Sealed result drift")
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        demo(result)


if __name__ == "__main__":
    main()
