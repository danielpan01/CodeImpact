"""Audit all populations after inference, with explicit differences and denominators."""

import ast
import json
import keyword
import warnings
from collections import Counter, defaultdict
from itertools import chain, product
from math import comb
from statistics import mean

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_semantic_flow as reader
from scripts import semantic_metrics as m
from scripts.scope_study import ROOT, serialize
from scripts.semantic_inputs import SCREENS, historical, screened


def endpoint(witness):
    """Classify one visible path. A module endpoint does not establish a bypass."""
    path = witness["evidence_path"]
    target = path[-1]
    if target.endswith("::<module>"):
        return "test module" if is_test_file(target.partition("::")[0]) else "production module"
    return witness["kind"] + " definition"


def inventory(cases):
    buckets = defaultdict(Counter)
    rows = {}
    for cid, c in cases.items():
        pop = "fresh" if c["population"] in m.FRESH else "development"
        rows[cid] = {}
        for arm in ("receivers", "combined"):
            score = m.score(c, arm, "unchanged", "all")
            errors = {}
            for sid in score["unnecessary_picks"]:
                proof = m.witness(c, arm, sid)
                errors[sid] = dict(
                    endpoint=endpoint(proof),
                    target=proof["evidence_path"][-1],
                    observation=c["semantic"].get(sid, {}).get("reason"),
                )
            buckets[pop + "/" + arm].update(r["endpoint"] for r in errors.values())
            rows[cid][arm] = dict(fp=errors, missed=score["missed_affected"])
    return dict(by_case=rows, endpoints=dict(buckets))


def differences(cases):
    """Sparse. An absent cell retains every pick with rank and category unchanged."""
    pairs = [("receivers", a) for a in m.SUCCESSORS]
    pairs.extend((a, "combined") for a in m.REFERENCES[:-1])
    result = {}
    for cid, c in cases.items():
        changes = {}
        for pool, k in product(m.POOLS, m.LIMITS):
            scores = {arm: m.score(c, arm, pool, k) for arm in m.ARMS}
            for ref, arm in pairs:
                row = m.difference(c, ref, arm, scores[ref], scores[arm], k)
                if (
                    row["entered"]
                    or row["removed"]
                    or row["moved"]
                    or row["evidence_changes"]
                    or row["displaced"]
                ):
                    changes.setdefault(ref + "/" + arm, {}).setdefault(pool, {})[k] = row
        if changes:
            result[cid] = changes
    return result


def signs(values):
    """Exact two-sided sign test, excluding ties. No information if no differences."""
    plus = sum(v > 0 for v in values)
    minus = sum(v < 0 for v in values)
    n = plus + minus
    tail = sum(comb(n, i) for i in range(min(plus, minus) + 1))
    return dict(
        plus=plus, minus=minus, tied=len(values) - n, p=min(1.0, 2 * tail / 2**n) if n else None
    )


def paired(cases):
    result = {}
    for ref, pool, k in product(m.REFERENCES, m.POOLS, m.LIMITS):
        sample = m.sensitivity(cases, ref, pool, k)
        sample["signs"] = {
            key: signs([r[key] for r in sample["paired"].values()]) for key in ("tp", "fp")
        }
        result.setdefault(ref, {}).setdefault(pool, {})[k] = sample
    return result


def repository_macro(repos):
    output = {}
    for metric in ("precision", "recall", "f1"):
        values = [r[metric] if metric == "f1" else r[metric]["value"] for r in repos]
        usable = [v for v in values if v is not None]
        output[metric] = dict(defined=len(usable), value=mean(usable) if usable else None)
    return output


def projects(cases):
    """Some historical releases stored a capture key in the repository field."""
    names = {}
    for stage in SCREENS:
        for path in sorted(stage.DATA.glob("*.json")):
            cid = path.stem
            if cid not in cases or cases[cid]["repository"] != cid:
                continue
            archive = json.loads(path.read_bytes())
            require(
                cid not in names
                and canonical_hash(dict(label=cid, **archive["inputs"]))
                == cases[cid]["inputs_sha256"],
                "Repository join drift",
            )
            names[cid] = archive["repository"]
    return {
        cid: row | dict(repository=names.get(cid, row["repository"])) for cid, row in cases.items()
    }


def summary(cases):
    groups = m.summaries(cases, m.ARMS)
    # Keep the cases in the inventory and in their own population tables.
    # A synthetic control suite or derived projection is not another project.
    for c in cases.values():
        if c["population"] in {"authored", "derived", "control", "response-control"}:
            groups.pop("development/repository/" + c["repository"], None)
    for group in ("development", "fresh"):
        repos = [r for name, r in groups.items() if name.startswith(group + "/repository/")]
        for pool, k, arm in product(m.POOLS, m.LIMITS, m.ARMS):
            groups[group][pool][k][arm]["repository_macro"] = repository_macro(
                [r[pool][k][arm] for r in repos]
            )
    old = groups["development"]["unchanged"]["all"]["receivers"]
    require(
        (old["cases"], old["tp"], old["fp"], old["fn"], old["uncertain_selected"])
        == (408, 850, 573, 2, 376),
        "Historical inventory drift",
    )
    return groups


def forward_references(text):
    """Additional release audit. A keyword can satisfy str.isidentifier()."""
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.arg | ast.AnnAssign):
            hint = node.annotation
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            hint = node.returns
        else:
            continue
        if hint:
            for inner in ast.walk(hint):
                if isinstance(inner, ast.Constant) and isinstance(inner.value, str):
                    require(not keyword.iskeyword(inner.value), "Ambiguous forward reference")


def check_isolated_hints(cases):
    """Check the typed-client suppression family without editing the first experiment."""
    pending = {
        cid
        for cid, c in cases.items()
        if any("requested" in c["semantic"][sid].get("after", {}) for sid in c["withheld"])
    }
    if not pending:
        return

    from scripts import semantic_screen

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for (cid, _, pair, _, _), _, _ in chain(historical(), screened(semantic_screen)):
            if cid not in pending:
                continue
            require(
                canonical_hash(pair.model_dump(mode="json")) == cases[cid]["inputs_sha256"],
                "Detached import review",
            )
            for path in {row["path"] for row in cases[cid]["changes"]}:
                for snapshot in (pair.base, pair.head):
                    forward_references(snapshot.files[path])
            pending.remove(cid)
            if not pending:
                return
    require(not pending, "Missing source for import review")


def main():
    study = reader.load()
    cases = projects(study["cases"])
    check_isolated_hints(cases)
    groups = summary(cases)
    result = dict(
        version=1,
        source=reader.REPORT,
        matrix=reader.MATRIX,
        groups=groups,
        repositories={cid: c["repository"] for cid, c in cases.items()},
        errors=inventory(cases),
        changes=differences(cases),
        fresh_sensitivity=paired(cases),
        decision=study["decision"],
    )
    out = ROOT / "reports" / "semantic-flow-audit-v1.json"
    out.parent.mkdir(exist_ok=True)
    blob = serialize(result)
    out.write_bytes(blob)
    print("Unchanged uncapped TP FP FN uncertain unclassified")
    for group, arm in product(
        ("development", "fresh", "population/general", "population/enriched"), m.PRIMARY
    ):
        row = groups[group]["unchanged"]["all"][arm]
        print(
            group,
            arm,
            *(row[k] for k in ("tp", "fp", "fn", "uncertain_selected", "unclassified_selected")),
        )
    print(out.name, reader.digest(blob))


if __name__ == "__main__":
    main()
