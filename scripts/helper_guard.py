"""Bilateral source proof for a count check inside an exported directory loop."""

import ast
from collections import Counter, defaultdict
from copy import deepcopy
from functools import partial
from pathlib import PurePosixPath

from codeimpact.equality import body
from codeimpact.partial_bindings import audit, dotted
from scripts.batch_paths import shape
from scripts.package_formatter import MAX_NODES, syntax
from scripts.package_registry_source import Unknown, assigned, name, only, site
from scripts.package_registry_source import require as check
from scripts.postponed_imports import plain
from scripts.scope_companion import Blocked

BUILTINS = {"isinstance", "int", "len", "set", "range", "sum", "ImportError", "ValueError"}
DYNAMIC = {
    "eval",
    "exec",
    "globals",
    "vars",
    "locals",
    "getattr",
    "setattr",
    "delattr",
    "patch",
    "monkeypatch",
    "__import__",
    "__dict__",
    "__globals__",
    "__builtins__",
    "__getattribute__",
    "__delattr__",
    "__setattr__",
    "__code__",
    "__defaults__",
    "modules",
}
STANDARD = {"pathlib", "os", "random", "shutil", "tqdm", "builtins"}
MODES = {"040000": "tree", "100644": "blob", "100755": "blob"}
DECLINE = (
    Unknown,
    Blocked,
    SyntaxError,
    LookupError,
    TypeError,
    ValueError,
    AttributeError,
    RecursionError,
    OverflowError,
)


def canonical(value):
    check(isinstance(value, str) and 0 < len(value) <= 512 and not set(value) & set("\\\0:"))
    path = PurePosixPath(value)
    check(
        not path.is_absolute()
        and str(path) == value
        and not {"", ".", ".."} & set(value.split("/"))
    )
    return path


def groups(names, width):
    """Every member must independently choose the same full group before removals."""
    counts = Counter(value[:i] for value in names for i in range(1, len(value) + 1))
    batches = defaultdict(list)
    for value in names:
        # The provider starts at the entire basename and never tries the empty prefix.
        for i in range(len(value), 0, -1):
            prefix = value[:i]
            if counts[prefix] >= width:
                check(counts[prefix] == width)
                batches[prefix].append(value)
                break
        else:
            raise Unknown("No adequate prefix")
    # A prefix has exactly 'width' peers including the file itself. Requiring
    # that many independent choices of the same prefix yields disjoint groups.
    # Removing any completed group cannot change another group's first hit.
    check(all(len(group) == width for group in batches.values()))
    return sorted(batches.items())


def directories(entries, root, width, required, op):
    """Prove the guard for *any* first directory, without claiming a second iteration."""
    check(isinstance(entries, list) and len(entries) <= 2048)
    modes = {}
    children = defaultdict(list)
    for item in entries:
        path = canonical(item["path"])
        mode = item["mode"]
        check(path not in modes and mode in MODES and MODES[mode] == item["type"])
        modes[path] = mode
        children[path.parent].append(path)
    check(
        modes[root] == "040000"
        and all(len(p.parts) == 1 or modes[p.parent] == "040000" for p in modes)
    )
    classes = sorted(p for p in children[root] if modes[p] == "040000")
    check(0 < len(classes) <= 32)
    result = []
    for directory in classes:
        visible = sorted(
            p.name
            for p in children[directory]
            if modes[p] != "040000" and not p.name.startswith(".")
        )
        check(0 < len(visible) <= 128 and all(len(n) <= 128 for n in visible))
        grouped = groups(visible, width) if width else []
        count = len(grouped) if width else len(visible)
        result.append(
            dict(
                path=str(directory),
                mode=modes[directory],
                files=visible,
                file_modes={n: modes[directory / n] for n in visible},
                groups=[peers for _, peers in grouped],
                prefixes=[key for key, _ in grouped],
                count=count,
                comparison=count > required if op == ">" else count >= required,
            )
        )
    return result


def arguments(fn, args):
    keys = [p.arg for p in fn.args.args]
    check(isinstance(args, dict) and args.keys() == set(keys))
    root, dest, seed, raw, extra, width, move = (args[k] for k in keys)
    root, output = canonical(root), canonical(dest)
    check(root != output and root not in output.parents and output not in root.parents)
    check(type(seed) is int and type(extra) is bool and type(move) is bool)
    values = [raw] if type(raw) is int else raw
    check(
        type(values) in (list, tuple)
        and 1 <= len(values) <= 3
        and all(type(n) is int and 0 < n <= 1_000_000 for n in values)
    )
    check(not (len(values) == 3 and extra))
    check(width is None or type(width) is int and 2 <= width <= 8)
    return root, dict(
        input=str(root),
        counts=list(values),
        required=sum(values),
        oversample=extra,
        prefix=width,
        integer_form=type(raw) is int,
    )


