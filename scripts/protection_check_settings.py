"""A second and narrow reader of runner settings for `protection_check`.

It knows ordinary shapes of a few root files. Everything else raises `Open`, so an unknown key, an
option, a plugin or a section can only keep a test. The text is data and never runs.
"""

import ast
import builtins
import posixpath
import re
import shlex
import tomllib
import unicodedata
from dataclasses import dataclass, field


class Open(Exception):
    """Nothing here can vouch for this input."""


class Wrong(Exception):
    """Two inputs contradict each other."""


ORDER = ("pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")  # as pytest looks for a section
UNREAD = {".pytest.ini", "pytest.toml", ".pytest.toml", "sitecustomize.py", "usercustomize.py"}
CHARACTERS = 32_768
NAMING = dict(
    python_files=("test_*.py", "*_test.py"),
    python_classes=("Test",),
    python_functions=("test",),
)
PLUGINS = {"pytest", "pytest-cov", "pytest-mock", "pytest-xdist"}
BACKENDS = {None, "setuptools.build_meta", "hatchling.build", "flit_core.buildapi"}
BACKENDS |= {"poetry.core.masonry.api", "setuptools.build_meta:__legacy__"}
WARNINGS = {name for name in dir(builtins) if name.endswith("Warning")}
QUIET = set("markers minversion xfail_strict junit_family console_output_style timeout".split())
QUIET |= set("log_format log_date_format log_cli_format log_cli_date_format".split())
# A command in any text may start pytest with these. Letters without a value may stand before one.
COMMAND = re.compile(
    r"PYTEST_|PYTHONPATH|--cov|--(import-mode|rootdir|confcutdir|override-ini|pyargs|config-file|noconftest)\b"
    r"|(?<![\w-])-[vqsxl]*[pco]"
    r"|(?i:(?<![a-z0-9])(tox|testenv|nox|poe|taskipy|pixi|hatch\s*\.\s*envs?|pdm\s*\.\s*scripts))"
    r"(?![a-zA-Z0-9])"
)
FLAG = re.compile(
    r"-(v+|q+|s|l|r[A-Za-z]+)|--(verbose|quiet|showlocals|strict|strict-markers|strict-config"
    r"|no-cov|no-cov-on-fail|no-header|no-summary|disable-warnings"
    r"|disable-pytest-warnings)|--(tb|color|capture|show-capture"
    r"|durations|durations-min|junitxml|junit-xml|timeout|ignore|ignore-glob"
    r"|deselect)=.+"
)
VALUED = set("-r -k -m --tb --color --ignore --deselect --durations --junitxml".split())

TOOLS = set("black isort ruff mypy pylint flake8 pycodestyle pydocstyle bandit coverage".split())
TOOLS |= set("pyright basedpyright codespell autopep8 yapf interrogate vulture autoflake".split())
TOOLS |= set("commitizen semantic_release towncrier bumpversion docformatter".split())
SECTIONS = re.compile(
    r"(flake8|isort|mypy|mypy-.+|pycodestyle|pydocstyle|pep8|pylint.*|yapf|codespell|coverage:.+"
    r"|bdist_wheel|wheel|sdist|egg_info|bumpversion.*|semantic_release|build_sphinx|aliases"
    r"|gh-actions.*|gh|travis.*)"
)
PROJECT = set("name version description readme requires-python license license-files".split())
PROJECT |= set("authors maintainers keywords classifiers urls scripts gui-scripts".split())
PROJECT |= {"dependencies", "optional-dependencies", "dynamic"}
DYNAMIC = PROJECT - {"name", "scripts", "gui-scripts", "dependencies", "optional-dependencies"}
POETRY = set("name version description authors maintainers readme license homepage".split())
POETRY |= set("repository documentation keywords classifiers packages include exclude".split())
POETRY |= {"dependencies", "dev-dependencies", "group", "extras", "scripts", "urls"}
SETUPTOOLS = set("packages package-dir py-modules package-data exclude-package-data".split())
SETUPTOOLS |= {"include-package-data", "zip-safe", "dynamic", "license-files"}
SETUP = set("name version description long_description long_description_content_type".split())
SETUP |= set("author author_email maintainer maintainer_email url download_url license".split())
SETUP |= set("license_files classifiers keywords platforms python_requires project_urls".split())
SETUP |= set("zip_safe include_package_data package_data packages package_dir py_modules".split())
SETUP |= set("install_requires extras_require tests_require setup_requires entry_points".split())
OPTIONS = set("packages package_dir py_modules python_requires zip_safe test_suite".split())
OPTIONS |= {"include_package_data", "install_requires", "tests_require", "setup_requires"}
SHIPPED = (".py", ".pyi", ".pyx", ".so", ".pyd")


