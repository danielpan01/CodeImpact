"""Single-use prediction journal, replay and scoring on the source-only Relay panel."""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import (
    evaluate_metaclass_flow as meta,
)
from scripts import (
    operation_arms,
    phase_manifest,
    recount_relay,
    relay_metrics,
    semantic_inputs,
    vantage_arms,
)
from scripts import (
    relay_fresh_screen as screen,
)
from scripts.compass_fresh import exclusive, pin, review, sha
from scripts.relay_equivalence import OUT, ROOT
from scripts.scope_study import checked, serialize

DATA = ROOT / "datasets/relay-fresh-v1"
FIRST = DATA / "first"
FREEZE = DATA / "freeze.json"
RECEIPT = DATA / "receipt.json"
VERSION = "relay-prospective-v1"


def inputs():
    _, notes, _, _ = screen.checked()
    alternate = json.loads((DATA / "second.json").read_bytes())
    require(
        alternate["blind_sha256"] == screen.BLIND
        and alternate["status"] == "draft"
        and alternate["human_review"] == "pending"
        and alternate["cases"].keys() == notes.keys(),
        "Detached alternate review",
    )
    frames = {}
    for cid, note in sorted(notes.items()):
        pack = screen.blind_pack(cid)
        another = alternate["cases"][cid]
        review(pack["tests"], another)
        frames[cid] = dict(
            family=pack["case"]["repository"],
            identity=pack["identity"],
            stratum=note["population"],
            mechanism=note["kind"],
            direct=sorted(s for s, r in pack["tests"].items() if r["direct_edit"]),
            labels={
                name: {s: r["label"] for s, r in rows.items()}
                for name, rows in (("first", note["labels"]), ("second", another))
            },
        )
    require(len({x["family"] for x in frames.values()}) == len(frames), "Repeated project")
    return frames


def manifest():
    entries = [
        "scripts." + k
        for k in (
            "relay_live",
            "relay_prospective",
            "relay_metrics",
            "recount_relay",
            "relay_equivalence",
            "relay_fresh_screen",
            "relay_fresh_capture",
            "relay_fresh_objects",
            "relay_release",
        )
    ]
    modules, packages = phase_manifest.closure(ROOT, entries)
    paths = [Path(p) for p in modules]
    paths.extend(
        Path(p)
        for p in (
            "requirements-dev.lock",
            "requirements-check.lock",
            "datasets/relay-v1/PLAN.md",
            "datasets/relay-fresh-v1/second.json",
            "datasets/compass-v1/receipt.json",
            "datasets/proof-obligations-v1/receipt.json",
            "datasets/compass-fresh-v1/replay-31216.json",
        )
    )
    paths.extend(p.relative_to(ROOT) for p in (DATA / "screen").iterdir() if p.is_file())
    return dict(
        version=VERSION,
        files=pin(ROOT, paths),
        packages=packages,
        python=list(sys.version_info[:2]),
        order=sorted(screen.blind_cases()),
        settings=sha(serialize(semantic_inputs.settings())),
        source=screen.SEAL,
        blind=screen.BLIND,
        cold=True,
        seed=11,
        timeout=1200,
        engine="scripts.relay_live.predict",
        release=dict(extra_peak_mib=12, aioretry_policy=25, riprova_timeout=20, traitlets=10),
        scoring=dict(
            unit="definition",
            pools=["whole", "unchanged", "edited"],
            cuts=[1, 3, 5, 10, "all"],
            draft="first",
            comparison="combined vs compass",
            primary="unchanged, uncapped",
            uncertainty="outside classified rates, consumes slots",
            bootstrap=[105, 2000],
        ),
    )


