"""Verification paths. Candidate modules do not import this module or read labels."""

import json

from codeimpact.real_evaluate import require
from scripts import receiver_screen
from scripts import receiver_study as prior
from scripts.scope_study import ROOT, transfer, transfer_corpus

DATA = ROOT / "datasets/semantic-flow-v1"
SCREENS = (
    prior.scope_screen,
    prior.package_screen,
    prior.batch_screen,
    prior.helper_screen,
    prior.argument_screen,
    receiver_screen,
)


def settings():
    return transfer_corpus.frozen(transfer.FREEZE)


def screened(screen, bundle=None):
    captured, notes, *_ = bundle or screen.checked()
    for cid, pair, labels in captured:
        note = notes[cid]
        require(labels == {s: r["label"] for s, r in note["labels"].items()}, "Detached labels")
        kwargs = {}
        if screen is prior.scope_screen:
            data = json.loads((screen.DATA / (cid + ".json")).read_bytes())
            require(
                data["inputs"] == pair.model_dump(mode="json", exclude={"label"}),
                "Detached source inventory",
            )
            kwargs["signatures"] = data.get("fixture_signatures", {})
        else:
            kwargs["capture"] = prior.supplemental(screen, cid)
        yield (cid, "fresh", pair, note["labels"], {}), note, kwargs


def historical():
    opts, _ = settings()
    for stage in ("history", "controls", "a", "b"):
        for item, repo, pop, _ in prior.impact_replay.sources(stage, opts):
            yield item, dict(repository=repo, population=pop), {}
    for screen in SCREENS:
        yield from screened(screen)


def snapshots(cid):
    from scripts import semantic_screen

    records = screened(semantic_screen) if cid.startswith("sem_") else historical()
    for item, _, _ in records:
        if cid == item[0]:
            return item[2]
    raise ValueError("Unknown case")