@dataclass
class Settings:
    """What one revision says. `facts` have to be equal in both revisions."""

    texts: dict
    files: set
    folders: set
    facts: dict = field(default_factory=dict)
    names: set = field(default_factory=set)
    roots: set = field(default_factory=lambda: {".", "src", "lib", "python"})
    runners: dict = field(default_factory=dict)
    naming: dict = field(default_factory=dict)
    skipped: list = field(default_factory=list)
    old: bool = False

    def provide(self, *names):
        for name in names:
            need(isinstance(name, str) and name, "a package name is not constant")
            self.names.add(plain(name.partition(".")[0]))

    def note(self, key, value):
        self.facts[key] = repr(value)


def need(condition, message):
    if not condition:
        raise Open(message)


def plain(name):
    return re.sub(r"[-.]+", "_", name).lower()


def known(where, table, keys):
    need(isinstance(table, dict), f"{where} is no table")
    for key in sorted(map(str, table)):
        need(key in keys, f"{where} has the unknown key {key}")


def strings(where, value):
    need(isinstance(value, list) and all(isinstance(v, str) for v in value), f"{where} is no list")
    return value


def read(texts, files, folders):
    """Every relevant setting of one revision, or `Open` with the first thing nobody can read."""
    out = Settings(texts, set(files), set(folders))
    for path in sorted(files):
        name = posixpath.basename(path)
        start = name in UNREAD or re.search(r"\.pth$|\.(egg|dist)-info/", path)
        need(not start, f"{path} may change the start")
        packages = re.search(r"(environment|conda).*\.ya?ml$|^env\b.*\.ya?ml$", name.lower())
        need(not packages, f"{path} lists packages that nobody read")
        spare = name not in ORDER and path != "setup.py" and not listed(path)
        need(path in texts or spare, f"{path} has no captured text")
    readers = {"pyproject.toml": pyproject, "setup.py": setup}
    readers |= dict.fromkeys(("pytest.ini", "tox.ini", "setup.cfg"), sections)
    for path in sorted(texts):
        found = None if "/" in path or path.endswith(".py") else COMMAND.search(texts[path])
        need(not found, f"{path} may describe another start with {found and found[0]}")
        reader = readers.get(path) or (requirements if listed(path) else None)
        if reader:
            legible(path, texts[path])
            reader(path, texts[path], out)
    active = [path for path in ORDER if path in out.runners]
    out.naming = NAMING | (out.runners[active[0]] if active else {})
    for path in active[1:]:
        for key, value in out.runners[path].items():
            need(value == out.naming[key], f"{path} disagrees with {active[0]} about {key}")
    need(not (out.old and active[:1] == ["pyproject.toml"]), "an old pytest cannot read its table")
    out.note("naming", sorted(out.naming.items()))
    out.note("names", sorted(out.names))
    shipped(out)
    return out


def shipped(out):
    """Add the top names that the tree itself could provide from any import root."""
    for path in out.files:
        if not path.endswith(SHIPPED):
            continue
        if not path.endswith(".py"):
            out.names.add(plain(posixpath.basename(path).partition(".")[0]))
        for root in {posixpath.normpath(root or ".") for root in out.roots}:
            if root == "." or path.startswith(root + "/"):
                inner = path if root == "." else path[len(root) + 1 :]
                out.names.add(plain(inner.partition("/")[0].partition(".")[0]))


