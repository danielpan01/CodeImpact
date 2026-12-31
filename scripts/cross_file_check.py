"""Check from the source alone that the rest of a run leaves the state of a proof as it was.

The rules are in datasets/cross-file-state-v1/CONTRACT.md. This is the second implementation. It
follows the program with the machine of the avoidance checkers and takes nothing from the producer.
It may accept less than the contract allows, never more."""

import hashlib
import json
import posixpath
import warnings
from fnmatch import fnmatchcase
from pathlib import PurePosixPath

from codeimpact.real_evaluate import blob_hash
from scripts import avoid_check_share, metaclass_avoid_check, runner_settings
from scripts.avoid_check import digest
from scripts.avoid_check_diff import Side, parse
from scripts.avoid_check_values import (
    Class,
    Descriptor,
    Function,
    Instance,
    Module,
    Native,
    Stop,
    Touch,
    Unknown,
    plain,
)
from scripts.avoid_check_world import World
from scripts.cross_file_check_names import (
    HOOKED,
    STOPS,
    Reads,
    bad_words,
    by_names,
    opening_words,
    prepare,
    requested,
    screen,
    summarize,
    system_names,
)
from scripts.cross_file_check_run import (
    Meter,
    collect,
    every,
    follow,
    outer_attribute,
    prove,
)
from scripts.metaclass_avoid_check_machine import BuiltMachine
from scripts.protection_check import ENTRIES, ROOT, sealed
from scripts.protection_check_settings import Open, Wrong, need

VERSION = "cross-file-state-v1"
SIDES = ("base", "head")
KEYS = {"version", "test", "proof", *SIDES}
SIDE = {"source", "patterns", "collected", "collection", "neighbors"}
EFFECTS = ("none", "unrelated", "restored")
MODULES, TESTS, LOADED, ROUNDS = 64, 400, 400, 6
HOOKS = {"setup_module", "setUpModule", "teardown_module", "tearDownModule"}
ALLOWED = {"pytest", "_pytest"}
DEFAULT = ("*_test.py", "test_*.py")
WORLDS = {}  # the latest pair of snapshots, by the digests of both
KEPT = {}  # what the avoidance checker keeps while it runs for this one