def parameters(fn, count):
    check(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and not fn.type_params
        and not fn.returns
    )
    a = fn.args
    check(
        not (a.vararg or a.kwarg or a.posonlyargs or a.kwonlyargs)
        and all(not p.annotation for p in a.args)
        and all(
            isinstance(d, ast.Constant)
            or isinstance(d, ast.Tuple)
            and all(isinstance(v, ast.Constant) for v in d.elts)
            for d in a.defaults
        )
    )
    names = [a.arg for a in a.args]
    check(len(set(names)) == len(names) == count)
    return names


def matched(fn, keys, pattern, *, statements=None, imports=(), **bindings):
    """Check the exact statement order with consistent distinct identifier slots."""
    tags = keys.split()
    names = parameters(fn, len(tags))
    slots = shape(
        body(fn) if statements is None else statements,
        pattern,
        **dict(zip(tags, names, strict=True)),
        **bindings,
    )
    check(len(set(slots.values())) == len(slots))
    local = audit(fn.body, local=True)
    external = BUILTINS | {"Path", "random", "tqdm"} | {slots[k] for k in imports}
    check(not local.wildcard and not external & (set(names) | local.counts.keys() | local.blocked))
    return slots


def module(scope, path, utility=None):
    """Only explicit library imports, helpers and the optional progress import."""
    progress = None
    for node in scope.trees[path].body:
        if plain(node):
            continue
        if isinstance(node, ast.FunctionDef):
            check(not node.name.startswith("__"))
            parameters(node, len(node.args.args))
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module in {"pathlib", "os"}:
                check(ast.unparse(node) in {"from pathlib import Path", "from os import path"})
            else:
                check(
                    utility
                    and node.level <= 1
                    and node.module
                    and all(
                        scope.imports[path][a.asname or a.name][0].rpartition(".")[0] == utility
                        and isinstance(
                            scope.binding(scope.modules[utility], a.name), ast.FunctionDef
                        )
                        for a in node.names
                    )
                )
        elif isinstance(node, ast.Import):
            check(ast.unparse(node) in {"import random", "import shutil"})
        else:
            check(utility and progress is None)
            progress = shape(
                [node],
                """
try:
    from tqdm import tqdm
    FLAG = True
except ImportError:
    FLAG = False
""",
            )["FLAG"]
    symbols = scope.scopes[path]
    check(not symbols.wildcard and not BUILTINS & symbols.counts.keys())
    check(all(n == (2 if key == progress else 1) for key, n in symbols.counts.items()))
    check(scope.imports[path]["Path"][0] == "pathlib.Path")
    if utility:
        check(scope.imports[path]["random"][0] == "random")
    return progress


def guard_stub(stmt):
    """The failure body is unreachable once its exact condition is proved false."""
    check(
        isinstance(stmt, ast.If)
        and not stmt.orelse
        and isinstance(stmt.body[-1], ast.Raise)
        and isinstance(stmt.body[-1].exc, ast.Call)
        and dotted(stmt.body[-1].exc.func) == "ValueError"
    )
    return ast.If(test=stmt.test, body=[ast.Pass()], orelse=[])


def literal_text(node):
    return (
        isinstance(node, ast.Constant)
        and type(node.value) is str
        or isinstance(node, ast.JoinedStr)
        and all(isinstance(n, ast.Constant) and type(n.value) is str for n in node.values)
    )


