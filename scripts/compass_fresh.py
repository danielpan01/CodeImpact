"""Freeze and replay the two prospective strata with single-use prediction files."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.scope_study import serialize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets" / "compass-fresh-v1"
FIRST = DATA / "first"
VERSION = "compass-prospective-v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exclusive(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def pin(root, paths):
    result = {}
    for path in sorted(paths):
        name = Path(path)
        require(not name.is_absolute() and ".." not in name.parts, "Untrusted path")
        target = root / name
        require(
            target.is_file()
            and not target.is_symlink()
            and target.resolve().is_relative_to(root.resolve()),
            "Invalid evidence input",
        )
        result[str(name)] = sha(target.read_bytes())
    return result


def review(tests, rows):
    require(rows.keys() == tests.keys(), "Incomplete alternate review")
    for sid, t in tests.items():
        r = rows[sid]
        require(set(r) == {"label", "range", "rationale", "confidence"}, "Wrong review fields")
        lo, hi = t["spans"]["head"]
        require(r["range"] == f"{sid.partition('::')[0]}:{lo}-{hi}", "Detached head span")
        require(
            r["label"] in ("affected", "unaffected", "uncertain")
            and r["confidence"] in ("low", "medium", "high")
            and bool(r["rationale"].strip()),
            "Invalid judgment",
        )


def materials():
    from scripts import compass_capture_screen as screen

    _, notes, _, _ = screen.checked()
    second = json.loads((DATA / "second.json").read_bytes())
    require(
        second
        == dict(
            version=1,
            status="draft",
            human_review="pending",
            author="GPT-6, separate Compass reviewer",
            blind_sha256=screen.BLIND,
            cases=second["cases"],
        ),
        "Unrecognized draft",
    )
    require(notes.keys() == second["cases"].keys(), "Review case drift")
    frames = {}
    for cid in sorted(notes):
        pack = screen.blind_pack(cid)
        note = notes[cid]
        review(pack["tests"], second["cases"][cid])
        frames[cid] = dict(
            family=pack["case"]["repository"],
            stratum=note["population"],
            direct=sorted(s for s, r in pack["tests"].items() if r["direct_edit"]),
            labels={
                key: {s: r["label"] for s, r in rows.items()}
                for key, rows in (("first", note["labels"]), ("second", second["cases"][cid]))
            },
        )
    require(len({r["family"] for r in frames.values()}) == len(frames), "Repeated repository")
    return frames


def manifest():
    from scripts import compass_capture_screen as screen
    from scripts import phase_manifest, semantic_inputs
    from scripts.evaluate_compass import DATA as development

    modules, packages = phase_manifest.closure(
        ROOT,
        [
            "scripts." + name
            for name in (
                "compass_fresh",
                "compass_live",
                "compass_capture_screen",
                "evaluate_compass",
                "recount_compass",
                "benchmark_compass",
                "compass_equivalence",
            )
        ],
    )
    paths = [Path(name) for name in modules]
    paths.extend(
        [
            Path("datasets/isolation-guard-v1/freeze.json"),
            Path("datasets/proof-obligations-v1/receipt.json"),
        ]
    )

    paths.extend(p.relative_to(ROOT) for p in (DATA / "screen").iterdir())
    paths.extend(
        p.relative_to(ROOT)
        for p in (development / "CONTRACT.md", DATA / "second.json", development / "receipt.json")
    )
    return dict(
        version=VERSION,
        files=pin(ROOT, paths),
        packages=packages,
        settings=sha(serialize(semantic_inputs.settings())),
        blind=screen.BLIND,
        source=screen.SEAL,
        order=sorted(screen.blind_cases()),
        cold=True,
        timeout=1200,
        engine="scripts.compass_live.predict",
        seed=11,
        python=list(sys.version_info[:2]),
        uncertainty="excluded from classified denominators, included in budgets",
        resource_limits=dict(
            aioretry_policy=25, riprova_timeout=20, traitlets=10, extra_peak_mib=12
        ),
    )


def worker(reverse, optimized):
    from scripts.benchmark_operation import peak
    from scripts.compass_live import predict

    raw = sys.stdin.buffer.read(16_777_217)
    require(len(raw) <= 16_777_216, "Oversized source input")
    files = json.loads(raw)
    start = time.perf_counter_ns()
    cpu = time.process_time_ns()
    answer = predict(files, reverse=reverse, optimized=optimized)
    measurements = dict(
        ns=time.perf_counter_ns() - start, cpu_ns=time.process_time_ns() - cpu, peak=peak()
    )
    sys.stdout.buffer.write(serialize(dict(answer=answer, timing=measurements)))


def trial(files, reverse, optimized, seed):
    flags = ["--reverse"] * reverse + ["--optimized"] * optimized
    command = [sys.executable, "-m", "scripts.compass_fresh", "worker", *flags]
    try:
        out = subprocess.run(
            command,
            input=serialize(files),
            cwd=ROOT,
            capture_output=True,
            env=os.environ | dict(PYTHONHASHSEED=str(seed)),
            timeout=1200,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return dict(error="worker timeout")
    if out.returncode:
        # Do not echo tracebacks or target text into a public record.
        return dict(error=f"worker failed ({out.returncode})", diagnostic_sha=sha(out.stderr))
    try:
        return json.loads(out.stdout)
    except ValueError:
        return dict(error="invalid worker response")


def results(frames, observations):
    from scripts.evaluate_compass import summarize

    valid = {}
    failures = {}
    disagreements = {}
    for cid, frame in frames.items():
        raw = observations[cid]
        if "error" in raw:
            failures[cid] = raw
            continue
        answer = raw["answer"]
        d = answer["decisions"]
        require(sorted(d["direct"]) == frame["direct"], "Edit population mismatch")
        valid[cid] = d
        disagreements[cid] = [
            s
            for s, value in frame["labels"]["first"].items()
            if frame["labels"]["second"][s] != value
        ]
    scores = {}
    for name in ("both", "compass-general", "compass-enriched"):
        group = {
            cid: r for cid, r in valid.items() if name == "both" or frames[cid]["stratum"] == name
        }
        if group:
            scores[name] = {draft: summarize(group, frames, draft) for draft in ("first", "second")}
    return dict(scores=scores, failures=failures, disagreements=disagreements, completed=len(valid))


def check_replay(frozen, state):
    """Pin the repaired checker and verifier separately from the first experiment."""
    require(
        sha(frozen) == "18b3d7f3a8755cc9ded4731b579b196148d1fb1e6ab1f4eccf5154ed79b0c87e",
        "Changed original freeze",
    )
    updates = json.loads((DATA / "replay-31216.json").read_bytes())
    require(
        set(updates)
        == {
            "scripts/metaclass_avoid_check_machine.py",
            "scripts/compass_fresh.py",
            "datasets/proof-obligations-v1/receipt.json",
        },
        "Unexpected compatibility inputs",
    )
    expected = json.loads(frozen)
    expected["files"].update(updates)
    require(serialize(expected) == serialize(state), "Frozen program or inputs differ")


def run(args):
    from scripts import compass_capture_screen as screen
    from scripts import vantage_arms

    seal = DATA / "freeze.json"
    state = manifest()
    signature = serialize(state)
    frames = materials()
    if args.mode == "freeze":
        require(not FIRST.exists(), "Predictions already exist")
        exclusive(seal, signature)
        print("frozen", sha(signature))
        return
    frozen = seal.read_bytes()
    if args.mode in ("verify", "recount"):
        check_replay(frozen, state)
    else:
        require(frozen == signature, "Frozen program or inputs differ")
    if args.mode == "first":
        require(not args.reverse and not args.optimized and args.seed == 11, "First run protocol")
        FIRST.mkdir()
    seen = {}
    for cid in state["order"]:
        p = FIRST / (cid + ".json")
        if args.mode == "first":
            files = vantage_arms.source(screen.blind_pack(cid)["case"])
            observed = trial(files, False, False, 11)
            exclusive(p, serialize(observed))
        seen[cid] = json.loads(p.read_bytes())
        if args.mode == "verify":
            files = vantage_arms.source(screen.blind_pack(cid)["case"])
            current = trial(files, args.reverse, args.optimized, args.seed)

            def stable(row):
                return serialize({k: v for k, v in row.items() if k != "timing"})

            require(stable(current) == stable(seen[cid]), "Different answer " + cid)
        print(cid, "recorded" if "answer" in seen[cid] else "failed", flush=True)
    require(manifest() == state, "Inputs changed during run")
    require(
        set(p.name for p in FIRST.iterdir()) == {k + ".json" for k in seen},
        "Changed observation ledger",
    )
    summary = results(frames, seen)
    receipt = serialize(
        dict(
            freeze=sha(frozen),
            first=pin(FIRST, [k + ".json" for k in seen]),
            scores=sha(serialize(summary)),
        )
    )
    if args.mode == "first":
        exclusive(DATA / "receipt.json", receipt)
    require((DATA / "receipt.json").read_bytes() == receipt, "Prediction drift")
    path = ROOT / "reports" / "compass"
    path.mkdir(parents=True, exist_ok=True)
    (path / "fresh.json").write_bytes(serialize(summary))
    print(summary["completed"], summary["failures"], sha(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "first", "verify", "recount", "worker"))
    parser.add_argument("--seed", type=int, default=11, choices=(11, 73))
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--optimized", action="store_true")
    args = parser.parse_args()
    if args.mode == "worker":
        worker(args.reverse, args.optimized)
    else:
        run(args)


if __name__ == "__main__":
    main()
