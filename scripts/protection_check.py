"""Check from the raw inputs alone that a proof may answer an old doubt about the runner.

The rules are in datasets/protection-resolution-v1/CONTRACT.md. This is the second implementation.
It takes no verdict from the producer and may accept less than the contract allows, never more.
"""

import ast
import hashlib
import json
import re
import tomllib
import warnings
from fnmatch import fnmatchcase
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import blob_hash
from scripts import avoid_check, metaclass_avoid_check
from scripts.operation_record import digest
from scripts.protection_check_settings import Open, Wrong, need, plain, read

SIDES = ("base", "head")
STUDIES = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")
LEVEL = {"decisions", "lifecycle", "vetoes", "prior_exclusions"}
DOUBT = "Unverified test runner configuration"

# The older policy, read from scripts/safeconfig_policy.py and written again.
ROOT = ("pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")
FILES, CHARACTERS, NODES, EXTRA, ENTRIES = 32, 150_000, 30_000, 16, 20_000
IGNORED = ("*.egg", ".*", "_darcs", "build", "CVS", "dist", "node_modules", "venv", "{arch}")
WORDS = {"pluginmanager", "pluggy", "pytest11", "__test__", "__dict__", "__getattr__", "globals"}
WORDS |= {"locals", "vars", "__import__", "importlib", "monkeypatch", "modules"}
STARTS = {"setup_module", "setUpModule", "setup_class", "setUpClass", "setup_method", "setUp"}
STARTS |= {"setup_function", "asyncSetUp"}
ENDS = {"exit", "_exit", "quit", "skip", "xfail", "fail", "setattr", "delattr"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
OLDER = {"setup", "teardown", "setup_package", "teardown_package"}
OWN = {"conftest.py", "setup.py", "__init__.py"}  # Files of the root folder with a fixed task.
FIXTURE = {"scope", "name", "params", "ids"}


class Stopped(Exception):
    """The first problem that the older policy reported about the text of a file."""


def check(base, head, capture, levels, test, claims, *, quiet=False):
    """None confirms the withdrawal. Otherwise one string says what keeps the test.

    Only for a diagnostic arm: `quiet=True` leaves out the rules about other files of the same run.
    """
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            confirm(dict(base=base, head=head), capture, levels, test, claims, quiet is True)
    except Wrong as error:
        return f"refused: {error}"
    except Open as error:
        return f"undecided: {error}"
    except Exception as error:
        return f"undecided: the check stopped with {type(error).__name__}"
    return None


def refuse(condition, message):
    if condition:
        raise Wrong(message)


def shaped(value, what):
    """A mapping with text as keys."""
    good = isinstance(value, dict) and all(isinstance(key, str) for key in value)
    need(good, f"{what} is no mapping by name")
    return value


def confirm(sources, capture, levels, test, claims, quiet):
    for side, files in sources.items():
        texts = shaped(files, side).values()
        need(files and all(isinstance(text, str) for text in texts), f"{side} holds no sources")
    need(isinstance(test, str), "the test has no id")
    path, _, name = test.partition("::")
    need(path and all(part.isidentifier() for part in name.split(".")), "the id names no test")
    saved = older(levels, test)
    records = proofs(sources, test, claims)
    need(shaped(capture, "capture").keys() == set(SIDES), "the capture needs both revisions")
    trees = {side: inventory(sources[side], capture[side], side) for side in SIDES}
    parsed = {side: parse(sources[side]) for side in SIDES}
    stops(sources, parsed, capture, path, records, saved)
    settled = [read(capture[side]["texts"], *trees[side]) for side in SIDES]
    changed = [k for k in sorted(settled[0].facts | settled[1].facts) if differs(settled, k)]
    refuse(changed, f"the revisions differ in {', '.join(changed)}")
    for side, settings in zip(SIDES, settled, strict=True):
        collected(parsed[side][path], path, name.split("."), settings)
        loaded = [record[side]["loaded"] for record in records]
        hidden(parsed[side], path, sorted({name for names in loaded for name in names}))
        if not quiet:
            alone(sources[side], path, settings, loaded)
        outside(records, settings.names)
    again(sources, records)


def differs(settled, key):
    return settled[0].facts.get(key) != settled[1].facts.get(key)


# Section 3. Reasons of older studies


def older(levels, test):
    """The saved reason of `safe-runner`, when every protection is about the runner."""
    need(shaped(levels, "levels").keys() == set(STUDIES), "the older studies are not the known six")
    saved, held = None, 0
    for name in STUDIES:
        level = shaped(levels[name], name)
        need(level.keys() <= LEVEL, f"{name} has an unknown key")
        for study, key in ((name, "decisions"), ("lifecycle", "lifecycle")):
            rows = shaped(level.get(key, {}), f"{key} of {name}")
            if test in rows and retained(study, rows[test]):
                held += 1
                saved = rows[test]["reason"] if study == "safe-runner" else saved
        vetoes, prior = level.get("vetoes", []), level.get("prior_exclusions", [])
        need(isinstance(vetoes, (list, dict)), f"the vetoes of {name} are no list")
        need(isinstance(prior, list), f"the prior exclusions of {name} are no list")
        need(all(isinstance(p, (list, tuple)) and len(p) == 2 for p in prior), f"{name}: no pair")
        refuse(test in vetoes, f"{name} has a veto")
        refuse(any(test == sid for _, sid in prior), f"{name} has a prior exclusion")
    need(held, "no older study kept the test")
    need(saved is not None, "safe-runner saved no reason about the runner")
    return saved


def retained(study, row):
    """Whether this row is a doubt about the runner. Any other protection ends the check."""
    action, kind, reason = (shaped(row, study).get(key) for key in ("action", "kind", "reason"))
    if action in ("remove", "exclude"):
        return False
    refuse(action == "restore", f"{study} refused to withdraw the test")
    need(action == "retain", f"{study} has the action {action}")
    need(isinstance(kind, str) and isinstance(reason, str), f"{study} gives no reason")
    about = (study, kind) == ("safe-runner", "configuration")
    about |= (study, kind, reason) == ("lifecycle", "dependencies", DOUBT)
    refuse(not about, f"{study} kept the test for another reason: {kind}: {reason}")
    return True


# Section 6. The proof


def proofs(sources, test, claims):
    """Both records as plain data, before a checker sees them."""
    need(shaped(claims, "claims").keys() == {"sealed", "extended"}, "the claims are not the two")
    found = []
    for name in ("sealed", "extended"):
        claim = shaped(claims[name], name)
        refuse("refused" in claim, f"a checker did not confirm the {name} claim")
        need(claim.keys() == {"record", "open"}, f"the {name} claim has another shape")
        refuse(claim["open"] != [], f"the {name} claim has an open obligation")
        refuse(claim["record"] is None, f"the {name} claim has no record")
        record = json.loads(json.dumps(shaped(claim["record"], f"the {name} record")))
        fits = record.get("claim") == "avoid" and record.get("test") == test
        refuse(not fits, f"the {name} record is no avoidance proof of this test")
        for side in SIDES:
            row = shaped(record.get(side), f"{side} of the {name} record")
            refuse(row.get("source") != digest(sources[side]), f"{name} is about another {side}")
            need(isinstance(row.get("loaded"), list), f"{name} lists no modules")
        found.append(record)
    return found


def again(sources, records):
    checks = (("milestone 96", avoid_check), ("milestone 98", metaclass_avoid_check))
    for (name, checker), record in zip(checks, records, strict=True):
        answer = checker.check(sources["base"], sources["head"], record)
        if answer is not None:
            kind = Open if str(answer).startswith("undecided") else Wrong
            raise kind(f"the checker of {name} says {answer}")


def outside(records, names):
    """No outside name that a proof leans on may be one that the project provides."""
    for record in records:
        need(isinstance(record.get("assumptions"), list), "a record lists no assumptions")
        for _, detail in record["assumptions"]:
            top = plain(detail.partition(".")[0])
            need(top not in names, f"the project may provide {top} itself")


def hidden(trees, path, loaded):
    """No start that only older runners know, and one possible file for every loaded module."""
    above = PurePosixPath(path).parents
    for other in sorted(trees):
        source = PurePosixPath(other)
        early = source.name == "__init__.py" and source.parent in above
        if early or source.name == "conftest.py" or other == path:
            for node in ast.walk(trees[other]):
                name = getattr(node, "asname", None) or getattr(node, "name", None)
                if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
                    name = node.id
                need(name not in OLDER, f"{other} binds {name}, which older runners call")
        for name in loaded:
            short, long = sorted((dotted(name), dotted(other)), key=len)
            counts = name != other and (name if dotted(name) == short else other) not in OWN
            need(
                not counts or not f"/{long}".endswith(f"/{short}"),
                f"{name} has a second file {other}",
            )


def dotted(path):
    """The place of a module without its suffix. A package is the place of its folder."""
    return path.removesuffix(".py").removesuffix("__init__").rstrip("/")


def alone(files, path, settings, loaded):
    """No other file may act in the same run before the test, unless both proofs ran it."""
    above = PurePosixPath(path).parents
    for other in sorted(files):
        source = PurePosixPath(other)
        found = any(fnmatchcase(source.name, p) for p in settings.naming["python_files"])
        another = other != path and (found or is_test_file(other))
        need(not another, f"{other} is another test module")
        early = source.name == "__init__.py" and source.parent in above
        if early or source.name == "conftest.py":
            need(all(other in paths for paths in loaded), f"a proof did not run {other}")


# Section 4. Every stop of the older policy


def inventory(files, given, side):
    """Every path of a complete tree, with all text checked against its blob."""
    need(given is not None, f"{side} has no capture")
    need(shaped(given, side).keys() == {"texts", "tree"}, f"the capture of {side} is unknown")
    texts, tree = shaped(given["texts"], "texts"), shaped(given["tree"], "tree")
    rows = tree.get("tree")
    need(tree.get("truncated") is False and isinstance(rows, list), f"{side} has no complete tree")
    need(len(rows) <= ENTRIES, f"the tree of {side} is too large")
    folders, blobs = {}, {}
    for row in rows:
        path, sha = (shaped(row, "a tree entry").get(key) for key in ("path", "sha"))
        need(isinstance(path, str) and isinstance(sha, str), "a tree entry is unknown")
    for row in sorted(rows, key=lambda r: (r["path"], repr(sorted(r.items())))):
        path = row["path"]
        need(str(PurePosixPath(path)) == path and path[0] != "/", f"{path} is no plain path")
        need(".." not in PurePosixPath(path).parts, f"{path} is no plain path")
        refuse(path in folders or path in blobs, f"the tree repeats {path}")
        kind, name = (row.get("mode"), row.get("type")), PurePosixPath(path).name
        need(not fnmatchcase(name, "test*.txt"), f"{path} runs as a doctest")
        if kind == ("040000", "tree"):
            need(name not in ROOT and not name.endswith(".py"), f"{path} is a folder")
            folders[path] = row
            continue
        need(kind in (("100644", "blob"), ("100755", "blob")), f"{path} has another Git mode")
        need("/bin/activate" not in "/" + path.lower(), "the tree may hold an environment")
        need(name not in ROOT or path in texts, f"{path} has no captured text")
        need(not path.endswith(".py") or path in files, f"{path} has no captured text")
        blobs[path] = row
    for path, text in [*sorted(files.items()), *sorted(texts.items())]:
        raw, row = text.encode(), blobs.get(path)
        fits = row and row.get("size") == len(raw) and row["sha"] == blob_hash(raw)
        refuse(not fits, f"{path} does not match the tree of {side}")
    if "sha" in tree or folders:
        refuse(sealed(folders, blobs) != tree.get("sha"), f"the tree of {side} is not complete")
    parents = {str(parent) for path in blobs for parent in PurePosixPath(path).parents}
    return blobs.keys(), parents


def sealed(folders, blobs):
    """The hash of the root folder, or None when a listed folder has another hash."""
    kids = {folder: [] for folder in ("", *folders)}
    for path, row in [*folders.items(), *blobs.items()]:
        folder, _, name = path.rpartition("/")
        refuse(folder not in kids, f"the tree has no folder {folder}")
        kids[folder].append((name, path in folders, row["sha"]))
    found = {}
    for folder, rows in kids.items():
        raw = b""
        for name, inner, sha in sorted(rows, key=lambda r: (r[0] + "/" * r[1]).encode()):
            mode = "40000" if inner else blobs[f"{folder}/{name}".lstrip("/")]["mode"]
            raw += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
        found[folder] = hashlib.sha1(f"tree {len(raw)}\0".encode() + raw).hexdigest()
    good = all(row["sha"] == found[path] for path, row in folders.items())
    return found[""] if good else None


def parse(files):
    """The syntax of one revision within the limits of the older policy."""
    need(len(files) <= FILES, "the older policy has a limit of files")
    need(sum(map(len, files.values())) <= CHARACTERS, "the older policy has a limit of characters")
    trees = {}
    for path in sorted(files):
        try:
            trees[path] = ast.parse(files[path])
        except (SyntaxError, ValueError):
            raise Open(f"{path} does not parse") from None
    nodes = sum(1 for tree in trees.values() for _ in ast.walk(tree))
    need(nodes <= NODES, "the older policy has a limit of nodes")
    return trees


def stops(sources, parsed, capture, path, records, saved):
    """Settle every stop, and derive the saved reason again from the first one of each side."""
    loaded = {name for record in records for side in SIDES for name in record[side]["loaded"]}
    reasons = []
    for side in SIDES:
        texts = capture[side]["texts"]
        extra = [name for name in texts if "/" in name or not name.endswith(".py")]
        need(len(extra) <= EXTRA, "the older policy has a limit of captured files")
        for name in extra:
            need("/" not in name or PurePosixPath(name).name not in ROOT, f"{name} is nested")
        need(path in sources[side], f"{path} is not in {side}")
        first = wording(texts)
        later = extensions(sides=parsed, side=side, loaded=loaded)
        if first or later:
            reasons.append(f"{side}: {first or later[0]}")
        placed(path, IGNORED)
    refuse("; ".join(reasons) != saved, "the saved reason does not follow from the source")


def placed(path, patterns):
    """The default runner finds the file by its name and enters each of its folders."""
    source = PurePosixPath(path)
    good = source.name.startswith("test_") or source.name.endswith("_test.py")
    need(good and source.name.endswith(".py"), f"{path} is no default test file")
    for folder in source.parts[:-1]:
        fits = folder != "__pycache__" and not any(fnmatchcase(folder, p) for p in patterns)
        need(fits, f"the runner may skip a folder of {path}")


def wording(texts):
    """The first problem of the older policy with the text of a runner file, or None."""
    active = {}
    try:
        for path in ROOT:
            if path in texts:
                options = strict(path, texts[path])
                active |= {path: options} if options is not None else {}
        if len(active) > 1:
            return "Competing runner configurations"
        for options in active.values():
            for key, (values, line) in options.items():
                if not allowed(key, values):
                    return f"Unsupported {key} at line {line}"
    except Stopped as stop:
        return str(stop)
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
        return "Malformed runner evidence"
    return None


def strict(path, text):
    """The runner section as the older policy read it: words and first line by option."""
    raw = text.encode()
    if len(raw) > 16384 or re.search(rb"[^\x20-\x7e\t\n]", raw.replace(b"\r\n", b"\n")):
        raise Stopped(f"Unsupported text or size in {path}")
    if path == "pyproject.toml":
        table = tomllib.loads(text)
        if not (table.keys() <= {"tool"} and table.get("tool", {}).keys() <= {"black"}):
            raise Stopped("Unverified pyproject settings")
        return None
    found, current, option = {}, None, None
    for number, whole in enumerate(text.splitlines(), 1):
        line = whole.strip()
        if not line or line[0] in "#;":
            continue
        header = re.fullmatch(r"\[([\w.:{}-]+)\]", line)
        if whole[0].isspace():
            if option is None:
                raise Stopped(f"Orphan continuation at line {number}")
            option[0].extend(line.split())
        elif header:
            if header[1] in found:
                raise Stopped(f"Repeated section at line {number}")
            current, option = found.setdefault(header[1], {}), None
        else:
            key, sign, value = line.partition("=")
            key = key.strip()
            fits = current is not None and sign and re.fullmatch(r"[\w.-]+", key)
            if not fits or key in current:
                raise Stopped(f"Unsupported or repeated option at line {number}")
            option = current[key] = (value.split(), number)
    own = "tool:pytest" if path == "setup.cfg" else "pytest"
    for name in found:
        lower = name.casefold()
        if "pytest" in lower and name != own or "entry_point" in lower:
            raise Stopped(f"Unsupported section [{name}] in {path}")
    return found.get(own, {} if path == "pytest.ini" else None)


def allowed(key, values):
    """The few options that the older policy accepted."""
    if key == "norecursedirs":
        plain_words = all(re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}\*?", word) for word in values)
        return 1 <= len(values) <= 16 and plain_words
    accepted = dict(log_cli=[["True"]], log_cli_level=[["DEBUG"]])
    accepted["addopts"] = [["--tb", "native", "-r", "sfxX"], ["--verbose"]]
    return values in accepted.get(key, [])


def extensions(sides, side, loaded):
    """Settle every stop in Python code. Returns their texts in the order of the older policy."""
    trees, found = sides[side], []
    tests = {path for path in trees if is_test_file(path)}
    above = {str(folder / "__init__.py") for p in tests for folder in PurePosixPath(p).parents}
    for path in sorted(trees):
        parts, collected = PurePosixPath(path).parts, path in tests | above
        named = {"pytest", "_pytest"} & {*parts, parts[-1].removesuffix(".py")}
        need(not named, f"{path} has the name of the runner")
        if parts[-1] == "conftest.py":
            found.append(f"Unverified runner extension at {path}")
            for other in SIDES:
                need(path in sides[other], f"{path} is not in both revisions")
                simple(path, sides[other][path])
        lines = bindings(path, trees[path], collected)
        if lines:
            fixed = collected or parts[-1] == "conftest.py" or len(parts) == 1
            need(not fixed, f"{path}:{lines[0]} binds a word of the runner")
            need(path not in loaded, f"{path} binds a word of the runner and the test loads it")
            found += [f"Unverified runner binding at {path}:{line}" for line in lines]
        if collected:
            interference(path, trees[path])
    return found


def bindings(path, tree, collected):
    """Lines with a word that stops the older policy. Each one has to be in a function body."""
    inside, seen, lines = set(), set(), []
    for node in ast.walk(tree):
        if isinstance(node, FUNCTIONS) and id(node) not in inside:
            inside |= {id(part) for statement in node.body for part in ast.walk(statement)}
    for node in ast.walk(tree):
        if collected and isinstance(node, ast.alias):
            need(node.name != "*", f"{path} has a star import")
        for word in (value for _, value in ast.iter_fields(node) if isinstance(value, str)):
            seen |= {word} & {"pytest", "main"}
            need(len(seen) < 2, f"{path} may start the runner")
            if stopping(word) or collected and word in ("setattr", "delattr"):
                need(id(node) in inside, f"{path}:{node.lineno} binds {word} outside a function")
                lines.append(node.lineno)
    return lines


def stopping(word):
    return word.startswith(("pytest_", "collect_ignore")) or "PYTEST_" in word or word in WORDS


def interference(path, tree):
    """Nothing may write, fail or skip while a test module is collected or set up."""
    waiting = [(tree, None)]
    while waiting:
        node, owner = waiting.pop()
        if isinstance(node, FUNCTIONS):
            waiting += [(part, owner) for part in (node.args, *node.decorator_list)]
            waiting += [(node.returns, owner)] if node.returns else []
            if node.name in STARTS:
                names = [arg.arg for arg in (*node.args.posonlyargs, *node.args.args)][:1]
                mine = names[0] if names and names[0] in ("self", "cls") else None
                waiting += [(part, mine) for part in node.body]
            continue
        where = f"{path}:{getattr(node, 'lineno', 0)}"
        if isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del)):
            target = node
            while isinstance(target, (ast.Attribute, ast.Subscript)):
                target = target.value
            own = target is node or isinstance(target, ast.Name) and target.id == owner
            need(own, f"{where} writes while tests are collected")
        call = node.func if isinstance(node, ast.Call) else None
        name = getattr(call, "id", None) or getattr(call, "attr", None)
        ends = isinstance(node, (ast.Raise, ast.Assert, ast.Lambda)) or name in ENDS
        need(not ends, f"{where} may end the collection")
        waiting += [(part, owner) for part in ast.iter_child_nodes(node)]


