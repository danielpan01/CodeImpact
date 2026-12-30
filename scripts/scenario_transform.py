"""Rewrite one analyzed change without altering its meaning, or break one premise of a proof.

python -m scripts.scenario_transform --smoke | --full [--cases DIR] [--parts DIR] [--jobs N]

A rewrite edits text at exact syntax spans, alike in both revisions, and refuses when its
precondition does not hold. The text stays inert. It is parsed and never imported or run.
"""

import argparse
import ast
import asyncio
import builtins
import collections.abc
import configparser
import contextlib
import copy
import csv
import dataclasses
import datetime
import decimal
import enum
import fractions
import functools
import hashlib
import html.parser
import http.client
import http.server
import inspect
import io
import itertools
import json
import logging.handlers
import math
import operator
import os
import pathlib
import queue
import random
import re
import shutil
import socket
import sqlite3
import string
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import tokenize
import traceback
import types
import typing
import unittest.mock
import urllib.error
import urllib.parse
import urllib.request
import uuid
import warnings
import weakref
import xml.etree.ElementTree
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import cached_property, lru_cache
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/scenario_transform.json"
SMOKE = ROOT / "reports/scenario_transform_smoke.json"
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFS = (*FUNCS, ast.ClassDef)
WORD = re.compile(r"[^\W\d]\w*")
LAYOUTS = ("src", "lib", "python")
RUNNER = re.compile(r"(pytest_|setup|teardown|setUp|tearDown|asyncSetUp|asyncTearDown|load_tests)")


NO_SYNTAX = "source does not parse"


class Refused(ValueError):
    """The stated precondition does not hold, so there is no equivalent rewrite."""


@dataclass(frozen=True)
class Triple:
    """Two snapshots, each `path -> text`, and one collected test definition."""

    base: dict
    head: dict
    test: str
    more: tuple = ()  # further test identifiers that follow every rewrite

    @property
    def sides(self):
        return self.base, self.head

    @cached_property
    def words(self):
        return Words(self)

    def each(self, edit):
        """Apply `edit(path, text)` to every file of both revisions."""
        return self.next(*({p: edit(p, t) for p, t in s.items()} for s in self.sides))

    def next(self, base, head, place=None):
        """The same tests over new snapshots. `place` maps an identifier that has to move."""
        if len(base) != len(self.base) or len(head) != len(self.head):
            raise Refused("two files would share one path")
        ids = [place(t) if place else t for t in (self.test, *self.more)]
        return Triple(base, head, ids[0], tuple(ids[1:]))


# Syntax with exact places


class File:
    """One parsed text. Syntax columns count UTF-8 bytes, so every offset here does too."""

    def __init__(self, text):
        self.source = text.replace("\r\n", "\n").replace("\r", "\n")
        self.raw = self.source.encode()
        self.tree = ast.parse(self.source)
        self.lines = [0]
        for line in self.raw.split(b"\n"):
            self.lines.append(self.lines[-1] + len(line) + 1)

    def at(self, line, column):
        return self.lines[line - 1] + column

    def span(self, node):
        first = node
        if isinstance(node, DEFS) and node.decorator_list:
            first = min(node.decorator_list, key=lambda d: d.lineno)
            return self.lines[first.lineno - 1] + self.margin(first), self.end(node)
        return self.at(first.lineno, first.col_offset), self.end(node)

    def end(self, node):
        return self.at(node.end_lineno, node.end_col_offset)

    def margin(self, node):
        line = self.raw[self.lines[node.lineno - 1] : self.lines[node.lineno]]
        return len(line) - len(line.lstrip())

    def text(self, node):
        start, end = self.span(node)
        return self.raw[start:end].decode()

    def alone(self, stmt):
        """Does the statement own its lines, apart from a trailing comment?"""
        start, end = self.span(stmt)
        head = self.raw[:start].rpartition(b"\n")[2]
        tail = self.raw[end:].partition(b"\n")[0].strip()
        return not head.strip() and (not tail or tail.startswith(b"#"))

    def splice(self, edits):
        """Replace byte ranges. Overlapping requests have no single meaning."""
        out, at = [], 0
        for start, end, new in sorted(edits):
            if start < at:
                raise Refused("overlapping edits")
            out += [self.raw[at:start], new.encode()]
            at = end
        return b"".join([*out, self.raw[at:]]).decode()

    @cached_property
    def names(self):
        """Every identifier token with its byte offset."""
        out = []
        lines = self.source.split("\n")
        for token in tokenize.generate_tokens(io.StringIO(self.source).readline):
            if token.type == tokenize.NAME:
                row, column = token.start
                out.append((token.string, self.at(row, len(lines[row - 1][:column].encode()))))
        return out

    @cached_property
    def docs(self):
        """Documentation texts. No rewrite may create, move or edit one."""
        out = set()
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.Module, *DEFS)) and ast.get_docstring(node, False) is not None:
                out.add(id(node.body[0].value))
        return out

    @cached_property
    def notes(self):
        """Every node inside an annotation."""
        out = set()
        for node in ast.walk(self.tree):
            for note in (getattr(node, "annotation", None), getattr(node, "returns", None)):
                if isinstance(note, ast.AST):
                    out |= {id(x) for x in ast.walk(note)}
        return out

    @cached_property
    def spelled(self):
        """Texts that Python or the runner resolves as identifiers."""
        out = {}
        for node in ast.walk(self.tree):
            picked = []
            if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and node.value:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                if {getattr(t, "id", None) for t in targets} & {"__all__", "__slots__"}:
                    picked = [node.value]
            elif isinstance(node, ast.Call):
                picked = lookups(node)
            for top in picked:
                for x in ast.walk(top):
                    if isinstance(x, ast.Constant) and isinstance(x.value, str):
                        out[id(x)] = node
        for node in ast.walk(self.tree):
            if id(node) in self.notes and isinstance(node, ast.Constant):
                out[id(node)] = None
        return {k: v for k, v in out.items() if k not in self.docs}

    @cached_property
    def quoted(self):
        """Nodes inside a formatted string, where offsets and line breaks are special."""
        return {
            id(x) for n in ast.walk(self.tree) if isinstance(n, ast.JoinedStr) for x in ast.walk(n)
        }

    def bodies(self):
        """Every statement list with its owner."""
        for node in ast.walk(self.tree):
            for value in vars(node).values():
                if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                    yield node, value


@lru_cache(maxsize=2048)
def parsed(text):
    try:
        return File(text)
    except (SyntaxError, ValueError, RecursionError) as error:
        raise Refused(f"{NO_SYNTAX}: {type(error).__name__}") from None


def called(node):
    """The last identifier of a callee."""
    fn = node.func
    return getattr(fn, "attr", getattr(fn, "id", ""))


def lookups(node):
    """Arguments of one call that name a definition."""
    name, args = called(node), node.args
    kw = {k.arg: k.value for k in node.keywords}
    if name in ("getattr", "hasattr", "setattr", "delattr", "object"):
        dotted = args and isinstance(args[0], ast.Constant)
        return args[:1] if dotted else args[1:2]
    if name in ("patch", "import_module", "getLogger", "importorskip"):
        return args[:1]
    if name in ("usefixtures", "getfixturevalue", "attrgetter"):
        return args
    if name == "parametrize":
        return [*args[:1], *(kw[k] for k in ("argnames", "indirect") if k in kw)]
    return [kw["name"]] if name == "fixture" and "name" in kw else []


def shape(node, words=None, texts=()):
    """A comparable syntax tree, optionally as a consistent renaming has to leave it."""
    if isinstance(node, list):
        return [shape(x, words, texts) for x in node]
    if not isinstance(node, ast.AST):
        if words and isinstance(node, str):
            return ".".join(words.get(w, w) for w in node.split("."))
        return node if isinstance(node, str) else repr(node)
    if isinstance(node, ast.Constant):
        value = node.value
        if words and id(node) in texts:
            value = WORD.sub(lambda m: words.get(m[0], m[0]), value)
        return ("Constant", repr(value))
    fields = [shape(v, words, texts) for k, v in ast.iter_fields(node) if k != "kind"]
    return (type(node).__name__, *fields)


def keep(old, new):
    """A layout edit has to leave the tree alone."""
    if shape(parsed(old).tree) != shape(parsed(new).tree):
        raise Refused("the layout edit would change the program")
    return new


