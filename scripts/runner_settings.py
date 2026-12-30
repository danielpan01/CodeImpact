"""Conservative reader for declarative test runner configuration. Text in, facts out.

One question is answered for two captured revisions. Do their root configuration files say the
same, fully understood things about whether a collected test runs project code? Nothing here reads
the disk, starts a runner or fills in a default for text that was not captured. The result is a
diagnostic. It never discharges an inherited veto.
"""

import ast
import builtins
import json
import re
import shlex
import tomllib
import warnings
from collections import Counter
from dataclasses import dataclass
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import blob_hash, require

# What captured text cannot show. `supported` holds under these and nothing else.
ASSUMPTIONS = dict(
    invocation="pytest starts in the repository root with at most test paths as arguments. No "
    "PYTEST_* or PYTHON* variable is set and no configuration file lies above the root.",
    version="The installed pytest and its plugins know every option they are given. For "
    "pyproject.toml that means pytest 6 or later.",
    plugins="Every plugin that matters is declared in a captured root file under a name that "
    "starts or ends with pytest. Any other one, a coverage plugin included, leaves tests alone.",
    source="Tests import the captured source and not a separately built copy. A packaging "
    "command adds no startup file and no plugin unless setup.py or its helper says so.",
    hooks="conftest.py files and pytest_plugins are Python code and belong to other checks.",
)

# Precedence shared by the pinned pytest 7.4.4 record and pytest 9. Only the first match is used.
RUNNER = (
    "pytest.toml",
    ".pytest.toml",
    "pytest.ini",
    ".pytest.ini",
    "pyproject.toml",
    "tox.ini",
    "setup.cfg",
)
SECTIONS = {
    "pytest.ini": "pytest",
    ".pytest.ini": "pytest",
    "tox.ini": "pytest",
    "setup.cfg": "tool:pytest",
}
LIMIT = 32768  # characters of one file
SPAN = 256  # lines of one TOML statement
CONTROL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\x85\u2028\u2029\ufeff]")

# Options that shape output, selection, time limits or strictness. None can start project code.
QUIET = frozenset(
    """cache_dir console_output_style doctest_encoding doctest_optionflags empty_parameter_set_mark
    faulthandler_timeout junit_duration_report junit_family junit_log_passing_tests junit_logging
    junit_suite_name log_auto_indent log_cli log_cli_date_format log_cli_format log_date_format
    log_file log_file_date_format log_file_format log_file_mode log_format markers minversion
    norecursedirs strict strict_config strict_markers strict_xfail timeout tmp_path_retention_count
    tmp_path_retention_policy verbosity_assertions verbosity_test_cases xfail_strict""".split()
)
FLAGS = frozenset(
    """-l -q -s -v -x --continue-on-collection-errors --cov-append --cov-branch --cov-reset
    --disable-pytest-warnings --disable-warnings --exitfirst --full-trace --fulltrace --no-cov
    --no-cov-on-fail --no-header --no-showlocals --no-summary --quiet --showlocals --strict
    --strict-config --strict-markers --verbose""".split()
)
VALUED = frozenset(
    """-k -m -r --capture --code-highlight --color --cov-config --cov-context --cov-fail-under
    --cov-precision --cov-report --deselect --durations --durations-min --ignore --ignore-glob
    --junit-prefix --junit-xml --junitprefix --junitxml --maxfail --show-capture --tb
    --verbosity""".split()
)
READ = frozenset("-p -W -o --import-mode --override-ini --pythonwarnings".split())

# Options with an exact meaning. The value applies when a complete inventory does not set one.
DEFAULTS = {
    "python_files": ("test_*.py", "*_test.py"),
    "python_classes": ("Test",),
    "python_functions": ("test",),
    "pythonpath": (),
    "--import-mode": ("prepend",),
}
SCOPES = frozenset("function class module package session".split())
CHOICES = {
    "--import-mode": frozenset(("prepend", "append", "importlib")),
    "-p": frozenset(("no:cacheprovider", "no:doctest", "no:warnings")),
    "asyncio_mode": frozenset(("auto", "strict")),
    "asyncio_default_fixture_loop_scope": SCOPES,
    "asyncio_default_test_loop_scope": SCOPES,
    # Any other import root can give a captured module a second name.
    "pythonpath": frozenset((".", "src")),
}
PATTERN = re.compile(r"[\w.*?\[\]!-]+")
SILENT = re.compile(
    r"(?:ignore|default|always|module|once)"
    r"(?::[^:]*(?::\s*([\w.]*)\s*(?::[^:]*(?::\s*\d*\s*)?)?)?)?"
)

