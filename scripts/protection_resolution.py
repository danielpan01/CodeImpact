"""Propose which inherited protections a checked avoidance proof may lift.

The rules are in datasets/protection-resolution-v1/CONTRACT.md. A test is eligible when an older
study kept it for nothing but the runner configuration, when every stop of that study's policy is
settled in both revisions, and when both proof methods show that it finishes without the change.
Nothing here receives a label, a project or a case name. A proposal has no effect of its own:
`protection_check.py` derives the facts again.
"""

import ast
import configparser
import re
import tomllib
from collections.abc import Iterable, Iterator, Mapping
from fnmatch import fnmatchcase
from itertools import product
from pathlib import PurePosixPath
from typing import Any, NamedTuple

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import operation_arms, runner_settings
from scripts import safeconfig_policy as policy
from scripts.lifecycle_ir import LIMITS
from scripts.operation_record import digest
from scripts.scope_companion import Blocked

Files = Mapping[str, str]
Row = dict[str, Any]

SIDES = operation_arms.SIDES
STUDIES = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")
CONFIGURATION = "runner configuration"
REFUSED = "withdrawal refused"
BARRIER = "Unverified test runner configuration"
# The first category with one of its words in the reason counts.
WORDS = {
    "imports": ("import", "External test dependency", "Competing provider"),
    "ambiguous binding": ("binding", "singleton", "one-sided"),
    "dynamic behavior": ("Dynamic", "external stream", "Nonliteral", "annotation"),
    "unmatched change": (
        "Unmatched",
        "unmatched",
        "Changed signature",
        "Independent source change",
    ),
}
DELIVERY = ("callback", "deferred", "enclosure", "Wrapper", "delivery")
# The proofs follow a run without options, so none of these may be set.
ALTERING = (
    "--import-mode",
    "pythonpath",
    "-p",
    "asyncio_mode",
    "asyncio_default_fixture_loop_scope",
    "asyncio_default_test_loop_scope",
)
# Text that starts pytest in another way than the settings say, wherever a root file holds it.
STARTING = re.compile(
    r"PYTEST_|PYTHONPATH|--(?:import-mode|rootdir|confcutdir|override-ini|pyargs|cov)|(?<![\w-])-[pco]"
    r"|(?i:\b(?:tox|nox|poe|taskipy|pixi)\b|testenv|hatch\.envs?\b|pdm\.scripts)"
)
# Older versions of pytest call functions with these names around a module or a class.
NOSE = frozenset(("setup", "teardown", "setup_package", "teardown_package"))
UNPAIRED = frozenset(("conftest.py", "setup.py", "__init__.py"))
FIXTURE = frozenset(("scope", "name", "params", "ids"))
SETTLED, OPEN, LATER = "settled", "open", "not reached"
# The earlier proofs assume both of these. A withdrawal here has to show them.
STANDING = ("other test modules", "collected files")


class Stop(NamedTuple):
    """One place where the older policy would have stopped, and the rule that may settle it."""

    side: str
    rule: str  # text, extension, binding, or empty when nothing settles it
    path: str
    reason: str
    deferred: bool = False  # Every word of this file stands inside the body of a function.


# Reasons of the older studies


def categorize(study: str, kind: str, reason: str) -> str:
    if (study, kind) == ("safe-runner", "configuration"):
        return CONFIGURATION
    if (study, kind, reason) == ("lifecycle", "dependencies", BARRIER):
        return CONFIGURATION
    if "limit" in reason.lower():
        return "resource exhaustion"
    if (study, kind) == ("lifecycle", "driver"):
        return "collection"
    if "fixture" in reason.lower():
        return "fixtures"
    if any(word in reason for word in DELIVERY):
        return "callbacks"
    for name, words in WORDS.items():
        if any(word in reason for word in words):
            return name
    return "unclassified"


