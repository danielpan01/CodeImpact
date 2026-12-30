"""What the text of one definition mentions, writes and contains."""

import ast

from scripts.avoid_check_diff import COMPREHENSIONS, FUNCTIONS

# Names that let code find definitions which its text does not mention.
DYNAMIC = {
    "eval",
    "exec",
    "compile",
    "globals",
    "vars",
    "dir",
    "__import__",
    "__dict__",
    "__subclasses__",
    "__getattribute__",
    "import_module",
    "getmembers",
    "getmembers_static",
    "getattr_static",
    "run_module",
    "run_path",
    "_getframe",
    "currentframe",
    "modules",
    "exec_module",
    "load_module",
    "find_spec",
    "reload",
    "iter_modules",
    "walk_packages",
    "entry_points",
    "pickle",
    "cloudpickle",
    "dill",
    "jsonpickle",
    "shelve",
    "marshal",
    "subprocess",
    "multiprocessing",
    "runpy",
    "Popen",
    "system",
    "popen",
    "fork",
}
# A started process has its own memory. It cannot change an object of this one.
PROCESS = {"subprocess", "multiprocessing", "Popen", "system", "popen", "fork"}
# These find or read other objects. Alone they change nothing.
FINDS = set(
    """dir vars globals __dict__ modules __subclasses__ __getattribute__ getmembers entry_points
    getmembers_static getattr_static _getframe currentframe find_spec iter_modules walk_packages
    import_module __import__ pickle cloudpickle dill jsonpickle shelve marshal""".split()
)
LOADS = {"import_module", "__import__", "exec_module", "load_module", "run_path", "run_module"}
FINDS |= LOADS
WINDOWS = {"vars", "globals", "__dict__", "modules"}  # changes of these tables change the program
LOOKUPS = {"getattr", "setattr", "hasattr", "delattr"}
SETTERS, METHODS = {"setattr", "delattr"}, {"__setattr__", "__delattr__"}
PURE = set(
    """abs all any ascii bin bool bytes callable chr complex dict divmod enumerate filter float
    format frozenset hash hex id int isinstance issubclass iter len list map max min object oct ord
    pow print range repr reversed round set slice sorted str sum super tuple type zip staticmethod
    classmethod property capitalize casefold center count encode decode endswith find index isalnum
    isalpha isdigit islower isspace isupper join ljust lower lstrip partition replace rfind rjust
    rpartition rsplit rstrip split splitlines startswith strip swapcase title upper zfill get items
    keys values copy hexdigest total_seconds isoformat strftime""".split()
)


class Digest:
    """What the text of one definition mentions, writes and contains."""

    def __init__(self):
        self.names, self.attrs, self.imports, self.marks = {}, {}, [], []
        self.dynamic, self.dynamics = None, {}
        self.stores, self.shared, self.outer = {}, {}, {}
        self.direct = {}  # stores that are not through the first argument
        self.items, self.texts = False, {}


def lookup(node, digest):
    """A builtin lookup by name. Only a constant name is followed."""
    if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
        name = node.args[1].value
        if isinstance(name, str):
            digest.attrs[name] = None
            if node.func.id in ("setattr", "delattr"):
                digest.stores[name] = digest.direct[name] = None
            return
    digest.dynamic = f"{node.func.id} with a computed name"
    digest.dynamics[digest.dynamic] = node.func.id in ("getattr", "hasattr")


def indirect_write(n, digest, direct):
    """An attribute that the text sets in another way than with a plain setattr() call."""
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in SETTERS:
        if len(n.args) > 1 and not any(isinstance(a, ast.Starred) for a in n.args):
            direct.add(n.func)
    elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
        name = n.args[1] if len(n.args) > 1 else None
        if n.func.attr in METHODS and getattr(n.func.value, "id", "") == "object":
            if isinstance(name, ast.Constant) and isinstance(name.value, str):
                digest.stores[name.value] = digest.direct[name.value] = None
                direct.add(n.func)
    found = None
    if isinstance(n, ast.Name) and n.id in SETTERS and n not in direct:
        found = n.id
    elif isinstance(n, ast.Attribute) and n not in direct:
        if n.attr in METHODS or n.attr in SETTERS and getattr(n.value, "id", "") == "builtins":
            found = n.attr
    if found is not None:
        digest.dynamic = digest.dynamic or f"an indirect {found}"
        digest.dynamics[f"an indirect {found}"] = False


