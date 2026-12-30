"""Derive every ledger record a second time from source text and parent data, then compare.

The ledger builder shares only the vocabulary at the top. A difference stops the build.
"""

import ast
import hashlib
import json
import re
import warnings
from collections import defaultdict
from functools import cache, lru_cache
from itertools import pairwise
from pathlib import Path

from codeimpact.discovery import is_test_file, mixed_case_methods, shadows_unittest
from codeimpact.real_evaluate import blob_hash, canonical_hash, require

VERSION = "decision-ledger-v1"
SIDES = dict(base="before", head="after")

# Every saved order, oldest first. Only the later ones come with decision records.
STUDIES = (
    *("shipped", "transfer", "async", "policy", "http", "scope", "package", "batch"),
    *("exported", "arguments", "receivers", "semantic"),
)
RECORDED = (
    *("lifecycle", "safe_runner", "atlas", "horizon", "prism", "meridian"),
    *("constructor", "logging", "runner"),
)
STAGES = STUDIES + RECORDED

STATES = dict(
    reached="An accepted record establishes the fact in both revisions.",
    **{"bypass proved": "An accepted record withdrew the test in both revisions."},
    unknown="Nothing recorded decides it.",
    unsupported="A parent looked at it and stopped at something outside its grammar.",
    exhausted="A recorded limit ended the examination.",
    unavailable="The needed input or record is missing.",
)

# In the order in which a test run meets them.
OBLIGATIONS = dict(
    settings="The runner configuration is captured and supported in both revisions.",
    plugins="No unverified runner extension or start command takes part.",
    modules="Every imported name has one verified owner.",
    startup="No changed statement that runs during import or collection reaches the test.",
    paths="Calls and fixtures reach, or provably miss, the changed operation.",
)

# What a recommendation rests on when no accepted proof supports it.
BASIS = dict(
    direct="edited-definition",
    resolved="static-call-resolution",
    conservative="import-dependency",
    mixed="mixed-revision-path",
)

# Per test, changed symbol, revision and kind of route. A cap is recorded where it applied.
CAPS = dict(routes=64, hops=24, steps=4000)

# The parents hold the lifecycle decisions of its later changes. The study sealed the other ones.
LIFECYCLE = Path(__file__).resolve().parents[1] / "datasets/lifecycle-flow-v1"
LIFECYCLE_PIN = "bb6c440730b3b3519c96521b7ddca6017d2b850527e39b08949736793a3329cd"

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFINITIONS = (*FUNCTIONS, ast.ClassDef)
IMPORTS = (ast.Import, ast.ImportFrom)
CALLS = ("call", "fixture")


# Source text


