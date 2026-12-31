"""Recount the cross-file state study from saved ids, saved answers and immutable labels.

python -m scripts.recount_cross_file_state [--draft | --write]

Nothing here comes from the study, from its producer, its checker or its scorer. Every older order
and every sealed proof is read again from an authenticated parent. The recounted numbers fill the
tables of the documents and the inventory, and a stale one fails. A draft reaches no document.
"""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from fnmatch import fnmatchcase
from itertools import product

from codeimpact.real_evaluate import require
from scripts import recount_protection_resolution as older
from scripts.recount_path_closure import NAMED, fill, grid
from scripts.recount_protection_resolution import (
    AMOUNTS,
    CLAIMS,
    COLUMNS,
    CUTS,
    JUDGED,
    PANEL,
    POOLS,
    RATES,
    STANDING,
    STATES,
    STEPS,
    TITLES,
    WIDE,
    answered,
    arrow,
    averages,
    code,
    compare_moves,
    lines,
    moved,
    published,
    rates,
    safe,
    spaced,
    steps,
    tally,
    total,
    trio,
)
from scripts.scope_study import ROOT, checked, serialize

VERSION = "cross-file-state-v1"
DATA = ROOT / "datasets" / VERSION
REPORTS = ROOT / "reports"
RESOLUTION = ROOT / "datasets/protection-resolution-v1/receipt.json"
VANTAGE = ROOT / "datasets/vantage-v1"
INVENTORY = "inventory.jsonl"
DOCUMENTS = ("README.md", "DETAILS.md")
SIDES = ("base", "head")
METHODS = ("sealed", "extended")
ARMS = dict(
    shipped="Shipped analyzer",
    sealed="Milestones 95 to 97",
    metaclass="Milestone 98",
    resolved="Milestone 99",
    audited="Milestone 100, audit only",
    isolated="Milestone 100",
)
BEFORE, AUDITED, AFTER = "metaclass", "audited", "isolated"
NEEDED = {f"{BEFORE} to {AUDITED}", f"{BEFORE} to {AFTER}"}
CLASSES = dict(none="A", unrelated="B", restored="C", changed="D", unknown="E")
GOOD = ("none", "unrelated", "restored")
WHERE = ("", "both", *SIDES)  # An open obligation can belong to the whole change.
RANKED = ("", *CLASSES)  # The empty class means that there is no neighbor.
ROLES = dict(
    withdrawn="Withdrawn by milestones 96 to 98",
    protected="Selected and protected",
    selected="Selected and not protected",
    unselected="Never selected",
)
LAST = ("extended proof", "loaded files", *STANDING)  # Milestone 99 asks for these at the end.
STATUS = ("missing", "unsupported", "changed", "supported")


# Saved state


def compact(record):
    """The digest by which an isolation record names its avoidance proof."""
    text = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def proofs(closure):
    """The accepted avoidance records of milestones 95 to 97 by change and test."""
    found = {}
    saved = json.loads(checked(REPORTS, "path-closure.json", closure))["cases"]
    for cid, case in saved.items():
        found[cid] = {s: r for s, r in case["records"].items() if r["claim"] == "avoid"}
    pin = json.loads((VANTAGE / "receipt.json").read_bytes())["first"]["attempt-1.jsonl"]
    for line in checked(VANTAGE / "first", "attempt-1.jsonl", pin).splitlines():
        entry = json.loads(line)
        rows = entry["payload"]["trail"]["operation-reach-v1"]["records"]
        found[entry["case"]] = {r["test"]: r for r in rows if r["claim"] == "avoid"}
    return found


def archive():
    """All that the recount trusts, and the digests that the report has to name as parents."""
    known, pins = older.archive()
    seal = json.loads(RESOLUTION.read_bytes())
    latest = json.loads(checked(REPORTS, "protection-resolution.json", seal["sha256"]))
    require(seal["parents"] == latest["parents"] == pins, "Detached milestone 99")
    parent = json.loads(checked(REPORTS, "metaclass-flow.json", pins["metaclass"]))["cases"]
    saved = proofs(pins["closure"])
    require(known.keys() == latest["cases"].keys() == saved.keys(), "The parents differ in cases")
    for cid, change in known.items():
        case, orders = latest["cases"][cid], change["orders"]
        require(case["orders"][BEFORE] == orders[BEFORE], f"{cid}: milestone 99 starts elsewhere")
        orders["resolved"] = case["orders"]["resolved"]
        whole = parent[cid]["orders"]["additions"]  # The combined order before its withdrawals.
        shown = set(orders[BEFORE])
        require([s for s in whole if s in shown] == orders[BEFORE], f"{cid}: other places")
        change["whole"] = whole
        change["asked before"] = case["tests"]
        change["proofs"] = {s: r for s, r in saved[cid].items() if s in change["avoided"]}
        require(change["proofs"].keys() == change["avoided"], f"{cid}: a proof without a record")
    return known, pins | dict(protection=seal["sha256"])