def revision(reason: str) -> str:
    """The revisions that a reason names. Most older studies did not say."""
    if reason.startswith("pair"):
        return "base and head"
    return " and ".join(side for side in SIDES if re.search(rf"(^|; ){side}: ", reason))


def protections(levels: Mapping[str, Row], test: str) -> list[list[str]]:
    """Every inherited reason to keep the test: study, kind, reason, revision and category."""
    require(levels.keys() <= set(STUDIES), "Unknown study")
    found: list[list[str]] = []

    def add(study: str, kind: str, reason: str, category: str) -> None:
        row = [study, kind, reason, revision(reason), category]
        if row not in found:
            found.append(row)

    for name in STUDIES:
        level = levels.get(name, {})
        for study, key in ((name, "decisions"), ("lifecycle", "lifecycle")):
            row = (level.get(key) or {}).get(test)
            if row is None:
                continue
            if row["action"] == "retain":
                kind, reason = row["kind"], row["reason"]
                add(study, kind, reason, categorize(study, kind, reason))
            elif row["action"] == "restore":
                add(study, row["kind"], row["reason"], REFUSED)
        if test in (level.get("vetoes") or ()):
            add(name, "veto", "withdrawal refused", REFUSED)
        for reference, sid in level.get("prior_exclusions") or ():
            if sid == test:
                add(name, "prior exclusion", str(reference), REFUSED)
    return found


# Stops of the older policy


def bodies(tree: ast.AST) -> set[int]:
    """Nodes that run only when somebody calls a function."""
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            found |= {id(inner) for part in node.body for inner in ast.walk(part)}
    return found


def spoken(node: ast.AST) -> Iterator[str]:
    """Names and constants of one node, as the older policy reads them."""
    return (value for _, value in ast.iter_fields(node) if isinstance(value, str))


def stopping(word: str) -> bool:
    return (
        word.startswith(("pytest_", "collect_ignore"))
        or "PYTEST_" in word
        or word in policy.RUNNER_MUTATION
        or word == "modules"
    )


def plain(text: str) -> bool:
    """Does this conftest.py only import and define functions and ordinary fixtures?"""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return False
    if any(stopping(word) for node in ast.walk(tree) for word in spoken(node)):
        return False
    makers, bound = set(), []
    for i, node in enumerate(tree.body):
        if isinstance(node, ast.Import | ast.ImportFrom):
            names = {a.asname or a.name.partition(".")[0]: a.name for a in node.names}
            if "*" in names:
                return False
            bound += names
            if isinstance(node, ast.Import) and names.get("pytest") == "pytest":
                makers.add("pytest.fixture")
            if isinstance(node, ast.ImportFrom) and (node.module, node.level) == ("pytest", 0):
                makers |= {"fixture"} if names.get("fixture") == "fixture" else set()
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            bound.append(node.name)
        elif not (
            i == 0
            and isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            return False
    if any(bound.count(name) > 1 for name in ("pytest", "fixture")):
        return False
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)]
    return all(ordinary(node, makers) for node in functions)


def ordinary(node: ast.FunctionDef | ast.AsyncFunctionDef, makers: set[str]) -> bool:
    """A function without other decorators, and nothing eager but constants and names."""
    args = node.args
    eager = [*args.defaults, *args.kw_defaults, node.returns]
    every = [*args.posonlyargs, *args.args, *args.kwonlyargs, args.vararg, args.kwarg]
    eager += [arg.annotation for arg in every if arg is not None]
    if any(part is not None and not isinstance(part, ast.Constant | ast.Name) for part in eager):
        return False
    if not node.decorator_list:
        return True
    maker = node.decorator_list[0]
    if isinstance(maker, ast.Call):
        words = {k.arg for k in maker.keywords}
        if maker.args or not words <= FIXTURE or not all(constant(k.value) for k in maker.keywords):
            return False
        maker = maker.func
    return len(node.decorator_list) == 1 and ast.unparse(maker) in makers


