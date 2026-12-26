"""A bounded CLI → text reader → fixed-field validator proof.

Only immutable, already authenticated review text is admitted. Source calls to
patch(), open(), parser methods and loggers are never executed here.
"""

import ast
import hashlib
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import PurePosixPath
from textwrap import dedent
from types import MappingProxyType

from codeimpact.analyzer import import_targets
from scripts.argument_syntax import DECLINE, body, clean, function, one
from scripts.lifecycle_headers import declaration
from scripts.lifecycle_ir import LIMITS, Revision, event
from scripts.scope_companion import Blocked, check


class Source(Revision):
    """Share only immutable syntax products inside a single revision of one request."""

    def __init__(self, snapshot):
        super().__init__(snapshot)
        self.tables = {}
        self.loggers = set()

    def imports(self, path):
        if path not in self.tables:
            self.tables[path] = MappingProxyType(unconditional(self, path))
        return self.tables[path]

    def check_logger(self, path):
        if path not in self.loggers:
            logger_prefix(self, path)
            self.loggers.add(path)


@dataclass(frozen=True)
class Row:
    number: int
    minute: str
    user: str
    short: int


def first_row(text):
    """Return the first full ordinary system row. Never search past an unknown row."""
    if not isinstance(text, str) or not text.isascii() or not 0 < len(text) <= 32768:
        raise ValueError("Unknown input bytes")
    short = 0
    for i, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if (
            i > 128
            or len(raw) > 512
            or raw.endswith("\\")
            or any(ord(c) < 32 and c != "\t" for c in raw)
        ):
            raise ValueError("Unverified input prefix")
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if "=" in line or line.startswith("@") or len(fields) > 7:
            raise ValueError("Unknown schedule or continuation")
        if len(fields) < 7:
            short += 1
            continue
        minute = fields[0]
        if (
            not all(re.fullmatch(r"[0-9*/,-]{1,16}", word) for word in fields[:5])
            or not re.fullmatch(r"[a-z_][a-z_0-9-]{0,31}", fields[5])
            or not re.fullmatch(r"/[A-Za-z0-9./_-]{1,128}", fields[6])
        ):
            raise ValueError("Unknown fixed-field values")
        return Row(i, minute, fields[5], short)
    raise ValueError("No complete system record")


@lru_cache(maxsize=80)
def syntax(text):
    # Cache analyzer-authored grammar only, never a target tree or a decision.
    return ast.parse(dedent(text)).body


def match(nodes, text, **links):
    """Check a syntax fragment, with explicit substitutions for helper names."""

    def compare(a, b):
        if isinstance(a, ast.Name) and a.id == "_TEXT":
            check(isinstance(b, ast.Constant) and isinstance(b.value, str), "Expected literal text")
        elif isinstance(a, list):
            check(isinstance(b, list) and len(a) == len(b), "Statement or argument count")
            for left, right in zip(a, b, strict=True):
                compare(left, right)
        elif isinstance(a, ast.AST):
            check(type(a) is type(b), "Unexpected expression")
            for k, v in ast.iter_fields(a):
                compare(v, getattr(b, k))
        else:
            expected = links.get(a, a) if isinstance(a, str) else a
            check(type(expected) is type(b) and expected == b, "Unexpected binding or value")

    compare(syntax(text), nodes)


def expr(node, text, **links):
    match([ast.Expr(value=node)], text, **links)


def unconditional(rev, path):
    """Permit only regular module bindings. Reject executable registration and patches."""
    names = rev.names(path)
    check(
        not names.wildcard
        and not any(
            k.startswith("pytest_")
            or k in {"setup_module", "setup_function", "teardown_module", "teardown_function"}
            or k in {"pytestmark", "__getattr__", "open", "len", "set", "any", "enumerate", "super"}
            for k in names.counts
        ),
        "Unverified initialization or collection",
    )
    imports = {}
    for n in body(rev.tree(path)):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for name, full in import_targets(n, path, rev.modules)[0]:
                check(names.counts[name] == 1 and name not in names.blocked, "Shadowed import")
                imports[name] = full
        elif isinstance(n, ast.FunctionDef):
            declaration(rev, path, n)
            check(names.counts[n.name] == 1, "Duplicate definition")
            for d in n.decorator_list:
                check(
                    isinstance(d, ast.Call)
                    and isinstance(d.func, ast.Name)
                    and imports.get(d.func.id) == "unittest.mock.patch"
                    and len(d.args) == 1
                    and not d.keywords
                    and isinstance(d.args[0], ast.Constant)
                    and isinstance(d.args[0].value, str),
                    "Active test decorator",
                )
        elif isinstance(n, ast.Assign):
            dest = one(n.targets)
            check(isinstance(dest, ast.Name) and names.counts[dest.id] == 1, "Mutation")
            if isinstance(n.value, ast.Constant):
                continue
            if dest.id == "__all__":
                check(
                    isinstance(n.value, ast.List)
                    and all(isinstance(x, ast.Constant) for x in n.value.elts),
                    "Computed exports",
                )
            else:
                match([n], "logger = logging.getLogger(__name__)")
        else:
            raise Blocked("Unverified scope")
    return imports