# Decisions


def matches(path, patterns):
    return any(fnmatchcase(path.rpartition("/")[2], pattern) for pattern in patterns)


def ordered(values):
    require(values == sorted(set(values)), "an unsorted or repeated list")


def bounded(part, side, answer, proof, change, modules):
    """One revision of an isolation record against the saved proof and the saved counts."""
    keys = {"source", "patterns", "collected", "collection", "neighbors"}
    require(part.keys() == keys, "an incomplete revision")
    paths = [row["path"] for row in part["neighbors"]]
    for values in (part["patterns"], part["collected"], part["collection"], paths):
        ordered(values)
    sources = {saved[side]["source"] for saved in change["proofs"].values()}
    require(not sources or sources == {part["source"]}, "a record of another snapshot")
    require(set(part["collected"]) <= set(part["collection"]), "a file outside of the collection")
    require(set(paths) <= set(part["collected"]), "a neighbor that is not collected")
    if proof:
        left = set(part["collected"]) - set(proof[side]["loaded"])
        require(set(paths) == left, "a missing or an additional neighbor")
    effects = {row["path"]: row["effect"] for row in part["neighbors"]}
    require(answer["effects"][side] == effects, "other effects than in the record")
    require(set(effects.values()) <= set(GOOD), "a record with an open neighbor")
    for row in part["neighbors"]:
        ordered(row["restored"])
        require(bool(row["restored"]) == (row["effect"] == "restored"), "unfounded restoration")
    tests = sum(matches(path, part["patterns"]) for path in part["collected"])
    counts = dict(tests=tests, collected=len(part["collected"]), collection=len(part["collection"]))
    require(modules[side] == counts, "other numbers of modules")


def supported(sid, answer, proof, change, case):
    """Whether one accepted proof is isolated, from its record and from the checker alone."""
    require(answer["claim"] in CLAIMS, "an unknown claim")
    record, check = answer["record"], answer["check"]
    if answer["claim"] != "avoid":
        require(not answer["proof"], "a digest without a proof")
        require(record is None and check is None, "a record without a proof")
        require(answer["isolated"] is False, "isolated without a proof")
        return False
    require(len(answer["proof"]) == 64, "a proof without its digest")
    require(proof is None or answer["proof"] == compact(proof), "the digest of another proof")
    require((record is None) == (check is None), "a record and an answer that do not fit")
    confirmed = answered(check)
    require(answer["isolated"] is confirmed, "isolated against the checker")
    for side, path, kind, reason in answer["open"]:
        require(side in WHERE and isinstance(path, str), "an open obligation nowhere")
        require(kind in CLASSES and kind not in GOOD and reason.strip(), "an unfounded refusal")
    for effects in answer["effects"].values():
        require(set(effects.values()) <= CLASSES.keys(), "an unknown effect")
    if record is None:
        require(answer["open"], "neither a record nor an open obligation")
        return False
    require(not answer["open"], "a record with an open obligation")
    require(record.keys() == {"version", "test", "proof", *SIDES}, "a record without both sides")
    require((record["version"], record["test"]) == (VERSION, sid), "a record of another test")
    require(record["proof"] == answer["proof"], "a record of another proof")
    require(case["settings"]["status"] == "supported", "a record under unsettled settings")
    for side in SIDES:
        bounded(record[side], side, answer, proof, change, case["modules"])
    files = {path for side in SIDES for path in record[side]["collected"]}
    named = {test.split("::")[0] for test in change["tests"]}
    forms = record["head"]["patterns"]
    require({p for p in named if matches(p, forms)} <= files, "an overlooked test module")
    return confirmed


def role(sid, change):
    if sid in change["orders"][BEFORE]:
        return "protected" if sid in change["held"] else "selected"
    return "withdrawn" if sid in change["whole"] else "unselected"


def spot(sid, order):
    return order.index(sid) + 1 if sid in order else None


def waited(sid, row, change):
    """The obligations of milestone 99, and whether nothing but the neighbors is open."""
    held = row["obligations"]
    require(all(state in STATES for _, state, _ in held), "an unknown state")
    late = {name for name, state, _ in held if state != "settled"} - set(STANDING)
    require(held and set(row["late"]) == late, "other open obligations")
    saved = change["asked before"][sid]
    early = [
        [list(step) for step in part if step[0] not in LAST]
        for part in (held, saved["obligations"])
    ]
    # A crash leaves its own obligation behind, and that one is always open.
    require(row["crash"] or early[0] == early[1], "other obligations than in milestone 99")
    trust = row["trust"]
    asked = row["isolated"] and not late
    require((trust is not None) is asked, "a check of milestone 99 that does not fit")
    require(None in (trust, saved["assumed"]) or trust == saved["assumed"], "another old answer")
    return not late and answered(trust)