def check(base, head, capture, proof, record):
    """None confirms the record. Otherwise the text names the first problem."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            confirm(dict(base=base, head=head), capture, proof, record)
    except Wrong as error:
        return f"refused: {error}"
    except (Open, Stop, Touch) as error:
        return f"undecided: {error}"
    except RecursionError:
        return "undecided: recursion limit"
    except Exception as error:
        return f"undecided: the check stopped with {type(error).__name__}"
    return None


def refuse(condition, message):
    if condition:
        raise Wrong(message)


def confirm(sources, capture, proof, record):
    for side, files in sources.items():
        good = isinstance(files, dict) and files
        good = good and all(isinstance(v, str) for pair in files.items() for v in pair)
        refuse(not good, f"{side} holds no sources")
    validate(sources, proof, record)
    refuse(not isinstance(capture, dict) or set(capture) != set(SIDES), "the capture has no sides")
    trees = {side: inventory(sources[side], capture[side], side) for side in SIDES}
    patterns = supported(sources, capture)
    own = record["test"].partition("::")[0]
    for side in SIDES:
        naming(record, sources[side], side, patterns, own, trees[side], proof[side]["loaded"])
    answer = metaclass_avoid_check.check(sources["base"], sources["head"], proof)
    if answer is not None:
        kind = Open if str(answer).startswith("undecided") else Wrong
        raise kind(f"the avoidance proof: {answer}")
    # Every fact below belongs to exactly this pair of snapshots, in this order.
    key = tuple(digest(sources[side]) for side in SIDES)
    if key not in WORLDS:
        parsed = [parse(sources[side]) for side in SIDES]
        need(None not in parsed, "a revision cannot be parsed")
        pairs = zip((sources[s] for s in SIDES), parsed, strict=True)
        fresh = [Revision(prepare(World(files, tree, Side()))) for files, tree in pairs]
        WORLDS.clear()
        WORLDS[key] = fresh
    meter, empty = Meter(), not any(record[side]["neighbors"] for side in SIDES)
    with metaclass_avoid_check.installed(KEPT):
        for side, revision in zip(SIDES, WORLDS[key], strict=True):
            try:
                Judge(revision, proof, record, side, meter).judge(empty)
            except Wrong as error:
                raise Wrong(f"{side}: {error}") from None
            except (Open, Stop, Touch) as error:
                raise Open(f"{side}: {error}") from None


# The record ------------------------------------------------------------------------------------


def validate(sources, proof, record):
    """Section 11: keys, types, order and digests."""
    refuse(not isinstance(record, dict) or set(record) != KEYS, "wrong keys of the record")
    refuse(record["version"] != VERSION, "wrong version")
    refuse(not isinstance(proof, dict), "the proof is no record")
    refuse(not text(record["test"]) or record["test"] != proof.get("test"), "wrong test")
    refuse(record["test"].count("::") != 1, "wrong test")
    refuse(proof.get("claim") != "avoid", "the proof is no avoidance proof")
    try:
        whole = json.dumps(proof, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        mine = hashlib.sha256(whole.encode("utf-8", "surrogatepass")).hexdigest()
    except (TypeError, ValueError):
        raise Wrong("the proof is no plain data") from None
    refuse(record["proof"] != mine, "wrong digest of the proof")
    for side in SIDES:
        part, given = record[side], proof.get(side)
        refuse(not isinstance(part, dict) or set(part) != SIDE, f"wrong keys of {side}")
        refuse(not isinstance(given, dict) or not texts(given.get("loaded")), "no loaded modules")
        source = digest(sources[side])
        refuse(part["source"] != source, f"{side}.source is not the digest of the snapshot")
        refuse(given.get("source") != source, f"the proof is about another {side}")
        for key in ("patterns", "collected", "collection"):
            refuse(not texts(part[key]), f"{side}.{key} is no sorted list of texts")
        rows = part["neighbors"]
        refuse(not isinstance(rows, list), f"{side}.neighbors is no list")
        for row in rows:
            good = isinstance(row, dict) and set(row) == {"path", "effect", "restored"}
            refuse(not good, f"wrong keys of a neighbor in {side}")
            good = text(row["path"]) and text(row["effect"]) and row["effect"] in EFFECTS
            refuse(not good, f"wrong neighbor in {side}")
            refuse(not texts(row["restored"]), f"{side}: `restored` is no sorted list of texts")
            fits = bool(row["restored"]) == (row["effect"] == "restored")
            refuse(not fits, f"{side}: {row['path']}: `restored` does not fit the effect")
        refuse(not texts([row["path"] for row in rows]), f"{side}.neighbors is not sorted")
    pairs = proof.get("assumptions")
    good = isinstance(pairs, list) and all(isinstance(p, list) and len(p) == 2 for p in pairs)
    refuse(not good, "the proof has no assumptions")


def text(value):
    return isinstance(value, str) and bool(value)


def texts(values):
    """A sorted list of texts without duplicates."""
    if not isinstance(values, list) or not all(map(text, values)):
        return False
    return all(a < b for a, b in zip(values, values[1:], strict=False))


# The files of the run --------------------------------------------------------------------------


def inventory(files, given, side):
    """Every path of a complete tree. All captured text has to match its blob."""
    good = isinstance(given, dict) and set(given) == {"texts", "tree"}
    refuse(not good, f"the capture of {side} is unknown")
    known, tree = given["texts"], given["tree"]
    good = isinstance(known, dict) and isinstance(tree, dict)
    good = good and all(isinstance(v, str) for pair in known.items() for v in pair)
    refuse(not good, f"the capture of {side} is unknown")
    rows = tree.get("tree")
    need(tree.get("truncated") is False and isinstance(rows, list), f"{side} has no complete tree")
    need(len(rows) <= ENTRIES, f"the tree of {side} is too large")
    folders, blobs = {}, {}
    for row in rows:
        good = isinstance(row, dict) and text(row.get("path")) and text(row.get("sha"))
        refuse(not good, f"an entry of the tree of {side} is unknown")
        path = row["path"]
        plain_path = str(PurePosixPath(path)) == path and path[0] != "/"
        need(plain_path and ".." not in path.split("/"), f"{path} is no plain path")
        refuse(path in folders or path in blobs, f"the tree of {side} repeats {path}")
        kind = row.get("mode"), row.get("type")
        if kind == ("040000", "tree"):
            need(not path.endswith(".py"), f"{path} is a folder")
            folders[path] = row
            continue
        need(kind in (("100644", "blob"), ("100755", "blob")), f"{path} has another Git mode")
        blobs[path] = row
    for path, content in [*sorted(files.items()), *sorted(known.items())]:
        raw, row = content.encode("utf-8", "surrogatepass"), blobs.get(path)
        fits = row and row.get("size") == len(raw) and row["sha"] == blob_hash(raw)
        refuse(not fits, f"{path} does not match the tree of {side}")
    refuse(sealed(folders, blobs) != tree.get("sha"), f"the tree of {side} is not complete")
    return blobs.keys()


def supported(sources, capture):
    """Section 3: the status is `supported`. Returns the patterns of `python_files`.

    `runner_settings` defines this status. The patterns are compared with the raw text again."""
    configs = []
    for side in SIDES:
        roots = {path: text for path, text in sources[side].items() if "/" not in path}
        known = {**capture[side]["texts"], **roots}
        try:
            configs.append(runner_settings.inventory(known, capture[side]["tree"]))
        except (ValueError, KeyError) as error:
            raise Open(f"the settings of {side}: {error}") from None
    found = runner_settings.compare(*configs)
    need(found.status == "supported", f"the settings are {found.status}: {found.reason}")
    values = {}
    for fact in found.facts:
        given = fact.value if isinstance(fact.value, tuple) else (fact.value,)
        values.setdefault(fact.key, set()).update(given)
    for key, start in (("python_classes", "Test"), ("python_functions", "test")):
        # Other names would be additional tests. A longer prefix only leaves some out.
        need(all(p.startswith(start) for p in values.get(key, ())), f"{key} is not the default")
    modes = [value for key, given in values.items() if "import-mode" in key for value in given]
    need(set(modes) <= {"prepend"}, "another import mode")
    patterns = values.get("python_files")
    words = " ".join(text for c in configs for path, text in c.items() if text and path in ROOT)
    need(bool(patterns) == ("python_files" in words), "nobody knows the value of python_files")
    patterns = sorted(patterns or DEFAULT)
    need(not any("/" in p for p in patterns), "a pattern of python_files has a slash")
    need(patterns == [*DEFAULT] or all(p in words for p in patterns), "unknown python_files")
    return patterns


def naming(record, files, side, patterns, own, paths, loaded):
    """Patterns, collected files and neighbors of section 3."""
    part = record[side]
    refuse(part["patterns"] != patterns, f"{side}.patterns differs from the settings")
    mine, tests = gathered(paths, patterns)
    need(len(tests) <= MODULES, "limit of test modules")
    need("__init__.py" not in mine, "a package in the root folder")
    refuse(own not in tests, f"{side}: {own} is no test module")
    refuse(part["collected"] != mine, f"{side}.collected differs from the tree")
    missing = [path for path in mine if path not in files]
    need(not missing, f"{side}: {missing[:1]} is not captured")
    listed = [row["path"] for row in part["neighbors"]]
    refuse(listed != sorted(set(mine) - set(loaded)), f"{side}.neighbors differs from the tree")


def gathered(paths, patterns):
    """All collected files of a tree, and the test modules among them."""
    names = {path: posixpath.basename(path) for path in paths if path.endswith(".py")}
    tests = {p for p, name in names.items() if any(fnmatchcase(name, x) for x in patterns)}
    files = tests | {p for p, name in names.items() if name == "conftest.py"}
    above = {str(folder / "__init__.py") for p in files for folder in PurePosixPath(p).parents}
    return sorted(files | above & names.keys()), tests


# One revision ----------------------------------------------------------------------------------


class Revision:
    """A snapshot with everything that was already found out about it."""

    def __init__(self, world):
        self.world, self.memo = world, {}

    def once(self, meter, key, make):
        """The answer and its cost. A repeated question costs the same again."""
        if key not in self.memo:
            own = Meter(meter.most)
            try:
                self.memo[key] = make(own), None, own
            except (Stop, Touch) as stop:
                self.memo[key] = None, str(stop), own
        value, problem, cost = self.memo[key]
        meter.add(cost.steps)
        if problem is not None:
            raise Stop(problem)
        return value

    def proof(self, meter, test, preload=()):
        key = "proof", test, preload
        return self.once(meter, key, lambda own: prove(self.world, test, preload, own))

    def screen(self, meter, test):
        """Fixtures and hooks that the test shares with others."""

        def make(own):
            found = {}
            every(self.world, BuiltMachine, lambda m: found.update(screen(m, test)), own)
            return found

        return self.once(meter, ("screen", test), make)

    def imports(self, meter, files, extra):
        key = "imports", tuple(files), tuple(extra)
        return self.once(meter, key, lambda own: collect(self.world, files, extra, own))

    def tests(self, meter, path):
        return self.once(meter, ("tests", path), lambda own: listed(self.world, path))

    def names(self, meter, test):
        def make(own):
            found = []
            every(self.world, BuiltMachine, lambda m: found.append(summarize(m, test)), own)
            return found

        return self.once(meter, ("names", test), make)

    def trace(self, meter, test, places, loaded):
        """Follow a test. When it writes places of K, follow it again with faults around them.

        A module of the collection is there before the test, also when only the test needs it. A
        module that nothing in the collection loads can be there or not."""
        watched, ways = frozenset(), ((),)
        while True:
            key = "trace", test, watched, ways
            found = self.once(
                meter, key, lambda own, w=watched, x=ways: follow(self.world, test, w, x, own)
            )
            late = {*found.late, *(path for way in ways for path in way)}
            sure = tuple(sorted(late & loaded))
            more = tuple(dict.fromkeys([sure, tuple(sorted(late))]))
            hit = frozenset(found.touched.keys() & places)
            if hit <= watched and more == ways:
                return found
            watched, ways = watched | hit, more


def listed(world, path):
    """All tests of a file. A value that the runner may call as a test has to be known."""
    m_values = []

    def look(m):
        runner = avoid_check_share.Runner(m, f"{path}::")
        m.loose = True
        m.drive(runner.load())
        m_values.append([runner.module.names, *(c.names for c in m.classes.values())])
        for name in ("setup", "teardown"):
            need(name not in runner.module.names, f"{path} has a hook with the name {name}")
        for name, cls in runner.module.names.items():
            found = m.find(cls, "__test__") if isinstance(cls, Class) else None
            need(found is None or found[0] is False, f"{path}: {name} sets __test__")
            if isinstance(cls, Class) and runner.is_case(cls):
                odd = isinstance(m.find(cls, "runTest"), tuple) and captured(m.find(cls, "runTest"))
                need(not odd, f"{path}: {name} has a runTest")

    every(world, BuiltMachine, look, Meter())
    for names in (names for spaces in m_values for names in spaces):
        for name, value in names.items():
            if name.startswith("test") and not plain(value):
                good = isinstance(value, (Function, Native, Descriptor, Class, Module))
                need(good, f"nobody knows whether {name} in {path} is a test")
    return avoid_check_share.tests(world, path)


def answers(m, v):
    """The runner looks at every name of a file. This object runs code when it is asked."""
    cls = v.meta if isinstance(v, Class) else v.cls if isinstance(v, Instance) else None
    if not isinstance(cls, Class):
        return isinstance(v, Unknown) and v.wild > 1
    asked = (m.find(cls, name) for name in ("__getattr__", "__getattribute__", "__class__"))
    return any(found is not None and captured(found) for found in asked)


def captured(found):
    return isinstance(found[0], (Function, Native, Descriptor, Class))


class Judge:
    """The argument of section 8 for one proof in one revision."""

    def __init__(self, revision, proof, record, side, meter):
        self.revision, self.world, self.meter = revision, revision.world, meter
        self.test, self.part = proof["test"], record[side]
        self.own = self.test.partition("::")[0]
        self.loaded = set(proof[side]["loaded"])
        self.needs = {name for kind, name in proof["assumptions"] if kind == "dependency"}
        self.rows, self.k = 0, None
        self.traces, self.why = {}, {}

    def judge(self, empty):
        """`empty`: no revision has a neighbor. Then only the identities have to hold."""
        found, late = self.revision.proof(self.meter, self.test)
        outside = bool(found.operations or found.opaques or found.outlets)
        self.rows = found.rows
        places = [*found.reads, *found.mentions]
        self.k = Reads(places, outside, self.part["collection"], self.loaded)
        loads = self.revision.imports(self.meter, self.part["collected"], sorted(self.loaded))
        collections = {tuple(m.collection) for m in loads}
        need(len(collections) == 1, "the collection depends on an undecided import")
        collection = list(collections.pop())
        need(len(collection) <= LOADED, "limit of collected modules")
        refuse(self.part["collection"] != collection, "`collection` differs from the source")
        self.single(collection)
        self.late = set(late)
        if late:
            again, more = self.revision.proof(self.meter, self.test, tuple(sorted(late)))
            need(not more.keys() - late.keys(), "a late module loads others")
            outside = bool(again.operations or again.opaques or again.outlets)
            self.k.grow([*again.reads, *again.mentions], outside)
        rest = {row["path"] for row in self.part["neighbors"]}
        alone = not rest and set(collection) <= self.loaded
        if empty and alone:
            return  # the proof already compared the other tests of its file
        need(not any(late.values()), "a module starts while the test has changed state")
        for m in loads:
            for (top, _), places in m.looked.items():
                if top in late:
                    self.k.grow(places, False)
        self.settle(collection)
        for m in loads:
            self.imported(m, set(collection) - self.loaded)
        self.compare(collection)

    def single(self, collection):
        """No module of the collection has two possible files."""
        ends = {path: place(path) for path in self.world.trees}
        for path in sorted({*collection, *self.loaded}):
            for other, end in ends.items():
                if other == path or posixpath.basename(path) in ("conftest.py", "__init__.py"):
                    continue
                short, long = sorted((ends[path], end), key=len)
                own = other if short == end else path
                fixed = "/" not in own and own in ("setup.py", "conftest.py", "__init__.py")
                need(fixed or not f"/{long}".endswith(f"/{short}"), f"{path} and {other} compete")

    # Tests ------------------------------------------------------------------------------------

    def settle(self, collection):
        """Rounds of section 8 until K stops growing."""
        files = [p for p in self.part["collected"] if fits(p, self.part["patterns"])]
        tests = [t for p in files for t in self.revision.tests(self.meter, p)]
        others = [t for t in tests if t.partition("::")[0] != self.own]
        need(len(others) <= TESTS, "limit of neighbor tests")
        need(self.test in tests, "the runner does not collect the test")
        self.shared(tests)
        tests = [t for t in tests if t != self.test or self.rows > 1]
        for _ in range(ROUNDS):
            grown = False
            for test in tests:
                if test not in self.traces and not self.named(test):
                    continue
                try:
                    places = set(self.k.places)
                    trace = self.revision.trace(self.meter, test, places, self.k.loaded)
                except (Stop, Touch) as problem:
                    why = f"{self.why.get(test)}, and it cannot be followed: {problem}"
                    raise Stop(f"{test} {why}") from None
                self.traces[test] = trace
                self.followed(test, trace)
                grown |= self.k.grow(trace.reads, trace.outside)
            grown |= self.leaks(tests)
            if not grown:
                return
        raise Stop("limit of rounds")

    def shared(self, tests):
        """Marks and fixtures of all tests. What two tests share can carry anything."""
        mine, forced = self.revision.screen(self.meter, self.test), set()
        for test in tests:
            if test.endswith(".*"):
                continue
            try:
                found = self.revision.screen(self.meter, test)
            except (Stop, Touch) as problem:
                raise Stop(f"{test}: {problem}") from None
            both = [] if test == self.test and self.rows < 2 else sorted(mine.keys() & found.keys())
            need(not both, f"{test} shares {both[:1]} with the test")
            if found:
                forced.add(test)
        self.wide = forced

    def leaks(self, tests):
        """A followed test leaves something where the names of another test were enough."""
        left = {p for t in self.traces.values() for p in t.left.places}
        grown = False
        for test in tests:
            if test not in self.traces and left:
                for s in self.revision.names(self.meter, test):
                    if left & s.mentions.keys():
                        grown |= self.k.grow([p for p in left if p in s.mentions], False)
        return grown

    def named(self, test):
        """Names alone do not settle the test, so it has to be followed."""
        try:
            found = self.revision.names(self.meter, test)
        except (Stop, Touch) as problem:
            found, why = None, str(problem)
        if found is not None:
            for s in found:
                self.packages(test, s.needs)
                own = test.startswith(f"{self.own}::")
                need(own or not s.started, f"{test} imports {min(s.started, default='')} late")
                need(not s.odd, f"{test} {s.odd}")
            why = next((w for w in (by_names(self.world, s, self.k) for s in found) if w), None)
        if why is not None and (test.endswith(".*") or test in self.wide):
            raise Stop(f"{test} {why}")
        self.why[test] = why
        return why is not None

    def followed(self, test, t):
        """Section 9 and class D for a test that was followed."""
        k, left = self.k, t.left
        try:
            known = [s.shown for s in self.revision.names(self.meter, test) if s.shown]
        except (Stop, Touch) as problem:
            raise Stop(f"{test} may run code that no path shows: {problem}") from None
        why = next((w for w in (by_names(self.world, s, k) for s in known) if w), None)
        need(why is None, f"{test} may run code that no path shows. It {why}")
        need(not requested(self.world), f"{test} may have a fixture of usefixtures")
        loose = [f"{p[1]}.{p[2]}" for _, p in left.during if outer_attribute(p)]
        loose += [f"{p[1]}.{p[2]}" for p in t.unrestored if outer_attribute(p)]
        for what in sorted([*left.altered, *loose]):
            raise Stop(f"{test} may change {what}, which is not captured")
        need(not t.dropped, f"{test} changes the import system")
        need(not any(t.late.values()), f"{test} starts a module while state has changed")
        both = sorted(self.late & t.late.keys() - k.loaded)
        need(
            not both or test.startswith(f"{self.own}::"),
            f"{test} and the test load {both[:1]} late",
        )
        nodes = [n for n, symbol in self.world.symbols.items() if symbol in t.entered]
        words = bad_words(self.world, nodes) | set(system_names(t.calls))
        words |= {name.rpartition(".")[2] for name in t.calls} & STOPS
        need(not words, f"{test} uses {min(words, default='')}")
        hooks = [p for p in t.touched if str(p[2]).startswith(HOOKED) and self.of_tests(p)]
        need(not hooks, f"{test} replaces {hooks[:1]} of a test module")
        self.packages(test, t.needs)
        kept = [*t.given, *left.carried]
        need(not kept or not k.outside and not left.running, f"{test} hands code to {kept[:1]}")
        during = [p for _, p in left.during]
        for p in [*left.places, *t.unrestored, *during, *t.bound]:
            need(p not in k.places, f"{test} can leave another {p[2] or p[1]}")
        for function in k.functions:
            need(not left.affects(function, {}), f"{test} may change what {function} uses")

    def of_tests(self, p):
        """The place belongs to a collected file."""
        nodes = {tree: path for path, tree in self.world.trees.items()}
        path = nodes.get(p[1]) if p[0] == "var" else str(p[1]).partition("::")[0]
        return path is None or path in self.part["collected"]

    def packages(self, test, needs):
        """Section 9 asks this of other files. The proof itself looked at its own file."""
        extra = needs.keys() - self.needs - ALLOWED
        good = not extra or test.partition("::")[0] == self.own
        need(good, f"{test} uses {min(extra, default='')}, which the proof does not")

    # Imports ----------------------------------------------------------------------------------

    def imported(self, m, fresh):
        """What each file does to the others while it is imported."""
        self.cycles(m)
        for path in self.part["collected"]:
            names = m.modules[m.paths[path]].names
            odd = {"pytest_plugins", "pytest_generate_tests", "__getattr__"} & names.keys()
            need(not odd, f"hooks of {path}")
            spaces = [names, *(v.names for v in names.values() if isinstance(v, Class))]
            for name, v in ((n, v) for space in spaces for n, v in space.items()):
                need(not answers(m, v), f"the runner asks {name} in {path} for attributes")
            if path not in self.loaded:
                hooks = [n for n in names if n.startswith("pytest_")]
                early = path.endswith("conftest.py") and hooks
                early = early or path.endswith("__init__.py") and HOOKS & names.keys()
                need(not early, f"{path} has hooks of the runner")
        extra = m.distributions.keys() - self.needs - ALLOWED
        need(not extra, f"the collection uses {min(extra, default='')}, which the proof does not")
        need(not m.shadowed, f"{min(m.shadowed, default='')} replaces a name of its package")
        for dotted, module in m.modules.items():
            above, _, leaf = dotted.rpartition(".")
            if above in m.modules and module.path:
                where = "var", m.modules[above].node, leaf
                late = module.path in fresh and where in self.k.places
                early = where in m.absent and not nested(m, module.path, m.modules[above].path)
                need(not late and not early, f"{module.path} binds {leaf} in its package")
        for top in fresh:
            calls = m.calls.get(top, {})
            words = opening_words(self.world, self.world.trees[top]) | set(system_names(calls))
            words |= {name.rpartition(".")[2] for name in calls} & STOPS
            words |= {n for n in calls if n.startswith(("sys.path", "sys.modules", "builtins."))}
            need(not words, f"the import of {top} uses {min(words, default='')}")
            need(top not in m.kept or not self.k.outside, f"{top} gives code to {m.kept.get(top)}")
        nodes = [n for n, symbol in self.world.symbols.items() if symbol in m.entered]
        words = bad_words(self.world, [n for n in nodes if self.path_of(n) in fresh])
        need(not words, f"the collection uses {min(words, default='')}")
        for top, names in m.changed.items():
            raise Stop(f"the import of {top} may change {min(names)}")
        for (top, owner), places in m.wrote.items():
            if not chained(m, top, owner):
                for p in places:
                    self.foreign(m, top, owner, p, fresh)

    def path_of(self, node):
        return self.world.symbols[node].partition("::")[0]

    def foreign(self, m, top, owner, p, fresh):
        """One module writes a place of another one."""
        where = f"the import of {top} writes {p[2] or p[1]} of {owner or 'the library'}"
        need(p[0] != "object" and p not in self.k.places, where)
        need(top not in fresh or owner not in self.loaded, where)
        need(owner not in self.part["collected"], where)
        for test in self.why:
            if test.partition("::")[0] == top:
                continue  # its names already belong to the state after this import
            need(all(p not in s.mentions for s in self.revision.names(self.meter, test)), where)
        need(not outer_attribute(p) or top not in fresh, where)
        for (reader, _), read_places in m.looked.items():
            need(reader == top or p not in read_places, where)
        if outer_attribute(p):
            for function in self.k.functions:
                left = avoid_check_share.Left()
                left.places[p] = True
                need(not left.affects(function, {}), where)

    def cycles(self, m):
        """Every import cycle has a package above all of its other members."""
        links = {path: set(found) for path, found in m.links.items()}
        for path in m.paths:
            for folder in PurePosixPath(path).parents:
                above = str(folder / "__init__.py")
                if above in m.paths and above != path:
                    links.setdefault(path, set()).add(above)
        reach = {path: closure(links, path) for path in m.paths}
        for path in m.paths:
            ring = {other for other in reach[path] if path in reach[other]} | {path}
            if len(ring) > 1:
                heads = [p for p in ring if p.endswith("__init__.py")]
                good = any(
                    all(p == h or p.startswith(h.removesuffix("__init__.py")) for p in ring)
                    for h in heads
                )
                need(good, f"an import cycle without a package above it: {min(ring)}")

    # The record -------------------------------------------------------------------------------

    def compare(self, collection):
        """Every relevant write has a name in the record, and every name in it has a write."""
        rows = {row["path"]: row for row in self.part["neighbors"]}
        written = {path: set() for path in rows}
        for test, t in self.traces.items():
            path = test.partition("::")[0]
            relevant = [p for p in t.touched if p in self.k.places]
            for p in relevant:
                names = t.words.get(p) or set()
                need(path in rows, f"{test} has to restore {p[2]} in a file of the proof")
                near = {x for x in t.writers.get(p, ()) if x.endswith("conftest.py")}
                need(not near & self.loaded, f"a loaded conftest.py has to restore {p[2]}")
                need(names, f"{test} writes something without a name")
                refuse(
                    not names & set(rows[path]["restored"]),
                    f"{test} writes {min(names)}, and the record does not name it",
                )
            if path in rows:
                written[path] |= {w for p in relevant for w in t.words.get(p, ())}
        for path, row in rows.items():
            for word in row["restored"]:
                if word not in written[path]:
                    self.proven(path, word)

    def proven(self, path, word):
        """A name of the record that K does not need: the place still has to come back."""
        hit = False
        for test in self.revision.tests(self.meter, path) if self.is_test(path) else ():
            first = self.revision.trace(self.meter, test, set(self.k.places), self.k.loaded)
            places = {p for p in first.touched if p[2] == word or word in first.words.get(p, ())}
            if places:
                hit, wanted = True, places | set(self.k.places)
                t = self.revision.trace(self.meter, test, wanted, self.k.loaded)
                left = places & (t.left.places.keys() | t.unrestored.keys())
                refuse(left, f"{test} does not put {word} back")
        refuse(not hit, f"nothing in {path} writes {word}")

    def is_test(self, path):
        return fits(path, self.part["patterns"])


def place(path):
    """The place of a module without its suffix. A package is the place of its folder."""
    return path.removesuffix(".py").removesuffix("__init__").rstrip("/")


def fits(path, patterns):
    return any(fnmatchcase(posixpath.basename(path), p) for p in patterns)


def closure(links, start):
    found, stack = set(), [start]
    while stack:
        for path in links.get(stack.pop(), ()):
            if path not in found:
                found.add(path)
                stack.append(path)
    return found


def nested(m, path, above):
    """The start of `above` is what started `path` first."""
    return any(path == s[2] and above in s[3] for s in m.spans)


def chained(m, top, owner):
    """Any import of either file runs the package first, which then runs the other file."""
    if top is None or owner is None:
        return False
    for package, inner in ((owner, top), (top, owner)):
        folder = package.removesuffix("__init__.py")
        if package != folder and inner.startswith(folder) and nested(m, inner, package):
            return True
    return False
