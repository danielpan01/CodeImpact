"""Recompute the sealed first comparison and the full per-budget tables."""

import argparse
import ast
import hashlib
import json
import warnings

from codeimpact.real_evaluate import canonical_hash, require
from scripts import receiver_metrics
from scripts import receiver_study as study
from scripts.receiver_study import DATA, ROOT, checked, digest, previous, serialize

FREEZE = "3288a0270e1c754bcecaf0b764b79239b65933bef8e2b3b07bd1fa4212facd91"
SOURCE = "d8ed9ff7090a9663ca319949935655ac7c49d3b71526efaa5ea47e18828df888"
FRESH = "b03ab54038d5fd5f104d98c3b06495b98361f5ddc72bd3a87f36e1cd898a6438"
RESOURCES = "06355a5424a9b03d157679523782a49782a1c033e3f47f440d09908848969ec7"
FIRST = "6263123dbc4642c42f8c61608b898308a7d1fd385a4f69aef64fe53c395781d5"
VIEWS = "36ce32e0092e7f637f91b680c2bc254197394770faab0739bf117a8e7fb9391d"


def check_binding(pair, proof):
    """Independently check class namespace hazards outside the frozen experiment."""
    for side, snapshot in (("before", pair.base), ("after", pair.head)):
        _, entry, target = proof[side]["path"]
        path, qualified = entry.split("::")
        owner, method = qualified.split(".")
        tree = ast.parse(snapshot.files[path])
        classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner]
        require(len(classes) == 1, "Ambiguous stored method owner")
        members = {n.name for n in classes[0].body if isinstance(n, ast.FunctionDef)}
        require(
            "classmethod" not in members
            and method in members
            and not (method.startswith("__") and not method.endswith("__"))
            and target.startswith(f"{path}::{owner}.")
            and target.rsplit(".", 1)[1] in members,
            "Unsafe stored method binding",
        )


def load():
    study.seals(FREEZE, SOURCE)
    previous.load()
    checked(DATA, "resources.json", RESOURCES)
    blind = json.loads(checked(DATA, "fresh-first.json", FRESH))
    report = json.loads(checked(DATA, "first-result.json", FIRST))
    require(
        report["review"] == blind["review"] == "draft"
        and report["version"] == blind["version"] == 1
        and report["freeze"] == blind["freeze"] == FREEZE
        and report["source"] == blind["source"] == SOURCE
        and report["blind_sha256"] == FRESH
        and report["parent"] == previous.FIRST
        and report["resources_sha256"] == RESOURCES
        and blind["cases"]
        == {cid: c for cid, c in report["cases"].items() if c["population"] == "fresh"},
        "Inconsistent holdout or release metadata",
    )
    # All stored additions in this sealed release came from the argument screen.
    # Require authenticated source for every addition, even in the read-only CLI.
    inputs = {
        canonical_hash(pair.model_dump(mode="json")): pair
        for _, pair, _ in study.argument_screen.load()
    }
    for case in report["cases"].values():
        for proof in case["added"].values():
            require(case["inputs_sha256"] in inputs, "Missing stored method source")
            check_binding(inputs[case["inputs_sha256"]], proof)
    return report


def replay(*, reverse=False, cold=False):
    load()
    blind = study.fresh(FREEZE, SOURCE, reverse=reverse, cold=cold)
    require(
        serialize(blind) == checked(DATA, "fresh-first.json", FRESH), "First fresh result drift"
    )
    history = study.development(reverse=reverse, cold=cold)
    result = study.assemble(history, blind, RESOURCES)
    require(serialize(result) == checked(DATA, "first-result.json", FIRST), "Study result drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--cold", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="invalid escape sequence", category=SyntaxWarning)
        result = replay(reverse=args.reverse, cold=args.cold)
    views = serialize(receiver_metrics.views(result, FIRST))
    require(hashlib.sha256(views).hexdigest() == VIEWS, "Budget matrix drift")
    if not args.verify_only:
        out = ROOT / "reports/receiver-dispatch-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        matrix = out.with_name("receiver-dispatch-picks-v1.json")
        matrix.write_bytes(views)
        require(digest(out) == FIRST and digest(matrix) == VIEWS, "Output changed")
    print(len(result["cases"]), "cases", FIRST)
    print("Budget tables", VIEWS)
    print("First fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()