def judge(sid, row, change, case):
    """One saved decision against the parents. The labels are not read here."""
    part = role(sid, change)
    require(row["role"] == part, "another role")
    require(row["rank"] == spot(sid, change["orders"][BEFORE]), "another rank")
    require(row["place"] == spot(sid, change["whole"]), "another place")
    require(row["evidence"] == change["kinds"].get(sid, ""), "another evidence category")
    require(row["answers"].keys() == set(METHODS), "other methods")
    claims = {name: answer["claim"] for name, answer in row["answers"].items()}
    require((claims["sealed"] == "avoid") == (sid in change["avoided"]), "another avoidance")
    require("avoid" in claims.values(), "a test without an avoidance proof")
    first, second = (row["answers"][name] for name in METHODS)
    same = first["proof"] and first["proof"] == second["proof"]
    require(not same or first == second, "two answers about one proof")
    accepted = {}
    for name, answer in row["answers"].items():
        proof = change["proofs"].get(sid) if name == "sealed" else None
        confirmed = supported(sid, answer, proof, change, case)
        if answer["claim"] == "avoid":
            accepted[name] = confirmed
    # The later method corrects the sealed one, so it has to give a proof as well.
    good = "extended" in accepted and all(accepted.values())
    require(row["isolated"] is good or row["crash"], "isolated against its answers")
    require(good or not row["isolated"], "isolated against its answers")
    late = str(row["trust"]).startswith("undecided: ")  # Then milestone 99 had the crash.
    require(late or not (row["crash"] and row["isolated"]), "a crash behind a decision")
    require(row["reason"].strip(), "no reason")
    leaves = False
    if part == "protected":
        ready = waited(sid, row, change)
        leaves = ready and row["isolated"] and len(accepted) == len(METHODS)
    else:
        require(not row["obligations"] and not row["late"], "unexpected obligations")
        require(row["trust"] is None, "an unexpected check of milestone 99")
    require(row["withdrawn"] is leaves, "a withdrawal that does not follow")
    back = part == "withdrawn" and not row["isolated"]
    require(row["restored"] is back, "a restoration that does not follow")
    return leaves, back


def rebuild(report, known):
    """Every older order from its parent and both new ones from the single decisions."""
    require(report["version"] == VERSION, "Another study")
    for cid, case in report["cases"].items():
        require(cid in known, f"{cid}: unknown change")
        change, orders, rows = known[cid], case["orders"], case["tests"]
        require(case["population"] == change["population"], f"{cid}: another population")
        for name, tests in (("direct", change["direct"]), ("discovered", change["tests"])):
            same = len(case[name]) == len(tests) and set(case[name]) == tests
            require(same, f"{cid}: other {name} tests")
        require(orders.keys() == ARMS.keys(), f"{cid}: other orders")
        for arm in ARMS.keys() - {AUDITED, AFTER}:
            require(orders[arm] == change["orders"][arm], f"{cid}: another {arm} order")
        for order in orders.values():
            require(len(order) == len(set(order)), f"{cid}: a repeated pick")
            require(set(order) <= change["tests"], f"{cid}: an unknown pick")
        for labels in change["labels"].values():
            require(labels.keys() == change["tests"], f"{cid}: a test without a label")
            require(set(labels.values()) <= set(JUDGED[:3]), f"{cid}: an unknown label")
        require(change["avoided"] - change["direct"] <= rows.keys(), f"{cid}: a proof is not asked")
        require(rows.keys() <= change["tests"] - change["direct"], f"{cid}: other asked tests")
        gone = set(change["whole"]) - set(orders[BEFORE])
        require(gone <= rows.keys(), f"{cid}: an older withdrawal that nobody asked about")
        require(not rows or case["settings"]["status"] in STATUS, f"{cid}: unknown settings")
        leaves, back = set(), set()
        for sid, row in rows.items():
            try:
                out, again = judge(sid, row, change, case)
            except ValueError as error:
                raise ValueError(f"{cid} {sid}: {error}") from error
            leaves |= {sid} if out else set()
            back |= {sid} if again else set()
        audited = [s for s in change["whole"] if s not in gone or s in back]
        require(orders[AUDITED] == audited, f"{cid}: the audited order does not follow")
        left = [s for s in audited if s not in leaves]
        require(orders[AFTER] == left, f"{cid}: the isolated order does not follow")


# Counts


