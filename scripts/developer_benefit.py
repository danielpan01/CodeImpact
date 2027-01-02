"""Build a local, counterbalanced pilot and score voluntarily returned sessions."""

import argparse
import hashlib
import json
import statistics
import tempfile
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import developer_tasks
from scripts.review_report import read

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "studies/developer-benefit-v1"
OUTPUT = ROOT / "reports/milestone-7"
LIMIT = 180_000
SLOTS = tuple(f"P{i:02}" for i in range(1, 9))
# Williams design. Every ordered pair of distinct tasks is adjacent once in these four rows.
ORDERS = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))
CONDITIONS = ("source", "assisted")


def schedule(slot):
    require(slot in SLOTS, "Unknown assignment")
    pair, reverse = divmod(SLOTS.index(slot), 2)
    names = tuple(developer_tasks.CASES)
    return [
        (names[i], CONDITIONS[int(pos in (1, 2)) ^ reverse]) for pos, i in enumerate(ORDERS[pair])
    ]


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def design():
    files = [
        Path(__file__),
        Path(developer_tasks.__file__),
        STUDY / "PROTOCOL.md",
        STUDY / "task.html",
    ]
    return {
        "files": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in files},
        "assignments": {s: schedule(s) for s in SLOTS},
        "limit_ms": LIMIT,
    }


def materials():
    """Check all displayed evidence against the version frozen before collection."""
    tasks = {k: developer_tasks.public_task(k, True) for k in developer_tasks.CASES}
    manifest = design() | {
        "cards": {k: digest(encode(v).encode()) for k, v in tasks.items()},
        "choices": {k: v["choices"] for k, v in tasks.items()},
    }
    require(encode(manifest) == encode(read(STUDY / "manifest.json")), "Study materials changed")
    return digest(encode(manifest).encode()), manifest, tasks


def render(slot, study, cards, *, preview=False):
    tasks = []
    for name, condition in schedule(slot):
        task = dict(cards[name], condition=condition)
        if condition == "source":
            task.pop("advice")
        tasks.append(task)
    payload = dict(slot="preview" if preview else slot, study=study, limit_ms=LIMIT, tasks=tasks)
    template = (STUDY / "task.html").read_text(encoding="utf-8")
    require(template.count("<!--DATA-->") == 1, "Study template changed")
    return template.replace("<!--DATA-->", encode(payload).replace("<", r"\u003c"))


def prepare(output):
    require(not output.exists() and not output.is_symlink(), "Use a new output directory")
    study, manifest, cards = materials()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as parent:
        bundle = Path(parent) / "sessions"
        bundle.mkdir()
        for slot in SLOTS:
            page = render(slot, study, cards)
            (bundle / f"{slot}.html").write_text(page, encoding="utf-8")
        for name, slot in (("preview", "P01"), ("preview-inverse", "P02")):
            page = render(slot, study, cards, preview=True)
            (bundle / f"{name}.html").write_text(page, encoding="utf-8")
        (bundle / "manifest.json").write_text(encode(manifest) + "\n", encoding="utf-8")
        require(not output.exists() and not output.is_symlink(), "Output exists")
        bundle.rename(output)
    return study


def validate_session(data, study, cards):
    require(set(data) == {"slot", "study", "consent", "trials"}, "Unexpected session fields")
    require(data["consent"] is True and data["study"] == study, "Consent or study mismatch")
    plan = schedule(data["slot"])
    trials = data["trials"]
    require(type(trials) is list and len(trials) == len(plan), "Incomplete session")
    for row, (name, condition) in zip(trials, plan, strict=True):
        require(
            type(row) is dict
            and set(row)
            == {
                "id",
                "condition",
                "ms",
                "interrupted",
                "status",
                "pick",
                "skip_suite",
                "confidence",
            }
            and (row["id"], row["condition"]) == (name, condition),
            "Unexpected trial or order",
        )
        ms = row["ms"]
        require(
            type(ms) is int and 0 < ms <= LIMIT and type(row["interrupted"]) is bool,
            "Invalid timing",
        )
        if row["status"] == "answered":
            require(
                ms < LIMIT
                and row["pick"] in [*cards[name]["choices"], "none"]
                and type(row["skip_suite"]) is bool
                and row["confidence"] in ("low", "medium", "high"),
                "Invalid answer",
            )
        else:
            require(
                (
                    (row["status"] == "timeout" and ms == LIMIT)
                    or (row["status"] == "pass" and ms < LIMIT)
                )
                and all(row[k] is None for k in ("pick", "skip_suite", "confidence")),
                "Invalid nonresponse",
            )


