"""Recount the path closure study from saved rows, saved ids and the immutable labels.

python -m scripts.recount_path_closure [--draft | --write]

Nothing here comes from the study, from its scorers or from its shared arm builder. The recounted
numbers fill the tables of the documents, and a stale table fails. A draft reaches no document.
"""

import argparse
import json
import re
from collections import Counter, defaultdict
from itertools import product
from math import isclose

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts.meridian_inputs import FROZEN
from scripts.scope_study import ROOT, checked

DATA = ROOT / "datasets/path-closure-v1"
REPORTS = ROOT / "reports"
LIFECYCLE = ROOT / "datasets/lifecycle-flow-v1"
LIFECYCLE_PIN = "bb6c440730b3b3519c96521b7ddca6017d2b850527e39b08949736793a3329cd"
RUNNER_PIN = "845a31d1ee48857e41d730eaeca2700225db922589bdb447eddfe9dc1ce225f4"
STUDIES = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")
POOLS = ("whole_head", "unchanged")
CUTS = ("1", "3", "5", "10", "all")
LABELS = ("affected", "unaffected", "uncertain", "unclassified")
AUTHORED = ("authored", "derived", "control", "response-control")
WEAK = ("conservative", "mixed", "unavailable")
OUTSIDE = {"external", "opaque", "plugin", "decorator"}
WITH_REACH = ("additions", "combined", "ranking")
ARMS = (
    *("parent", "additions", "cuts", "combined"),
    *("closed-cuts", "ranking", "uncaptured-cuts", "protected-cuts"),
)
OUTCOMES = (
    *("edited", "reached", "avoided", "protected", "settings"),
    *("rejected", "unavailable", "exhausted", "unproved"),
)
CHECKED = (
    *("losses", "budgets", "evidence", "vetoes", "protected", "obligations"),
    *("checked", "consistent", "benefit", "breadth", "assumptions"),
)
ROUTES = ("early-exit", "uncalled", "unloaded")
USES = ("proposed", "accepted", "refused", "cancelled", "kept", "withdrawn", "projects", "authored")
ELSEWHERE = ("strict gain", "replication", "determinism", "resources", "audits")
GONE_FILE = ("source does not parse", "the test file is absent")
BOTH = ["paths", "a reach proof and an avoidance proof both hold"]
DOCUMENTS = ("README.md", "BUDGETS.md", "REMAINING.md")
DIAGNOSTIC = ("cuts", "uncaptured-cuts", "protected-cuts")
GROUPS = dict(previous_panel="panel", history="history")
LAST = ("checker", "settings", "protected")
WIDE = ("TP", "FP", "FN", "TN", "U", "X", "Precision", "Recall", "F1")
NAMED = re.compile(r"\[[^\]]*\]|[^\s:,()]*[_/.\d][^\s,()]*")  # a place, or a name with a mark in it


# One change


def lineage(original, rows):
    """The parent order with its evidence, all older orders, protections and withdrawals."""
    older = {
        name: {s: original["categories"][name][s] for s in original["orders"][name]}
        for name in (*FROZEN, "combined")
    }
    kinds = dict(older["combined"])
    for name, row in rows.items():
        require(row["retained"] == list(kinds) and not row["withdrawn"], "Broken parent chain")
        kinds |= {sid: name for sid in sorted(row["claims"])}
        older[name] = dict(kinds)
    held, gone, level = defaultdict(list), set(), original
    for study in STUDIES:
        for name, key in ((study, "decisions"), ("lifecycle", "lifecycle")):
            for sid, row in (level.get(key) or {}).items():
                if row["action"] == "retain":
                    held[sid].append([name, row["kind"], row["reason"]])
                gone |= {sid} if row["action"] in ("exclude", "remove") else set()
        held_back = [(sid, "veto", "withdrawal refused") for sid in level.get("vetoes") or ()]
        excluded = level.get("prior_exclusions") or ()
        gone |= {sid for _, sid in excluded}
        for sid, kind, why in [*held_back, *((s, "prior exclusion", ref) for ref, s in excluded)]:
            held[sid].append([study, kind, why])
        level = level.get("reference") or {}
    return kinds, older, {s: held[s] for s in kinds if s in held}, sorted(gone)


def expected(sid, row, record, claimed, held, settings):
    """The only outcome that fits the evidence of one row, with the conditions that hold it."""
    if claimed:
        return "reached", []
    if record is None:
        require(row["open"], "Neither a record nor an open obligation")
        why = row["open"][0][1]
        if why.startswith(GONE_FILE):
            return "unavailable", []
        return "exhausted" if why.endswith("limit") else "unproved", []
    require(row["open"] == [], "A complete proof with an open obligation")
    if "refused" in row:
        return "rejected", []
    holds = [["protected", "an earlier method decided to keep the test"]] if sid in held else []
    if settings["status"] != "supported":
        holds.append(["settings", f"{settings['status']}: {settings['reason']}"])
    # The study may also find that the project provides an assumed dependency itself.
    holds += [h for h in row.get("holds", []) if h[1].startswith("the project may provide ")]
    return holds[0][0] if holds else "avoided", holds


def level_of(record):
    kinds = {kind for kind, _ in record["assumptions"]}
    return "isolated" if kinds & OUTSIDE else "dependency" if "dependency" in kinds else "closed"


def route_of(record, symbols):
    both = [record["base"], record["head"]]
    if any(symbol in side["entered"] for side in both for symbol in symbols):
        return "early-exit"
    files = {symbol.split("::")[0] for symbol in symbols}
    loaded = {path for side in both for path in side["loaded"] if not is_test_file(path)}
    return "uncalled" if files & loaded else "unloaded"