def provider_loop(fn, helper, progress, path, trace):
    rules = body(fn)
    gates = """
if isinstance(COUNTS,int):
    COUNTS=[COUNTS]
if not len(COUNTS) in (1,2,3): pass
if len(COUNTS)==3 and EXTRA: pass
VALIDATE(ROOT)
"""
    nodes = [rules[0], guard_stub(rules[1]), guard_stub(rules[2]), rules[3]]
    offset = 4
    meter = {}
    if progress:
        arm = rules[4]
        check(isinstance(arm, ast.If) and name(arm.test) == progress and not arm.orelse)
        bar, call = assigned(only(arm.body))
        check(
            isinstance(call, ast.Call)
            and name(call.func) == "tqdm"
            and not call.args
            and len({k.arg for k in call.keywords}) == len(call.keywords)
            and all(k.arg in {"desc", "unit"} and literal_text(k.value) for k in call.keywords)
        )
        meter = dict(BAR=bar, FLAG=progress)
        trace["progress"] = site(path, arm)
        offset += 1
    nodes.extend(rules[offset : offset + 3])
    loop = """
CLASSES=ENUM(ROOT)
TOTALS=[]
for CHILD in CLASSES:
    TOTALS.append(TARGET(CHILD,DEST,COUNTS,SEED,BAR if FLAG else None,WIDTH,MOVE))
"""
    if not progress:
        loop = loop.replace("BAR if FLAG else None", "None")
    forms = matched(
        fn,
        "ROOT DEST SEED COUNTS EXTRA WIDTH MOVE",
        gates + loop,
        statements=nodes,
        imports=("VALIDATE", "ENUM", "TARGET") + (("FLAG",) if progress else ()),
        TARGET=helper,
        **meter,
    )
    invoke = nodes[-1].body[0].value.args[0]
    trace.update(
        count_form=site(path, nodes[0]),
        arity=site(path, rules[1]),
        oversampling_guard=site(path, rules[2]),
        validate=site(path, nodes[3]),
        listing=site(path, nodes[-3]),
        loop=site(path, nodes[-1]),
        call=site(path, invoke),
    )
    return forms


def validate(fn, listing, path, trace):
    start, exists, isdir, items, nonempty = body(fn)
    matched(
        fn,
        "ROOT",
        """
HERE=Path(ROOT)
if not HERE.exists(): pass
if not HERE.is_dir(): pass
CHILDREN=ENUM(ROOT)
if len(CHILDREN)==0: pass
""",
        statements=[start, guard_stub(exists), guard_stub(isdir), items, guard_stub(nonempty)],
        ENUM=listing,
        imports=("ENUM",),
    )
    trace.update(
        validation=site(path, fn),
        exists=site(path, exists.test),
        directory=site(path, isdir.test),
        nonempty=site(path, nonempty.test),
    )


def utilities(scope, path, dirs, files, trace):
    module(scope, path)
    directory_fn = scope.binding(path, dirs)
    file_fn = scope.binding(path, files)
    matched(directory_fn, "ROOT", "return [P for P in Path(ROOT).iterdir() if P.is_dir()]")
    matched(
        file_fn,
        "ROOT",
        """
return [P for P in Path(ROOT).iterdir() if P.is_file() and not P.name.startswith(".")]
""",
    )
    trace.update(list_dirs=site(path, directory_fn), list_files=site(path, file_fn))


def prefix(fn, path, trace):
    normalized = deepcopy(fn)
    for n in ast.walk(normalized):
        if isinstance(n, ast.Raise):
            check(isinstance(n.exc, ast.Call) and dotted(n.exc.func) == "ValueError")
            n.exc.args = []
    matched(
        normalized,
        "FILES WIDTH",
        """
GROUPS=[]
USED=set()
for ITEM in FILES:
    if ITEM.name in USED:
        continue
    PART=ITEM.name
    for N in range(len(PART)):
        PEERS=[X for X in FILES if X.name not in USED and X.name.startswith(PART)
               and ITEM.name != X.name]
        if len(PEERS)==WIDTH-1:
            GROUPS.append((ITEM,*PEERS))
            USED.update((ITEM.name,*[X.name for X in PEERS]))
            break
        elif len(PEERS)<WIDTH-1:
            PART=PART[:-1]
        else:
            raise ValueError()
    else:
        raise ValueError()
if len(USED)!=len(FILES):
    raise ValueError()
return GROUPS
""",
    )
    trace["grouping"] = site(path, fn)


def setup(fn, path, trace):
    slots = matched(
        fn,
        "DIRECTORY SEED WIDTH",
        """
random.seed(SEED)
FILES=ENUM(DIRECTORY)
if WIDTH is not None:
    FILES=GROUP(FILES,WIDTH)
FILES.sort()
random.shuffle(FILES)
return FILES
""",
        imports=("ENUM", "GROUP"),
    )
    nodes = body(fn)
    trace.update(
        setup=site(path, fn),
        files=site(path, nodes[1]),
        prefix_check=site(path, nodes[2]),
        sort=site(path, nodes[3]),
        shuffle=site(path, nodes[4]),
    )
    return slots


