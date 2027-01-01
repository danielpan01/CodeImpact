"""Source-only adapter to the separately developed, frozen CodeImpact Relay checkout."""

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ENGINE = "f15e7e65d940b67293687f7eadc0d1dc4e9bf339261279be03635c24d1470376"


def verified_root(root):
    """Require the actual Relay release inputs, never a path supplied by a capture."""
    manifest = (root / "datasets/relay-fresh-v1/freeze.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != ENGINE:
        raise ValueError("Different Relay freeze")
    for name, expected in json.loads(manifest)["files"].items():
        path = root / name
        if path.resolve() != path or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Relay input drift: " + name)


def run():
    root = Path.cwd()
    verified_root(root)
    sys.path[:0] = [str(root), str(root / "src")]
    from scripts import evaluate_compass, phase_manifest, relay_live, relay_prospective

    if sys.argv[1] == "dependencies":
        sources, packages = phase_manifest.closure(
            Path(__file__).resolve().parents[1],
            [
                "scripts.evaluate_product_transfer",
                "scripts.transfer_panel",
                "scripts.transfer_metrics",
            ],
        )
        return dict(sources=sources, packages=packages)

    # Never pass draft annotations, contrasts, repository IDs or queue choices.
    files = json.loads(sys.stdin.buffer.read(16_777_217))
    result = relay_live.predict(files, sys.argv[1] == "reverse")
    result.pop("timing")
    if "error" in result:
        return result
    relay_prospective.independent(files, result)
    answer = result["answer"]
    parent = answer["parent"]
    baseline = parent["baseline"]
    step = baseline["trail"][relay_prospective.vantage_arms.OPERATION]
    change = SimpleNamespace(
        former=relay_prospective.meta.journal(step), inputs={"withdrawn": step["withdrawn"]}
    )
    prior = parent["metaclass"]
    isolation = parent["isolation"]
    selected = set(isolation["orders"]["isolated"])
    result["obstacles"] = {
        sid: evaluate_compass.cause(sid in selected, sid, prior, isolation, change)
        for sid in parent["decisions"]["discovered"]
        if sid not in parent["decisions"]["direct"]
    }
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
