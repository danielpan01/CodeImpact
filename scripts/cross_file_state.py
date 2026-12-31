"""Show that the other files of a test run leave alone what an avoidance proof reads.

The rules are in datasets/cross-file-state-v1/CONTRACT.md. The proof followed one test from fresh
modules. Here every collected file is imported first, as the runner does, and the test is followed
again. Then each test of the run is compared with everything that this test reads: by names alone
where that is enough, otherwise step by step and with a failure at every statement in between.
Nothing here receives a label, a project or a case name. `cross_file_check.py` decides again.
"""

import ast
import hashlib
import json
import posixpath
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from fnmatch import fnmatchcase
from typing import Any

from codeimpact.real_evaluate import blob_hash, require
from scripts import metaclass_run, operation_bypass, operation_harness, runner_settings
from scripts.cross_file_faults import KINDS, Foreign, Plan, Point, watched
from scripts.cross_file_names import COLLECTION, Names
from scripts.cross_file_refusals import Refusals, top
from scripts.operation_contract import LIMITS as PROOF
from scripts.operation_harness import trace
from scripts.operation_library import STDLIB
from scripts.operation_record import digest
from scripts.operation_values import Mod, Raised, Stop
from scripts.safeconfig_policy import DECLINE

Row = dict[str, Any]
Files = Mapping[str, str]

VERSION = "cross-file-state-v1"
SIDES = ("base", "head")
NONE, UNRELATED, RESTORED, CHANGED, UNKNOWN = "none", "unrelated", "restored", "changed", "unknown"
RANK = (NONE, UNRELATED, RESTORED, CHANGED, UNKNOWN)
LIMITS = dict(files=64, tests=400, modules=400, paths=48, steps=20_000, points=64, rounds=6)
TOTAL = 5_000_000


class Refused(Exception):
    """One neighbor, the class of its effect and the reason."""

    def __init__(self, path: str, effect: str, reason: str):
        super().__init__(reason)
        self.path, self.effect, self.reason = path, effect, reason


def canonical(record: Row) -> str:
    text = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def above(path: str) -> list[str]:
    """Every folder of a file, from the root down."""
    parts = path.split("/")[:-1]
    return ["/".join(parts[:i]) for i in range(len(parts) + 1)]


def gathered(paths: Iterable[str], patterns: Iterable[str]) -> tuple[set[str], set[str]]:
    """The test modules, and all collected files, among these paths."""
    known, patterns = set(paths), list(patterns)
    tests = {
        p
        for p in known
        if p.endswith(".py") and any(fnmatchcase(posixpath.basename(p), w) for w in patterns)
    }
    found = tests | {p for p in known if posixpath.basename(p) == "conftest.py"}
    inits = {posixpath.join(folder, "__init__.py") for p in found for folder in above(p)}
    return tests, found | inits & known