def edited(fn, path, trace):
    prepare, condition = body(fn)[:2]
    check(isinstance(condition, ast.If) and isinstance(condition.test, ast.UnaryOp))
    comparison = condition.test.operand
    check(isinstance(comparison, ast.Compare))
    op = only(comparison.ops)
    check(isinstance(op, (ast.Gt, ast.GtE)))
    operator = ">" if isinstance(op, ast.Gt) else ">="
    roles = matched(
        fn,
        "DIR DEST COUNTS SEED METER WIDTH MOVE",
        "DATA=PREPARE(DIR,SEED,WIDTH)\nif not len(DATA) " + operator + " sum(COUNTS): pass",
        statements=[prepare, guard_stub(condition)],
        imports=("PREPARE",),
    )
    trace.update(
        prepare=site(path, prepare),
        guard=site(path, comparison),
        operator=operator,
        operation=site(path, condition),
    )
    return roles["PREPARE"], comparison


def protected(scope, path, target):
    """Reject competing references, indirect writes and deferred functions."""
    references = 0
    for current, tree in scope.trees.items():
        for node in ast.walk(tree):
            check(not isinstance(node, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.Delete)))
            if isinstance(node, ast.alias):
                check(node.name.rsplit(".", 1)[-1] not in DYNAMIC | {target})
            if isinstance(node, (ast.Attribute, ast.Subscript)):
                check(isinstance(node.ctx, ast.Load))
            if isinstance(node, (ast.Name, ast.Attribute)):
                symbol = node.id if isinstance(node, ast.Name) else node.attr
                check(symbol not in DYNAMIC)
                if symbol == target:
                    check(current == path and isinstance(node, ast.Name))
                    references += 1
            if current == path:
                check(not isinstance(node, (ast.Yield, ast.YieldFrom)))
    check(references == 1 and not STANDARD & {key.split(".")[0] for key in scope.modules})


def isolated(tree, other, key, comparison):
    """Toggle only the other revision's operator on a private AST."""
    opposite = ast.parse(other)
    check(sum(1 for _ in ast.walk(opposite)) <= MAX_NODES)
    fn = only([n for n in opposite.body if isinstance(n, ast.FunctionDef) and n.name == key])
    guard = body(fn)[1].test.operand
    check(isinstance(guard, ast.Compare))
    op = only(guard.ops)
    check(isinstance(op, (ast.Gt, ast.GtE)) and type(op) is not type(comparison.ops[0]))
    guard.ops[0] = comparison.ops[0]
    check(ast.dump(tree) == ast.dump(opposite))


def classify(fn, grouping, path, facts, args, entries):
    """Only arguments and authenticated tree data vary between these callers."""
    try:
        root, trace = arguments(fn, args)
        if trace["prefix"] is not None:
            prefix(grouping, path, trace)
        trace["classes"] = directories(
            entries, root, trace["prefix"], trace["required"], facts["operator"]
        )
        return deepcopy(facts) | trace
    except DECLINE:
        return {}


def prepare(pair, target, provider, side):
    """Prepare one revision's provider in isolation. No caches cross pairs or revisions."""
    try:
        path, key = target.split("::")
        source, public = provider.split("::")
        check(side in {"base", "head"} and path == source and key != public)
        current, other = (pair.base, pair.head) if side == "base" else (pair.head, pair.base)
        a, b = current.files, other.files
        check(
            len(a) <= 24
            and a.keys() == b.keys()
            and all(sum(map(len, s.values())) <= 100_000 for s in (a, b))
            and all(a[p] == b[p] for p in a if p != path)
        )
        scope = syntax(current)
        protected(scope, path, key)
        fn = scope.binding(path, public)
        helper = scope.binding(path, key)
        trace = dict(provider=site(path, fn), helper=site(path, helper))
        setup_name, comparison = edited(helper, path, trace)
        prepare_fn = scope.binding(path, setup_name)
        collect = setup(prepare_fn, path, trace)
        prefix_fn = scope.binding(path, collect["GROUP"])
        library, _, items = scope.imports[path][collect["ENUM"]][0].rpartition(".")
        progress = module(scope, path, library)
        roles = provider_loop(fn, key, progress, path, trace)
        validate(scope.binding(path, roles["VALIDATE"]), roles["ENUM"], path, trace)
        supplier, _, dirs = scope.imports[path][roles["ENUM"]][0].rpartition(".")
        check(supplier == library)
        utilities(scope, scope.modules[library], dirs, items, trace)
        trace.update(
            directory_import=site(path, scope.binding(path, roles["ENUM"])),
            file_import=site(path, scope.binding(path, collect["ENUM"])),
        )

        isolated(scope.trees[path], b[path], key, comparison)
        return partial(classify, fn, prefix_fn, path, trace)
    except DECLINE:
        return lambda args, entries: {}


def prove(pair, target, provider, args, entries, side):
    """Independently rebuild a first-iteration witness, including all source checks."""
    return prepare(pair, target, provider, side)(args, entries)
