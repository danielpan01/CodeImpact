"""Retrospective error inventory. Never imported from prediction code."""

import json
from collections import Counter, defaultdict

from scripts import evaluate_lifecycle_flow as life
from scripts import evaluate_safe_runner as safe
from scripts.audit_semantic_flow import projects
from scripts.lifecycle_inventory import alternatives as routes
from scripts.lifecycle_inventory import inventory
from scripts.saferunner_metrics import LIMITS, POOLS, score
from scripts.scope_study import ROOT, checked, serialize

__all__ = ["generate", "counts", "load", "routes"]

# Development review notes. A later obligation does not imply a successful first step.
TRIAGE = {
    "safe_user": (
        "configuration eligibility|fixture delivery|early exception|external state",
        "Django settings, credential mocks, database lookup, independent user "
        "creation and serializer paths.",
    ),
    "safe_register": (
        "application initialization|framework registration|import resolution",
        "Follow module imports before individual methods. Check app "
        "identity, eager template loading and decorator invocation.",
    ),
    "safe_encode": (
        "plugin activation|factory return|proxy construction|callback invocation|exception",
        "Split runner option handling, factory return, registration, lock "
        "and encoding. Reject unknown async scheduling.",
    ),
    "safe_color": (
        "fixture activation|configuration eligibility|external state",
        "Plugin parameters and the image conversion path require a verified file round trip.",
    ),
    "life_fields": (
        "conditional execution|framework delivery|inheritance|constructor",
        "Prove Django settings and serializer construction before pairing comprehension and list.",
    ),
    "life_feed": (
        "generator consumption|constructor|argument binding|external state",
        "Prove first iteration, delegated session construction and URL before the edited request.",
    ),
    "life_hashing": (
        "decorator behavior|dynamic operation|callback registration",
        "Distinguish object construction and equality from invocation of "
        "the generated hash function.",
    ),
    "arg_timezone": (
        "argument binding|conditional execution",
        "A timezone input may enter an alternative part of the date "
        "reader. Check import and parser delivery.",
    ),
    "init_guard": (
        "module initialization|external state",
        "Resolve the module-level guard and package initialization before considering a bypass.",
    ),
    "humanize_annotation": (
        "module initialization|inheritance",
        "Resolve eager annotation evaluation and all callers in each revision.",
    ),
    "life_registry": (
        "resource limit|filesystem",
        "Source-as-input requires authenticated text and a complete operation inventory.",
    ),
    "life_tokens": (
        "literal propagation|generator consumption",
        "Establish tokenizer iteration. Preserve direct text edits separately.",
    ),
    "life_workers": (
        "argument binding|callback invocation",
        "Lambda count, division and branch transformation must be paired.",
    ),
    "sem_parser": (
        "coroutine scheduling|fixture ordering|receiver",
        "External async setup must precede inherited relationship dispatch.",
    ),
}


# Draft review notes only. Nothing in candidate inference imports this table.
CREDENTIAL_PATHS = {
    "test_valid_authentication": (
        "Patched token verification at 142-145. The user fixture suggests a successful "
        "lookup at 86. Database state and manager behavior are unverified."
    ),
    "test_authenticate_with_invalid_token": (
        "The patch at 156-159 supplies None, suggesting the return at 30-31. "
        "Target resolution and independent fixture effects still need proof."
    ),
    "test_authenticate_with_anonymous_method": (
        "The payload write at 169 suggests rejection at 74-76 before lookup. "
        "Mutable fixture identity and prior initialization remain open."
    ),
    "test_authenticate_with_email_verification_disabled": (
        "The setting at 178 bypasses the email guard. A successful existing-user "
        "lookup depends on the Django manager and persisted fixture."
    ),
    "test_authenticate_with_email_verification_enabled": (
        "The writes at 188-190 suggest an early rejection at 78-81. "
        "Settings forwarding and mutation visibility remain unverified."
    ),
    "test_authenticate_raises_exception": (
        "The parameterized verification exception at 233-241 precedes credential "
        "handling. Patch delivery and exceptional setup paths remain open."
    ),
    "test_create_new_user_with_firebase_payload": (
        "Missing user at 86-89 leads to the creation helper at 120-126. "
        "Keep the existing path. The database outcome remains conditional."
    ),
}