def legible(path, text):
    need(len(text) <= CHARACTERS, f"{path} is too long")
    for char in set(text.replace("\r\n", "\n")) - {"\n", "\t", " "}:
        kind = unicodedata.category(char)
        need(kind[0] not in "CZ", f"{path} has a control character")
    need("PYTEST_" not in text, f"{path} names a variable of the runner")


# Requirements


def listed(path):
    """A file that looks like a list of requirements."""
    parts = path.lower().split("/")
    named = any(re.search("requir|constraint", part) for part in parts)
    return parts[-1] == "pipfile" or named and parts[-1].endswith((".txt", ".in", ".pip"))


def requirement(where, text, out):
    """Note one requirement. Only the runner and its known plugins may have a runner's name."""
    found = re.fullmatch(
        r"([A-Za-z0-9][\w.-]*)\s*(\[[\w\s,.-]*\])?\s*(\(?[<>=!~][\w\s.,*+!<>=~()-]*|@[^;]*)?(;.*)?",
        text.strip(),
        re.ASCII,
    )
    need(found, f"{where} has a requirement that nobody can read")
    name = re.sub(r"[-_.]+", "-", found[1]).lower()
    spec = re.sub(r"\s", "", "".join(part or "" for part in found.groups()[1:]))
    need("pytest" not in spec.lower(), f"{where} has a requirement that nobody can read")
    if name.startswith("pytest") or name.endswith("pytest"):
        plugin(where, name, spec, out)


def plugin(where, name, spec, out):
    need(name in PLUGINS and "@" not in spec, f"{where} names the unknown plugin {name}")
    seen = out.facts.get(f"{where} {name}", "")
    out.facts[f"{where} {name}"] = " ".join(sorted({*seen.split(), spec or "any"}))
    for sign, major in re.findall(r"(===?|~=|\^|<=?)(\d+)", spec) if name == "pytest" else ():
        out.old |= int(major) < (7 if sign[0] == "<" else 6)


def requirements(path, text, out):
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = re.sub(r"(^|\s)#.*", "", raw).strip()
        link = re.fullmatch(r"(?:-r|-c|--requirement|--constraint)[\s=]*([\w./-]+)", line)
        if link:
            another(path, posixpath.join(posixpath.dirname(path), link[1]), out)
        elif line and not re.fullmatch(r"(?:-e\s*|--editable[\s=]+)?\.(\[[\w,\s-]*\])?", line):
            requirement(path, line, out)


def another(path, target, out):
    """A list that a file refers to is read on its own, so its text has to be there."""
    target = posixpath.normpath(target)
    need(target in out.texts and listed(target), f"{path} refers to {target} without its text")


def mapping(where, table, out):
    """Requirements as keys, as in Poetry."""
    need(isinstance(table, dict), f"{where} is no table")
    for name, spec in table.items():
        need(re.fullmatch(r"[\w.-]+", name), f"{where} has an unreadable name")
        key = re.sub(r"[-_.]+", "-", name).lower()
        if key.startswith("pytest") or key.endswith("pytest"):
            need(isinstance(spec, str), f"{where} has a source for {key}")
            plugin(where, key, re.sub(r"\s", "", spec), out)


# Runner options


def words(where, value):
    if isinstance(value, list):
        return strings(where, value)
    need(isinstance(value, str), f"{where} is no text")
    try:
        return shlex.split(value)
    except ValueError:
        raise Open(f"{where} has an open quote") from None


def runner(path, given, out):
    """One runner section. Its naming patterns go to `out.runners`."""
    naming = out.runners[path] = {}
    for key, value in given.items():
        where = f"{key} in {path}"
        if key in QUIET:
            continue
        inner = value if isinstance(value, str) else ""
        need(path == "pyproject.toml" or not set(inner) & set("#;"), f"{where} has a comment")
        if key in NAMING:
            naming[key] = tuple(words(where, value))
            good = all(re.fullmatch(r"[\w.*?-]+", word) for word in naming[key])
            need(good and naming[key], f"{where} is no plain pattern")
        elif key == "addopts":
            arguments(where, words(where, value))
        elif key == "testpaths":
            for word in words(where, value):
                target = posixpath.normpath(word)
                need(target == "." or target in out.folders, f"{where} names {word}")
        elif key == "norecursedirs":
            out.skipped += words(where, value)
            need(not any("/" in word for word in out.skipped), f"{where} names a path")
        elif key == "filterwarnings":
            rows = value if isinstance(value, list) else value.split("\n")
            for row in filter(None, strings(where, rows)):
                parts = [part.strip() for part in row.split(":")]
                quiet = parts[0] in {"ignore", "default", "always", "once", "module"}
                fits = len(parts) <= 5 and (parts[2:3] or [""])[0] in WARNINGS | {""}
                need(quiet and fits, f"{where} is not a plain filter")
        else:
            raise Open(f"{where} is not understood")


