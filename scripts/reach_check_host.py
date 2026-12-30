"""The standard library as a fixed table: descriptions, constants and pure operations.

Only the operations listed here run, and only on values that the evaluator knows completely.
None of them touches a file, a clock, the environment or a process.
"""

import abc
import argparse
import array
import ast
import asyncio
import base64
import binascii
import bisect
import calendar
import cmath
import codecs
import collections
import collections.abc
import colorsys
import concurrent.futures
import configparser
import contextlib
import copy
import csv
import ctypes
import dataclasses
import datetime
import decimal
import difflib
import dis
import email
import email.header
import email.message
import email.mime.multipart
import email.mime.text
import email.utils
import enum
import errno
import fnmatch
import fractions
import functools
import gc
import getpass
import gettext
import glob
import gzip
import hashlib
import heapq
import hmac
import html
import html.parser
import http
import http.client
import http.cookies
import http.server
import importlib
import importlib.metadata
import importlib.util
import inspect
import io
import ipaddress
import itertools
import json
import json.decoder
import json.encoder
import keyword
import linecache
import locale
import logging
import logging.config
import logging.handlers
import math
import mimetypes
import multiprocessing
import numbers
import operator
import os
import os.path
import pathlib
import pickle
import pkgutil
import platform
import pprint
import queue
import random
import re
import sched
import secrets
import select
import shelve
import shlex
import shutil
import signal
import site
import smtplib
import socket
import socketserver
import sqlite3
import ssl
import stat
import statistics
import string
import struct
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import textwrap
import threading
import time
import timeit
import token
import tokenize
import traceback
import types
import typing
import unicodedata
import unittest
import unittest.mock
import urllib
import urllib.error
import urllib.parse
import urllib.request
import uuid
import warnings
import weakref
import xml.dom.minidom
import xml.etree.ElementTree
import zipfile
import zlib
import zoneinfo

LIBRARY = {
    m.__name__: m
    for m in (
        abc,
        argparse,
        array,
        ast,
        asyncio,
        base64,
        binascii,
        bisect,
        calendar,
        cmath,
        codecs,
        collections,
        collections.abc,
        colorsys,
        concurrent,
        concurrent.futures,
        configparser,
        contextlib,
        copy,
        csv,
        ctypes,
        dataclasses,
        datetime,
        decimal,
        difflib,
        dis,
        email,
        email.header,
        email.message,
        email.mime,
        email.mime.multipart,
        email.mime.text,
        email.utils,
        enum,
        errno,
        fnmatch,
        fractions,
        functools,
        gc,
        getpass,
        gettext,
        glob,
        gzip,
        hashlib,
        heapq,
        hmac,
        html,
        html.parser,
        http,
        http.client,
        http.cookies,
        http.server,
        importlib,
        importlib.metadata,
        importlib.util,
        inspect,
        io,
        ipaddress,
        itertools,
        json,
        json.decoder,
        json.encoder,
        keyword,
        linecache,
        locale,
        logging,
        logging.config,
        logging.handlers,
        math,
        mimetypes,
        multiprocessing,
        numbers,
        operator,
        os,
        pathlib,
        pickle,
        pkgutil,
        platform,
        pprint,
        queue,
        random,
        re,
        sched,
        secrets,
        select,
        shelve,
        shlex,
        shutil,
        signal,
        site,
        smtplib,
        socket,
        socketserver,
        sqlite3,
        ssl,
        stat,
        statistics,
        string,
        struct,
        subprocess,
        sys,
        sysconfig,
        tarfile,
        tempfile,
        textwrap,
        threading,
        time,
        timeit,
        token,
        tokenize,
        traceback,
        types,
        typing,
        unicodedata,
        unittest,
        unittest.mock,
        urllib,
        urllib.error,
        urllib.parse,
        urllib.request,
        uuid,
        warnings,
        weakref,
        xml,
        xml.dom,
        xml.dom.minidom,
        xml.etree,
        xml.etree.ElementTree,
        zipfile,
        zlib,
        zoneinfo,
    )
}
LIBRARY["os.path"] = os.path
STANDARD = frozenset(sys.stdlib_module_names)