def simple(path, tree):
    """A `conftest.py` with nothing but a docstring, imports, functions and plain fixtures."""
    bound = []
    for node in ast.walk(tree):
        values = [value for _, value in ast.iter_fields(node)]
        words = [value for value in values if isinstance(value, str)]
        words += [v for value in values if isinstance(value, list) for v in value if type(v) is str]
        words += [part for word in words for part in word.split(".")]
        need(not any(map(stopping, words)), f"{path} has a word of the runner")
    for i, node in enumerate(tree.body):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            source = getattr(node, "module", None) if not getattr(node, "level", 0) else "."
            for alias in node.names:
                need(alias.name != "*", f"{path} has a star import")
                bound.append((alias.asname or alias.name.partition(".")[0], source, alias.name))
        elif isinstance(node, FUNCTIONS):
            bound.append((node.name, "def", None))
        else:
            text = isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            need(i == 0 and text and isinstance(node.value.value, str), f"{path} is not plain")
    known = {
        name: (source, whole)
        for name, source, whole in bound
        if [other for other, *_ in bound].count(name) == 1
    }
    for node in tree.body:
        if isinstance(node, FUNCTIONS):
            function(path, node, known)


def function(path, node, known):
    """One function of a plain `conftest.py`."""
    given = node.args
    slots = [*given.posonlyargs, *given.args, *given.kwonlyargs, given.vararg, given.kwarg]
    parts = [slot.annotation for slot in slots if slot] + [node.returns]
    parts += [*given.defaults, *given.kw_defaults]
    good = all(isinstance(part, (ast.Constant, ast.Name)) for part in parts if part)
    need(good and not getattr(node, "type_params", None), f"{path} computes a parameter")
    need(len(node.decorator_list) < 2, f"{path} has two decorators")
    for mark in node.decorator_list:
        if isinstance(mark, ast.Call):
            fits = not mark.args and all(word.arg in FIXTURE for word in mark.keywords)
            need(
                fits and all(literal(word.value) for word in mark.keywords), f"{path} is not plain"
            )
            mark = mark.func
        if isinstance(mark, ast.Name):
            fixture = known.get(mark.id) == ("pytest", "fixture")
        else:
            fixture = isinstance(mark, ast.Attribute) and mark.attr == "fixture"
            fixture = fixture and isinstance(mark.value, ast.Name)
            fixture = fixture and mark.value.id == "pytest"
            fixture = fixture and known.get("pytest") == (None, "pytest")
        need(fixture, f"{path} has another decorator")


