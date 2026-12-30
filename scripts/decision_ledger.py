"""Explain every recorded decision of the offline order, one row for each test and change.

python -m scripts.decision_ledger build [--verify | --receipt] [--workers N]
python -m scripts.decision_ledger query CASE TEST_ID [--budget K]
python -m scripts.decision_ledger summary
python -m scripts.decision_ledger errors

Each command takes --facts PATH. Only errors reads the draft labels.
"""

import argparse
import ast
import difflib
import gc
import hashlib
import json
import sys
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import suppress
from functools import cache, cached_property, lru_cache
from heapq import heappop, heappush
from itertools import groupby
from multiprocessing import get_context
from pathlib import Path
from textwrap import dedent

from codeimpact.discovery import is_test_file, mixed_case_methods, shadows_unittest
from codeimpact.real_evaluate import require
from scripts import decision_routes
from scripts.decision_routes import (
    BASIS,
    CALLS,
    CAPS,
    DEFINITIONS,
    IMPORTS,
    OBLIGATIONS,
    RECORDED,
    SIDES,
    STAGES,
    STATES,
    STUDIES,
    VERSION,
    cut,
    physical,
)
from scripts.scope_study import ROOT, checked, serialize

DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/decision_ledger.json"
FACTS = ROOT / "reports/operation_facts.json"
CLOSURE = ROOT / "datasets/path-closure-v1/receipt.json"
REPORT = ROOT / "reports/path-closure.json"
ARMS = ("additions", "cuts", "combined", "ranking")
PARENT_PIN = "845a31d1ee48857e41d730eaeca2700225db922589bdb447eddfe9dc1ce225f4"

STREAMS = (
    *("historical", "lifecycle", "meridian", "horizon"),
    *("prism", "semantic", "atlas", "safescreen"),
)

TIERS = dict(reach=("confirmed", "conditional"), avoid=("closed", "dependency", "isolated"))


# Parents


@cache
def parents():
    """The four pinned reports."""
    from scripts import evaluate_fixture_runner as runner
    from scripts import evaluate_meridian, verify_meridian

    pin = json.loads(checked(runner.DATA, "receipt.json", PARENT_PIN))
    logging, constructor, digest = runner.baseline()
    report = json.loads(checked(runner.OUTPUT.parent, runner.OUTPUT.name, pin["sha256"]))
    require(report["parent"] == pin["parent"] == digest, "Detached parent")
    pins = json.loads(checked(evaluate_meridian.DATA, "pins.json", verify_meridian.PIN))
    meridian = json.loads(checked(evaluate_meridian.REPORTS, "report.json", pins["report"]))
    digests = dict(
        meridian=pins["report"],
        constructor=logging["parent"],
        logging=digest,
        runner=pin["sha256"],
    )
    later = dict(constructor=constructor, logging=logging, runner=report)
    require(
        all(r["cases"].keys() == meridian["cases"].keys() for r in later.values()), "Lost cases"
    )
    return meridian, later, digests


@cache
def early():
    """Lifecycle decisions of the changes whose parent record starts after that study."""
    from scripts import review_metrics

    return review_metrics.lifecycle(decision_routes.LIFECYCLE)


def view(case, later, *, cid, panel, title):
    """Everything the ledger may read from the parents. Judgments are never copied."""
    oldest, levels = decision_routes.oldest(cid, case), []
    while len(levels) < 5:
        levels.append(case)
        case = case.get("reference")
    meridian, prism, horizon, atlas, safe = levels
    orders = {study: meridian["orders"][study] for study in (*STUDIES, "lifecycle")}
    for stage, level, arm, name in (
        ("safe_runner", safe, "combined", "safe_runner"),
        ("atlas", atlas, "conditional", "atlas_conditional"),
        ("horizon", horizon, "combined", "horizon"),
        ("prism", prism, "combined", "prism"),
        ("meridian", meridian, "combined", "combined"),
    ):
        orders[stage] = level["orders"][arm]
        require(orders[stage] == meridian["orders"][name], "Detached order " + stage)
    decisions = {
        stage: level["decisions"]
        | {sid: dict(kind="veto", **veto) for sid, veto in level.get("vetoes", {}).items()}
        for stage, level in zip(RECORDED[1:], reversed(levels), strict=False)
    }
    decisions["lifecycle"] = case["lifecycle"] if case else early()[cid]
    current = dict(meridian["categories"]["combined"])
    declined = {}
    abstentions = {s: dict(v["unsupported"]) for s, v in (("prism", prism), ("meridian", meridian))}
    order = orders["meridian"]
    for stage, report in later.items():
        require(report["retained"] == order and not report["withdrawn"], "Detached " + stage)
        claims = report["claims"]
        order = orders[stage] = order + sorted(claims)
        decisions[stage] = {s: dict(action="add", kind=stage, **c) for s, c in claims.items()}
        current.update(dict.fromkeys(claims, stage))
        stops = report["methods"] if "methods" in report else report["unsupported"]
        declined[stage] = {k: v for k, v in stops.items() if isinstance(v, str) and v != "admitted"}
        abstentions[stage] = {
            sid: f"{why['side']}: {why['reason']}" if isinstance(why, dict) else why
            for named in stops.values()
            if isinstance(named, dict)
            for sid, why in named.items()
        }
    return dict(
        title=title,
        panel=panel,
        repository=meridian["repository"],
        population=meridian["population"],
        inputs_sha256=meridian["inputs_sha256"],
        direct=meridian["direct"],
        orders=orders,
        categories=[meridian["categories"]["shipped"], current],
        changes=safe["changes"],
        edges=safe["edges"],
        witnesses=safe["witnesses"],
        prior={
            sid: sorted({ref for ref, other in safe["prior_exclusions"] if other == sid})
            for _, sid in safe["prior_exclusions"]
        },
        policies={
            path: dict(allowed=p["allowed"], reason=p["reason"])
            for path, p in safe["policies"].items()
        },
        decisions=decisions,
        oldest=oldest,
        abstentions=abstentions,
        declined={stage: stops for stage, stops in declined.items() if stops},
        limits={
            stage: level["limit"]
            for stage, level in (("prism", prism), ("meridian", meridian))
            if level["limit"]
        },
    )


# Source


class Text:
    """Definitions and dependency sites of one file, read from the module down."""

    def __init__(self, text):
        self.lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        if self.lines[-1] == "":
            self.lines.pop()
        self.spans = {"<module>": self.extent(1, max(1, len(self.lines)), 0)}
        self.every = defaultdict(list, {"<module>": [self.spans["<module>"]]})
        self.nodes = {}
        self.tree = ast.Module(body=[], type_ignores=[])
        with suppress(SyntaxError, ValueError, RecursionError), warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            self.tree = ast.parse(text)
        self.collect(self.tree.body, "")

    def extent(self, first, last, start=None):
        """Whole lines, by default without the blanks around them."""
        if not self.lines:
            return [1, 0, 1, 0]
        head, tail = self.lines[first - 1], self.lines[last - 1]
        if start is None:
            start, tail = len(head) - len(head.lstrip()), tail.rstrip()
        return [first, start, last, len(tail.encode())]

    def collect(self, body, prefix):
        for node in body:
            if isinstance(node, DEFINITIONS):
                name = prefix + node.name
                first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
                while node.decorator_list and not self.lines[first - 1].lstrip().startswith("@"):
                    first -= 1
                self.nodes[name] = node
                self.spans[name] = [first, *place(node)[1:]]
                self.every[name].append(self.spans[name])
                self.collect(node.body, name + ".")

    @cached_property
    def sites(self):
        table = defaultdict(list)
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.Call, *IMPORTS)):
                table[node.lineno, node.end_lineno].append(node)
        return table


