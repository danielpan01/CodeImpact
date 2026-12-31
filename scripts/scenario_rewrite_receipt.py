"""The receipt of the rewrite study, and the tables of REWRITES.md that come from it.

    python -m scripts.scenario_rewrite_receipt            compare receipt, document and code
    python -m scripts.scenario_rewrite_receipt --write    renew both from the full report

The report keeps each finding with both programs and stays in the ignored folder `reports`. This
module only counts what the report says. It asks for no proof.
"""

import argparse
import hashlib
import json
from collections import Counter

from scripts import scenario_run
from scripts import scenario_transform as study
from scripts.scenario_receipt import DATA, fill, grid, listing, need, number

RECEIPT, DOCUMENT = DATA / "rewrites.json", DATA / "REWRITES.md"

# What a rewrite changes and what it has to leave alone.
FAMILIES = {
    "rename_functions": (
        "functions, methods, tests",
        "names that a text, a library or a hook reads",
    ),
    "rename_classes": ("classes", "names that a text, base or decorator reads"),
    "rename_variables": ("variables, parameters, attributes", "keywords of an open signature"),
    "rename_modules": ("module files", "names that also occur in other texts"),
    "rename_packages": ("package folders", "the same"),
    "rename_locals": ("local names of each function", "names that an inner scope sees"),
    "respell_imports": ("relative and absolute imports", "packages with a second, shorter name"),
    "split_imports": ("one statement per imported name", ""),
    "alias_imports": ("imported names get a private alias", "names that another file reads"),
    "qualify_imports": ("`from m import n` to `m.n`", "names bound twice, modules in a circle"),
    "swap_module_alias": (
        "`import a.b as c` to `from a import b as c`",
        "names that `a` binds itself",
    ),
    "inert_reexport": ("an extra import that nobody reads", "code that lists names"),
    "change_root": ("packages move to `src` or out of it", "code that reads paths"),
    "insert_helpers": ("an unused function, class, constant", "code that lists names"),
    "insert_statements": ("an unused local in each function", "code that lists names"),
    "reorder_definitions": (
        "neighboring functions change places",
        "decorators, evaluated defaults",
    ),
    "equivalent_literals": ("`3` to `(+3)`, `'a'` to `f'a'`", "patterns, annotations, `is`"),
    "pass_by_keyword": ("positional arguments get names", "calls without one known signature"),
    "pass_by_position": ("leading keywords lose their names", "the same"),
    "outline_test": ("the body of the test moves to a helper", "tests that read their own frame"),
    "normal_layout": ("one normal layout, no comments", ""),
    "wrap_bodies": ("`try: ... finally: pass` per function", ""),
    "swap_branches": ("`if not c:` with exchanged branches", ""),
    "add_comments": ("a comment before each statement", ""),
    "break_lines": ("each argument on its own line", ""),
    "shift_columns": ("a non-ASCII text before each statement", "first statements and imports"),
}
MUTATIONS = {
    "hidden_call": "the test also calls a second test that reaches the change",
    "added_autouse": "a new automatic fixture calls that test",
    "eager_default": "a default calls it while the module is collected",
    "nearer_fixture": "the module gets a fixture of the requested name that calls it",
    "read_changed_name": "the test reads a module name whose definition changed",
    "early_return": "the test returns before its first statement",
    "replaced_names": "every project name in the test is replaced before its use",
}
PROBES = {
    "final_call": "last statement of a test that cannot end earlier",
    "fixture_call": "first statement of a fixture that the test names",
    "blocked_call": "last statement inside `pytest.raises` or `assertRaises`",
}
# The document explains these differences. Any other one needs new text first.
CAUSES = {
    "rename_locals": "[local names](#proofs-that-stay-lost)",
    "wrap_bodies": "[`finally`](#proofs-that-stay-lost)",
}
ANSWERS = ("reached", "assumed", "avoided", "open", "survives", "refused")


def digests():
    """The programs as they are now."""
    scripts = study.ROOT / "scripts"
    return {
        "producer": listing(scripts.glob("operation_*.py")),
        "rewrites": listing([scripts / "scenario_transform.py"]),
        "reducer": listing([scripts / "scenario_reduce.py"]),
    }


def checkers():
    """The second implementation. The study does not ask it, so no count depends on it."""
    names = {"reach checker": "reach_check", "avoidance checker": "avoid_check"}
    return {name: listing(scenario_run.modules(module)) for name, module in names.items()}


def receipt(report, raw):
    """Everything that Git keeps of a full run."""
    whole = report["mode"], report["every"], report["each"], report["families"]
    need(whole == ("full", 1, False, list(study.FAMILIES)), "The report is not from a full run")
    need(report["code"] == study.digests() and not report["changed"], "The code has changed")
    for row in report["findings"]:
        known = row["grade"] == "lost proof" and row["step"] in CAUSES
        need(known, f"The document does not explain {row['step']} in {row['case']}")
    steps = report["steps"]

    def counts(names, results):
        return {n: {r: steps.get(n, {}).get(r, 0) for r in results} for n in names}

    lead = "premise: "
    return {
        "version": 1,
        "source": "reports/scenario_transform.json, written by scripts/scenario_transform.py",
        "report": hashlib.sha256(raw).hexdigest(),
        "evidence": report["evidence"],
        "seeds": {
            "choice": "none, every change in a fixed order and up to six tests of each",
            "PYTHONHASHSEED": report["seed"],
        },
        "digests": digests(),
        "not asked": checkers(),
        "changes": {
            "historical": report["cases"] - len(study.SEEDS),
            "authored": len(study.SEEDS),
            "in another order": report["reordered"],
        },
        "answers": steps["baseline"],
        "rewrites": counts(FAMILIES, ("same", "differs", "limit", "refused")),
        "differences": dict(
            sorted(Counter(f"{f['step']} {f['case']}" for f in report["findings"]).items())
        ),
        "mutations": counts(MUTATIONS, ("gone", "survives", "refused")),
        "premises": {
            name.removeprefix(lead): dict(found)
            for name, found in steps.items()
            if name.startswith(lead)
        },
        "probes": counts(PROBES, ANSWERS),
        "another order": counts(["another_order"], ("same", "differs"))["another_order"],
    }