def entry(rev, sid, inputs):
    p, _, name = sid.partition("::")
    test = rev.definition(sid)
    check(
        isinstance(test, ast.FunctionDef) and test.name == name and not test.type_params,
        "Unknown test",
    )
    roles = "mock_permissions mock_daemon mock_exists mock_env mock_platform".split()
    arguments = [a.arg for a in test.args.args]
    check(
        len(set(arguments)) == len(arguments) == len(roles)
        and not (
            test.args.posonlyargs
            or test.args.kwonlyargs
            or test.args.vararg
            or test.args.kwarg
            or test.args.defaults
        ),
        "Mock binding mismatch",
    )
    imports = rev.imports(p)
    alias = one(k for k, v in imports.items() if v == "unittest.mock.patch")
    work = body(test)
    names = dict(zip(roles, arguments, strict=True), mock_env_side_effect=work[1].name)
    check(len(set(names.values())) == len(names), "Competing local helper")
    match(
        work[:-1],
        """
    mock_platform.return_value = "Linux"
    def mock_env_side_effect(key, default=None):
        if key == "GITHUB_ACTIONS":return "true"
        return default
    mock_env.side_effect = mock_env_side_effect
    mock_exists.return_value = True
    mock_daemon.return_value = None
    mock_permissions.return_value = None
    """,
        **names,
    )
    with_args = work[-1]
    check(
        isinstance(with_args, ast.With) and not one(with_args.items).optional_vars,
        "Missing CLI context",
    )
    patch = with_args.items[0].context_expr
    expr(patch, '_patch("sys.argv", [_TEXT, _TEXT])', _patch=alias)
    path = patch.args[1].elts[1].value
    key = PurePosixPath(path)
    check(
        path
        and len(path) <= 160
        and re.fullmatch("[a-zA-Z0-9_./-]+", path)
        and not path.startswith("-")
        and not key.is_absolute()
        and ".." not in key.parts
        and str(key) == path
        and path in inputs,
        "No authenticated relative CLI path",
    )
    check("system" in key.name, "User-file argument bypasses the system field")
    stmt = with_args.body[0]
    mod = stmt.value.func.value.id
    method = stmt.value.func.attr
    match([stmt], "exit_code = _cli._main()", _cli=mod, _main=method)
    check(not {alias, mod}.intersection(arguments), "Shadowed test import")
    clean(test, {alias, mod})
    imported = imports[mod]
    root, separator, sub = imported.partition(".")
    check(separator and root in rev.modules and imported in rev.modules, "Unverified package")
    for node in body(rev.tree(p)):
        if isinstance(node, ast.ImportFrom):
            check(
                not node.level and node.module in {"unittest.mock", root, root + ".logging_config"},
                "Unverified test import",
            )
            if node.module == "unittest.mock":
                check(
                    all(x.name in {"patch", "MagicMock"} for x in node.names),
                    "Unknown patch symbol",
                )
            elif node.module == root:
                check(
                    all(root + "." + x.name in rev.modules for x in node.names),
                    "Unknown package attribute",
                )
            else:
                check(all(x.name == "setup_logging" for x in node.names), "Unknown logging symbol")
        else:
            check(isinstance(node, ast.FunctionDef), "Unknown test initializer")
    pkg = rev.modules[root]
    check(pkg.endswith("/__init__.py"), "Missing initializer")
    linked = rev.imports(pkg)
    check(linked[sub] == imported, "Missing eager submodule")
    return test, with_args, path, root, sub, method, linked


