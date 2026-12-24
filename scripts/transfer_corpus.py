"""The immutable regression set and the new, separately counted authored controls."""

import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_retry_policy as policy
from scripts import (
    policy_validation,
    transfer_controls,
    transfer_exit_controls,
    transfer_setup_controls,
)
from scripts.evaluate_annotation_impact import source_records
from scripts.evaluate_formatter_exports import receipt
from scripts.transfer_reference import DATA, checked, settings
from scripts.transfer_replay import run_case
from scripts.transfer_validation import ENGINES

REPOS = {
    "tomli_io": "hukkin/tomli-w",
    "tomli_mapping": "hukkin/tomli-w",
    "tomli_future": "hukkin/tomli-w",
    "tomli_load": "hukkin/tomli",
    "termcolor_rgb": "termcolor/termcolor",
    "humanize_private": "python-humanize/humanize",
    "cachetools_locked": "tkem/cachetools",
    "backoff_giveup": "litl/backoff",
    "backoff_limits": "litl/backoff",
    "riprova_timeout": "h2non/riprova",
    "aioretry_policy": "kaelzhang/python-aioretry",
}


def examples():
    for prefix, source in (
        ("dispatch", transfer_controls),
        ("exit", transfer_exit_controls),
        ("setup", transfer_setup_controls),
    ):
        for key, (pair, labels) in source.examples().items():
            yield (
                "transfer-" + prefix + "-" + key,
                "control",
                pair,
                source_records(pair, labels),
                {},
            )


def controls():
    return {
        cid: dict(inputs_sha256=canonical_hash(pair.model_dump(mode="json")), records=records)
        for cid, _, pair, records, _ in examples()
    }


def development(opts, implementation, *, reverse=False):
    history = json.loads(receipt(policy.DATA, policy.FIRST_SIZE, policy.FIRST))["cases"]
    cases = {}
    for item in policy_validation.inputs(opts):
        cid, pop = item[:2]
        require(cid not in cases and cid in history, "Unexpected regression")
        repo = (
            REPOS[cid]
            if pop == "regression"
            else (
                "python-humanize/humanize (projection)"
                if pop == "derived"
                else "historical examples"
            )
        )
        cases[cid] = run_case(
            item, opts, implementation, repo, reverse=reverse, history=history[cid], arms=ENGINES
        )
    require(len(cases) == len(history) == 281, "Incomplete regression inventory")
    for item in examples():
        require(item[0] not in cases, "Repeated control")
        cases[item[0]] = run_case(
            item, opts, implementation, "new examples", reverse=reverse, arms=ENGINES
        )
    return cases


def frozen(digest):
    opts, implementation = settings()
    lock = json.loads(checked(DATA, "freeze.json", digest))
    for name, sha in lock["files"].items():
        checked(DATA.parents[1], name, sha)
    require(
        lock["settings"] == opts
        and lock["reference"] == implementation
        and lock["arms"] == list(ENGINES)
        and lock["controls"] == controls(),
        "Successor freeze drift",
    )
    return opts, implementation
