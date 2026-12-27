"""Additional post-freeze vetoes. Never modify or rescore the sealed observation."""

import ast
import json
from collections import Counter

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    evaluate_safe_runner,
    lifecycle_evidence,
    lifecycle_inputs,
    safeproof_flow,
    saferunner_setup,
    safescreen_study,
    semantic_inputs,
)
from scripts.lifecycle_ir import Revision
from scripts.scope_study import ROOT, checked
from scripts.semantic_core import SIDES


def review(pair, sid, row, *, runner):
    """Audit one certificate independently. Reject the whole claim on either side."""
    require(row["action"] in {"add", "upgrade"}, "Expected a positive certificate")
    target = row["before"]["target"]
    infer = saferunner_setup.prove if "assumptions" in row else safeproof_flow.prove
    facts = {k: v for k, v in row.items() if k not in {"attempts", "configuration_only"}}
    require(
        canonical_hash(infer(pair, sid, target)) == canonical_hash(dict(facts, action="add")),
        "Detached certificate",
    )
    lifecycle_evidence.validate_sites(pair, sid, row)
    for side, key in SIDES:
        proof = row[side]
        revision = Revision(getattr(pair, key))
        if runner:
            # No pytest-asyncio in the direct root contract. Do not reuse
            # a legacy plugin assumption to certify any new request.
            nodes = [revision.definition(sid)]
            nodes.extend(revision.definition(item["symbol"]) for item in proof.get("schedule", []))
            require(
                not any(isinstance(n, ast.AsyncFunctionDef) for n in nodes),
                "Async driver is unavailable in the direct pytest scenario",
            )
        for p in proof.get("imports", []):
            for cls in revision.tree(p).body:
                if isinstance(cls, ast.ClassDef):
                    require(
                        not any(
                            getattr(member, "name", None)
                            in {
                                "__classcell__",
                                "__slots__",
                                "__init_subclass__",
                                "__annotations__",
                            }
                            for member in cls.body
                        ),
                        "Unsupported class construction",
                    )


def validate(pair, decisions, policies):
    counts = Counter()
    for sid, row in sorted(decisions.items()):
        if row["action"] not in {"add", "upgrade"}:
            continue
        policy = policies.get(sid.partition("::")[0])
        require(policy is None or policy["allowed"] is True, "Ineligible path")
        review(pair, sid, row, runner=policy is not None)
        counts["runner" if policy is not None else "generic"] += 1
    return counts


def main():
    pins = evaluate_safe_runner.pins()
    data = json.loads(checked(ROOT / "reports", "safe-runner-v1.json", pins["report"]))
    totals = Counter()
    for cid, c in sorted(data["cases"].items()):
        if not any(v["action"] in {"add", "upgrade"} for v in c["decisions"].values()):
            continue
        if cid in data["fresh"]:
            pair = next(
                item[2]
                for item, _, _ in semantic_inputs.screened(safescreen_study)
                if item[0] == cid
            )
        else:
            pair = lifecycle_inputs.snapshots(cid)
        require(
            canonical_hash(pair.model_dump(mode="json")) == c["inputs_sha256"], "Snapshot drift"
        )
        totals.update(validate(pair, c["decisions"], c["policies"]))
    print("Post-freeze evidence checks", dict(totals))


if __name__ == "__main__":
    main()