def package(rev, root, sub, linked, main_path):
    """Resolve the normal package import through an explicit relative prefix."""
    nodes = body(rev.tree(main_path))
    initial = []
    for node in nodes:
        if not isinstance(node, (ast.ImportFrom, ast.Import)):
            break
        initial.append(node)
    match(
        initial,
        """
    import argparse
    import logging
    import os
    import platform
    import re
    import sys
    import tempfile
    import traceback
    from typing import List, Optional, Tuple
    """,
    )
    setup, attempt, logger, *rest = nodes[len(initial) :]
    match(
        [setup], "sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))"
    )
    check(
        isinstance(attempt, ast.Try) and not attempt.orelse and not attempt.finalbody,
        "Unknown import fallback",
    )
    helper = attempt.body[2].names[0].name
    match(
        attempt.body,
        """
    from . import __description__ as DESCRIPTION
    from . import __version__ as VERSION
    from . import _helper, logging_config
    """,
        _helper=helper,
    )
    init = body(rev.tree(rev.modules[root]))
    check(
        all(
            isinstance(n, ast.Assign)
            and isinstance(n.value, ast.Constant)
            and isinstance(n.value.value, str)
            for n in init[:4]
        ),
        "Unverified package metadata",
    )
    check(
        {"__version__", "__description__"} <= {n.targets[0].id for n in init[:4]},
        "Missing CLI metadata",
    )
    check(
        len(init) == 6 and isinstance(init[5], ast.Assign) and init[5].targets[0].id == "__all__",
        "Unknown package initialization",
    )
    match(
        [init[4]], "from . import _helper, logging_config, _command", _helper=helper, _command=sub
    )
    check(
        linked[helper] == root + "." + helper
        and linked["logging_config"] == root + ".logging_config",
        "Competing submodule",
    )
    match([logger], "logger = logging.getLogger(__name__)")
    match(
        [rest[-1]],
        """
    if __name__=="__main__":
        sys.exit(main())
    """,
    )
    for n in rest[:-1]:
        check(isinstance(n, ast.FunctionDef) and not n.decorator_list, "Active CLI definition")
        declaration(rev, main_path, n)
    names = rev.names(main_path)
    check(
        not names.wildcard
        and not any(names.counts[k] for k in ("open", "len", "set", "any", "__getattr__"))
        and all(
            names.counts[k] == 1 for k in ("argparse", "platform", "os", "sys", "logger", "logging")
        ),
        "Competing CLI binding",
    )
    return helper


def logger_prefix(rev, path):
    nodes = body(rev.tree(path))
    match(
        nodes[:8],
        """
    import copy
    import logging
    import platform
    import sys
    from typing import Optional
    logger=logging.getLogger(__name__)
    WINDOWS_MAJOR_VERSION=10
    WINDOWS_BUILD_VERSION=10586
    """,
    )
    cls, setup = nodes[8:]
    check(
        isinstance(cls, ast.ClassDef)
        and cls.name == "ColoredFormatter"
        and not cls.decorator_list
        and not cls.keywords,
        "Unverified logger class",
    )
    expr(one(cls.bases), "logging.Formatter")
    ctor, compat, format_fn = body(cls)
    check(
        ctor.name == "__init__"
        and not ctor.decorator_list
        and compat.name == "_get_color_compatibility"
        and format_fn.name == "format"
        and not format_fn.decorator_list,
        "Unknown logging prerequisite",
    )
    expr(one(compat.decorator_list), "classmethod")
    for fn, names, keywords in [
        (ctor, ["self", "fmt", "use_colors"], "kwargs"),
        (compat, ["cls"], None),
        (setup, ["debug", "no_colors"], None),
        (format_fn, ["self", "record"], None),
    ]:
        args = fn.args
        check(
            isinstance(fn, ast.FunctionDef)
            and [a.arg for a in args.args] == names
            and not args.kwonlyargs
            and not args.posonlyargs
            and not args.vararg
            and (args.kwarg.arg if args.kwarg else None) == keywords,
            "Logging signature",
        )
        clean(fn, {"logging", "platform", "super", "sys", "ColoredFormatter"})

    for fn in (ctor, compat, format_fn, setup):
        declaration(rev, path, fn)
    match(
        body(ctor)[:2],
        """
    super().__init__(fmt, **kwargs)
    self._use_color = use_colors and self._get_color_compatibility()
    """,
    )
    colors = one(body(ctor)[2:])
    check(
        isinstance(colors, ast.Assign)
        and colors.targets[0].attr == "COLORS"
        and isinstance(colors.value, ast.Dict)
        and all(
            isinstance(v, ast.Constant) and type(v.value) is str
            for v in [*colors.value.keys, *colors.value.values]
        ),
        "Dynamic logging setup",
    )
    match(
        [body(compat)[0]],
        """
    if platform.system().lower() != "windows":return True
    """,
    )
    check(setup.name == "setup_logging" and not setup.decorator_list, "Unverified logging setup")
    match(
        body(setup),
        """
    level=logging.DEBUG if debug else logging.INFO
    logging.basicConfig(handlers=[logging.StreamHandler(sys.stderr)],level=level,format=_TEXT,datefmt=_TEXT)
    colored_formatter=ColoredFormatter(fmt=_TEXT,datefmt=_TEXT,use_colors=not no_colors)
    root_logger=logging.getLogger()
    for handler in root_logger.handlers:
        handler.setFormatter(colored_formatter)
    """,
    )