class Side:
    """What all proofs of one revision share."""

    def __init__(self, world: Any, files: Files, tree: Row, patterns: list[str], counts: Counter):
        self.world, self.files, self.patterns, self.counts = world, files, patterns, counts
        self.tests, self.collected = gathered(files, patterns)
        self.trouble = self.missing(tree)
        self.order: tuple[str, ...] = ()
        self.collection: list[str] = []
        self.imports: Any = None
        self.edges: set[tuple[str, str]] = set()
        self.foreign: list[Foreign] = []
        self.faults: dict[str, str] = {}  # neighbor -> why its import is no good
        self.known: dict[str, Names] = {}
        self.refusals: Any = None
        self.behinds: dict[str, set[str]] = {}
        self.summaries: dict[Any, Summary] = {}
        if not self.trouble:
            operation_bypass.names(world)
            self.collect()

    def missing(self, tree: Row) -> str:
        """A collected file that is not captured, or a text that is not the one in the tree."""
        listed = {row["path"]: row for row in tree["tree"] if row["type"] == "blob"}
        lost = sorted(gathered(listed, self.patterns)[1] ^ self.collected)
        if tree.get("truncated") or lost:
            return f"{lost[0] if lost else 'the tree'} is not captured"
        for path in sorted(self.files):
            if path not in listed or listed[path]["sha"] != blob_hash(self.files[path].encode()):
                return f"{path} is not the file of the tree"
        return "test file limit" if len(self.tests) > LIMITS["files"] else ""

    # Imports

    def collect(self) -> None:
        """Import all collected files in one fixed order, and see what each import changes."""
        kinds = ("__init__.py", "conftest.py")
        ranked = [p for k in kinds for p in sorted(self.collected) if posixpath.basename(p) == k]
        order = tuple(dict.fromkeys([*ranked, *sorted(self.tests)]))
        pending: list[tuple[int, ...]] = [()]
        paths, seen = 0, set()
        while pending:
            if paths + len(pending) > LIMITS["paths"]:
                self.trouble = "import path limit"
                return
            script, paths = pending.pop(), paths + 1
            with watched(self.world, Plan(imports=True)):
                run = operation_harness.Run(self.world, script, True, True)
                run.bases = frozenset(self.world.base(posixpath.dirname(p)) for p in order)
                for path in order:
                    try:
                        run.module(path, self.world.title(path))
                    except Raised:
                        self.faults[path] = "its import fails"
                    except (Stop, RecursionError) as stop:
                        self.faults[path] = f"its import is not followed: {stop}"
                    if path in self.faults:
                        return  # nothing after it starts from a known state
            self.foreign += run.found.foreign
            self.edges |= run.found.edges
            self.imports = self.imports or run
            seen.add(frozenset(run.modules))
            picks = [p for p, _ in run.taken]
            pending += [(*picks[:n], 1) for n in range(len(script), len(picks))]
        self.order, self.collection = order, sorted(self.imports.modules)
        self.refusals = Refusals(self.world, self.imports)
        if len(seen) > 1:
            self.trouble = "the collection depends on an undecided value"
        elif len(self.collection) > LIMITS["modules"]:
            self.trouble = "module limit"

    def behind(self, path: str) -> set[str]:
        """Every module that is loaded before the tests when only this file is collected."""
        if path not in self.behinds:
            edges: dict[str, set[str]] = {}
            for one, two in self.edges:
                edges.setdefault(one, set()).add(two)
            confs = (posixpath.join(folder, "conftest.py") for folder in above(path))
            first = [path, *(c for c in confs if c in self.collected)]
            first += [posixpath.join(f, "__init__.py") for p in first for f in above(p)]
            found = {p for p in first if p in self.collected}
            self.behinds[path] = found.union(*(closure(edges, p) for p in found))
        return self.behinds[path]

    def modules(self, node: Any, path: str) -> set[str]:
        """The captured files that one import statement can load, without their packages."""
        names = [a.name for a in node.names]
        if isinstance(node, ast.ImportFrom):
            folder = path
            for _ in range(node.level):
                folder = posixpath.dirname(folder)
            near = folder.replace("/", ".") if node.level else ""
            source = f"{near}.{node.module or ''}".strip(".")
            names = [source, *(f"{source}.{n}".strip(".") for n in names)]
        else:
            names = [
                ".".join(n.split(".")[: i + 1]) for n in names for i in range(n.count(".") + 1)
            ]
        return {p for n in names for _, p in self.world.index.get(n, ())} - {path}

    def circles(self) -> list[set[str]]:
        """Import cycles without a package that is always imported first."""
        edges: dict[str, set[str]] = {}
        for one, two in self.edges:
            edges.setdefault(one, set()).add(two)
        for path in self.collection:
            for folder in above(path):
                init = posixpath.join(folder, "__init__.py")
                if init in self.files and init != path:
                    edges.setdefault(path, set()).add(init)
        reach = {p: closure(edges, p) for p in self.collection}
        rings = {frozenset(q for q in reach[p] if p in reach.get(q, ())) for p in self.collection}
        return [set(ring) for ring in rings if ring and not headed(ring)]

    def ordered(self, loaded: set[str], whole: bool) -> Iterator[Refused]:
        """What another order of the imports could change. `whole` asks about every module."""
        for event in self.foreign:
            near = event.owner in loaded or event.owner == "outside"
            if (near or whole) and not (event.fixed and event.writer in loaded):
                reason = f"the import of {event.writer} changes {event.label}"
                yield Refused(event.writer, CHANGED, reason)
        for ring in sorted(self.circles(), key=sorted):
            if whole or ring & loaded:
                who = min(ring - loaded, default="")
                yield Refused(who, UNKNOWN, f"an import cycle through {min(ring)}")
        for one, two in sorted(self.edges):
            if one in loaded and two not in loaded:
                yield Refused(two, UNKNOWN, f"{one} imports {two} only in a whole run")
        titles: dict[str, str] = {}
        for path in self.order:
            name = self.world.title(path)
            if titles.setdefault(name, path) != path and name:
                yield Refused(path, UNKNOWN, f"{titles[name]} and {path} have one name")

    # Tests

    def names(self, path: str) -> Names:
        if path not in self.known:
            self.known[path] = Names(self, path)
        return self.known[path]

    def summary(self, path: str, qual: str, keys: frozenset[Any], faults: bool) -> "Summary":
        """One test followed on every path and with every fault. Shared by all proofs."""
        key = path, qual, keys, faults
        if key in self.summaries:
            self.counts["hits"] += 1
        else:
            self.counts["summaries"] += 1
            self.summaries[key] = Summary(self, path, qual, keys, faults)
        return self.summaries[key]