def constant(node: ast.AST) -> bool:
    if isinstance(node, ast.List | ast.Tuple):
        return all(map(constant, node.elts))
    return isinstance(node, ast.Constant)


def attempt(side: str, rule: str, path: str, step: Any, *args: Any) -> Iterator[Stop]:
    """One step of the older policy. Its refusal is a stop."""
    try:
        step(*args)
    except policy.DECLINE as error:
        reason = str(error) if isinstance(error, Blocked) else "Malformed runner evidence"
        yield Stop(side, rule, path, reason)


def words(side: str, path: str, tree: ast.Module, collected: bool) -> Iterator[Stop]:
    """Every word of one file that stops the older policy, as one stop at its first line."""
    inner, sites, seen = bodies(tree), [], set()
    for node in ast.walk(tree):
        for word in spoken(node):
            seen |= {word} & {"pytest", "main"}
            extra = collected and word in ("setattr", "delattr")
            if stopping(word) or extra or len(seen) == 2:
                sites.append(node)
    if sites:
        line = getattr(sites[0], "lineno", None)
        reason = f"Unverified runner binding at {path}:{line}"
        # After `pytest` and `main` met, their places are unknown, so nothing is deferred.
        deferred = len(seen) < 2 and all(id(node) in inner for node in sites)
        yield Stop(side, "binding", path, reason, deferred)


def hooks(side: str, files: Files) -> Iterator[Stop]:
    """Runner extensions, dynamic words and collection code of every captured file."""
    collected = {path for path in files if is_test_file(path)}
    above = {str(d / "__init__.py") for p in collected for d in PurePosixPath(p).parents}
    for path in sorted(files):
        place = PurePosixPath(path)
        if place.name == "conftest.py":
            yield Stop(side, "extension", path, f"Unverified runner extension at {path}")
        elif place.name in ("pytest.py", "_pytest.py") or {"pytest", "_pytest"} & {*place.parts}:
            yield Stop(side, "", path, f"Unverified runner extension at {path}")
        try:
            tree = ast.parse(files[path])
        except policy.DECLINE:
            yield Stop(side, "", path, "Malformed runner evidence")
            continue
        module = path in collected or path in above
        if module or place.name == "conftest.py":
            for node in ast.walk(tree):
                if isinstance(node, ast.alias) and node.name == "*":
                    reason = f"Unknown test namespace at {path}:{node.lineno}"
                    yield Stop(side, "", path, reason)
            yield from attempt(side, "", path, policy._interference, path, tree)
        for stop in words(side, path, tree, module):
            fixed = module or place.name == "conftest.py" or "/" not in path
            yield stop._replace(rule="" if fixed else "binding")


def stops(side: str, files: Files, given: Row) -> Iterator[Stop]:
    """Everything in one revision that the older policy refuses, not only its first problem."""
    if len(files) > LIMITS["files"] or sum(map(len, files.values())) > LIMITS["chars"]:
        yield Stop(side, "", "", "Runner source limit")
    extra = {p: t for p, t in given["texts"].items() if not p.endswith(".py")}
    if len(extra) > 16:
        yield Stop(side, "", "", "Runner configuration count limit")
    config = {p: t for p, t in extra.items() if PurePosixPath(p).name in policy.ORDER}
    if not config.keys() <= set(policy.ORDER):
        yield Stop(side, "", "", "Nested or ambiguous configuration path")
    active: dict[str, Row] = {}
    for name in policy.ORDER:
        if name in config:
            yield from attempt(side, "text", name, read, name, config[name], active)
    if len(active) > 1:
        yield Stop(side, "text", next(iter(active)), "Competing runner configurations")
    for name, options in active.items():
        for key, record in options.items():
            yield from attempt(side, "text", name, policy._options, {key: dict(record)})
    yield from attempt(side, "", "", policy._inventory, files, config, listing(given))
    if sum(1 for text in files.values() for _ in walk(text)) > LIMITS["nodes"]:
        yield Stop(side, "", "", "Runner syntax node limit")
    yield from hooks(side, files)