def grouped(report, known):
    """The panel is a part of the history. Vantage stands alone, so nothing is added up."""
    here = {
        cid: known[cid]
        | dict(
            orders=case["orders"],
            asked={sid for sid, row in case["tests"].items() if row["role"] == "protected"},
        )
        for cid, case in report["cases"].items()
    }
    groups = dict(
        vantage={c: row for c, row in here.items() if row["population"] == "vantage"},
        panel={c: row for c, row in here.items() if row["stratum"] in PANEL},
        history={c: row for c, row in here.items() if row["population"] == "history"},
    )
    return {name: rows for name, rows in groups.items() if rows}


def crowded(case):
    """Whether a second test module exists in a revision. None without a settled run."""
    if not case["modules"]:
        return None
    return any(case["modules"][side]["tests"] > 1 for side in SIDES)


def fewer(change, pool, cut, draft="first"):
    """Whether the new order shows fewer affected tests in the first K than milestone 98."""
    old, new = (tally(change, arm, pool, cut, draft) for arm in (BEFORE, AFTER))
    return new[True, "affected"] < old[True, "affected"]


def absent(report):
    """Every test that a proof keeps out of the new order, older withdrawals included."""
    for cid, case in report["cases"].items():
        for sid, row in case["tests"].items():
            if row["withdrawn"] or (row["role"] == "withdrawn" and not row["restored"]):
                yield cid, sid, row


def efforts(report):
    """The amounts of the study that saved decisions can show again. Equal proofs count once."""
    cases = report["cases"]
    rows = [row for case in cases.values() for row in case["tests"].values()]
    answers = {
        (cid, answer["proof"]): answer
        for cid, case in cases.items()
        for row in case["tests"].values()
        for answer in taken(row)
    }.values()
    asked = [answer["check"] for answer in answers if answer["check"] is not None]
    kinds = Counter(
        kind for a in answers for part in a["effects"].values() for kind in part.values()
    )
    return dict(
        changes=sum(bool(case["tests"]) for case in cases.values()),
        multi=sum(bool(crowded(case)) for case in cases.values()),
        tests=len(rows),
        roles={part: sum(row["role"] == part for row in rows) for part in ROLES},
        proofs=len(answers),
        neighbors=kinds.total(),
        effects={kind: kinds[kind] for kind in CLASSES},
        records=sum(answer["record"] is not None for answer in answers),
        checks=len(asked),
        confirmed=asked.count("confirmed"),
        refused=sum(answer.startswith("refused: ") for answer in asked),
        undecided=sum(answer.startswith("undecided: ") for answer in asked),
        disagreements=sum(len({a["isolated"] for a in taken(row)}) > 1 for row in rows),
        isolated=sum(row["isolated"] for row in rows),
        crashes=sum(bool(row["crash"]) for row in rows),
        withdrawn=sum(row["withdrawn"] for row in rows),
        restored=sum(row["restored"] for row in rows),
    )


def flaws(report, known, budgets):
    """What has to be empty before the method can be recommended."""
    harmed, unsupported = [], []
    for cid, sid, row in absent(report):
        if {labels.get(sid) for labels in known[cid]["labels"].values()} != {"unaffected"}:
            harmed.append(f"{cid} {sid}")
        if not row["isolated"]:
            unsupported.append(f"{cid} {sid}")
    return {
        "withdrawn, not unaffected": harmed,
        "unsupported": unsupported,
        "budgets": budgets,
    }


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
        pairs = [tuple(title.split(" to ")) for title in saved["moves"]]
        known_arms = all(len(p) == 2 and set(p) <= ARMS.keys() for p in pairs)
        require(known_arms and saved["moves"].keys() >= NEEDED, "Other comparisons")
        for pool, cut in product(POOLS, CUTS):
            arms = saved["totals"][pool][cut]
            require(arms.keys() == ARMS.keys(), f"{name}: other arms")
            for arm, amounts in arms.items():
                again = published(total(changes.values(), arm, pool, cut, draft))
                require(amounts == again, f"{name} {pool} {cut} {arm}: another total")
                rows += 1
            for arms in pairs:
                found = moved(changes, arms, pool, cut, draft)
                compare_moves(saved["moves"][" to ".join(arms)][pool][cut], found)
            title = "vantage, second draft" if draft == "second" else name
            short = [cid for cid, change in changes.items() if fewer(change, pool, cut, draft)]
            budgets += [f"{title} {pool} {cut} {cid}" for cid in short]
    alone = {c: [row] for name in ("history", "vantage") for c, row in groups.get(name, {}).items()}
    several = {cid for cid, case in report["cases"].items() if crowded(case)}
    require(report["multi"].keys() == several, "Other changes with a second test module")
    for cid, arms in report["multi"].items():
        again = {arm: published(total(alone[cid], arm, "unchanged", "all")) for arm in ARMS}
        require(arms == again, f"{cid}: another total of one change")
    amounts, effort = efforts(report), report["effort"]
    wrong = [name for name, n in amounts.items() if effort.get(name, n) != n]
    require(not wrong, f"Other effort: {', '.join(wrong)}")
    faults = flaws(report, known, budgets)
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


