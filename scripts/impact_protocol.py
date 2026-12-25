"""Pin the offline comparison before opening the reserved source sample."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_impact, http_screen, impact_metrics, impact_replay
from scripts.impact_audit import DATA, ROOT, budget, first, transfer, transfer_corpus
from scripts.transfer_reference import checked, serialize


def manifest():
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    first()
    http_screen.verify("a")
    sources = [
        ROOT / "scripts" / file
        for file in (
            "benchmark_impact.py",
            "evaluate_policy_transfer.py",
            "benchmark_policy_transfer.py",
            "benchmark_retry_policy.py",
        )
    ]
    for pattern in ("http_*.py", "impact_*.py"):
        sources.extend((ROOT / "scripts").glob(pattern))
    sources.extend(
        DATA / name
        for name in (
            "RELEASE.md",
            "inventory.json",
            "operations.json",
            "driver/uv.lock.txt",
            "screen/PROTOCOL.md",
            "screen/frame.json",
            "screen/group-a/freeze.json",
            "stage-a-first.json",
        )
    )
    controls = {
        cid: canonical_hash([request.model_dump(mode="json"), records, meta])
        for cid, _, request, records, meta in impact_replay.controls()
    }
    return dict(
        version=1,
        revision="7b656830b1af6f3c6fbd2420b9611c36b2686a36",
        reference=identity,
        transfer=transfer.FIRST,
        settings=opts,
        limits=benchmark_impact.LIMITS,
        development=list(impact_metrics.ENGINES),
        validation=list(benchmark_impact.ARMS),
        controls=controls,
        files={p.relative_to(ROOT).as_posix(): budget.file_hash(p) for p in sources},
    )


def frozen(digest):
    require(serialize(manifest()) == checked(DATA, "freeze.json", digest), "Candidate freeze drift")


def blind(freeze, source, *, reverse=False):
    frozen(freeze)
    checked(DATA, "screen/group-b/freeze.json", source)
    return dict(
        version=1,
        source=source,
        freeze=freeze,
        review="draft",
        search=http_screen.verify("b"),
        cases=impact_replay.annotated("b", reverse=reverse),
    )