def review(case, original, kinds, held, later):
    """Check every selected test against its own record. Return the reach claims in use."""
    rows, records, direct = case["rows"], case["records"], set(original["direct"])
    ranked = sorted(rows, key=lambda sid: rows[sid]["rank"])
    require(ranked == list(kinds), "The rows are not the parent order")
    require([rows[s]["rank"] for s in ranked] == list(range(1, len(kinds) + 1)), "Broken ranks")
    require({s: rows[s]["category"] for s in rows} == kinds, "Changed evidence category")
    require(records.keys() <= rows.keys() - direct, "A record without a row")
    claims, given = (later["claims"], later["proposed"]) if later else ({}, {})
    answered = claims.keys() | (later["rejected"] if later else {}).keys()
    require(given.keys() == answered, "A reach proposal without an answer")
    ends = {sid: found["reason"] for sid, found in later["outcomes"].items()} if later else {}
    symbols = {change["symbol"] for change in original["changes"]}
    sources = {
        (record["base"]["source"], record["head"]["source"])
        for record in [*records.values(), *claims.values()]
    }
    require(len(sources) <= 1, "Records of different sources")
    routes = {sid: route_of(record, symbols) for sid, record in records.items()}
    require(case["proposed"] == routes, "Unfounded route of a proof")
    failed_paths = set()
    for sid, row in rows.items():
        record, claim = records.get(sid), claims.get(sid)
        if sid in direct:
            require(row["outcome"] == "edited" and row["open"] == [], "An edited test was judged")
            continue
        if record:
            require((record["claim"], record["test"]) == ("avoid", sid), "Foreign record")
            require(record["tier"] == level_of(record), "Unfounded tier")
        crashed = ends.get(sid, "").startswith("internal ")
        named = [
            why for name, why in row["open"] if name == "reach" and why.startswith("internal ")
        ]
        require(named == ([ends[sid]] if crashed else []), "A hidden or an invented crash")
        if crashed or record and sid in given:
            # The producer proved both, or its reach search broke off. Neither claim may act then,
            # whatever a checker said.
            doubt = ["reach", ends[sid]] if crashed else BOTH
            require(row["outcome"] == "unproved" and row["open"][:1] == [doubt], "Hidden conflict")
            require(not record or len(row["open"]) == 1, "A complete proof with an open obligation")
            require(not {"tier", "holds", "route", "refused"} & row.keys(), "A used conflict")
            continue
        if any(name == "paths" and why.startswith("internal ") for name, why in row["open"]):
            require(record is None and len(row["open"]) == 1, "Invalid avoidance failure")
            failed_paths.add(sid)
            claim = None
        outcome, holds = expected(sid, row, record, claim, held, case["settings"])
        require(row["outcome"] == outcome and row.get("holds", []) == holds, "Unfounded outcome")
        tier = claim["tier"] if claim else record["tier"] if record else None
        require(row.get("tier") == tier, "The row has another tier than its record")
        route = routes[sid] if record and "refused" not in row else None
        require(row.get("route") == route, "Unfounded route")
    return {
        sid: claim["tier"]
        for sid, claim in claims.items()
        if sid not in records and sid not in failed_paths
    }


def used(changes):
    """What became of every complete proof, by the route that its own record shows."""
    found = []
    for cid, change in changes.items():
        spot = ("projects", change["repository"])
        if change["population"] in AUTHORED:
            spot = ("authored", cid)
        left = set(change["arms"]["cuts"])
        for sid, route in change["case"]["proposed"].items():
            row = change["case"]["rows"][sid]
            state = "kept" if sid in left else "withdrawn"
            if "refused" in row or "tier" not in row:
                state = "refused" if "refused" in row else "cancelled"
            found.append((route, state, spot))
    table = {}
    for route in ROUTES:
        mine = [(state, spot) for name, state, spot in found if name == route]
        good = [(state, spot) for state, spot in mine if state in ("kept", "withdrawn")]
        amounts = Counter(state for state, _ in mine)
        amounts += Counter(kind for kind, _ in {spot for _, spot in good})
        amounts += Counter(proposed=len(mine), accepted=len(good))
        table[route] = {name: amounts[name] for name in USES}
    return table


def arrange(rows, kinds, direct, reached, later):
    """Every arm, built from outcomes alone."""
    order = list(kinds)

    def without(*reasons):
        return [s for s in order if reason(rows[s]) not in reasons]

    def reason(row):
        """What a guarded cut and each diagnostic arm may take, or None."""
        holds = [name for name, _ in row.get("holds", [])]
        if row["outcome"] == "avoided":
            return "closed" if row["tier"] == "closed" else "leaning"
        if row["outcome"] == "settings" and holds == ["settings"]:
            return "missing" if row["holds"][0][1].startswith("missing:") else None
        return "kept" if row["outcome"] == "protected" and holds == ["protected"] else None

    arms = dict(parent=order, cuts=without("closed", "leaning"))
    arms["closed-cuts"] = without("closed")
    arms["uncaptured-cuts"] = without("closed", "leaning", "missing")
    arms["protected-cuts"] = without("closed", "leaning", "kept")
    if later is None:
        return arms | dict.fromkeys(WITH_REACH)
    new = sorted(later["added"])
    require(set(new) == reached.keys() - rows.keys(), "Added tests and reach claims differ")
    arms["additions"], arms["combined"] = order + new, arms["cuts"] + new
    groups = [[], [], [], [], []]
    for sid in order:
        tier, strong = reached.get(sid), kinds[sid] not in WEAK
        place = {"confirmed": 1, "conditional": 2}.get(tier, 3 if strong else 4)
        groups[0 if sid in direct else place].append(sid)
    arms["ranking"] = [sid for group in groups for sid in group]
    return arms


def tags(arm, order, kinds, reached):
    shown = {s: tier + " reach" for s, tier in reached.items()} if arm in WITH_REACH else {}
    return {s: shown.get(s) or kinds[s] for s in order}


# Budgets


