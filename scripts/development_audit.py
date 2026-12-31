"""Secondary tables on the finished policy study. They explain its numbers and change no arm.

python -m scripts.development_audit [--write] [--table PATH --facts PATH]
python -m scripts.development_audit --projections [--write]

Every order is final before this script reads a label. The first command fills SENSITIVITY.md, the
second one table of ROUTES.md. Without --write a stale table fails. Facts without a receipt are only
printed. The other sensitivity tables of the study are in reports/policy_study.md.
"""

import argparse
import json
from collections import Counter, defaultdict
from importlib import import_module
from itertools import product
from pathlib import Path, PurePosixPath

from codeimpact.discovery import is_test_file
from scripts import decision_ledger
from scripts import policy_study as study
from scripts import review_metrics as m
from scripts.operation_bypass import outcome
from scripts.recount_path_closure import fill, grid, inert

ROOT = study.ROOT
DATA = ROOT / "datasets/path-closure-v1"
TABLE = study.REPORTS / "policy_study-table.json"
FACTS = study.REPORTS / "operation_facts.json"
GROUPS = ("panel", "history")
SCREENS = ("meridian", "prism", "horizon")
SETS = ("parent", "additions", "cuts", "combined")
ORDERED = (*SETS, "ranking", "combined-ranking")
SLOTS = decision_ledger.BUCKETS
MERGED = {"python-humanize/humanize (projection)": "python-humanize/humanize"}


def load(path, facts):
    """Finished orders with labels, the proofs behind them, and whether a receipt pins these."""
    absent = [file.name for file in (path, facts) if not file.is_file()]
    m.need(not absent, f"Run make policy-study first. Missing: {', '.join(absent)}")
    raw, table = facts.read_bytes(), m.load(path)
    report = json.loads(path.with_name(path.name.replace("-table", "")).read_bytes())
    orders = {cid: case["orders"] for cid, case in table["cases"].items()}
    m.need(report["facts"] == study.digest(raw), "The policy study used other facts")
    m.need(report["arms"]["sha256"] == study.seal(orders), "The policy study has other orders")
    ledger, why = decision_ledger.prepared()
    m.need(ledger, f"No decision ledger: {why}")
    cases = ledger["cases"]
    m.need(cases.keys() == table["cases"].keys(), "The decision ledger has other changes")
    proofs = study.read_facts(raw, {cid: {"tests": list(c["tests"])} for cid, c in cases.items()})
    sealed = json.loads(study.SEALED.read_bytes())["facts"] if study.SEALED.exists() else None
    return table, proofs, cases, sealed == report["facts"]


def trio(row):
    return f"{row['tp']} / {row['fp']} / {row['fn']}"


def signed(*values):
    return " / ".join(f"{v:+d}".replace("-", "−") if v else "0" for v in values)


def share(top, bottom):
    return f"{top}/{bottom}"


def file_of(name):
    return name.partition("::")[0]


# Distances and bounds