# Rows


def taken(row):
    """The accepted proofs of a test."""
    return [answer for answer in row["answers"].values() if answer["claim"] == "avoid"]


def neighbors(row, side):
    """The files beside the proof with the worst class that one of the methods gives them."""
    found = {}
    for answer in taken(row):
        for path, kind in answer["effects"].get(side, {}).items():
            found[path] = max(found.get(path, ""), kind, key=RANKED.index)
    return dict(sorted(found.items()))


def worst(row, side):
    """The class of a revision. An open obligation without a file counts as well."""
    kinds = [*neighbors(row, side).values()]
    kinds += [
        kind for a in taken(row) for place, _, kind, _ in a["open"] if place in ("", "both", side)
    ]
    return max(kinds, key=RANKED.index, default="")


def decision(row):
    if row["role"] == "withdrawn":
        return "returns" if row["restored"] else "stays out"
    if row["role"] == "unselected":
        return "not selected"
    return "leaves" if row["withdrawn"] else "stays"


def obligations(row):
    """Every open obligation once, with the methods that have it."""
    found = defaultdict(list)
    for name, answer in row["answers"].items():
        for step in answer["open"]:
            found[tuple(step)].append(name)
    return found


def joined(sid, change):
    return {draft: labels.get(sid, "unclassified") for draft, labels in change["labels"].items()}


def listed(report, known):
    """Every test with an accepted avoidance proof. The labels join a finished row."""
    rows = []
    for cid, case in sorted(report["cases"].items()):
        for sid, row in sorted(case["tests"].items()):
            found = dict(
                change=cid,
                test=sid,
                role=row["role"],
                rank=row["rank"],
                place=row["place"],
                evidence=row["evidence"],
                revisions=case["modules"],
                neighbors={side: neighbors(row, side) for side in SIDES},
                open=[
                    dict(zip(("side", "path", "class", "reason"), step, strict=True))
                    | dict(methods=names)
                    for step, names in obligations(row).items()
                ],
                claims={name: row["answers"][name]["claim"] for name in METHODS},
                proofs={name: row["answers"][name]["proof"] for name in METHODS},
                checks={name: row["answers"][name]["check"] for name in METHODS},
                isolated=row["isolated"],
                late=row["late"],
                trust=row["trust"],
                decision=decision(row),
                reason=row["reason"],
                selected={arm: spot(sid, case["orders"][arm]) for arm in ARMS},
            )
            rows.append(found | dict(label=joined(sid, known[cid])))
    return rows


# Documents


def flat(changes, report):
    """The asked tests of one population with what the tables need."""
    rows = []
    for cid, change in sorted(changes.items()):
        case = report["cases"][cid]
        for sid, row in sorted(case["tests"].items()):
            labels = joined(sid, change)
            rows.append(
                dict(
                    row,
                    change=cid,
                    family=change["family"],
                    test=sid,
                    label=labels["first"],
                    labels=" / ".join(dict.fromkeys(labels.values())),
                    multi=crowded(case),
                    ends=decision(row),
                    sides=[worst(row, side) for side in SIDES],
                )
            )
    return rows


def lettered(kind):
    return f"{CLASSES[kind]} {kind}" if kind else "no neighbor"


def beside(row, most=3):
    """The neighbor files of both revisions, or their number when there are many."""
    paths = sorted({path for side in SIDES for path in neighbors(row, side)})
    if len(paths) > most:
        return f"{len(paths)} files"
    return ", ".join(code(path) for path in paths) or "none"


def replies(row):
    """The answer of the checker for each accepted proof, once when both are equal."""
    found = [a["check"] or "no record" for a in taken(row)]
    return safe("; ".join(dict.fromkeys(found)))


def cases_of(rows):
    """One line per test with its neighbors, the classes, the checker, the outcome, the label."""
    names = ("Change", "Test", "Neighbor files", "Base", "Head", "Checker", "Outcome", "Label")
    cells = [
        (code(r["change"]), code(r["test"]), beside(r), *map(lettered, r["sides"]))
        + (replies(r), r["ends"], r["labels"])
        for r in rows
    ]
    return grid(names, cells, left=len(names))


def split(rows):
    """How many tests are isolated, and all tests by the worse class of the two revisions."""
    rows = list(rows)
    kinds = Counter(max(row["sides"], key=RANKED.index) for row in rows)
    return [len(rows), sum(r["isolated"] for r in rows), *(kinds[kind] for kind in RANKED)]


SPLIT = ("Tests", "Isolated", *(lettered(kind).capitalize() for kind in RANKED))


