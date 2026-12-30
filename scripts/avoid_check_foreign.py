"""Objects of the library that code may change, judged by the names that it uses."""

import ast
import functools
import sys
import types

from scripts.avoid_check_reach import FRAMES
from scripts.avoid_check_values import (
    MISSING,
    Class,
    Function,
    Instance,
    Module,
    Native,
    Outer,
    Unknown,
    contents,
    plain,
)

# Functions and methods that change the process or an object of the library for all later code.
CHANGERS = set(
    """register register_error unregister add_type constructor add_extension remove_extension
    addLevelName setLoggerClass setLogRecordFactory captureWarnings setlocale chdir fchdir chroot
    umask putenv unsetenv tzset __setattr__ __delattr__ __setitem__ __delitem__ setcontext
    setrecursionlimit set_int_max_str_digits install_opener register_adapter register_converter
    register_dialect unregister_dialect field_size_limit register_archive_format
    register_unpack_format unregister_archive_format unregister_unpack_format register_namespace
    setdefaulttimeout set_event_loop_policy set_start_method registerDOMImplementation
    add_charset add_alias add_codec clear_overloads""".split()
)
MOCKED = {"return_value", "side_effect"}


def foreign(m, found):
    """What the code may change, by the names it uses: texts for parts of the library itself, and
    objects of the library that the project holds."""
    known, uses, things = {}, found.uses, list(found.things)
    risky = CHANGERS | FRAMES | {"copyreg", "add_note"}
    risky |= {"finalize", "weakref"} if found.met else set()
    yield from sorted(risky & found.used.keys())
    for name, v in labels(m, things):
        known.setdefault(name, []).append(v)
    changed = uses.changed.keys() | uses.member.keys() | uses.leaks.keys()
    yield from {"__dict__"} & changed
    direct, pairs = named_attributes(found.codes)
    mocks = any(isinstance(v, Native) and v.kind == "mock" for v in things)
    direct = [p for p in direct if p[0] not in ("self", "cls") and (mocks or p[1] not in MOCKED)]
    stores = [p for p in direct if p in uses.named or p[1] is None]
    loose = uses.vague.keys() | uses.owned.keys()  # also through type(x) and x.__class__
    local = [p for p in direct if p not in uses.named and p[1] in loose]
    pairs = [p for p in pairs if p[1] in changed]
    modules = homes(things)
    members = {n for module in modules for n in inside(module.__name__)}
    for owner, attr in stores:
        for v in known.get(owner, ()):
            if isinstance(v, Outer) or isinstance(v, Native) and v.kind == "logger":
                yield f"{owner}.{attr}"
            elif not isinstance(v, Module) and not named_by_code(m, v):
                yield v
        if owner not in known and (attr is None or attr in members):
            yield f"{owner}.{attr or 'any attribute'}"
    for owner, attr in local:
        if attr in members or owner == "__class__":
            yield f"{owner}.{attr}"
    for module in modules:
        last = module.__name__.rpartition(".")[2]
        for owner, name in pairs:
            if isinstance(vars(module).get(name), (dict, list, set)):
                values = known.get(owner, ())
                same = any(isinstance(v, Outer) and v.real is module for v in values)
                if same or not values and owner in ("", last):
                    yield f"{owner}.{name}"
    for name in changed:
        for v in known.get(name, ()):
            if isinstance(v, Unknown) or isinstance(v, Instance) and isinstance(v.cls, Outer):
                yield v


@functools.cache
def inside(name):
    """The names in a module of the library and in its classes."""
    space = vars(sys.modules[name])
    classes = [c for c in list(space.values()) if isinstance(c, type)]
    return {*space, *(n for c in classes for n in dir(c))}


def named_by_code(m, v):
    """The attributes of the object are followed under the name of a captured definition."""
    return isinstance(v, (Class, Function, Instance)) and "::" in str(m.holder_name(v))


def homes(things):
    """The modules of the library that define the known objects."""
    found = {}
    for real in [v.real for v in things if isinstance(v, Outer) and v.real is not MISSING]:
        whole = isinstance(real, types.ModuleType)
        module = real if whole else sys.modules.get(getattr(real, "__module__", None) or "")
        if module is not None:
            found[module.__name__] = module
    return list(found.values())


def named_attributes(codes):
    """(last name of the owner, attribute) of every direct store and of every read."""
    stores, reads = {}, {}
    trees = [n for node, _ in codes for n in (node if isinstance(node, list) else [node])]
    for n in (n for tree in trees for n in ast.walk(tree)):
        if isinstance(n, ast.Attribute):
            if isinstance(n.ctx, ast.Load):
                reads[word(n.value), n.attr] = None
            else:
                stores[receiver(n.value), n.attr] = None
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and len(n.args) > 1:
            if n.func.id in ("setattr", "delattr"):
                stores[receiver(n.args[0]), getattr(n.args[1], "value", None)] = None
    return list(stores), list(reads)


def receiver(node):
    """The last name of an owner. A class that is reached through an object has its own word."""
    through = None
    if isinstance(node, ast.Attribute) and node.attr == "__class__":
        through = node.value
    elif isinstance(node, ast.Call) and word(node.func) == "type" and node.args:
        through = node.args[0]
    if through is None:
        return word(node)
    return word(through) if word(through) in ("self", "cls") else "__class__"


def word(node):
    """The last name of an expression, or an empty text."""
    return getattr(node, "id", None) or getattr(node, "attr", "")


def holders(m, v):
    """Places of the project from before the test that lead to the object."""
    for module in list(m.modules.values()):
        for name, value in list(module.names.items()):
            if leads(value, v):
                yield "var", module.node, name


def leads(value, v):
    stack, seen = [value], set()
    while stack:
        x = stack.pop()
        if x is v:
            return True
        if plain(x) or id(x) in seen or isinstance(x, (Module, Outer)):
            continue
        seen.add(id(x))
        stack += contents(x)
        if isinstance(x, Class):
            stack += x.names.values()
        elif isinstance(x, Function):
            scope = x.outer
            while scope and not isinstance(scope.node, ast.Module) and id(scope) not in seen:
                seen.add(id(scope))
                stack += scope.names.values()
                scope = scope.outer
    return False


def labels(m, things):
    """Every object from before the test with the names that lead to it."""
    for module in list(m.modules.values()):
        yield module.name.rpartition(".")[2], module
        yield from list(module.names.items())
    for v in list(things):
        if isinstance(v, Class):
            yield from list(v.names.items())
        elif isinstance(v, (Instance, Function, Outer)):
            yield from list(v.attrs.items())
    scopes = {}
    for v in list(things):
        scope = v.outer if isinstance(v, Function) else None
        while scope is not None and scope not in scopes:
            scopes[scope] = None
            yield from list(scope.names.items())
            scope = scope.outer