def score_trial(row):
    correct = row["pick"] == developer_tasks.CASES[row["id"]]["key"]
    safe = correct and row["skip_suite"] is False
    return Counter(
        trials=1,
        answered=int(row["status"] == "answered"),
        passes=int(row["status"] == "pass"),
        timeouts=int(row["status"] == "timeout"),
        interrupted=int(row["interrupted"]),
        correct=int(correct),
        safe_correct=int(safe),
        skip_suite=int(row["skip_suite"] is True),
        confident_errors=int(not correct and row["confidence"] == "high"),
        elapsed_ms=row["ms"],
        penalized_ms=row["ms"] if safe else LIMIT,
    )


def summarize(sessions):
    """Participants are the paired units. Retain every pass, timeout and interruption."""
    arms = {k: Counter() for k in CONDITIONS}
    tasks = {n: {k: Counter() for k in CONDITIONS} for n in developer_tasks.CASES}
    paired = []
    for data in sessions:
        counts = {k: Counter() for k in CONDITIONS}
        for row in data["trials"]:
            arm = row["condition"]
            scores = score_trial(row)
            counts[arm].update(scores)
            arms[arm].update(scores)
            tasks[row["id"]][arm].update(scores)
        a, b = (counts[k] for k in CONDITIONS)
        require(a["trials"] == b["trials"] == 2, "Unpaired observation")
        paired.append(
            dict(
                first=data["trials"][0]["condition"],
                interrupted=bool(a["interrupted"] + b["interrupted"]),
                correct_gain=b["correct"] - a["correct"],
                safe_gain=b["safe_correct"] - a["safe_correct"],
                elapsed_ms_saved=(a["elapsed_ms"] - b["elapsed_ms"]) / 2,
                penalized_ms_saved=(a["penalized_ms"] - b["penalized_ms"]) / 2,
            )
        )

    def contrasts(pairs):
        if not pairs:
            return None
        result = {"participants": len(pairs)}
        for metric in ("correct_gain", "safe_gain", "elapsed_ms_saved", "penalized_ms_saved"):
            values = [p[metric] for p in pairs]
            result[metric] = dict(
                median=statistics.median(values),
                positive=sum(v > 0 for v in values),
                tied=values.count(0),
                negative=sum(v < 0 for v in values),
            )
        return result

    return dict(
        totals=arms,
        tasks=tasks,
        paired=contrasts(paired),
        uninterrupted=contrasts([p for p in paired if not p["interrupted"]]),
        first_condition={k: contrasts([p for p in paired if p["first"] == k]) for k in CONDITIONS},
    )


def evaluate(directory, confirmed=False):
    # The live analyzer can evolve after enrollment. Score against the issued version.
    manifest = read(STUDY / "manifest.json")
    require(encode(manifest | design()) == encode(manifest), "Study design changed")
    study = digest(encode(manifest).encode())
    cards = {k: {"choices": v} for k, v in manifest["choices"].items()}
    require(directory.is_dir() and not directory.is_symlink(), "Use a responses directory")
    sessions = {}
    for path in sorted(directory.iterdir()):
        if path.name == ".DS_Store":
            continue
        require(
            path.suffix == ".json"
            and not path.is_symlink()
            and path.is_file()
            and path.stat().st_size <= 8192,
            "Expected only small response files",
        )
        data = read(path)
        validate_session(data, study, cards)
        slot = data["slot"]
        require(slot not in sessions, "Duplicate assignment")
        sessions[slot] = data
    require(not sessions or confirmed, "Confirm distinct, consenting developer sessions first")
    missing = sorted(set(SLOTS) - sessions.keys())
    output = dict(
        study=study,
        participants=len(sessions),
        missing=missing,
        status="no observations" if not sessions else "incomplete" if missing else "complete pilot",
        decision=None,
        results=None,
    )
    if sessions:
        results = summarize([sessions[k] for k in sorted(sessions)])
        output["results"] = results
        if not missing:
            source, assisted = (results["totals"][k] for k in CONDITIONS)
            paired = results["paired"]
            output["decision"] = dict(
                better_decisions=paired["safe_gain"]["median"] > 0
                and assisted["safe_correct"] > source["safe_correct"]
                and assisted["correct"] >= source["correct"],
                faster=paired["elapsed_ms_saved"]["median"] > 0
                and paired["penalized_ms_saved"]["median"] > 0,
                no_added_false_assurance=all(
                    assisted[k] <= source[k] for k in ("skip_suite", "confident_errors")
                ),
            )
            output["decision"]["joint_signal"] = all(output["decision"].values())
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare")
    build.add_argument("--output", type=Path, default=OUTPUT / "sessions")
    score = commands.add_parser("score")
    score.add_argument("--responses", type=Path, default=OUTPUT / "responses")
    score.add_argument("--confirm-human", action="store_true")
    args = cli.parse_args()
    try:
        if args.command == "prepare":
            print("Prepared", prepare(args.output), "in", args.output)
        else:
            print(
                json.dumps(evaluate(args.responses, args.confirm_human), indent=2, sort_keys=True)
            )
    except (ValueError, OSError) as exc:
        cli.exit(2, f"Study error: {exc}\n")


if __name__ == "__main__":
    main()
