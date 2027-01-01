"""Authenticate immutable inputs, keeping reviewed targets apart from selection."""

import json

from codeimpact.real_evaluate import require
from scripts import compass_capture_screen as screen
from scripts import compass_fresh
from scripts import evaluate_compass as older
from scripts.relay_equivalence import DATA, ROOT, compass
from scripts.scope_study import checked


def target(cid, addresses):
    if cid not in addresses:
        return None
    intervals = screen.blind_cases()[cid]["operation"]
    owner, *coords = addresses[cid]
    answer = []
    for side, where in zip(("base", "head"), coords, strict=True):
        p, start, end = intervals[side]
        require(
            owner.partition("::")[0] == p and start <= where[0] <= where[2] <= end,
            "Target detached from annotation",
        )
        answer.append(("gap" if where[:2] == where[2:] else "operation", owner, tuple(where)))
    return tuple(answer)


def development(reverse):
    receipt = json.loads((older.DATA / "receipt.json").read_bytes())
    require(older.code() == receipt["code"], "Compass implementation drift")
    known = json.loads(checked(older.OUT, "report.json", receipt["sha256"]))["cases"]
    changes, frames, pins = older.archive(reverse)
    require(
        pins.items() <= receipt["parents"].items() and known.keys() == changes.keys(),
        "Detached historical cases",
    )
    meta = json.loads(
        checked(ROOT / "reports", "metaclass-flow.json", receipt["parents"]["metaclass"])
    )["cases"]
    groups = {
        pop: sorted(k for k, v in changes.items() if v.population == pop)
        for pop in ("history", "vantage")
    }
    batch = {k: (c, known[k], meta[k].get("claims", {})) for k, c in changes.items()}
    panel = compass_fresh.materials()
    groups["compass"] = sorted(panel)
    frames.update(panel)
    for k, c, answer in compass(reverse):
        batch[k] = (c, answer["decisions"], answer["metaclass"].get("claims", {}))
    require(
        [len(v) for v in groups.values()] == [560, 24, 12] and len(batch) == 596,
        "Incomplete development population",
    )
    return batch, frames, groups


def annotations():
    return json.loads((DATA / "targets.json").read_bytes())