def arguments(where, given):
    """Accept options that only report, measure or select."""
    before = None
    for word in given:
        if before and not word.startswith("-"):
            before = None
            continue
        need(before is None, f"{before} of {where} has no value")
        before = word if word in VALUED else None
        need(before or FLAG.fullmatch(word), f"{word} of {where} is not understood")
    need(before is None, f"{before} of {where} has no value")


# INI files


def ini(path, text):
    """Sections with text by key. Indentation continues a value, and nothing may repeat."""
    found, current, key = {}, None, None
    for number, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        line, where = raw.strip(), f"line {number} of {path}"
        if not line or line[0] in "#;":
            continue
        if raw[0] in " \t":
            need(key is not None, f"{where} continues nothing")
            current[key] += "\n" + line
        elif line[0] == "[":
            name = line[1:-1]
            fits = line[-1] == "]" and name.strip() == name and not set(name) & set("[]#;")
            need(fits and name and name not in found, f"{where} is no new section")
            current, key = found.setdefault(name, {}), None
        else:
            parts = re.fullmatch(r"([^=:]+?)\s*[=:]\s*(.*)", line)
            need(parts and current is not None, f"{where} is no option")
            need(parts[1].lower() not in map(str.lower, current), f"{where} repeats an option")
            key = parts[1]
            current[key] = parts[2]
    return found


def sections(path, text, out):
    """`pytest.ini`, `tox.ini` or `setup.cfg`. Only its own runner section may stand in it."""
    own = "tool:pytest" if path == "setup.cfg" else "pytest"
    found = ini(path, text)
    if path == "pytest.ini":
        found.setdefault(own, {})
    for name, given in found.items():
        where = f"[{name}] in {path}"
        if name == own:
            runner(path, given, out)
        elif path == "setup.cfg" and name == "metadata":
            need(re.fullmatch(r"[\w.-]+", given.get("name", "x")), f"{where} has a computed name")
            out.provide(given.get("name", "x"))
        elif path == "setup.cfg" and name.partition(".")[0] == "options":
            packaging(where, name, given, out)
        else:
            need(path != "pytest.ini" and SECTIONS.fullmatch(name), f"{where} is not understood")
            need("coverage" not in name or "plugins" not in given, f"{where} starts a plugin")


def needs(key):
    return key.endswith(("_require", "_requires")) and key != "python_requires"


def packaging(where, name, given, out):
    """The `options` sections of setuptools."""
    if name == "options.extras_require":
        lists = list(given.values())
    elif name == "options.entry_points":
        known(where, given, {"console_scripts", "gui_scripts"})
        return
    elif name in ("options.package_data", "options.exclude_package_data"):
        return
    elif name == "options.packages.find":
        known(where, given, {"where", "include", "exclude"})
        out.note(where, sorted(given.items()))
        out.roots |= set(given.get("where", "").split())
        out.provide(*(p.rstrip("*").rstrip(".") or "x" for p in given.get("include", "").split()))
        return
    else:
        need(name == "options", f"{where} is not understood")
        known(where, given, OPTIONS)
        lists = [text for key, text in given.items() if needs(key)]
        layout = [given.get(key, "") for key in ("packages", "package_dir", "py_modules")]
        out.note(where, layout)
        out.provide(*re.findall(r"[A-Za-z_][\w.]*", " ".join(layout)))
        out.roots |= set(re.findall(r"=\s*([\w./-]+)", layout[1]))
    for text in lists:
        for row in filter(None, (row.strip() for row in text.split("\n"))):
            if row.startswith("file:"):
                for target in row[5:].split(","):
                    another(where, target.strip(), out)
                continue
            for part in (
                [row] if re.search(r";\s*(python|sys|platform|os)", row) else row.split(";")
            ):
                if part.strip():
                    requirement(where, part, out)


