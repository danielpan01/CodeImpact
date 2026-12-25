"""Measure repeated indexing and independent source proof reconstruction offline."""

import cProfile
import json
from pathlib import Path
from time import perf_counter

from scripts import impact_replay, scope_engine
from scripts.benchmark_policy_transfer import peak
from scripts.transfer_reference import settings


def profile():
    opts, _ = settings()
    rows = {}
    for (cid, _, pair, _, meta), *_ in impact_replay.sources("history", opts):
        if cid not in {"cachetools_locked", "backoff_giveup", "riprova_timeout"}:
            continue
        run = scope_engine.Experiment(meta)
        row = rows[cid] = {}
        for phase in ("analyze", "validate"):
            probe = cProfile.Profile()
            start = perf_counter()
            if phase == "analyze":
                probe.runcall(run.analyze, pair, **opts)
            else:
                probe.runcall(run.validate)
            phases = row[phase] = dict(seconds=round(perf_counter() - start, 6), functions={})
            for stat in probe.getstats():
                code = stat.code
                if isinstance(code, str):
                    continue
                file = Path(code.co_filename).name
                if (file, code.co_name) in {
                    ("ast.py", "parse"),
                    ("analyzer.py", "build_index"),
                    ("evaluate.py", "validate_report"),
                    ("scope_engine.py", "inspect"),
                    ("scope_body.py", "decide"),
                    ("scope_companion.py", "decide"),
                    ("scope_closure.py", "proof"),
                    ("scope_engine.py", "closure"),
                }:
                    phases["functions"][file + "." + code.co_name] = dict(
                        calls=stat.callcount,
                        inclusive_s=round(stat.totaltime, 6),
                        own_s=round(stat.inlinetime, 6),
                    )
        row["peak_bytes_so_far"] = peak()
    return rows


if __name__ == "__main__":
    print(json.dumps(profile(), sort_keys=True, indent=2))
