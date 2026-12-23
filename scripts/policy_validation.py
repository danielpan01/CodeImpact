"""Verify the two freezes, all first-parent exclusions and authored labels."""

from collections import Counter

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_async_dispatch as previous
from scripts import evaluate_fixed_budget as budget
from scripts import search_retry_policy as search
from scripts.evaluate_data_read_ties import pinned
from scripts.policy_controls import examples
from scripts.search_retry_policy import DATA

FREEZE = "5f3b6e5457a6228536b6a6e557e9c7e89ccab0d6f1f2f50f3cb81a333baf41e8"
VALIDATION = "896f45daf80e4da218a62d8d1cbd2a813c06b1e41853d55762a0d98c27d5e837"


def verify(ledger):
    require(ledger["limit"] == search.LIMIT and not ledger["selected"], "Selection drift")
    counts = Counter()
    leads = []
    for name, row in zip(search.repositories(), ledger["repositories"], strict=True):
        require(
            row["repository"] == name
            and row["branch"]
            and not row["unavailable"]
            and len(row["pairs"]) <= search.LIMIT,
            "Project drift",
        )
        head = row["tip"]
        tree = None
        for pair in row["pairs"]:
            require(
                pair["head"] == head and tree in (None, pair["head_tree"]), "First parent drift"
            )
            head, tree = pair["base"], pair["base_tree"]
            reason = pair["screen"]
            if isinstance(reason, list):
                require(bool(reason), "Empty lead")
                leads.append((name, head, pair["head"]))
                reason = "lead"
            counts[reason] += 1
    require(
        counts == ledger["counts"]
        and len(leads) <= search.REVIEWS
        and ledger["unreviewed_leads"] == 0,
        "Screen counts",
    )
    for lead, review in zip(leads, ledger["reviewed"], strict=True):
        require(
            (review["repository"], review["base"], review["head"]) == lead
            and review["decision"] == "excluded"
            and review["reason"].strip(),
            "Exclusion drift",
        )
    return dict(
        projects=len(ledger["repositories"]),
        pairs=sum(counts.values()),
        reviewed=len(leads),
        eligible=0,
    )


def settings():
    locked = pinned(DATA, "freeze.json", FREEZE)
    reviewed = pinned(DATA, "validation-freeze.json", VALIDATION)
    for freeze in (locked, reviewed):
        for path, digest in freeze["inputs"].items():
            require(
                budget.file_hash(budget.safe_file(budget.ROOT, path)) == digest, f"Drift: {path}"
            )
    require(
        locked["settings"] == previous.validation.settings()
        and locked["previous_sha256"] == previous.FIRST
        and reviewed["fresh"] == [],
        "Predecessor or validation drift",
    )
    return locked["settings"]


def inputs(opts):
    for cid, population, pair, labels, meta in previous.validation.inputs(opts):
        yield cid, "regression" if population == "fresh" else population, pair, labels, meta
    labels = budget.read(DATA, "labels.json")
    controls = examples()
    require(
        not labels["fresh"]
        and labels["drafted_before_successor"] is True
        and labels["independent_review"] == "pending"
        and controls.keys() == labels["authored"].keys(),
        "Label population",
    )
    for key, (pair, draft) in controls.items():
        data = labels["authored"][key]
        require(
            canonical_hash(pair.model_dump(mode="json")) == data["inputs_sha256"]
            and audit.source_records(pair, draft) == data["records"]
            and data["rationale"],
            "Control drift",
        )
        yield "policy-" + key, "authored", pair, data["records"], {}