def located(side: str, files: Files, given: Row, path: str) -> Iterator[Stop]:
    """Stops of the older policy that depend on the file of the test."""
    if path not in files:
        yield Stop(side, "", path, "Test path absent in revision")
    place, patterns = PurePosixPath(path), {*policy.DEFAULT}
    if not place.name.startswith("test_") and not place.name.endswith("_test.py"):
        yield Stop(side, "", path, f"Non-default Python test filename {path}")
    for name in policy.ORDER:
        try:
            options = policy._active(name, given["texts"][name]) if name in given["texts"] else None
        except policy.DECLINE:
            continue  # `stops` reports this file.
        patterns |= {*(options or {}).get("norecursedirs", {}).get("value", ())}
    for folder in filter(lambda d: d.name, place.parents):
        if folder.name == "__pycache__" or any(fnmatchcase(folder.name, p) for p in patterns):
            yield Stop(side, "", path, f"Collection excludes {folder}")


def listing(given: Row) -> Row:
    """The Git tree in the form that the older policy reads."""
    tree = given["tree"]
    return dict(receipt=dict(tree=tree, commit=dict(tree=dict(sha=tree["sha"]))))


def read(name: str, text: str, active: dict[str, Row]) -> None:
    options = policy._active(name, text)
    if options is not None:
        active[name] = options


def walk(text: str) -> Iterator[ast.AST]:
    try:
        return ast.walk(ast.parse(text))
    except (SyntaxError, ValueError, RecursionError):
        return iter(())


class Snapshot(NamedTuple):
    """What the older policy reads of one revision."""

    files: Files


def first(files: Files, given: Row | None, test: str) -> str | None:
    """The one problem that the older policy itself reports for this revision."""
    if given is None:
        return "no capture"
    texts = {p: t for p, t in given["texts"].items() if not p.endswith(".py")}
    listed = dict(
        receipt=dict(tree=given["tree"], commit=dict(tree=dict(sha=given["tree"]["sha"])))
    )
    try:
        policy._side(Snapshot(files), texts, test.partition("::")[0], listed)
    except policy.DECLINE as error:
        return str(error) if isinstance(error, Blocked) else "Malformed runner evidence"
    return None


# Obligations


def ignored(texts: Files) -> list[str]:
    """Every pattern below `norecursedirs` in the root files that can configure pytest."""
    found: list[str] = []
    for name in sorted(texts.keys() & set(policy.ORDER)):
        if name == "pyproject.toml":
            table = tomllib.loads(texts[name]).get("tool", {}).get("pytest", {})
            values = [
                part.get("norecursedirs", []) for part in (table, table.get("ini_options", {}))
            ]
        else:
            parser = configparser.RawConfigParser()
            parser.read_string(texts[name])
            sections = ("pytest", "tool:pytest")
            values = [parser.get(s, "norecursedirs", fallback="") for s in sections]
        for value in values:
            found += value.split() if isinstance(value, str) else map(str, value)
    return found


def derives(files: Files, test: str) -> bool | None:
    """Is the class of the test a plain unittest.TestCase? None when its bases do not say."""
    path, _, name = test.partition("::")
    owner = name.rpartition(".")[0]
    if not owner:
        return False
    tree = ast.parse(files[path])
    own = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner]
    if len(own) != 1:
        return None
    bases = {ast.unparse(base) for base in own[0].bases}
    known = {
        a.asname or a.name: f"{n.module}.{a.name}"
        for n in tree.body
        if isinstance(n, ast.ImportFrom)
        for a in n.names
    }
    cases = {"unittest.TestCase", "unittest.IsolatedAsyncioTestCase"}
    return bool({known.get(base, base) for base in bases} & cases)