# Plugins that act only on a test that asks for them, or on output.
PLUGINS = frozenset(
    "pytest-asyncio pytest-cov pytest-mock pytest-runner pytest-sugar pytest-timeout "
    "pytest-xdist".split()
)
REFUSED = {
    name: note
    for note, names in {
        "starts a fixture for every collected test": "usefixtures",
        "starts Django settings and applications": "DJANGO_SETTINGS_MODULE DJANGO_CONFIGURATION "
        "--ds --dc",
        "changes the environment that project code reads": "env env_files --envfile",
        "makes the runner format more project log records": "log_level log_cli_level "
        "log_file_level --log-level --log-cli-level --log-file-level",
        "imports project modules to find doctests": "--doctest-modules --doctest-glob",
        "spreads tests over processes": "-n -d --numprocesses --dist --tx --forked",
        "reorders tests": "--random-order --random-order-bucket --random-order-seed "
        "--randomly-seed",
        "changes which roots or conftest files apply": "-c --config-file --rootdir --confcutdir "
        "--noconftest --pyargs",
    }.items()
    for name in names.split()
}
UNKNOWN = "is not an option that this reader knows"

BACKENDS = frozenset(
    """setuptools.build_meta setuptools.build_meta:__legacy__ poetry.core.masonry.api
    poetry.masonry.api hatchling.build flit_core.buildapi flit.buildapi pdm.backend pdm.pep517.api
    uv_build whey""".split()
)
HOOK = re.compile(
    r"build-system\.backend-path|tool\.(setuptools\.ext-modules|poetry\.build"
    r"|pdm\.(build\.(custom-hook|setup-script)|scripts\.(pre|post)_(build|install))"
    r"|hatch\.(metadata|build(\.targets\.[^.]+)?)\.hooks)"
)
HOOKS = frozenset("cffi_modules distclass ext_modules rust_extensions".split())
# A command class replaces a packaging step. pytest never reads it, so it cannot change options,
# plugins or collection. Two routes are left. A `test` command may start the runner with options
# that no file shows, and an installer may add a startup file or register a plugin.
INSTALLS = re.compile(r"\.pth\b|\bpytest11\b")
DYNAMIC = frozenset("eval exec globals locals vars".split())
NAMES = ("project.name", "tool.poetry.name", "tool.flit.metadata.dist-name")
LAYOUT = frozenset(
    """tool.setuptools.package-dir tool.setuptools.packages tool.setuptools.py-modules
    tool.setuptools_scm.write_to tool.setuptools_scm.version_file tool.poetry.packages
    tool.flit.module tool.flit.metadata.module tool.hatch.build tool.pdm.build
    tool.uv.build-backend tool.whey.package tool.whey.source-dir options.package_dir
    options.packages options.py_modules options.packages.find files.packages files.packages_root
    files.modules setup.package_dir setup.packages setup.py_modules
    setup.use_scm_version""".split()
)
GROUPS = re.compile(r"project\.entry-points|tool\.poetry\.plugins|tool\.flit\.entrypoints")
SCRIPTS = frozenset(("console_scripts", "gui_scripts"))
NEEDS = frozenset(
    """dependencies dev-dependencies optional-dependencies dependency-groups extra-dependencies
    deps requires requires-extra""".split()
)
# An optional tox factor, a distribution, extras, then versions or an address.
REQUIREMENT = re.compile(
    r"(?:[\w{},.!-]+:\s+)?(?P<name>[A-Za-z0-9](?:[\w.-]*\w)?)\s*(?:\[[^\]]*\])?\s*"
    r"(?:[(<>=~!](?=[^;#]*\d)[^;#]*|@.*)?(?:[;#].*)?"
)
# Lists that may name a plugin. A capture only holds the text of three fixed root names.
LISTS = re.compile(
    r"(.*/)?([^/]*requirements[^/]*|requirements/[^/]+)\.(txt|in|pip)|(.*/)?environment[^/]*\.ya?ml"
)
EVIDENCE = ("runner", "ignored runner", "cmdclass")  # recorded for the reader, never compared


@dataclass(frozen=True)
class Fact:
    """One setting. `line` is the one-based line of its key, or None for an absence.

    `note` is empty for a fact that was understood and says why an open one was not.
    """

    side: str
    file: str | None
    key: str
    value: str | tuple
    line: int | None
    note: str = ""

    def __str__(self):
        place = f"{self.file}:{self.line}" if self.line else self.file
        value = " ".join(self.value) if isinstance(self.value, tuple) else self.value
        return " ".join(w for w in (self.side, place, self.key, value, self.note) if w)