MECHANISMS = (
    ("settings: ", "the runner settings are missing or not supported"),
    ("after all imports the proof does not hold", "the proof fails after all imports"),
    ("its import is not followed", "the import of a file is not followed to its end"),
    ("only a restoration would settle", "a test of the same file has to restore a place"),
    ("can stay changed", "a test can leave a place changed that the proof reads"),
    ("can leave", "a test can leave a place changed that the proof reads"),
    ("outside code can change", "outside code keeps an object that the proof reads"),
    ("can reach", "code that no path shows can reach such a place"),
    ("is not followed", "a test that may write such a place is not followed to its end"),
    ("cannot be followed", "a test that may write such a place is not followed to its end"),
    ("import cycle", "an import cycle without its package above it"),
    ("the import of", "an import changes another module"),
    ("may change", "a test that may write such a place is not followed to its end"),
    ("have one name", "two files can have one name"),
    ("is no package of the proof", "a file uses a package that the proof does not list"),
)


def mechanism(reason):
    """The kind of a refusal without the names of one project. The first match counts."""
    for words, title in MECHANISMS:
        if words in reason:
            return title
    head, mark, rest = reason.partition(": ")
    text = NAMED.sub("…", rest if mark and NAMED.fullmatch(head) else reason)
    return " ".join(re.sub("…(?: …)+", "…", text).split())


def refusals(rows):
    """Open obligations by class and mechanism, then what the checker did not confirm."""
    found = defaultdict(list)
    for row in rows:
        for _, path, kind, reason in obligations(row):
            found[RANKED.index(kind), lettered(kind), mechanism(reason)].append((row, path))
        for answer in taken(row):
            if answer["check"] not in (None, "confirmed"):
                word, _, why = answer["check"].partition(": ")
                found[len(RANKED), f"checker, {word}", mechanism(why)].append((row, ""))
    cells = []
    for (_, kind, why), hits in sorted(found.items()):
        tests = {(row["change"], row["test"]) for row, _ in hits}
        files = {(row["change"], path) for row, path in hits if path}
        homes = {row["family"] for row, _ in hits}
        cells.append((kind, safe(why), len(tests), len(files), len(homes)))
    return grid(("Class", "Mechanism", "Tests", "Files", "Repositories"), cells, left=2)


def results(name, changes, draft="first"):
    """All arms of one population in both pools, at every budget and on average."""
    found = {}
    for pool in POOLS:
        key, rows = f"{name}-{pool.replace('_', '-')}", []
        for (arm, title), cut in product(ARMS.items(), CUTS):
            row = total(changes.values(), arm, pool, cut, draft)
            amounts = [f"{row[column]:,}" for column in COLUMNS]
            rows.append((title, cut, *amounts, *rates(row)))
        found[key] = grid(("Order", "K", *WIDE), rows, left=2)
        rows = [
            (title, *(trio(total(changes.values(), arm, pool, cut, draft)) for cut in CUTS))
            for arm, title in ARMS.items()
        ]
        found[key + "-budgets"] = grid(("Order", *CUTS[:-1], "No budget"), rows)
        rows = []
        for (arm, title), unit in product(ARMS.items(), ("tests", "changes", "repositories")):
            if unit == "tests":
                cells = spaced(rates(total(changes.values(), arm, pool, "all", draft)), [""] * 3)
                rows.append((title, "all tests together", *cells))
                continue
            means = averages(changes.values(), arm, pool, unit, draft)
            values = [older.percent(means[rate]["value"]) for rate in RATES]
            sizes = [f"{means[rate]['defined']} of {means[rate]['units']}" for rate in RATES]
            rows.append((title, "mean over " + unit, *spaced(values, sizes)))
        names = spaced(("Precision", "Recall", "F1"), ["Defined"] * 3)
        found[key + "-averages"] = grid(("Order", "Average", *names), rows, left=2)
    return found


def headline(groups, draft="first"):
    cells = []
    for (name, changes), arm in product(groups.items(), (BEFORE, "resolved", AFTER)):
        row = total(changes.values(), arm, "unchanged", "all", draft)
        cells.append(
            (TITLES[name], ARMS[arm])
            + tuple(f"{row[k]:,}" for k in ("selected", "tp", "fp", "fn", "tn", "uncertain"))
            + tuple(rates(row))
        )
    return grid(("Population", "Order", "Selected", *STEPS), cells, left=2)


def outcome(rows):
    ends = Counter(row["ends"] for row in rows if row["role"] == "withdrawn")
    return [sum(ends.values()), ends["stays out"], ends["returns"]]


def before_after(changes, pool="unchanged"):
    return steps(*(total(changes, arm, pool, "all") for arm in (BEFORE, AFTER)))