# Functions whose result follows from their arguments alone.
PURE = frozenset(
    f"{module}.{name}"
    for module, names in {
        "os.path": "join dirname basename split splitext normpath isabs commonprefix commonpath",
        "os": "fspath fsencode fsdecode",
        "math": "ceil floor sqrt log log2 log10 log1p exp expm1 pow sin cos tan asin acos atan "
        "atan2 sinh cosh tanh asinh acosh atanh degrees radians hypot isclose isnan isinf isfinite "
        "fabs fmod modf trunc copysign gcd lcm fsum prod dist erf erfc gamma lgamma frexp ldexp "
        "isqrt comb perm remainder ulp nextafter cbrt exp2 sumprod",
        "cmath": "sqrt exp log phase polar rect isclose isnan isinf",
        "re": "compile match search fullmatch split findall finditer sub subn escape",
        "json": "loads dumps",
        "textwrap": "dedent indent wrap fill shorten",
        "string": "capwords",
        "base64": "b64encode b64decode urlsafe_b64encode urlsafe_b64decode standard_b64encode "
        "standard_b64decode b32encode b32decode b16encode b16decode b85encode b85decode",
        "binascii": "hexlify unhexlify b2a_hex a2b_hex crc32",
        "zlib": "crc32 adler32",
        "struct": "pack unpack calcsize",
        "urllib.parse": "quote unquote quote_plus unquote_plus urlencode urlparse urlsplit "
        "urlunparse urlunsplit urljoin parse_qs parse_qsl urldefrag quote_from_bytes "
        "unquote_to_bytes",
        "html": "escape unescape",
        "unicodedata": "normalize category name lookup numeric digit decimal combining "
        "east_asian_width bidirectional",
        "fnmatch": "fnmatch fnmatchcase filter translate",
        "shlex": "split quote join",
        "calendar": "isleap leapdays monthrange weekday timegm",
        "colorsys": "rgb_to_hls hls_to_rgb rgb_to_hsv hsv_to_rgb rgb_to_yiq yiq_to_rgb",
        "statistics": "mean median mode stdev variance pstdev pvariance fmean geometric_mean "
        "harmonic_mean median_low median_high multimode quantiles",
        "hashlib": "md5 sha1 sha224 sha256 sha384 sha512 blake2b blake2s new sha3_256 sha3_512",
        "keyword": "iskeyword issoftkeyword",
        "ast": "literal_eval parse dump unparse",
        "ipaddress": "ip_address ip_network ip_interface",
        "difflib": "get_close_matches unified_diff ndiff",
        "email.utils": "parseaddr formataddr parsedate parsedate_to_datetime parsedate_tz",
        "stat": "S_ISDIR S_ISREG S_ISLNK S_IMODE S_IFMT",
        "codecs": "encode decode",
        "decimal": "",
        "operator": "",
    }.items()
    for name in names.split()
)