def digest_of(world, node):
    """Summarize a function, a lambda or a list of statements."""
    found = Digest()
    side = world.side
    if isinstance(node, (*FUNCTIONS, ast.Lambda)):
        body = node.body if isinstance(node.body, list) else [node.body]
        stack = [(n, world.info(node).local) for n in body]
        for key in [node, *((node, a.arg) for a in ast.walk(node.args) if isinstance(a, ast.arg))]:
            mark = side.calls.get(key) or side.defaults.get(key)
            if mark is not None:
                found.marks.append(mark)
        for name in ("body",):
            end = side.ends.get((node, name))
            if end is not None:
                found.marks.append(end)
        found.shared |= dict.fromkeys(world.info(node).shared)
        found.outer |= dict.fromkeys(world.info(node).outer)
    else:
        stack = [(n, frozenset()) for n in (node if isinstance(node, list) else [node])]
    direct = set()
    while stack:
        n, bound = stack.pop()
        if n is None:
            continue
        indirect_write(n, found, direct)
        for table in (side.before, side.after, side.ended, side.gaps, side.calls):
            if n in table:
                found.marks.append(table[n])
        for name in ("body", "orelse", "finalbody", "handlers", "cases"):
            if (n, name) in side.ends:
                found.marks.append(side.ends[n, name])
        inner = bound
        if isinstance(n, (*FUNCTIONS, ast.Lambda, *COMPREHENSIONS)):
            info = world.info(n)
            inner = bound | info.local
            found.shared |= dict.fromkeys(info.shared)
            found.outer |= dict.fromkeys(info.outer)
        if isinstance(n, FUNCTIONS):
            a = n.args
            stack += [(x, bound) for x in [*n.decorator_list, *a.defaults, *a.kw_defaults]]
            stack += [(x, inner) for x in n.body]
            continue
        if isinstance(n, ast.AnnAssign):
            stack += [(n.target, bound), (n.value, bound)]
            continue
        if isinstance(n, ast.Name):
            if isinstance(n.ctx, ast.Load):
                if n.id not in bound:
                    found.names[n.id] = None
            elif n.id not in bound:
                found.shared[n.id] = None
        elif isinstance(n, ast.Attribute):
            if n.attr != "system" or getattr(n.value, "id", "") != "platform":
                found.attrs[n.attr] = None
            if not isinstance(n.ctx, ast.Load):
                found.stores[n.attr] = None
                if not (isinstance(n.value, ast.Name) and n.value.id == "self"):
                    found.direct[n.attr] = None
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            found.texts[n.value] = None
        elif isinstance(n, ast.Subscript) and not isinstance(n.ctx, ast.Load):
            found.items = True
        elif isinstance(n, ast.AugAssign):
            found.items = True
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            found.imports.append(n)
        elif isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id in LOOKUPS:
                lookup(n, found)
            elif isinstance(f, (ast.Name, ast.Attribute)):
                called = f.id if isinstance(f, ast.Name) else f.attr
                if called in ("attrgetter", "methodcaller"):
                    if n.args and isinstance(n.args[0], ast.Constant):
                        found.attrs |= dict.fromkeys(str(n.args[0].value).split("."))
                    else:
                        found.dynamic = f"{called} with a computed name"
                        found.dynamics[found.dynamic] = True
                if called not in PURE:
                    found.items = True
            else:
                found.items = True
        stack += [(x, inner) for x in ast.iter_child_nodes(n)]
    for name in [*found.names, *found.attrs]:
        if name in DYNAMIC:
            found.dynamic = found.dynamic or name
            if name not in PROCESS:
                found.dynamics[name] = name in FINDS
    return found
