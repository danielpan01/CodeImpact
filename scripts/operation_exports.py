"""Public names of standard modules, for a `from module import name` that one revision lacks.

A missing name makes the import fail, which keeps a recommendation. The modules listed as imports
are loaded with the standard test tools anyway. The table names the common rest.
"""

import abc
import argparse
import ast
import asyncio
import base64
import codecs
import collections
import collections.abc
import concurrent.futures
import contextlib
import copy
import dataclasses
import datetime
import decimal
import difflib
import enum
import errno
import fnmatch
import fractions
import functools
import heapq
import html
import inspect
import io
import itertools
import json
import logging
import math
import numbers
import operator
import os
import os.path
import pathlib
import pprint
import re
import shlex
import signal
import socket
import stat
import string
import struct
import subprocess
import textwrap
import threading
import time
import traceback
import types
import typing
import unicodedata
import unittest
import urllib.parse
import warnings
import weakref

LOADED = {
    name: module
    for name, module in {
        "collections.abc": collections.abc,
        "concurrent.futures": concurrent.futures,
        "os.path": os.path,
        "urllib.parse": urllib.parse,
        **{
            m.__name__: m
            for m in (
                *(abc, argparse, ast, asyncio, base64, codecs, collections, contextlib, copy),
                *(dataclasses, datetime, decimal, difflib, enum, errno, fnmatch, fractions),
                *(functools, heapq, html, inspect, io, itertools, json, logging, math, numbers),
                *(operator, os, pathlib, pprint, re, shlex, signal, socket, stat, string, struct),
                *(subprocess, textwrap, threading, time, traceback, types, typing, unicodedata),
                *(unittest, warnings, weakref),
            )
        },
    }.items()
}
NAMED = {
    name: frozenset(words.split())
    for name, words in {
        "bisect": "bisect bisect_left bisect_right insort insort_left insort_right",
        "calendar": "monthrange timegm isleap month_name day_name month_abbr day_abbr",
        "configparser": "ConfigParser RawConfigParser NoSectionError NoOptionError",
        "csv": "DictReader DictWriter reader writer QUOTE_ALL QUOTE_MINIMAL QUOTE_NONE",
        "getpass": "getpass getuser",
        "glob": "glob iglob escape",
        "hashlib": "md5 new sha1 sha224 sha256 sha384 sha512 blake2b blake2s sha3_256",
        "hmac": "new compare_digest HMAC digest",
        "http": "HTTPStatus HTTPMethod",
        "importlib": "import_module reload util invalidate_caches",
        "importlib.metadata": "version metadata distribution distributions requires files "
        "entry_points PackageNotFoundError",
        "importlib.resources": "files as_file path open_text read_text",
        "platform": "system machine python_version platform node release processor",
        "queue": "Queue LifoQueue PriorityQueue SimpleQueue Empty Full",
        "random": "Random random randint choice choices sample shuffle uniform seed randrange",
        "secrets": "token_hex token_bytes token_urlsafe choice compare_digest randbelow",
        "shutil": "rmtree copy copy2 copyfile copytree move which make_archive copyfileobj",
        "statistics": "mean median stdev variance mode fmean pstdev",
        "sys": "argv exit stdin stdout stderr version_info platform path modules executable",
        "tempfile": "NamedTemporaryFile TemporaryDirectory TemporaryFile mkdtemp mkstemp "
        "gettempdir SpooledTemporaryFile",
        "unittest.mock": "ANY AsyncMock DEFAULT MagicMock Mock NonCallableMock PropertyMock call "
        "create_autospec mock_open patch seal sentinel",
        "urllib.error": "HTTPError URLError",
        "urllib.request": "Request urlopen urlretrieve build_opener",
        "uuid": "UUID uuid1 uuid3 uuid4 uuid5 NAMESPACE_DNS NAMESPACE_URL",
        "zipfile": "ZipFile BadZipFile ZIP_DEFLATED ZIP_STORED is_zipfile",
        "zoneinfo": "ZoneInfo ZoneInfoNotFoundError available_timezones",
    }.items()
}


def exported(name):
    """Does this dotted name end in a name that its standard module is known to have?"""
    module, _, last = name.rpartition(".")
    if module in NAMED:
        return last in NAMED[module]
    found = LOADED.get(module)
    return found is not None and (last in vars(found) or last in getattr(found, "__all__", ()))


def public(module):
    """Names of a star import, or None when the module is not known."""
    found = LOADED.get(module)
    if found is None:
        return None
    return getattr(found, "__all__", None) or [n for n in vars(found) if not n.startswith("_")]
