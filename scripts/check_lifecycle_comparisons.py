"""Stream verified local exports to the exact TypeScript file reader using Node 24."""

import argparse
import hashlib
import json
import subprocess
import time
import warnings
from contextlib import contextmanager
from functools import lru_cache
from itertools import chain
from pathlib import Path
from unittest.mock import patch

from codeimpact.real_evaluate import require
from scripts import compare_impact, evaluate_semantic_flow, semantic_inputs, semantic_screen
from scripts import export_lifecycle_comparison as current
from scripts import export_semantic_comparison as prior

READER = Path(__file__).resolve().parents[1] / "web/scripts/check-comparisons.mjs"
HISTORICAL = (
    ("shipped", "async"),
    ("policy", "transfer"),
    ("http", "scope"),
    ("package", "batch"),
    ("exported", "arguments"),
    ("arguments", "receivers"),
    ("receivers", "combined"),
    ("receiver", "parser"),
    ("exception", "prerequisite"),
    ("isolation", "factory"),
    ("bypass", "safety"),
    ("dependencies", "ranking"),
    ("shipped", "combined"),
)
LIFECYCLE = (
    ("semantic", "combined"),
    ("shipped", "source"),
    ("receivers", "driver"),
    ("ranking", "dependencies"),
)
CUTS = (("whole_head", "all"), ("unchanged", "5"))


@contextmanager
def receipts():
    """Process-local verification adapter. No change to frozen code or persistent cache.

    The archived loader decorates its HTTP receipt during construction. Complete that
    once before installing a read-only projection cache for the other five receipts.
    No concurrent callers or analyzer processes use this adapter.
    """
    http = compare_impact.load()
    reader = lru_cache(maxsize=5)(compare_impact.read_receipt)
    try:
        with (
            patch.object(compare_impact, "load", lambda: http),
            patch.object(compare_impact, "read_receipt", reader),
        ):
            yield
    finally:
        reader.cache_clear()


def profile(cases):
    """Matched sample. Both runs start with an empty historical archive cache."""
    (cid, _, pair, *_), _, _ = next(iter(semantic_inputs.historical()))

    def sample():
        digest = hashlib.sha256()
        for pool, k in CUTS:
            for a, b in HISTORICAL[:3]:
                digest.update(prior.encode(prior.compare(cid, cases[cid], pair, a, b, pool, k)))
        return digest.hexdigest()

    start = time.perf_counter()
    cold = sample()
    split = time.perf_counter()
    with receipts():
        batched = sample()
    end = time.perf_counter()
    require(cold == batched, "Receipt reuse changed exports")
    return dict(sample=cid, files=6, uncached_s=split - start, batched_s=end - split, sha256=cold)


def additional():
    from scripts import lifecycle_screen

    return semantic_inputs.screened(lifecycle_screen)


def source_pairs(cases, modern):
    """Only open a new panel when a verified lifecycle receipt includes it."""
    seen = set()

    def pairs(items):
        for (cid, _, pair, *_), _, _ in items:
            require(cid in cases and cid not in seen, "Unmatched source")
            seen.add(cid)
            yield cid, pair

    yield from pairs(chain(semantic_inputs.historical(), semantic_inputs.screened(semantic_screen)))
    require(len(seen) == 426, "Incomplete historical inventory")
    if modern and len(cases) > len(seen):
        yield from pairs(additional())
    require(seen == cases.keys(), "Unverified or missing case")


def comparisons(cases, modern):
    # Traverse each verified source inventory just once, independently of the
    # number of requested engine comparisons or budgets.
    for cid, pair in source_pairs(cases, modern):
        source = current.Source(cases[cid], pair) if modern else None
        for pool, k in CUTS:
            for a, b in LIFECYCLE if modern else HISTORICAL:
                try:
                    if modern:
                        view = current.compare(cid, cases[cid], pair, a, b, pool, k, source=source)
                    else:
                        view = prior.compare(cid, cases[cid], pair, a, b, pool, k)
                    yield prior.encode(view)
                except Exception as exc:
                    raise ValueError(f"Export failed for {cid} {a}/{b} {pool} {k}") from exc


def check(cases, modern):
    start = time.perf_counter()
    count = 0
    digest = hashlib.sha256()
    with (
        receipts(),
        subprocess.Popen(
            ["node", str(READER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as child,
    ):
        try:
            for row in comparisons(cases, modern):
                child.stdin.write(row)
                digest.update(row)
                count += 1
            child.stdin.close()
            reply = child.stdout.read(4096)
            require(child.wait(timeout=90) == 0, "TypeScript validation failed")
        except BaseException:
            child.kill()
            raise
    stats = json.loads(reply)
    require(
        stats["files"]
        == count
        == len(cases) * len(CUTS) * len(LIFECYCLE if modern else HISTORICAL),
        "Incomplete comparison stream",
    )
    return stats | dict(
        cases=len(cases), sha256=digest.hexdigest(), wall_s=time.perf_counter() - start
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--historical-only", action="store_true")
    group.add_argument("--lifecycle-only", action="store_true")
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args(argv)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for modern in [False, True]:
            if args.historical_only and modern or args.lifecycle_only and not modern:
                continue
            if modern:
                from scripts import evaluate_lifecycle_flow as study
            else:
                study = evaluate_semantic_flow
            start = time.perf_counter()
            cases = study.load()["cases"]
            print(
                "lifecycle" if modern else "semantic",
                json.dumps(dict(report_load_s=time.perf_counter() - start)),
                flush=True,
            )
            if args.profile and not modern:
                print("receipt reuse", json.dumps(profile(cases)), flush=True)
            print("stream", json.dumps(check(cases, modern)), flush=True)


if __name__ == "__main__":
    main()