def closure(edges: Mapping[str, set[str]], start: str) -> set[str]:
    """Every file behind these imports, with the start only when they lead back to it."""
    found: set[str] = set()
    pending = [*edges.get(start, ())]
    while pending:
        path = pending.pop()
        if path not in found:
            found.add(path)
            pending += edges.get(path, ())
    return found


def headed(ring: Iterable[str]) -> bool:
    """Is one member a package above all others? Then every order starts with it."""
    folders = [posixpath.dirname(p) for p in ring if posixpath.basename(p) == "__init__.py"]
    return any(all(p.startswith(f"{f}/" if f else "") for p in ring) for f in folders)


class Summary:
    """What a followed test does to the watched places, on every path and with every fault."""

    def __init__(self, side: Side, path: str, qual: str, keys: frozenset[Any], faults: bool):
        self.side, self.path, self.qual, self.keys = side, path, qual, keys
        self.faults = faults
        self.ends: dict[Any, str] = {}  # watched places that stay changed
        self.during: dict[Any, str] = {}  # watched places that are changed for a while
        self.companies: list[Any] = []
        self.received: dict[int, Any] = {}
        self.where: set[str] = set()
        self.reason = ""
        self.tested: set[int] = set()  # statements that already failed once
        self.paths = self.steps = self.points = 0
        self.rows, self.row = 1, 0
        try:
            while self.row < self.rows:
                self.spread((), ())
                self.row += 1
        except Stop as stop:
            self.reason = str(stop)

    def spread(self, script: tuple[int, ...], faults: tuple[tuple[int, str], ...]) -> None:
        """All decisions after this one, each with a failure at every new point."""
        pending, finished, paths, steps = [script], False, 0, 0
        while pending:
            paths += 1
            if paths + len(pending) > LIMITS["paths"]:
                raise Stop("path limit")
            script = pending.pop()
            with watched(self.side.world, Plan(self.side.order, self.keys, faults)):
                out = trace(
                    self.side.world, self.path, self.qual, self.row, script, wary=True, blind=True
                )
            run = self.side.world.shared["run"]
            self.side.counts["steps"] += out.steps
            steps += out.steps
            if steps > LIMITS["steps"]:
                raise Stop("step limit")
            if out.outcome == "stopped" and out.reason in operation_bypass.ABSENT:
                if out.halted or run.during or self.qual.endswith("runTest"):
                    raise Stop("it stops with something changed")
                finished = True
                continue
            if out.outcome == "stopped" or out.memory is None or out.modeled:
                raise Stop(out.reason or "shared setup fails")
            finished |= out.outcome == "finished"
            self.take(out, run, not faults)
            picks = [p for p, _ in out.taken]
            pending += [(*picks[:n], 1) for n in range(len(script), len(picks))]
            for number, point in enumerate(run.points if self.faults else ()):
                if number > (faults[-1][0] if faults else -1):
                    self.fail(tuple(picks[: point.taken]), faults, number, point)
        if not finished and not faults:
            raise Stop("no completing path")

    def fail(
        self,
        script: tuple[int, ...],
        faults: tuple[tuple[int, str], ...],
        number: int,
        point: Point,
    ) -> None:
        """This statement fails, once in each way. Later ones follow when they are new."""
        if faults and point.node in self.tested:
            return
        self.tested.add(point.node)
        self.points += 1
        self.side.counts["faults"] += 1
        if self.points > LIMITS["points"]:
            raise Stop("fault point limit")
        for kind in KINDS:
            self.spread(script, (*faults, (number, kind)))

    def take(self, out: Any, run: Any, first: bool) -> None:
        self.rows = max(self.rows, out.rows)
        if self.rows > PROOF["rows"]:
            raise Stop("parameter row limit")
        left = {(k, n): label for k, n, label in out.memory.changes(run)}
        for changed in (out.wide, out.marks, left):
            self.ends |= operation_bypass.meets(self.keys, changed)
            self.ends |= {(k, n): label for (k, n), label in changed.items() if k == "outside"}
        self.ends |= run.early
        self.during |= run.during
        self.where |= run.where
        self.received |= {id(n): n for _, n in out.exposed.values() if n is not None}
        if first:
            company: Any = operation_bypass.Company(self.side.world, out)
            company.study()
            company.wanted = frozenset(run.wanted)
            self.companies.append(company)