def count(labels, hidden, order, shown, cut):
    """Every amount of one change at one cut, with the parts of the averages."""
    require(len(order) == len(set(order)) and set(order) <= labels.keys(), "Invalid selection")
    population = [s for s in labels if s not in hidden]
    ranked = [s for s in order if s not in hidden]
    picks = ranked if cut == "all" else ranked[: int(cut)]
    chosen, left = Counter(labels[s] for s in picks), Counter()
    for sid in set(population) - set(picks):
        left[labels[sid]] += 1
    tp, fp, fn, tn = (n[v] for n in (chosen, left) for v in ("affected", "unaffected"))
    places = [i for i, s in enumerate(picks, 1) if labels[s] == "affected"]
    unknown = sum(chosen[v] + left[v] for v in ("uncertain", "unclassified"))
    amounts = dict(eligible=len(population), direct=len(labels.keys() & hidden) if hidden else None)
    amounts |= dict(selected=len(picks), tp=tp, fp=fp, fn=fn, tn=tn)
    amounts |= {v: chosen[v] + left[v] for v in LABELS}
    amounts |= {v + "_selected": chosen[v] for v in ("uncertain", "unclassified")}
    amounts["saturated"] = int(cut != "all" and tp == int(cut))
    ideal = sum(found / place for found, place in enumerate(places, 1))
    means = dict(
        ratios(tp, fp, fn),
        average_precision=ideal / (tp + fn) if tp + fn and not unknown else None,
        reciprocal_rank=(1 / places[0] if places else 0.0) if tp + fn else None,
    )
    return amounts, Counter(shown[s] for s in picks), means, places[0] if places else None, picks


def ratios(tp, fp, fn):
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    both = precision is not None and recall is not None
    return dict(
        precision=precision, recall=recall, f1=2 * tp / (2 * tp + fp + fn) if both else None
    )


def aggregate(rows, edited):
    """The saved form of a sum over changes. The number of edits is the same in both pools."""
    amounts, evidence = Counter(), Counter()
    for found, shown, *_ in rows:
        amounts.update({k: v for k, v in found.items() if k != "direct"})
        evidence.update(shown)
    names = ("eligible", "selected", "tp", "fp", "fn", "tn", *LABELS, "saturated")
    total = {k: amounts[k] for k in (*names, "uncertain_selected", "unclassified_selected")}
    rates = ratios(total["tp"], total["fp"], total["fn"])
    for name, miss in (("precision", "fp"), ("recall", "fn")):
        bottom = total["tp"] + total[miss]
        rates[name] = dict(numerator=total["tp"], denominator=bottom, value=rates[name])
    macro = {}
    for name in ("precision", "recall", "f1", "average_precision", "reciprocal_rank"):
        values = [means[name] for _, _, means, *_ in rows if means[name] is not None]
        average = sum(values) / len(values) if values else None
        macro[name] = dict(value=average, defined=len(values))
    return dict(
        cases=len(rows), direct=edited, **total, **rates, macro=macro, evidence=dict(evidence)
    )


def same(saved, found):
    """Equal shape and amounts. Averages may differ in the last digits of their sums."""
    if isinstance(found, float) and isinstance(saved, float):
        return isclose(saved, found, rel_tol=1e-12)
    if isinstance(found, dict) and isinstance(saved, dict):
        return saved.keys() == found.keys() and all(same(saved[k], found[k]) for k in found)
    return type(saved) is type(found) and saved == found


# Differences and conditions


def movement(before, after, rows, reached, views):
    old, new = ({s: i for i, s in enumerate(order, 1)} for order in (before, after))
    slots = defaultdict(dict)
    for (pool, cut), (left, right) in views.items():
        slots[pool][cut] = dict(
            entered=[s for s in right if s not in set(left)],
            displaced=[s for s in left if s in new and s not in set(right)],
            removed=[s for s in left if s not in new],
        )
    return dict(
        withdrawn={s: [old[s], rows[s]["tier"]] for s in before if s not in new},
        added={s: [new[s], reached[s]] for s in after if s not in old},
        moved={s: [old[s], new[s]] for s in before if s in new and old[s] != new[s]},
        slots=dict(slots),
    )


def keepers(case, sid):
    """The names of everything that is known to keep one test."""
    row, status = case["rows"][sid], case["settings"]["status"]
    names = ["checker"] if "refused" in row else sorted(name for name, _ in row["open"])
    if status != "supported" or "settings" in [name for name, _ in row.get("holds", [])]:
        names.append("settings")
    return [*names, "protected"] if sid in case["held"] else names


def waits(case, sid):
    return " + ".join(keepers(case, sid)) or "none"


def inventory(cases, labels, ids):
    table = dict(outcomes={name: Counter() for name in OUTCOMES}, open={}, blockers={})
    for cid in ids:
        for sid, row in cases[cid]["rows"].items():
            label, outcome = labels[cid][sid], row["outcome"]
            table["outcomes"][outcome][label] += 1
            if outcome not in ("edited", "reached"):
                table["blockers"].setdefault(waits(cases[cid], sid), Counter())[label] += 1
                for name, _ in row["open"][:1]:
                    table["open"].setdefault(name, Counter())[label] += 1
    size = sum(sum(n.values()) for n in table["outcomes"].values())
    return dict(selected=size, **table)