def gains(groups, rows):
    """What each repository contributes, and what is left without the one that loses the most."""
    each, apart = [], []
    for name, changes in groups.items():
        acts = [row for row in rows[name] if row["ends"] in ("returns", "leaves")]
        size = Counter(r["family"] for r in acts if r["ends"] == "leaves")
        size.update({row["family"]: 0 for row in acts})
        ranked = sorted(size, key=lambda family: (-size[family], family))
        for family in ranked:
            ends = Counter(row["ends"] for row in acts if row["family"] == family)
            urn = [change for change in changes.values() if change["family"] == family]
            head = (TITLES[name], safe(family), ends["returns"], ends["leaves"])
            each.append((*head, *before_after(urn)))
        apart.append((TITLES[name], "all", *before_after(changes.values())))
        if ranked and size[ranked[0]]:
            others = [c for c in changes.values() if c["family"] != ranked[0]]
            apart.append((TITLES[name], "without " + safe(ranked[0]), *before_after(others)))
    names = ("Population", "Repository", "Returns", "Leaves", *STEPS)
    return dict(
        gains=grid(names, each, left=2),
        largest=grid(("Population", "Repositories", *STEPS), apart, left=2),
    )


def conditions(groups, rows):
    """The conditions of the contract that saved ids, records and labels can decide."""
    found, homes = [], set()
    for name in ("history", "vantage"):
        if name not in groups:
            continue
        out = [row for row in rows[name] if row["ends"] in ("stays out", "leaves")]
        for label in ("affected", "uncertain"):
            title = f"Withdrawn tests that a draft labels {label}"
            found.append((name, title, sum(label in row["labels"].split(" / ") for row in out), 0))
        short = sum(
            any(fewer(change, pool, cut, draft) for draft in change["labels"])
            for change in groups[name].values()
            for pool, cut in product(POOLS, CUTS)
        )
        found.append((name, "Budgets of a change with fewer affected picks", short, 0))
        bare = sum(not row["isolated"] for row in out)
        found.append((name, "Withdrawn tests without a confirmed record", bare, 0))
        good = [r for r in out if r["ends"] == "leaves" and r["label"] == "unaffected"]
        homes |= {row["family"].partition(" (")[0] for row in good}  # A projection is no new home.
    title = "Independent repositories that lose an unaffected pick of milestone 98"
    cells = [
        (TITLES[name], title, value, bound, "yes" if value == bound else "no")
        for name, title, value, bound in found
    ]
    enough = "yes" if len(homes) > 1 else "no"
    cells.append(("Both together", title, len(homes), "at least 2", enough))
    return grid(("Population", "Measured", "Value", "Required", "Holds"), cells, left=2)


def recommendations(changes, rows):
    """Every test that leaves or enters the first K against milestone 98."""
    cells = []
    why = {(row["change"], row["test"]): row["ends"] for row in rows}
    for (cid, change), pool, cut in product(changes.items(), POOLS, CUTS):
        title = "unchanged" if pool == "unchanged" else "whole head"
        found = older.changed(change, pool, cut, arms=(BEFORE, AFTER))
        for side, tests in zip(("leaves", "enters"), found, strict=True):
            for sid, label in tests:
                end = why.get((cid, sid), "")
                cause = "own proof" if end in ("returns", "leaves") else "place of another test"
                cells.append((code(cid), title, cut, side, cause, label, code(sid)))
    names = ("Change", "Tests", "K", "Effect", "Cause", "Label", "Test")
    return grid(names, cells, left=len(names))


def projects(changes, report, rows):
    """One line for each change with a second test module, its proofs and its rates."""
    found, asked = {}, defaultdict(list)
    for row in rows:
        asked[row["change"]].append(row)
    several = {cid: change for cid, change in changes.items() if crowded(report["cases"][cid])}

    def files(cid):
        modules = report["cases"][cid]["modules"]
        return [
            arrow(modules["base"][k], modules["head"][k])
            for k in ("tests", "collected", "collection")
        ]

    names = ("Change", "Repository", "Test modules", "Collected files", "Collection")
    cells = [
        (code(cid), safe(change["family"]), *files(cid), *split(asked[cid]))
        for cid, change in several.items()
    ]
    found["projects"] = grid((*names, *SPLIT), cells, left=2)
    for pool in POOLS:
        end, urns = pool.replace("_", "-"), defaultdict(list)
        cells = []
        for cid, change in several.items():
            urns[change["family"]].append(cid)
            amounts = Counter(row["ends"] for row in asked[cid])
            line = (code(cid), safe(change["family"]), amounts["returns"], amounts["leaves"])
            cells.append((*line, *before_after([change], pool)))
        head = ("Returns", "Leaves", *STEPS)
        found["changes-" + end] = grid(("Change", "Repository", *head), cells, left=2)
        cells = []
        for family, ids in sorted(urns.items()):
            amounts = Counter(row["ends"] for cid in ids for row in asked[cid])
            line = (safe(family), len(ids), amounts["returns"], amounts["leaves"])
            cells.append((*line, *before_after([several[cid] for cid in ids], pool)))
        found["repositories-" + end] = grid(("Repository", "Changes", *head), cells)
    return found