class Session:
    """Both revisions of one change, prepared once for all of its proofs."""

    def __init__(self, base: Files, head: Files, capture: Mapping[str, Row | None]):
        require(capture.keys() == set(SIDES), "Settings need both revisions")
        self.files, self.count = dict(base=base, head=head), Counter()
        self.sides: dict[str, Side] = {}
        self.trouble = ""
        try:
            given = [capture[side] for side in SIDES]
            both = [g and runner_settings.inventory(g["texts"], g["tree"]) for g in given]
            settings = runner_settings.compare(*both)
        except DECLINE as error:
            self.trouble = f"the capture cannot be read: {error}"
            return
        if settings.status != "supported":
            self.trouble = f"settings: {settings.status}"
            return
        for key in ("python_classes", "python_functions"):
            (prefix,) = runner_settings.DEFAULTS[key]
            values = [w for f in settings.facts if f.key == key for w in f.value]
            if not all(w.startswith(prefix) for w in values):
                self.trouble = f"another setting for {key}"
                return
        for side in SIDES:
            facts = [f.value for f in settings.facts if (f.side, f.key) == (side, "python_files")]
            words = {w for v in facts for w in ([v] if isinstance(v, str) else v)}
            self.patterns = sorted(words or runner_settings.DEFAULTS["python_files"])
            if any("/" in word for word in self.patterns):
                self.trouble = "a file pattern with a folder"
                return
            self.sides[side] = self.patterns  # type: ignore[assignment]
        try:
            worlds = operation_harness.worlds(base, head)
        except Stop as stop:
            self.trouble = str(stop)
            return
        for side, world in zip(SIDES, worlds, strict=True):
            shown = capture[side]
            assert shown is not None
            patterns: Any = self.sides[side]
            with metaclass_run.extended():
                self.sides[side] = Side(
                    world, self.files[side], shown["tree"], patterns, self.count
                )

    def counts(self) -> dict[str, int]:
        keys = "summaries hits relevant unrelated restorations faults steps limits".split()
        return {key: self.count[key] for key in keys}

    def modules(self) -> Row | None:
        if self.trouble:
            return None
        return {
            name: dict(
                tests=len(side.tests),
                collected=len(side.collected),
                collection=len(side.collection),
            )
            for name, side in self.sides.items()
        }

    def study(self, proof: Row) -> Row:
        """The evidence for one accepted avoidance record, or every reason that is missing."""
        effects: dict[str, dict[str, str]] = {side: {} for side in SIDES}
        parts, still = {}, []
        if self.trouble:
            return dict(record=None, effects=effects, open=[["", "", UNKNOWN, self.trouble]])
        require(proof["claim"] == "avoid", "No avoidance proof")
        for number, (name, side) in enumerate(self.sides.items()):
            require(proof[name]["source"] == digest(dict(self.files[name])), "Another snapshot")
            with metaclass_run.extended():
                part, why = Decision(side, number, proof, name).settle()
            effects[name] = part["effects"]
            still += [[name, r.path, r.effect, r.reason] for r in why]
            parts[name] = dict(
                source=proof[name]["source"],
                patterns=sorted(side.patterns),
                collected=sorted(side.collected),
                collection=side.collection,
                neighbors=[
                    dict(path=p, effect=effect, restored=sorted(part["restored"].get(p, ())))
                    for p, effect in sorted(part["effects"].items())
                ],
            )
        self.count["limits"] += any("limit" in row[-1] for row in still)
        record = dict(version=VERSION, test=proof["test"], proof=canonical(proof), **parts)
        return dict(record=None if still else record, effects=effects, open=still)


