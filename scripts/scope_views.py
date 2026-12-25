"""Derive all case-level budget tables and audit exclusions without touching the freeze."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import impact_replay, scope_metrics, scope_safety, scope_screen
from scripts.scope_study import transfer, transfer_corpus
from scripts.transfer_scores import LIMITS, POOLS

BASELINES = ("shipped", "http")
SLICES = ("body", "companion", "combined")


def table(case, pool, k):
    scores, comparisons = {}, {}
    for name in SLICES:
        for ref in BASELINES:
            diff = scope_metrics.compare(case, ref, name, pool, k)
            scores[ref] = diff.pop("reference")
            scores[name] = diff.pop("candidate")
            diff["affected_lost"] = [
                sid
                for sid in scores[ref]["affected_picks"]
                if sid not in scores[name]["affected_picks"]
            ]
            comparisons[ref + "-" + name] = diff
    return dict(scores=scores, comparisons=comparisons)


def views(report, source):
    return dict(
        version=1,
        review=report["review"],
        source=source,
        cases={
            cid: {pool: {k: table(row, pool, k) for k in LIMITS} for pool in POOLS}
            for cid, row in report["cases"].items()
        },
    )


def check_exclusions(cases, *, reverse=False):
    """An independent post-measurement veto cannot change the first result."""
    proposed = {}
    for cid, row in cases.items():
        drops = set(row["orders"]["http"]) - set(row["orders"]["combined"])
        require(drops == {s for s, n in row["ledger"].items() if n["remove"]}, "Membership drift")
        if drops:
            require(
                all(row["witnesses"][s]["kind"] == "conservative" for s in drops),
                "Exclusion lacks conservative evidence",
            )
            proposed[cid] = row
    count = len(proposed)
    opts, _ = transfer_corpus.frozen(transfer.FREEZE)

    def inputs():
        for stage in ("history", "controls", "a", "b"):
            for item, *_ in impact_replay.sources(stage, opts):
                yield item[0], item[2]
        for cid, pair, _ in scope_screen.load():
            yield cid, pair

    for cid, pair in inputs():
        if not proposed:
            break
        if cid not in proposed:
            continue
        row = proposed.pop(cid)
        if reverse:
            for snapshot in (pair.base, pair.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        require(
            canonical_hash(pair.model_dump(mode="json")) == row["inputs_sha256"], "Source mismatch"
        )
        ledger = row["ledger"]
        require(scope_safety.review(pair, ledger) == ledger, "Additional safety veto in " + cid)
    require(not proposed, "Missing exclusion inputs")
    return count