@lru_cache(maxsize=256)
def statements(text):
    """Every statement without the blocks below it. An import counts once for each name."""
    out, blocks = Counter(), (ast.stmt, ast.excepthandler, ast.match_case)
    for node in ast.walk(parsed(text).tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            where = getattr(node, "module", None), getattr(node, "level", 0)
            out.update((*where, a.name, a.asname) for a in node.names)
        elif isinstance(node, blocks):
            own = [v for _, v in ast.iter_fields(node) if not isinstance(v, list)]
            own += [x for _, v in ast.iter_fields(node) if isinstance(v, list) for x in v]
            out[repr([shape(x) for x in own if not isinstance(x, blocks)])] += 1
    return out


def apart(triple):
    """How many statements only one of the two revisions has."""
    total = 0
    for path in triple.base.keys() | triple.head.keys():
        a, b = (side.get(path, "") for side in triple.sides)
        if a != b:
            a, b = statements(a), statements(b)
            total += (a - b).total() + (b - a).total()
    return total


def moved(old, new, reason):
    """A rewrite has to change something, to parse and to keep each difference of the revisions."""
    if (old.base, old.head) == (new.base, new.head):
        raise Refused(reason)
    for side in new.sides:
        for text in side.values():
            parsed(text)
    if apart(new) < apart(old):
        raise Refused("a difference between the revisions would vanish")
    return new


def stem(triple):
    """Letters that no path or text of either revision contains."""
    seen = "\n".join(x for s in triple.sides for pair in s.items() for x in pair).lower()
    out = "zq"
    while out in seen:
        out += "q"
    return out


# Module identity


def locate(paths, near, name):
    """The captured file of an absolute module name, or None.

    The runner also searches the folder of a file that belongs to no package.
    """
    folder = near.rpartition("/")[0]
    own = [f"{folder}/"] if folder and f"{folder}/__init__.py" not in paths else []
    inner = name.replace(".", "/")
    for root in ("", *(f"{x}/" for x in LAYOUTS), *own):
        for tail in (".py", "/__init__.py"):
            if root + inner + tail in paths:
                return root + inner + tail
    return None


def package(paths, path):
    """Dotted parts of the package that holds this file, seen from its import root."""
    folder = path.split("/")[:-1]
    parts = []
    while folder and "/".join([*folder, "__init__.py"]) in paths:
        parts.insert(0, folder.pop())
    return parts


def absolute(paths, near, node):
    """The absolute dotted name of a `from` import, or None outside a package."""
    if not node.level:
        return node.module
    parts = package(paths, near)
    if node.level - 1 >= len(parts):
        return None
    parts = parts[: len(parts) - node.level + 1]
    return ".".join([*parts, *([node.module] if node.module else [])])


def source_of(paths, near, node):
    """The captured file that a `from` import reads, or None."""
    name = absolute(paths, near, node)
    if name:
        return locate(paths, near, name)
    folder = near.split("/")[: -node.level]
    inner = "/".join([*folder, *(node.module or "").split(".")]).strip("/")
    return next((p for p in (f"{inner}.py", f"{inner}/__init__.py") if p in paths), None)


@lru_cache(maxsize=2048)
def declared(text):
    """Names that a module body binds, conditional statements included."""
    out, pending = set(), list(parsed(text).tree.body)
    while pending:
        node = pending.pop()
        if isinstance(node, DEFS):
            out.add(node.name)
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out |= {a.asname or a.name.partition(".")[0] for a in node.names}
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            out.add(node.id)
        elif isinstance(node, ast.Global):
            out |= set(node.names)
        pending += ast.iter_child_nodes(node)
    return frozenset(out)


# Which spellings are private to the project


@lru_cache(maxsize=1)
def vocabulary():
    """Names that builtin, standard-library and runner objects already carry."""
    out = set(dir(builtins)) | set(
        """fixture mark raises param approx skip fail importorskip value match node config session
        module cls instance addfinalizer returncode stdout stderr status headers code reason msg
        args kwargs self""".split()
    )
    for value in vars(builtins).values():
        out |= set(dir(value))
    for module in STANDARD:
        out |= {*module.__name__.split("."), *dir(module)}
        for value in vars(module).values():
            if isinstance(value, type):
                out |= set(dir(value))
    return frozenset(out)


STANDARD = (
    *(argparse, ast, asyncio, collections, collections.abc, configparser, contextlib, copy, csv),
    *(dataclasses, datetime, decimal, enum, fractions, functools, hashlib, html, html.parser, http),
    *(http.client, http.server, inspect, io, itertools, json, logging, logging.handlers, math),
    *(operator, os, os.path, pathlib, queue, random, re, shutil, socket, sqlite3, string),
    *(subprocess, sys, tempfile, textwrap, threading, time, tokenize, traceback, types, typing),
    *(unittest, unittest.mock, urllib, urllib.error, urllib.parse, urllib.request, uuid, warnings),
    *(weakref, xml.etree.ElementTree, zipfile),
)


PLAIN = {*dir(builtins), "ABC", "Generic", "Protocol", "TestCase", "IsolatedAsyncioTestCase"}
LISTED = {"Enum", "IntEnum", "StrEnum", "Flag", "IntFlag", "NamedTuple", "TypedDict"}
RUNNERS = {"pytest", "mock"}
MOCKS = {"Mock", "MagicMock", "AsyncMock", "SimpleNamespace"}
REFLECTION = set(
    """globals locals vars eval exec dir __dict__ getmembers asdict astuple fields signature
    get_type_hints getfullargspec __annotations__ _asdict _fields __getattr__ __getattribute__
    __setattr__ __delattr__ __dataclass_fields__ getsource""".split()
)


class Words:
    """What binds each identifier of both revisions, and why its spelling may matter outside.

    A name that every use resolves inside the snapshots can be respelled everywhere at once.
    Anything read from text, by an outside library or by reflection keeps its spelling.
    """

    def __init__(self, triple):
        self.kinds = defaultdict(set)
        self.fixed = {}
        self.barrier = None
        self.names_read = None
        self.params = defaultdict(set)
        self.wanted, self.provided = set(), set()
        self.given = []
        self.bases = defaultdict(set)
        self.members = defaultdict(set)
        self.outside = set()  # imported packages that are neither captured nor standard
        self.loose = set()  # attributes of an object that is not known to be a captured module
        for files in triple.sides:
            self.paths(files)
            for path in sorted(files):
                self.origin = self.origins(files, path)
                self.outside |= {
                    top
                    for top in self.origin.values()
                    if top and top not in sys.stdlib_module_names and top not in RUNNERS
                }
                self.file = parsed(files[path])
                self.imports(files, path)
                self.visit(self.file.tree, "module", None)
                self.strings(files, path)
        self.settle()

    def fix(self, name, reason):
        self.fixed.setdefault(name, reason)

    def paths(self, files):
        for path in files:
            *folders, last = path.split("/")
            for i, folder in enumerate(folders):
                if "/".join([*folders[: i + 1], "__init__.py"]) in files:
                    self.kinds[folder].add("package")
                else:
                    self.fix(folder, "names a layout folder")
            name = last.partition(".")[0]
            if name in ("__init__", "__main__", "conftest", "setup", "manage", "tests", "test"):
                self.fix(name, "names a special file")
            elif not last.endswith(".py") or name.endswith("_test"):
                self.fix(name, "names a special file")
            else:
                self.kinds[name].add("module")

    @staticmethod
    def origins(files, path):
        """Local names that hold something from outside the snapshots."""
        out = {}
        for node in ast.walk(parsed(files[path]).tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    top = a.name if a.asname else a.name.partition(".")[0]
                    inside = locate(files, path, a.name) or locate(files, path, top)
                    out[a.asname or top] = None if inside else a.name.partition(".")[0]
            elif isinstance(node, ast.ImportFrom):
                inside = source_of(files, path, node)
                for a in node.names:
                    top = (node.module or "").partition(".")[0]
                    out[a.asname or a.name] = None if inside else top or "."
        return out

    def imports(self, files, path):
        for node in ast.walk(self.file.tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if locate(files, path, a.name) is None:
                        for part in a.name.split("."):
                            self.fix(part, "imported from outside")
                    if a.asname:
                        self.kinds[a.asname].add("variable")
            elif isinstance(node, ast.ImportFrom):
                found = source_of(files, path, node)
                for part in (node.module or "").split(".") if found is None else ():
                    self.fix(part, "imported from outside")
                for a in node.names:
                    if a.asname:
                        self.kinds[a.asname].add("variable")
                    if found is None:
                        whole = absolute(files, path, node)
                        inner = whole and locate(files, path, f"{whole}.{a.name}")
                        if inner is None:
                            self.fix(a.name, "imported from outside")
                    elif a.name != "*" and a.name not in declared(files[found]):
                        folder = found.removesuffix("__init__.py")
                        if not {f"{folder}{a.name}.py", f"{folder}{a.name}/__init__.py"} & set(
                            files
                        ):
                            self.fix(a.name, "imported without a captured definition")

    def root(self, node):
        """The outside module at the start of an attribute chain, or None."""
        while isinstance(node, (ast.Attribute, ast.Call, ast.Subscript)):
            node = node.func if isinstance(node, ast.Call) else node.value
        return self.origin.get(node.id) if isinstance(node, ast.Name) else None

    def visit(self, node, scope, owner):
        for child in ast.iter_child_nodes(node):
            self.enter(child, scope, owner)

    def enter(self, node, scope, owner):
        if isinstance(node, FUNCS):
            self.function(node, scope, owner)
            return
        if isinstance(node, ast.ClassDef):
            self.kinds[node.name].add("class")
            for b in node.bases:
                b = b.value if isinstance(b, ast.Subscript) else b
                last = getattr(b, "attr", getattr(b, "id", "?"))
                self.bases[node.name].add((last, self.root(b)))
            for d in node.decorator_list:
                self.decorator(d, node.name)
            self.visit(node, "class", node.name)
            return
        if isinstance(node, ast.arg):
            self.kinds[node.arg].add("variable")
        elif isinstance(node, ast.Name):
            if not isinstance(node.ctx, ast.Load):
                self.kinds[node.id].add("variable")
                if scope == "class":
                    self.members[owner].add(node.id)
                    if node.id == "pytestmark":
                        self.fix(node.id, "read by the runner")
            elif node.id in REFLECTION:
                self.barrier = self.barrier or f"names are read as data by {node.id}"
        elif isinstance(node, ast.Attribute):
            if node.attr in REFLECTION:
                self.barrier = self.barrier or f"names are read as data by {node.attr}"
            if node.attr in ("__name__", "__qualname__", "typename"):
                self.names_read = "definition names are read as text"
            if self.root(node.value) is not None:
                self.fix(node.attr, "attribute of an outside object")
            elif self.origin.get(getattr(node.value, "id", ""), "?") is not None:
                self.loose.add(node.attr)
            if isinstance(node.ctx, ast.Store):
                self.kinds[node.attr].add("variable")
                if owner and isinstance(node.value, ast.Name) and node.value.id == "self":
                    self.members[owner].add(node.attr)
        elif isinstance(node, ast.Call):
            self.call(node)
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and node.name:
            self.kinds[node.name].add("variable")
        elif isinstance(node, (ast.MatchClass, ast.MatchMapping)):
            for name in (*getattr(node, "kwd_attrs", ()), getattr(node, "rest", None) or "_"):
                self.fix(name, "named by a match pattern")
        elif isinstance(node, (ast.TypeAlias, ast.TypeVar, ast.ParamSpec, ast.TypeVarTuple)):
            self.barrier = self.barrier or "type parameters"
        self.visit(node, scope, owner)

    def function(self, node, scope, owner):
        self.kinds[node.name].add("function")
        a = node.args
        names = {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)}
        self.params[node.name] |= names
        if scope == "class":
            self.members[owner].add(node.name)
            if node.name in ("__init__", "__new__"):
                self.params[owner] |= names
        if RUNNER.match(node.name):
            self.fix(node.name, "read by the runner")
        fixture = False
        for d in node.decorator_list:
            fixture |= "fixture" in ast.dump(d)
            for name in {node.name} | names if self.decorator(d, node.name) else ():
                self.fix(name, "read by an outside decorator")
        if fixture:
            self.provided.add(node.name)
        if fixture or node.name.startswith(("test", "pytest_")):
            self.wanted |= names - {"self", "cls"}
        self.visit(node, "function", owner)

    def decorator(self, node, name):
        """Does an unknown outside decorator receive this definition?"""
        top = self.root(node)
        if top is None or top in sys.stdlib_module_names or top in RUNNERS:
            return False
        self.fix(name, "read by an outside decorator")
        return True

    def call(self, node):
        name = called(node)
        for k in node.keywords:
            if k.arg:
                self.given.append((name, k.arg))
        if name in ("getattr", "setattr", "hasattr", "delattr") and len(node.args) > 1:
            if not isinstance(node.args[1], ast.Constant):
                self.barrier = self.barrier or "attributes are looked up by a computed name"

    def strings(self, files, path):
        """Every word of a text keeps its spelling unless the text itself names a definition."""
        spelled = self.file.spelled
        for node in ast.walk(self.file.tree):
            if not isinstance(node, ast.Constant) or id(node) in self.file.docs:
                continue
            if isinstance(node.value, bytes):
                value = node.value.decode("latin-1")
            elif isinstance(node.value, str):
                value = node.value
            else:
                continue
            call = spelled.get(id(node), node)
            inside = call is not node
            if inside and isinstance(call, ast.Call):
                name = called(call)
                if name == "parametrize":
                    self.provided |= set(WORD.findall(value))
                if name in ("getattr", "hasattr", "setattr", "delattr", "object", "patch"):
                    owner = call.args[0]
                    if isinstance(owner, ast.Constant):
                        inside = locate(files, path, value.partition(".")[0]) is not None
                    else:
                        inside = self.root(owner) is None
                elif name in ("import_module", "getLogger", "importorskip"):
                    inside = locate(files, path, value) is not None
            if not inside or not re.fullmatch(r"[\w.,\[\]| ]*", value):
                for word in WORD.findall(value):
                    self.fix(word, "spelled in text")

    def settle(self):
        """Joint facts that need every file first."""
        hosted = {
            c
            for c, bases in self.bases.items()
            for name, top in bases
            if name not in PLAIN | LISTED
            and (top is not None and top not in sys.stdlib_module_names or name == "?")
        }
        fields = {c for c, bases in self.bases.items() if {n for n, _ in bases} & LISTED}
        size = -1
        while size != len(hosted) + len(fields):
            size = len(hosted) + len(fields)
            for c, bases in self.bases.items():
                parents = {n for n, _ in bases}
                hosted |= {c} if parents & hosted else set()
                fields |= {c} if parents & fields else set()
                for p in parents & self.params.keys():
                    self.params[c] |= self.params[p]
        for c in sorted(hosted | fields):
            self.fix(c, "read by an outside base class")
            for name in sorted(self.members[c]):
                self.fix(name, "read by an outside base class")
        for c in self.bases:
            self.params[c] |= self.members[c]
        for name in sorted(self.loose) if self.outside else ():
            self.fix(name, "may be an attribute of an outside object")
        for name in sorted(self.wanted - self.provided):
            self.fix(name, "outside fixture")
        for callee, name in self.given:
            if name not in self.params.get(callee, ()) and callee not in MOCKS:
                self.fix(name, "keyword of an outside or open signature")

    def why(self, name, kind):
        if name.startswith("__") or name == "_":
            return "reserved spelling"
        if kind not in ("module", "package") and self.barrier:
            return self.barrier
        if kind in ("function", "class") and self.names_read:
            return self.names_read
        if name in self.fixed:
            return self.fixed[name]
        return "shared with an outside object" if name in vocabulary() else None

    def eligible(self, kind):
        names = sorted(n for n, kinds in self.kinds.items() if kind in kinds)
        reasons = {n: self.why(n, kind) for n in names}
        free = [n for n in names if reasons[n] is None]
        if not free:
            raise Refused(next(iter(reasons.values()), None) or f"no {kind} is defined")
        return free


def spelling(root, name, i):
    """A new name that keeps what Python and the runner read from the old one."""
    lead = re.match(r"_?(?:test_?|Test)?", name)[0]
    word = f"{root}{i}"
    if name.isupper():
        return lead + word.upper()
    return lead + (word.capitalize() if name[len(lead) :][:1].isupper() else word)


def respell(file, words):
    """Replace whole identifiers in code and in texts that name definitions."""
    edits = [(at, at + len(w.encode()), words[w]) for w, at in file.names if w in words]
    texts = {
        id(x): x
        for x in ast.walk(file.tree)
        if id(x) in file.spelled and set(WORD.findall(str(x.value))) & words.keys()
    }
    for node in texts.values():
        new = WORD.sub(lambda m: words.get(m[0], m[0]), file.text(node))
        edits.append((*file.span(node), new))
    out = file.splice(edits)
    if shape(parsed(out).tree) != shape(file.tree, words, texts.keys()):
        raise Refused("a spelling is not a plain identifier")
    return out


def rename(triple, kind):
    """Respell every private name of one kind, in code, paths and the test identifier."""
    root = stem(triple)
    words = {n: spelling(root, n, i) for i, n in enumerate(triple.words.eligible(kind))}

    def path_of(path):
        parts = path.removesuffix(".py").split("/")
        return "/".join(words.get(p, p) for p in parts) + (".py" if path.endswith(".py") else "")

    def place(test):
        path, _, qual = test.partition("::")
        return f"{path_of(path)}::{'.'.join(words.get(p, p) for p in qual.split('.'))}"

    sides = [{path_of(p): respell(parsed(t), words) for p, t in s.items()} for s in triple.sides]
    return triple.next(*sides, place)


def rename_functions(triple):
    """Functions, methods and tests whose every use is inside the snapshots."""
    return rename(triple, "function")


def rename_classes(triple):
    """Classes whose name no outside base, decorator or text reads."""
    return rename(triple, "class")


def rename_variables(triple):
    """Variables, parameters and attributes that no outside signature or text names."""
    return rename(triple, "variable")


def rename_modules(triple):
    """Module files whose name occurs only in resolvable imports, attributes and dotted texts."""
    return rename(triple, "module")


def rename_packages(triple):
    """Package folders under the same condition."""
    return rename(triple, "package")


def rename_locals(triple):
    """Local names of one function, in non-ASCII letters that move every later byte column.

    The function binds the name itself in every revision that mentions it there, and no nested
    parameter, import, class or namespace read sees it. The same function gets the same names in
    both revisions, and no two functions share one.
    """
    root = stem(triple)
    allowed = []
    for files in triple.sides:
        table = {}
        for path, text in files.items():
            for qual, fn in outermost(parsed(text).tree):
                inner = (x for stmt in fn.body for x in ast.walk(stmt))
                read = {x.id for x in inner if isinstance(x, ast.Name)}
                table[path, qual] = dict.fromkeys(read, False) | private(fn)
        allowed.append(table)
    known = {}
    for key in sorted(allowed[0].keys() | allowed[1].keys()):
        tables = [t[key] for t in allowed if key in t]
        free = {n for t in tables for n in t if all(u.get(n, True) for u in tables)}
        known[key] = {n: f"{root}é{len(known)}n{i}" for i, n in enumerate(sorted(free))}

    def edit(path, text):
        file, edits, names = parsed(text), [], {}
        for qual, fn in outermost(file.tree):
            words = known[path, qual]
            for node in (x for stmt in fn.body for x in ast.walk(stmt)):
                if isinstance(node, ast.Name) and node.id in words:
                    edits.append((*file.span(node), words[node.id]))
                    names[id(node)] = words[node.id]
        out = file.splice(edits)
        if names and local_shape(file.tree, names) != local_shape(parsed(out).tree, {}):
            raise Refused("a local name is part of a formatted text")
        return out if names else text

    return moved(triple, triple.each(edit), "no function has a private local name")


def local_shape(node, names):
    if isinstance(node, list):
        return [local_shape(x, names) for x in node]
    if isinstance(node, ast.AST):
        if isinstance(node, ast.Name):
            return ("Name", names.get(id(node), node.id), type(node.ctx).__name__)
        fields = [local_shape(v, names) for k, v in ast.iter_fields(node) if k != "kind"]
        return (type(node).__name__, *fields)
    return repr(node)


def outermost(tree):
    """Functions that no other function encloses, with a unique qualified name."""
    out, pending = {}, [("", tree)]
    while pending:
        prefix, node = pending.pop()
        for child in ast.iter_child_nodes(node):
            if isinstance(child, FUNCS):
                name = prefix + child.name
                out[name] = None if name in out else child
            else:
                inner = f"{prefix}{child.name}." if isinstance(child, ast.ClassDef) else prefix
                pending.append((inner, child))
    return sorted((k, v) for k, v in out.items() if v is not None)


def private(fn):
    """Names stored by this function, each with whether every use is a plain local name."""
    bound, closed = {}, set()
    pending = [(x, True) for x in fn.body]
    while pending:
        node, own = pending.pop()
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and own:
            bound.setdefault(node.id, True)
        own &= not isinstance(node, (*DEFS, ast.Lambda, *COMPREHENSIONS))
        pending += [(x, own) for x in ast.iter_child_nodes(node)]
    for node in ast.walk(fn):
        if isinstance(node, ast.arg):
            closed.add(node.arg)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            closed |= set(node.names)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            closed |= {a.asname or a.name.partition(".")[0] for a in node.names}
        elif isinstance(node, (*DEFS, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            closed.add(node.name)
        elif isinstance(node, ast.MatchMapping):
            closed.add(node.rest)
        if isinstance(node, ast.ClassDef):
            closed |= {
                x.id
                for x in ast.walk(node)
                if isinstance(x, ast.Name) and not isinstance(x.ctx, ast.Load)
            }
        if isinstance(node, ast.Name) and node.id in ("locals", "vars", "eval", "exec", "dir"):
            return dict.fromkeys(bound, False)
    return {n: n not in closed for n in bound}


COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


# Imports


def shortened(files):
    """Does a file import an inner package without the packages around it?

    An import path that is set elsewhere allows that. The full name would then load a second copy,
    so a relative import has to stay relative.
    """
    folders = [p.rpartition("/")[0] for p in files if p.endswith("/__init__.py")]
    inner = {f.rpartition("/")[2] for f in folders if f.rpartition("/")[0] in folders}
    for path, text in files.items():
        for node in ast.walk(parsed(text).tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module]
            for top in (name.partition(".")[0] for name in names):
                if top in inner - sys.stdlib_module_names and locate(files, path, top) is None:
                    return True
    return False


def respell_imports(triple):
    """Turn relative imports into absolute ones and the reverse, inside regular packages."""
    if any(map(shortened, triple.sides)):
        raise Refused("a package may load under a shorter name")

    def edit(paths, path, text):
        file, edits, here = parsed(text), [], package(paths, path)
        for node in ast.walk(file.tree):
            if not isinstance(node, ast.ImportFrom) or not here or node.module == "__future__":
                continue
            name = absolute(paths, path, node)
            found = source_of(paths, path, node)
            if name is None or found is None or package(paths, found)[:1] != here[:1]:
                continue
            if node.level:
                if locate(paths, path, name) != found:
                    continue
                new = name
            else:
                parts = name.split(".")
                same = 0
                while same < min(len(parts), len(here)) and parts[same] == here[same]:
                    same += 1
                if not same:
                    continue
                new = "." * (len(here) - same + 1) + ".".join(parts[same:])
            start = file.span(node)[0]
            head = re.match(rb"from\s*([.\s]*[\w.]*)\s*import\b", file.raw[start:])
            if head:
                edits.append((start, start + head.end(), f"from {new} import"))
        return file.splice(edits)

    sides = [{p: edit(s, p, t) for p, t in s.items()} for s in triple.sides]
    return moved(triple, triple.next(*sides), "no import inside a regular package")


def split_imports(triple):
    """Give every imported name its own statement."""

    def edit(path, text):
        file, edits = parsed(text), []
        for node in ast.walk(file.tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and len(node.names) > 1:
                if not file.alone(node):
                    continue
                margin = " " * node.col_offset
                head = "import "
                if isinstance(node, ast.ImportFrom):
                    head = f"from {'.' * node.level}{node.module or ''} import "
                lines = [head + ast.unparse(a) for a in node.names]
                edits.append((*file.span(node), f"\n{margin}".join(lines)))
        return file.splice(edits)

    return moved(triple, triple.each(edit), "no statement imports two names")


def plain_uses(file, name):
    """Loads of a module-level import, or None when anything else in the file owns the name."""
    uses = []
    for node in ast.walk(file.tree):
        if isinstance(node, ast.Name) and node.id == name:
            if not isinstance(node.ctx, ast.Load):
                return None
            uses.append(node)
        elif isinstance(node, ast.arg) and node.arg == name:
            return None
        elif isinstance(node, (*DEFS, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            if node.name == name:
                return None
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and name in node.names:
            return None
        elif isinstance(node, ast.MatchMapping) and node.rest == name:
            return None
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) not in file.docs and name in WORD.findall(node.value):
                return None
    return uses


@lru_cache(maxsize=2048)
def fixtures(text):
    """Functions that the runner registers and finds by name."""
    return frozenset(
        node.name
        for node in ast.walk(parsed(text).tree)
        if isinstance(node, FUNCS) and any("fixture" in ast.dump(d) for d in node.decorator_list)
    )


@lru_cache(maxsize=2048)
def mentions(text):
    """Attributes and words of texts, which may look up a name of another file."""
    out = set()
    for node in ast.walk(parsed(text).tree):
        if isinstance(node, ast.Attribute):
            out.add(node.attr)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            out |= set(WORD.findall(node.value))
        elif isinstance(node, ast.Name) and node.id in REFLECTION:
            out.add("*")
    return frozenset(out)


def closed_imports(files):
    """path -> [(statement, alias, uses)] of unconditional imports that only their file reads."""
    users = Counter(w for text in files.values() for w in mentions(text))
    named = {name for text in files.values() for name in fixtures(text)}
    taken = defaultdict(set)
    for path, text in files.items():
        for node in ast.walk(parsed(text).tree):
            if isinstance(node, ast.ImportFrom):
                taken[source_of(files, path, node)] |= {a.name for a in node.names}
    out = {path: [] for path in files}
    for path, text in files.items():
        # Names of a configuration file are fixtures of other files.
        if users["*"] or "*" in taken[path] or path.endswith("conftest.py"):
            continue
        file, own = parsed(text), mentions(text)
        counts = Counter(
            a.asname or a.name.partition(".")[0]
            for n in ast.walk(file.tree)
            if isinstance(n, (ast.Import, ast.ImportFrom))
            for a in n.names
        )
        for stmt in file.tree.body:
            if not isinstance(stmt, ast.ImportFrom) or stmt.module == "__future__":
                continue
            for a in stmt.names:
                name = a.asname or a.name
                seen = name in named or name in taken[path] or users[name] > (name in own)
                if seen or name == "*" or counts[name] != 1:
                    continue
                if RUNNER.match(name) or name.startswith(("test", "Test")):
                    continue
                uses = plain_uses(file, name)
                if uses is not None:
                    out[path].append((stmt, a, uses))
    return out


def common(triple, tables):
    """Keys that every revision holding the file accepts, numbered alike in both.

    `tables` maps, for each revision, a path to its accepted keys. A key that only one revision
    accepts would be spelled differently in the two and look like a change.
    """
    rows = {}
    for path in sorted(triple.base.keys() | triple.head.keys()):
        sides = [(t[path], s[path]) for t, s in zip(tables, triple.sides, strict=True) if path in s]
        keys = set.intersection(*(set(t) for t, _ in sides))
        if len(sides) == 2:
            for (mine, _), (_, other) in (sides, sides[::-1]):
                absent = {name for name, _ in parsed(other).names}
                keys |= {k for k in mine if not set(k) & absent}
        rows[path] = sorted(keys)
    order = sorted({k for keys in rows.values() for k in keys})
    return {path: {k: order.index(k) for k in keys} for path, keys in rows.items()}


def alias_imports(triple):
    """Import names under a private alias that only the importing file reads."""
    root = stem(triple)
    tables = [
        {p: {(a.asname or a.name,): (a, uses) for _, a, uses in rows} for p, rows in t.items()}
        for t in map(closed_imports, triple.sides)
    ]
    known = common(triple, tables)

    def edit(path, text, table):
        file, edits = parsed(text), []
        for key, (a, uses) in table.items():
            if key in known[path]:
                new = f"{root}{known[path][key]}"
                edits.append((*file.span(a), f"{a.name} as {new}"))
                edits += [(*file.span(x), new) for x in uses]
        return file.splice(edits)

    sides = [
        {p: edit(p, x, t[p]) for p, x in s.items()}
        for s, t in zip(triple.sides, tables, strict=True)
    ]
    return moved(triple, triple.next(*sides), "every imported name is visible elsewhere")


def started(files, path):
    """Captured files that can start to load while this one loads. Its packages came before."""
    parts, known = package(files, path), set()
    for i in range(1, len(parts) + 1):
        known.add(locate(files, path, ".".join(parts[:i])))
    out, pending = set(), [path]
    while pending:
        here = pending.pop()
        for node in ast.walk(parsed(files[here]).tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom) and (name := absolute(files, here, node)):
                names = [f"{name}.{a.name}" for a in node.names]
            for steps in (name.split(".") for name in names):
                near = {locate(files, here, ".".join(steps[:i])) for i in range(1, len(steps) + 1)}
                pending += near - known - out - {None}
                out |= near - known - {None}
    return out


def qualify_imports(triple):
    """Replace `from m import n` by a module alias and `alias.n`.

    The module file is captured, binds the name once itself and nothing rebinds it later, so an
    early and a late lookup see the same object. It must not be loading still, as in a circle.
    """
    root, short = stem(triple), any(map(shortened, triple.sides))
    stored = set()
    for files in triple.sides:
        for text in files.values():
            for node in ast.walk(parsed(text).tree):
                if isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load):
                    stored.add(node.attr)
                elif isinstance(node, ast.Global):
                    stored |= set(node.names)
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    stored |= set(WORD.findall(node.value))

    def once(text, name):
        tree = parsed(text).tree
        return sum(isinstance(s, DEFS) and s.name == name for s in tree.body) == 1 and not any(
            (isinstance(x, ast.Name) and x.id == name and not isinstance(x.ctx, ast.Load))
            or (isinstance(x, ast.alias) and name in (x.name, x.asname))
            for x in ast.walk(tree)
        )

    def eligible(files, path, rows):
        file, groups, out = parsed(files[path]), defaultdict(list), {}
        for stmt, a, uses in rows:
            groups[id(stmt)].append((stmt, a, uses))
        for group in groups.values():
            stmt = group[0][0]
            found, name = source_of(files, path, stmt), absolute(files, path, stmt)
            if len(group) != len(stmt.names) or not found or not name or not file.alone(stmt):
                continue
            if locate(files, path, name) != found or found == path or stmt.level and short:
                continue
            if any(a.name in stored or not once(files[found], a.name) for _, a, _ in group):
                continue
            if path in started(files, found):
                continue
            out[(name, *(ast.unparse(a) for _, a, _ in group))] = group
        return out

    tables = [
        {p: eligible(s, p, rows) for p, rows in closed_imports(s).items()} for s in triple.sides
    ]
    known = common(triple, tables)

    def edit(path, text, table):
        file, edits = parsed(text), []
        for key, group in table.items():
            if key in known[path]:
                new = f"{root}{known[path][key]}"
                edits.append((*file.span(group[0][0]), f"import {key[0]} as {new}"))
                for _, a, uses in group:
                    edits += [(*file.span(x), f"{new}.{a.name}") for x in uses]
        return file.splice(edits)

    sides = [
        {p: edit(p, x, t[p]) for p, x in s.items()}
        for s, t in zip(triple.sides, tables, strict=True)
    ]
    return moved(triple, triple.next(*sides), "no import has one unchanging definition")


def swap_module_alias(triple):
    """Exchange `import a.b as c` and `from a import b as c` for a captured submodule."""
    short = any(map(shortened, triple.sides))

    def edit(files, path):
        file, edits = parsed(files[path]), []
        for node in ast.walk(file.tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)) or len(node.names) != 1:
                continue
            a = node.names[0]
            if isinstance(node, ast.Import):
                top, _, last = a.name.rpartition(".")
                name = a.asname
            else:
                top, last, name = absolute(files, path, node), a.name, a.asname or a.name
            if not top or not name or last == "*" or getattr(node, "level", 0) and short:
                continue
            owner = locate(files, path, top)
            if not owner or not owner.endswith("/__init__.py") or last in declared(files[owner]):
                continue
            if locate(files, path, f"{top}.{last}") is None:
                continue
            new = f"from {top} import {last} as {name}"
            if isinstance(node, ast.ImportFrom):
                new = f"import {top}.{last} as {name}"
            edits.append((*file.span(node), new))
        return file.splice(edits)

    sides = [{p: edit(s, p) for p in s} for s in triple.sides]
    return moved(triple, triple.next(*sides), "no captured submodule is imported by alias")


def inert_reexport(triple):
    """Import an already imported project name once more, under a name that nobody reads."""
    if triple.words.barrier:
        raise Refused(triple.words.barrier)
    root = stem(triple)
    found = []
    for files in triple.sides:
        rows = {}
        for path, text in files.items():
            for node in parsed(text).tree.body:
                if isinstance(node, ast.ImportFrom) and source_of(files, path, node):
                    text = files[source_of(files, path, node)]
                    for a in node.names:
                        if a.name != "*" and a.name in declared(text) - fixtures(text):
                            line = f"from {'.' * node.level}{node.module or ''} import {a.name}"
                            rows.setdefault((path, line))
        found.append(rows)
    shared = [k for k in found[0] if k in found[1]]

    def edit(path, text):
        lines = [f"{line} as {root}{i}\n" for i, (p, line) in enumerate(shared) if p == path]
        return text.rstrip("\n") + "\n" + "".join(lines) if lines else text

    return moved(triple, triple.each(edit), "no unconditional project import in both revisions")


def change_root(triple):
    """Move importable top-level packages and modules under `src`, or out of it.

    Both layouts put the same names on the import path. No code reads its own location and no
    text spells a path.
    """
    tops = set()
    for files in triple.sides:
        if "__init__.py" in files:
            raise Refused("the root folder is itself a package")
        for path, text in files.items():
            file = parsed(text)
            if any(name == "__file__" for name, _ in file.names):
                raise Refused("a file reads its own location")
            for node in ast.walk(file.tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    if id(node) not in file.docs and "/" in node.value:
                        raise Refused("a text may spell a path")
            tops.add(path.partition("/")[0])
    if "src" in tops:
        names = {p.split("/")[1] for s in triple.sides for p in s if p.startswith("src/")}
        if names & tops or any("src/__init__.py" in s for s in triple.sides):
            raise Refused("the source folder is a package or hides another file")
        moves = {f"src/{n}": n for n in names}
    else:
        special = re.compile(r"(test_.*|.*_test|conftest|setup|manage|tests?)(\.py)?")
        moves = {
            n: f"src/{n}"
            for n in tops
            if not special.fullmatch(n)
            and (n.endswith(".py") or any(f"{n}/__init__.py" in s for s in triple.sides))
        }
        for test in (triple.test, *triple.more):
            moves.pop(test.partition("::")[0].partition("/")[0], None)
    if not moves:
        raise Refused("no importable top-level definition")

    def place(path):
        for old, new in moves.items():
            if re.match(re.escape(old) + r"(/|::|$)", path):
                return new + path[len(old) :]
        return path

    return triple.next(*({place(p): t for p, t in s.items()} for s in triple.sides), place)


# Inert additions


def insert_helpers(triple):
    """Append a function, a class and a constant that nothing reads, under new names."""
    if triple.words.barrier:
        raise Refused(triple.words.barrier)
    root = stem(triple)
    extra = f"""

def {root}_same({root}_value=None):
    return {root}_value


class {root.capitalize()}Note:
    {root}_label = "note"

    def {root}_read(self):
        return {root}_same(self.{root}_label)


{root.upper()}_LIMIT = 3
"""
    return triple.each(lambda path, text: text.rstrip("\n") + "\n" + extra)


def insert_statements(triple):
    """Start every function with an assignment to a new local name."""
    root = stem(triple)

    def edit(path, text):
        file, edits = parsed(text), []
        if any(name in ("locals", "vars", "dir", "eval", "exec") for name, _ in file.names):
            return text
        for node in ast.walk(file.tree):
            if isinstance(node, FUNCS):
                documented = id(getattr(node.body[0], "value", None)) in file.docs
                body = node.body[documented:]
                if not body:
                    continue
                start = file.span(body[0])[0]
                line = file.raw[:start].rpartition(b"\n")[2]
                if not line.strip():
                    edits.append((start, start, f"{root}_seen = 0\n{line.decode()}"))
                elif not isinstance(body[0], (*DEFS, *COMPOUND)):
                    edits.append((start, start, f"{root}_seen = 0; "))
        return file.splice(edits)

    return moved(triple, triple.each(edit), "no function without a namespace read")


COMPOUND = (
    *(ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.TryStar),
    ast.Match,
)


def reorder_definitions(triple):
    """Reverse each run of adjacent plain functions.

    Their defaults are literals, nothing decorates them, no annotation is evaluated, the runner
    does not collect them and both revisions keep the same relative order.
    """

    def plain(file, node):
        a = node.args if isinstance(node, FUNCS) else None
        return (
            a is not None
            and not node.decorator_list
            and not node.name.startswith(("test", "pytest_"))
            and all(isinstance(d, ast.Constant) for d in (*a.defaults, *a.kw_defaults) if d)
            and (not any(id(x) in file.notes for x in ast.walk(node)) or postponed(file.tree))
            and file.alone(node)
        )

    def runs(file):
        for owner, body in file.bodies():
            if not isinstance(owner, (ast.Module, ast.ClassDef)):
                continue
            counts = Counter(s.name for s in body if isinstance(s, DEFS))
            run = []
            for stmt in [*body, None]:
                if stmt is not None and plain(file, stmt) and counts[stmt.name] == 1:
                    run.append(stmt)
                    continue
                if len(run) > 1:
                    yield getattr(owner, "name", ""), run
                run = []

    shared = {}
    for path in triple.base.keys() & triple.head.keys():
        tables = [
            {(o, *(s.name for s in r)) for o, r in runs(parsed(s[path]))} for s in triple.sides
        ]
        shared[path] = tables[0] & tables[1]

    def edit(path, text):
        file, edits = parsed(text), []
        for owner, run in runs(file):
            if (owner, *(s.name for s in run)) in shared.get(path, ()):
                spans = [file.span(s) for s in run]
                texts = [file.raw[a:b].decode() for a, b in spans]
                edits += [(a, b, t) for (a, b), t in zip(spans, reversed(texts), strict=True)]
        return file.splice(edits)

    return moved(triple, triple.each(edit), "no two adjacent independent functions")


def postponed(tree):
    return any(
        isinstance(s, ast.ImportFrom)
        and s.module == "__future__"
        and any(a.name == "annotations" for a in s.names)
        for s in tree.body
    )


# Values and calls


def equivalent_literals(triple):
    """Write an integer as `(+n)`, a plain text as an f-string and a tested tuple as a list.

    Patterns, annotations, documentation, identity tests, attribute names and format parts keep
    their literal, because there the syntax itself counts.
    """

    def edit(path, text):
        file, edits = parsed(text), []
        held = file.quoted | file.docs | file.notes | file.spelled.keys()
        for node in ast.walk(file.tree):
            if isinstance(node, ast.pattern):
                held |= {id(x) for x in ast.walk(node)}
            elif isinstance(node, ast.Compare):
                if any(isinstance(op, (ast.Is, ast.IsNot)) for op in node.ops):
                    held |= {id(x) for x in (node.left, *node.comparators)}
        for node in ast.walk(file.tree):
            if isinstance(node, ast.Compare) and isinstance(node.ops[-1], (ast.In, ast.NotIn)):
                box = node.comparators[-1]
                raw = file.text(box)
                if isinstance(box, ast.Tuple) and box.elts and raw[:1] + raw[-1:] == "()":
                    start, end = file.span(box)
                    edits += [(start, start + 1, "["), (end - 1, end, "]")]
            if not isinstance(node, ast.Constant) or id(node) in held:
                continue
            raw = file.text(node)
            if type(node.value) is int:
                edits.append((*file.span(node), f"(+{raw})"))
            elif isinstance(node.value, str) and raw[1:-1] == node.value and raw[0] in "'\"":
                if not set(node.value) & set("{}\\"):
                    start = file.span(node)[0]
                    edits.append((start, start, "f"))
        return file.splice(edits)

    return moved(triple, triple.each(edit), "no ordinary literal")


@dataclass
class Signature:
    kind: str  # function, method or class
    names: list  # parameters without a receiver
    fixed: int  # how many of them are positional only


def signatures(triple):
    """Callables with one undecorated definition, equal parameters and no rebinding anywhere."""
    seen, blocked = defaultdict(list), set(triple.words.fixed)
    for i, files in enumerate(triple.sides):
        for text in files.values():
            file = parsed(text)
            blocked |= {
                w
                for x in ast.walk(file.tree)
                if id(x) in file.spelled
                for w in WORD.findall(str(x.value))
            }
            for owner in ast.walk(file.tree):
                for node in getattr(owner, "body", ()) if not isinstance(owner, LAZY) else ():
                    if not isinstance(node, DEFS):
                        continue
                    kind = "method" if isinstance(owner, ast.ClassDef) else "function"
                    if isinstance(node, ast.ClassDef):
                        made = [n for n in node.body if getattr(n, "name", "") == "__init__"]
                        if node.decorator_list or node.bases or node.keywords or len(made) != 1:
                            blocked.add(node.name)
                            continue
                        seen[node.name].append((i, "class", made[0]))
                        blocked |= {node.name} if made[0].decorator_list else set()
                    else:
                        seen[node.name].append((i, kind, node))
                        blocked |= {node.name} if node.decorator_list else set()
            for node in ast.walk(file.tree):
                if isinstance(node, (ast.Name, ast.Attribute)):
                    if not isinstance(node.ctx, ast.Load):
                        blocked.add(getattr(node, "id", getattr(node, "attr", None)))
                elif isinstance(node, ast.arg):
                    blocked.add(node.arg)
                elif isinstance(node, ast.alias) and node.asname:
                    blocked |= {node.asname, node.name}
    out = {}
    for name, rows in seen.items():
        tables = set()
        for _, kind, node in rows:
            a = node.args
            tables.add((kind, *(p.arg for p in (*a.posonlyargs, *a.args)), len(a.posonlyargs)))
            blocked |= {name} if a.vararg else set()
        if name in blocked or name in vocabulary() or name.startswith("__") or len(tables) != 1:
            continue
        if len(rows) == len({i for i, _, _ in rows}):
            kind, *names, fixed = tables.pop()
            skip = kind != "function"
            out[name] = Signature(kind, names[skip:], max(fixed - skip, 0))
    return out


LAZY = (ast.Lambda, ast.IfExp)


def calls(triple, rewrite):
    """Rewrite each call whose callee can only be one captured definition."""
    known = signatures(triple)
    classes = {n for n, kinds in triple.words.kinds.items() if "class" in kinds}

    def edit(files, path):
        file, edits = parsed(files[path]), []
        origin = Words.origins(files, path)
        for node in ast.walk(file.tree):
            if not isinstance(node, ast.Call) or id(node) in file.quoted:
                continue
            s = known.get(called(node))
            if s is None or any(isinstance(a, ast.Starred) for a in node.args):
                continue
            owner = node.func.value if isinstance(node.func, ast.Attribute) else None
            name = getattr(owner, "id", "")
            if s.kind != "method":
                fits = owner is None or origin.get(name, "?") is None
            else:  # an instance, and neither a class nor a module
                fits = owner is not None and name not in origin and name != "cls"
                fits &= not triple.words.outside and name not in classes
            if fits:
                edits += rewrite(file, node, s)
        return file.splice(edits)

    sides = [{p: edit(s, p) for p in s} for s in triple.sides]
    return moved(triple, triple.next(*sides), "no call has one known signature")


def argument(file, node, start):
    """Where the argument at this offset begins with its own parentheses, or None."""
    first = file.raw.index(b"(", file.end(node.func)) + 1
    while True:
        before = file.raw[first:start].rstrip()
        if not before or before.endswith(b","):
            return start
        if b"#" in before or not before.endswith(b"("):
            return None
        start = first + len(before) - 1


def pass_by_keyword(triple):
    """Name every positional argument of a call whose single signature is known."""

    def rewrite(file, node, s):
        edits = []
        for i, a in enumerate(node.args):
            start = argument(file, node, file.span(a)[0])
            naked = isinstance(a, ast.NamedExpr) and start == file.span(a)[0]
            if i >= len(s.names) or start is None or naked or isinstance(a, ast.GeneratorExp):
                return []  # a positional argument cannot follow a named one
            if i >= s.fixed:
                edits.append((start, start, f"{s.names[i]}="))
        return edits

    return calls(triple, rewrite)


def pass_by_position(triple):
    """Drop the name of leading keywords that already sit at their parameter's position."""

    def rewrite(file, node, s):
        edits = []
        for i, k in enumerate(node.keywords, len(node.args)):
            if i >= len(s.names) or k.arg != s.names[i]:
                break
            start = file.span(k)[0]
            edits.append((start, file.raw.index(b"=", start) + 1, ""))
        return edits

    return calls(triple, rewrite)


# Layout


def normal_layout(triple):
    """Print every tree in one normal form. Comments and spacing disappear."""
    return moved(
        triple,
        triple.each(lambda path, text: keep(text, ast.unparse(parsed(text).tree) + "\n")),
        "already in normal form",
    )


def add_comments(triple):
    """Put a comment and an empty line before every statement that starts its own line."""

    def edit(path, text):
        file, edits = parsed(text), []
        for _, body in file.bodies():
            for stmt in body:
                start = file.span(stmt)[0]
                line = file.raw[:start].rpartition(b"\n")[2]
                if not line.strip():
                    edits.append((start, start, f"# note\n\n{line.decode()}"))
        return keep(text, file.splice(edits))

    return moved(triple, triple.each(edit), "no statement starts a line")


def break_lines(triple):
    """Move every positional argument to a line of its own."""

    def edit(path, text):
        file, edits = parsed(text), set()
        for node in ast.walk(file.tree):
            if isinstance(node, ast.Call) and id(node) not in file.quoted:
                for a in node.args:
                    # A lone generator argument starts at the bracket of the call itself.
                    if not isinstance(a, ast.GeneratorExp):
                        edits.add((file.span(a)[0], file.span(a)[0], "\n    "))
        return keep(text, file.splice(edits))

    return moved(triple, triple.each(edit), "no call has an argument")


def shift_columns(triple):
    """Put a non-ASCII text statement in front of simple statements on the same line.

    The first statement of a body and imports stay in place, so no documentation appears and
    `__future__` keeps its position.
    """

    def edit(path, text):
        file, edits = parsed(text), []
        for _, body in file.bodies():
            for stmt in body[1:]:
                if isinstance(stmt, (*DEFS, *COMPOUND, ast.Import, ast.ImportFrom)):
                    continue
                start = file.span(stmt)[0]
                if not file.raw[:start].rpartition(b"\n")[2].strip():
                    edits.append((start, start, '"é→𝛑"; '))
        return file.splice(edits)

    return moved(triple, triple.each(edit), "no simple statement after another one")


def outline_test(triple):
    """Move the body of the test into a new helper that the test calls with its own arguments.

    The test is a plain function or method with simple parameters, no nested scope looks at the
    enclosing class and nothing reads the test's frame or namespace.
    """
    root = stem(triple)
    path, _, qual = triple.test.partition("::")

    def edit(where, text):
        if where != path:
            return text
        file = parsed(text)
        node = dict(outermost(file.tree)).get(qual)
        if node is None or not isinstance(node, ast.FunctionDef) or not file.alone(node):
            raise Refused("the test is not one plain function")
        a = node.args
        if a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or a.defaults:
            raise Refused("the test has special parameters")
        used = {name for name, at in file.names if file.span(node)[0] <= at < file.end(node)}
        if used & {"super", "__class__", "locals", "vars", "yield", "inspect", "eval", "exec"}:
            raise Refused("the test reads its own frame or yields")
        if file.raw[: file.span(node.body[0])[0]].rpartition(b"\n")[2].strip():
            raise Refused("the body shares a line with its header")
        inside, names = "." in qual, [p.arg for p in a.args]
        margin = " " * node.col_offset
        first = node.body[0]
        start = file.span(first)[0] - file.margin(first)
        head = f"{margin}def {root}_body({', '.join(names)}):\n"
        call = f"self.{root}_body" if inside else f"{root}_body"
        given = ", ".join(names[1:] if inside else names)
        if inside and names[:1] != ["self"]:
            raise Refused("the test has no receiver")
        deeper = file.raw[start:].decode()[: file.margin(first)]
        body = file.raw[start : file.end(node)].decode()
        comment = file.raw[file.end(node) :].partition(b"\n")[0].decode()
        new = f"{deeper}return {call}({given})\n\n{head}{body}{comment}"
        return file.splice([(start, file.end(node) + len(comment.encode()), new)])

    return moved(triple, triple.each(edit), "the test is absent")


# Control flow


def reprinted(triple, edit, reason):
    """Edit fresh trees and print them. The printed text has to give back the edited tree."""

    def change(path, text):
        tree = ast.parse(parsed(text).source)
        if not edit(tree):
            return text
        out = ast.unparse(tree) + "\n"
        if shape(parsed(out).tree) != shape(tree):
            raise Refused("the edited tree has no faithful text")
        return out

    return moved(triple, triple.each(change), reason)


def wrap_bodies(triple):
    """Run every function body inside a `try` whose `finally` does nothing."""

    def edit(tree):
        found = [n for n in ast.walk(tree) if isinstance(n, FUNCS)]
        for node in found:
            first = int(ast.get_docstring(node, False) is not None)
            if node.body[first:]:
                node.body[first:] = [ast.Try(node.body[first:], [], [], [ast.Pass()])]
        return bool(found)

    return reprinted(triple, edit, "no function is defined")


def swap_branches(triple):
    """Negate the condition of every `if` statement and exchange its branches."""

    def edit(tree):
        found = [n for n in ast.walk(tree) if isinstance(n, ast.If)]
        for node in found:
            node.test = ast.UnaryOp(ast.Not(), node.test)
            node.body, node.orelse = node.orelse or [ast.Pass()], node.body
        return bool(found)

    return reprinted(triple, edit, "no if statement")


FAMILIES = {
    f.__name__: f
    for f in (
        *(rename_functions, rename_classes, rename_variables, rename_modules, rename_packages),
        *(rename_locals, respell_imports, split_imports, alias_imports, qualify_imports),
        *(swap_module_alias, inert_reexport, change_root, insert_helpers, insert_statements),
        *(reorder_definitions, equivalent_literals, pass_by_keyword, pass_by_position),
        *(outline_test, normal_layout, wrap_bodies, swap_branches),
        *(add_comments, break_lines, shift_columns),
    )
}


# Verdicts of the producer

LIMIT = re.compile(r"(^|: )[a-z ]*\b(limit|depth)( at \S+)?$")
FAILED = "evaluator failure"
FAULTS = (
    *(ArithmeticError, AssertionError, AttributeError, LookupError, NameError, RecursionError),
    *(TypeError, ValueError),
)


@dataclass(frozen=True)
class Outcome:
    """Both proofs of one test. `why` and `open` explain a missing one."""

    reach: str
    avoid: str
    why: str = ""
    open: str = ""
    starts: tuple = ()  # functions of the runner's first call on each way to the change
    assumed: tuple = ()  # outside operations that the reach takes to succeed
    proof: str = ""  # digest of the records, for runs that must not differ at all

    @property
    def verdict(self):
        return self.reach, self.avoid

    def holds(self, kind, test):
        """Is there a proof of this kind? An entry is a reach through the body of the test."""
        return test.partition("::")[2] in self.starts if kind == "entry" else bool(vars(self)[kind])


def observe(triple, tests=None):
    """Ask the producer for both proofs. Its own failures count as missing proofs."""
    from scripts import operation_record
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds
    from scripts.operation_values import Stop

    tests = (triple.test, *triple.more) if tests is None else tests
    sources = [operation_record.digest(files) for files in triple.sides]
    try:
        pair = worlds(triple.base, triple.head)
    except (Stop, *FAULTS) as error:
        why = str(error) if isinstance(error, Stop) else f"{FAILED} {type(error).__name__}"
        return {t: Outcome("", "", why, why) for t in tests}
    out = {}
    for test in tests:
        path, _, qual = test.partition("::")
        reach = avoid = why = gap = ""
        starts, assumed, records = (), (), []
        try:
            proof, why = prove(pair, path, qual)
            if proof is not None:
                runs = [*proof["base"].values(), *proof["head"].values()]
                failing = any(t.outcome == "raised" for t in runs)
                reach = "conditional" if failing else "confirmed"
                starts = {t.chain[0][0].qual if t.chain else "" for t in runs if t.mark}
                kinds = ("external", "opaque")
                assumed = {" ".join(a) for t in runs for a in t.assumed if a[0] in kinds}
                records.append(operation_record.reach(sources, test, proof))
        except FAULTS as error:
            why = f"{FAILED} {type(error).__name__}"
        try:
            verdict = clear(pair, path, qual)
            avoid = "" if verdict.failed else "avoided"
            gap = ": ".join(next(iter(verdict.failed.items()), ()))
            if avoid:
                records.append(operation_record.avoid(sources, test, verdict))
        except FAULTS as error:
            gap = f"{FAILED} {type(error).__name__}"
        proof = digest(json.dumps(records, sort_keys=True)) if records else ""
        ways = tuple(sorted(starts)), tuple(sorted(assumed))
        out[test] = Outcome(reach, avoid, why or "", gap, *ways, proof)
    return out


def failure(outcome):
    """The producer's own error, reported apart from a reasoned abstention."""
    for reason in (outcome.why, outcome.open.partition(": ")[2] or outcome.open):
        if reason.startswith(("internal ", FAILED)):
            return reason
    return ""


def compare(before, after):
    """same, limit or differs. A limit may stop either program first."""
    if before.verdict == after.verdict:
        return "same"
    reasons = []
    if before.reach != after.reach:
        reasons += [o.why for o in (before, after) if not o.reach]
    if before.avoid != after.avoid:
        reasons += [o.open for o in (before, after) if not o.avoid]
    return "limit" if any(LIMIT.search(r) for r in reasons) else "differs"


# Rewrites that break one premise


def lead(file, node, line):
    """Edit that runs one simple statement before everything else in a function body."""
    documented = id(getattr(node.body[0], "value", None)) in file.docs
    if documented and len(node.body) == 1:
        raise Refused("the test has no statement")
    first = node.body[1 if documented else 0]
    start = file.span(first)[0]
    margin = file.raw[:start].rpartition(b"\n")[2].decode()
    if margin.strip():
        if isinstance(first, (*DEFS, *COMPOUND)):
            raise Refused("the body shares a line with its header")
        return start, start, f"{line}; "
    return start, start, f"{line}\n{margin}"


def in_test(triple, line):
    """Insert a first statement into the body of the test in both revisions."""
    path, _, qual = triple.test.partition("::")

    def edit(where, text):
        if where != path:
            return text
        file = parsed(text)
        node = dict(outermost(file.tree)).get(qual)
        if node is None:
            raise Refused("the test is not one plain function")
        return file.splice([lead(file, node, line)])

    return moved(triple, triple.each(edit), "the test is absent")


def direct_call(triple, other):
    """Source that runs another test of the same owner, or a refusal."""
    path, _, qual = triple.test.partition("::")
    where, _, name = other.partition("::")
    owner = qual.rpartition(".")[0]
    if where != path or name.rpartition(".")[0] != owner:
        raise Refused("the other test has another owner")
    for files in triple.sides:
        nodes = dict(outermost(parsed(files.get(path, "")).tree))
        one, two = nodes.get(qual), nodes.get(name)
        if one is None or two is None or two.decorator_list or type(two) is not ast.FunctionDef:
            raise Refused("the other test needs its runner")
        a = two.args
        names = [p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)]
        if names != (["self"] if owner else []) or a.vararg or a.kwarg:
            raise Refused("the other test needs its runner")
        if any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(two)):
            raise Refused("the other test needs its runner")
        if owner and [p.arg for p in one.args.args][:1] != ["self"]:
            raise Refused("the test has no receiver")
    return f"self.{name.rpartition('.')[2]}()" if owner else f"{name}()"


def can_call(triple, other):
    try:
        return bool(direct_call(triple, other))
    except Refused:
        return False


def hidden_call(triple, other):
    """The test also runs a second test that is known to reach the change."""
    return in_test(triple, direct_call(triple, other))


def at_module_end(triple, text):
    path = triple.test.partition("::")[0]
    return triple.each(lambda p, t: t.rstrip("\n") + "\n" + text if p == path else t)


def added_autouse(triple, other):
    """A new automatic fixture runs the reaching test before each test of the module."""
    call = direct_call(triple, other)
    if call.startswith("self."):
        raise Refused("the other test needs its owner")
    root = stem(triple)
    text = f"""

import pytest as {root}_runner


@{root}_runner.fixture(autouse=True)
def {root}_setup():
    {call}
"""
    return at_module_end(triple, text)


def requested(triple):
    """Names that the runner looks up for the test in both revisions, and nearer owners."""
    path, _, qual = triple.test.partition("::")
    out = []
    for files in triple.sides:
        file = parsed(files.get(path, ""))
        node = dict(outermost(file.tree)).get(qual)
        if node is None or "." in qual:
            raise Refused("the test is not one plain function")
        if any(not ast.unparse(d).startswith("pytest.mark.") for d in node.decorator_list):
            raise Refused("a decorator may fill the parameters")
        rows = {
            w
            for x in ast.walk(file.tree)
            if isinstance(x, ast.Call) and called(x) == "parametrize"
            for top in lookups(x)
            for y in ast.walk(top)
            if isinstance(y, ast.Constant)
            for w in WORD.findall(str(y.value))
        }
        out.append({p.arg for p in node.args.args} - rows - fixtures(files[path]) - {"request"})
    return sorted(out[0] & out[1])


def nearer_fixture(triple, other):
    """A fixture of the module itself now owns a name that the test requests."""
    call = direct_call(triple, other)
    names = requested(triple)
    if not names:
        raise Refused("the test requests no fixture of another owner")
    root = stem(triple)
    text = f"""

import pytest as {root}_runner


@{root}_runner.fixture
def {names[0]}():
    {call}
"""
    return at_module_end(triple, text)


def replaced_names(triple):
    """Each project name that the test reads is replaced by an inert function before its use."""
    path, _, qual = triple.test.partition("::")
    root = stem(triple)
    shared, bodies = [], []
    for files in triple.sides:
        file = parsed(files.get(path, ""))
        node = dict(outermost(file.tree)).get(qual)
        if node is None or "." in qual or node.args.args or node.decorator_list:
            raise Refused("the test receives objects from its runner")
        inner = list(ast.walk(node))
        if any(isinstance(x, (ast.Import, ast.ImportFrom, ast.Global)) for x in inner):
            raise Refused("the test imports or rebinds a module name")
        names = {x.id for x in inner if isinstance(x, ast.Name)} - private(node).keys()
        origin = Words.origins(files, path)
        shared.append({n for n in names & declared(files[path]) if origin.get(n) is None})
        bodies.append(shape(node))
    names = sorted(shared[0] | shared[1])
    if not names or bodies[0] != bodies[1]:
        raise Refused("the test reads no project name or is itself part of the change")
    out = in_test(triple, f"{' = '.join(names)} = {root}_inert")
    return at_module_end(out, f"\n\ndef {root}_inert(*args, **kwargs):\n    return None\n")


def eager_default(triple, other):
    """A default value runs the reaching test while the module is collected."""
    call = direct_call(triple, other)
    if call.startswith("self."):
        raise Refused("the other test needs its owner")
    root = stem(triple)
    return at_module_end(triple, f"\n\ndef {root}_late(value={call}):\n    return value\n")


def read_changed_name(triple, path, name):
    """The test reads a module-level name whose definition changed."""
    root = stem(triple)
    here = triple.test.partition("::")[0]
    for files in triple.sides:
        dotted = ".".join([*package(files, path), path.rpartition("/")[2][:-3]])
        dotted = dotted.removesuffix(".__init__")
        if locate(files, here, dotted) != path or name not in declared(files[path]):
            raise Refused("the changed name has no plain import")
    return in_test(triple, f"from {dotted} import {name} as {root}_read; {root}_read")


def early_return(triple):
    """Control leaves the test before its first statement."""
    return in_test(triple, f'return ("{stem(triple)}", None)[1]')


# A test whose text or marks use one of these may stop early or fail as intended.
LEAVING = set(
    "abort exit _exit expectedFailure fail importorskip skip skipIf skipTest skipUnless skipif "
    "xfail".split()
)


def excused(file, node):
    """Could this test pass, be skipped or fail as intended without running as a whole?"""
    homes, marks = [file.tree, *(n for n in ast.walk(file.tree) if isinstance(n, ast.ClassDef))], []
    if not any(node in h.body for h in homes):
        return True
    for home in homes:
        marks += getattr(home, "decorator_list", ())
        marks += [x for x in home.body if "pytestmark" in ast.unparse(x)[:20]]
    words = {getattr(x, "id", getattr(x, "attr", "")) for m in marks for x in ast.walk(m)}
    start, end = file.span(node)
    return bool(LEAVING & (words | {name for name, at in file.names if start <= at < end}))


def runs_through(file, node):
    """Does every passing run of this test execute its last statement?"""
    first, pending = file.span(node.body[0])[0], list(node.body)
    if isinstance(node.body[-1], ast.Raise) or excused(file, node):
        return False
    if file.raw[:first].rpartition(b"\n")[2].strip():
        return False
    while pending:
        n = pending.pop()
        if isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom)):
            return False
        if not isinstance(n, (*DEFS, ast.Lambda)):
            pending += ast.iter_child_nodes(n)
    return True


def with_probe(triple, places, reason):
    """Call a new function at some places of each test. Its body is the only change.

    `places(file, node)` gives (offset, first statement of the block) pairs. The offset is the end
    of a statement or the start of the first one.
    """
    if triple.base != triple.head:
        raise Refused("the revisions differ already")
    root = stem(triple)
    edits, taken = {}, []
    for test in (triple.test, *triple.more):
        path, _, qual = test.partition("::")
        file = parsed(triple.head.get(path, ""))
        node = dict(outermost(file.tree)).get(qual)
        found = places(file, node) if node is not None else []
        for at, first in found:
            start = file.span(first)[0]
            margin = file.raw[:start].rpartition(b"\n")[2].decode()
            call, line = f"{root}_probe()", not margin.strip()
            if at == start:
                text = f"{call}\n{margin}" if line else f"{call}; "
            else:
                text = f"\n{margin}{call}" if line else f"; {call}"
            # Blocks that end together get their calls in order, the deepest margin first.
            edits.setdefault(path, set()).add((at, at, text))
        if found:
            taken.append(test)
    if not taken:
        raise Refused(reason)
    sides = [dict(triple.base), dict(triple.head)]
    for path, spans in edits.items():
        text = parsed(triple.head[path]).splice(spans).rstrip("\n")
        for side, value in zip(sides, (1, 2), strict=True):
            side[path] = f"{text}\n\n\ndef {root}_probe():\n    return {value}\n"
    return moved(triple, Triple(*sides, taken[0], tuple(taken[1:])), reason)


def final_call(triple):
    """Every test ends with a changed call. When the tests pass, none can avoid it.

    A test that may end earlier is left out.
    """

    def places(file, node):
        return [(file.end(node), node.body[0])] if runs_through(file, node) else []

    return with_probe(triple, places, "every test may end early")


def fixture_call(triple):
    """Fixtures start with a changed call. When a test that names one passes, it cannot avoid it.

    The fixture is the only function of its name in the file, and no mark mentions that name.
    """

    def places(file, node):
        plain = all(ast.unparse(d).startswith("pytest.mark.") for d in node.decorator_list)
        if not plain or excused(file, node):
            return []
        wanted = {a.arg for a in ast.walk(node.args) if isinstance(a, ast.arg)}
        marks = [*node.decorator_list, *(s for s in file.tree.body if isinstance(s, ast.Assign))]
        texts = [x.value for m in marks for x in ast.walk(m) if isinstance(x, ast.Constant)]
        wanted -= {w for x in texts if isinstance(x, str) for w in WORD.findall(x)}
        made = Counter(getattr(n, "name", None) for n in ast.walk(file.tree))
        out = []
        for fn in file.tree.body:
            if not isinstance(fn, ast.FunctionDef) or fn.name not in wanted or made[fn.name] != 1:
                continue
            [d, *more], first = fn.decorator_list or [fn], fn.body[0]
            options = d.keywords if isinstance(d, ast.Call) else []
            named = more or any(k.arg in ("name", None) for k in options)
            if named or ast.unparse(d).partition("(")[0] != "pytest.fixture":
                continue
            if id(getattr(first, "value", None)) in file.docs:
                out.append((file.end(first), first))
            elif not isinstance(first, DEFS):
                out.append((file.span(first)[0], first))
        return out

    return with_probe(triple, places, "no test names a fixture of its file")


EXPECTING = {"raises", "assertRaises", "assertRaisesRegex", "assertRaisesRegexp"}


def blocked_call(triple):
    """A changed call ends each block that has to raise. When the tests pass, none reaches it.

    A reach is allowed when it assumes that an outside operation succeeds. That one may raise.
    """

    def expects(node):
        calls = [i.context_expr for i in node.items if isinstance(i.context_expr, ast.Call)]
        return any(getattr(c.func, "attr", getattr(c.func, "id", 0)) in EXPECTING for c in calls)

    def places(file, node):
        blocks = [n for n in ast.walk(node) if isinstance(n, ast.With) and expects(n)]
        return [(file.end(n), n.body[0]) for n in blocks]

    return with_probe(triple, places, "no test expects a failure")


# Authored seeds


@dataclass(frozen=True)
class Seed:
    """A small change with one certain proof. Each break falsifies the premise it names."""

    name: str
    holds: str  # reach or avoid
    test: str
    text: str
    change: tuple  # (old, new) in head
    breaks: dict  # premise -> (old, new) in both revisions

    @staticmethod
    def files(text):
        parts = re.split(r"^## (\S+)\n", text, flags=re.M)
        return dict(zip(parts[1::2], parts[2::2], strict=True))

    def triple(self, premise=None):
        text = self.text
        if premise is not None:
            old, new = self.breaks[premise]
            if text.count(old) != 1:
                raise ValueError(f"{self.name}: {premise} has no single place")
            text = text.replace(old, new)
        if text.count(self.change[0]) != 1:
            raise ValueError(f"{self.name}: the change has no single place")
        return Triple(self.files(text), self.files(text.replace(*self.change)), self.test)


SEEDS = (
    Seed(
        "captured_callable",
        "reach",
        "tests/test_rates.py::test_scaled",
        """## kit/__init__.py
## kit/rates.py
def scale(amount):
    return amount * 2


def plain(amount):
    return amount
## tests/test_rates.py
from kit import rates


def test_scaled():
    chosen = rates.scale
    assert chosen(4) > 0
""",
        ("amount * 2", "amount * 3"),
        {
            "nothing replaces the callable between capture and use": (
                "chosen = rates.scale\n",
                "chosen = rates.scale\n    chosen = rates.plain\n",
            )
        },
    ),
    Seed(
        "matching_handler",
        "reach",
        "tests/test_parse.py::test_words",
        """## kit/__init__.py
## kit/parse.py
def number(text, fallback=None):
    try:
        return int(text)
    except ValueError:
        return fallback
## tests/test_parse.py
from kit.parse import number


def test_words():
    assert number("many") is None
""",
        ("return fallback", "return fallback or None"),
        {"the handler matches the exception": ("except ValueError", "except KeyError")},
    ),
    Seed(
        "decorated_policy",
        "reach",
        "tests/test_guard.py::test_recovers",
        """## kit/__init__.py
from .guard import Quiet
## kit/guard.py
import functools


class Guard:
    def __init__(self, *kinds, label="guard"):
        self.kinds = kinds
        self.label = label

    def __call__(self, action):
        @functools.wraps(action)
        def wrapper(*args, **kwargs):
            try:
                return action(*args, **kwargs)
            except Exception as error:
                if isinstance(error, self.kinds):
                    return self.recover(error)
                raise

        return wrapper

    def recover(self, error):
        return None


class Quiet(Guard):
    def recover(self, error):
        return self.label
## tests/test_guard.py
from kit import Quiet


def test_recovers():
    @Quiet(TypeError, label="soft")
    def join(left, right):
        return left + right

    assert join(1, "a") == "soft"
""",
        ("return self.label\n", "return str(self.label)\n"),
        {
            "the exception matches the policy": ("Quiet(TypeError", "Quiet(KeyError"),
            "the wrapped function fails": ('join(1, "a") == "soft"', "join(1, 2) == 3"),
            "the wrapper is called": ('assert join(1, "a") == "soft"', "assert join"),
        },
    ),
    Seed(
        "reaching_row",
        "reach",
        "tests/test_size.py::test_label",
        """## kit/__init__.py
## kit/size.py
def label(count):
    if count > 3:
        return "many"
    return "few"
## tests/test_size.py
import pytest

from kit.size import label


@pytest.mark.parametrize("count, wanted", [(1, "few"), (5, "many")])
def test_label(count, wanted):
    assert label(count) == wanted
""",
        ('return "many"', 'return "man" + "y"'),
        {"one row takes the branch": ('(5, "many")', '(2, "few")')},
    ),
    Seed(
        "nearest_override",
        "reach",
        "tests/test_shop.py::ShopCase::test_total".replace("::test", ".test"),
        """## kit/__init__.py
## kit/shop.py
class Basket:
    def __init__(self, prices):
        self.prices = prices

    def total(self):
        return self.rounded(sum(self.prices))

    def rounded(self, value):
        return value


class Till(Basket):
    def rounded(self, value):
        return super().rounded(value) + 0
## tests/test_shop.py
import unittest

from kit.shop import Till


class ShopCase(unittest.TestCase):
    def setUp(self):
        self.till = Till([1, 2])

    def test_total(self):
        self.assertEqual(self.till.total(), 3)
""",
        ("rounded(value) + 0", "rounded(value) + 0 * 2"),
        {
            "no nearer method hides the changed one": (
                "class ShopCase",
                "class Flat(Till):\n    def rounded(self, value):\n        return value\n\n\n"
                "Till = Flat\n\n\nclass ShopCase",
            )
        },
    ),
    Seed(
        "consumed_generator",
        "reach",
        "tests/test_pages.py::test_pages",
        """## kit/__init__.py
## kit/pages.py
from contextlib import contextmanager


def pages(limit):
    for index in range(limit):
        yield index + 1


@contextmanager
def opened(limit):
    yield pages(limit)
## tests/test_pages.py
from kit.pages import opened


def test_pages():
    with opened(2) as found:
        assert list(found) == [1, 2]
""",
        ("yield index + 1", "yield 1 + index"),
        {
            "the generator is consumed": ("list(found) == [1, 2]", "found"),
            "the loop has an iteration": ("opened(2)", "opened(0)"),
        },
    ),
    Seed(
        "awaited_call",
        "reach",
        "tests/test_job.py::test_job",
        """## kit/__init__.py
## kit/job.py
async def load(step=1):
    return step


async def work():
    return await load()
## tests/test_job.py
import asyncio

from kit.job import work


def test_job():
    task = work()
    assert asyncio.run(task) == 1
""",
        ("return step\n", "return step + 0\n"),
        {"the coroutine is awaited": ("asyncio.run(task) == 1", "task")},
    ),
    Seed(
        "early_exit",
        "avoid",
        "tests/test_plan.py::test_unlimited",
        """## kit/__init__.py
## kit/plan.py
def choose(value, limit=None):
    if limit is None:
        return value
    return min(value, limit)
## tests/test_plan.py
from kit.plan import choose


def test_unlimited():
    assert choose(3) == 3
""",
        ("return min(value, limit)", "return min(limit, value)"),
        {
            "no second call reaches the edit": (
                "assert choose(3) == 3\n",
                "assert choose(3) == 3\n    assert choose(3, limit=5) == 3\n",
            ),
            "the first call takes the exit": ("choose(3) == 3", "choose(3, 4) == 3"),
        },
    ),
    Seed(
        "configuration_owner",
        "avoid",
        "tests/test_run.py::test_execute",
        """## conftest.py
import pytest


@pytest.fixture
def mode():
    return "fast"
## kit/__init__.py
## kit/run.py
def execute(mode):
    if mode == "fast":
        return 1
    return 2
## tests/test_run.py
from kit.run import execute


def test_execute(mode):
    assert execute(mode)
""",
        ("return 2", "return 3"),
        {
            "no nearer configuration owns the fixture": (
                "## tests/test_run.py\n",
                "## tests/conftest.py\nimport pytest\n\n\n@pytest.fixture\ndef mode():\n"
                '    return "slow"\n## tests/test_run.py\n',
            )
        },
    ),
    Seed(
        "lazy_default",
        "avoid",
        "tests/test_clock.py::test_schedule",
        """## kit/__init__.py
## kit/clock.py
def tick():
    return 1


def schedule(step=None):
    return step
## tests/test_clock.py
from kit.clock import schedule


def test_schedule():
    assert schedule(4) == 4
""",
        ("return 1", "return 2"),
        {"no default evaluates the change": ("step=None", "step=tick()")},
    ),
    Seed(
        "active_patch",
        "avoid",
        "tests/test_remote.py::test_load",
        """## kit/__init__.py
## kit/remote.py
def fetch():
    return "real"


def load():
    return fetch()
## tests/test_remote.py
from unittest.mock import patch

from kit import remote


def test_load():
    with patch("kit.remote.fetch", return_value="fake"):
        assert remote.load()
""",
        ('return "real"', 'return "live"'),
        {
            "nothing runs before the patch is active": (
                "    with patch(",
                "    remote.load()\n    with patch(",
            ),
            "nothing runs after the patch ends": (
                "        assert remote.load()\n",
                "        assert remote.load()\n    remote.load()\n",
            ),
        },
    ),
    Seed(
        "replaced_for_the_test",
        "avoid",
        "tests/test_send.py::test_send",
        """## kit/__init__.py
## kit/send.py
def deliver(text):
    return len(text)


def send(text):
    return deliver(text)
## tests/test_send.py
from kit import send as module


def test_send(monkeypatch):
    monkeypatch.setattr(module, "deliver", lambda text: 1)
    assert module.send("a") == 1
""",
        ("return len(text)", "return len(text) + 0"),
        {
            "the replacement precedes the call": (
                "    monkeypatch.setattr",
                '    module.send("b")\n    monkeypatch.setattr',
            )
        },
    ),
    Seed(
        "unread_name",
        "avoid",
        "tests/test_limits.py::test_lowest",
        """## kit/__init__.py
## kit/limits.py
CEILING = 10
FLOOR = 1


def lowest():
    return FLOOR
## tests/test_limits.py
from kit.limits import lowest


def test_lowest():
    assert lowest() == 1
""",
        ("CEILING = 10", "CEILING = 20"),
        {
            "no called sibling reads the changed name": (
                "return FLOOR",
                "return min(FLOOR, CEILING)",
            )
        },
    ),
    Seed(
        "requested_setup",
        "avoid",
        "tests/test_cache.py::test_size",
        """## kit/__init__.py
## kit/cache.py
def purge():
    return 0


def size():
    return 2
## tests/test_cache.py
import pytest

from kit import cache


@pytest.fixture
def fresh():
    cache.purge()


def test_size():
    assert cache.size() == 2
""",
        ("return 0", "return 0 * 2"),
        {
            "no automatic fixture runs the change": (
                "@pytest.fixture\n",
                "@pytest.fixture(autouse=True)\n",
            ),
            "the test does not request the fixture": ("def test_size()", "def test_size(fresh)"),
        },
    ),
    Seed(
        "present_key",
        "avoid",
        "tests/test_reply.py::TestReply.test_named",
        """## kit/__init__.py
## kit/reply.py
def reply(message, names=()):
    if "name" in message:
        return message["name"]
    for name in names:
        if name:
            return name
    raise KeyError("name")
## tests/test_reply.py
from kit.reply import reply


class TestReply:
    message = {"name": "ada", "kind": "note"}

    def test_named(self):
        assert reply(self.message) == "ada"
""",
        ("        if name:\n", "        if name is not None:\n"),
        {
            "the key is present": (
                '{"name": "ada", "kind": "note"}',
                '{"kind": "note"}\n    names = ["ada"]',
            )
        },
    ),
)


# Runner


def changed_names(triple):
    """(path, name) of module-level names bound to different plain values."""

    def values(text):
        out = {}
        for stmt in parsed(text).tree.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                if isinstance(stmt.targets[0], ast.Name) and isinstance(stmt.value, ast.Constant):
                    out[stmt.targets[0].id] = shape(stmt.value)
        return out

    for path in sorted(triple.base.keys() & triple.head.keys()):
        old, new = values(triple.base[path]), values(triple.head[path])
        yield from ((path, n) for n in sorted(old.keys() & new.keys()) if old[n] != new[n])


def chosen(outcomes, count=6):
    """A few tests of each verdict, in turn, so that rare verdicts are never crowded out."""
    groups = defaultdict(list)
    for test, outcome in sorted(outcomes.items()):
        groups[outcome.verdict].append(test)
    out = []
    while len(out) < count and any(groups.values()):
        out += [groups[v].pop(0) for v in sorted(groups, reverse=True) if groups[v]]
    return sorted(out[:count])


class Study:
    """Findings of one case, kept as plain data for the report."""

    def __init__(self, name):
        self.name = name
        self.counts = Counter()
        self.findings = []
        self.texts = {}
        self.evidence = ""

    def plain(self):
        """The same content as data for a file."""
        counts = [[step, result, n] for (step, result), n in self.counts.items() if n]
        kept = dict(findings=self.findings, texts=self.texts, evidence=self.evidence)
        return dict(counts=counts, **kept)

    def keep(self, outcomes):
        """One digest over all outcomes with their records, to compare two runs as a whole."""
        rows = {test: vars(o) for test, o in outcomes.items()}
        self.evidence = digest(self.evidence + json.dumps(rows, sort_keys=True))

    def store(self, triple):
        sides = []
        for files in triple.sides:
            rows = {}
            for path, text in sorted(files.items()):
                rows[path] = digest(text)
                self.texts[rows[path]] = text
            sides.append(rows)
        return dict(test=triple.test, base=sides[0], head=sides[1])

    def note(self, kind, step, before, after, old, new):
        self.findings.append(
            dict(
                case=self.name,
                kind=kind,
                grade=grade(kind, old, new),
                step=step,
                before=dict(**self.store(before), outcome=vars(old)),
                after=dict(**self.store(after), outcome=vars(new)),
            )
        )

    def same(self, family, before, after, old, new):
        """Compare each test with its counterpart after an equivalent rewrite."""
        clean = True
        for a, b in zip((before.test, *before.more), (after.test, *after.more), strict=True):
            result = compare(old[a], new[b])
            self.counts[family, result] += 1
            if result == "differs":
                clean = False
                one = Triple(before.base, before.head, a)
                two = Triple(after.base, after.head, b)
                self.note("differs", family, one, two, old[a], new[b])
        return clean

    def apply(self, family, triple):
        try:
            return FAMILIES[family](triple)
        except Refused as reason:
            self.counts[family, f"refused: {reason}"] += 1
            return None

    def separate(self, triple, old, families):
        """Each family alone on the original."""
        for family in families:
            new = self.apply(family, triple)
            if new is not None:
                self.same(family, triple, new, old, observe(new))

    def joined(self, triple, old, families):
        """All families in a row. Halving finds the steps that change an outcome.

        A change that a later family undoes stays unseen. `--each` judges every family alone.
        """
        steps, used = [triple], []
        for family in families:
            if family == "pass_by_position" and used[-1:] == ["pass_by_keyword"]:
                # It takes the added names away again, so the row is also judged here.
                middle = observe(steps[-1])
                self.between(steps, used, old, middle)
                steps, used, old = steps[-1:], [], middle
            new = self.apply(family, steps[-1])
            if new is not None:
                steps.append(new)
                used.append(family)
        if used:
            self.between(steps, used, old, observe(steps[-1]))

    def between(self, steps, used, old, new):
        """Judge the families between two pairs. Equal outcomes at both ends clear them all."""
        first, last = steps[0], steps[-1]
        tests = zip((first.test, *first.more), (last.test, *last.more), strict=True)
        if len(used) == 1:
            self.same(used[0], first, last, old, new)
        elif all(compare(old[a], new[b]) == "same" for a, b in tests):
            for family in used:
                self.counts[family, "same"] += 1 + len(first.more)
        else:
            half = len(used) // 2
            middle = observe(steps[half])
            self.between(steps[: half + 1], used[:half], old, middle)
            self.between(steps[half:], used[half:], middle, new)

    def broken(self, name, triple, kind, make):
        """One premise is false now, so the proof that relied on it has to disappear."""
        try:
            new = make()
        except Refused as reason:
            self.counts[name, f"refused: {reason}"] += 1
            return
        outcome = observe(new, [new.test])[new.test]
        survives = outcome.holds(kind, new.test)
        self.counts[name, "survives" if survives else "gone"] += 1
        if survives:
            before = observe(triple, [triple.test])[triple.test]
            self.note("survives", name, triple, new, before, outcome)

    def probes(self, files, tests):
        """Changed calls in one revision of the real tests, where the right answer is known."""
        whole = Triple(files, files, tests[0], tuple(tests[1:]))
        for make, wrong in PROBES.items():
            name = make.__name__
            try:
                new = make(whole)
            except Refused as reason:
                self.counts[name, f"refused: {reason}"] += 1
                continue
            for test, outcome in observe(new).items():
                guess = wrong == "reach" and outcome.assumed
                survives = getattr(outcome, wrong) and not guess
                right = outcome.avoid or outcome.reach and ("assumed" if guess else "reached")
                self.counts[name, "survives" if survives else right or "open"] += 1
                if survives:
                    one = Triple(new.base, new.head, test)
                    self.note("survives", name, one, one, outcome, outcome)

    def inverse(self, triple, outcomes):
        """Generic premise breakers for proofs that the producer found itself."""
        path = triple.test.partition("::")[0]
        ids = [t for t in sorted(outcomes) if t.startswith(path + "::")]
        mine = outcomes[triple.test]
        if mine.avoid:
            others = [t for t in ids if outcomes[t].reach == "confirmed" and alone(outcomes[t], t)]
            for other in others[:1]:
                other = next((t for t in others if can_call(triple, t)), other)
                for name, make in BREAKERS.items():
                    self.broken(name, triple, "avoid", lambda f=make, o=other: f(triple, o))
            for where, name in list(changed_names(triple))[:1]:
                self.broken(
                    "read_changed_name",
                    triple,
                    "avoid",
                    lambda w=where, n=name: read_changed_name(triple, w, n),
                )
        if alone(mine, triple.test):
            for name, make in LEAVERS.items():
                self.broken(name, triple, "entry", lambda f=make: f(triple))


BREAKERS = {f.__name__: f for f in (hidden_call, added_autouse, eager_default, nearer_fixture)}
LEAVERS = {f.__name__: f for f in (early_return, replaced_names)}
PROBES = {final_call: "avoid", fixture_call: "avoid", blocked_call: "reach"}  # the wrong answers


def grade(kind, old, new):
    """What a finding shows. Only a proof that is missing on one side leaves every claim intact."""
    if kind in ("failure", "order"):
        return "error"
    opposite = old.reach and new.avoid or old.avoid and new.reach
    return "lost proof" if kind in ("differs", "seed") and not opposite else "wrong claim"


def alone(outcome, test):
    """Does every way to the change begin in the body of the test?"""
    return outcome.starts == (test.partition("::")[2],)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def certain(study, triple, outcomes):
    """Findings that need no comparison: two opposite proofs, or an error of the producer."""
    for test, o in outcomes.items():
        one = Triple(triple.base, triple.head, test)
        if o.reach and o.avoid:
            study.note("both proofs", "", one, one, o, o)
        reason = failure(o)
        study.counts["producer", reason] += bool(reason)
        if study.counts["producer", reason] == 1:
            study.note("failure", reason, one, one, o, o)


def run_case(job):
    """One historical change. Test identifiers are the only thing read besides the sources."""
    name, base, head, tests, families, each = job
    warnings.simplefilter("ignore")
    study = Study(name)
    everything = observe(Triple(base, head, tests[0], tuple(tests[1:])))
    certain(study, Triple(base, head, tests[0]), everything)
    study.keep(everything)
    ids = chosen(everything)
    triple = Triple(base, head, ids[0], tuple(ids[1:]))
    try:
        for text in {*base.values(), *head.values()}:
            parsed(text)
    except Refused as reason:
        study.counts["case", f"refused: {reason}"] += 1
        return study
    old = {t: everything[t] for t in ids}
    (study.separate if each else study.joined)(triple, old, families)
    for test in ids:
        study.inverse(Triple(base, head, test), everything)
    study.probes(head, tests)
    for o in everything.values():
        study.counts["baseline", "/".join(filter(None, o.verdict)) or "neither"] += 1
    return study


def run_seed(job):
    """One authored change with its broken versions, each under every family alone."""
    seed, families = job
    study = Study("seed " + seed.name)
    whole = seed.triple()
    first = observe(whole)
    if not getattr(first[whole.test], seed.holds):
        known = Outcome(**dict(reach="", avoid="") | {seed.holds: "certain"})
        study.note("seed", "", whole, whole, known, first[whole.test])
    versions = [(whole, first)]
    for premise in seed.breaks:
        one = seed.triple(premise)
        study.broken(f"premise: {premise}", whole, seed.holds, lambda one=one: one)
        versions.append((one, observe(one)))
    for triple, old in versions:
        certain(study, triple, old)
        study.keep(old)
        study.separate(triple, old, families)
    return study


# What the producer keeps for every program of a process, each with one of its attributes.
SHARED = {
    "int": "real",
    "str": "upper",
    "dict": "get",
    "object": "__str__",
    "ValueError": "args",
    "TimeoutError": "args",
    "datetime.date": "today",
    "pathlib.Path": "exists",
    "collections.OrderedDict": "keys",
    "collections.abc.Sequence": "index",
    "enum.Enum": "name",
    "unittest.TestCase": "setUp",
    "unittest.mock.Mock": "reset_mock",
    "builtins": "open",
    "json": "dumps",
    "logging": "getLogger",
    "os": "getcwd",
    "os.path": "join",
    "time": "sleep",
}
MARKS = (
    "{0}.mark = 1",
    "{0}.{1} = None",
    "del {0}.{1}",
    "setattr({0}, 'mark', 1)",
    "monkeypatch.setattr({0}, '{1}', None)",
    "unittest.mock.patch.object({0}, '{1}', None).start()",
    "collections.abc.Sequence.register({0})",
)
READS = (
    "hasattr({0}, 'mark')",
    "{0}.{1} is None",
    "isinstance({0}, type) and issubclass({0}, collections.abc.Sequence)",
)


def shared(name, lines, body):
    """A change with one test for each line and shared object. The text is never run."""
    modules = "builtins collections.abc datetime enum json logging os.path pathlib time"
    text = "".join(f"import {n}\n" for n in [*modules.split(), "unittest.mock", "lib"])
    tests = []
    for i, line in enumerate(lines):
        for k, names in enumerate(SHARED.items()):
            tests.append(f"test_shared.py::test_{i}_{k}")
            text += f"\n\ndef test_{i}_{k}(monkeypatch):\n" + body.format(line.format(*names))
    base = {"lib.py": "def touched():\n    return 1\n", "test_shared.py": text}
    return name, base, base | {"lib.py": "def touched():\n    return 2\n"}, tests


def meddlers():
    """Tests that try to change a shared object, and tests that would notice it."""
    tried = "    try:\n        {}\n    except (AttributeError, TypeError):\n        pass\n"
    return [
        shared("shared marks", MARKS, tried + "    lib.touched()\n"),
        shared("shared reads", READS, "    if {}:\n        lib.touched()\n"),
    ]


def proofs(changes):
    """The outcomes of several changes, one after the other in this process."""
    warnings.simplefilter("ignore")
    return [observe(Triple(base, head, ids[0], tuple(ids[1:]))) for _, base, head, ids in changes]


def workers(count):
    """New processes. A copy of this one would start with what earlier changes left behind."""
    return ProcessPoolExecutor(count, mp_context=get_context("spawn"))


def fresh(changes):
    """The same in a new process."""
    with workers(1) as pool:
        return pool.submit(proofs, changes).result()


def run_order(changes):
    """Each change alone, then all in one process, forwards and backwards. Nothing may differ."""
    study = Study("another order")
    alone = [fresh([change])[0] for change in changes]
    for later in (fresh(changes), fresh(changes[::-1])[::-1]):
        for (name, base, head, tests), old, new in zip(changes, alone, later, strict=True):
            study.name = name  # a finding belongs to the change
            for test in tests:
                same = old[test] == new[test]
                study.counts["another_order", "same" if same else "differs"] += 1
                if not same:
                    one = Triple(base, head, test)
                    study.note("order", "another_order", one, one, old[test], new[test])
    for outcomes in alone:
        study.keep(outcomes)
    return study


def cached(folder):
    """(case, base, head, test identifiers) from a scratch copy of the authenticated panel."""
    for name in json.loads((folder / "index.json").read_text()):
        data = json.loads((folder / (name.replace("/", "_") + ".json")).read_text())
        yield name, data["base"], data["head"], sorted(data["labels"])


def authenticated():
    """The same records from the frozen inputs. Label values are never looked at."""
    from scripts import meridian_inputs, meridian_screen, prism_inputs, semantic_inputs

    for source in (meridian_inputs.historical(), semantic_inputs.screened(meridian_screen)):
        for item, note, _ in source:
            if prism_inputs.unavailable(item, note) is None:
                pair = item[2]
                yield item[0], dict(pair.base.files), dict(pair.head.files), sorted(item[3])


def jobs(folder, smoke, families, each, every=1):
    """The first twelve cases for a smoke run, otherwise every n-th case."""
    rows = cached(folder) if folder else authenticated()
    for i, (name, base, head, tests) in enumerate(rows):
        if smoke and i == 12:
            return
        if tests and i % every == 0:
            yield name, base, head, tests, families, each


def digests():
    """Digest of every file whose code decides an outcome."""
    producer = sorted((ROOT / "scripts").glob("operation_*.py"))
    return {p.name: digest(p.read_text()) for p in (*producer, Path(__file__))}


def summary(rows, how, code):
    """The report. `how` says what was asked for, so that a sample never looks like a full run."""
    counts = defaultdict(Counter)
    refused = defaultdict(Counter)
    findings, texts = [], {}
    for row in rows:
        for step, result, n in row["counts"]:
            if result.startswith("refused: "):
                counts[step]["refused"] += n
                refused[step][result.removeprefix("refused: ")] += n
            else:
                counts[step][result] += n
        findings += row["findings"]
        texts |= row["texts"]
    now = digests()
    return dict(
        version=1,
        **how,
        evidence=digest("".join(row["evidence"] for row in rows)),
        code=code,
        changed=sorted(k for k in code.keys() | now.keys() if code.get(k) != now.get(k)),
        steps={k: dict(sorted(v.items())) for k, v in sorted(counts.items())},
        refusals={k: dict(sorted(v.items())) for k, v in sorted(refused.items())},
        findings=findings,
        texts=dict(sorted(texts.items())),
    )


def finish(run, job, part, code):
    """Run one job. A kept part is complete and belongs to exactly one version of the code."""
    row = run(job).plain()
    if part:
        if digests() != code:
            raise SystemExit("the code changed during the run")
        draft = part.with_suffix(f".{os.getpid()}")
        draft.write_text(json.dumps(row, sort_keys=True))
        draft.replace(part)
    return row


def study_all(args):
    """Every job in a fixed order. Parts of an interrupted run are read instead of repeated."""
    families = args.family or list(FAMILIES)
    code, seed = digests(), os.environ.get("PYTHONHASHSEED", "random")
    work = [(run_seed, (seed, families), [seed.name, families]) for seed in SEEDS]
    changes = list(jobs(args.cases, args.smoke, families, args.each, args.every))
    work += [(run_case, job, job) for job in changes]
    sample = [job[:4] for job in changes[::10]]
    for i in range(0, len(sample), 8):
        group = [*meddlers(), *sample[i : i + 8]]
        work.append((run_order, group, ["order", group]))
    if args.parts:
        args.parts.mkdir(parents=True, exist_ok=True)
    pool = workers(args.jobs)
    try:
        rows = []
        for run, job, inputs in work:
            part = args.parts and args.parts / f"{digest(json.dumps([code, seed, inputs]))}.json"
            if part and part.exists():
                rows.append(json.loads(part.read_text()))
            else:
                rows.append(pool.submit(finish, run, job, part, code))
        rows = [r if isinstance(r, dict) else r.result() for r in rows]
    finally:
        pool.shutdown(cancel_futures=True)
    mode = "smoke" if args.smoke else "full"
    how = dict(mode=mode, families=families, each=args.each, every=args.every, seed=seed)
    how["reordered"] = len(sample)
    return summary(rows, dict(**how, cases=len(SEEDS) + len(changes)), code)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true", help="the seeds and twelve cases")
    mode.add_argument("--full", action="store_true", help="the seeds and every case")
    parser.add_argument("--cases", type=Path, help="scratch copy of the authenticated panel")
    parser.add_argument("--parts", type=Path, help="keep finished cases here to resume a run")
    parser.add_argument("--every", type=int, default=1, help="use only each n-th case")
    parser.add_argument("--jobs", type=int, default=2, help="worker processes")
    parser.add_argument("--each", action="store_true", help="apply every family on its own")
    parser.add_argument("--family", action="append", choices=FAMILIES)
    parser.add_argument("--output", type=Path, help="instead of a file in reports")
    args = parser.parse_args(argv)
    # Which of several reasons is named can follow the order of a set. All workers share one seed.
    os.environ.setdefault("PYTHONHASHSEED", "11")
    report = study_all(args)
    output = args.output or (SMOKE if args.smoke else REPORT)
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    for step, results in report["steps"].items():
        print(f"{step:32}", ", ".join(f"{k} {v}" for k, v in results.items()))
    grades = Counter(f["grade"] for f in report["findings"])
    told = ", ".join(f"{n} {k}" for k, n in sorted(grades.items())) or "no findings"
    print(told, "in", report["cases"], "changes:", output)
    if report["changed"]:
        print("the code changed during the run:", ", ".join(report["changed"]))
    broken = [f for f, why in report["refusals"].items() if any(NO_SYNTAX in w for w in why)]
    if broken := sorted({*broken} - {"case"}):
        print("rewrites that broke the syntax:", ", ".join(broken))
    # A lost proof is worth a look, but every claim still stands.
    return bool(grades.keys() - {"lost proof"} or report["changed"] or broken)


if __name__ == "__main__":
    raise SystemExit(main())