@dataclass(frozen=True)
class Settings:
    """`supported` needs equal facts and no open setting in either revision."""

    status: str
    reason: str
    facts: tuple = ()
    open: tuple = ()  # settings that nothing here can vouch for, the first one is the reason
    changes: tuple = ()  # (key, values in base, values in head) of every relevant difference
    differences: tuple = ()  # (file, key, base line, head line) of every other textual difference

    @property
    def names(self):
        """Import names the project may claim as its own. A superset, meant for refusals."""
        found = set()
        for fact in self.facts:
            if fact.key == "project":
                name = re.sub(r"[-.]+", "_", fact.value)
                found |= {name, name.lower(), fact.value.partition(".")[0]}
            elif fact.key in LAYOUT:
                found |= set(re.findall(r"[A-Za-z_]\w*", fact.value))
        return frozenset(found)


class Inventory(dict):
    """Configuration checked against a complete tree. Only this can prove that nothing is there."""


def ini(text):
    """Sections by the rules of iniconfig, with the one-based line of each header and key."""
    sections, options, key = {}, None, None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line[:1] in ("", "#", ";"):
            continue
        if raw[0].isspace():
            require(key is not None, f"line {number} continues nothing")
            options[key][0].append(line)
        elif line[0] == "[":
            header = re.split("[#;]", line)[0].rstrip()
            require(len(header) > 2 and header[-1] == "]", f"line {number} is no section header")
            require(header[1:-1] not in sections, f"line {number} repeats {header}")
            options, key = {}, None
            sections[header[1:-1]] = number, options
        else:
            found = re.fullmatch(r"([^=:]*[^=:\s])\s*[=:](.*)", line)
            require(options is not None and found, f"line {number} is no option of a section")
            key = found[1]
            require(key not in options, f"line {number} repeats {key}")
            options[key] = [found[2].strip()] if found[2].strip() else [], number
    return {
        name: (number, {k: ("\n".join(v), n) for k, (v, n) in options.items()})
        for name, (number, options) in sections.items()
    }


def nodes(value, path=()):
    """Every TOML table and value below this one with its path."""
    if path:
        yield path, value
    if isinstance(value, dict):
        for key, item in value.items():
            yield from nodes(item, (*path, key))


def table(doc, *path):
    for key in path:
        doc = doc.get(key, {})
        require(isinstance(doc, dict), f"{key} is no table")
    return doc


def positions(text):
    """One-based line of every TOML table and key. A statement is the shortest run that parses."""
    found, prefix, pending, start = {}, (), "", 1
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        start = start if pending else number
        require(number - start < SPAN, f"line {start} starts an overlong statement")
        pending += line
        try:
            part = tomllib.loads(pending)
        except tomllib.TOMLDecodeError:
            continue
        header = pending.lstrip().startswith("[")
        base = () if header else prefix
        for path, _ in nodes(part):
            found.setdefault(base + path, start)
            prefix = path if header else prefix
        pending = ""
    return found


def arguments(words):
    """Split `addopts` as argparse would. A missing or impossible value becomes None."""
    queue, unknown = list(words), False

    def follow():
        return queue.pop(0) if queue and queue[0][:1] not in "-@" else None

    while queue:
        word = queue.pop(0)
        if word[:1] != "-" or word in ("-", "--"):
            if not unknown:  # else it may belong to the option before it
                yield "argument", word
        elif word[:2] == "--":
            name, given, value = word.partition("=")
            unknown = name not in FLAGS | VALUED | READ | {"--cov"}
            if name in VALUED | READ and not given:
                value = follow()
            elif name == "--cov" and not given:
                value = follow() or ""
            elif name in FLAGS and given:
                value = None
            yield name, value
        else:
            rest = word[1:]
            while rest:
                name, rest = "-" + rest[0], rest[1:]
                unknown = name not in FLAGS | VALUED | READ
                if name in FLAGS:
                    yield name, ""
                    continue
                yield name, rest or (rest if unknown else follow())
                rest = ""


def words(value):
    """Split an option that takes several words. Only TOML can hold a list."""
    return value if isinstance(value, list) else shlex.split(value)


def flat(value):
    return json.dumps(value, sort_keys=True, default=str)