# The class of the result where the documentation fixes it. None stands for the value None.
RETURNS = {
    f"{module}.{name}": kind
    for module, rows in {
        "os": {
            str: "getcwd getenvb strerror readlink",
            list: "listdir",
            int: "getpid getppid getuid geteuid getgid cpu_count open dup umask",
            bool: "access",
            None: "mkdir makedirs remove unlink rmdir removedirs rename replace chdir chmod utime "
            "close symlink kill link putenv unsetenv",
        },
        "os.path": {
            str: "join dirname basename normpath abspath realpath expanduser expandvars relpath "
            "commonprefix commonpath normcase",
            bool: "exists isfile isdir islink isabs samefile ismount lexists",
            int: "getsize",
            float: "getmtime getatime getctime",
        },
        "time": {
            float: "time monotonic perf_counter process_time mktime",
            int: "time_ns monotonic_ns perf_counter_ns",
            str: "strftime ctime asctime",
            None: "sleep tzset",
        },
        "random": {
            float: "random uniform gauss normalvariate triangular expovariate betavariate",
            int: "randint randrange getrandbits",
            list: "sample choices",
            None: "seed shuffle",
        },
        "json": {str: "dumps", None: "dump"},
        "base64": {bytes: "b64encode b64decode urlsafe_b64encode urlsafe_b64decode"},
        "textwrap": {str: "dedent indent fill shorten", list: "wrap"},
        "urllib.parse": {
            str: "quote unquote quote_plus unquote_plus urlencode urljoin urlunparse urlunsplit",
            dict: "parse_qs",
            list: "parse_qsl",
        },
        "html": {str: "escape unescape"},
        "shutil": {None: "rmtree copyfileobj copymode copystat", str: "copyfile copy copy2"},
        "tempfile": {str: "mkdtemp gettempdir mktemp gettempprefix", tuple: "mkstemp"},
        "platform": {
            str: "system release machine node platform version processor python_version "
            "python_implementation",
        },
        "secrets": {str: "token_hex token_urlsafe", bytes: "token_bytes", int: "randbelow"},
        "socket": {str: "gethostname gethostbyname getfqdn inet_ntoa", bytes: "inet_aton"},
        "getpass": {str: "getuser getpass"},
        "warnings": {
            None: "warn warn_explicit simplefilter filterwarnings resetwarnings",
        },
        "logging": {
            None: "debug info warning error critical exception log basicConfig disable shutdown "
            "captureWarnings addLevelName setLoggerClass",
            str: "getLevelName",
        },
        "logging.config": {None: "dictConfig fileConfig"},
        "traceback": {
            str: "format_exc",
            list: "format_exception format_tb format_stack format_exception_only format_list",
            None: "print_exc print_exception print_stack print_tb",
        },
        "glob": {list: "glob", str: "escape"},
        "gc": {int: "collect", None: "enable disable"},
        "pprint": {str: "pformat", None: "pprint pp"},
        "locale": {str: "setlocale getpreferredencoding", dict: "localeconv"},
        "email.utils": {
            str: "formatdate make_msgid format_datetime formataddr",
            tuple: "parseaddr",
        },
        "signal": {None: "alarm"},
        "pickle": {bytes: "dumps", None: "dump"},
        "sys": {int: "getrecursionlimit getsizeof getrefcount", None: "setrecursionlimit"},
        "mimetypes": {tuple: "guess_type"},
        "inspect": {str: "getsource getdoc cleandoc getfile getsourcefile"},
        "importlib.metadata": {str: "version"},
        "math": {
            float: "sqrt log log2 log10 exp sin cos tan atan atan2 pow fsum hypot radians degrees",
            int: "ceil floor trunc gcd factorial",
            bool: "isnan isinf isfinite isclose",
        },
        "re": {str: "sub escape", list: "split findall"},
        "struct": {bytes: "pack", tuple: "unpack", int: "calcsize"},
        "binascii": {bytes: "hexlify unhexlify", int: "crc32"},
        "statistics": {},
        "threading": {int: "get_ident active_count"},
        "uuid": {},
    }.items()
    for kind, names in rows.items()
    for name in names.split()
}

# Methods whose documented result has a fixed class, by class of the receiver.
METHODS = {
    pathlib.Path: {
        bool: "exists is_file is_dir is_symlink is_mount samefile is_absolute is_relative_to match",
        str: "read_text as_posix as_uri owner group name stem suffix anchor drive root",
        bytes: "read_bytes",
        int: "write_text write_bytes",
        None: "mkdir rmdir unlink touch chmod symlink_to",
        pathlib.Path: "resolve absolute expanduser with_name with_suffix with_stem joinpath "
        "relative_to parent rename replace readlink home cwd",
        tuple: "parts",
        list: "suffixes",
    },
    datetime.datetime: {
        str: "isoformat strftime ctime",
        float: "timestamp",
        int: "year month day hour minute second microsecond toordinal weekday isoweekday",
        datetime.datetime: "replace astimezone now utcnow today fromtimestamp",
        datetime.date: "date",
        datetime.time: "time timetz",
    },
    datetime.date: {
        str: "isoformat strftime ctime",
        int: "year month day toordinal weekday isoweekday",
        datetime.date: "replace today",
    },
    datetime.timedelta: {float: "total_seconds", int: "days seconds microseconds"},
    uuid.UUID: {str: "hex urn", int: "int version", bytes: "bytes"},
    logging.Logger: {
        None: "debug info warning error critical exception log setLevel addHandler removeHandler "
        "addFilter removeFilter warn",
        bool: "isEnabledFor hasHandlers",
        int: "getEffectiveLevel",
    },
    logging.Handler: {
        None: "setLevel setFormatter acquire release flush close addFilter removeFilter",
        str: "format",
    },
    io.StringIO: {str: "getvalue read readline", int: "write tell seek", list: "readlines"},
    io.BytesIO: {bytes: "getvalue read readline", int: "write tell seek", list: "readlines"},
    threading.Thread: {None: "start join run", bool: "is_alive"},
    threading.Event: {None: "set clear", bool: "is_set wait"},
    queue.Queue: {None: "put put_nowait task_done join", bool: "empty full", int: "qsize"},
    random.Random: {
        float: "random uniform gauss",
        int: "randint randrange getrandbits",
        list: "sample choices",
        None: "seed shuffle",
    },
}
CONSTRUCTED = {
    "logging.getLogger": logging.Logger,
    "threading.Lock": None,
    "tempfile.TemporaryDirectory": tempfile.TemporaryDirectory,
    "uuid.uuid4": uuid.UUID,
    "uuid.uuid1": uuid.UUID,
    "subprocess.run": subprocess.CompletedProcess,
    "argparse.ArgumentParser": argparse.ArgumentParser,
}