def fits(name: str, patterns: list[str]) -> bool:
    """A prefix, or a glob when it has one of its characters, as pytest compares names."""
    globs = [p for p in patterns if any(c in p for c in "*?[")]
    return name.startswith(tuple(patterns)) or any(fnmatchcase(name, p) for p in globs)


class Screen:
    """The part of a decision that all tests of one change share."""

    def __init__(self, base: Files, head: Files, capture: Mapping[str, Row | None]):
        require(capture.keys() == set(SIDES), "Settings need both revisions")
        self.files = dict(base=base, head=head)
        self.capture = capture
        self.sources = {side: digest(dict(files)) for side, files in self.files.items()}
        self.settings: runner_settings.Settings | None = None
        self.trouble = ""
        self.known: dict[str, list[Stop]] = {}
        self.heads: dict[str, str] = {}
        try:
            given = [capture[side] for side in SIDES]
            both = [g and runner_settings.inventory(g["texts"], g["tree"]) for g in given]
            self.settings = runner_settings.compare(*both)
        except policy.DECLINE as error:
            self.trouble = f"the capture cannot be read: {error}"

    def status(self) -> tuple[str, str]:
        if self.settings is None:
            return "unreadable", self.trouble
        return self.settings.status, self.settings.reason

    def found(self, test: str) -> list[Stop]:
        """All stops of both revisions, those of the files first."""
        path = test.partition("::")[0]
        for place, step in (("", stops), (path, located)):
            if place not in self.known:
                rows: list[Stop] = []
                for side in SIDES:
                    given = self.capture[side]
                    if given is None:
                        rows += [Stop(side, "", "", "no captured configuration")] * (not place)
                    else:
                        more = (path,) if place else ()
                        rows += dict.fromkeys(step(side, self.files[side], given, *more))
                self.known[place] = rows
        return self.known[""] + self.known[path]

    def origin(self, test: str) -> str:
        """The first stop of each revision, as the older policy itself reports it."""
        path = test.partition("::")[0]
        if path not in self.heads:
            found = {s: first(self.files[s], self.capture[s], test) for s in SIDES}
            self.heads[path] = "; ".join(f"{side}: {why}" for side, why in found.items() if why)
        return self.heads[path]

    def started(self) -> list[str]:
        """What can start tests in another way than the plain command does."""
        found = []
        for side in SIDES:
            given = self.capture[side]
            assert given is not None
            for path, text in sorted(given["texts"].items()):
                hit = None if path.endswith(".py") else STARTING.search(text)
                found += [f"{side} {path}: {hit[0]}"] if hit else []
            for path in sorted(row["path"] for row in given["tree"]["tree"]):
                if fnmatchcase(PurePosixPath(path).name, "test*.txt"):
                    found.append(f"{side} {path}: a doctest file")
        return found

    def company(self, test: str) -> list[str]:
        """Other test modules of the run. Nobody follows what their tests leave behind."""
        path = test.partition("::")[0]
        found = {
            side: {p for p in self.files[side] if is_test_file(p) or self.collects(side, p)}
            for side in SIDES
        }
        return [
            f"{other} in {' and '.join(side for side in SIDES if other in found[side])}"
            for other in sorted(set().union(*found.values()) - {path})
        ]

    def patterns(self, side: str, key: str) -> list[str]:
        assert self.settings is not None
        facts = [f.value for f in self.settings.facts if (f.side, f.key) == (side, key)]
        found = [w for value in facts for w in ([value] if isinstance(value, str) else value)]
        return found or list(runner_settings.DEFAULTS[key])

    def collects(self, side: str, path: str) -> bool:
        """A pattern with a folder counts as a match, because nobody compares it."""
        name = PurePosixPath(path).name
        return any("/" in p or fnmatchcase(name, p) for p in self.patterns(side, "python_files"))

    def unproved(self, test: str, records: Iterable[Row]) -> list[str]:
        """Files that pytest runs before the test although a proof did not follow them."""
        path = PurePosixPath(test.partition("::")[0])
        above = {str(folder / "__init__.py") for folder in path.parents}
        return sorted(
            {
                f"{side}: {other}"
                for side in SIDES
                for other in self.files[side]
                if other in above or PurePosixPath(other).name == "conftest.py"
                for record in records
                if other not in record[side]["loaded"]
            }
        )

    def hidden(self, test: str) -> list[str]:
        """Functions around the test that only some versions of pytest call."""
        path = PurePosixPath(test.partition("::")[0])
        near = {str(path), *(str(folder / "__init__.py") for folder in path.parents)}
        return [
            f"{side} {other}: {node.name}"
            for side in SIDES
            for other, text in sorted(self.files[side].items())
            if other in near or PurePosixPath(other).name == "conftest.py"
            for node in walk(text)
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name in NOSE
        ]

    def twins(self, records: Iterable[Row]) -> list[str]:
        """Loaded files whose module name can belong to another captured file."""
        found = set()
        for record, side in product(records, SIDES):
            for one, two in product(record[side]["loaded"], self.files[side]):
                short, long = sorted((one, two), key=len)
                if short not in UNPAIRED and long.endswith("/" + short):
                    found.add(f"{side}: {short} and {long}")
        return sorted(found)

    def names(self, test: str) -> list[str]:
        """Why the settings of a revision may not collect the test."""
        assert self.settings is not None
        path, _, name = test.partition("::")
        *owner, function = name.split(".")
        why = []
        for side in SIDES:
            keys = ("python_files", "python_classes", "python_functions")
            value = {key: self.patterns(side, key) for key in keys}
            given = self.capture[side]
            assert given is not None
            skipped = ignored(given["texts"])
            folders = [folder.name for folder in PurePosixPath(path).parents]
            if any("/" in p or fnmatchcase(f, p) for p in skipped for f in folders):
                why.append(f"{side}: norecursedirs may leave the folder out")
            if any("/" in pattern for pattern in value["python_files"]):
                why.append(f"{side}: a file pattern with a folder")
            elif not any(fnmatchcase(PurePosixPath(path).name, p) for p in value["python_files"]):
                why.append(f"{side}: the file has another name")
            case = derives(self.files[side], test) if path in self.files[side] else None
            if case is None or len(owner) > 1:
                why.append(f"{side}: the class of the test is not known")
            elif case:
                if not function.startswith("test"):
                    why.append(f"{side}: the method has another name")
            elif not fits(function, value["python_functions"]):
                why.append(f"{side}: the function has another name")
            elif owner and not fits(owner[0], value["python_classes"]):
                why.append(f"{side}: the class has another name")
        return why

    def static(self, levels: Mapping[str, Row], test: str) -> tuple[list[list[str]], list[Row]]:
        """Protections, and every obligation that needs no proof."""
        rows = protections(levels, test)
        out: list[Any] = []

        def add(name: str, wrong: str, good: str) -> None:
            out.append([name, OPEN if wrong else SETTLED, wrong or good])

        other = sorted({row[-1] for row in rows if row[-1] != CONFIGURATION})
        wrong = f"also kept for: {', '.join(other)}" if other else ""
        add("protection reasons", wrong if rows else "nothing protects the test", CONFIGURATION)
        status, reason = self.status()
        add("settings", "" if status == "supported" else f"{status}: {reason}", reason)
        if status == "supported":
            assert self.settings is not None
            keys = sorted({f.key for f in self.settings.facts if f.key in ALTERING})
            add("honored settings", ", ".join(keys), "no setting changes how a test starts")
            add("start options", "; ".join(self.started()), "no root file gives other options")
            add("test names", "; ".join(self.names(test)), "the settings collect the test")
            add("hidden setup", ", ".join(self.hidden(test)), "no function has such a name")
            other = self.company(test)
            more = f" and {len(other) - 1} more" if len(other) > 1 else ""
            add("other test modules", other[0] + more if other else "", "there is none")
        else:
            late = ("honored settings", "start options", "test names", "hidden setup")
            out += [[name, LATER, status] for name in (*late, "other test modules")]
        recorded = [row[2] for row in rows if row[:2] == ["safe-runner", "configuration"]]
        now = self.origin(test) if recorded else ""
        wrong = "" if recorded else "no study saved the place of the doubt"
        if any(reason != now for reason in recorded):
            wrong = f"the source gives: {now or 'no stop'}"
        add("provenance", wrong, now)
        out += [["stop: " + stop.reason, *self.settle(stop)] for stop in self.found(test)]
        return rows, out

    def settle(self, stop: Stop) -> tuple[str, str]:
        """Rules that need no proof. A binding still waits for the files that a record loads."""
        if stop.rule == "text":
            return SETTLED, f"{stop.side}: the settings reader understands the file"
        if stop.rule == "extension":
            good = plain(self.files[stop.side][stop.path])
            return SETTLED if good else OPEN, f"{stop.side}: " + "not " * (not good) + "plain"
        if stop.rule == "binding" and stop.deferred:
            return SETTLED, f"{stop.side}: inside functions, unless a proof loads the file"
        return OPEN, f"{stop.side}: no rule settles it"

    def decide(self, levels: Mapping[str, Row], test: str, claims: Mapping[str, Row]) -> Row:
        rows, out = self.static(levels, test)
        for name in ("sealed", "extended"):
            claim = claims.get(name)
            if claim is None:
                out.append([f"{name} proof", LATER, "nobody asked"])
                continue
            why = self.doubt(claim, test)
            out.append(
                [f"{name} proof", OPEN if why else SETTLED, why or "both revisions miss the change"]
            )
        if all(state == SETTLED for name, state, _ in out if name not in STANDING):
            records = [claims[name]["record"] for name in ("sealed", "extended")]
            loaded = {p for record in records for side in SIDES for p in record[side]["loaded"]}
            waiting = {s.path for s in self.found(test) if s.rule == "binding"}
            hit = sorted(loaded & waiting)
            out.append(["loaded files", OPEN if hit else SETTLED, ", ".join(hit) or "no such file"])
            pairs = "; ".join(self.twins(records))
            out.append(["module files", OPEN if pairs else SETTLED, pairs or "one file for each"])
            left = self.unproved(test, records)
            detail = ", ".join(left) or "both proofs ran every one"
            out.append(["collected files", OPEN if left else SETTLED, detail])
        good = all(state == SETTLED for _, state, _ in out)
        return dict(eligible=good, protections=rows, obligations=[list(row) for row in out])

    def doubt(self, claim: Row, test: str) -> str:
        """Why this claim is no accepted avoidance proof of the test, or an empty text."""
        if not claim.get("record"):
            return ": ".join(claim["open"][0]) if claim.get("open") else "no claim"
        record = claim["record"]
        if record["claim"] != "avoid":
            return f"a {record['claim']} proof"
        if "refused" in claim:
            return f"refused: {claim['refused']}"
        if claim["open"]:
            return ": ".join(claim["open"][0])
        if record["test"] != test:
            return "a proof of another test"
        wrong = [side for side in SIDES if record[side]["source"] != self.sources[side]]
        if wrong:
            return f"a proof about other files in {' and '.join(wrong)}"
        assert self.settings is not None or self.trouble
        given = {str(detail).partition(".")[0] for _, detail in record["assumptions"]}
        own = sorted(given & self.settings.names) if self.settings else []
        return f"the project may provide {own[0]} itself" if own else ""


def decide(
    base: Files,
    head: Files,
    capture: Mapping[str, Row | None],
    levels: Mapping[str, Row],
    test: str,
    claims: Mapping[str, Row],
) -> Row:
    """Protections, obligations and eligibility of one unchanged test."""
    return Screen(base, head, capture).decide(levels, test, claims)
