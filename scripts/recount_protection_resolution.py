"""Recount the protection resolution study from saved ids, saved decisions and immutable labels.

python -m scripts.recount_protection_resolution [--draft | --write]

Nothing here comes from the study, from its producer, its checker or its scorer. Every older order,
protection and category is rebuilt from an authenticated parent. The recounted numbers fill the
tables of the documents and the inventory, and a stale one fails. A draft reaches no document.
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from fnmatch import fnmatchcase
from itertools import product
from math import fsum

from codeimpact.real_evaluate import require
from scripts.recount_metaclass_flow import captured
from scripts.recount_path_closure import fill, grid, lineage, parents
from scripts.scope_study import ROOT, checked, serialize

VERSION = "protection-resolution-v1"
DATA = ROOT / "datasets" / VERSION
REPORTS = ROOT / "reports"
METACLASS = ROOT / "datasets/metaclass-flow-v1/receipt.json"
CLOSURE = ROOT / "datasets/path-closure-v1/receipt.json"
VANTAGE = ROOT / "datasets/vantage-v1"
INVENTORY = "inventory.jsonl"
DOCUMENTS = ("README.md", "DETAILS.md")
STUDIES = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")
PANEL = ("meridian-general", "meridian-enriched")
POOLS = ("unchanged", "whole_head")
CUTS = ("1", "3", "5", "10", "all")
ARMS = dict(
    shipped="Shipped analyzer",
    parent="Milestone 94",
    sealed="Milestones 95 to 97",
    metaclass="Milestone 98",
    resolved="Milestone 99",
)
# A diagnosis and no result. The proofs of milestones 95 to 98 assume its condition, the rule not.
ASSUMED = "assumed"
TRUST = "if other test files changed nothing"
EVERY = ARMS | {ASSUMED: f"Diagnosis, {TRUST}"}
BEFORE, AFTER = "metaclass", "resolved"
PAIRS = (("metaclass", AFTER), ("sealed", AFTER), ("shipped", AFTER), ("metaclass", ASSUMED))
GONE = {AFTER: "withdrawn", ASSUMED: "trusted"}
AMOUNTS = ("selected", "tp", "fp", "fn", "tn", "uncertain", "unclassified")
RATES = ("precision", "recall", "f1")
JUDGED = ("affected", "unaffected", "uncertain", "unclassified")
TITLES = dict(
    vantage="Vantage, 24 projects",
    panel="Meridian panel, 24 projects",
    history="Full history, 560 changes",
)
STANDING = ("other test modules", "collected files")  # What the diagnosis leaves open.
LAST = ("extended proof", "loaded files", *STANDING)  # The first two wait for all the others.
TEST_FILES = ("test_*.py", "*_test.py", "test.py")
RUNNER = "runner configuration"
REFUSED = "withdrawal refused"
UNPLACED = "unclassified"
# The first match counts. A letter case matters unless the contract says otherwise.
WORDS = (
    ("resource exhaustion", ("limit",), True),
    ("collection", (), False),
    ("fixtures", ("fixture",), True),
    ("callbacks", ("callback", "deferred", "enclosure", "Wrapper", "delivery"), False),
    ("imports", ("import", "External test dependency", "Competing provider"), False),
    ("ambiguous binding", ("binding", "singleton", "one-sided"), False),
    ("dynamic behavior", ("Dynamic", "external stream", "Nonliteral", "annotation"), False),
    (
        "unmatched change",
        ("Unmatched", "unmatched", "Changed signature", "Independent source change"),
        False,
    ),
)
CATEGORIES = (RUNNER, *(name for name, *_ in WORDS), REFUSED, UNPLACED)
CLAIMS = (
    *("avoid", "reach", "refused avoid", "refused reach"),
    *("open", "conflict", "internal", "not asked"),
)
STATES = ("settled", "open", "not reached")


# Saved state


def category(study, kind, reason, refused=False):
    """The one category of a protection, by the table of the contract.

    A refused withdrawal never counts as a runner doubt, whatever its reason says.
    """
    if refused:
        return REFUSED
    if (study, kind) == ("safe-runner", "configuration"):
        return RUNNER
    unread = "Unverified test runner configuration"
    if (study, kind, reason) == ("lifecycle", "dependencies", unread):
        return RUNNER
    for name, words, folded in WORDS:
        text = reason.lower() if folded else reason
        if (study, kind, name) == ("lifecycle", "driver", "collection"):
            return name
        if any(word in text for word in words):
            return name
    return UNPLACED


def revision(reason):
    """The revisions that a saved reason names. Most studies name none."""
    if reason.startswith("pair"):
        return "base and head"
    sides = [side for side in ("base", "head") if f"; {side}: " in f"; {reason}"]
    return " and ".join(sides)


def protections(level):
    """Everything that made one of the six nested studies keep a test, by test."""
    found = defaultdict(list)
    for study in STUDIES:
        for name, key in ((study, "decisions"), ("lifecycle", "lifecycle")):
            for sid, row in (level.get(key) or {}).items():
                if row["action"] in ("retain", "restore"):
                    kind, why = row["kind"], row.get("reason", "")
                    place = category(name, kind, why, row["action"] == "restore")
                    found[sid].append([name, kind, why, revision(why), place])
        for sid in level.get("vetoes") or ():
            found[sid].append([study, "veto", REFUSED, "", REFUSED])
        for source, sid in level.get("prior_exclusions") or ():
            found[sid].append([study, "prior exclusion", source, "", REFUSED])
        level = level.get("reference") or {}
    require(not level, "A study below the last known one")
    return dict(found)


def historical(cases, closure):
    """The 560 older changes. The Meridian report has their labels and all nested decisions."""
    frozen, steps, _ = parents()
    proofs = json.loads(checked(REPORTS, "path-closure.json", closure["sha256"]))["cases"]
    found = {}
    for cid, original in frozen["cases"].items():
        rows = {name: step["cases"][cid] for name, step in steps.items()}
        records, asked = proofs[cid]["records"], proofs[cid]["rows"]
        found[cid] = dict(
            population="history",
            family=original["repository"],
            stratum=original["population"],
            labels=dict(first=original["labels"]),
            direct=set(original["direct"]),
            tests=set(original["labels"]),
            kinds=lineage(original, rows)[0],
            held=protections(original),
            avoided={s for s in records if "tier" in asked[s] and "refused" not in asked[s]},
            settings=proofs[cid]["settings"]["status"],
            orders=dict(shipped=original["orders"]["shipped"]) | inherited(cases[cid]),
            arrived=set(cases[cid]["sealed"]["reach"]),
        )
    return found


def inherited(case):
    """The three orders that the report of milestone 98 holds."""
    return dict(
        parent=case["order"],
        sealed=case["sealed"]["orders"]["combined"],
        metaclass=case["orders"]["combined"],
    )


def recent(cases):
    """The 24 changes of the sealed journal with both label drafts."""
    pin = json.loads((VANTAGE / "receipt.json").read_bytes())
    raw = checked(VANTAGE / "first", "attempt-1.jsonl", pin["first"]["attempt-1.jsonl"])
    first, second = (
        json.loads(checked(VANTAGE / "screen", name, pin["screen"][name]))["cases"]
        for name in ("annotations.json", "second.json")
    )
    found = {}
    for line in raw.splitlines():
        entry = json.loads(line)
        cid, case = entry["case"], entry["payload"]
        step, notes = case["trail"]["operation-reach-v1"], first[cid]
        capture = json.loads(checked(VANTAGE / "screen", f"{cid}.json", captured(cid)))
        refused = {(claim, sid) for claim, sid, _ in step["refused"]}
        parent = case["orders"]["fixture-runner-v1"]
        found[cid] = dict(
            population="vantage",
            family=capture["repository"],
            stratum=notes["population"],
            labels=dict(
                first={sid: row["label"] for sid, row in notes["labels"].items()},
                second={sid: row["label"] for sid, row in second[cid].items()},
            ),
            direct=set(case["direct"]),
            tests=set(case["tests"]),
            kinds={sid: case["evidence"]["fixture-runner-v1"][sid] for sid in parent},
            held=protections(case["trail"]["meridian"]),
            avoided={
                row["test"]
                for row in step["records"]
                if row["claim"] == "avoid" and ("avoid", row["test"]) not in refused
            },
            settings=step["settings"]["status"],
            orders=dict(shipped=case["orders"]["shipped"]) | inherited(cases[cid]),
            arrived=set(cases[cid]["sealed"]["reach"]),
        )
        require(case["orders"]["combined"] == found[cid]["orders"]["sealed"], f"{cid}: other order")
    return found


def archive():
    """All that the recount trusts, and the digests that the report has to name as parents."""
    seal = json.loads(METACLASS.read_bytes())
    closure = json.loads(CLOSURE.read_bytes())
    require(seal["parents"]["closure"] == closure["sha256"], "Detached path closure")
    cases = json.loads(checked(REPORTS, "metaclass-flow.json", seal["sha256"]))["cases"]
    known = historical(cases, closure) | recent(cases)
    require(known.keys() == cases.keys(), "Milestone 98 has other changes")
    for cid, change in known.items():
        require(list(change["kinds"]) == change["orders"]["parent"], f"{cid}: other parent order")
        shown = set(change["orders"]["metaclass"])
        require(
            change["held"].keys() & shown == set(cases[cid]["protected"]) & shown,
            f"{cid}: milestone 98 protects other tests",
        )
    return known, seal["parents"] | dict(metaclass=seal["sha256"])


# Decisions


def answered(answer):
    """Whether the checker confirmed. None means that nobody asked it."""
    known = answer is None or (
        isinstance(answer, str)
        and (answer == "confirmed" or answer.startswith(("refused: ", "undecided: ")))
    )
    require(known, "an unknown answer of the checker")
    return answer == "confirmed"


def alone(change):
    """Whether all discovered tests stand in one test module. Other modules can lack a test."""
    files = {sid.split("::")[0] for sid in change["tests"]}
    names = [path.rpartition("/")[2] for path in files]
    return sum(any(fnmatchcase(name, form) for form in TEST_FILES) for name in names) < 2


def judge(sid, row, change, settings, place):
    """One saved decision against the older studies. The labels are not read here."""
    require(row["rank"] == place, "another rank")
    require(row["evidence"] == change["kinds"].get(sid, ""), "another evidence category")
    held, claims, steps = change["held"][sid], row["claims"], row["obligations"]
    # A defect of the producer leaves no protections behind. It is counted and moves nothing.
    lost = row.get("crash") and not row["protections"] and not row["eligible"]
    require(lost or sorted(map(list, row["protections"])) == sorted(held), "other protections")
    require(claims.keys() == {"sealed", "extended"}, "other claims")
    require(set(claims.values()) <= set(CLAIMS), "an unknown claim")
    require(all(state in STATES for _, state, _ in steps), "an unknown state")
    late = {name for name, state, _ in steps if state != "settled"}
    settled = bool(steps) and not late
    require(row["eligible"] is settled, "eligible against its obligations")
    asked, trusted = row["check"] is not None, row[ASSUMED] is not None
    require(asked or not settled, "a settled test that nobody checked")
    require(row["attempted"] or not asked, "a check without an attempt")
    require(trusted is (asked and late <= set(STANDING)), "a diagnosis that does not fit")
    confirmed, agreed = answered(row["check"]), answered(row[ASSUMED])
    require(not row["withdrawn"] or not row.get("crash"), "a withdrawal after an internal stop")
    require(agreed or not row["withdrawn"], "the rule withdraws more than the diagnosis")
    require(
        row["withdrawn"] is (settled and confirmed and agreed), "a withdrawal without its check"
    )
    require(row["reason"].strip(), "no reason")
    require((claims["sealed"] == "avoid") == (sid in change["avoided"]), "another avoidance")
    require((claims["sealed"] == "reach") == (sid in change["arrived"]), "another arrival")
    if "other test modules" not in late:
        require(alone(change), "an overlooked test module")
    if trusted:
        require({name for name, *_ in steps} >= set(STANDING), "a missing obligation")
        require({p[4] for p in held} == {RUNNER}, "a protection that no rule may lift")
        require(set(claims.values()) == {"avoid"}, "no proof of both methods")
        require(settings["status"] == change["settings"] == "supported", "unsettled settings")


def rebuild(report, known):
    """Every order from its source. Only a confirmed withdrawal may shorten the last two."""
    require(report["version"] == VERSION, "Another study")
    for cid, case in report["cases"].items():
        require(cid in known, f"{cid}: unknown change")
        change, orders = known[cid], case["orders"]
        require(case["population"] == change["population"], f"{cid}: another population")
        for name, tests in (("direct", change["direct"]), ("discovered", change["tests"])):
            same = len(case[name]) == len(tests) and set(case[name]) == tests
            require(same, f"{cid}: other {name} tests")
        require(orders.keys() == EVERY.keys(), f"{cid}: other orders")
        for arm, order in change["orders"].items():
            require(orders[arm] == order, f"{cid}: another {arm} order")
        for order in orders.values():
            require(len(order) == len(set(order)), f"{cid}: a repeated pick")
            require(set(order) <= change["tests"], f"{cid}: an unknown pick")
        for labels in change["labels"].values():
            require(labels.keys() == change["tests"], f"{cid}: a test without a label")
            require(set(labels.values()) <= set(JUDGED[:3]), f"{cid}: an unknown label")
        places = {sid: i for i, sid in enumerate(orders[BEFORE], 1)}
        rows, asked = case["tests"], change["held"].keys() & places.keys() - change["direct"]
        require(rows.keys() == asked, f"{cid}: other protected tests")
        for sid, row in rows.items():
            try:
                judge(sid, row, change, case["settings"], places[sid])
            except ValueError as error:
                raise ValueError(f"{cid} {sid}: {error}") from error
        gone = {sid for sid, row in rows.items() if row["withdrawn"]}
        left = [sid for sid in orders[BEFORE] if sid not in gone]
        require(orders[AFTER] == left, f"{cid}: the new order does not follow from the decisions")
        gone = {sid for sid, row in rows.items() if row[ASSUMED] == "confirmed"}
        left = [sid for sid in orders[BEFORE] if sid not in gone]
        require(orders[ASSUMED] == left, f"{cid}: the diagnosis does not follow from its answers")


# Counts


def ratio(top, bottom):
    return dict(numerator=top, denominator=bottom, value=top / bottom if bottom else None)


def rated(tp, fp, fn):
    """A rate with the denominator zero is undefined. F1 needs both of its parts."""
    whole = tp + fp and tp + fn
    return dict(
        precision=ratio(tp, tp + fp),
        recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn) if whole else ratio(0, 0),
    )


def queue(change, arm, pool, cut="all"):
    """What a reader sees. The pool is filtered before the budget cuts."""
    hidden = change["direct"] if pool == "unchanged" else ()
    shown = [sid for sid in change["orders"][arm] if sid not in hidden]
    return shown if cut == "all" else shown[: int(cut)]


def tally(change, arm, pool, cut, draft="first"):
    """All tests of one change in the eight cells of selection and label."""
    labels, picks = change["labels"][draft], set(queue(change, arm, pool, cut))
    hidden = change["direct"] if pool == "unchanged" else set()
    found = Counter()
    for sid in change["tests"] - hidden:
        found[sid in picks, labels.get(sid, "unclassified")] += 1
    require(sum(n for (taken, _), n in found.items() if taken) == len(picks), "A lost pick")
    return found


def total(changes, arm, pool, cut, draft="first"):
    summed = Counter()
    for change in changes:
        summed.update(tally(change, arm, pool, cut, draft))
    tp, fp, uncertain, unclassified = (summed[True, label] for label in JUDGED)
    fn, tn, left, unknown = (summed[False, label] for label in JUDGED)
    picked, missed = tp + fp + uncertain + unclassified, fn + tn + left + unknown
    values = (picked, tp, fp, fn, tn, uncertain, unclassified)
    return dict(
        cases=len(changes),
        **dict(zip(AMOUNTS, values, strict=True)),
        **rated(tp, fp, fn),
        discovered=picked + missed,
        omitted=missed,
        uncertain_left=left,
        unclassified_left=unknown,
    )


def published(row):
    """The part of a total that the study saves too."""
    return {name: row[name] for name in ("cases", *AMOUNTS, *RATES)}


def averages(changes, arm, pool, unit, draft="first"):
    """The plain mean over changes or repositories, with the number of defined values."""
    urns = defaultdict(list)
    for place, change in enumerate(changes):
        urns[change["family"] if unit == "repositories" else place].append(change)
    rows = [total(urn, arm, pool, "all", draft) for urn in urns.values()]
    found = {}
    for rate in RATES:
        values = [row[rate]["value"] for row in rows if row[rate]["value"] is not None]
        mean = fsum(values) / len(values) if values else None
        found[rate] = dict(value=mean, defined=len(values), units=len(rows))
    return found


def changed(change, pool, cut, draft="first", arms=(BEFORE, AFTER)):
    """Which tests leave and enter the first K, each with its label."""
    old, new = (queue(change, arm, pool, cut) for arm in arms)
    labels = change["labels"][draft]
    leaves = [(sid, labels.get(sid, "unclassified")) for sid in old if sid not in set(new)]
    enters = [(sid, labels.get(sid, "unclassified")) for sid in new if sid not in set(old)]
    return leaves, enters


NAMES = dict(
    leaves=dict(affected="lost", unaffected="dropped"),
    enters=dict(affected="gained", unaffected="added"),
)


def moved(changes, arms, pool, cut, draft):
    """The same in the names of the saved comparison."""
    cases = {}
    for cid, change in changes.items():
        row, kept = defaultdict(list), set(queue(change, arms[1], pool))
        for side, found in zip(NAMES, changed(change, pool, cut, draft, arms), strict=True):
            for sid, label in found:
                unknown = "unknown_out" if side == "leaves" else "unknown_in"
                row[NAMES[side].get(label, unknown)].append(sid)
                if side == "leaves":
                    row["displaced" if sid in kept else "withdrawn"].append(sid)
                    if sid not in kept and sid in change["asked"]:
                        row["protected_withdrawn"].append(sid)
        if row:
            cases[cid] = {name: sorted(ids) for name, ids in row.items()}
    return cases


def compare_moves(saved, cases):
    kept = {
        cid: {name: sorted(ids) for name, ids in row.items() if name != "family" and ids}
        for cid, row in saved["cases"].items()
    }
    require(kept == cases, "Other moved tests")
    amounts = Counter()
    for row in cases.values():
        amounts.update({name: len(ids) for name, ids in row.items()})
    require({k: n for k, n in saved["totals"].items() if n} == dict(amounts), "Other amounts")


# The study


def grouped(report, known):
    """The panel is a part of the history. Vantage stands alone, so nothing is added up."""
    here = {
        cid: known[cid] | dict(orders=case["orders"], asked=set(case["tests"]))
        for cid, case in report["cases"].items()
    }
    groups = dict(
        vantage={c: row for c, row in here.items() if row["population"] == "vantage"},
        panel={c: row for c, row in here.items() if row["stratum"] in PANEL},
        history={c: row for c, row in here.items() if row["population"] == "history"},
    )
    return {name: rows for name, rows in groups.items() if rows}


def audit(report, known):
    """Rebuild and compare everything that the study counted. The first difference stops it."""
    rebuild(report, known)
    groups, rows, budgets = grouped(report, known), 0, []
    require(report["populations"].keys() == groups.keys(), "Other populations")
    parts = [(name, groups[name], part, "first") for name, part in report["populations"].items()]
    if report.get("second"):
        parts.append(("second", groups["vantage"], report["second"], "second"))
    for name, changes, saved, draft in parts:
        require(saved["cases"] == len(changes), f"{name}: other changes")
        for pool, cut in product(POOLS, CUTS):
            arms = saved["totals"][pool][cut]
            require(arms.keys() == EVERY.keys(), f"{name}: other arms")
            for arm, amounts in arms.items():
                again = published(total(changes.values(), arm, pool, cut, draft))
                require(amounts == again, f"{name} {pool} {cut} {arm}: another total")
                rows += 1
            require(saved["moves"].keys() == {" to ".join(p) for p in PAIRS}, "Other comparisons")
            for arms in PAIRS:
                found = moved(changes, arms, pool, cut, draft)
                compare_moves(saved["moves"][" to ".join(arms)][pool][cut], found)
                if (arms, draft) == ((BEFORE, AFTER), "first") and any(
                    "lost" in r for r in found.values()
                ):
                    budgets.append(f"{name} {pool} {cut}")
    tests = [row for case in report["cases"].values() for row in case["tests"].values()]
    asked = [row["check"] for row in tests if row["check"] is not None]
    amounts = dict(
        changes=sum(bool(case["tests"]) for case in report["cases"].values()),
        tests=len(tests),
        eligible=sum(row["eligible"] for row in tests),
        checks=len(asked),
        confirmed=asked.count("confirmed"),
        refused=len(asked) - asked.count("confirmed"),
        crashes=sum(bool(row.get("crash")) for row in tests),
        withdrawn=sum(row["withdrawn"] for row in tests),
        attempts=sum(row["attempted"] for row in tests),
        diagnostic_checks=sum(row[ASSUMED] is not None for row in tests),
        diagnostic_confirmed=sum(row[ASSUMED] == "confirmed" for row in tests),
    )
    effort = report["effort"]
    wrong = [name for name, n in amounts.items() if effort.get(name, n) != n]
    require(not wrong, f"Other effort: {', '.join(wrong)}")
    harmed = [
        f"{cid} {sid}"
        for cid, case in report["cases"].items()
        for sid, row in case["tests"].items()
        if row["withdrawn"]
        and any(labels.get(sid) != "unaffected" for labels in known[cid]["labels"].values())
    ]
    faults = {"withdrawn, not unaffected": harmed, "unsupported": [], "budgets": budgets}
    require(
        {name: sorted(found) for name, found in report["faults"].items()}
        == {name: sorted(found) for name, found in faults.items()},
        "Other faults",
    )
    blind = {
        cid: {name: value for name, value in case.items() if name != "discovered"}
        for cid, case in report["cases"].items()
    }  # The digest was taken before a label was read.
    digest = hashlib.sha256(serialize(blind)).hexdigest()
    require(report["predictions"] == digest, "The decisions changed after the prediction")
    return amounts | dict(cases=len(report["cases"]), totals=rows)


def listed(report, known):
    """Every protected test that milestone 98 selects. The label joins a finished row."""
    rows = []
    for cid, case in sorted(report["cases"].items()):
        change = known[cid]
        places = {arm: {s: i for i, s in enumerate(o, 1)} for arm, o in case["orders"].items()}
        for sid, row in sorted(case["tests"].items()):
            names = ("study", "kind", "reason", "revision", "category")
            found = dict(
                change=cid,
                test=sid,
                protections=[dict(zip(names, p, strict=True)) for p in change["held"][sid]],
                selected={arm: places[arm].get(sid) for arm in EVERY},
                evidence=row["evidence"],
                settings={name: case["settings"][name] for name in ("status", "reason")},
                claims={name: row["claims"][name] for name in ("sealed", "extended")},
                open=[list(step) for step in row["obligations"] if step[1] != "settled"],
                **{
                    name: row[name]
                    for name in ("eligible", "check", ASSUMED, "withdrawn", "reason")
                },
            )
            rows.append(found | dict(label=change["labels"]["first"].get(sid, "unclassified")))
    return rows


def lines(rows):
    return "".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows
    )


# Documents


def safe(text):
    """Text of analyzed source on one line, in its cell and without markup. Nothing is cut off."""
    flat = " ".join(str(text).split())
    for old, new in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("`", "'"), ("|", "\\|")):
        flat = flat.replace(old, new)
    return flat


def code(text):
    return f"`{' '.join(str(text).split()).replace('`', chr(39)).replace('|', chr(92) + '|')}`"


def percent(value):
    return "undefined" if value is None else f"{100 * value:.2f}%"


def rates(row):
    return [percent(row[name]["value"]) for name in RATES]


WIDE = (
    *("Discovered", "Selected", "Not selected", "TP", "FP", "FN", "TN"),
    *("Uncertain selected", "Uncertain not selected", "Precision", "Recall", "F1"),
)
COLUMNS = (
    *("discovered", "selected", "omitted", "tp", "fp", "fn", "tn"),
    *("uncertain", "uncertain_left"),
)
STAGES = (
    ("Protected and selected by milestone 98", lambda r: True),
    ("Every protection is a runner configuration", lambda r: r["places"] == {RUNNER}),
    ("The runner settings are supported and equal", lambda r: r["supported"]),
    ("Milestones 95 to 97 have an avoidance proof", lambda r: r["sealed"] == "avoid"),
    ("Every other obligation is settled", lambda r: r["ready"]),
    ("The method of milestone 98 has a proof too", lambda r: r["extended"] == "avoid"),
    (f"Diagnosis: the checker agrees, {TRUST}", lambda r: r["trusted"]),
    ("Rule: no other test module, and the proofs ran all collected files", lambda r: r["eligible"]),
    ("Rule: the checker confirms, so the test is withdrawn", lambda r: r["withdrawn"]),
)


def flat(name, changes, report):
    """The protected tests of one population with what the inventory tables ask about."""
    rows = []
    for cid, change in sorted(changes.items()):
        case = report["cases"][cid]
        for sid, row in sorted(case["tests"].items(), key=lambda pair: pair[1]["rank"]):
            labels = [found.get(sid, "unclassified") for found in change["labels"].values()]
            rows.append(
                dict(
                    population=name,
                    change=cid,
                    family=change["family"],
                    test=sid,
                    label=labels[0],
                    labels=" / ".join(dict.fromkeys(labels)),
                    places={p[4] for p in change["held"][sid]},
                    supported=case["settings"]["status"] == "supported",
                    **row["claims"],
                    **{key: row[key] for key in ("rank", "evidence", "eligible", "check")},
                    **{key: row[key] for key in ("withdrawn", "reason", "obligations")},
                )
            )
            rows[-1]["trusted"] = row[ASSUMED] == "confirmed"
            rows[-1]["proof"] = "avoid" in row["claims"].values()
            rows[-1]["ready"] = all(
                state == "settled" for step, state, _ in row["obligations"] if step not in LAST
            )
    return rows


def spread(rows):
    """How many tests, changes and repositories, and the tests by first draft label."""
    labels = Counter(row["label"] for row in rows)
    return [
        len(rows),
        len({row["change"] for row in rows}),
        len({row["family"] for row in rows}),
        *(labels[label] for label in JUDGED[:3]),
    ]


SPREAD = ("Tests", "Changes", "Repositories", *(label.capitalize() for label in JUDGED[:3]))


def inventories(name, rows):
    """The categories of all protected tests, and the way to the ones that leave."""
    parts = [(place, [r for r in rows if place in r["places"]]) for place in CATEGORIES]
    parts.append(("only " + RUNNER, [r for r in rows if r["places"] == {RUNNER}]))
    parts.append(("any category", rows))
    counted = [
        (title, *spread(part))
        + tuple(sum(r[key] for r in part) for key in ("proof", "supported"))
        + (sum(r["places"] == {RUNNER} for r in part),)
        + tuple(sum(r[key] for r in part) for key in GONE.values())
        for title, part in parts
    ]
    more = ("Avoidance proof", "Supported settings", "Reconsidered", "Withdrawn", "Diagnosis only")
    funnel, left = [], rows
    for title, passes in STAGES:
        left = [row for row in left if passes(row)]
        funnel.append((title, *spread(left)))
    require(left == [row for row in rows if row["withdrawn"]], "The stages end somewhere else")
    return {
        f"categories-{name}": grid(("Category", *SPREAD, *more), counted),
        f"funnel-{name}": grid(("Left after", *SPREAD), funnel),
    }


def results(name, changes, draft="first"):
    """All arms of one population in both pools, at every budget and on average."""
    found = {}
    for pool in POOLS:
        key = f"{name}-{pool.replace('_', '-')}"
        totals = {
            (arm, cut): total(changes.values(), arm, pool, cut, draft)
            for arm, cut in product(ARMS, CUTS)
        }

        def cells(row):
            return [*(f"{row[column]:,}" for column in COLUMNS), *rates(row)]

        rows = [(title, *cells(totals[arm, "all"])) for arm, title in ARMS.items()]
        found[key] = grid(("Order", *WIDE), rows)
        rows = [(title, *(trio(totals[arm, cut]) for cut in CUTS)) for arm, title in ARMS.items()]
        found[key + "-budgets"] = grid(("Order", *CUTS[:-1], "No budget"), rows)
        rows = [
            (title, cut, *cells(totals[arm, cut])) for arm, title in ARMS.items() for cut in CUTS
        ]
        found[key + "-full"] = grid(("Order", "K", *WIDE), rows, left=2)
        rows = []
        for arm, title in ARMS.items():
            micro = totals[arm, "all"]
            rows.append((title, "all tests together", *spaced(rates(micro), [""] * 3)))
            for unit in ("changes", "repositories"):
                means = averages(changes.values(), arm, pool, unit, draft)
                values = [percent(means[rate]["value"]) for rate in RATES]
                sizes = [f"{means[rate]['defined']} of {means[rate]['units']}" for rate in RATES]
                rows.append((title, "mean over " + unit, *spaced(values, sizes)))
        names = spaced(("Precision", "Recall", "F1"), ["Defined"] * 3)
        found[key + "-averages"] = grid(("Order", "Average", *names), rows, left=2)
    return found


def spaced(values, sizes):
    return [cell for pair in zip(values, sizes, strict=True) for cell in pair]


def trio(row):
    return f"{row['tp']} / {row['fp']} / {row['uncertain'] + row['unclassified']}"


def pair(changes, pool="unchanged", arm=AFTER, cut="all"):
    return [total(changes, name, pool, cut) for name in (BEFORE, arm)]


def arrow(old, new):
    return f"{old} → {new}" if old != new else str(old)


def steps(old, new):
    """Before and after in one cell each."""
    amounts = [arrow(old[key], new[key]) for key in ("tp", "fp", "fn", "tn", "uncertain")]
    return [*amounts, *(arrow(*pair) for pair in zip(rates(old), rates(new), strict=True))]


STEPS = ("TP", "FP", "FN", "TN", "Uncertain selected", "Precision", "Recall", "F1")


def gains(groups, rows, arm):
    """What each repository contributes, and what is left without the largest one."""
    each, apart, key = [], [], GONE[arm]
    for name, changes in groups.items():
        gone = [row for row in rows[name] if row[key]]
        urns = defaultdict(list)
        for change in changes.values():
            urns[change["family"]].append(change)
        size = Counter(row["family"] for row in gone if row["label"] == "unaffected")
        size.update({row["family"]: 0 for row in gone})
        ranked = sorted(size, key=lambda family: (-size[family], family))
        for family in ranked:
            mine = [row for row in gone if row["family"] == family]
            labels = Counter(row["label"] for row in mine)
            cells = [safe(family), len({r["change"] for r in mine}), len(mine)]
            cells += [labels[label] for label in JUDGED[:3]]
            each.append((TITLES[name], *cells, *steps(*pair(urns[family], arm=arm))[5:]))
        apart.append((TITLES[name], "all", len(gone), *steps(*pair(changes.values(), arm=arm))))
        if ranked:
            others = [c for c in changes.values() if c["family"] != ranked[0]]
            left = sum(row["family"] != ranked[0] for row in gone)
            title = "without " + safe(ranked[0])
            apart.append((TITLES[name], title, left, *steps(*pair(others, arm=arm))))
    labels = [label.capitalize() for label in JUDGED[:3]]
    title = "Withdrawn" if arm == AFTER else "Would leave"
    head = ("Population", "Repository", "Changes", title, *labels, *STEPS[5:])
    return [
        grid(head, each, left=2),
        grid(("Population", "Repositories", title, *STEPS), apart, left=2),
    ]


def conditions(groups, rows):
    """The conditions of the contract that saved ids and labels can decide."""
    found = []
    for name in ("history", "vantage"):
        if name not in groups:
            continue
        gone = [row for row in rows[name] if row["withdrawn"]]
        labels = Counter(row["label"] for row in gone)
        fewer = sum(
            tally(change, AFTER, pool, cut)[True, "affected"]
            < tally(change, BEFORE, pool, cut)[True, "affected"]
            for change in groups[name].values()
            for pool, cut in product(POOLS, CUTS)
        )
        homes = len({row["family"] for row in gone if row["label"] == "unaffected"})
        found += [
            (name, "Affected tests withdrawn", labels["affected"], "0"),
            (name, "Uncertain tests withdrawn", labels["uncertain"], "0"),
            (name, "Budgets of a change with fewer affected picks", fewer, "0"),
            (name, "Repositories that lose an unaffected pick", homes, "no bound"),
        ]
    homes = {
        row["family"]
        for name in ("history", "vantage")
        for row in rows.get(name, ())
        if row["withdrawn"] and row["label"] == "unaffected"
    }
    found.append(("both", "Repositories that lose an unaffected pick", len(homes), "at least 2"))
    cells = []
    for name, title, value, bound in found:
        holds = value >= 2 if bound == "at least 2" else value == 0
        answer = "" if bound == "no bound" else "yes" if holds else "no"
        cells.append((TITLES.get(name, "Both together"), title, value, bound, answer))
    return grid(("Population", "Measured", "Value", "Required", "Holds"), cells, left=2)


def details(groups, report):
    """Every change with a protected test, its repository, and every changed recommendation."""
    every = {}
    for name in ("vantage", "history"):
        every |= {cid: change for cid, change in groups.get(name, {}).items()}
    used = {cid: change for cid, change in every.items() if report["cases"][cid]["tests"]}
    found, urns = {}, defaultdict(list)
    for cid, change in used.items():
        urns[change["family"]].append(cid)
    head = ("Protected", "Withdrawn", *STEPS)

    def amounts(ids):
        tests = [row for cid in ids for row in report["cases"][cid]["tests"].values()]
        return len(tests), sum(row["withdrawn"] for row in tests)

    for pool in POOLS:
        end = pool.replace("_", "-")
        rows = [
            (code(cid), safe(change["family"]), *amounts([cid]), *steps(*pair([change], pool)))
            for cid, change in used.items()
        ]
        found["changes-" + end] = grid(("Change", "Repository", *head), rows, left=2)
        rows = [
            (safe(family), len(ids), *amounts(ids))
            + (*steps(*pair([used[cid] for cid in ids], pool)),)
            for family, ids in sorted(urns.items())
        ]
        found["repositories-" + end] = grid(("Repository", "Changes", *head), rows)
    found["recommendations"] = recommendations(used, AFTER)
    return found


def recommendations(changes, arm):
    """Every test that leaves or enters the first K against milestone 98."""
    rows = []
    for (cid, change), pool, cut in product(changes.items(), POOLS, CUTS):
        title = "unchanged" if pool == "unchanged" else "whole head"
        for side, tests in zip(NAMES, changed(change, pool, cut, arms=(BEFORE, arm)), strict=True):
            rows += [(code(cid), title, cut, side, label, code(sid)) for sid, label in tests]
    return grid(("Change", "Tests", "K", "Effect", "Label", "Test"), rows, left=6)


def waiting(row):
    """Every open obligation of a test with its detail."""
    return "; ".join(f"{name}: {why}" for name, state, why in row["obligations"] if state == "open")


def diagnosis(groups, rows):
    """What would leave under the assumption of the earlier proofs. Nothing here is adopted."""
    gone = [row for name in ("vantage", "history") for row in rows.get(name, ()) if row["trusted"]]
    here = {
        cid: change
        for name in ("vantage", "history")
        for cid, change in groups.get(name, {}).items()
    }
    totals = [
        (TITLES[name], sum(r["trusted"] for r in rows[name]))
        + (*steps(*pair(part.values(), arm=ASSUMED)),)
        for name, part in groups.items()
    ]
    tests = [
        (code(r["change"]), code(r["test"]), r["labels"], r["rank"])
        + (safe(waiting(r) or "none"), safe(r["check"]))
        for r in gone
    ]
    budgets = [
        (TITLES[name], "unchanged" if pool == "unchanged" else "whole head", cut)
        + (*steps(*pair(part.values(), pool, ASSUMED, cut)),)
        for (name, part), pool, cut in product(groups.items(), POOLS, CUTS)
    ]
    each, apart = gains(groups, rows, ASSUMED)
    names = ("Change", "Test", "Label", "Rank", "Open obligation", "Answer of the checker")
    return {
        "diagnosis": grid(("Population", "Would leave", *STEPS), totals),
        "diagnosis-tests": grid(names, tests, left=6),
        "diagnosis-gains": each,
        "diagnosis-largest": apart,
        "diagnosis-budgets": grid(("Population", "Tests", "K", *STEPS), budgets, left=3),
        "diagnosis-recommendations": recommendations(here, ASSUMED),
    }


def tables(report, known):
    """Every table of the two documents by name."""
    groups, found = grouped(report, known), {}
    rows = {name: flat(name, changes, report) for name, changes in groups.items()}
    for name, changes in groups.items():
        found |= results(name, changes) | inventories(name, rows[name])
    if "vantage" in groups:
        found |= results("second", groups["vantage"], "second")
    found["headline"] = grid(
        ("Population", "Withdrawn", *STEPS),
        [
            (TITLES[name], sum(r["withdrawn"] for r in rows[name]), *steps(*pair(part.values())))
            for name, part in groups.items()
        ],
    )
    found["conditions"] = conditions(groups, rows)
    found["gains"], found["largest"] = gains(groups, rows, AFTER)
    found |= details(groups, report) | diagnosis(groups, rows)
    every = [row for name in ("vantage", "history") for row in rows.get(name, ())]
    names = ("Change", "Test", "Label", "Rank", "Reason")
    gone = [
        (code(r["change"]), code(r["test"]), r["labels"], r["rank"], safe(r["reason"]))
        for r in every
        if r["withdrawn"]
    ]
    found["withdrawn"] = grid(names, gone, left=5)
    kept = [row for row in every if row["proof"] and not row["withdrawn"]]
    cells = []
    for row in kept:
        cells.append(
            (code(row["change"]), code(row["test"]), row["labels"], row["sealed"])
            + (row["extended"], safe(row["reason"]), safe(waiting(row) or row["check"] or "none"))
        )
    names = ("Change", "Test", "Label", "Milestone 96", "Milestone 98", "Reason", "Open")
    found["kept"] = grid(names, cells, left=7)
    counted = Counter((row["change"], row["label"], row["reason"]) for row in kept)
    cells = [(code(c), label, safe(why), n) for (c, label, why), n in sorted(counted.items())]
    found["kept-reasons"] = grid(("Change", "Label", "Reason", "Tests"), cells, left=3)
    cells = [(safe(name), f"{amount:,}") for name, amount in sorted(report["effort"].items())]
    found["effort"] = grid(("Counted", "Number"), cells)
    return found


def publish(found, rows, write):
    """Compare the documents and the inventory, or write them. An error writes nothing."""
    texts = {name: (DATA / name).read_text() for name in DOCUMENTS}
    done = {name: fill(page, found) for name, page in texts.items()} | {INVENTORY: lines(rows)}
    path = DATA / INVENTORY
    texts[INVENTORY] = path.read_text() if path.exists() else None
    stale = [name for name in done if done[name] != texts[name]]
    require(write or not stale, f"Stale {', '.join(stale)}. Run with --write")
    for name in stale:
        (DATA / name).write_text(done[name])
    print("Filled" if write else "Checked", ", ".join(done))


def sealed(seal, report):
    """The receipt repeats the report, and its program files still have the same bytes."""
    for name in ("version", "parents", "effort", "predictions", "faults"):
        require(seal.get(name) == report.get(name), f"The receipt has other {name}")
    gone = {
        cid: sorted(sid for sid, row in case["tests"].items() if row["withdrawn"])
        for cid, case in report["cases"].items()
    }
    saved = {cid: sorted(ids) for cid, ids in seal["withdrawn"].items() if ids}
    require(saved == {cid: ids for cid, ids in gone.items() if ids}, "Other withdrawals")
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    require(seal["totals"].keys() == groups.keys(), "The receipt has other populations")
    for name, part in groups.items():
        for pool, arm in product(POOLS, EVERY):
            row, kept = part["totals"][pool]["all"][arm], seal["totals"][name][pool][arm]
            same = all(kept[key] == row[key] for key in (*AMOUNTS, *RATES))
            require(same, f"The receipt has another total for {name} {pool} {arm}")
    for name, value in seal.get("program", {}).get("files", {}).items():
        checked(ROOT, name, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="a draft without a receipt")
    mode.add_argument("--write", action="store_true", help="fill the tables and the inventory")
    args = parser.parse_args()
    if args.draft:
        report = json.loads((REPORTS / "protection-resolution-draft.json").read_bytes())
    else:
        seal = json.loads((DATA / "receipt.json").read_bytes())
        report = json.loads(checked(REPORTS, "protection-resolution.json", seal["sha256"]))
        sealed(seal, report)
    known, pins = archive()
    require(report["parents"] == pins, "Detached parents")
    require(args.draft or report["cases"].keys() == known.keys(), "Not every change")
    print("Recounted", json.dumps(audit(report, known)))
    found, rows = tables(report, known), listed(report, known)
    if not args.draft:
        publish(found, rows, args.write)


if __name__ == "__main__":
    main()
