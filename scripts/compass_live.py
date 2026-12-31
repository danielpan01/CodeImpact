"""Source-only live adapter from shipped through milestone 104. No access to reviews."""

import warnings

from codeimpact.real_evaluate import require
from scripts import compass_decisions, compass_runtime, operation_arms, vantage_arms, vantage_run
from scripts import evaluate_cross_file_state as isolation
from scripts import evaluate_metaclass_flow as meta
from scripts import evaluate_proof_obligations as provenance
from scripts import evaluate_protection_resolution as protection


def faster(base, head, inputs):
    return operation_arms.settle(inputs, compass_runtime.study(base, head, inputs))


def predict(files, *, reverse=False, optimized=False):
    require(files.keys() == {"base", "head", "capture"}, "Not a pair of source snapshots")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        decide, check = vantage_run.rules()
        result = vantage_arms.apply(files, faster if optimized else decide, check, reverse, True)
        require(
            not result["unavailable"] and result["audit"] == "passed",
            "Parent unavailable: " + str(result["unavailable"]) + result["audit"],
        )
        return finish(files, result, reverse)


def finish(files, result, reverse):
    step = result["trail"][vantage_arms.OPERATION]
    source = step["source"]
    base, head = (dict(sorted(files[k].items(), reverse=reverse)) for k in ("base", "head"))
    settings = {k: operation_arms.captured(files[k], files["capture"], k) for k in ("base", "head")}
    inputs = dict(
        tests=source["tests"],
        direct=source["direct"],
        parent=source["order"],
        evidence=source["kinds"],
        protected=source["protected"],
        withdrawn=step["withdrawn"],
        settings=settings,
    )
    orders = {a: result["orders"][a] for a in meta.NEW}
    orders["parent"] = result["orders"][vantage_arms.PARENT]
    change = meta.Change(meta.VANTAGE, base, head, inputs, source, meta.journal(step), orders)
    key = "source"
    batch = {key: change}
    prior = meta.predict(batch, reverse=reverse)[0]
    shipped = {key: result["orders"]["shipped"]}
    saved = {key: protection.levels(result["trail"]["meridian"])}
    earlier = protection.predict(prior, shipped, batch, saved)[key]
    cross = isolation.predict(prior, shipped, {key: earlier["orders"]["resolved"]}, batch, saved)[
        0
    ][key]
    before = cross["orders"]["isolated"]
    cuts = {}
    if earlier["tests"]:
        _, cuts = provenance.study(
            (
                base,
                head,
                inputs,
                change.former,
                saved[key],
                earlier["tests"],
                cross["tests"],
                before,
            )
        )
    proposal = [s for s in before if not cuts.get(s, {}).get("withdrawn")]
    row = compass_decisions.compose(change, prior[key], cross, proposal)
    row.update(discovered=sorted(source["tests"]), shipped_kinds=result["evidence"]["shipped"])
    return dict(
        decisions=row,
        baseline=result,
        metaclass=prior[key],
        resolution=earlier,
        isolation=cross,
        obligations=cuts,
    )