def conditions(arm, change):
    """The counterexamples that one change gives to each condition, without their order."""
    labels, older, order = change["labels"], change["older"], change["arms"][arm]
    now, rows, found = change["tags"][arm], change["case"]["rows"], defaultdict(set)
    every = {**older, "parent": change["tags"]["parent"]}
    for name, picks in every.items():
        found["losses"] |= {(s, labels[s]) for s in picks if s not in now} - {
            (s, "unaffected") for s in picks
        }
        for sid in picks.keys() & now.keys():
            old, new = picks[sid], now[sid]
            if new in WEAK and old not in WEAK or old == "direct" and new != "direct":
                found["evidence"].add((sid, name, old, new))
    for pool, cut in product(POOLS, CUTS):
        hidden = change["direct"] if pool == "unchanged" else set()

        def affected(picks, hidden=hidden, cut=cut):
            ranked = [s for s in picks if s not in hidden]
            return [labels[s] for s in ranked[: None if cut == "all" else int(cut)]].count(
                "affected"
            )

        most, mine = max(map(affected, every.values())), affected(order)
        if mine < most:
            found["budgets"].add((pool, cut, most, mine))
    lost = [s for s in change["arms"]["parent"] if s not in now]
    out = {*change["gone"], *(s for picks in change["older"].values() for s in picks)}
    found["vetoes"] = {(s,) for s in out.difference(change["arms"]["parent"]) if s in now}
    found["protected"] = {(s,) for s in lost if s in change["held"]}
    found["obligations"] = {(s,) for s in lost if "settings" in keepers(change["case"], s)}
    found["checked"] = {
        (s,) for s in lost if s not in change["case"]["records"] or "refused" in rows[s]
    }
    found["consistent"] = {(s,) for s, row in rows.items() if row["open"][:1] == [BOTH]}
    return found


def benefit(arm, changes):
    projects = dict(affected=set(), precision=set())
    for change in changes.values():
        old, new = set(change["arms"]["parent"]), set(change["arms"][arm])
        out, into = (Counter(change["labels"][s] for s in ids) for ids in (old - new, new - old))
        if change["population"] not in AUTHORED:
            if into["affected"] > out["affected"]:
                projects["affected"].add(change["repository"])
            if out["unaffected"] > into["unaffected"] and out["affected"] == 0:
                projects["precision"].add(change["repository"])
    return {name: sorted(found) for name, found in projects.items()}


def judge(arm, changes, saved):
    """Compare the saved conditions of one arm with a second derivation."""
    require(saved.keys() == {*CHECKED, *ELSEWHERE}, "Unknown release condition")
    found = defaultdict(list)
    for cid, change in changes.items():
        for name, rows in conditions(arm, change).items():
            found[name] += [(cid, *row) for row in rows]
    listed = {name: [tuple(row) for row in saved[name]["found"]] for name in CHECKED[:8]}
    # The two saved names of an older order are checked against that order itself.
    for cid, sid, _, name in listed["losses"]:
        require(name == "parent" or sid in changes[cid]["older"][name], "Loss of no older pick")
    listed["losses"] = [row[:3] for row in listed["losses"]]
    require(
        all(row[3] in ("parent", *changes[row[0]]["older"]) for row in listed["budgets"]), "Name"
    )
    listed["budgets"] = [(*row[:3], *row[4:]) for row in listed["budgets"]]
    for name, rows in listed.items():
        require(sorted(rows) == sorted(found[name]), f"Counterexamples differ for {name}")
        status = "fail" if rows else "pass"
        require(saved[name]["status"] == status, f"Unfounded status of {name}")
    won = benefit(arm, changes)
    projects = {*won["affected"], *won["precision"]}
    for name, least in (("benefit", 1), ("breadth", 2)):
        status = "pass" if len(projects) >= least else "fail"
        require(saved[name] == dict(status=status, found=won), f"Unfounded status of {name}")
    require(saved["assumptions"] == dict(status="fail", found=[]), "Scenario evidence was hidden")
    for name in ELSEWHERE:
        require(saved[name] == dict(status="unavailable", found=[]), f"Nothing here shows {name}")


def shared(change, later):
    """The facts of one change from its rows and from the milestone 95 answers."""
    rows, reached = change["case"]["rows"], change["reached"]
    done = {
        s: row["tier"]
        for s, row in rows.items()
        if row["outcome"] in ("avoided", "protected")
        and "settings" not in dict(row.get("holds", []))
    }
    still = {s: ["reach", row["reason"]] for s, row in (later["outcomes"] if later else {}).items()}
    for sid, row in rows.items():
        still.pop(sid, None)
        if sid in reached or sid in done or row["outcome"] == "edited":
            continue
        reasons = [["paths", row["refused"]]] if "refused" in row else row["open"]
        still[sid] = (reasons or [h for h in row["holds"] if h[0] == "settings"])[0]
    tags = {s: rows[s]["route"] for s in done} | {s: later["mechanism"][s] for s in reached}
    protected = sorted(change["held"])
    return dict(reach=reached, avoid=done, open=still, protected=protected, mechanism=tags)


# Documents


def percent(value):
    return "—" if value is None else f"{100 * value:.2f}%"


def both(old, new, write="{:,}".format):
    left, right = write(old), write(new)
    return left if left == right else f"{left} → {right}"


def inert(text):
    """A reason can quote analyzed source. Keep it on one line, in its cell and without markup."""
    flat = " ".join(str(text).split())
    flat = flat if len(flat) <= 160 else flat[:157] + "..."
    for old, new in (("<", "&lt;"), (">", "&gt;"), ("`", "'"), ("|", "\\|")):
        flat = flat.replace(old, new)
    return flat


def grouped(answer):
    """An answer of the checker without the names, places and numbers of one project."""
    word, _, rest = answer.partition(": ")
    rest = NAMED.sub("…", rest.removeprefix("base: ").removeprefix("head: "))
    return f"{word}: {inert(re.sub('…(?: …)+', '…', rest))}"


def grid(names, rows, left=1):
    """A table. The first `left` columns are text and the others are numbers."""
    rows, marks = list(rows), ["---"] * left + ["---:"] * (len(names) - left)
    lines = ["| " + " | ".join(map(str, row)) + " |" for row in (names, marks, *rows)]
    return lines if rows else ["None."]