def distance(parts):
    """Whole tests to 80%. Tests to find are rounded up and permitted extras are rounded down."""
    rows = []
    for name, pool, arm in product(GROUPS, m.POOLS, ("parent", "combined")):
        now = m.totals(parts[name], arm, pool, "all")
        needed, allowed = -(-4 * (now["tp"] + now["fn"]) // 5), now["tp"] // 4
        rows.append(
            (name.capitalize(), pool.replace("_", " "), f"`{arm}`", m.percent(now["recall"]))
            + (needed, max(0, needed - now["tp"]), m.percent(now["precision"]), allowed)
            + (max(0, now["fp"] - allowed),)
        )
    names = ("Recall", "Must find", "Still missing", "Precision", "May keep", "Extras too many")
    return grid(("Changes", "Tests", "Arm", *names), rows, 3)


def capacity(parts):
    """Why an affected test is not among the first ten. The three causes add up to the misses."""
    rows = []
    for name, arm in product(GROUPS, ("parent", "combined", "combined-ranking")):
        room = m.headroom_totals(parts[name], arm, "unchanged", "10")
        causes = [room[key] for key in ("ordering", "membership", "unavoidable")]
        now = m.totals(parts[name], arm, "unchanged", "10")
        m.need(sum(causes) == now["fn"], f"{name} {arm}: the causes do not add up")
        rows.append((name.capitalize(), f"`{arm}`", now["tp"], now["fn"], *causes))
    names = ("Found", "Missed", "Better order", "New connection", "No room")
    return grid(("Changes", "Arm", *names), rows, 2)


# Label drafts


def drafted(name):
    """Both source reviews of one screen and their reconciliation, through its own checks."""
    screen = import_module(f"scripts.{name}_screen")
    files = ("annotations.json", "second.json", "adjudication.json")
    found = screen.verify_reviews(*(screen.read(screen.DATA, file) for file in files))
    titles = {"first": "first review, used", "second": "second review", "adjudicated": "reconciled"}
    return {title: found[key] for key, title in titles.items()}


def drafts(table):
    """The finished orders scored with each draft. No order is built again."""
    rows = []
    for name in SCREENS:
        found = drafted(name)
        used = found["first review, used"]
        cases = {cid: case for cid, case in table["cases"].items() if cid in used}
        same = all(case["labels"] == used[cid] for cid, case in cases.items())
        m.need(same, f"{name}: the study used other labels")
        for title, labels in found.items():
            part = {**table, "cases": {c: {**v, "labels": labels[c]} for c, v in cases.items()}}
            changed = sum(labels[c][s] != v for c in cases for s, v in used[c].items())
            now = [m.totals(part, arm, "unchanged", "all") for arm in SETS]
            cells = [
                f"{trio(row)} ({signed(*(row[k] - now[0][k] for k in ('tp', 'fp', 'fn')))})"
                for row in now[1:]
            ]
            rows.append((f"{name.capitalize()}, {len(cases)}", title, changed, trio(now[0])))
            rows[-1] += tuple(cells)
    return grid(("Panel, changes", "Labels", "Differ", *(f"`{arm}`" for arm in SETS)), rows, 2)


# Inherited evidence


def endpoint(case, row):
    """Index of the symbol at the end of the path that an earlier study recorded."""
    saved = row["witness"]
    return case["edges"][saved["route"][-1]][2] if saved and saved.get("route") else None


def constraints(table, ledger):
    """Why no class of import paths can be dropped as a whole. Unchanged tests of the panel."""
    found = Counter()
    for cid, case in ledger.items():
        labels, tests = table["cases"][cid]["labels"], case["tests"]
        picks = [s for s, row in tests.items() if row["keep"] and not row["direct"]]
        ends = {s: endpoint(case, tests[s]) for s in picks}
        good = {ends[s] for s in picks if labels.get(s) == "affected"} - {None}
        for sid in (s for s in picks if case["panel"] and labels.get(s) == "unaffected"):
            home = file_of(sid)
            inside = {i for i, (name, *_) in enumerate(case["symbols"]) if file_of(name) == home}
            own = tests[sid]["witness"]["kind"] != "resolved" and ends[sid] in inside
            sides = {
                group["revision"]
                for group in tests[sid]["routes"]
                if any(case["edges"][route[-1]][2] not in inside for route in group["routes"])
            }
            found.update(extras=1, shared=ends[sid] in good, own=own, both=own and len(sides) == 2)
    return grid(
        ("Extras of the parent on the panel", "Tests"),
        [
            ("end at the same symbol as an affected pick", share(found["shared"], found["extras"])),
            ("end at their own test module", share(found["own"], found["extras"])),
            (
                "of these, have another route into production code in both revisions",
                share(found["both"], found["own"]),
            ),
        ],
    )


def late(part):
    """Panel changes whose parent does not start with an affected test, and the arms there."""
    first = study.first_ranks(part, "unchanged")
    rows = [
        (cid, inert(part["cases"][cid]["family"]), *(ranks[arm] or "none" for arm in ORDERED))
        for cid, ranks in sorted(first.items(), key=lambda v: (v[1]["parent"] or 10**6, v[0]))
        if ranks["parent"] != 1
    ]
    return grid(("Change", "Project", *(f"`{arm}`" for arm in ORDERED)), rows, 2)


def order(parts):
    """Slot of the first affected test, and queues that start or stay without one."""
    rows = []
    for name, arm in product(GROUPS, study.POLICIES):
        ranks = study.first_ranks(parts[name], "unchanged").values()
        slots = Counter(decision_ledger.bucket(row[arm]) for row in ranks)
        rank = m.ranking(parts[name], arm, "unchanged")
        ends = [rank[key] for key in ("uncertain_first", "hitless_queues")]
        rows.append((name.capitalize(), f"`{arm}`", len(ranks), *(slots[k] for k in SLOTS)))
        rows[-1] += tuple(share(row["value"], row["eligible"]) for row in ends)
    names = ("With an affected test", *SLOTS[:-1], "none", "Uncertain first", "No affected pick")
    return grid(("Changes", "Arm", *names), rows, 2)


def tiers(case, fact, rule):
    """Evidence tier of each test in one arm. Only arms that add or rank use reach proofs."""
    kinds = {s: row["category"][1] for s, row in case["tests"].items() if row["category"][1]}
    source = {"kinds": kinds, "direct": [s for s, r in case["tests"].items() if r["direct"]]}
    return study.evidence(source, fact if rule.add or rule.rank else {**fact, "reach": {}}, rule)


def fallback(parts, proofs, ledger):
    """Picks that rest on nothing but an import path, out of all picks with the same label."""
    rows = []
    for name, (arm, rule) in product(GROUPS, study.POLICIES.items()):
        alone, every = Counter(), Counter()
        for cid, case in parts[name]["cases"].items():
            tier = tiers(ledger[cid], proofs[cid], rule)
            for sid in m.queue(case, arm, "unchanged"):
                label = case["labels"].get(sid, "unclassified")
                every[label] += 1
                alone[label] += tier.get(sid) == "conservative"
        rows.append((name.capitalize(), f"`{arm}`", *(share(alone[k], every[k]) for k in m.LABELS)))
    return grid(("Changes", "Arm", "Affected", "Extras", "Uncertain"), rows, 2)


# Harm


def cause(case, arm, pool, sid, weaker, stopped):
    """Why an affected test lost its slot. Admission means that a new test went ahead of it."""
    old, new = (m.queue(case, name, pool) for name in ("parent", arm))
    if sid not in new:
        return "removal", set()
    ahead = set(new[: new.index(sid)]) - set(old[: old.index(sid)])
    if weaker:
        return "evidence degradation", ahead
    if stopped:
        return "limit", ahead
    return "admission" if ahead - set(old) else "ordering", ahead


def places(table, arm):
    """The first affected test that leaves a budget, then the first change with fewer of them."""
    found = {}
    for pool, cut in study.POINTS:
        for cid, case in table["cases"].items():
            row = m.moves(case, "parent", arm, pool, cut)
            sid = next((s for s in m.queue(case, "parent", pool) if s in row["lost"]), None)
            if sid:
                found.setdefault("one affected test leaves", (pool, cut, cid, sid))
            if len(row["lost"]) > len(row["gained"]):
                found.setdefault("fewer affected tests", (pool, cut, cid, sid))
    return found


def harm(table, proofs, ledger):
    """The first harmful change of each policy, small budgets first, with both source ranges."""
    rows = []
    for arm in table["arms"][1:]:
        found = places(table, arm)
        rows += [] if found else [(f"`{arm}`", "never", *["—"] * 7)]
        for kind, (pool, cut, cid, sid) in found.items():
            case, seen = table["cases"][cid], ledger[cid]
            old, new = (
                study.TIERS.index(tiers(seen, proofs[cid], study.POLICIES[name])[sid])
                for name in ("parent", arm)
            )
            reason = proofs[cid]["open"].get(sid, ("", ""))[1]
            why, ahead = cause(case, arm, pool, sid, new > old, outcome(reason) == "exhausted")
            spans = next(symbol[1:] for symbol in seen["symbols"] if symbol[0] == sid)
            lines = " / ".join(f"{s[0]}–{s[2]}" if s else "absent" for s in spans)
            labels = Counter(case["labels"].get(s, "unclassified") for s in ahead)
            passed = ", ".join(f"{n} {label}" for label, n in sorted(labels.items())) or "—"
            ranks = [m.queue(case, name, pool) for name in ("parent", arm)]
            slots = " → ".join(str(q.index(sid) + 1) if sid in q else "out" for q in ranks)
            where = f"{pool.replace('_', ' ')}, K={cut}"
            rows.append((f"`{arm}`", kind, where, cid, f"`{inert(sid)}`", lines, slots, why))
            rows[-1] += (passed,)
    names = ("Pool and K", "Change", "Test", "Lines, base / head", "Slot", "Cause", "Passed by")
    return grid(("Arm", "First time that", *names), rows, 9)


# Projects


def families(part):
    """Range of the uncapped differences with one project left out, before and after the merge."""
    rows = []
    joined = {
        c: {**v, "family": MERGED.get(v["family"], v["family"])} for c, v in part["cases"].items()
    }
    for arm in SETS[1:]:
        for title, cases in (("as recorded", part["cases"]), ("merged", joined)):
            view = {**part, "cases": cases}
            left = m.leave_one_out(view, "parent", arm, "unchanged", "all")
            whole = m.gaps(m.add(m.vectors(view, "parent", arm, "unchanged", "all").values()))
            size = len({case["family"] for case in cases.values()})
            cells = [
                f"{m.points(whole[k])} ({m.points(left[k]['low'], left[k]['high'])})"
                for k in ("precision", "recall")
            ]
            names = MERGED.keys() if title == "as recorded" else MERGED.values()
            rest = {**view, "cases": {c: v for c, v in cases.items() if v["family"] not in names}}
            pair = [
                m.totals(rest, name, "unchanged", "all")["precision"] for name in ("parent", arm)
            ]
            rows.append((f"`{arm}`", title, size, *cells, " → ".join(map(m.percent, pair))))
    names = ("Projects", "Precision, points", "Recall, points", "Precision without it")
    return grid(("Arm", "Projection of humanize", *names), rows, 2)


def slots(parts):
    """First picks per project, only where an arm changes the counts."""
    whole, panel = parts["history"], {c["family"] for c in parts["panel"]["cases"].values()}
    arms, found, other = ORDERED[1:], defaultdict(dict), Counter()
    pairs = (("gained", "lost"), ("added", "dropped"), ("unknown_in", "unknown_out"))
    for arm in arms:
        moved = m.compare(whole, "parent", arm, "unchanged", "1")["families"]
        for name, row in moved.items():
            change = [len(row[a]) - len(row[b]) for a, b in pairs]
            if any(change):
                found[name][arm] = change
            else:
                other[arm] += 1
    rows = []
    for name in sorted(found, key=lambda v: (v not in panel, v)):
        cases = [case for case in whole["cases"].values() if case["family"] == name]
        now = Counter()
        for case in cases:
            now.update(m.counts(case, "parent", "unchanged", "1"))
        kind = "authored" if cases[0]["stratum"] in study.AUTHORED else "history"
        first = f"{now['tp']} / {now['fp']} / {now['uncertain'] + now['unclassified']}"
        rows.append((inert(name), "panel" if name in panel else kind, len(cases), first))
        rows[-1] += tuple(signed(*found[name].get(arm, (0,))) for arm in arms)
    if any(other.values()):
        rows.append(("Projects with another first pick and equal counts", "", "", ""))
        rows[-1] += tuple(other[arm] for arm in arms)
    names = ("Changes", "`parent`", *(f"`{arm}`" for arm in arms))
    return grid(("Project", "Group", *names), rows, 2)


# Projections


def companion(path):
    """Whether a file belongs to the tests and not to the product."""
    place = PurePosixPath(path)
    shared = place.name == "conftest.py" or {"test", "tests"} & {*place.parts[:-1]}
    return bool(shared) or is_test_file(path)


def projected(base, head):
    """The whole change, then only its production files and only its test files."""

    def mix(product_side, test_side):
        kept = {p: text for p, text in product_side.items() if not companion(p)}
        return kept | {p: text for p, text in test_side.items() if companion(p)}

    return {"full": head, "production only": mix(head, base), "tests only": mix(base, head)}


def projections():
    """Accepted avoidance proofs for the unneeded and uncertain panel picks on each projection."""
    from scripts import evaluate_meridian
    from scripts import evaluate_path_closure as closure

    frozen = evaluate_meridian.load()
    known = closure.lineage(frozen)[0]
    picks = {}
    for cid, row in known.items():
        labels, direct = row["frame"]["labels"], row["change"]["direct"]
        extra = [s for s in row["change"]["order"] if labels[s] in ("unaffected", "uncertain")]
        if row["frame"]["panel"] and (extra := [s for s in extra if s not in direct]):
            picks[cid] = extra
    snapshots = closure.snapshots(frozen, known, picks, False)[0]
    rows, total = [], Counter()
    for cid, tests in sorted(picks.items()):
        (base, head), _ = snapshots[cid]
        proved = {}
        for name, files in projected(base, head).items():
            if files != base:
                claims = closure.examine((base, files, tests), closure.operation_bypass.clear, None)
                proved[name] = {s for s, c in claims.items() if c["record"] and "refused" not in c}
                total[name] += len(proved[name])
                total[f"{name} asked"] += len(tests)
        same = "yes" if all(found == proved["full"] for found in proved.values()) else "no"
        cells = [
            share(len(proved[name]), len(tests)) if name in proved else "not edited"
            for name in ("full", "production only", "tests only")
        ]
        rows.append((cid, inert(known[cid]["frame"]["repository"]), *cells, same))
    cells = [
        share(total[k], total[f"{k} asked"]) for k in ("full", "production only", "tests only")
    ]
    rows.append(("**Total**", "", *cells, "yes" if all(r[-1] == "yes" for r in rows) else "no"))
    names = ("Whole change", "Production files only", "Test files only", "Same tests")
    return grid(("Change", "Project", *names), rows, 2)


# Documents


def tables(table, proofs, ledger):
    parts = study.populations(table)
    return {
        "distance": distance(parts),
        "capacity": capacity(parts),
        "drafts": drafts(table),
        "constraints": constraints(table, ledger),
        "late": late(parts["panel"]),
        "order": order(parts),
        "fallback": fallback(parts, proofs, ledger),
        "harm": harm(table, proofs, ledger),
        "families": families(parts["history"]),
        "slots": slots(parts),
    }


def publish(name, found, write):
    """Compare the tables of one document, or write them."""
    path = DATA / name
    page = path.read_text()
    absent = [key for key in found if f"<!-- table {key} -->" not in page]
    m.need(not absent, f"{name} has no place for {', '.join(absent)}")
    done = fill(page, found)
    m.need(write or done == page, f"Stale tables in {name}. Run with --write")
    if done != page:
        path.write_text(done)
    print("Filled" if write else "Checked", f"the tables of {name}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--table", type=Path, default=TABLE)
    parser.add_argument("--facts", type=Path, default=FACTS)
    parser.add_argument("--write", action="store_true", help="fill the tables")
    parser.add_argument("--projections", action="store_true", help="only the table of ROUTES.md")
    args = parser.parse_args(argv)
    if args.projections:
        publish("ROUTES.md", {"projections": projections()}, args.write)
        return
    table, proofs, ledger, sealed = load(args.table, args.facts)
    found = tables(table, proofs, ledger)
    if sealed:
        publish("SENSITIVITY.md", found, args.write)
        return
    print("\n".join(line for name, rows in found.items() for line in ("", f"## {name}", "", *rows)))
    m.need(not args.write, "No receipt pins these facts, so no document gets them")


if __name__ == "__main__":
    main()
