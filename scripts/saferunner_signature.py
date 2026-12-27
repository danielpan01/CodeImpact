"""Hash the complete parent chain as well as successor decisions."""

from codeimpact.real_evaluate import canonical_hash
from scripts import lifecycle_inputs
from scripts.http_dispatch import budget


def signature(engine):
    return dict(
        parent=lifecycle_inputs.signature(engine.parent),
        report=budget.stable_digest(engine.report),
        proofs=canonical_hash(
            [engine.ledger, engine.orders, engine.policies, engine.added, engine.withdrawn]
        ),
    )