def measured(old, new):
    keys = ("tp", "fp", "fn", "tn", "uncertain_selected", "unclassified_selected")
    cells = [both(old[key], new[key]) for key in keys]
    cells += [
        both(old[key]["value"], new[key]["value"], percent) for key in ("precision", "recall")
    ]
    return [*cells, both(old["f1"], new["f1"], percent)]


def spread(table, total=False, most=None):
    """Rows of a table that counts draft labels, the largest first unless a total closes it."""
    rows = [(name, Counter(found)) for name, found in table.items()]
    if total:
        rows.append(("All", sum((found for _, found in rows), Counter())))
    else:
        rows.sort(key=lambda row: (-row[1].total(), row[0]))
    if most and (rest := rows[most:]):
        rows = [*rows[:most], (f"{len(rest)} others", sum((n for _, n in rest), Counter()))]
    return [
        (name, f"{found.total():,}", *(f"{found[label]:,}" for label in LABELS))
        for name, found in rows
    ]


def why(row):
    """What keeps one selected test: an obligation or a condition, and its reason."""
    if "refused" in row:
        return "checker", row["refused"]
    return (row["open"] or row.get("holds") or [("—", "—")])[0]


def tables(report, frozen):
    """Every generated table by name, from a report that has passed the audit."""
    cases, totals, fresh = report["cases"], report["totals"], set(frozen["fresh"])
    present = [arm for arm in ARMS if arm in totals["history"]["unchanged"]["all"]]
    out = scores(totals, present)
    counted = ("All", *(label.capitalize() for label in LABELS))
    for group, short in GROUPS.items():
        table = report["accounting"][group]
        out[f"outcomes-{short}"] = grid(
            ("Outcome", *counted), spread(table["outcomes"], total=True)
        )
        out[f"open-{short}"] = grid(("First open obligation", *counted), spread(table["open"]))
        out[f"blockers-{short}"] = grid(("Kept by", *counted), spread(table["blockers"], most=20))
    out["gate"] = grid(
        ("Condition", *(f"`{arm}`" for arm in present[1:])),
        [
            (name, *(verdict(report["gate"][arm][name]) for arm in present[1:]))
            for name in (*CHECKED, *ELSEWHERE)
        ],
        left=len(present),
    )
    out["regressions"] = grid(
        ("Arm", "Change", "Pool", "Budget", "Earlier order", "Affected there", "Affected here"),
        [
            (f"`{arm}`", f"`{cid}`", pool, cut, f"`{name}`", most, mine)
            for arm in present[1:]
            if arm not in DIAGNOSTIC[1:]
            for cid, pool, cut, name, most, mine in report["gate"][arm]["budgets"]["found"]
        ],
        5,
    )

    gone, left, disputed = [], [], []
    authored, answers, refusals, reasons = {}, {}, {}, {}
    for cid, case in sorted(cases.items()):
        original, slot = frozen["cases"][cid], 0
        labels, direct, kept = (
            original["labels"],
            set(original["direct"]),
            set(case["orders"]["cuts"]),
        )
        for sid in case["orders"]["parent"]:
            row, label, slot = case["rows"][sid], labels[sid], slot + (sid not in direct)
            place = (f"`{cid}`", f"`{sid}`", label)
            if sid not in kept:
                gone.append((cid, *place, row["tier"], row["route"], f"{slot} / {row['rank']}"))
            elif cid in fresh and sid not in direct and label != "affected":
                name, reason = why(row)
                kept_by = waits(case, sid)
                left.append(
                    (place[0], slot, *place[1:], row["outcome"], name, inert(reason), kept_by)
                )
            if sid in case["records"] and label != "unaffected":
                if original["population"] in AUTHORED:
                    authored.setdefault(row["outcome"], Counter())[label] += 1
                else:
                    disputed.append((*place, row["outcome"], case["records"][sid]["tier"]))
            if "refused" in row:
                answers.setdefault(row["refused"].partition(":")[0], Counter())[label] += 1
                refusals.setdefault(grouped(row["refused"]), Counter())[label] += 1
            elif row["open"]:
                name, reason = row["open"][0]
                reasons.setdefault(f"{name}: {inert(reason)}", Counter())[label] += 1
    listed = ("Case", "Stable test ID", "Draft label")
    for name, new in (("panel", True), ("earlier", False)):
        out[f"withdrawn-{name}"] = grid(
            (*listed, "Tier", "Route", "Rank"), [r[1:] for r in gone if (r[0] in fresh) == new], 6
        )
    out["remaining-panel"] = grid(
        ("Case", "Slot", *listed[1:], "Outcome", "Obligation", "Reason", "Kept by"), left, 8
    )
    out["disputed"] = grid((*listed, "Outcome", "Tier"), disputed, 5)
    out["disputed-authored"] = grid(("Outcome", *counted), spread(authored))
    out["rules"] = grid(
        ("Route", *(name.capitalize() for name in USES)),
        [(f"`{r}`", *(f"{report['rules'][r][name]:,}" for name in USES)) for r in ROUTES],
    )
    out["answers"] = grid(("Answer of the checker", *counted), spread(answers))
    out["refusals"] = grid(("Refusal", *counted), spread(refusals, most=15))
    out["reasons"] = grid(("First open obligation and reason", *counted), spread(reasons, most=20))
    out["protections"] = protections(cases, frozen)
    for group, short in GROUPS.items():
        spare = extras(cases, frozen, fresh if group == "previous_panel" else cases)
        out[f"overlap-{short}"] = overlap(spare)
        out[f"concentration-{short}"] = concentration(spare)
        if group == "previous_panel":
            out["bounds"] = bounds(spare, totals[group]["unchanged"]["all"])
    out |= summary(gone, cases, frozen, fresh)
    return out