def parse(text, mode="exec"):
    """Syntax only. Old escape sequences in captured files are not our concern."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return ast.parse(text, mode=mode)


@lru_cache(maxsize=512)
def physical(text):
    """Lines as bytes. Form feeds and Unicode separators do not end a physical line."""
    return tuple(line.encode() for line in re.split("\r\n|\r|\n", text))


def cut(text, span):
    """The text of one range. Refuses a range that leaves the file or splits a character."""
    first, start, last, end = span
    lines = physical(text)
    require(
        all(type(n) is int and n >= 0 for n in span)
        and 1 <= first <= last <= len(lines)
        and start <= len(lines[first - 1])
        and end <= len(lines[last - 1])
        and (first, start) <= (last, end),
        "Range outside the file",
    )
    part = list(lines[first - 1 : last])
    part[-1] = part[-1][:end]
    part[0] = part[0][start:]
    return b"\n".join(part).decode()


def within(inner, outer):
    return tuple(outer[:2]) <= tuple(inner[:2]) and tuple(inner[2:]) <= tuple(outer[2:])


@cache
def complete(block, name):
    """One whole definition with this name, including its decorators, and nothing else."""
    try:
        body = parse("if 1:\n" + block if block[0] in " \t" else block).body
    except SyntaxError:
        return False
    if block[0] in " \t":
        body = body[0].body
    lines = block.split("\n")
    return (
        len(body) == 1
        and isinstance(body[0], DEFINITIONS)
        and body[0].name == name
        and body[0].end_lineno == len(lines) + (block[0] in " \t")
        and body[0].end_col_offset == len(lines[-1].encode())
    )


@cache
def expression(text, kind):
    try:
        if kind == "import":
            body = parse(text).body
            return len(body) == 1 and isinstance(body[0], IMPORTS)
        return isinstance(parse("(" + text + "\n)", "eval").body, ast.Call)
    except SyntaxError:
        return False


@lru_cache(maxsize=128)
def outline(text):
    """The tree and all definitions of each qualified name. The last one counts."""
    try:
        tree = parse(text)
    except (SyntaxError, ValueError, RecursionError):
        tree = ast.Module(body=[], type_ignores=[])
    above = {
        child: node
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, *DEFINITIONS))
        for child in node.body
        if isinstance(child, DEFINITIONS)
    }
    names = defaultdict(list)
    for node in sorted(above, key=lambda n: n.lineno):
        parts, up = [node.name], above[node]
        while up in above:
            parts.append(up.name)
            up = above[up]
        if up is tree:
            names[".".join(reversed(parts))].append(node)
    return tree, dict(names)


class Source:
    """One revision, read from the leaves up."""

    def __init__(self, files, settings=None):
        self.files = files
        self.every = files | (settings or {})

    def owners(self, path):
        return outline(self.files[path])

    def has(self, symbol):
        path, _, name = symbol.partition("::")
        return path in self.files and (name == "<module>" or name in self.owners(path)[1])

    def tests(self):
        expand = not shadows_unittest(self.files)
        found = set()
        for path in filter(is_test_file, self.files):
            tree, names = self.owners(path)
            mixed = mixed_case_methods(tree) if expand else ()
            found.update(
                f"{path}::{name}"
                for name, (*_, node) in names.items()
                if isinstance(node, FUNCTIONS) and (node.name.startswith("test_") or node in mixed)
            )
        return found

    def inside(self, symbol, span):
        """Whether whole lines of a range belong to a definition with that name."""
        path, _, name = symbol.partition("::")
        if name == "<module>":
            return True
        return any(
            min([node.lineno, *(d.lineno for d in node.decorator_list)]) <= span[0]
            and span[2] <= node.end_lineno
            for node in self.owners(path)[1].get(name, ())
        )

    def confirm(self, symbol, span):
        """A definition range has to stand on its own as that definition."""
        path, _, name = symbol.partition("::")
        text = self.files[path]
        lines = physical(text)
        if name == "<module>":
            count = max(1, len(lines) - (lines[-1] == b""))
            require(span == [1, 0, count, len(lines[count - 1])], "Wrong module range " + symbol)
            return
        lead = lines[span[0] - 1][: span[1]].decode()
        require(
            not lead.strip() and complete(lead + cut(text, span), name.rpartition(".")[2]),
            "Range is not the definition " + symbol,
        )
        outer = name.rpartition(".")[0]
        require(not outer or self.inside(f"{path}::{outer}", span), "Lost owner of " + symbol)


# Expected content


@cache
def archive(folder=LIFECYCLE):
    """Lifecycle decisions by change, straight from the two sealed results."""
    names = ("pins.json", "first-result.json", "fresh-first.json")
    content = [(folder / name).read_bytes() for name in names]
    known = [hashlib.sha256(data).hexdigest() for data in content]
    pins, first, fresh = (json.loads(data) for data in content)
    require(known[0] == LIFECYCLE_PIN, "Another lifecycle study")
    require(known[1:] == [pins["first"], pins["fresh"]], "Changed lifecycle result")
    rows = [*first["development"].items(), *fresh["cases"].items()]
    require(len(rows) == len(dict(rows)), "Repeated lifecycle change")
    return {cid: row["lifecycle"] for cid, row in rows}


def oldest(cid, case):
    """The lifecycle decisions of one change, from its parent record or from the sealed results."""
    while case.get("reference"):
        case = case["reference"]
    return case["lifecycle"] if "lifecycle" in case else archive()[cid]


def positions(order, direct):
    """Rank in the whole queue, and among tests that were not edited."""
    out, unchanged = {}, 0
    for whole, sid in enumerate(order, 1):
        unchanged += sid not in direct
        out[sid] = [whole, None if sid in direct else unchanged]
    return out


def expand(rows):
    """Rebuild every saved order from the change points of the rows."""
    orders = {stage: {} for stage in STAGES}
    for sid, row in rows.items():
        points = row["ranks"]
        at = [STAGES.index(p[0]) for p in points]
        require(at == sorted(set(at)), "Unordered rank history " + sid)
        require(
            all(a[1:] != b[1:] for a, b in pairwise([["", None, None], *points])),
            "Repeated rank " + sid,
        )
        now = None
        for n, stage in enumerate(STAGES):
            if n in at:
                now = points[at.index(n)][1:]
            if now and now[0] is not None:
                orders[stage][sid] = now
    return orders


def trails(out, start, goal, kinds, back):
    """The first routes by length and hop number, by iterative deepening. Returns the cap hit."""
    found, work, longest = [], 0, back[start]
    if longest > CAPS["hops"]:
        return [], "hops"
    while True:
        blocked = False
        stack = [(start, (), frozenset((start,)), False)]
        while stack:
            node, hops, seen, moved = stack.pop()
            work += 1
            require(work <= 50 * CAPS["steps"], "Route check exhausted")
            if node == goal:
                if len(hops) == longest and (moved or kinds == CALLS):
                    found.append(list(hops))
                    if len(found) > CAPS["routes"]:
                        return found[:-1], "routes"
                continue
            for number, kind, target in reversed(out[node]):
                if target in seen or target not in back or (kinds == CALLS and kind not in CALLS):
                    continue
                length = len(hops) + 1 + back[target]
                if length > longest:
                    blocked = True
                    continue
                stack.append((target, (*hops, number), seen | {target}, moved or kind not in CALLS))
        if not blocked or longest == CAPS["hops"]:
            return found, "hops" if blocked else None
        longest += 1


def distances(into, goal, calls):
    back, queue = {goal: 0}, [goal]
    for node in queue:
        for source, kind in into[node]:
            if source not in back and (not calls or kind in CALLS):
                back[source] = back[node] + 1
                queue.append(source)
    return back


def expected_routes(edges, live, tests):
    """(test, revision, goal, kind) to routes, for each changed symbol of each revision."""
    result = {}
    for side, column in (("base", 3), ("head", 4)):
        out, into = defaultdict(list), defaultdict(list)
        for number, edge in enumerate(edges):
            if edge[column]:
                out[edge[0]].append((number, edge[1], edge[2]))
                into[edge[2]].append((edge[0], edge[1]))
        for goal in live[side]:
            for kinds in (CALLS, None):
                back = distances(into, goal, kinds == CALLS)
                for test in tests & back.keys():
                    if test == goal:
                        if kinds:
                            result[test, side, goal, "paths"] = [[]], None
                        continue
                    routes, cap = trails(out, test, goal, kinds, back)
                    if routes or cap:
                        name = "paths" if kinds else "startup"
                        result[test, side, goal, name] = routes, cap
    return result


def about(text, fallback):
    """What a recorded reason is about. Nothing here depends on a project."""
    lowered = text.lower()
    for words, kind in (
        (("runner configuration",), "configuration"),
        (("runner binding", "runner extension", "runner inventory", "conftest"), "runner"),
        (("ownership", "source roots", "competing"), "owner"),
        (("import", "package depth"), "import"),
        (("exceeded", "exceeds", "bounded search", "limit"), "limit"),
    ):
        if any(w in lowered for w in words):
            return kind
    return fallback


# Comparison


def same(actual, expected, what):
    """Name the first missing, extra or changed record."""
    if actual == expected:
        return
    if isinstance(expected, dict) and isinstance(actual, dict):
        for word, keys in (
            ("Missing", expected.keys() - actual.keys()),
            ("Extra", actual.keys() - expected.keys()),
            ("Changed", {k for k in expected.keys() & actual.keys() if expected[k] != actual[k]}),
        ):
            require(not keys, f"{word} {what} {sorted(keys, key=str)[:1]}")
    if isinstance(expected, list) and isinstance(actual, list):
        kept = [x for x in actual if x in expected]
        require(len(actual) == len(kept), f"Extra {what}")
        require(all(x in actual for x in expected), f"Missing {what}")
        require(len(actual) == len(expected), f"Duplicate {what}")
    raise ValueError("Changed " + what)


def check_source(view, sources, captured, record):
    pair = {side: {"files": sources[side].files} for side in SIDES}
    require(
        canonical_hash(pair | {"label": view["title"]}) == view["inputs_sha256"]
        and record["inputs_sha256"] == view["inputs_sha256"],
        "Detached source",
    )
    for side, source in sources.items():
        saved = record["source"][side]
        known = captured and captured[side]
        expected = dict(files=len(source.files), commit=None, tree=None, settings=None)
        if known:
            expected.update({k: known[k] for k in ("commit", "tree")})
            expected["settings"] = sorted(known["settings"])
            blobs = {p: blob_hash(t.encode()) for p, t in source.every.items()}
            require(blobs == known["blobs"], "Bytes differ from the Git tree")
        same(saved, expected, "source identity")


def check_graph(view, sources, record):
    """Every edge once, at exactly the recorded lines, inside its own caller."""
    symbols = record["symbols"]
    names = [s[0] for s in symbols]
    require(names == sorted(set(names)), "Unordered or repeated symbol")
    require(
        set(names)
        == {
            *record["tests"],
            *(c["symbol"] for c in view["changes"]),
            *(x for e in view["edges"].values() for x in (e[0], e[2])),
        },
        "Symbol inventory differs",
    )
    for name, *spans in symbols:
        for source, span in zip(sources.values(), spans, strict=True):
            require(source.has(name) == (span is not None), "Wrong revision for " + name)
            if span is not None:
                source.confirm(name, span)
    table = {s[0]: dict(zip(SIDES, s[1:], strict=True)) for s in symbols}
    expected = sorted(
        [
            e[0],
            e[1],
            e[2],
            *(sorted({(site[0], site[1]) for site in sites}) for sites in e[3:5]),
        ]
        for e in view["edges"].values()
    )
    actual = [
        [names[a], kind, names[b], *(sorted({(s[0], s[2]) for s in sites}) for sites in both)]
        for a, kind, b, *both in record["edges"]
    ]
    same(actual, expected, "dependency")
    for source_id, _, target, *both in view["edges"].values():
        for side, sites in zip(SIDES, both, strict=True):
            for site in sites:
                span = table[target][side]
                require(span and [span[0], span[2]] == site[2:4], "Target moved: " + target)
                require(table[source_id][side], "Caller is absent: " + source_id)
    for a, kind, _, *both in record["edges"]:
        for side, sites in zip(SIDES, both, strict=True):
            whole = symbols[a][1 + list(SIDES).index(side)]
            text = sources[side].files[names[a].partition("::")[0]] if sites else ""
            require(sites == sorted(sites) and len(set(map(tuple, sites))) == len(sites), "Sites")
            for site in sites:
                require(
                    site == whole
                    or kind != "module"
                    and sources[side].inside(names[a], site)
                    and expression(cut(text, site), kind),
                    f"Evidence is not a {kind} inside {names[a]}",
                )
    same(
        [[names[i], status] for i, status in record["changes"]],
        [[c["symbol"], c["status"]] for c in sorted(view["changes"], key=lambda c: c["symbol"])],
        "change",
    )
    for change in view["changes"]:
        for side, when in SIDES.items():
            span, lines = table[change["symbol"]][side], change[when]
            require(
                (span and [span[0], span[2]]) == (lines and [lines["line"], lines["end_line"]]),
                "Change moved: " + change["symbol"],
            )
    return table


def raw_sites(claim):
    """Positions of a saved proof in their own order, without reading their meaning."""
    if "steps" in claim:
        return [s["site"] for s in claim["steps"]]
    listed = [claim["test_site"], *(s["site"] for s in claim["imports"])]
    return [*listed, claim["call"], claim["constructor"], claim["operation"]]


def check_operation(target, saved, raw, source, span):
    """Older proofs have no separate range. Their last step is the operation, in whole lines."""
    exact = raw.get("operation") or raw.get("expression")
    if exact:
        good = saved["operation"] == exact and within(exact, span)
    else:
        last, (*_, place, _) = raw["steps"][-1], saved["steps"][-1]
        good = (
            [last["kind"], last["symbol"], last["site"][0]]
            == ["operation", target, target.partition("::")[0]]
            and saved["operation"] == place
            and span[0] <= place[0]
            and place[2] <= span[2]
        )
    require(good, "Operation outside its target")
    cut(source.files[target.partition("::")[0]], saved["operation"])


def check_proof(sid, event, claim, sources, captured, live, table):
    """Both revisions prove the same target from this test, each with its own positions."""
    target = event["target"]
    require(target in live["base"] and target in live["head"], "Proof of an unchanged target")
    for side, when in SIDES.items():
        source, saved = sources[side], event[side]
        raw = claim[side] if side in claim else claim[when]
        own = {None, side, captured and captured[side]["commit"]}
        require(
            raw["target"] == target and raw.get("test", sid) == sid and raw.get("revision") in own,
            "Spliced proof " + sid,
        )
        check_operation(target, saved, raw, source, table[target][side])
        same(
            [
                [place.partition("::")[0], s[0], s[2]] if isinstance(r[0], str) else s
                for (_, place, s, _), r in zip(saved["steps"], raw_sites(raw), strict=True)
            ],
            raw_sites(raw),
            "proof step of " + sid,
        )
        first = [s for s in saved["steps"] if s[0] == "test"]
        require(
            first and all(s[1] == sid and within(s[2], table[sid][side]) for s in first),
            "Proof starts at another test",
        )
        for _, place, span, _ in saved["steps"]:
            path, _, name = place.partition("::")
            require(path in source.every and cut(source.every[path], span).strip(), "Blank step")
            require(not name or source.inside(place, span), "Step outside its caller " + place)


def check_events(view, sources, captured, record, table, live):
    """Every decision once, and no membership change without one."""
    expected, claims = [], {}
    for stage in RECORDED:
        for sid, row in view["decisions"].get(stage, {}).items():
            expected.append((sid, STAGES.index(stage), row["action"], row["kind"]))
            claims[expected[-1]] = row
    actual = [
        (sid, STAGES.index(e["stage"]), e["action"], e["kind"])
        for sid, row in record["tests"].items()
        for e in row["events"]
    ]
    require(actual == sorted(actual), "Unordered decisions")
    same(actual, sorted(expected), "decision")
    for sid, row in record["tests"].items():
        for event in row["events"]:
            claim = claims[sid, STAGES.index(event["stage"]), event["action"], event["kind"]]
            parts = [claim, *(claim[k] for w in SIDES.items() for k in w if k in claim)]
            given = [part[k] for part in parts for k in ("assumptions", "contract") if part.get(k)]
            given = [a for named in given for a in ([named] if isinstance(named, str) else named)]
            require(
                event["reason"] == claim.get("reason")
                and set(event["assumptions"]) == set(given)
                and len(event["assumptions"]) == len(set(given)),
                "Changed reason or assumption " + sid,
            )
            require(("target" in event) == ("before" in claim or "base" in claim), "Lost proof")
            if "target" in event:
                check_proof(sid, event, claim, sources, captured, live, table)
    orders, first = {stage: set(view["orders"][stage]) for stage in STAGES}, len(STUDIES)
    for old, new in pairwise(STAGES[len(STUDIES) - 1 :]):
        moves = {(sid, action) for sid, at, action, _ in actual if at == STAGES.index(new)}
        entered = {sid for sid, action in moves if action in ("add", "restore")}
        left = {sid for sid, action in moves if action in ("remove", "exclude", "decline")}
        if new == "lifecycle":
            # A retain of this study also puts a test back that an older study had selected.
            gone = set().union(*(orders[stage] for stage in STUDIES)) - orders[old]
            entered |= {sid for sid, action in moves if action == "retain" and sid in gone}
        elif old == "lifecycle":
            # Safe Runner repeats additions of the lifecycle study.
            entered -= {sid for sid, at, action, _ in actual if (at, action) == (first, "add")}
        require(
            orders[new] - orders[old] == entered and orders[old] - orders[new] == left,
            "Membership change without a decision at " + new,
        )


def check_witness(view, record):
    names = [s[0] for s in record["symbols"]]
    for sid, row in record["tests"].items():
        raw, saved = view["witnesses"].get(sid), row["witness"]
        require((raw is None) == (saved is None), "Missing or extra witness " + sid)
        if raw is None:
            continue
        hops = [record["edges"][n] for n in saved["route"]]
        path = [sid, *(names[e[2]] for e in hops)]
        require(
            all(names[e[0]] == a for e, a in zip(hops, path, strict=False))
            and path == raw["evidence_path"]
            and [[names[a], kind, names[b]] for a, kind, b, *_ in hops]
            == [view["edges"][e][:3] for e in raw["evidence_edges"]],
            "Spliced witness " + sid,
        )
        present = [all(e[column] for e in hops) for column in (3, 4)]
        claimed = dict(both=[True, True], before=[True], after=[None, True]).get(
            raw["path_revision"], []
        )
        require(
            all(not c or p for c, p in zip(claimed, present, strict=False))
            and [saved[k] for k in ("kind", "reason", "revision", "score")]
            == [raw[k] for k in ("kind", "reason", "path_revision", "score")],
            "Witness of another revision " + sid,
        )


def derived(view, captured, sid, row, kinds):
    """Everything about a row that follows from the parent data, derived without the builder."""
    seen = [n for n, stage in enumerate(STAGES) if sid in view["orders"][stage]]
    selected = seen[-1:] == [len(STAGES) - 1]
    vetoes, stops = [], []
    if seen and seen[-1] + 1 < len(STUDIES):
        lost = "Withdrawn without a saved record"
        stops.append([STAGES[seen[-1] + 1], "unavailable", "record", lost])
    for stage in RECORDED:
        if stage == "safe_runner" and sid in view["prior"]:
            reason = "Withdrawn on evidence after: " + ", ".join(view["prior"][sid])
            vetoes.append([stage, "prior exclusion", "prior exclusion", reason])
        claim = view["decisions"].get(stage, {}).get(sid, {})
        if claim.get("action") == "retain":
            kind = about(claim["reason"], claim["kind"])
            vetoes.append([stage, claim["kind"], kind, claim["reason"]])
        text = view["limits"].get(stage) or view["abstentions"].get(stage, {}).get(sid)
        if text:
            kind = about(text, "grammar")
            state = "exhausted" if kind == "limit" else "unsupported"
            stops.append([stage, "unavailable" if "inventory" in text else state, kind, text])

    policy = view["policies"].get(sid.partition("::")[0])
    if policy:
        good = "reached" if policy["allowed"] else "unsupported"
        typed = {"settings": [good, "safe_runner", policy["reason"]]}
    else:
        known = captured and all(captured[side]["settings"] is not None for side in SIDES)
        typed = {"settings": ["unknown" if known else "unavailable", None, None]}
    # Configuration is typed above and an older withdrawal decides no obligation.
    notes = [
        [["exhausted" if v[2] == "limit" else "unsupported", v[0], v[3]], v[2]]
        for v in vetoes
        if not {"configuration", "prior exclusion"} & {v[1], v[2]}
    ]
    ended = [[[state, stage, text], kind] for stage, state, kind, text in stops]
    for state, kind in notes + ended:
        name = {"runner": "plugins", "owner": "modules", "import": "modules"}.get(kind)
        if name:
            typed[name] = state
    rest = [state for state, kind in notes if kind != "runner"]
    still = ended[-1][0] if ended else rest[-1] if rest else ["unknown", None, None]
    for name in kinds or {"paths"}:
        typed[name] = still

    proofs = [e for e in row["events"] if "target" in e]
    words = {("add", True): "reached", ("upgrade", True): "reached"}
    words |= {("remove", False): "bypass proved", ("exclude", False): "bypass proved"}
    settled = words.get((proofs[-1]["action"], selected)) if proofs else None
    if settled:
        for name in ["paths"] if selected else kinds or {"paths"}:
            typed[name] = [settled, proofs[-1]["stage"], None]
    typed = {name: typed[name] for name in OBLIGATIONS if name in typed}
    unmet = None if settled else [n for n, state in typed.items() if state[0] != "reached"][0]

    witness = view["witnesses"].get(sid)
    basis, keep = [], None
    if settled:
        basis = proofs[-1]["assumptions"]
    elif selected:
        basis = [BASIS[witness["kind"]]]
    if selected:
        end = witness["evidence_path"][-1].partition("::")[0] if witness else ""
        near = "test" if end == sid.partition("::")[0] else "production"
        keep = (
            "edited test"
            if sid in view["direct"]
            else "reach proof"
            if settled
            else "veto: " + vetoes[-1][1]
            if vetoes
            else "open call route"
            if witness["kind"] == "resolved"
            else f"open {near} module route"
        )
    gaps = seen and len(seen) < seen[-1] - seen[0] + 1
    expected = dict(
        direct=sid in view["direct"],
        decision="omitted"
        if not seen
        else "withdrawn"
        if not selected
        else "restored"
        if gaps
        else "added"
        if seen[0]
        else "retained",
        category=[categories.get(sid) for categories in view["categories"]],
        vetoes=[dict(zip(("stage", "kind", "type", "reason"), v, strict=True)) for v in vetoes],
        stops=[dict(zip(("stage", "state", "type", "reason"), v, strict=True)) for v in stops],
        obligations=typed,
        unmet=unmet,
        state=settled or typed[unmet][0],
        assumptions=basis,
        keep=keep,
    )
    return expected, still[0], proofs[-1]["target"] if settled else None


def check(view, files, captured, record):
    """Raise at the first record that is missing, repeated, invented or misplaced."""
    sources = {side: Source(files[side], captured and captured[side]["settings"]) for side in SIDES}
    check_source(view, sources, captured, record)
    same(view["decisions"]["lifecycle"], view["oldest"], "lifecycle decision")
    same(
        {k: v for k, v in record.items() if k in view and k not in ("changes", "edges")},
        {k: view[k] for k in ("repository", "population", "panel", "inputs_sha256")}
        | {k: view[k] for k in ("limits", "declined")},
        "case field",
    )
    tests = sources["head"].tests()
    same(dict.fromkeys(record["tests"], 0), dict.fromkeys(tests, 0), "test")
    table = check_graph(view, sources, record)
    live = {
        side: sorted(c["symbol"] for c in view["changes"] if c[when])
        for side, when in SIDES.items()
    }
    actual = expand(record["tests"])
    for stage in STAGES:
        ranked = positions(view["orders"][stage], set(view["direct"]))
        same(actual[stage], ranked, "rank at " + stage)
    check_events(view, sources, captured, record, table, live)
    check_witness(view, record)
    names = [s[0] for s in record["symbols"]]
    edges = [[names[e[0]], e[1], names[e[2]], *e[3:]] for e in record["edges"]]
    routes = expected_routes(edges, live, tests)
    saved = [
        (sid, r["revision"], names[r["symbol"]], r["obligation"])
        for sid, row in record["tests"].items()
        for r in row["routes"]
    ]
    require(len(saved) == len(set(saved)), "Duplicate route group")
    same(dict.fromkeys(saved, 0), dict.fromkeys(routes, 0), "route group")
    kinds = defaultdict(set)
    for sid, _, _, name in routes:
        kinds[sid].add(name)
    for sid, row in record["tests"].items():
        expected, still, target = derived(view, captured, sid, row, kinds[sid])
        checked = ("ranks", "events", "witness", "routes")
        same({k: v for k, v in row.items() if k not in checked}, expected, "field of " + sid)
        for group in row["routes"]:
            goal, name = names[group["symbol"]], group["obligation"]
            found, cap = routes[sid, group["revision"], goal, name]
            same(group["routes"], found, f"route of {sid} to {goal}")
            near = goal.partition("::")[0] == sid.partition("::")[0]
            kind = "resolved" if name == "paths" else ("production", "test")[near] + " module"
            closed = target and (row["keep"] is None or name == "paths" and goal == target)
            require(
                [group["cap"], group["class"], group["state"]]
                == [cap, "edit" if goal == sid else kind, row["state"] if closed else still],
                "Changed route state of " + sid,
            )
    return len(saved)