def cli(main, helper):
    rows = body(main)
    match(
        rows[:12],
        """
    parser=argparse.ArgumentParser(description=DESCRIPTION,formatter_class=argparse.RawDescriptionHelpFormatter,epilog=_TEXT)
    parser.add_argument("arguments",nargs="*",help=_TEXT)
    parser.add_argument("-S","--system",action="append",help=_TEXT)
    parser.add_argument("-U","--user",action="append",help=_TEXT)
    parser.add_argument("-u","--username",action="append",help=_TEXT)
    parser.add_argument("-v","--version",action="version",version="%(prog)s "+VERSION)
    parser.add_argument("-d","--debug",action="store_true",help=_TEXT)
    parser.add_argument("-n","--no-colors",action="store_true",help=_TEXT)
    args=parser.parse_args()
    logging_config.setup_logging(args.debug,args.no_colors)
    file_list:List[Tuple[str,bool]]=[]
    temp_files:List[str]=[]
    """,
    )
    for cond, expression in zip(
        rows[12:15], ("args.system", "args.user", "args.username"), strict=True
    ):
        check(isinstance(cond, ast.If) and not cond.orelse, "Unexpected CLI alternative")
        expr(cond.test, expression)
    loop = rows[15]
    check(
        isinstance(loop, ast.For) and not loop.orelse and loop.target.id == "arg",
        "Unknown positional loop",
    )
    expr(loop.iter, "args.arguments")
    present = one(loop.body)
    check(isinstance(present, ast.If), "Unknown path guard")
    expr(present.test, "os.path.exists(arg)")
    match(
        present.body,
        """
    is_system_crontab = (arg == "/etc/crontab" or arg.startswith("/etc/cron.d")
                         or "system" in os.path.basename(arg))
    file_list.append((arg,is_system_crontab))
    """,
    )
    env = rows[16]
    check(isinstance(env, ast.If), "Unverified platform")
    expr(env.test, 'platform.system().lower()=="linux"')
    match(
        env.body,
        """
    _helper.check_daemon()
    _helper.check_permissions()
    is_github=os.getenv("GITHUB_ACTIONS")=="true"
    if not is_github and not any(file_path=="/etc/crontab" for file_path,_ in file_list):
        file_list.insert(0,("/etc/crontab",True))
    """,
        _helper=helper,
    )
    match(
        rows[17:24],
        """
    seen=set()
    unique_file_list:List[Tuple[str,bool]]=[]
    for file_path,is_system in file_list:
        if file_path not in seen:
            seen.add(file_path)
            unique_file_list.append((file_path,is_system))
    file_list=unique_file_list
    total_checked_lines=0
    total_errors=0
    all_errors:List[str]=[]
    """,
    )
    take = rows[24]
    check(
        isinstance(take, ast.For)
        and [x.id for x in take.target.elts] == ["file_path", "is_system_crontab"],
        "File pair",
    )
    expr(take.iter, "file_list")
    gate = one(take.body)
    check(isinstance(gate, ast.If), "Path existence not established")
    expr(gate.test, "os.path.exists(file_path)")
    stmt = gate.body[0]
    reader = stmt.value.func.id
    match(
        [stmt],
        "checked_lines,file_errors = _reader(file_path,is_system_crontab=is_system_crontab)",
        _reader=reader,
    )
    clean(
        main,
        {
            "argparse",
            "os",
            "logging_config",
            "platform",
            reader,
            helper,
            "set",
            "any",
            "DESCRIPTION",
            "VERSION",
        },
    )
    return reader, present.body[0], stmt