def scores(totals, present):
    """All arms without a cut, and each candidate against the parent at every budget."""
    out = {}
    for (group, short), pool in product(GROUPS.items(), POOLS):
        name, rows = f"{short}-{pool.replace('_', '-')}", totals[group][pool]
        for kind, arms in (
            ("arms", [a for a in ARMS if a not in DIAGNOSTIC[1:]]),
            ("diagnostic", DIAGNOSTIC),
        ):
            out[f"{kind}-{name}"] = grid(
                ("Arm", "Selected", *WIDE),
                [
                    (f"`{arm}`", f"{row['selected']:,}", *measured(row, row))
                    for arm in arms
                    if arm in present
                    for row in [rows["all"][arm]]
                ],
            )
        if {"additions", "combined", "ranking"} <= set(present):
            out[f"gains-{name}"] = grid(
                ("Budget", "Finding tests", "Dropping extras", "Joint", "Combined", "Reordering"),
                [(cut, *gains(rows[cut])) for cut in CUTS],
            )
        for arm in present[1:]:
            out[f"{name}-{arm}"] = grid(
                ("Budget", *WIDE),
                [(cut, *measured(rows[cut]["parent"], rows[cut][arm])) for cut in CUTS],
            )
    return out


def gains(arms):
    """Change of TP, FP and uncertain picks by its source. The first three add up to the fourth."""

    def change(arm):
        keys = ("tp", "fp", "uncertain_selected")
        return [arms[arm][key] - arms["parent"][key] for key in keys]

    found, dropped, combined = map(change, ("additions", "cuts", "combined"))
    joint = [c - a - b for a, b, c in zip(found, dropped, combined, strict=True)]
    parts = (found, dropped, joint, combined, change("ranking"))
    return [" / ".join(f"{n:+d}" if n else "0" for n in part) for part in parts]


def protections(cases, frozen):
    """One line for each reason of an earlier study to keep unchanged tests, and what it keeps."""
    lines, changes = {}, defaultdict(set)
    for cid, case in cases.items():
        labels = frozen["cases"][cid]["labels"]
        for sid in case["held"].keys() - set(case["direct"]):
            alone = [name for name, _ in case["rows"][sid].get("holds", [])] == ["protected"]
            for why in map(tuple, case["held"][sid]):
                found = lines.setdefault(why, Counter())
                found[labels[sid]] += 1
                found["proved"] += labels[sid] == "unaffected" and alone
                changes[why].add(cid)
    order = sorted(lines, key=lambda why: (-lines[why]["unaffected"], why))
    keys = ("unaffected", "proved", "uncertain", "affected")
    return grid(
        ("Study", "Kind", "Reason", "Changes", "Extras", "Proved", "Uncertain", "Affected"),
        [
            (*map(inert, why), len(changes[why]), *(lines[why][key] for key in keys))
            for why in order
        ],
        3,
    )


def extras(cases, frozen, ids):
    """Unchanged picks of the parent with the draft label unaffected, and what became of them."""
    found = []
    for cid in sorted(ids):
        case, original = cases[cid], frozen["cases"][cid]
        for sid, row in case["rows"].items():
            if original["labels"][sid] == "unaffected" and sid not in case["direct"]:
                found.append(
                    dict(
                        project=original["repository"],
                        case=cid,
                        outcome=row["outcome"],
                        held=sid in case["held"],
                        kept=[] if row["outcome"] in ("avoided", "reached") else keepers(case, sid),
                    )
                )
    return found


def overlap(found):
    """The extras of each blocker, those that it keeps alone and those of each pair."""
    kept, last = [set(row["kept"]) for row in found if row["kept"]], LAST
    seen = set().union(*kept)
    names = [*sorted(seen - {*last}), *(name for name in last if name in seen)]
    ends = Counter(row["outcome"] for row in found if not row["kept"])
    return [
        *grid(
            ("Kept by", "Extras", "Alone", *names),
            [
                (
                    name,
                    sum(name in row for row in kept),
                    kept.count({name}),
                    *("—" if o == name else sum({name, o} <= row for row in kept) for o in names),
                )
                for name in names
            ],
        ),
        "",
        f"{len(found)} extras: {ends['avoided']} withdrawn, {ends['reached']} with a reach proof, "
        f"{len(kept)} kept by at least one of these.",
    ]


def concentration(found, most=10):
    """The projects with the most extras, and what keeps most of them there."""
    projects = defaultdict(list)
    for row in found:
        projects[row["project"]].append(row)
    order = sorted(projects, key=lambda name: (-len(projects[name]), name))
    parts = [(inert(name), projects[name]) for name in order[:most]]
    if rest := order[most:]:
        parts.append((f"{len(rest)} others", [row for name in rest for row in projects[name]]))
    lines = []
    for name, rows in [*parts, (f"All {len(order)}", found)]:
        ways = Counter(" + ".join(row["kept"]) for row in rows if row["kept"])
        way = min(ways, key=lambda text: (-ways[text], text), default=None)
        lines.append(
            (
                name,
                f"{way} ({ways[way]})" if way else "—",
                len({row["case"] for row in rows}),
                len(rows),
                percent(len(rows) / len(found) if found else None),
                sum(row["outcome"] == "avoided" for row in rows),
                sum(row["held"] for row in rows),
            )
        )
    names = ("Project", "Most often kept by", "Changes", "Extras", "Share", "Withdrawn")
    return grid((*names, "Protected"), lines, 2)


def bounds(found, arms):
    """What the panel can reach while earlier decisions stand, next to what the arms do reach."""
    now = arms["parent"]
    every = now["tp"] + now["fn"]
    rows = [
        ("Milestone 94", now["tp"], now["fp"]),
        ("Every missed test found, nothing withdrawn", every, now["fp"]),
        (
            "Every missed test found, only protected extras left",
            every,
            sum(row["held"] for row in found),
        ),
        *(
            (f"`{arm}`", arms[arm]["tp"], arms[arm]["fp"])
            for arm in ("cuts", "combined")
            if arm in arms
        ),
    ]
    return grid(
        ("Unchanged panel tests, no budget", "TP", "FP", "Precision"),
        [(name, tp, fp, percent(tp / (tp + fp) if tp + fp else None)) for name, tp, fp in rows],
    )