def parsed(text, file):
    """All nodes of a Python file, the module first."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return list(ast.walk(ast.parse(text, file)))


def constant(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def display(node):
    """Keys of a dict display when every key is a constant text, else None."""
    keys = {constant(key) for key in node.keys} if isinstance(node, ast.Dict) else {None}
    return None if None in keys else keys


def binds(node):
    """Names that one node binds, in whatever form."""
    if isinstance(node, ast.Name):
        return [] if isinstance(node.ctx, ast.Load) else [node.id]
    if isinstance(node, ast.alias):
        return [node.asname or node.name]
    if isinstance(node, (ast.Global, ast.Nonlocal)):
        return node.names
    if isinstance(node, ast.arg):
        return [node.arg]
    # Definitions, handlers and patterns keep the name as a text.
    found = getattr(node, "name", None), getattr(node, "rest", None)
    return [name for name in found if isinstance(name, str)]


def origins(tree, name):
    """Where a name may come from: a module and the name in it, or "" for this file."""
    for node in tree:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if (alias.asname or alias.name) in (name, "*"):
                    whole = isinstance(node, ast.Import)
                    yield (alias.name, "") if whole else (node.module, alias.name)
        elif not isinstance(node, ast.alias) and name in binds(node):
            yield ("", name) if isinstance(node, ast.FunctionDef) else (None, "")


def returned(function):
    """Keys of the dict that a call without arguments returns, or None when they may vary.

    Every branch counts. A returned name may be assigned a display, used with a constant key,
    asked for membership and returned. Any other use could add a key unseen.
    """
    tree, given = list(ast.walk(function)), function.args
    bound = Counter(name for node in tree for name in binds(node))
    pairs = [*zip([*given.posonlyargs, *given.args][::-1], given.defaults[::-1], strict=False)]
    pairs += zip(given.kwonlyargs, given.kw_defaults, strict=True)
    unset = {
        f"{a.arg} is None"
        for a, value in pairs
        if bound[a.arg] == 1 and value and ast.unparse(value) == "None"
    }
    nested = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
    inner = {id(n) for scope in tree[1:] if isinstance(scope, nested) for n in ast.walk(scope)}
    returns = {id(n): n for n in tree if isinstance(n, ast.Return) and id(n) not in inner}
    names = {n.value.id for n in returns.values() if isinstance(n.value, ast.Name)}
    keys, assigned = set(), Counter()
    for node in tree:
        used = [c for c in ast.iter_child_nodes(node) if isinstance(c, ast.Name) and c.id in names]
        found = set()
        if isinstance(node, ast.Name) and node.id in DYNAMIC:
            found = None
        elif id(node) in returns:
            found = found if used else display(node.value)
        elif isinstance(node, ast.Assign) and used and node.targets == used:
            value = node.value
            if isinstance(value, ast.IfExp) and ast.unparse(value.test) in unset:
                value = value.body
            found = display(value)
            assigned[used[0].id] += 1
        elif isinstance(node, ast.Subscript) and used == [node.value]:
            found = {constant(node.slice)}
        elif used:
            asked = isinstance(node, ast.Compare) and node.comparators == used
            found = found if asked and isinstance(node.ops[0], (ast.In, ast.NotIn)) else None
        if found is None or None in found:
            return None
        keys |= found
    return keys if returns and all(0 < bound[n] == assigned[n] for n in names) else None


def predates(requirement):
    """Does this requirement rule out pytest 6, the first version that reads pyproject.toml?"""
    versions = re.split(r";|#| --", requirement.lower().partition("pytest")[2])[0]
    for sign, major, minor in re.findall(r"([<>=~^!]*)\s*v?(\d+)(?:\.(\d+))?[\w.*]*", versions):
        version = int(major), int(minor or 0)
        if version < (6, 0) and ">" not in sign and "!" not in sign:
            return True
        if version == (6, 0) and sign == "<":
            return True
    return False


class Side:
    """Everything the captured root files of one revision declare."""

    def __init__(self, name, texts):
        self.name, self.texts = name, texts
        self.facts, self.open = [], []
        self.entries = {}  # file to {path: (value, line)}, for textual differences only
        self.runners = {}  # active runner files by precedence, each with its own facts
        order = {file: i for i, file in enumerate(RUNNER)}
        for file in sorted(texts, key=lambda f: (order.get(f, len(order)), f)):
            self.read(file, texts[file])
        self.compete()

    def fact(self, file, key, value, line):
        self.facts.append(Fact(self.name, file, key, value, line))

    def refuse(self, file, note, key="", value="", line=None):
        self.open.append(Fact(self.name, file, key, value, line, note))

    def read(self, file, text):
        reader = {
            **dict.fromkeys(SECTIONS, self.sections),
            "pyproject.toml": self.project,
            "Pipfile": self.pipfile,
            "setup.py": self.script,
        }.get(file, self.requirements if LISTS.fullmatch(file) else None)
        if "/" in file and PurePosixPath(file).name in RUNNER:
            self.refuse(file, "can replace the root configuration")
        elif file in ("pytest.toml", ".pytest.toml"):
            self.refuse(file, "is read by pytest 9 and ignored by earlier versions")
        elif reader and not isinstance(text, str):
            self.refuse(file, "is in the tree without captured text")
        elif reader and (len(text) > LIMIT or CONTROL.search(text)):
            self.refuse(file, "is oversized or holds control characters")
        elif reader:
            try:
                reader(file, text)
            except (ValueError, SyntaxError, RecursionError) as e:
                self.refuse(file, f"does not parse: {str(e) or type(e).__name__}")

    def commands(self, file, names, line, text=""):
        """Command classes by name, see INSTALLS. An outside class is trusted to only package."""
        if names is None:
            self.refuse(file, "has names that captured text does not fix", "cmdclass", "", line)
        elif "test" in names:
            self.refuse(file, "replaces the test command", "cmdclass", "test", line)
        elif INSTALLS.search(text):
            self.refuse(file, "may install a startup file or a plugin", "cmdclass", "", line)
        else:
            self.fact(file, "cmdclass", tuple(sorted(names)), line)

    def sections(self, file, text):
        parsed, wanted = ini(text), SECTIONS[file]
        options = {(s, k): v for s, (_, found) in parsed.items() for k, v in found.items()}
        self.entries[file] = options | {(f"[{s}]",): ("", n) for s, (n, _) in parsed.items()}
        for name, (line, found) in parsed.items():
            if name == wanted:
                self.runner(file, f"[{name}]", line, found)
            elif re.match(r"(tool:)?pytest", name):
                self.refuse(file, "is no runner section of this file", f"[{name}]", line=line)
        if wanted not in parsed and file in ("pytest.ini", ".pytest.ini"):
            self.runner(file, "active without a section", None, {})
        for (section, key), (value, line) in options.items():
            dotted = f"{section}.{key}"
            if key == "deps" or re.search("requires?$", key) or section == "options.extras_require":
                self.requires(file, value.splitlines(), line)
            if file != "setup.cfg":
                continue
            if dotted == "metadata.name":
                self.own(file, value, line)
            elif dotted in LAYOUT:
                self.fact(file, dotted, value, line)
            elif section in LAYOUT:
                self.fact(file, section, f"{key} = {value}", line)
            elif dotted == "options.cmdclass":
                pairs = [item.partition("=") for item in re.split("[\n,]", value)]
                named = all(given for _, given, _ in pairs)
                self.commands(file, {n.strip() for n, *_ in pairs} if named else None, line)
            elif dotted == "global.setup-hooks":
                self.refuse(file, "is a build hook", dotted, line=line)
            elif dotted == "options.entry_points":
                self.refuse(file, "names entry points in another file", dotted, value, line)
            elif section in ("entry_points", "options.entry_points"):
                self.group(file, key, value, line)

    def project(self, file, text):
        doc, lines = tomllib.loads(text), positions(text)
        self.entries[file] = {
            path: (value, lines[path]) for path, value in nodes(doc) if not isinstance(value, dict)
        }
        for path, value in nodes(doc):
            line, dotted = lines[path], ".".join(path)
            if dotted in NAMES:
                self.own(file, value, line)
            elif dotted == "build-system.build-backend":
                if isinstance(value, str) and value in BACKENDS:
                    self.fact(file, "build-backend", value, line)
                else:
                    self.refuse(file, "is an unknown build backend", dotted, flat(value), line)
            elif dotted == "tool.setuptools.cmdclass":
                self.commands(file, set(value) if isinstance(value, dict) else None, line)
            elif HOOK.fullmatch(dotted):
                self.refuse(file, "is a build hook", dotted, line=line)
            elif dotted in LAYOUT:
                self.fact(file, dotted, flat(value), line)
            elif dotted == "tool.flit.metadata.entry-points-file" or (
                dotted == "project.dynamic" and "entry-points" in flat(value)
            ):
                self.refuse(file, "names entry points in another file", dotted, line=line)
            elif GROUPS.fullmatch(".".join(path[:-1])):
                self.group(file, path[-1], flat(value), line)
            elif re.fullmatch(r"(tool\.)?pytest[^.]*", dotted) and dotted != "tool.pytest":
                self.refuse(file, "is no runner section of this file", dotted, line=line)
        self.needs(file, doc, lines, NEEDS)
        where = ("tool", "pytest")
        for key in table(doc, *where):
            line = lines[(*where, key)]
            if key != "ini_options":
                self.refuse(file, "is read by pytest 9 and ignored before", key, line=line)
                continue
            options = {
                k: (v if isinstance(v, list) else str(v), lines[(*where, key, k)])
                for k, v in table(doc, *where, key).items()
            }
            self.runner(file, "[tool.pytest.ini_options]", line, options)

    def pipfile(self, file, text):
        doc = tomllib.loads(text)
        self.needs(file, doc, positions(text), {"packages", "dev-packages"})

    def requirements(self, file, text):
        for number, line in enumerate(text.splitlines(), 1):
            self.requires(file, [re.split(r"(?:^|\s)#", line)[0]], number)

    def script(self, file, text):
        tree = parsed(text, file)
        for node in tree:
            # A requirement may sit in a variable, so every string counts and not just the call.
            if constant(node) and REQUIREMENT.fullmatch(node.value):
                self.requires(file, [node.value], node.lineno)
        calls = [node for node in tree if isinstance(node, ast.Call)]
        calls = [c for c in calls if ast.unparse(c.func) in ("setup", "setuptools.setup")]
        if len(calls) != 1 or calls[0].args or None in {k.arg for k in calls[0].keywords}:
            line = calls[0].lineno if calls else None
            self.refuse(file, "has no single call with plain keywords", "setup", line=line)
            return
        for word in calls[0].keywords:
            key, line, source = word.arg, word.lineno, ast.unparse(word.value)
            try:
                value = ast.literal_eval(word.value)
            except (ValueError, TypeError):
                value = None
            if key in HOOKS:
                self.refuse(file, "is a build hook", key, line=line)
            elif key == "cmdclass":
                names, helper = self.mapping(word.value, tree)
                self.commands(file, names, line, text + helper)
            elif key == "name":
                self.own(file, value, line)
            elif "setup." + key in LAYOUT:
                if value is not None:
                    self.fact(file, "setup." + key, source, line)
                elif key in ("package_dir", "use_scm_version"):
                    # A computed package list only finds captured folders. These two add names.
                    self.refuse(file, "is computed", key, line=line)
            elif key == "entry_points":
                items = word.value if isinstance(word.value, ast.Dict) else None
                if items is None or not all(isinstance(k, ast.Constant) for k in items.keys):
                    self.refuse(file, "is computed", key, line=line)
                    continue
                for group, item in zip(items.keys, items.values, strict=True):
                    self.group(file, str(group.value), ast.unparse(item), line)

    def mapping(self, node, tree):
        """Command names of a display or of a call into captured code, and the text of a helper."""
        if not isinstance(node, ast.Call) or node.args or node.keywords:
            return display(node), ""
        head, _, name = ast.unparse(node.func).rpartition(".")
        found, text = list(origins(tree, head or name)), ""
        module, original = found[0] if len(found) == 1 else (None, "")
        patched = any(
            isinstance(n, ast.Attribute) and n.attr == name and not isinstance(n.ctx, ast.Load)
            for n in tree
        )
        if module is None or patched or bool(head) == bool(original):
            return None, text
        if module:
            text, name = self.texts.get(f"{module}.py") or "", original or name
            tree = parsed(text, f"{module}.py")
        owners = [n for n in tree[0].body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(owners) != 1 or owners[0].decorator_list or len([*origins(tree, name)]) != 1:
            return None, text
        return returned(owners[0]), text

    def own(self, file, value, line):
        if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][\w.-]*", value):
            self.fact(file, "project", value, line)
        else:
            self.refuse(file, "is computed or malformed", "project name", line=line)

    def group(self, file, group, value, line):
        if group not in SCRIPTS:
            note = "loads the project as a runner plugin"
            if group != "pytest11":
                note = "lets installed code start project code by name"
            self.refuse(file, note, f"entry point {group}", value, line)

    def needs(self, file, doc, lines, tables):
        """Requirements are texts in a list, or names of a table with a version as the value."""
        for path, value in nodes(doc):
            if tables.isdisjoint(path):
                continue
            texts = [v for v in value if isinstance(v, str)] if isinstance(value, list) else []
            self.requires(file, texts, lines[path])
            if len(path) > 1 and path[-2] in tables and (not texts or len(texts) < len(value)):
                self.need(file, path[-1], f"{path[-1]} {flat(value)}", lines[path])

    def requires(self, file, texts, line):
        for text in texts:
            text = " ".join(text.split())
            if found := REQUIREMENT.fullmatch(text):
                self.need(file, found["name"], text, line)
            elif "pytest" in text.lower():
                self.refuse(file, "is not understood", "requirement", text, line)

    def need(self, file, name, text, line):
        """Record a requirement on pytest or on a plugin that carries its name."""
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name == "pytest" or name in PLUGINS:
            self.fact(file, "pytest" if name == "pytest" else "plugin", text, line)
        elif name.startswith("pytest-") or name.endswith("-pytest"):
            self.refuse(file, "is a declared plugin that is not known here", "plugin", name, line)

    def runner(self, file, section, line, options):
        facts = self.runners[file] = [Fact(self.name, file, "runner", section, line)]
        for key, (value, number) in options.items():
            try:
                self.option(file, key, value, number, facts)
            except ValueError as e:
                self.refuse(file, f"is malformed: {e}", key, line=number)
        if sum(f.key == "--import-mode" for f in facts) > 1:
            self.refuse(file, "is given twice", "--import-mode", line=line)

    def option(self, file, key, value, line, facts):
        require(isinstance(value, str) or all(isinstance(v, str) for v in value), "no text")
        if key in REFUSED:
            self.refuse(file, REFUSED[key], key, flat(value), line)
        elif key == "addopts":
            for name, given in arguments(words(value)):
                self.argument(file, name, given, line, facts)
        elif key == "filterwarnings":
            for text in value if isinstance(value, list) else value.splitlines():
                self.filter(file, key, text, line)
        elif key == "required_plugins":
            self.requires(file, words(value), line)
        elif key in DEFAULTS and key.isidentifier():
            self.exact(file, key, tuple(words(value)), line, facts)
        elif key in CHOICES and key.isidentifier():
            self.exact(file, key, (value if isinstance(value, str) else "",), line, facts)
        elif key == "testpaths":
            if any(path.endswith(".py") and not is_test_file(path) for path in words(value)):
                self.refuse(file, "imports a project module as a test", key, flat(value), line)
        elif key not in QUIET:
            self.refuse(file, UNKNOWN, key, line=line)

    def exact(self, file, key, values, line, facts):
        legal = CHOICES[key].__contains__ if key in CHOICES else PATTERN.fullmatch
        if values and all(map(legal, values)):
            facts.append(Fact(self.name, file, key, values, line))
        else:
            self.refuse(file, "has a value that is not understood", key, values, line)

    def argument(self, file, name, value, line, facts):
        if name == "argument":
            self.refuse(file, "is a fixed argument", "addopts", value, line)
        elif name in REFUSED:
            self.refuse(file, REFUSED[name], name, value or "", line)
        elif name not in FLAGS | VALUED | READ | {"--cov"}:
            self.refuse(file, UNKNOWN, name, value or "", line)
        elif value is None:
            self.refuse(file, "has a missing or impossible value", name, line=line)
        elif name in ("-W", "--pythonwarnings"):
            self.filter(file, name, value, line)
        elif name in ("-o", "--override-ini"):
            key, given, _ = value.partition("=")
            if key not in QUIET or not given:
                self.refuse(file, "overrides an option that matters", name, value, line)
        elif name == "-p" and not value.startswith("no:"):
            self.refuse(file, "imports a plugin module", name, value, line)
        elif name in ("-p", "--import-mode"):
            self.exact(file, name, (value,), line, facts)

    def filter(self, file, key, text, line):
        """A filter matters when it raises, or when its category makes pytest import a module."""
        text = text.strip()
        found = SILENT.fullmatch(text)
        category = found and (found[1] or "Warning")
        known = getattr(builtins, category, None) if category else None
        if not text or category and re.fullmatch(r"pytest\.\w+", category):
            return
        if not (isinstance(known, type) and issubclass(known, Warning)):
            note = "is a filter that is not understood"
            if text.startswith("error"):
                note = "turns warnings into exceptions"
            elif category and "." in category:
                note = "imports the module of its category"
            self.refuse(file, note, key, text, line)

    def compete(self):
        """Only the first active file counts. A later one may not say anything different."""
        if not self.runners:
            self.fact(None, "runner", "no runner section in the captured root files", None)
            return
        (first, facts), *others = self.runners.items()
        self.facts += facts
        for file, ignored in others:
            line = ignored[0].line
            self.fact(file, "ignored runner", ignored[0].value, line)
            for key in differing(effective(facts), effective(ignored)):
                self.refuse(file, f"disagrees with {first}", key, line=line)
        for fact in self.facts:
            if first == "pyproject.toml" and fact.key == "pytest" and predates(fact.value):
                self.refuse(fact.file, "ignores pyproject.toml", "pytest", fact.value, fact.line)


def effective(facts):
    """Values by key. A default stands only where complete captured text leaves the key out."""
    found = {}
    for fact in facts:
        if fact.key not in EVIDENCE:
            found.setdefault(fact.key, set()).add(fact.value)
    return {key: {value} for key, value in DEFAULTS.items()} | found


def differing(left, right):
    return sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k))


def differences(base, head, relevant):
    """Every textual difference outside the relevant facts, by file and key."""
    places = {(fact.file, fact.line) for fact in relevant}
    for file in sorted(base.texts.keys() | head.texts.keys()):
        source = file.endswith(".py") and file != "setup.py"
        if source or base.texts.get(file) == head.texts.get(file):
            continue
        left, right = base.entries.get(file, {}), head.entries.get(file, {})
        keys = [
            key
            for key in sorted(left.keys() | right.keys())
            if left.get(key, (None,))[0] != right.get(key, (None,))[0]
        ]
        if not keys:
            yield file, "", None, None
        for key in keys:
            lines = left.get(key, (None, None))[1], right.get(key, (None, None))[1]
            if places.isdisjoint((file, line) for line in lines):
                yield file, ".".join(key), *lines


def compare(base_config, head_config):
    """Read both revisions. Each argument maps the path of a configuration file to its text.

    Take the arguments from `inventory`. Captures hold Python files with the sources, so the caller
    has to add the text of setup.py and of the other Python files in the root folder, for both
    revisions. A setup.py that is known without its text is `missing`.

    Any other mapping is trusted to be complete, except that an empty one looks the same as text
    that was never captured and counts as `None`, a snapshot without captured configuration.
    A path that maps to `None` has no captured text.
    """
    configs = dict(base=base_config, head=head_config)
    if absent := [n for n, c in configs.items() if not c and not isinstance(c, Inventory)]:
        return Settings("missing", f"no captured configuration in {' and '.join(absent)}")
    if absent := [name for name, texts in configs.items() if texts.get("setup.py", "") is None]:
        return Settings(
            "missing", f"the text of setup.py was not passed for {' and '.join(absent)}"
        )
    base, head = (Side(name, texts) for name, texts in configs.items())
    left, right = effective(base.facts), effective(head.facts)
    changes = tuple(
        (key, tuple(sorted(left.get(key, ()))), tuple(sorted(right.get(key, ()))))
        for key in differing(left, right)
    )
    facts, unread = (*base.facts, *head.facts), (*base.open, *head.open)
    moved = [fact for fact in facts if fact.key in {key for key, *_ in changes}]
    details = facts, unread, changes, tuple(differences(base, head, (*moved, *unread)))
    if unread:
        return Settings("unsupported", str(unread[0]), *details)
    if changes:
        return Settings("changed", f"{changes[0][0]} differs between the revisions", *details)
    return Settings("supported", "every relevant setting is understood and equal", *details)


def inventory(texts, tree):
    """Configuration of one captured revision, checked against its complete tree listing.

    `texts` holds the captured configuration and the Python files of the root folder.
    A capture keeps the text of a fixed list of root names with an ordinary file mode. Only the
    tree can show that a link, a nested root, another runner file or another list of requirements
    is there. Those map to None. Text without a matching blob is an error and never ignored.
    """
    require(tree["truncated"] is False, "Incomplete tree listing")
    entries = {entry["path"]: entry for entry in tree["tree"] if entry["type"] == "blob"}
    found = Inventory()
    for path, text in texts.items():
        if "/" not in path or LISTS.fullmatch(path):
            raw, entry = text.encode(), entries.get(path, {})
            require(
                entry.get("mode") in ("100644", "100755")
                and (entry["sha"], entry["size"]) == (blob_hash(raw), len(raw)),
                f"Detached configuration text {path}",
            )
            found[path] = text
    tests = [PurePosixPath(path) for path in entries if is_test_file(path)]
    for path in entries:
        place = PurePosixPath(path)
        # pytest looks upward from its arguments, so a nested runner file matters above a test.
        above = "/" not in path or any(place.parent in test.parents for test in tests)
        if path == "setup.py" or LISTS.fullmatch(path) or place.name in RUNNER and above:
            found.setdefault(path)
    return found
