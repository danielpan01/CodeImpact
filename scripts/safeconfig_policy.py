"""Conditional path eligibility for direct root pytest. No delivery or impact inference."""

import ast
import hashlib
import json
import re
import tomllib
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.github import MAX_TREE_ENTRIES
from codeimpact.real_evaluate import blob_hash
from scripts.lifecycle_ir import LIMITS
from scripts.scope_companion import Blocked
from scripts.scope_companion import check as require

CONTRACT = (
    Path(__file__).resolve().parents[1] / "datasets/safe-runner-v1/pytest/config-contract-v1.json"
)
PIN = "aa831c6fd63375bb299f08ac98ca8f5491f5deac750f7c95612baf0f63fd67dc"
ORDER = ("pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")
DEFAULT = ("*.egg", ".*", "_darcs", "build", "CVS", "dist", "node_modules", "venv", "{arch}")
DECLINE = (Blocked, KeyError, ValueError, RecursionError, TypeError, SyntaxError, AttributeError)
RUNNER_MUTATION = {
    "pluginmanager",
    "pluggy",
    "pytest11",
    "__test__",
    "__dict__",
    "__getattr__",
    "globals",
    "locals",
    "vars",
    "__import__",
    "importlib",
    "monkeypatch",
}
SETUP = {
    "setup_module",
    "setUpModule",
    "setup_class",
    "setUpClass",
    "setup_method",
    "setUp",
    "setup_function",
    "asyncSetUp",
}
ABORT = {"exit", "_exit", "quit", "skip", "xfail", "fail", "setattr", "delattr"}


def _sections(text):
    """Strict subset of iniconfig. Indentation always continues the previous value."""
    sections = {}
    current = option = None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if raw[0].isspace():
            require(option is not None, f"Orphan continuation at line {number}")
            option["value"].extend(line.split())
            option["lines"][1] = number
            continue
        header = re.fullmatch(r"\[([\w.:{}-]+)\]", line)
        if header:
            name = header[1]
            require(name not in sections, f"Repeated section at line {number}")
            current = sections[name] = {}
            option = None
            continue
        key, sep, value = line.partition("=")
        key = key.strip()
        require(
            current is not None and sep and re.fullmatch(r"[\w.-]+", key) and key not in current,
            f"Unsupported or repeated option at line {number}",
        )
        option = current[key] = {"value": value.split(), "lines": [number, number]}
    return sections


def _active(path, text):
    raw = text.encode()
    require(
        len(raw) <= 16384 and re.fullmatch(rb"[\x20-\x7e\t\n]*", raw.replace(b"\r\n", b"\n")),
        f"Unsupported text or size in {path}",
    )
    if path == "pyproject.toml":
        # Only inert formatter settings. Even an empty pytest table is out of scope.
        tool = tomllib.loads(text)
        require(
            tool.keys() <= {"tool"} and tool.get("tool", {}).keys() <= {"black"},
            "Unverified pyproject settings",
        )
        return None
    sections = _sections(text)
    section = "tool:pytest" if path == "setup.cfg" else "pytest"
    for name in sections:
        require(
            ("pytest" not in name.casefold() or name == section)
            and "entry_point" not in name.casefold(),
            f"Unsupported section [{name}] in {path}",
        )
    return sections.get(section, {} if path == "pytest.ini" else None)


def _options(options):
    for key, record in options.items():
        words = record["value"]
        if key == "addopts" and words in (["--tb", "native", "-r", "sfxX"], ["--verbose"]):
            kind = "reporting"
        elif (key, words) in (("log_cli", ["True"]), ("log_cli_level", ["DEBUG"])):
            kind = "logging"
        elif (
            key == "norecursedirs"
            and 1 <= len(words) <= 16
            and all(re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}\*?", w) for w in words)
        ):
            kind = "collection"
        else:
            raise Blocked(f"Unsupported {key} at line {record['lines'][0]}")
        record["kind"] = kind