def verdict(row):
    """A status with its number of counterexamples, or of projects that gain."""
    found = row["found"]
    size = len({*found["affected"], *found["precision"]} if isinstance(found, dict) else found)
    return f"{row['status']} ({size})" if size else row["status"]


def summary(gone, cases, frozen, fresh):
    """The withdrawn tests in total, by project and by what their proofs lean on."""
    projects, routes, leans = {}, {}, Counter()
    for cid, _, sid, label, tier, route, _ in gone:
        projects.setdefault(frozen["cases"][cid]["repository"], Counter())[label] += 1
        routes.setdefault(tier, Counter())[route] += 1
        kinds = {kind for kind, _ in cases[cid]["records"][sid.strip("`")]["assumptions"]}
        leans.update(kinds or {"none"})
    count, changed = Counter(label for _, _, _, label, *_ in gone), {row[0] for row in gone}
    examples = {cid for cid in changed if frozen["cases"][cid]["population"] in AUTHORED}
    return {
        "headline": [
            f"Withdrawn tests: {len(gone)} in {len(changed)} changes of {len(projects)} projects. "
            "Draft labels: " + ", ".join(f"{count[label]} {label}" for label in LABELS) + ".",
            f"Meridian panel: {sum(row[0] in fresh for row in gone)}. "
            f"Authored examples: {sum(row[0] in examples for row in gone)}.",
        ],
        "projects": grid(
            ("Project", "All", *(label.capitalize() for label in LABELS)), spread(projects)
        ),
        "routes": grid(
            ("Tier", *ROUTES),
            [
                (tier, *(routes.get(tier, {}).get(route, 0) for route in ROUTES))
                for tier in ("closed", "dependency", "isolated")
            ],
        ),
        "leans": grid(("Assumption", "Withdrawn tests"), sorted(leans.items())),
    }


def fill(page, found):
    """Replace the text between `<!-- table NAME -->` and `<!-- end NAME -->`."""
    out, name = [], None
    for row in page.splitlines():
        if name is None:
            out.append(row)
            if row.startswith("<!-- table ") and row.endswith(" -->"):
                name = row[11:-4]
                require(name in found, f"Unknown table {name}")
                out += ["", *found[name], ""]
        elif row == f"<!-- end {name} -->":
            out.append(row)
            name = None
    require(name is None, f"No end of table {name}")
    return "\n".join(out) + "\n"


def publish(found, write):
    """Compare the tables of all documents, or write them. Nothing is written on an error."""
    pages = {name: (DATA / name).read_text() for name in DOCUMENTS}
    done = {name: fill(page, found) for name, page in pages.items()}
    stale = [name for name in DOCUMENTS if done[name] != pages[name]]
    require(write or not stale, f"Stale tables in {', '.join(stale)}. Run with --write")
    for name in stale:
        (DATA / name).write_text(done[name])
    print("Filled" if write else "Checked", "the tables of", ", ".join(DOCUMENTS))


# The study


def audit(report, facts, frozen, steps, later):
    """Rebuild everything that the study saved. The first difference stops the recount."""
    names = frozen["cases"].keys()
    require(
        all(s["cases"].keys() == names for s in (report, facts, *steps.values())), "Cases differ"
    )
    require(later is None or later.keys() == names, "Cases differ from milestone 95")
    require(report["unavailable"] == sorted(frozen["unavailable"]), "Unavailable changes differ")
    changes, views = {}, {}
    for cid, original in frozen["cases"].items():
        case, row = report["cases"][cid], later[cid] if later else None
        kinds, older, held, gone = lineage(original, {n: s["cases"][cid] for n, s in steps.items()})
        direct = set(original["direct"])
        saved = [case[key] for key in ("direct", "held", "gone")]
        require(saved == [original["direct"], held, gone], f"{cid}: changed parent facts")
        try:
            reached = review(case, original, kinds, held, row)
        except ValueError as error:
            raise ValueError(f"{cid}: {error}") from None
        arms = arrange(case["rows"], kinds, direct, reached, row)
        require(case["orders"] == arms, f"{cid}: an arm does not follow from its rows")
        change = changes[cid] = dict(
            {key: original[key] for key in ("labels", "repository", "population")},
            **dict(case=case, arms=arms, older=older, held=held, gone=gone, direct=direct),
            reached=dict(sorted(reached.items())),
            tags={
                a: tags(a, order, kinds, reached) for a, order in arms.items() if order is not None
            },
        )
        require(facts["cases"][cid] == shared(change, row), f"{cid}: other facts than rows")
        for pool, cut, arm in product(POOLS, CUTS, change["tags"]):
            hidden = direct if pool == "unchanged" else set()
            views[cid, pool, cut, arm] = count(
                original["labels"], hidden, arms[arm], change["tags"][arm], cut
            )
    require(report["rules"] == used(changes), "The counts of the routes differ")
    present = [arm for arm in ARMS if later is not None or arm not in WITH_REACH]
    return dict(
        selected=sum(len(case["rows"]) for case in report["cases"].values()),
        aggregates=totals(report, frozen, changes, views, present),
        moves=moves(report, changes, views, present),
        gate=gates(report, changes, present),
    )