# pyproject.toml


def pyproject(path, text, out):
    table = tomllib.loads(text)
    known(path, table, {"build-system", "project", "tool", "dependency-groups"})
    build, project = table.get("build-system", {}), table.get("project", {})
    known("[build-system]", build, {"requires", "build-backend"})
    need(build.get("build-backend") in BACKENDS, "the build backend is unknown")
    if "build-backend" in build:
        out.note("backend", build["build-backend"])
    known("[project]", project, PROJECT)
    if project:
        out.provide(project.get("name"))
    fixed = set(strings("dynamic", project.get("dynamic", []))) <= DYNAMIC
    need(fixed, "[project] leaves a relevant key to the build")
    extras, groups = project.get("optional-dependencies", {}), table.get("dependency-groups", {})
    need(isinstance(extras, dict) and isinstance(groups, dict), "a group of extras is no table")
    lists = {"[build-system]": build.get("requires", [])}
    lists |= {"[project]": project.get("dependencies", [])}
    lists |= {f"extra {key}": rows for key, rows in extras.items()}
    for key, rows in groups.items():
        need(isinstance(rows, list), f"group {key} is no list")
        lists[f"group {key}"] = [r for r in rows if not (isinstance(r, dict) and len(r) == 1)]
    for where, rows in lists.items():
        for row in strings(where, rows):
            requirement(where, row, out)
    tools = dict(pytest=native, setuptools=setuptools, poetry=poetry, hatch=hatch, flit=flit)
    known("[tool]", table.get("tool", {}), TOOLS | tools.keys())
    for name, inner in table.get("tool", {}).items():
        need(isinstance(inner, dict), f"[tool.{name}] is no table")
        if name in tools:
            tools[name](inner, out)
        elif name == "coverage":
            run = inner.get("run", {})
            need(isinstance(run, dict) and "plugins" not in run, "coverage starts a plugin")


def native(table, out):
    known("[tool.pytest]", table, {"ini_options"})
    given = table.get("ini_options")
    need(isinstance(given, dict), "[tool.pytest] has no options")
    runner("pyproject.toml", given, out)


def setuptools(table, out):
    known("[tool.setuptools]", table, SETUPTOOLS)
    out.note("setuptools", [table.get(key) for key in ("packages", "package-dir", "py-modules")])
    packages, folders = table.get("packages", []), table.get("package-dir", {})
    if isinstance(packages, dict):
        known("[tool.setuptools.packages]", packages, {"find"})
        find = packages.get("find", {})
        known(
            "[tool.setuptools.packages.find]", find, {"where", "include", "exclude", "namespaces"}
        )
        out.roots |= set(strings("where", find.get("where", [])))
        packages = [p.rstrip("*").rstrip(".") for p in strings("include", find.get("include", []))]
    need(isinstance(folders, dict), "package-dir is no table")
    out.roots |= set(strings("package-dir", list(folders.values())))
    names = [*strings("packages", packages), *folders]
    out.provide(*filter(None, names + strings("py-modules", table.get("py-modules", []))))


def poetry(table, out):
    known("[tool.poetry]", table, POETRY)
    if "name" in table:
        out.provide(table["name"])
    out.note("poetry", table.get("packages"))
    for row in table.get("packages", []):
        known("a package of [tool.poetry]", row, {"include", "from", "format"})
        out.provide(row.get("include").partition("/")[0])
        out.roots |= {row["from"]} if "from" in row else set()
    lists = {key: table.get(key, {}) for key in ("dependencies", "dev-dependencies")}
    for key, group in table.get("group", {}).items():
        known(f"[tool.poetry.group.{key}]", group, {"dependencies", "optional"})
        lists[f"group {key}"] = group.get("dependencies", {})
    for where, rows in lists.items():
        mapping(f"[tool.poetry] {where}", rows, out)


