"""The receipt of the scenario campaign, and the tables of SCENARIOS.md that come from it.

    python -m scripts.scenario_receipt            compare report, receipt and document
    python -m scripts.scenario_receipt --write    renew receipt and tables from the full report

The report and the saved answers are large and stay in the ignored folder `reports`. The receipt
keeps the counts, the limits and the digests of every program that took part. This module only
reads what the campaign saved. It asks no producer and no checker.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict, deque
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from scripts import scenario_model as model
from scripts import scenario_run as run

REPORT = run.REPORTS / "scenario_campaign.json"
DATA = run.ROOT / "datasets" / "operation-reach-v1"
RECEIPT, DOCUMENT = DATA / "scenarios.json", DATA / "SCENARIOS.md"
GAP = "*Open. Filled by `scripts/scenario_receipt.py` after both parts of the campaign.*"
REASONS = 12  # as many refusals of right claims are listed one by one

# What varies in a family. The builders are in scenario_model.py.
FAMILIES = {
    "wide": "every two values of twelve dimensions",
    "exception": "binding, error and handler policy",
    "implicit": "special methods that an operator or a built-in function calls",
    "stage": "layout, owner, marks and setup",
    "order": "two changes in one test",
    "flow": "one or two steps before the change",
    "guard": "optional modules, names and features of a release",
    "resolution": "inheritance with up to five classes",
    "change": "form of the edit",
    "access": "way to the changed callable",
    "patch": "patches and the moment when they are active",
    "startup": "changes that run during import",
    "loop": "event loops",
    "value": "values that decide a branch",
    "rows": "parameter rows",
    "outside": "outside code and callbacks",
    "scope": "scopes of a name",
}

# Why a claim is wrong. The document has one program for each group.
CAUSES = {
    "event loop": "calls to `asyncio` with or without a running loop",
    "always fails": "a class statement or a call that always raises",
    "release": "an answer that depends on the release of Python",
    "same object": "two equal data classes that hold the same object",
    "missing entry": "a newer feature without its `dependency` entry",
    "other": "anything else",
}

# What the programs behind a refusal of a right claim have in common, by the checker's words.
FORMS = (
    ("outside code does not receive", "a project function goes to `mock.patch` or `wraps=`"),
    ("binding at", "a changed `def` or name in a branch that does not run during import"),
    ("the test enters", "a callback for `atexit`, or `'{}'.format(obj)`"),
    ("operation at", "a file as context manager, or a handler behind one that took the error"),
    ("gap at", "a file as context manager"),
    ("a script ends without", "a size hint, or an outside call before the change"),
    ("runpy.run_module", "`runpy` runs before the change"),
    ("arrives at", "a changed fixture: the two sides name different parts of one edit"),
    ("every script ends in", "a conversion with `__int__`, `__index__` or `__complex__`"),
    ("the assumption dependency", "a newer name that a claim takes for granted"),
    ("the assumption", "an undecided assertion before the change"),
    ("differs between releases", "`aiter` and `anext` under a handler"),
    ("a class statement that can fail", "an enum class that is made inside a function"),
    ("the runner skips", "a skip mark that depends on the platform"),
)


RIGHT = ("a claim is right", "given", "wrong")

# The scenarios that show a repaired defect, by the number of its row in the document. One entry
# is a family, a dimension and its values.
REPAIRED: dict[int, tuple[tuple[str, str, set[str]], ...]] = {
    1: (
        (
            "guard",
            "asked",
            {"package", "package alias", "package module", "package part", "loaded package"},
        ),
        ("guard", "asked", {"platform module", "platform name", "release module", "release name"}),
    ),
    2: (("guard", "asked", {"new builtin", "new method", "new operator", "new argument"}),),
    3: (("value", "before", {"fact float total yes", "fact float total no"}),),
    4: (("access", "access", {"class property"}),),
    5: (("access", "access", {"protocol check"}),),
    6: (("value", "before", {"fact timeout passes yes", "fact timeout passes no"}),),
    8: (("implicit", "method", {"keys", "__index__", "__hash__", "__radd__"}),),
    9: (("implicit", "use", {"percent"}),),
    10: (("implicit", "use", {"nothing popped", "same lists", "same member", "tuple"}),),
    11: (("implicit", "use", {"iterable", "iterable class", "iterable case", "callable"}),),
    16: (("stage", "marks", {"xfail", "xfail idle"}),),
    18: (("rows", "style", {"rows", "stacked", "fixture rows", "class rows"}),),
    19: (("flow", "before", {"assert caught"}),),
    20: (("patch", "tool", {"monkeypatch object", "monkeypatch name", "monkeypatch context"}),),
    21: (("stage", "layout", {"stale module", "twin roots", "test shadow"}),),
}


def need(truth: Any, message: str) -> None:
    if not truth:
        raise SystemExit(message)


# Read the campaign


def results(report: dict[str, Any]) -> Iterator[run.Result]:
    """Every scenario of the campaign with the saved answers."""
    top = run.REPORTS / "scenario_campaign" / report["model"]
    claims = top / report["versions"]["producer run"]
    files = run.Campaign(top, claims, claims / report["versions"]["checkers"])
    rows = json.loads((top / "scenarios.json").read_text())["rows"]
    for start in range(0, len(rows), run.SHARD_CASES):
        number = start // run.SHARD_CASES
        said, answers = run.claims_of(files, number), {}
        for key, texts, forged in json.loads((files.answers / f"{number:04}.json").read_text()):
            answers[key] = run.Answers(tuple(texts), forged)
        for key, family, choice, outcome in rows[start : start + run.SHARD_CASES]:
            yield family, choice, outcome, key, said[key], answers.get(key)


def hinted(family: str, choice: dict[str, str]) -> bool:
    """`list(obj)` asks `__len__` for a size hint. The contract grants no arrival there."""
    if family != "implicit" or choice["method"] != "__len__":
        return False
    first, *later = (set(lookup.split()) for lookup in model.USES[choice["use"]][1:])
    return "__iter__" in first and any({"__len__", "-"} <= names for names in later)


def repaired(scenario: model.Scenario) -> Iterator[int]:
    """The repaired defects that this scenario would bring up again."""
    shown = {*run.values(scenario)}
    for row, entries in REPAIRED.items():
        for family, name, options in entries:
            if family == scenario.family and shown & {(name, value) for value in options}:
                yield row


def cause(family: str, choice: dict[str, str], kind: str) -> str:
    """The group of a wrong claim. It follows from the choice, not from a list of cases."""
    if family == "loop":
        return "event loop"
    facts = re.findall(r"\bfact (.+?) (?:yes|no)\b", choice.get("before", ""))
    if family == "value" and facts:
        if facts[0] == "shared field":
            return "same object"
        holds = model.FACTS[facts[0]][2]
        return "release" if "on " in holds else "always fails"
    return "missing entry" if kind == "assumption" else "other"


def tally(rows: Iterable[run.Result]) -> dict[str, Any]:
    """Counts per family, wrong claims per group, false records and refused right claims."""
    families: dict[str, Counter[str]] = defaultdict(Counter)
    wrong: dict[str, Counter[str]] = defaultdict(Counter)
    refused: Counter[tuple[str, str]] = Counter()
    examples: dict[tuple[str, str], dict[str, Any]] = {}
    false: Counter[str] = Counter()
    hints: Counter[str] = Counter()
    shown: dict[str, set[Any]] = defaultdict(set)
    kept: dict[int, Counter[str]] = {name: Counter() for name in REPAIRED}
    for family, choice, outcome, _, row, answers in rows:
        line, said = families[family], answers.claims if answers else ()
        scenario = model.Scenario(family, tuple(choice.items()))
        shown[family] |= {*run.values(scenario)}
        for name in repaired(scenario):
            kept[name]["scenarios"] += 1
            kept[name]["a claim is right"] += outcome != "undecided"
            kept[name]["given"] += bool(row.claims) and not row.violations
            kept[name]["wrong"] += len(row.violations)
        ending = run.final(row, answers)
        line["distinct"] += 1
        line["no claim"] += ending == "rejected"
        line["timed out"] += ending == "timed out"
        line["not run"] += ending == "not run"
        line["crashed"] += row.status == "crashed" or any(s.startswith("crash") for s in said)
        line["wrong"] += len(row.violations)
        for claim, answer in zip(row.claims, said, strict=False):
            side = "avoidance" if claim == "avoided" else "reach"
            line[side] += 1
            line["unverified"] += answer != "accepted"
            if side == "reach" and hinted(family, choice):
                hints["accepted" if answer == "accepted" else "refused"] += 1
            if answer != "accepted" and not row.violations:
                group = side, run.shape(answer)
                refused[group] += 1
                examples.setdefault(group, {"family": family, "choice": choice})
        for found in row.violations:
            about = found["kind"]
            kind = "assumption" if "assumption" in about else "reach"
            kind = "avoidance" if about.startswith("avoidance") else kind
            answer = said[-1 if kind == "avoidance" else 0]
            group = wrong[cause(family, choice, kind)]
            group[kind] += 1
            group["accepted" if answer == "accepted" else "refused"] += 1
        if row.forged:
            word = answers.forged.partition(":")[0] if answers else ""
            false["accepted" if word == "accepted" else "refused"] += 1
    groups = sorted(refused.items(), key=lambda item: (-item[1], item[0]))
    return {
        "families": {
            name: {**line, "grammar values": len(shown[name])} for name, line in families.items()
        },
        "wrong claims": {name: dict(line) for name, line in sorted(wrong.items())},
        "false avoidance records": {"built": false.total(), **dict(false)},
        "reach claims by a size hint": dict(hints),
        "repaired forms": {str(name): dict(line) for name, line in kept.items()},
        "right claims refused": [
            {"claim": side, "answer": answer, "count": n, "example": examples[side, answer]}
            for (side, answer), n in groups[:REASONS]
        ],
        "right claims refused for other reasons": {
            "reasons": len(groups[REASONS:]),
            "count": sum(n for _, n in groups[REASONS:]),
        },
    }


def targets() -> dict[str, Any]:
    """The pairs and products that the grammar asks for. It builds them again, 20 seconds."""
    pairs = model.Pairs()
    deque(model.pairwise(pairs), maxlen=0)
    by = Counter(f"{a} x {b}" for a, _, b, _ in pairs.excluded)
    bindings = len(model.BINDINGS) + 1  # and a call without arguments
    asked = {
        "exception": bindings * len(model.ERRORS) * len(model.POLICIES),
        "stage": len(model.LAYOUTS) * len(model.OWNERS) * len(model.MARKS) * len(model.SETUPS),
    }
    covered: dict[str, set[Any]] = {name: set() for name in asked}
    for found in model.targeted():
        if found.family in covered:
            covered[found.family].add(tuple(item for item in found.choice if item[0] != "site"))
    return {
        "pairs": {
            "total": pairs.total,
            "excluded": len(pairs.excluded),
            "open": sum(map(len, pairs.open.values())),
            "excluded by dimensions": dict(by.most_common()),
        },
        "products": {
            name: {"total": asked[family], "covered": len(covered[family])}
            for family, name in (
                ("exception", "binding x error x policy"),
                ("stage", "layout x owner x marks x setup"),
            )
        },
    }


# Digests


def listing(paths: Iterable[Path]) -> dict[str, Any]:
    """One digest for some files, as `shasum -a 256 FILES | shasum -a 256` gives it."""
    names = sorted(str(path.relative_to(run.ROOT)) for path in paths)
    lines = (f"{hashlib.sha256((run.ROOT / n).read_bytes()).hexdigest()}  {n}\n" for n in names)
    return {"files": len(names), "sha256": hashlib.sha256("".join(lines).encode()).hexdigest()}


def digests() -> dict[str, dict[str, Any]]:
    """The programs as they are now."""
    scripts = run.ROOT / "scripts"
    return {
        "producer": listing(scripts.glob("operation_*.py")),
        "reach checker": listing(run.modules("reach_check")),
        "avoidance checker": listing(run.modules("avoid_check")),
        "scenario model": listing([scripts / "scenario_model.py"]),
        "campaign": listing([scripts / "scenario_run.py"]),
    }


# Receipt and document


def identity(report: dict[str, Any]) -> dict[str, str]:
    """The versions of a campaign, which are the names of its folders."""
    return {"model": report["model"], **report["versions"]}


def receipt(report: dict[str, Any]) -> dict[str, Any]:
    """Everything that Git keeps of a campaign."""
    need(report["mode"] == "full", f"The report is a {report['mode']}, not a full run")
    need(not report["stopped"], f"The campaign stopped early: {report['stopped']}")
    need(not report["changed while running"], "A program changed while the campaign ran")
    need(report["counts"]["not run"] == 0, "Some scenarios did not run")
    present = run.version("scenario_model"), run.version(*run.PRODUCER), run.version(*run.CHECKERS)
    known = report["model"], report["producer"], report["checker files"]
    need(present == known, "The programs changed since the campaign, so their digests are lost")
    found = tally(results(report))
    for name, line in found["families"].items():
        line["generated"] = report["families"][name]["generated"]
    return {
        "version": 1,
        "source": "reports/scenario_campaign.json, written by scripts/scenario_run.py",
        "campaign": identity(report),
        "seeds": {
            "choice of scenarios": "none, every product is enumerated in a fixed order",
            "names and spellings": "the text of the choice seeds random.Random",
            "order of the shards": "SHA-256 of the normalized event record",
            "PYTHONHASHSEED": "without effect, the make targets use 11",
        },
        "digests": digests(),
        "limits": report["limits"],
        "counts": report["counts"],
        **found,
        **targets(),
        "unmet coverage": report["unmet coverage"],
    }


def number(value: int) -> str:
    return f"{value:,}" if value else "0"


def grid(head: list[str], *lines: list[Any]) -> list[str]:
    """A table. Text stands left, numbers stand right."""
    first = lines[0] if lines else head
    rule = ["---" if isinstance(cell, str) else "---:" for cell in first]
    cells = [[number(c) if isinstance(c, int) else c for c in line] for line in lines]
    return ["| " + " | ".join(line) + " |" for line in (head, rule, *cells)]


def form(answer: str) -> str:
    return next((text for words, text in FORMS if words in answer), "")


def tables(kept: dict[str, Any]) -> dict[str, list[str]]:
    """The blocks of the document, from the receipt alone."""
    names = ("generated", "distinct", "reach", "avoidance", "no claim", "unverified")
    names += ("timed out", "crashed", "wrong")
    lines = [
        [f"`{name}`", FAMILIES[name], *(kept["families"][name].get(key, 0) for key in names)]
        for name in sorted(kept["families"], key=lambda n: -kept["families"][n]["distinct"])
    ]
    total = ["**all**", "", *(sum(line[i + 2] for line in lines) for i in range(len(names)))]
    head = ["Family", "What varies", *(name.capitalize() for name in names)]
    kinds = ("avoidance", "reach", "assumption", "refused", "accepted")
    wrong = [
        [CAUSES[name], *(kept["wrong claims"][name].get(kind, 0) for kind in kinds)]
        for name in CAUSES
        if name in kept["wrong claims"]
    ]
    pairs, false = kept["pairs"], kept["false avoidance records"]
    rest = kept["right claims refused for other reasons"]
    covered = [
        ["two values of different dimensions", pairs["total"], pairs["excluded"], pairs["open"]],
        *(
            [name.replace(" x ", " × "), row["total"], row["total"] - row["covered"], 0]
            for name, row in kept["products"].items()
        ),
    ]
    hints = kept["reach claims by a size hint"]
    return {
        "hints": [
            f"The producer claims {number(sum(hints.values()))} arrivals of this kind. The checker "
            f"refused {number(hints.get('refused', 0))} and accepted "
            f"{number(hints.get('accepted', 0))}."
        ],
        "families": grid(head, *lines, total),
        "wrong": grid(
            ["Cause", "False avoidance", "False reach", "Entry missing", "Refused", "Accepted"],
            *wrong,
        ),
        "false records": [
            f"The campaign built {number(false['built'])} false avoidance records. The checker "
            f"refused {number(false.get('refused', 0))} and accepted "
            f"{number(false.get('accepted', 0))}."
        ],
        "repaired": grid(
            ["Row above", "Scenarios", "A claim is right", "Right claims given", "Wrong claims"],
            *(
                [f"{name}", *(line[key] for key in ("scenarios", *RIGHT))]
                for name, line in sorted(
                    kept["repaired forms"].items(), key=lambda row: int(row[0])
                )
            ),
        ),
        "coverage": grid(["Target", "Combinations", "Excluded", "Open"], *covered),
        "refused": grid(
            ["Claim", "The checker says", "Program", "Claims"],
            *(
                [row["claim"], f"`{row['answer']}`", form(row["answer"]), row["count"]]
                for row in kept["right claims refused"]
            ),
            ["both", f"{rest['reasons']} other answers", "", rest["count"]],
        ),
    }


def fill(page: str, found: dict[str, list[str]] | None) -> str:
    """Renew the text between `<!-- table NAME -->` and `<!-- end NAME -->`, or mark it as open."""
    out: list[str] = []
    name = ""
    for row in page.splitlines():
        if not name:
            out.append(row)
            if match := re.fullmatch(r"<!-- table (.+) -->", row):
                name = match[1]
                need(found is None or name in found, f"Unknown table {name}")
                out += ["", *(found[name] if found else [GAP]), ""]
        elif row == f"<!-- end {name} -->":
            out.append(row)
            name = ""
    need(not name, f"Table {name} has no end")
    return "\n".join(out) + "\n"


def disagreements(kept: dict[str, Any], report: dict[str, Any]) -> list[str]:
    """Totals of the receipt against the totals that the campaign wrote by itself."""
    checked, lines = report["checkers"], kept["families"]
    false = checked["false avoidance records"]
    pairs = {name: kept["pairs"][name] for name in ("total", "excluded", "open")}
    wrong = Counter[str]()
    for line in kept["wrong claims"].values():
        wrong.update(line)
    said = {"accepted": 0, "refused": 0}
    for answers in checked["answers"].values():
        said = {name: said[name] + answers.get(name, 0) for name in said}
    compared = {
        "counts": (kept["counts"], report["counts"]),
        "limits": (kept["limits"], report["limits"]),
        "pairs": (pairs, report["pairs of the general grammar"]),
        "families": (
            {name: [line["generated"], line["distinct"]] for name, line in lines.items()},
            {
                name: [line["generated"], line["unique"]]
                for name, line in report["families"].items()
            },
        ),
        "refused claims": (sum(line["unverified"] for line in lines.values()), said["refused"]),
        "wrong claims": (
            [wrong["refused"] + wrong["accepted"], wrong["accepted"]],
            [
                len(report["violations"]),
                sum(found["checker"] == "accepted" for found in report["violations"]),
            ],
        ),
        "false records": (
            [kept["false avoidance records"].get(name, 0) for name in ("built", "accepted")],
            [sum(false["answers"].values()), len(false["accepted"])],
        ),
    }
    return [f"{name} differ from the report" for name, (a, b) in compared.items() if a != b]


def differences(kept: dict[str, Any], page: str, report: dict[str, Any] | None) -> list[str]:
    """What does not fit together. Without a report only receipt and page are compared."""
    found = []
    if fill(page, tables(kept)) != page:
        found.append("SCENARIOS.md does not show the numbers of scenarios.json")
    present = digests()
    found += [
        f"the {n} changed since the campaign" for n in present if kept["digests"][n] != present[n]
    ]
    if report is None:
        return found
    if kept["campaign"] != identity(report):
        return [*found, "the report belongs to another campaign"]
    found += disagreements(kept, report)
    fresh = json.loads(json.dumps(tally(results(report))))
    for name, line in fresh["families"].items():
        line["generated"] = report["families"][name]["generated"]
    return found + [
        f"{name} differ from the saved answers" for name in fresh if kept[name] != fresh[name]
    ]


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--write", action="store_true", help="renew receipt and tables")
    options = parser.parse_args(arguments)
    report = json.loads(REPORT.read_text()) if REPORT.exists() else None
    if options.write:
        need(report, f"{REPORT} is missing. Run make scenarios-full first")
        assert report is not None
        kept = json.loads(json.dumps(receipt(report)))
        if RECEIPT.exists() and json.loads(RECEIPT.read_text()) != kept:
            print("The receipt had another content and is replaced")
        run.save(RECEIPT, kept)
        DOCUMENT.write_text(fill(DOCUMENT.read_text(), tables(kept)))
    need(RECEIPT.exists(), "There is no receipt yet")
    found = differences(json.loads(RECEIPT.read_text()), DOCUMENT.read_text(), report)
    print("\n".join(found) or "Receipt and document agree" + (" with the report" if report else ""))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