def file_loop(reader, helper, short):
    rows = body(reader)
    match(rows[:2], "errors=[]\nchecked_lines=0")
    attempt = rows[2]
    check(
        isinstance(attempt, ast.Try) and not attempt.finalbody and not attempt.orelse,
        "Unverified input read",
    )
    match(
        attempt.body,
        """
    with open(file_path) as f:
        lines=f.readlines()
    """,
    )
    match([rows[3]], "i=0")
    loop = rows[4]
    check(isinstance(loop, ast.While), "Missing consumption")
    expr(loop.test, "i < len(lines)")
    parts = loop.body
    match(
        parts[:2],
        r"""
    line=lines[i].rstrip("\n")
    line_number=i+1
    """,
    )
    check(isinstance(parts[2], ast.If), "Unknown line continuation")
    expr(parts[2].test, r'line.endswith("\\")')
    match(parts[2].orelse, "i+=1")
    match(
        parts[3:8],
        r"""
    if line.startswith((" ","\t")) and not line.strip():continue
    stripped_line=line.strip()
    if not stripped_line:continue
    if stripped_line.startswith("#"):continue
    checked_lines+=1
    """,
    )
    send = parts[8]
    dispatch = send.value.func.attr
    match(
        [send],
        """
    line_errors=_helper._route(line,line_number,os.path.basename(file_path),file_path,is_system_crontab=is_system_crontab)
    """,
        _helper=helper,
        _route=dispatch,
    )
    if short:
        match(
            parts[9:11],
            """
        line_content=_helper.get_line_content(file_path,line_number) if file_path else line
        line_content=_helper.clean_line_for_output(line_content)
        """,
            _helper=helper,
        )
        gate = one(parts[11:])
        check(isinstance(gate, ast.If), "Short-row reporting")
        expr(gate.test, "line_errors")
        match(
            gate.body,
            """
        for error in line_errors:logger.error(error)
        errors.extend(line_errors)
        """,
        )
    clean(reader, {helper, "logger", "open", "len", "os"})
    return dispatch, attempt.body[0], send


def short_prefix(tree, gate):
    """Verify previous incomplete rows can be reported before the witness row."""
    read = function(tree, "get_line_content", "file_path line_number")
    format_line = function(tree, "clean_line_for_output", "line")
    attempt = one(body(read))
    check(isinstance(attempt, ast.Try) and not attempt.finalbody, "Unknown reread")
    match(
        attempt.body,
        r"""
    with open(file_path,encoding="utf-8") as f:
        lines=f.readlines()
        if 1<=line_number<=len(lines):
            return lines[line_number-1].rstrip("\n")
    return ""
    """,
    )
    match(
        body(format_line),
        r"""
    line=line.replace("\t"," ")
    line=re.sub(r" +"," ",line)
    return line
    """,
    )
    clean(read, {"open", "len"})
    clean(format_line, {"re"})
    match(
        gate.body,
        """
    errors.append(f"insufficient fields (minimum {min_fields} required for "
                  f"{'system' if is_system_crontab else 'user'} crontab, found {len(parts)})")
    formatted_errors=[]
    line_content=get_line_content(file_path,line_number) if file_path else line
    line_content=clean_line_for_output(line_content)
    for error in errors:
        formatted_errors.append(f"{file_name} (Line {line_number}): {line_content} # {error}")
    return formatted_errors
    """,
    )