def hatch(table, out):
    known("[tool.hatch]", table, {"version", "build", "metadata"})
    known("[tool.hatch.version]", table.get("version", {}), {"path", "pattern"})
    known("[tool.hatch.metadata]", table.get("metadata", {}), {"allow-direct-references"})
    build = table.get("build", {})
    known("[tool.hatch.build]", build, {"targets", "include", "exclude"})
    known("[tool.hatch.build.targets]", build.get("targets", {}), {"wheel", "sdist"})
    for name, target in build.get("targets", {}).items():
        known(f"the target {name}", target, {"packages", "include", "exclude", "only-include"})
        for path in strings("packages", target.get("packages", [])):
            out.provide(posixpath.basename(path.rstrip("/")))
            out.roots.add(posixpath.dirname(path.rstrip("/")))
    out.note("hatch", build)


def flit(table, out):
    known("[tool.flit]", table, {"module", "sdist"})
    module = table.get("module", {})
    known("[tool.flit.module]", module, {"name"})
    out.note("flit", module)
    out.provide(*module.values())


# setup.py


def setup(path, text, out):
    """One plain call of `setup`. The rest of the file only runs while a package is built."""
    tree = ast.parse(text)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and called(n) == "setup"]
    direct = [n.value for n in tree.body if isinstance(n, ast.Expr)]
    guards = [n for n in tree.body if isinstance(n, ast.If)]
    direct += [n.value for guard in guards for n in guard.body if isinstance(n, ast.Expr)]
    need(len(calls) == 1 and calls[0] in direct, f"{path} has no single plain setup() call")
    given = {word.arg: word.value for word in calls[0].keywords}
    need(not calls[0].args and None not in given, f"{path} has unknown arguments")
    known(f"setup() in {path}", given, SETUP)
    linked = False
    for node in ast.walk(tree):
        for value in (v for _, v in ast.iter_fields(node) if isinstance(v, str)):
            need("pytest11" not in value and ".pth" not in value, f"{path} may add a start file")
            for word in map(str.strip, value.split("\n")):
                if re.match(r"[\w.-]*pytest", word, re.IGNORECASE):
                    requirement(path, word, out)
                elif listed(word) and " " not in word:
                    another(path, word, out)
                    linked = True
    name = given.get("name")
    need(isinstance(name, ast.Constant), f"{path} has a computed name")
    out.provide(name.value)
    layout(path, given, out)
    points = given.get("entry_points")
    if points is not None:
        need(isinstance(points, ast.Dict), f"{path} has computed entry points")
        keys = [key.value if isinstance(key, ast.Constant) else None for key in points.keys]
        need(set(keys) <= {"console_scripts", "gui_scripts"}, f"{path} has other entry points")
    for key, value in given.items():
        need(not needs(key) or constant(value) or linked, f"{path} computes {key}")


def layout(path, given, out):
    """Packages, modules and folders. Only constants and the usual search are plain."""
    found = {}
    for key in ("packages", "package_dir", "py_modules"):
        value = given.get(key)
        if isinstance(value, ast.Call) and key == "packages":
            need(
                called(value) in ("find_packages", "find_namespace_packages"), f"{key} is computed"
            )
            parts = [*value.args, *(word.value for word in value.keywords)]
            need(all(map(constant, parts)), f"{path} computes its packages")
            texts = [ast.literal_eval(part) for part in parts]
            out.roots |= {text for text in texts if isinstance(text, str)}
        elif value is not None:
            need(constant(value), f"{path} computes {key}")
            rows = ast.literal_eval(value)
            out.provide(*filter(None, rows))
            out.roots |= set(rows.values()) if isinstance(rows, dict) else set()
        found[key] = value and ast.dump(value)
    out.note(f"layout in {path}", found)


def called(node):
    return (
        node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", None)
    )


def constant(node):
    """A literal of constants, lists, tuples, sets and dicts."""
    plain = (ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Load)
    return all(isinstance(part, plain) for part in ast.walk(node))
