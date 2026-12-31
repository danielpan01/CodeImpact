"""What a function of the standard library reads besides its operands."""

import functools
import sys
import types

CONTEXT = set("getcontext setcontext localcontext DefaultContext BasicContext".split())
CONTEXT |= {"ExtendedContext", "Context"}
CONTAINERS = (list, dict, set, bytearray)


def codes(value):
    """Code objects of a function or of the members of a class."""
    if isinstance(value, type):
        waiting = [m for v in vars(value).values() for m in (v, *parts(v))]
    else:
        waiting = [value]
    waiting = [getattr(v, "__code__", None) for v in waiting]
    while waiting:
        code = waiting.pop()
        if isinstance(code, types.CodeType):
            yield code
            waiting += code.co_consts


def parts(member):
    names = ("__func__", "__wrapped__", "fget", "fset", "func")
    return [getattr(member, n, None) for n in names]


@functools.cache
def below(module):
    """Modules that the code of one library package uses, and all names in this code."""
    modules, names, waiting = set(), set(), [module]
    while waiting:
        name = waiting.pop()
        real = sys.modules.get(name)
        if name in modules or real is None:
            continue
        modules.add(name)
        if name.partition(".")[0] != module.partition(".")[0]:
            continue
        for value in list(vars(real).values()):
            if isinstance(value, types.ModuleType):
                waiting.append(value.__name__)
            elif isinstance(value, (type, types.FunctionType, types.BuiltinFunctionType)):
                waiting.append(value.__module__)
                if value.__module__ == name:
                    for code in codes(value):
                        names.update(code.co_names)
                        names.update(c for c in code.co_consts if isinstance(c, str))
    return modules, names


def home(holder):
    """The module of a qualified library name."""
    while holder and holder not in sys.modules:
        holder = holder.rpartition(".")[0]
    return holder


@functools.cache
def depends(function, holder, name):
    """Another value of this attribute can change what the function returns."""
    module = home(function)
    modules, names = below(module)
    changed = home(holder.removesuffix(" object"))
    if changed == "builtins":
        return name in names
    return changed in modules and (name in names or changed == "decimal")


@functools.cache
def settings(function):
    """Names of tables and of contexts that the function can read."""
    modules, names = below(home(function))
    found = set(CONTEXT) if "decimal" in modules else set()
    for real in (sys.modules[m] for m in modules):
        if hasattr(real, "__file__"):
            found |= {k for k, v in vars(real).items() if isinstance(v, CONTAINERS) and k in names}
    return {n for n in found if not n.startswith("_")}


@functools.cache
def owners(function):
    """Words by which code can name the modules and classes below a function."""
    modules, _ = below(home(function))
    found = {m.rpartition(".")[2] for m in modules}
    for real in (sys.modules[m] for m in modules):
        found |= {k for k, v in vars(real).items() if isinstance(v, type)}
    return found