def totals(report, frozen, changes, views, present):
    apart = [cid for cid, change in changes.items() if change["population"] in AUTHORED]
    groups = {
        "history": list(changes),
        "previous_panel": [cid for cid in changes if cid in frozen["fresh"]],
        "real history": [cid for cid in changes if cid not in apart],
        "authored": apart,
    }
    labels, seen = {cid: change["labels"] for cid, change in changes.items()}, 0
    require(report["totals"].keys() == report["accounting"].keys() == groups.keys(), "Populations")
    for name, ids in groups.items():
        edited = sum(len(changes[cid]["direct"]) for cid in ids)
        require(report["totals"][name].keys() == set(POOLS), "Pools differ")
        for pool, cut in product(POOLS, CUTS):
            saved = report["totals"][name][pool]
            require(saved.keys() == set(CUTS) and saved[cut].keys() == set(present), "Arms differ")
            for arm in present:
                found = aggregate([views[cid, pool, cut, arm] for cid in ids], edited)
                require(same(saved[cut][arm], found), f"Count drift: {name} {pool} {cut} {arm}")
                seen += 1
        table = inventory(report["cases"], labels, ids)
        require(report["accounting"][name] == table, f"{name}: the outcomes do not add up")
    return seen


def moves(report, changes, views, present):
    seen, every, restored = 0, {}, {}
    for cid, change in changes.items():
        arms, rows = change["arms"], change["case"]["rows"]
        back = {
            s: [r["rank"], r["category"], r["refused"]] for s, r in rows.items() if "refused" in r
        }
        if back:
            restored[cid] = back
        for arm in present:
            if arms[arm] == arms["parent"]:
                continue
            pairs = {
                (pool, cut): [views[cid, pool, cut, name][-1] for name in ("parent", arm)]
                for pool, cut in product(POOLS, CUTS[:-1])
            }
            found = movement(arms["parent"], arms[arm], rows, change["reached"], pairs)
            every.setdefault(cid, {})[arm] = found
            seen += sum(len(found[key]) for key in ("withdrawn", "added", "moved"))
    require(report["moves"] == every, "The moved ids differ")
    require(report["restored"] == restored, "The restored ids differ")
    first = {
        cid: {pool: {a: views[cid, pool, "all", a][3] for a in present} for pool in POOLS}
        for cid in changes
    }
    require(report["first"] == first, "The first affected ranks differ")
    return seen


def gates(report, changes, present):
    require(report["gate"].keys() == set(ARMS[1:]), "Arms without a gate")
    for arm in ARMS[1:]:
        if arm in present:
            judge(arm, changes, report["gate"][arm])
        else:
            require(report["gate"][arm] is None, "A gate for an unavailable arm")
    return (len(present) - 1) * len((*CHECKED, *ELSEWHERE))


def sealed(seal, report):
    """The receipt repeats a part of the report and says nothing else."""
    amounts = ("selected", "tp", "fp", "fn", "tn", "uncertain_selected", "unclassified_selected")
    shown = dict(
        {key: report[key] for key in ("version", "parents", "unavailable")},
        sha256=seal["sha256"],
        facts=seal["facts"],
        cases=len(report["cases"]),
        withdrawn={
            cid: sorted(arms["cuts"]["withdrawn"])
            for cid, arms in report["moves"].items()
            if "cuts" in arms
        },
        accounting={name: table["outcomes"] for name, table in report["accounting"].items()},
        rules=report["rules"],
        gate={
            arm: {name: row["status"] for name, row in rows.items()}
            for arm, rows in report["gate"].items()
        },
        totals={
            name: {
                pool: {
                    arm: {key: row[key] for key in (*amounts, "precision", "recall", "f1")}
                    for arm, row in cuts["all"].items()
                }
                for pool, cuts in pools.items()
            }
            for name, pools in report["totals"].items()
        },
    )
    wrong = sorted(k for k in shown.keys() | seal.keys() if shown.get(k) != seal.get(k))
    require(not wrong, f"The receipt differs from the report in {', '.join(wrong)}")


def parents():
    """Follow the hashes from the pinned receipt down to the labels."""
    pin = json.loads(checked(ROOT / "datasets/fixture-runner-v1", "receipt.json", RUNNER_PIN))
    steps, sha = {}, pin["sha256"]
    for name in ("fixture-runner-v1", "logging-delivery-v1", "constructor-flow-v1"):
        steps[name] = json.loads(checked(REPORTS, name + ".json", sha))
        sha = steps[name]["parent"]
    sha = steps["constructor-flow-v1"]["meridian"]
    frozen = json.loads(checked(REPORTS / "meridian-v1", "report.json", sha))
    pins = json.loads(checked(LIFECYCLE, "pins.json", LIFECYCLE_PIN))
    first = json.loads(checked(LIFECYCLE, "first-result.json", pins["first"]))["development"]
    fresh = json.loads(checked(LIFECYCLE, "fresh-first.json", pins["fresh"]))["cases"]
    for cid, level in frozen["cases"].items():
        while level.get("reference"):
            level = level["reference"]
        if "lifecycle" not in level:  # The report names these decisions for later changes only.
            level["lifecycle"] = (first.get(cid) or fresh[cid])["lifecycle"]
    return frozen, dict(reversed(steps.items())), pin["sha256"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="a complete draft without a receipt")
    mode.add_argument("--write", action="store_true", help="fill the tables of the documents")
    args = parser.parse_args()
    frozen, steps, runner = parents()
    if args.draft:
        report = json.loads((REPORTS / "path-closure-draft.json").read_bytes())
        facts = dict(cases={cid: case["facts"] for cid, case in report["cases"].items()})
    else:
        seal = json.loads((DATA / "receipt.json").read_bytes())
        report = json.loads(checked(REPORTS, "path-closure.json", seal["sha256"]))
        facts = json.loads(checked(REPORTS, "operation_facts.json", seal["facts"]))
        sealed(seal, report)
    require(report["parents"]["runner"] == runner, "Detached parent")
    reach, later = report["parents"]["reach"], None
    if reach is not None:
        later = json.loads(checked(REPORTS, "operation-reach.json", reach))["cases"]
    print("Recounted", json.dumps(audit(report, facts, frozen, steps, later)))
    if not args.draft:
        publish(tables(report, frozen), args.write)


if __name__ == "__main__":
    main()