def _inventory(files, config, revision):
    """Check the verified tree as well as captured text. Older screens omit .pytest.ini."""
    if revision is None:
        return None
    tree = revision["receipt"]["tree"]
    entries = tree["tree"]
    require(
        tree["sha"] == revision["receipt"]["commit"]["tree"]["sha"],
        "Detached runner tree",
    )
    require(
        tree["truncated"] is False and len(entries) <= MAX_TREE_ENTRIES,
        "Incomplete or oversized runner inventory",
    )
    expected = files | config
    seen = set()
    for entry in entries:
        path = entry["path"]
        name = PurePosixPath(path).name
        require(path not in seen, "Repeated Git tree path")
        seen.add(path)
        if entry["mode"] == "040000" and entry["type"] == "tree":
            require(name not in ORDER and not name.endswith(".py"), "Ambiguous directory")
            continue
        require(
            entry["type"] == "blob" and entry["mode"] in {"100644", "100755"},
            f"Unsupported Git mode at {path}",
        )
        require("/bin/activate" not in "/" + path.lower(), "Possible virtual environment in tree")
        if name in ORDER or path.endswith(".py"):
            require(path in expected, f"Missing runner source at {path}")
            raw = expected[path].encode()
            require(
                len(raw) == entry["size"] and blob_hash(raw) == entry["sha"],
                f"Detached runner source at {path}",
            )
    require(expected.keys() <= seen, "Extra runner source")
    return tree["sha"]


def _interference(path, tree):
    """Veto visible collection/setup interference, including from a sibling test file.

    The body of a plain function is deferred. Defaults and decorators are eager.
    Only setup can write fields rooted at its receiver without this veto.
    """
    pending = [(tree, None)]
    while pending:
        node, receiver = pending.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            pending.extend((x, receiver) for x in (node.args, *node.decorator_list))
            if node.returns:
                pending.append((node.returns, receiver))
            if node.name in SETUP:
                args = [*node.args.posonlyargs, *node.args.args]
                owner = args[0].arg if args and args[0].arg in {"self", "cls"} else None
                pending.extend((x, owner) for x in node.body)
            continue
        if isinstance(node, (ast.Attribute, ast.Subscript)) and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            root = node
            while isinstance(root, (ast.Attribute, ast.Subscript)):
                root = root.value
            if not isinstance(root, ast.Name) or root.id != receiver:
                raise Blocked(f"Competing collection write at {path}:{node.lineno}")
        if isinstance(node, (ast.Raise, ast.Assert, ast.Lambda)) or (
            isinstance(node, ast.Call)
            and (
                isinstance(node.func, ast.Name)
                and node.func.id in ABORT
                or isinstance(node.func, ast.Attribute)
                and node.func.attr in ABORT
            )
        ):
            raise Blocked(f"Unverified collection or setup at {path}:{node.lineno}")
        pending.extend((child, receiver) for child in ast.iter_child_nodes(node))


def _hooks(files):
    """No conftest or injected runner extensions in this narrow contract."""
    remaining = LIMITS["nodes"]
    collected = {p for p in files if is_test_file(p)}
    collected |= {str(d / "__init__.py") for p in collected for d in PurePosixPath(p).parents}
    for path in sorted(files):
        test_module = path in collected
        uses_pytest = uses_main = False
        require(
            PurePosixPath(path).name not in {"conftest.py", "pytest.py", "_pytest.py"}
            and not {"pytest", "_pytest"}.intersection(PurePosixPath(path).parts),
            f"Unverified runner extension at {path}",
        )
        tree = ast.parse(files[path])
        for node in ast.walk(tree):
            remaining -= 1
            require(remaining >= 0, "Runner syntax node limit")
            if test_module and isinstance(node, ast.alias) and node.name == "*":
                raise Blocked(f"Unknown test namespace at {path}:{node.lineno}")
            for _, value in ast.iter_fields(node):
                if not isinstance(value, str):
                    continue
                uses_pytest |= value == "pytest"
                uses_main |= value == "main"
                if (
                    value.startswith(("pytest_", "collect_ignore"))
                    or "PYTEST_" in value
                    or value in RUNNER_MUTATION
                    or value == "modules"
                    or (test_module and value in {"setattr", "delattr"})
                    or (uses_pytest and uses_main)
                ):
                    raise Blocked(f"Unverified runner binding at {path}:{node.lineno}")
        if test_module:
            _interference(path, tree)


