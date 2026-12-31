"""Paths, codecs and commands: library calls that only look at names and files."""

import encodings
import encodings.aliases
import pathlib
import pkgutil

from scripts.avoid_check_builtin import RULES, rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_protocol import concrete
from scripts.avoid_check_values import (
    MISSING,
    Bound,
    Broken,
    Key,
    Native,
    Outer,
    Stop,
    Unknown,
    placed,
)

METHODS = {
    "path": """joinpath with_name with_suffix with_stem resolve absolute expanduser relative_to
    readlink rename replace""",
    "bool": """exists is_file is_dir is_absolute is_symlink samefile is_relative_to match is_mount
    is_socket is_fifo""",
    "str": "as_posix as_uri read_text owner group",
    "bytes": "read_bytes",
    "int": "write_text write_bytes",
    "none": "mkdir touch unlink rmdir chmod symlink_to hardlink_to",
    "paths": "iterdir glob rglob",
    "calm": "open stat lstat",
}
METHOD = {name: kind for kind, names in METHODS.items() for name in names.split()}
SURE = {"joinpath", "is_absolute", "as_posix", "is_relative_to", "match", "absolute", "exists"}
PARTS = {"name", "stem", "suffix"}


def pure(text):
    """The path of a known text, when both platforms read it in the same way."""
    if text is None or any(c in text for c in '\\:"<>|?*'):
        return None
    return pathlib.PurePosixPath(text)


def new_path(text, place=None):
    """`text` is None when the location is not decided. `place` is set for captured files."""
    found = Native("path", text=text)
    found.place = place
    return found


def text_of(value):
    if isinstance(value, Native) and value.kind == "path":
        return value.data["text"]
    return value if isinstance(value, str) else None


def joined(left, right):
    """left / right"""
    texts = [text_of(left), text_of(right)]
    parts = [pure(t) for t in texts]
    text = None if None in parts else str(parts[0] / parts[1])
    return new_path(text, placed([left, right], text_of(right)))


class PathKind(Kind):
    """pathlib.Path"""

    def attribute(self, m, v, name):
        known = pure(v.data["text"])
        if name in PARTS:
            if known is not None:
                return getattr(known, name)
            return m.carry(Unknown("str", f"path {name}"), [v])
        if name == "parts" and known is not None:
            return known.parts
        if name in ("parts", "suffixes", "parents"):
            return m.carry(m.calm_value(None, f"path {name}"), [v])
        if name in ("anchor", "root", "drive"):
            return Unknown("str", f"path {name}")
        if name == "parent":
            return new_path(None if known is None else str(known.parent), placed([v], ".."))
        kind = METHOD.get(name)
        if kind is None:
            raise Stop(f"path method {name}")

        def run(machine, args, named):
            return self.perform(machine, v, name, kind, args, named)
            yield

        return Bound(f"pathlib.Path.{name}", run, (v,))
        yield

    def perform(self, m, v, name, kind, args, named):
        if m.wildness([*args, *named.values()]):
            return m.outside(f"pathlib.Path.{name}", args, named)
        if name not in SURE:
            m.restless(f"calls {name}")
            m.hazard(f"path {name}")
        if name == "joinpath":
            found = v
            for a in args:
                found = joined(found, a)
            return found
        if kind == "path":
            step = "" if name in ("resolve", "absolute") else None
            return new_path(None, placed([v, *args], step))
        if kind == "none":
            return None
        if kind == "paths":
            found = Unknown("iterator", "paths")
            found.item = lambda: new_path(None, placed([v], None))
            return found
        if kind == "calm":
            return m.calm_value(None, f"path {name}")
        return Unknown(kind, f"path {name}")

    def equal(self, m, a, b):
        mine = [isinstance(x, Native) and x.kind == "path" for x in (a, b)]
        if not all(mine):
            other = b if mine[0] else a
            return Unknown("bool", "path") if isinstance(other, (Unknown, Outer)) else False
        texts = [pure(x.data["text"]) for x in (a, b)]
        return Unknown("bool", "path") if None in texts else texts[0] == texts[1]

    def token(self, m, v):
        known = pure(v.data["text"])
        return MISSING if known is None else Key(v, ("path", str(known)))

    def text(self, m, v, how):
        known = pure(v.data["text"])
        if known is not None and how == "__str__" and "/" not in str(known):
            return str(known)
        return m.carry(Unknown("str", "path"), [v])
        yield

    def belongs(self, m, v, real):
        if real in (pathlib.PosixPath, pathlib.WindowsPath, pathlib.PureWindowsPath):
            return None
        return issubclass(pathlib.PosixPath, real)

    def pairs(self, m, v):
        raise m.error(TypeError, "path is not a mapping")

    def combine(self, m, v, name, a, b):
        if name != "truediv":
            raise m.error(TypeError, "unsupported operand")
        for x in (a, b):
            if m.wildness([x]):
                raise Stop("path with a captured value")
            if isinstance(x, (int, float, type(None))):
                raise m.error(TypeError, "unsupported operand")
        return joined(a, b)