def tables(kept):
    """The blocks of the document, from the receipt alone."""
    rewrites, probes, order = kept["rewrites"], kept["probes"], kept["another order"]
    total = Counter()
    for row in rewrites.values():
        total.update(row)
    judged = total["same"] + total["differs"] + total["limit"]
    gone = sum(row["gone"] for row in kept["mutations"].values())
    proofs = gone + sum(row["survives"] for row in kept["mutations"].values())
    broken = kept["premises"].values()
    certain = [probes[name] for name in ("final_call", "fixture_call")]
    asked = sum(sum(row.values()) - row["refused"] for row in certain)
    blocked = probes["blocked_call"]
    never = sum(blocked.values()) - blocked["refused"]
    changes = {}
    for key, tests in kept["differences"].items():
        step, case = key.split(" ")
        changes.setdefault(step, {})[case] = tests
    return {
        "headline": [
            f"* **Same meaning:** {number(total['same'])} of {number(judged)} answers stay equal. "
            f"{total['differs']} differ and {total['limit']} stopped at a limit.",
            "  Each difference is a proof that exists on one side only. No claim turned into its "
            "opposite.",
            f"* **Broken premise:** {number(gone)} of {number(proofs)} proofs on historical "
            f"changes and {sum(row.get('gone', 0) for row in broken)} of {len(broken)} on "
            "authored ones disappear.",
            f"* **Added call that surely runs:** {number(asked)} answers, "
            f"{sum(row['avoided'] + row['survives'] for row in certain)} of them *avoided*.",
            f"* **Added call that never runs:** {number(never)} answers, {blocked['survives']} of "
            "them *reached* without a named assumption.",
            f"* **After other changes:** {number(order['same'])} of {number(sum(order.values()))} "
            "answers are equal, records included.",
        ],
        "families": grid(
            ["Rewrite", "What changes", "What it leaves alone", "Equal", "Differ", "Refused"],
            *(
                [f"`{n}`", *FAMILIES[n], row["same"], row["differs"], row["refused"]]
                for n, row in rewrites.items()
            ),
        ),
        "differences": grid(
            ["Rewrite", "Tests", "Changes", "Cause"],
            *(
                [f"`{n}`", sum(rows.values()), ", ".join(f"`{c}`" for c in rows), CAUSES[n]]
                for n, rows in changes.items()
            ),
        ),
        "mutations": grid(
            ["Mutation", "What it does", "Proofs", "Gone", "Refused"],
            *(
                [f"`{n}`", MUTATIONS[n], row["gone"] + row["survives"], row["gone"], row["refused"]]
                for n, row in kept["mutations"].items()
            ),
        ),
        "premises": [f"* {name}" for name in kept["premises"]],
        "probes": grid(
            ["Probe", "Place of the call", "Reached", "Under an assumption", "Avoided", "Neither"],
            *(
                [f"`{n}`", PROBES[n], *(row[k] for k in ("reached", "assumed", "avoided", "open"))]
                for n, row in probes.items()
            ),
        ),
    }


def differences(kept, page, report=None):
    """What does not fit together. Without a full report only the other three are compared."""
    found = []
    if fill(page, tables(kept)) != page:
        found.append("REWRITES.md does not show the numbers of rewrites.json")
    present = digests()
    found += [f"the {n} changed since the run" for n in present if kept["digests"][n] != present[n]]
    if report is not None and kept | {"not asked": {}} != report | {"not asked": {}}:
        found.append("the report belongs to another run")
    return found


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--write", action="store_true", help="renew receipt and tables")
    options = parser.parse_args(arguments)
    fresh = None
    if study.REPORT.exists():
        raw = study.REPORT.read_bytes()
        fresh = json.loads(json.dumps(receipt(json.loads(raw), raw)))
    if options.write:
        need(fresh, f"{study.REPORT} is missing. Run make scenarios-full first")
        if RECEIPT.exists() and json.loads(RECEIPT.read_text()) != fresh:
            print("The receipt had another content and is replaced")
        RECEIPT.write_text(json.dumps(fresh, indent=1) + "\n")
        DOCUMENT.write_text(fill(DOCUMENT.read_text(), tables(fresh)))
    need(RECEIPT.exists(), "There is no receipt yet")
    found = differences(json.loads(RECEIPT.read_text()), DOCUMENT.read_text(), fresh)
    print("\n".join(found) or "Receipt and document agree" + (" with the report" if fresh else ""))
    return bool(found)


if __name__ == "__main__":
    raise SystemExit(main())