def load():
    pins = safe.pins()
    safe.r.seals(pins["freeze"])
    return json.loads(checked(ROOT / "reports", "safe-runner-v1.json", pins["report"]))


def counts(cases):
    return {
        pool: {
            k: dict(sum_counts(score(c, "combined", pool, k) for c in cases.values()))
            for k in LIMITS
        }
        for pool in POOLS
    }


def sum_counts(rows):
    total = Counter()
    for row in rows:
        total.update(
            {
                k: row[k]
                for k in (
                    "tp",
                    "fp",
                    "tn",
                    "fn",
                    "selected",
                    "uncertain_selected",
                    "unclassified_selected",
                )
            }
        )
    return total


def generate():
    parent = load()
    previous = ROOT / "reports/lifecycle-flow-v1.json"
    # The historical determinism job does not materialize its reports on clean CI.
    old = (
        json.loads(checked(previous.parent, previous.name, life.pins()["report"]))
        if previous.exists()
        else life.load()
    )["cases"]
    cases = projects(parent["cases"])
    adapted = {}
    for cid, c in cases.items():
        prior = old[cid] if cid in old else c["reference"]
        adapted[cid] = dict(
            c,
            semantic=prior["prior"]["semantic"],
            revisions=prior.get("revisions"),
            operation=prior.get("operation"),
            lifecycle=prior["lifecycle"] | c["decisions"],
        )
    report = inventory(adapted, adapted)
    by = defaultdict(lambda: defaultdict(Counter))
    groups = defaultdict(set)
    for cid, view in report["cases"].items():
        c = adapted[cid]
        for sid, row in view["rows"].items():
            kind = row["issue"]
            tags = set(row["mechanisms"])
            if cid in TRIAGE:
                roles, row["obligation"] = TRIAGE[cid]
                tags.update(roles.split("|"))
            if kind == "budget":
                tags.add("ranking")
            w = row["witness"] or {}
            alternatives = view["alternatives"][sid]
            if w.get("kind") == "conservative":
                end = w["evidence_path"][-1]
                tags.add("module fallback" if end.endswith("::<module>") else "aggregate fallback")
            row["mechanisms"] = sorted(tags)
            row["first_blocker"] = (
                row["first_blocker"]
                or row["fallback"]
                or ("Budget cut" if kind == "budget" else row["obligation"])
            )
            if cid == "safe_user":
                row["bypass_review"] = CREDENTIAL_PATHS[sid.partition("::")[2]]
                row["first_blocker"] = (
                    "Unresolved Django user model selection at authentication.py:11. "
                    "The class binds USERNAME_FIELD during import at 21."
                )
            row["independent_paths"] = {
                side: dict(
                    other_targets=sorted(set(v["targets"]) - set(w.get("evidence_path", [])[-1:])),
                    truncated=v["incomplete"],
                    exclusion_allowed=False,
                )
                for side, v in alternatives.items()
            }
            for tag in tags:
                groups[tag].add((view["repository"], cid, sid))
            for key, name in (
                ("repository", view["repository"]),
                ("case", cid),
                ("evidence", w.get("kind", "absent")),
                ("first_fact", row["first_blocker"]),
            ):
                by[key][name][kind] += 1
            for edit in view["changes"]:
                by["possible_operation"][cid + "/" + edit["symbol"]][kind] += 1
    report["counts"] = {
        key: dict(
            pairs=len(v),
            tests=len({(r, s) for r, _, s in v}),
            cases=len({i for _, i, _ in v}),
            groups=len({r for r, _, _ in v}),
        )
        for key, v in groups.items()
    }
    report["breakdown"] = dict(by)
    report["budget"] = counts(cases)
    return report


if __name__ == "__main__":
    data = generate()
    out = ROOT / "reports/atlas-inventory-v1.json"
    out.write_bytes(serialize(data))
    print(out, data["total"], data["budget"]["unchanged"]["all"])