class Decision:
    """One proof in one revision."""

    def __init__(self, side: Side, number: int, proof: Row, name: str):
        self.side, self.number, self.world = side, number, side.world
        self.path, _, self.qual = proof["test"].partition("::")
        self.loaded = set(proof[name]["loaded"])
        self.allowed = {top(str(d)) for kind, d in proof["assumptions"] if kind == "dependency"}
        self.allowed |= {"pytest", "_pytest"}
        self.neighbors = sorted(side.collected - self.loaded)
        self.effects = dict.fromkeys(self.neighbors, NONE)
        self.restored: dict[str, set[str]] = {}
        self.why: list[Refused] = []

    def refuse(self, stop: Refused) -> None:
        self.raise_to(stop.path, stop.effect)
        path = stop.path if stop.path in self.effects else ""
        if (path, stop.reason) not in {(r.path, r.reason) for r in self.why}:
            self.why.append(Refused(path, stop.effect, stop.reason))

    def raise_to(self, path: str, effect: str) -> None:
        if path in self.effects:
            self.effects[path] = max(self.effects[path], effect, key=RANK.index)

    def settle(self) -> tuple[Row, list[Refused]]:
        side = self.side
        for path, reason in side.faults.items():
            self.refuse(Refused(path, UNKNOWN, reason))
        if side.trouble:
            self.refuse(Refused("", UNKNOWN, side.trouble))
        if self.neighbors and not self.why:
            try:
                self.imports(False)
                companies = self.again()
                self.barred(companies)
                if not self.why:
                    self.tests(companies)
            except Refused as stop:
                self.refuse(stop)
        return dict(effects=self.effects, restored=self.restored), self.why

    def imports(self, whole: bool) -> None:
        for stop in self.side.ordered(self.loaded, whole):
            self.refuse(stop)
        packages = sorted({top(n) for n in self.side.imports.imported} - self.allowed - set(STDLIB))
        for name in packages:
            self.refuse(Refused(self.user(name), UNKNOWN, f"{name} is no package of the proof"))

    def user(self, name: str) -> str:
        """A collected neighbor that imports this package itself."""
        files = (p for p in self.neighbors if name in self.side.refusals.outer(p))
        return next(files, "")

    def again(self) -> list[Any]:
        """Follow the test of the proof once more, now after the import of every other file."""
        verdict, companies = operation_bypass.Verdict(), Companies()
        saved = operation_bypass.account
        operation_bypass.account = companies.add  # the proof has settled everything else
        try:
            with watched(self.world, Plan(self.side.order)):
                operation_bypass.survey(
                    self.world, self.number, self.path, self.qual, verdict, [PROOF["complete"]]
                )
        finally:
            operation_bypass.account = saved
        self.side.counts["steps"] += verdict.steps
        for reason in verdict.failed.values():
            effect = CHANGED if reason.startswith("reached") else UNKNOWN
            raise Refused("", effect, f"after all imports the proof does not hold: {reason}")
        late = set().union(*(c.out.loaded for c in companies.found)) - set(self.side.collection)
        if late - self.loaded:
            raise Refused("", UNKNOWN, f"{min(late - self.loaded)} is loaded only in a whole run")
        for path in sorted(set(self.side.collection) - self.loaded):
            self.member(path, companies.found)
        return thin(companies.found)

    def member(self, path: str, companies: list[Any]) -> None:
        """The import of a module gives its package one more name."""
        whole = path.removesuffix("/__init__.py").removesuffix(".py")
        owner = posixpath.join(posixpath.dirname(whole), "__init__.py")
        mod = self.side.imports.modules.get(owner)
        if owner not in self.loaded or mod is None:
            return
        name = posixpath.basename(whole)
        for company in companies:
            known = company.out.memory.known
            place = {(number, name): owner for v, _, _, number in known.values() if v_is(v, owner)}
            if operation_bypass.meets(company.keys, place):
                raise Refused("", UNKNOWN, f"the test sees whether {path} is loaded")

    def barred(self, companies: list[Any]) -> None:
        for path in self.neighbors:
            for reason in self.side.names(path).barred(companies[0], self.allowed):
                self.refuse(Refused(path, UNKNOWN, reason))

    def tests(self, companies: list[Any]) -> None:
        """Section 8 of the contract: grow the set of places until every test fits."""
        everything = [
            (path, qual, roots)
            for path in sorted({*self.side.tests, self.path})
            for qual, roots in self.side.names(path).tests()
        ]
        if len(everything) > LIMITS["tests"]:
            raise Refused("", UNKNOWN, "test limit")
        this = self.path, self.qual
        for path, _, roots in everything:
            if path in self.effects and self.side.names(path).writes(companies[0], roots):
                self.raise_to(path, UNRELATED)
        subjects, seen = companies, {this}
        for _ in range(LIMITS["rounds"]):
            keys = frozenset(k for c in subjects for k in c.keys)
            joined: list[Any] = []
            for path, qual, roots in everything:
                if (path, qual) == this and len(seen) == 1:
                    continue  # the proof has compared its own rows
                found = self.side.names(path).touches(subjects, qual, roots)
                if found is None:
                    self.side.counts["unrelated"] += 1
                    continue
                self.side.counts["relevant"] += 1
                text, hidden = found
                if hidden:
                    raise Refused(path, UNKNOWN, f"{path}::{qual} can reach {text}")
                more = self.follow(path, qual, text, keys, subjects)
                if (path, qual) not in seen:
                    seen.add((path, qual))
                    joined += more
            if not joined:
                return
            if len(subjects) == len(companies):
                self.imports(True)
                if self.why:
                    return
            subjects = thin([*subjects, *joined])
            if self.side.counts["steps"] > TOTAL:
                raise Refused("", UNKNOWN, "decision step limit")
        raise Refused("", UNKNOWN, "round limit")

    def follow(
        self, path: str, qual: str, found: str, keys: frozenset[Any], subjects: list[Any]
    ) -> list[Any]:
        """A test that names alone do not settle has to put back what the others read."""
        side = self.side
        where = f"{path}::{qual} may change {found}"
        if qual == COLLECTION:
            raise Refused(path, UNKNOWN, where)
        own = path not in self.effects  # no restoration helps there
        summary = side.summary(path, qual, keys, not own)
        if summary.reason:
            raise Refused(path, UNKNOWN, f"{where} and is not followed: {summary.reason}")
        if summary.ends:
            label = next(iter(summary.ends.values()))
            raise Refused(path, CHANGED, f"{where}, and {label} can stay changed")
        for company in subjects:
            late = company.may(list(summary.received.values()))
            if late is not None:
                raise Refused(path, UNKNOWN, f"{where}, and outside code can change {late}")
        if summary.during:
            shared = any(
                posixpath.basename(p) == "conftest.py" for p in summary.where & self.loaded
            )
            if own or shared:
                raise Refused(path, CHANGED, f"{where}, and only a restoration would settle it")
            side.counts["restorations"] += 1
            self.raise_to(path, RESTORED)
            words = {word(place, label) for place, label in summary.during.items()}
            self.restored.setdefault(path, set()).update(words)
        return summary.companies


class Companies:
    """Collects one comparison for every path that the second look at a proof follows."""

    def __init__(self) -> None:
        self.found: list[Any] = []

    def add(self, world: Any, i: int, out: Any, verdict: Any) -> None:
        company: Any = operation_bypass.Company(world, out)
        company.wanted = frozenset(world.shared["run"].wanted)
        company.study()
        self.found.append(company)


def thin(companies: Iterable[Any]) -> list[Any]:
    """One comparison for every different set of places."""
    return list(
        {(c.out.path, c.out.qual, frozenset(c.keys), c.wanted): c for c in companies}.values()
    )


def v_is(value: Any, path: str) -> bool:
    return type(value) is Mod and value.path == path


def word(place: tuple[Any, Any], label: str) -> str:
    """The last name of a place. The items of a container have the name that holds it."""
    name = place[1]
    if place[0] != "outside" and type(name) is not str:
        name = label.rpartition(" ")[2]
    return str(name).rpartition(".")[2]


__all__ = ["LIMITS", "VERSION", "Session", "canonical"]