def trial(files, reverse=False):
    cmd = [sys.executable, "-m", "scripts.relay_live"] + ["--reverse"] * reverse
    try:
        child = subprocess.run(
            cmd,
            cwd=ROOT,
            input=serialize(files),
            capture_output=True,
            check=False,
            timeout=1200,
            env=os.environ | dict(PYTHONHASHSEED="73" if reverse else "11"),
        )
    except subprocess.TimeoutExpired:
        return dict(error="worker timeout")
    if child.returncode:
        return dict(error=f"worker failed ({child.returncode})", diagnostic_sha=sha(child.stderr))
    try:
        result = json.loads(child.stdout)
        stages = result["timing"]
        expected = {
            "total",
            "ordinary",
            "optimized",
            "through_operation",
            "through_compass_remaining",
            "relay",
        }
        require(
            "total" in stages
            and stages.keys() <= expected
            and ("error" in result or stages.keys() == expected)
            and all(
                row.keys() == {"ns", "cpu_ns", "peak_bytes"}
                and all(type(v) is int and v >= 0 for v in row.values())
                for row in stages.values()
            ),
            "Missing resource counters",
        )
        if "error" in result:
            require("answer" not in result and isinstance(result["error"], str), "Mixed response")
        else:
            row = result["answer"]["relay"]
            require(
                result["answer"]["parent"]["decisions"] == row["prior"]
                and recount_relay.check_orders(row),
                "Bad worker decisions",
            )
        return result
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        return dict(error="invalid worker response", diagnostic_sha=sha(child.stdout))


def independent(files, result):
    parent = result["answer"]["parent"]
    trail = parent["baseline"]["trail"][vantage_arms.OPERATION]
    source = trail["source"]
    config = {
        side: operation_arms.captured(files[side], files["capture"], side)
        for side in ("base", "head")
    }
    context = meta.Change(
        "relay",
        files["base"],
        files["head"],
        dict(settings=config, parent=source["order"], withdrawn=trail["withdrawn"]),
        source,
        meta.journal(trail),
        {},
    )
    recount_relay.audit(
        context,
        result["answer"]["relay"],
        parent["decisions"],
        parent["metaclass"].get("claims", {}),
        None,
    )


def timings(samples):
    totals = {}
    for obs in samples:
        for key, t in obs.get("timing", {}).items():
            stage = totals.setdefault(key, dict(samples=0, ns=0, cpu_ns=0, peak_bytes=0))
            stage["samples"] += 1
            stage["cpu_ns"] += t["cpu_ns"]
            stage["ns"] += t["ns"]
            stage["peak_bytes"] = max(stage["peak_bytes"], t["peak_bytes"])
    return totals


def inventory(frames, members, draft):
    totals = {"edited": Counter(), "unchanged": Counter()}
    for cid in members:
        info = frames[cid]
        for sid, label in info["labels"][draft].items():
            totals["edited" if sid in info.get("direct", []) else "unchanged"][label] += 1
    return totals


def relation(target, sites):
    """Join only after inference. A descendant is not the nominated statement."""
    exact = True
    for key, t in target.items():
        s = sites[key]
        if s["owner"] != t["path"] + "::" + t["owner"]:
            return "different"
        if (s["span"], s["node"], s["syntax"]) != (t["coordinates"], t["kind"], t["syntax"]):
            exact = False
    return "exact" if exact else "related"


def score(frames, observations):
    valid = {}
    errors = {}
    dissent = {}
    attribution = {}
    for cid, info in frames.items():
        obs = observations[cid]
        dissent[cid] = [
            s
            for s, v in sorted(info["labels"]["first"].items())
            if info["labels"]["second"][s] != v
        ]
        if "error" in obs:
            errors[cid] = obs["error"]
            continue
        row = obs["answer"]["relay"]
        require(
            row["prior"] == obs["answer"]["parent"]["decisions"]
            and recount_relay.check_orders(row),
            "Detached shadow comparison",
        )
        require(sorted(row["prior"]["direct"]) == info["direct"], "Direct classification drift")
        valid[cid] = row
        attribution[cid] = {
            sid: (
                [relation(info["identity"], a) for a in x["record"]["arrivals"]]
                if x["verified"]
                else [x["record"]["finding"]]
            )
            for sid, x in row["identities"].items()
        }

    groups = {"pooled": sorted(frames)}
    for stratum in screen.relay_fresh_capture.LIMITS:
        groups["stratum/relay-" + stratum] = []
    for field in ("stratum", "mechanism", "family"):
        for cid, info in sorted(frames.items()):
            groups.setdefault(field + "/" + info[field], []).append(cid)
    summaries = {}
    for name, members in sorted(groups.items()):
        rows = {k: valid[k] for k in members if k in valid}
        summary = summaries[name] = dict(
            members=members,
            failed=[k for k in members if k in errors],
            completed=sorted(rows),
            inventory={d: inventory(frames, members, d) for d in ("first", "second")},
            timing=timings(observations[k] for k in members),
        )
        if not rows:
            continue
        for draft in ("first", "second"):
            summary[draft] = relay_metrics.compare(
                rows, frames, draft, intervals=name == "pooled" or name.startswith("stratum/")
            )
    return dict(
        version=VERSION,
        completed=len(valid),
        failures=errors,
        disagreements=dissent,
        attribution=attribution,
        groups=summaries,
    )