def _side(snapshot, extra, path, revision):
    files = snapshot.files
    require(
        len(files) <= LIMITS["files"] and sum(map(len, files.values())) <= LIMITS["chars"],
        "Runner source limit",
    )
    require(path in files, "Test path absent in revision")
    require(len(extra) <= 16, "Runner configuration count limit")
    config = {p: t for p, t in extra.items() if PurePosixPath(p).name in ORDER}
    require(config.keys() <= set(ORDER), "Nested or ambiguous configuration path")
    inventory = {}
    active = {}
    for p in ORDER:
        if p in config:
            options = _active(p, config[p])
            inventory[p] = {
                "sha256": hashlib.sha256(config[p].encode()).hexdigest(),
                "active": options is not None,
            }
            if options is not None:
                active[p] = options
    require(len(active) <= 1, "Competing runner configurations")
    selected = next(iter(active), None)
    options = active.get(selected, {})
    _options(options)
    tree = _inventory(files, config, revision)
    _hooks(files)
    source = PurePosixPath(path)
    require(
        source.name.startswith("test_") or source.name.endswith("_test.py"),
        f"Non-default Python test filename {path}",
    )
    patterns = options.get("norecursedirs", {}).get("value", DEFAULT)
    directories = []
    for folder in reversed(source.parents):
        if folder.name:
            directories.append(str(folder))
            require(
                folder.name != "__pycache__"
                and not any(fnmatchcase(folder.name, glob) for glob in patterns),
                f"Collection excludes {folder}",
            )
    return dict(
        allowed=True,
        reason="Eligible path under the direct root scenario",
        test_path=path,
        tree=tree,
        inventory=inventory,
        path=selected,
        options=options,
        patterns=list(patterns),
        directories=directories,
    )


def check(pair, extra, sid, *, revisions=None, environ=None, argv=()):
    """Inspect revisions independently. Omitted tree receipts mean authored inputs only."""
    proof = dict(allowed=False, reason="Unverified pytest scenario", assumptions=[], contract=None)
    try:
        require(not environ and not argv, "Unverified environment or command line override")
        require(CONTRACT.is_file() and not CONTRACT.is_symlink(), "Unavailable runner contract")
        with CONTRACT.open("rb") as stream:
            data = stream.read(8193)
        require(hashlib.sha256(data).hexdigest() == PIN, "Runner contract drift")
        record = json.loads(data)
        proof["contract"] = dict(
            name=record["name"], pytest=record["sources"]["pytest"]["tag"], sha256=PIN
        )
        proof["assumptions"] = record["assumptions"]
    except (*DECLINE, OSError) as exc:
        proof["reason"] = str(exc)
        return proof
    failures = []
    for key in ("base", "head"):
        try:
            revision = None
            if revisions is not None:
                revision = revisions[key]
                require(revision is not None, "Missing Git tree")
            proof[key] = _side(getattr(pair, key), extra[key], sid.partition("::")[0], revision)
        except DECLINE as exc:
            reason = str(exc) if isinstance(exc, Blocked) else "Malformed runner evidence"
            proof[key] = dict(allowed=False, reason=reason)
            failures.append(f"{key}: {reason}")
    proof["allowed"] = not failures
    proof["reason"] = "; ".join(failures) or "Eligible path only. Verify fixture and test delivery."
    return proof
