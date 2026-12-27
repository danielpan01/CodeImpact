"""Reconstruct a local production JSON report or inspect the built-in demo."""

import argparse
import asyncio
import json
import math
import os
import stat
from pathlib import Path

from codeimpact.demo import demo_request
from codeimpact.execution import WorkerError, WorkerRunner
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require

LIMIT = 8 * 1024 * 1024
NOTICE = "Keep the full suite as a gate. An omitted test can still be affected."


class ReplayMismatch(ValueError):
    """A complete report differs from a successful local reconstruction."""


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON key")
    return result


def invalid(_):
    raise ValueError("Non-finite number")


def read(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        info = os.fstat(f.fileno())
        require(
            stat.S_ISREG(info.st_mode) and info.st_size <= LIMIT,
            "Use a regular JSON file up to 8 MiB",
        )
        raw = f.read(LIMIT + 1)
    require(len(raw) <= LIMIT, "Oversized file")
    quoted = escape = False
    depth = count = 0
    for b in raw:
        if quoted:
            if not escape and b == 34:
                quoted = False
            escape = not escape and b == 92
        elif b == 34:
            quoted = True
        elif b in (91, 123):
            depth += 1
            count += 1
            require(depth <= 32, "Nested JSON limit")
        elif b in (93, 125):
            depth -= 1
        elif b == 44:
            count += 1
    require(count <= 250_000, "Too many records")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)
    require(type(data) is dict, "Expected a JSON object")
    return data


async def rebuild(pair):
    worker = WorkerRunner()
    try:
        execution = await worker.run(pair)
        return execution.report.model_dump(mode="json")
    finally:
        await worker.close()


def normalize(report):
    stats = report["stats"].copy()
    clock = stats.pop("elapsed_ms")
    require(
        type(clock) in (float, int) and math.isfinite(clock) and clock >= 0, "Invalid elapsed time"
    )
    return json.dumps(dict(report, stats=stats), sort_keys=True, allow_nan=False)


def validate(data, pair=None):
    require(
        set(data)
        == {
            "schema_version",
            "label",
            "nodes",
            "edges",
            "changed",
            "changes",
            "source_files",
            "removed",
            "impacted",
            "recommendations",
            "warnings",
            "stats",
        },
        "Expected a saved local CodeImpact CLI report",
    )
    snapshots = {}
    files = data["source_files"]
    require(type(files) is list and len(files) <= 600, "Source inventory bound")
    require(len({f["path"] for f in files}) == len(files), "Duplicate source")
    if pair is None:
        for field, side in (("before", "base"), ("after", "head")):
            sources = {f["path"]: f[field]["text"] for f in files if f[field]}
            require(len(sources) == data["stats"]["files_" + side], "Missing input snapshot")
            snapshots[side] = dict(files=sources)
        pair = AnalysisRequest.model_validate(dict(snapshots, label=data["label"]))
    expected = normalize(data)
    rebuilt = asyncio.run(rebuild(pair))
    if normalize(rebuilt) != expected:
        raise ReplayMismatch(
            "Report differs from local snapshot replay. Check revisions, settings and version."
        )
    return rebuilt


def review(report, sid=""):
    edges = {e["id"]: e for e in report["edges"]}
    queue = []
    for rank, r in enumerate(report["recommendations"], 1):
        if sid and r["symbol"] != sid:
            continue
        route = [edges[e] for e in r["evidence_edges"]]
        kinds = {e["kind"] for e in route}
        category = (
            "direct"
            if not route
            else "mixed revisions"
            if r["path_revision"] == "mixed"
            else "conservative"
            if kinds & {"import", "module"}
            else "fixture"
            if "fixture" in kinds
            else "resolved call"
        )
        queue.append(
            dict(
                id=r["symbol"],
                rank=rank,
                category=category,
                revision=r["path_revision"],
                reason=r["reason"],
                path=r["evidence_path"],
                links=route,
            )
        )
    require(not sid or queue, "Use a complete recommended test ID")
    return dict(
        version="codeimpact-review-v1",
        label=report["label"],
        changed=report["changes"],
        diagnostics=report["warnings"],
        queue=queue,
        total=len(report["recommendations"]),
        notice=NOTICE,
    )


def markdown(data):
    # All input-derived fields stay in indented code. Escape control characters,
    # bidi overrides, newlines and disallowed Unicode before rendering.
    def safe(value):
        return json.dumps(value, ensure_ascii=True)[1:-1]

    lines = [
        "# CodeImpact review",
        "",
        NOTICE,
        "",
        f"Changed symbols {len(data['changed'])}",
        f"Recommended tests {data['total']}",
        "",
    ]
    for r in data["queue"]:
        lines.extend(
            [
                f"## {r['rank']}. {r['category']} ({r['revision']})",
                "",
                "    " + safe(r["id"]),
                "    " + safe(r["reason"]),
                *("    " + safe(s) for s in r["path"]),
                "",
            ]
        )
    lines.extend(["## Diagnostics", "", *("    " + safe(s) for s in data["diagnostics"])])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true")
    source.add_argument("--snapshots", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--test", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not (args.demo or args.snapshots or args.report):
        parser.error(
            "Choose --demo or --snapshots INPUT.json, optionally with --report REPORT.json"
        )
    try:
        pair = (
            demo_request()
            if args.demo
            else (AnalysisRequest.model_validate(read(args.snapshots)) if args.snapshots else None)
        )
        result = validate(read(args.report), pair) if args.report else asyncio.run(rebuild(pair))
        data = review(result, args.test)
        print(json.dumps(data, sort_keys=True) if args.json else markdown(data))
    except ReplayMismatch as exc:
        parser.exit(4, f"{exc}\n")
    except WorkerError as exc:
        if exc.code in {"unsupported_source", "too_large"}:
            parser.error("Unsupported or oversized input. Check the Python module layout and size.")
        parser.exit(3, "Analysis unavailable or worker resource limit exceeded.\n")
    except OSError:
        parser.exit(3, "Local file or worker unavailable.\n")
    except (
        TypeError,
        KeyError,
        ValueError,
        IndexError,
        RecursionError,
        OverflowError,
        AttributeError,
    ):
        parser.error("Invalid input. Supply matching --snapshots or --demo and an exact ID.")


if __name__ == "__main__":
    main()