KINDS["path"] = PathKind()


@rule("pathlib.Path", "pathlib.PosixPath", "pathlib.WindowsPath", "pathlib.PurePath")
def path_rule(m, args, named):
    if m.wildness([*args, *named.values()]):
        return m.outside("pathlib.Path", args, named)
    found = new_path("")
    for a in args:
        if isinstance(a, (int, float, type(None))):
            raise m.error(TypeError, "argument should be a str or an os.PathLike object")
        found = joined(found, a)
    return found if args else new_path(".")
    yield


@rule("pathlib.Path.cwd", "pathlib.Path.home")
def place_rule(m, args, named):
    return new_path(None)
    yield


@rule("os.fspath")
def file_path_rule(m, args, named):
    v = args[0]
    if isinstance(v, (str, bytes)):
        return v
    if m.wildness([v]):
        return m.outside("os.fspath", args, named)
    m.hazard("os.fspath")
    return m.carry(Unknown("str", "path"), [v])
    yield


# Codecs ---------------------------------------------------------------------------------------

STANDARD = {m.name for m in pkgutil.iter_modules(encodings.__path__)} - {"aliases"}


def codec_rule(name):
    """A constant name that no table has is unknown, unless the program registers codecs."""

    def run(m, args, named):
        encoding = concrete([*args, *named.values()][0])
        if not isinstance(encoding, str) or "codecs" in m.special:
            return m.calm_call(f"codecs.{name}", args, named)
        known = encoding.lower().replace("-", "_").replace(" ", "_")
        if known in STANDARD or known in encodings.aliases.aliases:
            return m.calm_value(None, f"codecs.{name}")
        m.outlet("codecs")  # every registered search function is asked
        raise m.stated(LookupError, f"unknown encoding: {encoding}")
        yield

    return run


for name in ("lookup", "getencoder", "getdecoder", "getreader", "getwriter"):
    RULES[f"codecs.{name}"] = codec_rule(name)


@rule("codecs.register")
def register_rule(m, args, named):
    m.special["codecs"] = True
    return m.outside("codecs.register", args, named)
    yield


# Commands -------------------------------------------------------------------------------------

READING = set("describe rev-parse log status show ls-files rev-list symbolic-ref".split())


def harmless_command(command):
    """Constant words of a version control command that only reads."""
    words = command.split() if isinstance(command, str) else command
    if isinstance(command, str) and any(c in command for c in ";|&<>$`()\n"):
        return False
    if not isinstance(words, (list, tuple)) or not all(isinstance(w, str) for w in words):
        return False
    return len(words) > 1 and words[0] == "git" and words[1] in READING


def command_rule(name):
    """A process could start captured code. Only reading version control data cannot."""

    def run(m, args, named):
        command = concrete(args[0] if args else named.get("args", named.get("cmd")))
        rest = [*args[1:], *(v for k, v in named.items() if k not in ("args", "cmd"))]
        if m.loose:
            # The process has its own memory. Only what it receives here can run here.
            return m.outside(name, rest, {})
        if command is MISSING or not harmless_command(command):
            raise Broken(f"{name}() starts a process")
        if m.wildness(rest):
            raise Broken(f"{name}() receives captured code")
        m.operation(name, [])
        m.hazard(name)
        return m.calm_value(None, name)
        yield

    return run


for name in ("run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"):
    RULES[f"subprocess.{name}"] = command_rule(f"subprocess.{name}")
for name in ("os.system", "os.popen"):
    RULES[name] = command_rule(name)
for name in ("create_subprocess_exec", "create_subprocess_shell"):
    RULES[f"asyncio.{name}"] = command_rule(f"asyncio.{name}")