def opened(rows):
    """Every open obligation of a change with the number of its tests."""
    counted = Counter(
        (row["change"], side, path, kind, reason)
        for row in rows
        for side, path, kind, reason in obligations(row)
    )
    cells = [
        (code(cid), side or "both", code(path) if path else "", lettered(kind), safe(why), n)
        for (cid, side, path, kind, why), n in sorted(counted.items())
    ]
    return grid(("Change", "Revision", "File", "Class", "Reason", "Tests"), cells, left=5)


def tables(report, known):
    """Every table of the two documents by name."""
    groups = grouped(report, known)
    rows = {name: flat(changes, report) for name, changes in groups.items()}
    every = [row for name in ("vantage", "history") for row in rows.get(name, ())]
    here = {c: x for name in ("vantage", "history") for c, x in groups.get(name, {}).items()}
    found = dict(headline=headline(groups), conditions=conditions(groups, rows))
    for name, changes in groups.items():
        found |= results(name, changes)
    if "vantage" in groups:
        found |= results("second", groups["vantage"], "second")
        found["second-headline"] = headline(dict(vantage=groups["vantage"]), "second")
    names = ("Population", "Older withdrawals", "Stay out", "Return", "Blocked by milestone 99")
    cells = []
    for name, part in rows.items():
        blocked = [row for row in part if row["role"] == "protected" and not row["late"]]
        cells.append(
            (TITLES[name], *outcome(part), len(blocked), sum(r["withdrawn"] for r in blocked))
        )
    found["decisions"] = grid((*names, "Of these leave"), cells)
    old = [row for row in every if row["role"] == "withdrawn"]
    blocked = [row for row in every if row["role"] == "protected" and not row["late"]]
    found["withdrawals"] = cases_of(row for row in old if row["multi"] is not False)
    found["withdrawals-alone"] = cases_of(row for row in old if row["multi"] is False)
    found["blocked"] = cases_of(blocked)
    parts = [("beside a second test module", True), ("the only test module", False)]
    parts += [("in a run that is not settled", None)]
    cells = [(name, *outcome(r for r in old if r["multi"] is flag)) for name, flag in parts]
    found["audit"] = grid(("The file of the test is", "Withdrawn", "Stay out", "Return"), cells)
    several = [row for row in every if row["multi"]]
    cells = [(title, *split(r for r in several if r["role"] == k)) for k, title in ROLES.items()]
    found["proofs"] = grid(("Role", *SPLIT), [*cells, ("All", *split(several))])
    single = [row for row in every if row["multi"] is False]
    cells = [(title, *split(r for r in single if r["role"] == k)) for k, title in ROLES.items()]
    found["proofs-alone"] = grid(("Role", *SPLIT), [*cells, ("All", *split(single))])
    found["refusals"] = refusals(every)
    found["open"] = opened(every)
    found |= gains(groups, rows) | projects(here, report, every)
    acts = [row for row in every if row["ends"] in ("returns", "leaves")]
    cells = [
        (code(r["change"]), code(r["test"]), r["ends"], r["place"], r["labels"], safe(r["reason"]))
        for r in acts
    ]
    names = ("Change", "Test", "Effect", "Place", "Label", "Reason")
    found["changed"] = grid(names, cells, left=len(names))
    found["recommendations"] = recommendations(here, every)
    cells = [(safe(name), f"{n:,}") for name, n in counts(report["effort"])]
    found["effort"] = grid(("Counted", "Number"), cells)
    return found


def counts(effort, above=""):
    """The amounts of the study by name. A nested group gets the name of its parent."""
    for name, value in sorted(effort.items()):
        if isinstance(value, dict):
            yield from counts(value, f"{above}{name}, ")
        else:
            yield above + name, value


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
    for name in ("withdrawn", "restored"):
        found = {
            cid: sorted(sid for sid, row in case["tests"].items() if row[name])
            for cid, case in report["cases"].items()
        }
        saved = {cid: sorted(ids) for cid, ids in seal[name].items() if ids}
        require(saved == {c: ids for c, ids in found.items() if ids}, f"Other {name} tests")
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    require(seal["totals"].keys() == groups.keys(), "The receipt has other populations")
    for name, part in groups.items():
        for pool, arm in product(POOLS, ARMS):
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
        report = json.loads((REPORTS / "cross-file-state-draft.json").read_bytes())
    else:
        seal = json.loads((DATA / "receipt.json").read_bytes())
        report = json.loads(checked(REPORTS, "cross-file-state.json", seal["sha256"]))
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