@lru_cache(maxsize=128)
def read(text):
    return Text(text)


class Revision:
    """Exact positions in one snapshot. The text is only parsed."""

    def __init__(self, files):
        self.files = files

    def text(self, path):
        return read(self.files[path])

    def span(self, symbol):
        path, _, name = symbol.partition("::")
        return self.text(path).spans.get(name) if path in self.files else None

    def tests(self):
        plain = shadows_unittest(self.files)
        found = []
        for path in filter(is_test_file, self.files):
            text = self.text(path)
            mixed = () if plain else mixed_case_methods(text.tree)
            found += [
                f"{path}::{name}"
                for name, node in text.nodes.items()
                if not isinstance(node, ast.ClassDef)
                and (node.name.startswith("test_") or node in mixed)
            ]
        return sorted(found)

    def locate(self, source, kind, target, line, end):
        """The syntax behind one recorded dependency line, inside its own caller."""
        path, _, name = source.partition("::")
        text = self.text(path)
        found = [
            node
            for node in text.sites[line, end]
            if isinstance(node, IMPORTS) == (kind == "import")
            and any(within(place(node), span) for span in text.every[name])
        ]
        if kind == "module" or not found:
            whole = text.spans[name]
            require([whole[0], whole[2]] == [line, end], "No syntax at the recorded lines")
            return [whole]
        parts = target.partition("::")[2].split(".")
        wanted = {parts[-1], *(parts[-2:-1] if parts[-1].startswith("__") else ())}
        named = [n for n in found if kind != "import" and called(n) in wanted]
        spans = [place(n) for n in named or found]
        if not named:
            spans = [s for s in spans if not any(o != s and within(s, o) for o in spans)]
        return sorted(spans)


def within(inner, outer):
    return outer[:2] <= inner[:2] and inner[2:] <= outer[2:]