def parse_row(tree, dispatcher, short, target):
    names = {n.targets[0].id: n.value for n in body(tree) if isinstance(n, ast.Assign)}
    for name in ("SYSTEM_CRONTAB_MIN_FIELDS", "SYSTEM_CRONTAB_MAX_FIELDS"):
        expr(names[name], "7")
    rows = body(dispatcher)
    match(rows[:1], "errors:List[str]=[]")
    for index in (1, 2, 5, 7):
        check(
            isinstance(rows[index], ast.If) and (index == 7 or not rows[index].orelse),
            "Unknown row guard",
        )
    expr(
        rows[1].test,
        '"=" in line and not any(char.isdigit() or char in "*@" for char in line.split("=")[0])',
    )
    expr(rows[2].test, 'line.startswith("@")')
    match(
        rows[3:5],
        """
    parts=line.split()
    min_fields=SYSTEM_CRONTAB_MIN_FIELDS if is_system_crontab else USER_CRONTAB_MIN_FIELDS
    """,
    )
    expr(rows[5].test, "len(parts)<min_fields")
    if short:
        short_prefix(tree, rows[5])
    match([rows[6]], "minute,hour,day,month,weekday=parts[:5]")
    expr(rows[7].test, "is_system_crontab")
    branch = rows[7].body
    for i, text in [
        (0, "len(parts)<SYSTEM_CRONTAB_MIN_FIELDS"),
        (3, 'len(parts)>SYSTEM_CRONTAB_MAX_FIELDS and " " not in command'),
        (4, "len(parts)>SYSTEM_CRONTAB_MAX_FIELDS"),
    ]:
        check(isinstance(branch[i], ast.If) and not branch[i].orelse, "System field guard")
        expr(branch[i].test, text)
    match(
        branch[1:3],
        """
    user=parts[5]
    command=" ".join(parts[6:])
    """,
    )
    match([branch[5]], "user_errors=_target(user)", _target=target)
    clean(
        dispatcher,
        {
            "len",
            "any",
            "SYSTEM_CRONTAB_MIN_FIELDS",
            "SYSTEM_CRONTAB_MAX_FIELDS",
            "get_line_content",
            "clean_line_for_output",
            target,
        },
    )
    return rows[7].test, branch[5]


def guard(fn):
    rows = body(fn)
    match(rows[:1], "errors:List[str]=[]")
    platform = 'platform.system().lower()=="windows"'
    if len(rows) == 4:
        check(isinstance(rows[1], ast.If) and not rows[1].orelse, "Unexpected platform test")
        expr(rows[1].test, platform)
        node = rows[2]
        placement = "early"
    else:
        check(len(rows) == 3, "Unknown user validation")
        node = rows[1]
        placement = "late"
    check(isinstance(node, ast.If), "Missing user validation")
    expr(node.test, 'not user or user.startswith("#")')
    next_test = one(node.orelse)
    check(isinstance(next_test, ast.If), "Missing field format test")
    expr(next_test.test, """\u0027"\u0027 in user or "@" in user or " " in user""")
    third = one(next_test.orelse)
    check(isinstance(third, ast.If), "Unknown platform ordering")
    if placement == "late":
        expr(third.test, platform)
    else:
        expr(third.test, "not _lookup(user)", _lookup=third.test.operand.func.id)
    clean(fn, {"platform"})
    return placement, node