def measure(mode):
    frames = inputs()
    signature = serialize(manifest())
    if mode == "freeze":
        require(not FIRST.exists() and not RECEIPT.exists(), "Already measured")
        exclusive(FREEZE, signature)
        print("frozen", sha(signature))
        return
    require(signature == FREEZE.read_bytes(), "Frozen inputs differ")
    require(sorted(frames) == sorted(screen.blind_cases()), "Panel inventory mismatch")
    if mode == "first":
        FIRST.mkdir()
    if mode == "resume":
        require(FIRST.is_dir() and not RECEIPT.exists(), "Already sealed or missing journal")
    if mode not in ("first", "resume"):
        sealed = json.loads(RECEIPT.read_bytes())
        require(sealed["freeze"] == sha(signature), "Invalid freeze")
        require(set(sealed["first"]) == {k + ".json" for k in frames}, "Observation set drift")
    seen = {}
    for cid in frames:
        path = FIRST / (cid + ".json")
        files = vantage_arms.source(screen.blind_pack(cid)["case"])
        start = FIRST / (cid + ".started")
        if mode in ("verify", "recount"):
            require(
                start.read_bytes()
                == serialize(dict(freeze=sha(signature), source=sha(serialize(files)))),
                "Invalid reservation",
            )
        if mode in ("first", "resume"):
            ticket = FIRST / (cid + ".started")
            if not path.exists():
                if ticket.exists():
                    raw = dict(error="interrupted after reservation")
                else:
                    exclusive(
                        ticket, serialize(dict(freeze=sha(signature), source=sha(serialize(files))))
                    )
                    raw = trial(files)
                exclusive(path, serialize(raw))
            require(
                ticket.read_bytes()
                == serialize(dict(freeze=sha(signature), source=sha(serialize(files)))),
                "Invalid reservation",
            )
            seen[cid] = json.loads(path.read_bytes())
        else:
            seen[cid] = json.loads(checked(FIRST, path.name, sealed["first"][path.name]))
            if mode == "verify" and "error" not in seen[cid]:
                live = trial(files, True)
                old = dict(seen[cid])
                for response in (old, live):
                    response.pop("timing", None)
                require(serialize(old) == serialize(live), cid + " replay drift")
        if "error" not in seen[cid]:
            independent(files, seen[cid])
        print(cid, seen[cid].get("error", "complete"), flush=True)
    if mode in ("first", "resume"):
        require(serialize(manifest()) == signature, "Inputs changed during measurement")
    require(
        {p.name for p in FIRST.iterdir()}
        == {cid + suffix for cid in frames for suffix in (".json", ".started")},
        "Unexpected observation inventory",
    )
    summary = score(frames, seen)
    receipt = serialize(
        dict(
            first=pin(FIRST, [k + ".json" for k in frames]),
            freeze=sha(signature),
            scores=sha(serialize(summary)),
            version=VERSION,
        )
    )
    for group in summary["groups"].values():
        rows = {
            cid: seen[cid]["answer"]["relay"] for cid in group["members"] if "answer" in seen[cid]
        }
        if rows:
            for draft in ("first", "second"):
                recount_relay.recount(rows, frames, group[draft], draft)
    if mode in ("first", "resume"):
        exclusive(RECEIPT, receipt)
    require(RECEIPT.read_bytes() == receipt, "Receipt drift")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "prospective.json").write_bytes(serialize(summary))
    print(summary["completed"], summary["failures"], sha(receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["freeze", "first", "resume", "recount", "verify"])
    measure(parser.parse_args().mode)