# Calls that make a file, a lock or a similar object whose `with` block lets every exception pass.
KEEPERS = frozenset(
    f"{module}.{name}"
    for module, names in {
        "builtins": "open",
        "io": "open FileIO",
        "os": "fdopen scandir",
        "codecs": "open",
        "gzip": "open GzipFile",
        "bz2": "open BZ2File",
        "lzma": "open LZMAFile",
        "tarfile": "open TarFile",
        "zipfile": "ZipFile ZipFile.open",
        "tokenize": "open",
        "shelve": "open",
        "mmap": "mmap",
        "tempfile": "TemporaryFile NamedTemporaryFile SpooledTemporaryFile TemporaryDirectory",
        "pathlib": "Path.open PosixPath.open WindowsPath.open",
        "socket": "socket create_connection",
        "sqlite3": "connect",
        "subprocess": "Popen",
        "urllib.request": "urlopen",
        "concurrent.futures": "ThreadPoolExecutor ProcessPoolExecutor",
        "threading": "Lock RLock Condition Semaphore BoundedSemaphore",
        "multiprocessing": "Lock RLock Condition Semaphore BoundedSemaphore",
    }.items()
    for name in names.split()
)

# Immutable values that the evaluator keeps, with the names that would leave pure computation.
IMMUTABLE = {
    datetime.datetime: "now utcnow today fromtimestamp timestamp astimezone",
    datetime.date: "today fromtimestamp",
    datetime.time: "",
    datetime.timedelta: "",
    datetime.timezone: "",
    decimal.Decimal: "",
    fractions.Fraction: "",
    uuid.UUID: "",
    re.Pattern: "sub subn",
    re.Match: "",
    pathlib.PurePath: "",
    ipaddress.IPv4Address: "",
    ipaddress.IPv6Address: "",
    ipaddress.IPv4Network: "",
    ipaddress.IPv6Network: "",
    urllib.parse.ParseResult: "",
    urllib.parse.SplitResult: "",
    urllib.parse.DefragResult: "",
    enum.Enum: "",
    memoryview: "",
    type(hashlib.sha256()): "update",
    struct.Struct: "",
    types.MappingProxyType: "",
    string.Template: "",
}
BUILDABLE = (
    datetime.datetime,
    datetime.date,
    datetime.time,
    datetime.timedelta,
    datetime.timezone,
    decimal.Decimal,
    fractions.Fraction,
    uuid.UUID,
    pathlib.PurePath,
    struct.Struct,
)


def impure(host, name):
    """Whether an attribute of an immutable library value can look at the outside."""
    for cls, names in IMMUTABLE.items():
        if isinstance(host, cls):
            if name in names.split():
                return True
            return isinstance(host, pathlib.Path) and not hasattr(pathlib.PurePath, name)
    return True


def keepable(host):
    return isinstance(host, tuple(IMMUTABLE)) and not (
        isinstance(host, pathlib.PurePath) and type(host).__name__ not in PATHS
    )


PATHS = ("PosixPath", "PurePosixPath", "WindowsPath", "PureWindowsPath")


def returned(cls, name):
    """The documented result class of a method, MISSING-like `...` when there is none."""
    for base in cls.__mro__:
        for kind, names in METHODS.get(base, {}).items():
            if name in names.split():
                return kind
    return ...


def costly(pattern):
    """Whether a pattern repeats something that itself repeats without a bound."""

    def walk(items, repeated):
        for code, value in items:
            name = str(code)
            if name in ("MAX_REPEAT", "MIN_REPEAT"):
                low, high, inner = value
                wide = high is re._constants.MAXREPEAT
                if wide and repeated:
                    return True
                if walk(inner, repeated or wide):
                    return True
            elif name == "SUBPATTERN":
                if walk(value[-1], repeated):
                    return True
            elif name == "BRANCH":
                if any(walk(part, repeated) for part in value[1]):
                    return True
            elif name in ("ASSERT", "ASSERT_NOT") and walk(value[1], repeated):
                return True
        return False

    try:
        return walk(re._parser.parse(pattern), False)
    except (re.error, OverflowError, RecursionError):
        return False