def proof(rev, sid, target, inputs):
    test, cli_context, path, root, sub, method, linked = entry(rev, sid, inputs)
    row = first_row(inputs[path])
    main_path = rev.modules[root + "." + sub]
    helper_path, _, name = target.partition("::")
    helper = package(rev, root, sub, linked, main_path)
    check(helper_path == rev.modules[root + "." + helper], "Wrong provider module")
    imports = rev.imports(helper_path)
    check(
        all(imports.get(key) == key for key in ("platform", "logging", "re")),
        "Unverified helper import",
    )
    tree = rev.tree(helper_path)
    top = body(tree)
    match(
        top[:8],
        """
    import logging
    import os
    import platform
    import re
    import subprocess
    import traceback
    from typing import List, Optional
    logger = logging.getLogger(__name__)
    """,
    )
    check(
        all(isinstance(n, (ast.Assign, ast.FunctionDef)) for n in top[8:]), "Extra dispatch import"
    )
    main = function(rev.tree(main_path), method, "")
    rev.check_logger(rev.modules[root + ".logging_config"])
    reader_name, mode, call = cli(main, helper)
    # unittest.mock injects arguments in reverse decorator order.
    check(len(test.decorator_list) == 5, "Unknown mocked options")
    for dec, suffix in zip(
        test.decorator_list,
        [
            sub + ".platform.system",
            sub + ".os.getenv",
            sub + ".os.path.exists",
            helper + ".check_daemon",
            helper + ".check_permissions",
        ],
        strict=True,
    ):
        check(dec.args[0].value == root + "." + suffix, "Mock target drift")
    for mock in ("check_daemon", "check_permissions"):
        function(tree, mock, "")
    reader = function(rev.tree(main_path), reader_name, "file_path is_system_crontab")
    route, opened, send = file_loop(reader, helper, row.short)
    dispatcher = function(tree, route, "line line_number file_name file_path is_system_crontab")
    selected, invoke = parse_row(tree, dispatcher, row.short, name)
    placement, changed = guard(function(tree, name, "user"))
    cli_id = main_path + "::" + method
    read_id = main_path + "::" + reader_name
    line_id = helper_path + "::" + route
    steps = [
        event(
            "test",
            sid,
            test,
            "Linux, file existence and isolated CI environment bound by test patches",
        ),
        event("argument", sid, cli_context, f"One positional path {path}"),
        event(
            "branch",
            cli_id,
            mode,
            "Basename selects the system format and no extra file is inserted",
        ),
        event("invoke", cli_id, call, "Dispatch the one surviving file with system mode enabled"),
        event(
            "argument",
            read_id,
            opened,
            f"Pinned text has {row.short} short records before row {row.number}",
        ),
        event(
            "invoke", read_id, send, f"Send row {row.number} with seven fields, minute {row.minute}"
        ),
        event("branch", line_id, selected, "Use the system branch after the minimum field check"),
        event("invoke", line_id, invoke, f"Validate user {row.user} before checking the minute"),
        event(
            "operation",
            target,
            changed,
            "Enter the edited validation chain with " + placement + " platform guard",
        ),
    ]
    return dict(
        target=target,
        steps=steps,
        path=path,
        row=row.number,
        minute=row.minute,
        user=row.user,
        sha256=hashlib.sha256(inputs[path].encode()).hexdigest(),
        placement=placement,
    )


def inspect(pair, report, supplemental):
    """Only propose missing dependencies. No negative selection rule."""
    if not supplemental or not all(supplemental.get(k) for k in ("base", "head")):
        return {}
    if not any("sys.argv" in text and "patch" in text for text in pair.head.files.values()):
        return {}
    picked = {r.symbol for r in report.recommendations}
    tests = sorted(
        n.id
        for n in report.nodes
        if n.kind == "test"
        and n.id not in picked
        and n.id not in report.changed
        and n.id not in report.removed
    )
    if not tests or len(tests) > LIMITS["paths"]:
        return {}
    try:
        target = one(n.id for n in report.nodes if n.kind == "function" and n.id in report.changed)
        check(
            any(c.symbol == target and c.status == "modified" for c in report.changes),
            "No modified validator",
        )
        sides = [Source(pair.base), Source(pair.head)]
        for rev in sides:
            check(
                not any(p.endswith("conftest.py") for p in rev.files), "Unknown fixture activation"
            )
            check(
                not (
                    {
                        "os",
                        "platform",
                        "unittest",
                        "sys",
                        "logging",
                        "typing",
                        "re",
                        "argparse",
                        "copy",
                        "traceback",
                        "tempfile",
                        "subprocess",
                    }
                    & {k.split(".")[0] for k in rev.modules}
                ),
                "Competing standard library",
            )
    except DECLINE:
        return {}
    result = {}
    for sid in tests:
        if "sys.argv" not in pair.head.files[sid.partition("::")[0]]:
            continue
        try:
            before, after = (
                proof(rev, sid, target, supplemental[key])
                for rev, key in zip(sides, ("base", "head"), strict=True)
            )
            check(before["placement"] != after["placement"], "No platform guard move")
            result[sid] = dict(
                action="add",
                kind="inputs",
                contract=None,
                before=before,
                after=after,
                reason="A system record reaches the user guard before minute validation.",
            )
        except DECLINE as exc:
            result[sid] = dict(
                action="retain",
                kind="inputs",
                contract=None,
                reason=str(exc)[:180]
                if isinstance(exc, (Blocked, ValueError))
                else "Unsupported CLI path",
            )
    return result