def literal(node):
    allowed_nodes = (ast.Constant, ast.List, ast.Tuple, ast.Load)
    return all(isinstance(part, allowed_nodes) for part in ast.walk(node))


# Section 5. The names of the test


def collected(tree, path, names, settings):
    """The runner finds the file, the classes and the function under the given settings."""
    files, classes, functions = (
        settings.naming[key] for key in ("python_files", "python_classes", "python_functions")
    )
    placed(path, (*IGNORED, *settings.skipped))
    name = PurePosixPath(path).name
    need(any(fnmatchcase(name, p) for p in files), f"python_files does not match {path}")
    for owner in names[:-1]:
        fits = matches(owner, classes) or len(names) == 2 and unittest_case(tree, owner)
        need(fits, f"python_classes does not match {owner}")
    need(matches(names[-1], functions), f"python_functions does not match {names[-1]}")
    plain_case = matches(names[-1], ("test",)) or not (names[:-1] and unittest_case(tree, names[0]))
    need(plain_case, f"unittest does not match {names[-1]}")


def matches(name, patterns):
    """A prefix, or a pattern with a wildcard."""
    return any(name.startswith(p) or set(p) & set("*?[") and fnmatchcase(name, p) for p in patterns)


def unittest_case(tree, owner):
    """A top class with `unittest.TestCase` as a direct base and no other binding of a name."""
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner]
    bound, imported = [], set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bound.append(alias.asname or alias.name.partition(".")[0])
                if node in tree.body and not alias.asname and not getattr(node, "level", 0):
                    imported.add((getattr(node, "module", None), alias.name))
        elif isinstance(node, (*FUNCTIONS, ast.ClassDef)):
            bound.append(node.name)
        elif isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            bound.append(node.id)
        elif isinstance(node, (ast.Global, ast.arg)):
            bound += getattr(node, "names", None) or [node.arg]
    if len(classes) != 1 or bound.count(owner) != 1:
        return False
    bases = {ast.unparse(base) for base in classes[0].bases}
    whole = (None, "unittest") in imported and bound.count("unittest") == 1
    single = ("unittest", "TestCase") in imported and bound.count("TestCase") == 1
    return whole and "unittest.TestCase" in bases or single and "TestCase" in bases