def place(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def called(node):
    return getattr(node.func, "attr", getattr(node.func, "id", None))


# Records


def graph(view, revisions):
    """Changed symbols, tests and dependencies with exact ranges in each revision."""
    rows = sorted(view["edges"].values(), key=lambda e: e[:3])
    names = sorted(
        {
            *revisions["head"].tests(),
            *(c["symbol"] for c in view["changes"]),
            *(symbol for e in rows for symbol in (e[0], e[2])),
        }
    )
    number = {name: n for n, name in enumerate(names)}
    edges = []
    for source, kind, target, *both in rows:
        spans = []
        for side, sites in zip(SIDES, both, strict=True):
            lines = sorted({(line, end) for line, end, _, _ in sites})
            found = [revisions[side].locate(source, kind, target, *at) for at in lines]
            spans.append(sorted(span for group in found for span in group))
        edges.append([number[source], kind, number[target], *spans])
    symbols = [[name, *(revisions[side].span(name) for side in SIDES)] for name in names]
    return symbols, edges


def search(edges, out, start, goal, back, calls):
    """Simple routes, shortest first and then by hop number, with the cap that ended the search."""
    found, steps, blocked = [], 0, False
    heap = [(back[start], (), False)]
    while heap:
        _, hops, moved = heappop(heap)
        here = edges[hops[-1]][2] if hops else start
        steps += 1
        if steps > CAPS["steps"]:
            return found, "steps"
        if here == goal:
            if calls or moved:
                if len(found) == CAPS["routes"]:
                    return found, "routes"
                found.append(list(hops))
            continue
        seen = {start, *(edges[n][2] for n in hops)}
        for n in out[here]:
            _, kind, target, *_ = edges[n]
            if target in seen or target not in back or (calls and kind not in CALLS):
                continue
            length = len(hops) + 1 + back[target]
            if length > CAPS["hops"]:
                blocked = True
            else:
                heappush(heap, (length, (*hops, n), moved or kind not in CALLS))
    return found, "hops" if blocked else None


def routes(view, symbols, edges, tests):
    """Every recorded way from a test to a changed symbol, separately in each revision."""
    number = {s[0]: n for n, s in enumerate(symbols)}
    starts = {number[t]: t for t in tests}
    result = defaultdict(list)
    for column, (side, when) in enumerate(SIDES.items(), 3):
        out, into = defaultdict(list), defaultdict(set)
        for n, edge in enumerate(edges):
            if edge[column]:
                out[edge[0]].append(n)
                into[edge[2]].add((edge[0], edge[1] in CALLS))
        for goal in sorted(number[c["symbol"]] for c in view["changes"] if c[when]):
            for calls in (True, False):
                back, queue = {goal: 0}, [goal]
                for node in queue:
                    for source, call in sorted(into[node]):
                        if source not in back and (call or not calls):
                            back[source] = back[node] + 1
                            queue.append(source)
                for start in back.keys() & starts.keys():
                    if start == goal:
                        found, cap = ([[]] if calls else []), None
                    else:
                        found, cap = search(edges, out, start, goal, back, calls)
                    if found or cap:
                        same = symbols[goal][0].split("::")[0] == starts[start].split("::")[0]
                        result[starts[start]].append(
                            {
                                "revision": side,
                                "symbol": goal,
                                "obligation": "paths" if calls else "startup",
                                "class": "edit"
                                if start == goal
                                else "resolved"
                                if calls
                                else ("test" if same else "production") + " module",
                                "cap": cap,
                                "routes": found,
                            }
                        )
    return result


def steps(sid, claim, revision):
    """One shape for the recorded steps of every study: phase, place, range and detail."""
    if "steps" not in claim:
        listed = [("test", sid, claim["test_site"], "")]
        listed += [("import", i["path"], i["site"], "") for i in claim["imports"]]
        listed += [
            ("invocation", sid, claim["call"], ""),
            ("constructor", claim["target"], claim["constructor"], ""),
            ("operation", claim["target"], claim["operation"], ""),
        ]
        return [list(s) for s in listed]
    out = []
    for step in claim["steps"]:
        site = step["site"]
        if "role" in step:
            rest = {k: v for k, v in step.items() if k not in ("path", "role", "site")}
            detail = ", ".join(f"{k}={json.dumps(v, sort_keys=True)}" for k, v in rest.items())
            where = sid if step["role"] == "test" else step["path"]
            out.append([step["role"], where, site, detail])
            continue
        if isinstance(site[0], str):
            site = revision.text(site[0]).extent(*site[1:])
        out.append([step.get("phase", step.get("kind")), step["symbol"], site, step["detail"]])
    return out


def stated(row):
    """Assumptions of one decision, or its one contract. Some studies repeat them per revision."""
    out = []
    for part in (row, *(row[k] for k in (*SIDES, *SIDES.values()) if k in row)):
        given = part.get("assumptions") or part.get("contract") or []
        out += [given] if isinstance(given, str) else given
    return list(dict.fromkeys(out))


def events(view, sid, revisions):
    """The saved decisions about one test, oldest first."""
    out = []
    for stage in RECORDED:
        row = view["decisions"].get(stage, {}).get(sid)
        if row is None:
            continue
        event = dict(
            stage=stage,
            action=row["action"],
            kind=row["kind"],
            reason=row.get("reason"),
            assumptions=stated(row),
        )
        for side, when in SIDES.items():
            claim = row.get(side, row.get(when))
            if claim:
                event["target"] = claim["target"]
                listed = steps(sid, claim, revisions[side])
                # The lifecycle study saved no separate range. Its last step is the operation.
                operation = claim.get("operation") or claim.get("expression") or listed[-1][2]
                event[side] = dict(operation=operation, steps=listed)
        out.append(event)
    return out


def subject(reason, kind="grammar"):
    """Configuration, runner, owner, import or limit when the recorded reason names one of them."""
    text = reason.lower()
    if "runner configuration" in text:
        return "configuration"
    if any(w in text for w in ("runner binding", "runner extension", "runner inventory")):
        return "runner"
    if "conftest" in text:
        return "runner"
    if any(w in text for w in ("ownership", "source roots", "competing")):
        return "owner"
    if "import" in text or "package depth" in text:
        return "import"
    if any(w in text for w in ("exceeded", "exceeds", "bounded search", "limit")):
        return "limit"
    return kind


def abstained(view, sid, member):
    """Recorded stops about one test as (stage, state, subject, reason), oldest first."""
    out = []
    if not member[-1] and any(member):
        left = len(member) - next(n for n, m in enumerate(reversed(member)) if m)
        if left < len(STUDIES):
            out.append((STAGES[left], "unavailable", "record", "Withdrawn without a saved record"))
    for stage in RECORDED:
        reason = view["limits"].get(stage) or view["abstentions"].get(stage, {}).get(sid)
        if reason:
            kind = subject(reason)
            state = "exhausted" if kind == "limit" else "unsupported"
            state = "unavailable" if "inventory" in reason else state
            out.append((stage, state, kind, reason))
    return out


def judge(view, captured, sid, row, selected):
    """Type every obligation of a test and name the earliest one that is still open."""
    groups = row["routes"]
    policy = view["policies"].get(sid.partition("::")[0])
    typed = {}
    if policy:
        state = "reached" if policy["allowed"] else "unsupported"
        typed["settings"] = [state, "safe_runner", policy["reason"]]
    elif captured and None not in [captured[side]["settings"] for side in SIDES]:
        typed["settings"] = ["unknown", None, None]
    else:
        typed["settings"] = ["unavailable", None, None]
    typed_above = ("configuration", "prior exclusion")
    held = [
        (
            v["stage"],
            "exhausted" if v["type"] == "limit" else "unsupported",
            v["type"],
            v["reason"],
        )
        for v in row["vetoes"]
        if v["kind"] not in typed_above and v["type"] not in typed_above
    ]
    stops = [tuple(s[k] for k in ("stage", "state", "type", "reason")) for s in row["stops"]]
    for stage, state, kind, reason in [*held, *stops]:
        if kind == "runner":
            typed["plugins"] = [state, stage, reason]
        elif kind in ("owner", "import"):
            typed["modules"] = [state, stage, reason]
    last = (stops or [h for h in held if h[2] != "runner"] or [(None, "unknown", None, None)])[-1]
    still = [last[1], last[0], last[3]]
    present = {g["obligation"] for g in groups} or {"paths"}
    typed.update((name, still) for name in present)
    proof = next((e for e in reversed(row["events"]) if "target" in e), None)
    settled = None
    if proof and selected and proof["action"] in ("add", "upgrade"):
        settled = "reached"
        typed["paths"] = [settled, proof["stage"], None]
    elif proof and not selected and proof["action"] in ("remove", "exclude"):
        settled = "bypass proved"
        typed.update((name, [settled, proof["stage"], None]) for name in present)
    for group in groups:
        group["state"] = still[0]
        if settled == "bypass proved" or (
            settled
            and group["obligation"] == "paths"
            and proof["target"] == view["names"][group["symbol"]]
        ):
            group["state"] = settled
    row["obligations"] = {name: typed[name] for name in OBLIGATIONS if name in typed}
    row["unmet"] = None
    row["state"] = settled
    if not settled:
        done = ("reached", "bypass proved")
        row["unmet"] = next(k for k, v in row["obligations"].items() if v[0] not in done)
        row["state"] = row["obligations"][row["unmet"]][0]


def prior_veto(studies):
    return dict(
        stage="safe_runner",
        kind="prior exclusion",
        type="prior exclusion",
        reason="Withdrawn on evidence after: " + ", ".join(studies),
    )


def ranks(view, sid):
    """Change points of the rank as (stage, whole head, unchanged tests)."""
    out, member = [], []
    last = (None, None)
    for stage in STAGES:
        at = view["ranks"][stage].get(sid, (None, None))
        member.append(at[0] is not None)
        if at != last:
            out.append([stage, *at])
        last = at
    return out, member


def outcome(member):
    if not any(member):
        return "omitted"
    if not member[-1]:
        return "withdrawn"
    if [there for there, _ in groupby(member)].count(True) > 1:
        return "restored"
    return "retained" if member[0] else "added"


def retention(row, own):
    """Why a selected test stays, by the strongest evidence that holds it."""
    if row["direct"]:
        return "edited test"
    if row["state"] == "reached":
        return "reach proof"
    if row["vetoes"]:
        return "veto: " + row["vetoes"][-1]["kind"]
    if row["witness"]["kind"] == "resolved":
        return "open call route"
    return f"open {'test' if own else 'production'} module route"


def explain(view, files, captured=None):
    """All rows of one case. The view holds no judgment, so none can reach a row."""
    revisions = {side: Revision(files[side]) for side in SIDES}
    symbols, edges = graph(view, revisions)
    direct = set(view["direct"])
    view = view | dict(names=[s[0] for s in symbols], ranks={})
    for stage in STAGES:
        order = view["orders"][stage]
        rest = {sid: n for n, sid in enumerate((s for s in order if s not in direct), 1)}
        view["ranks"][stage] = {sid: (n, rest.get(sid)) for n, sid in enumerate(order, 1)}
    tests = revisions["head"].tests()
    require(set().union(*view["orders"].values()) <= set(tests), "Selected test is not in head")
    groups = routes(view, symbols, edges, tests)
    hop = {(symbols[a][0], kind, symbols[b][0]): n for n, (a, kind, b, *_) in enumerate(edges)}
    rows = {}
    for sid in tests:
        history, member = ranks(view, sid)
        saved = view["witnesses"].get(sid)
        row = rows[sid] = dict(
            direct=sid in direct,
            decision=outcome(member),
            category=[c.get(sid) for c in view["categories"]],
            ranks=history,
            events=events(view, sid, revisions),
            witness=saved
            and dict(
                kind=saved["kind"],
                reason=saved["reason"],
                revision=saved["path_revision"],
                score=saved["score"],
                route=[hop[tuple(view["edges"][e][:3])] for e in saved["evidence_edges"]],
            ),
            stops=[
                dict(zip(("stage", "state", "type", "reason"), stop, strict=True))
                for stop in abstained(view, sid, member)
            ],
            routes=groups[sid],
        )
        row["vetoes"] = [
            dict(
                stage=e["stage"],
                kind=e["kind"],
                type=subject(e["reason"], e["kind"]),
                reason=e["reason"],
            )
            for e in row["events"]
            if e["action"] == "retain"
        ]
        if sid in view["prior"]:
            row["vetoes"].insert(0, prior_veto(view["prior"][sid]))
            row["vetoes"].sort(key=lambda v: RECORDED.index(v["stage"]))
        judge(view, captured, sid, row, member[-1])
        proved = [e for e in row["events"] if "target" in e]
        row["assumptions"] = []
        if row["state"] in ("reached", "bypass proved"):
            row["assumptions"] = proved[-1]["assumptions"]
        elif member[-1]:
            row["assumptions"] = [BASIS[row["witness"]["kind"]]]
        row["keep"] = None
        if member[-1]:
            path = saved["evidence_path"][-1] if saved else sid
            row["keep"] = retention(row, path.split("::")[0] == sid.split("::")[0])
    return dict(
        repository=view["repository"],
        population=view["population"],
        panel=view["panel"],
        inputs_sha256=view["inputs_sha256"],
        source={
            side: dict(
                files=len(files[side]),
                commit=captured and captured[side]["commit"],
                tree=captured and captured[side]["tree"],
                settings=captured and sorted(captured[side]["settings"]),
            )
            for side in SIDES
        },
        changes=[
            [view["names"].index(c["symbol"]), c["status"]]
            for c in sorted(view["changes"], key=lambda c: c["symbol"])
        ],
        symbols=symbols,
        edges=edges,
        limits=view["limits"],
        declined=view["declined"],
        tests=rows,
    )


# Authenticated input


def stream(name):
    """One part of the 561 captured changes, each checked by the study that captured it."""
    from scripts import (
        atlas_screen,
        horizon_inputs,
        horizon_screen,
        lifecycle_screen,
        meridian_screen,
        prism_screen,
        safescreen_study,
        semantic_inputs,
        semantic_screen,
    )

    screens = dict(
        semantic=semantic_screen,
        lifecycle=lifecycle_screen,
        safescreen=safescreen_study,
        atlas=atlas_screen,
        horizon=horizon_screen,
        prism=prism_screen,
        meridian=meridian_screen,
    )
    archive = horizon_inputs.archived()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if name in screens:
            yield from semantic_inputs.screened(screens[name])
            return
        for item, note, kwargs in semantic_inputs.historical():
            if extra := archive.get(item[0]):
                require(
                    all(extra["inputs"][s]["files"] == getattr(item[2], s).files for s in SIDES),
                    "Detached archive",
                )
                kwargs = dict(capture=extra)
            yield item, note, kwargs


def tree(capture, files):
    """Commit, tree, configuration text and blob names of a captured pair."""
    if not capture:
        return None
    out = {}
    for side in SIDES:
        receipt = capture["revisions"][side]["receipt"]
        listing = receipt["tree"]
        require(
            receipt["commit"]["tree"]["sha"] == listing["sha"] and not listing["truncated"],
            "Detached tree",
        )
        blobs = {e["path"]: e["sha"] for e in listing["tree"] if e["type"] == "blob"}
        settings = capture["review_data"][side]
        out[side] = dict(
            commit=receipt["commit"]["sha"],
            tree=listing["sha"],
            settings=settings,
            blobs={path: blobs.get(path) for path in files[side] | settings},
        )
    return out


def admit(item, note, kwargs):
    """Authenticate one change. Labels are compared here and go no further."""
    from scripts import atlas_inputs, prism_inputs

    meridian, later, _ = parents()
    cid, _, pair, _, _ = item
    if missing := prism_inputs.unavailable(item, note):
        require(missing == meridian["unavailable"].get(cid), "Changed unavailable input")
        return dict(
            state="unavailable",
            reason="Two captured files own one module name",
            population=missing["population"],
            owners=missing["competitors"],
            tests=Revision(pair.head.files).tests(),
        ), None
    case = meridian["cases"][cid]
    atlas_inputs.source_identity(item, case, False)
    rows = {stage: report["cases"][cid] for stage, report in later.items()}
    files = {side: dict(getattr(pair, side).files) for side in SIDES}
    seen = view(case, rows, cid=cid, panel=cid in meridian["fresh"], title=pair.label)
    return None, (seen, files, tree(kwargs.get("capture"), files))


def derive(inputs):
    """The record of one case, exactly as it is saved, once the second derivation agrees."""
    record = json.loads(serialize(explain(*inputs)))
    decision_routes.check(*inputs, record)
    return record


def collect(name):
    """Explain and check one stream."""
    parents(), early(), decision_routes.archive()
    gc.collect()
    gc.freeze()  # The parents stay. Scanning them again for every case would double the time.
    cases, missing, sources = {}, {}, {}
    for item, note, kwargs in stream(name):
        cid = item[0]
        gap, inputs = admit(item, note, kwargs)
        if gap:
            missing[cid] = gap
            continue
        try:
            cases[cid] = derive(inputs)
        except ValueError as error:
            raise ValueError(f"{cid}: {error}") from error
        seen, files, captured = inputs
        sources[cid] = dict(title=seen["title"], files=files, captured=captured)
    return cases, missing, sources


def seal():
    """Verify every analytical input behind the parents, and say what the streams must add up to."""
    from scripts import evaluate_meridian

    evaluate_meridian.sealed(evaluate_meridian.pins()["freeze"])
    meridian, later, digests = parents()
    totals = {
        group: {pool: found["all"]["after"]["selected"] for pool, found in pools.items()}
        for group, pools in later["runner"]["totals"].items()
        if group in ("history", "previous_panel")
    }
    return sorted(meridian["cases"]), sorted(meridian["unavailable"]), digests, totals


# Second input


def proofs(path, cases, known=None):
    """What the operation study proved or left open, by case and test. None without the file."""
    if not path.is_file():
        return None
    raw = path.read_bytes()
    given = json.loads(raw)
    known = known or cases
    require(given.get("version") == 1 and given["cases"].keys() <= known.keys(), "Unknown facts")
    result = {}
    for cid in sorted(given["cases"].keys() & cases.keys()):
        entry = given["cases"][cid]
        require(
            entry.keys() <= {*TIERS, "open", "protected", "mechanism"}, "Unknown fact in " + cid
        )
        reach, avoid, still, tags = (
            entry.get(k, {}) for k in ("reach", "avoid", "open", "mechanism")
        )
        protected = set(entry.get("protected", ()))
        named = reach.keys() | avoid.keys() | still.keys() | tags.keys() | protected
        require(named <= cases[cid]["tests"].keys(), "Facts about an unknown test in " + cid)
        require(not avoid.keys() & (reach.keys() | still.keys()), "Contradictory facts in " + cid)
        for kind, tiers in TIERS.items():
            require(set(entry.get(kind, {}).values()) <= set(tiers), f"Unknown {kind} in {cid}")
        rows = result[cid] = {}
        for sid in sorted(named):
            row = rows[sid] = dict(
                reach=reach.get(sid),
                avoid=avoid.get(sid),
                open=None,
                mechanism=tags.get(sid),
                protected=sid in protected,
            )
            if sid in still:
                name, reason = still[sid]
                require(
                    name in (*OBLIGATIONS, "callbacks", "loaders", "reach"), "Unknown obligation"
                )
                row["open"] = [name, unfinished(reason), reason]
    return dict(sha256=hashlib.sha256(raw).hexdigest(), cases=result)


def successors(cid, case):
    """Orders that milestone 96 built for one change. None without its sealed report."""
    if not (CLOSURE.is_file() and REPORT.is_file()):
        return None
    raw = REPORT.read_bytes()
    pin = json.loads(CLOSURE.read_bytes())["sha256"]
    require(hashlib.sha256(raw).hexdigest() == pin, "Path closure differs from its receipt")
    orders = json.loads(raw)["cases"][cid]["orders"]
    places = decision_routes.expand(case["tests"])[STAGES[-1]]
    require(orders["parent"] == sorted(places, key=lambda s: places[s][0]), "Another parent order")
    return {arm: orders[arm] for arm in ARMS}


def unfinished(reason):
    """Typed state of an open obligation in the facts."""
    if reason == "finished":  # The trace ends without the change. Avoidance was not examined.
        return "unknown"
    if reason.startswith(("source does not parse", "the test file is ")):
        return "unavailable"
    return "exhausted" if reason.endswith("limit") else "unsupported"


# Storage


def merge(parts, whole):
    """One ledger from the streams. Every frozen case appears exactly once."""
    ids, absent, digests, totals = whole
    cases, missing, sources = {}, {}, {}
    for part in parts:
        for target, piece in zip((cases, missing, sources), part, strict=True):
            require(not target.keys() & piece.keys(), "Duplicate case")
            target.update(piece)
    require([sorted(cases), sorted(missing)] == [ids, absent], "Case inventory differs")
    texts = {}
    for source in sources.values():
        for side, files in source["files"].items():
            names = {
                path: hashlib.sha256(text.encode()).hexdigest() for path, text in files.items()
            }
            texts.update(zip(names.values(), files.values(), strict=True))
            source["files"][side] = names
    ledger = dict(
        version=VERSION,
        stages=list(STAGES),
        states=STATES,
        obligations=OBLIGATIONS,
        caps=CAPS,
        parents=digests,
        cases=cases,
        unavailable=missing,
        sources=dict(texts=texts, cases=sources),
    )
    found = counts(ledger)["selected"]
    require(found == totals, "Selected tests differ from the parent report")
    return ledger


def construct(workers=2):
    """The whole ledger from captured sources and pinned parents. Nothing prepared is read."""
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        whole = pool.submit(seal)
        parts = list(pool.map(collect, STREAMS))
        return merge(parts, whole.result())


def digest(ledger):
    """Identity of the inherited part. The second input has its own digest."""
    rest = {k: v for k, v in ledger.items() if k != "facts"}
    return hashlib.sha256(serialize(rest)).hexdigest()


def prepared():
    """The saved ledger if it is the one in the tracked receipt, or the reason why it is not."""
    try:
        pin = json.loads((DATA / "receipt.json").read_bytes())
        ledger = json.loads(OUTPUT.read_bytes())
        require(digest(ledger) == pin["sha256"], "Saved ledger differs from its receipt")
    except OSError as error:
        return None, f"{Path(error.filename).name} is missing"
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return None, str(error)
    return ledger, None


def lookup(cid):
    """One checked record and its texts. Prepared rows are derived again before they count."""
    meridian, later, _ = parents()
    if cid in meridian["unavailable"]:
        gap = meridian["unavailable"][cid]["competitors"]["head"]
        raise SystemExit(f"{cid} is unavailable. Competing module owners: {json.dumps(gap)}")
    if cid not in meridian["cases"]:
        raise SystemExit("Unknown case " + inert(cid))
    case, population = meridian["cases"][cid], meridian["cases"][cid]["population"]
    ledger, why = prepared()
    if ledger:
        try:
            saved, texts = ledger["sources"]["cases"][cid], ledger["sources"]["texts"]
            files = {s: {p: texts[h] for p, h in saved["files"][s].items()} for s in SIDES}
            rows = {stage: report["cases"][cid] for stage, report in later.items()}
            fresh = cid in meridian["fresh"]
            seen = view(case, rows, cid=cid, panel=fresh, title=saved["title"])
            decision_routes.check(seen, files, saved["captured"], ledger["cases"][cid])
            return ledger["cases"][cid], shown(files, saved["captured"])
        except (ValueError, KeyError) as error:
            why = f"{type(error).__name__} {error}"
    print(f"Rebuilding {cid} from the captures. {why}.", file=sys.stderr)
    for name in sorted(STREAMS, key=lambda name: not population.startswith(name)):
        for item, note, kwargs in stream(name):
            if item[0] == cid:
                _, inputs = admit(item, note, kwargs)
                return derive(inputs), shown(*inputs[1:])
    raise ValueError("Lost capture of " + cid)


def shown(files, captured):
    """Everything a record can point into, with the captured configuration."""
    return {s: files[s] | (captured[s]["settings"] if captured else {}) for s in SIDES}


# Query


WHY = {
    "edited test": "The change edits this test.",
    "reach proof": "An accepted record reaches the change in both revisions.",
    "open call route": "No accepted record shows that both revisions miss the change on this "
    "call path.",
    "open test module route": "Its own module depends on the change, and no accepted record "
    "excludes an effect during import, collection or setup.",
    "open production module route": "A module that it imports changed, and no accepted record "
    "excludes an effect during import or inside a call.",
}


def inert(text):
    """Upstream text on one line. Control and direction characters show as escapes."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in text)


def quoted(lines, rows=3, width=100, mark="|"):
    """A short excerpt. Only quoted source lines carry the mark."""
    out = [f"{mark} {inert(s[:width])}{' [cut]' if len(s) > width else ''}" for s in lines[:rows]]
    return out + [f"({len(lines) - rows} more lines)"] * (len(lines) > rows)


def excerpt(files, side, name, span):
    source = files[side][name.partition("::")[0]]
    line = physical(source)[span[0] - 1].decode()
    text = line[: len(line) - len(line.lstrip())] + cut(source, span)
    return ["      " + line for line in quoted(dedent(text).split("\n"))]


def where(span):
    return "{}:{}-{}:{}".format(*span)


def both(files, name, spans, notes=("", ""), code=True):
    """One place in both revisions. Equal text is shown once."""
    parts = []
    for side, span, note in zip(SIDES, spans, notes, strict=True):
        text = excerpt(files, side, name, span) if span and code else []
        parts.append((f"{side} {where(span)}{note}" if span else f"{side} none", text))
    if parts[0][1] == parts[1][1]:
        return [f"    {parts[0][0]}, {parts[1][0]}", *parts[0][1]]
    return [line for at, text in parts for line in ("    " + at, *text)]


def hops(case, files, route):
    """Every hop of a route with its first evidence in both revisions."""
    out = []
    for number in route:
        source, kind, target, *sites = case["edges"][number]
        name, goal = case["symbols"][source][0], case["symbols"][target][0]
        more = [f" and {len(s) - 1} more" if len(s) > 1 else "" for s in sites]
        spans = [s[0] if s else None for s in sites]
        out += [f"  {kind}: {name} -> {goal}"]
        out += both(files, name, spans, more, kind != "module")
    return out


def proof(event, files):
    """The steps of an accepted record, paired where both revisions take the same ones."""
    base, head = (event[side]["steps"] for side in SIDES)
    keys = [[tuple(step[:2]) for step in steps] for steps in (base, head)]
    pairs, out = [], []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
        if tag == "equal":
            pairs += zip(base[a:b], head[c:d], strict=True)
        else:
            pairs += [(s, None) for s in base[a:b]] + [(None, s) for s in head[c:d]]
    for pair in pairs:
        phase, name, _, detail = pair[0] or pair[1]
        out += [f"  {phase}: {name}", *both(files, name, [s and s[2] for s in pair])]
        out += ["      " + line for line in quoted([detail], mark="=")] * bool(detail)
    return out


def alternatives(row):
    """Other routes, nearest first: those without a shared hop, then one for each further end."""
    found = defaultdict(list)
    for group in row["routes"]:
        for route in group["routes"]:
            found[group["obligation"] == "startup", len(route), tuple(route)].append(group)
    inherited = tuple(row["witness"]["route"]) if row["witness"] else ()
    used, ends, apart, ending = set(inherited), set(), [], []
    ranked = sorted(found.items(), key=lambda item: item[0])
    for (_, _, route), groups in ranked:
        end = groups[0]["symbol"], groups[0]["class"]
        if route == inherited:
            ends.add(end)
        elif route and not used & set(route):
            used.update(route)
            ends.add(end)
            apart.append((route, groups))
    for (_, size, _), groups in ranked:
        end = groups[0]["symbol"], groups[0]["class"]
        if size and end not in ends:
            ends.add(end)
            ending.append((size, groups))
    return apart, ending, len(found)


def difference(case, files, number):
    """What changed inside one symbol, with line numbers of both revisions."""
    name, *spans = case["symbols"][number]
    status = dict(case["changes"]).get(number, "unchanged")
    out = [f"  {status}: {name}"]
    texts = []
    for side, span in zip(SIDES, spans, strict=True):
        out.append(f"    {side} {where(span) if span else 'does not exist'}")
        texts.append(cut(files[side][name.partition("::")[0]], span).split("\n") if span else [])
    if None in spans:
        return out
    matcher = difflib.SequenceMatcher(None, *texts, autojunk=False)
    blocks = [code for code in matcher.get_opcodes() if code[0] != "equal"]
    for _, a, b, c, d in blocks[:4]:
        for side, span, text, first, last, mark in (
            ("base", spans[0], texts[0], a, b, "-|"),
            ("head", spans[1], texts[1], c, d, "+|"),
        ):
            if last > first:
                out.append(f"    {side} lines {span[0] + first}-{span[0] + last - 1}")
                out += ["      " + line for line in quoted(text[first:last], 6, mark=mark)]
    return out + [f"    ({len(blocks) - 4} more changed places)"] * (len(blocks) > 4)


def kind_of(groups):
    sides = " and ".join(dict.fromkeys(g["revision"] for g in groups))
    states = ", ".join(dict.fromkeys(g["state"] for g in groups))
    return f"{groups[0]['class']}, {sides}, {states}"


def reasons(row):
    """The decisive fact and the reason for the final state, in words."""
    if row["state"] in ("reached", "bypass proved"):
        proof = next(e for e in reversed(row["events"]) if "target" in e)
        fact = f"{row['state']} at {proof['stage']}: {proof['target']}"
        fact += f". {proof['reason']}" if proof["reason"] else ""
    else:
        state, stage, reason = row["obligations"][row["unmet"]]
        fact = f"{row['unmet']} is {state}" + (f" at {stage}" if stage else "")
        fact += f": {reason}" if reason else f". {STATES[state]}"
    if row["keep"]:
        kept = row["vetoes"][-1]["reason"] if row["keep"].startswith("veto") else ""
        return fact, "Why it stays", WHY.get(row["keep"], "An earlier study kept it: " + kept)
    if row["decision"] == "omitted":
        return fact, "Why it is out", "No study selected it."
    cuts = [e for e in row["events"] if e["action"] in ("remove", "exclude", "decline")]
    if cuts:
        return fact, "Why it is out", f"Withdrawn at {cuts[-1]['stage']}: {cuts[-1]['reason']}"
    return fact, "Why it is out", f"Withdrawn at {row['ranks'][-1][0]}. No record was saved."


def ranking(case, sid, budget):
    """Rank before and after in both pools, and whether it is inside the budget."""
    row, orders = case["tests"][sid], decision_routes.expand(case["tests"])
    out = [f"{'Rank':<17}{'shipped':<13}now"]
    for column, pool in enumerate(("whole head", "unchanged tests")):
        cells, inside = [], []
        for stage in (STAGES[0], STAGES[-1]):
            total = sum(at[column] is not None for at in orders[stage].values())
            at = orders[stage].get(sid, (None, None))[column]
            cells.append(f"{at or '-'} of {total}")
            inside.append("inside" if at and budget and at <= budget else "outside")
        note = f"budget {budget}: {inside[0]} -> {inside[1]}" if budget else ""
        out.append(f"{pool:<17}{cells[0]:<13}{cells[1]:<13}{note}".rstrip())
    if row["direct"]:
        out.append("An edited test has no rank among unchanged tests.")
    points = [f"{stage} {at or 'out'}" for stage, at, _ in row["ranks"]]
    return [*out, "History          " + (", ".join(points) or "never selected")]


def verdict(row):
    """Why the row ends as it does, with the state of each obligation."""
    fact, title, text = reasons(row)
    out = [f"Decisive fact: {fact}", f"{title}: {text}"]
    if row["stops"] and row["unmet"]:
        last = row["stops"][-1]
        out.append(f"Last recorded stop: {last['stage']}, {last['state']}. {last['reason']}")
    if row["assumptions"]:
        out.append("Assumes: " + ", ".join(row["assumptions"]))
    out += ["", "Obligations"]
    for name in (name for name in OBLIGATIONS if name in row["obligations"]):
        state, stage, reason = row["obligations"][name]
        note = "  <- earliest unmet" if name == row["unmet"] else ""
        out.append(f"  {name:<9}{state:<14}{stage or '-':<12}{reason or ''}".rstrip() + note)
    return out


def operations(facts, sid):
    """What the second input says about this test."""
    if facts is None:
        return ["  No facts file."]
    found = facts.get(sid)
    if not found:
        return ["  Nothing about this test."]
    out = [f"  {kind} proved, {found[kind]}" for kind in TIERS if found[kind]]
    if found["open"]:
        out.append("  open {}, {}: {}".format(*found["open"]))
    if tags := found["mechanism"]:
        out.append("  mechanism " + (tags if isinstance(tags, str) else ", ".join(tags)))
    return out + ["  protected, never withdrawn"] * found["protected"]


def standing(case, sid, arms, budget):
    """Rank of the test in every new order, in both pools."""
    if arms is None:
        return ["  No sealed report of milestone 96."]
    out = []
    for arm, order in arms.items():
        cells = []
        for pool in (order, [s for s in order if not case["tests"][s]["direct"]]):
            at = pool.index(sid) + 1 if sid in pool else None
            inside = f", {'inside' if at and at <= budget else 'outside'}" if budget else ""
            cells.append(f"{at or '-'} of {len(pool)}{inside}")
        out.append(f"  {arm:<15}{cells[0]:<22}{cells[1]}")
    return [f"  {'':<15}{'whole head':<22}unchanged tests", *out]


def paths(case, files, row):
    """Inherited path, accepted records and alternatives, with the symbols where they end."""
    out, goals = [], []
    numbers = {s[0]: n for n, s in enumerate(case["symbols"])}
    if saved := row["witness"]:
        head = f"{saved['kind']}, {saved['revision']} revisions, score {saved['score']}"
        found = hops(case, files, saved["route"]) or ["  The change edits the test itself."]
        out += ["", f"Inherited path ({head})", *found]
        goals += [case["edges"][n][2] for n in saved["route"][-1:]]
    for event in row["events"]:
        head = f"{event['stage']} {event['action']}, {event['kind']}"
        out += ["", f"Record of {head}" + (f": {event['reason']}" if event["reason"] else "")]
        if "target" in event:
            goals.append(numbers[event["target"]])
            out += proof(event, files)
    apart, ends, total = alternatives(row)
    for number, (route, groups) in enumerate(apart, 1):
        out += ["", f"Alternative {number} ({kind_of(groups)})", *hops(case, files, route)]
        goals.append(groups[0]["symbol"])
    if not apart:
        out += ["", "No alternative route without a shared hop."]
    if ends:
        out += ["", "Other changed symbols, reached over a hop shown above"]
        for size, groups in ends:
            name = case["symbols"][groups[0]["symbol"]][0]
            out.append(f"  {name} ({kind_of(groups)}, {size} hops)")
    capped = sorted({g["cap"] for g in row["routes"]} - {None})
    note = f", stopped at the cap for {', '.join(capped)}" if capped else ""
    return [*out, "", f"Recorded routes: {total}{note}"], goals


def describe(cid, case, files, sid, budget=None, facts=None, arms=None):
    """The answer of the query command, one entry per line."""
    row = case["tests"][sid]
    kinds = " -> ".join(kind or "none" for kind in row["category"])
    traced, goals = paths(case, files, row)
    out = [
        f"Case      {cid} ({case['repository']}, {case['population']}{', panel' * case['panel']})",
        f"Test      {sid}",
        f"Decision  {row['decision']}, evidence {kinds}",
        *("", *ranking(case, sid, budget)),
        *("", *verdict(row)),
        *("", "Operation facts", *operations(facts, sid)),
        *("", "Rank in the new orders", *standing(case, sid, arms, budget)),
        *traced,
    ]
    if row["stops"]:
        out += ["", "Rejected proposals and missing records"]
        out += [f"  {s['stage']}, {s['state']}: {s['reason']}" for s in row["stops"]]
    out += ["", "Changed code"]
    if row["direct"]:
        goals.insert(0, next(n for n, s in enumerate(case["symbols"]) if s[0] == sid))
    unique = list(dict.fromkeys(goals))
    for number in unique[:4]:
        out += difference(case, files, number)
    out += [f"  ({len(unique) - 4} more symbols)"] * (len(unique) > 4)
    return [inert(line) for line in out]


# Counts


BUCKETS = ("1", "2-3", "4-5", "6-10", "11 or later", "not ranked")


def bucket(rank):
    limits = (1, 3, 5, 10, float("inf"))
    return BUCKETS[-1 if rank is None else next(n for n, k in enumerate(limits) if rank <= k)]


def ending(sid, row, case):
    """Where the path of a selected test ends."""
    saved = row["witness"]
    if row["direct"] or not saved:
        return "edited test" if row["direct"] else "accepted record"
    if saved["kind"] == "resolved":
        return "resolved call"
    goal = case["symbols"][case["edges"][saved["route"][-1]][2]][0]
    return f"{'test' if goal.partition('::')[0] == sid.partition('::')[0] else 'production'} module"


def traits(ledger):
    """One label-free description of every test and change."""
    known = (ledger.get("facts") or {}).get("cases", {})
    for cid, case in ledger["cases"].items():
        for sid, row in case["tests"].items():
            points = {stage: rest for stage, _, rest in row["ranks"]}
            fact = known.get(cid, {}).get(sid) or {}
            proof = [f"{kind} {fact[kind]}" for kind in TIERS if fact.get(kind)]
            selected = row["keep"] is not None
            yield dict(
                case=cid,
                test=sid,
                panel=case["panel"],
                direct=row["direct"],
                selected=selected,
                project=case["repository"],
                decision=row["decision"],
                mechanism=row["category"][1] or row["category"][0] or "none",
                keep=row["keep"] or "not selected",
                ending=ending(sid, row, case) if selected else "not selected",
                protected="yes"
                if any(v["kind"] == "configuration" for v in row["vetoes"])
                else "no",
                unmet=f"{row['unmet']} {row['state']}" if row["unmet"] else row["state"],
                original=bucket(points.get(STAGES[0])),
                now=bucket(row["ranks"][-1][2] if selected else None),
                proof=proof[0] if proof else "open " + fact["open"][0] if fact.get("open") else "-",
            )


SPLITS = dict(
    decision="Decision",
    mechanism="Mechanism",
    keep="Reason for retention",
    ending="End of the inherited path",
    protected="Configuration veto recorded",
    unmet="Earliest unmet obligation",
    original="Original rank among unchanged tests",
    now="Current rank among unchanged tests",
    proof="Operation facts",
    project="Project",
)


def counts(ledger):
    """The label-free totals that the receipt pins."""
    rows = list(traits(ledger))
    selected = {}
    for group in ("history", "previous_panel"):
        inside = [r for r in rows if r["selected"] and (group == "history" or r["panel"])]
        selected[group] = dict(
            unchanged=sum(not r["direct"] for r in inside), whole_head=len(inside)
        )
    records, stops, witnesses, groups = Counter(), Counter(), Counter(), []
    for case in ledger["cases"].values():
        for row in case["tests"].values():
            records.update(f"{e['stage']} {e['action']}" for e in row["events"])
            stops.update(f"{s['stage']} {s['state']}" for s in row["stops"])
            witnesses.update([row["witness"]["kind"]] if row["witness"] else ())
            groups += row["routes"]
    return dict(
        cases=len(ledger["cases"]),
        unavailable={cid: len(gap["tests"]) for cid, gap in ledger["unavailable"].items()},
        tests=len(rows),
        selected=selected,
        decisions=Counter(r["decision"] for r in rows),
        records=records,
        stops=stops,
        witnesses=witnesses,
        routes=dict(
            groups=len(groups),
            routes=sum(len(g["routes"]) for g in groups),
            capped=Counter(g["cap"] for g in groups if g["cap"]),
        ),
    )


def table(title, columns):
    """Counts by one trait. Ranks keep their order, everything else starts with the largest."""
    total = sum(columns.values(), Counter())
    names = sorted(total, key=lambda n: (BUCKETS.index(n) if n in BUCKETS else 0, -total[n], n))
    wide = max(map(len, [title, *names])) + 2
    out = [title.ljust(wide) + "".join(name.rjust(11) for name in columns)]
    for name in names:
        cells = (str(column[name]).rjust(11) for column in columns.values())
        out.append(inert(name).ljust(wide) + "".join(cells))
    return [*out, ""]


def summary(ledger):
    """Label-free counts by decision, mechanism, reason, rank and project."""
    total = counts(ledger)
    out = [f"{k}: {json.dumps(v, sort_keys=True)}" for k, v in total.items()] + [""]
    rows = list(traits(ledger))
    pools = {
        "tests": rows,
        "selected": [r for r in rows if r["selected"]],
        "unchanged": [r for r in rows if r["selected"] and not r["direct"]],
        "panel": [r for r in rows if r["selected"] and not r["direct"] and r["panel"]],
    }
    for trait, title in SPLITS.items():
        columns = {name: Counter(r[trait] for r in pool) for name, pool in pools.items()}
        out += table(title, columns)
    return out


# Labels are read below this line only


OUTCOMES = {
    ("affected", True): "found",
    ("unaffected", True): "extra",
    ("uncertain", True): "uncertain",
    ("affected", False): "missed",
}


def errors(ledger, labels, reference):
    """Draft judgments joined to the finished rows, split by traits that the rows already have."""
    rows = [r for r in traits(ledger) if not r["direct"]]
    out = []
    for group, pool in (("previous_panel", [r for r in rows if r["panel"]]), ("history", rows)):
        joined = defaultdict(list)
        for r in pool:
            joined[OUTCOMES.get((labels[r["case"]].get(r["test"]), r["selected"]))].append(r)
        saved = reference[group]["unchanged"]["all"]["after"]
        for name, key in dict(
            found="tp", extra="fp", uncertain="uncertain_selected", missed="fn"
        ).items():
            require(len(joined[name]) == saved[key], f"{name} differs from the parent in {group}")
        size = sum(case["panel"] or group == "history" for case in ledger["cases"].values())
        out += [f"{group}: unchanged tests of {size} changes", ""]
        for trait, title in SPLITS.items():
            columns = {name: Counter(r[trait] for r in joined[name]) for name in OUTCOMES.values()}
            out += table(title, columns)
    return out


# Commands


def build(args):
    """Derive the ledger from the captures, then compare it with the receipt and the saved file."""
    ledger = construct(args.workers)
    facts = ledger["facts"] = proofs(args.facts, ledger["cases"])
    noted = facts and dict(
        sha256=facts["sha256"], tests=Counter(r["proof"] for r in traits(ledger))
    )
    pin = dict(
        version=VERSION,
        sha256=digest(ledger),
        parents=ledger["parents"],
        counts=counts(ledger),
        facts=noted,
    )
    pin, receipt = json.loads(serialize(pin)), DATA / "receipt.json"
    if args.receipt:
        with receipt.open("x") as file:
            file.write(json.dumps(pin, indent=2, sort_keys=True) + "\n")
    known = json.loads(receipt.read_bytes())
    # The facts are ignored by Git and may be missing or newer here. The inherited part is fixed.
    note = "as in" if known.pop("facts") == pin.pop("facts") else "not the ones in"
    require(known == pin, "Ledger differs from its receipt")
    if args.verify:
        saved, why = prepared()
        require(saved is not None, why or "")
        require(saved["facts"] == facts, "Saved ledger shows other facts")
    else:
        partial = OUTPUT.with_suffix(".partial")
        partial.write_bytes(serialize(ledger))
        partial.replace(OUTPUT)
    print(json.dumps(pin["counts"], indent=2, sort_keys=True))
    print(f"ledger {pin['sha256']}")
    print(f"facts  {facts['sha256'] if facts else 'none'}, {note} the receipt")


def query(args):
    case, files = lookup(args.case)
    if args.test not in case["tests"]:
        raise SystemExit(f"Unknown test {inert(args.test)} in {args.case}")
    facts = proofs(args.facts, {args.case: case}, parents()[0]["cases"])
    known = facts and facts["cases"].get(args.case, {})
    arms = successors(args.case, case)
    print("\n".join(describe(args.case, case, files, args.test, args.budget, known, arms)))


def overview(args):
    ledger, why = prepared()
    if ledger is None:
        print(f"Rebuilding the ledger. {why}.", file=sys.stderr)
        ledger = construct()
    ledger["facts"] = proofs(args.facts, ledger["cases"])
    if args.command == "summary":
        print("\n".join(summary(ledger)))
        return
    meridian, later, _ = parents()
    labels = {cid: case["labels"] for cid, case in meridian["cases"].items()}
    print("\n".join(errors(ledger, labels, later["runner"]["totals"])))
    for cid, gap in meridian["unavailable"].items():
        print(f"{cid} is unavailable. Its {len(gap['labels'])} labels are in no total.")


def positive(text):
    if (number := int(text)) < 1:
        raise ValueError
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True, dest="command")
    for name, run in dict(build=build, query=query, summary=overview, errors=overview).items():
        command = commands.add_parser(name)
        command.set_defaults(run=run)
        command.add_argument("--facts", type=Path, default=FACTS)
        if name == "build":
            command.add_argument("--workers", type=int, choices=(1, 2), default=2)
            mode = command.add_mutually_exclusive_group()
            mode.add_argument("--verify", action="store_true", help="write nothing")
            mode.add_argument("--receipt", action="store_true", help="seal the first result")
        if name == "query":
            command.add_argument("case")
            command.add_argument("test")
            command.add_argument("--budget", type=positive)
    args = parser.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main()
