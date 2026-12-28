"""Build and replay the three allowlisted reports for the static walkthrough."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from codeimpact.analyzer import analyze
from codeimpact.demo import demo_request
from codeimpact.models import AnalysisRequest, Snapshot
from codeimpact.real_evaluate import require
from scripts.review_report import normalize, read

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "web/demo-dist/CodeImpact"
CAPTURE = ROOT / "datasets/horizon-v1/screen/horizon_133.json"
# Pin both source inventories, revision identities and the identical MIT notices.
CAPTURE_HASH = "9c20df7d24bf69db326a85f7370d05b5f4b0cab785ff240ef1cd4f8c512d48d8"


def feed_input(path: Path) -> tuple[AnalysisRequest, str]:
    case = read(path)
    require(
        hashlib.sha256(json.dumps(case, sort_keys=True).encode()).hexdigest() == CAPTURE_HASH,
        "Unapproved RSS capture",
    )
    before, after = (case["revisions"][side]["receipt"] for side in ("base", "head"))
    notice = before["license"]
    require(notice == after["license"] and notice["spdx"] == "MIT", "Missing MIT notice")
    base = before["commit"]["sha"]
    head = after["commit"]["sha"]
    project = case["repository"]
    label = f"{project} · {base[:8]} → {head[:8]}"
    attribution = f"{project}\nBefore {base}\nAfter {head}\n\n{notice['text']}"
    return AnalysisRequest(**case["inputs"], label=label), attribution


def lookup_input() -> AnalysisRequest:
    def snapshot(rate: str) -> Snapshot:
        return Snapshot(
            files={
                "rates.py": f"def standard(total):\n    return total * {rate}\n",
                "tests/test_rates.py": (
                    "from importlib import import_module\n\n"
                    "def test_standard_rate():\n"
                    '    rate = getattr(import_module("rates"), "standard")\n'
                    "    assert rate(100) == 5\n"
                ),
            }
        )

    return AnalysisRequest(
        base=snapshot("0.05"), head=snapshot("0.08"), label="Dynamic lookup · rate 5% → 8%"
    )


def inputs():
    feed, notice = feed_input(CAPTURE)
    return {"checkout": demo_request(), "feed": feed, "lookup": lookup_input()}, notice


def generate(directory: Path) -> None:
    cases, notice = inputs()
    for name, pair in cases.items():
        report = analyze(pair).model_dump(mode="json")
        (directory / f"{name}.json").write_text(json.dumps(report), encoding="utf-8")
    (directory / "NOTICE.txt").write_text(notice, encoding="utf-8")


def verify(directory: Path) -> None:
    cases, notice = inputs()
    allowed = {"index.html", "assets", "NOTICE.txt", *(f"{name}.json" for name in cases)}
    for path in directory.rglob("*"):
        relative = path.relative_to(directory).as_posix()
        asset = re.fullmatch(r"assets/[\w-]+\.(js|css|svg)", relative)
        require(not path.is_symlink() and (relative in allowed or asset), "Unexpected demo file")
    require((directory / "NOTICE.txt").read_text(encoding="utf-8") == notice, "Wrong MIT notice")
    for name, pair in cases.items():
        recorded = read(directory / f"{name}.json")
        expected = analyze(pair).model_dump(mode="json")
        require(normalize(recorded) == normalize(expected), f"Report differs on replay: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Replay without rewriting output")
    args = parser.parse_args()
    (verify if args.verify else generate)(OUTPUT)
