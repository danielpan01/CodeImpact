"""Names of the standard library. The real modules only supply classes, constants and pure rules."""

import abc
import argparse
import array
import ast
import asyncio
import atexit
import base64
import binascii
import bisect
import builtins
import calendar
import codecs
import collections
import collections.abc
import colorsys
import concurrent.futures
import configparser
import contextlib
import contextvars
import copy
import csv
import dataclasses
import datetime
import decimal
import difflib
import email.message
import email.utils
import enum
import errno
import fnmatch
import fractions
import functools
import gc
import getpass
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
import keyword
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
import secrets
import select
import shlex
import shutil
import signal
import socket
import sqlite3
import ssl
import stat
import statistics
import string
import struct
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import tokenize
import tomllib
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
import xml.etree.ElementTree
import zipfile
import zlib
import zoneinfo

from scripts.avoid_check_values import MISSING, SCALARS

MODULES = {
    m.__name__: m
    for m in (
        abc,
        argparse,
        array,
        ast,
        asyncio,
        atexit,
        base64,
        binascii,
        bisect,
        builtins,
        calendar,
        codecs,
        collections,
        collections.abc,
        colorsys,
        concurrent,
        concurrent.futures,
        configparser,
        contextlib,
        contextvars,
        copy,
        csv,
        dataclasses,
        datetime,
        decimal,
        difflib,
        email,
        email.message,
        email.utils,
        enum,
        errno,
        fnmatch,
        fractions,
        functools,
        gc,
        getpass,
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
        secrets,
        select,
        shlex,
        shutil,
        signal,
        socket,
        sqlite3,
        ssl,
        stat,
        statistics,
        string,
        struct,
        subprocess,
        sys,
        tempfile,
        textwrap,
        threading,
        time,
        tokenize,
        tomllib,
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
        xml.etree,
        xml.etree.ElementTree,
        zipfile,
        zlib,
        zoneinfo,
    )
}
MODULES["os.path"] = os.path
MODULES["collections.abc"] = collections.abc
# Modules whose constants depend on the machine, the process or the release.
VARIABLE = {"os", "os.path", "sys", "platform", "time", "locale", "socket", "ssl", "tempfile"}
VARIABLE |= {"threading", "multiprocessing", "signal", "sqlite3", "select", "zlib"}
VARIABLE |= {"errno", "resource", "mimetypes", "unicodedata", "tracemalloc", "site", "sysconfig"}
VARIABLE |= {"mmap", "decimal", "hashlib", "stat", "gc", "webbrowser", "curses", "ctypes"}
SPECIAL = {
    "os.environ",
    "sys.argv",
    "sys.modules",
    "sys.path",
    "sys.stdin",
    "sys.stdout",
    "sys.stderr",
    "sys.version_info",
    "sys.flags",
    "unittest.mock.ANY",
    "unittest.mock.DEFAULT",
    "unittest.mock.sentinel",
    "unittest.mock.call",
}


def member(holder, name):
    """Attribute of a real module or class, without running a module hook."""
    if isinstance(holder, types.FunctionType):
        return vars(holder).get(name, MISSING)
    if isinstance(holder, types.ModuleType):
        return vars(holder).get(name, MODULES.get(f"{holder.__name__}.{name}", MISSING))
    if isinstance(holder, type):
        for c in holder.__mro__:
            if name in vars(c):
                return getattr(holder, name)
    return MISSING


def constant(value):
    return isinstance(value, SCALARS)
