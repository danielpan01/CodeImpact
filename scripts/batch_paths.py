"""Synchronous batch input proof. Paths are keys in a captured tree only."""

import ast
import base64
import hashlib
from dataclasses import asdict, dataclass
from pathlib import PurePosixPath

from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body, has_yield
from codeimpact.partial_bindings import audit, dotted
from codeimpact.real_evaluate import blob_hash, require, validate_revision
from scripts.evaluate_fixed_budget import SampleRevision
from scripts.package_registry_source import Unknown, assigned, call, name, only, site
from scripts.package_registry_source import require as check

MAX_FILES = 16
MAX_BYTES = 32768
MAX_TOTAL = 131072
MAX_NODES = 6000


@dataclass(frozen=True)
class Line:
    path: str
    blob: str
    sha256: str
    size: int
    commit: str
    tree: str
    blocked_outputs: tuple[str, ...] = ()
    line: int = 1


def inventory(data, entries, commit, tree):
    """An empty file is authenticated, but cannot witness an iteration."""
    require(len(data) <= MAX_FILES, "Too many supplemental inputs")
    indexed = {e["path"]: e for e in entries}
    result = []
    remaining = MAX_TOTAL
    for path, text in sorted(data.items()):
        entry = indexed.get(path)
        raw = text.encode()
        remaining -= len(raw)
        require(
            entry
            and entry["type"] == "blob"
            and entry["mode"] in {"100644", "100755"}
            and len(raw) == entry["size"] <= MAX_BYTES
            and remaining >= 0
            and blob_hash(raw) == entry["sha"],
            "Unverified supplemental data",
        )
        if raw and raw.isascii() and b"\0" not in raw:
            blocked = tuple(
                sorted(
                    k
                    for k, e in indexed.items()
                    if k.startswith(path + ".") and e["mode"] not in {"100644", "100755"}
                )
            )
            if len(blocked) <= 64:
                result.append(
                    Line(
                        path,
                        entry["sha"],
                        hashlib.sha256(raw).hexdigest(),
                        len(raw),
                        commit,
                        tree,
                        blocked,
                    )
                )
    return tuple(result)


def authenticate(pair, capture):
    """Recheck raw commit, recursive Git tree, Python inputs and each data blob."""
    verified = {}
    for side in ("base", "head"):
        revision = capture["revisions"][side]
        raw = base64.b64decode(revision["raw_commit_base64"], validate=True)
        receipt = SampleRevision.model_validate(revision["receipt"])
        validate_revision(
            getattr(pair, side), receipt, blob_hash(raw, "commit"), capture["license"]
        )
        headers = raw.split(b"\n\n", 1)[0].splitlines()
        require(headers[0] == b"tree " + receipt.tree.sha.encode(), "Wrong input tree")
        if side == "head":
            parents = [v[7:].decode() for v in headers if v.startswith(b"parent ")]
            require(
                parents and parents[0] == capture["revisions"]["base"]["receipt"]["commit"]["sha"],
                "Parent mismatch",
            )
        verified[side] = inventory(
            capture["review_data"][side],
            revision["receipt"]["tree"]["tree"],
            receipt.commit.sha,
            receipt.tree.sha,
        )
    return verified


def choose(files, root, recursive, suffix):
    """Stable proof witness, independent of the order of os.listdir/os.walk."""
    for item in sorted(files, key=lambda f: f.path):
        p = PurePosixPath(item.path)
        if p.name.endswith(suffix) or item.path + suffix in item.blocked_outputs:
            continue
        if recursive is None:
            if item.path == root:
                return item
        elif p.parent == PurePosixPath(root) or (recursive and PurePosixPath(root) in p.parents):
            return item
    return None


def shape(nodes, pattern, **bindings):
    """Compare a small fixed AST pattern, allowing consistent renaming of local names.

    Only the constant patterns below are parsed here. A capitalized slot is a
    plain identifier. The remaining syntax, including branch order, is exact.
    """
    expected = ast.parse(pattern)
    actual = ast.Module(body=nodes, type_ignores=[])
    fields = {k: bindings.pop(k) for k in ("METHOD", "FIELD", "OPERATION") if k in bindings}
    for a, b in zip(ast.walk(expected), ast.walk(actual), strict=True):
        check(type(a) is type(b))
        if isinstance(a, ast.Name) and a.id.isupper():
            a.id = bindings.setdefault(a.id, b.id)
        if isinstance(a, ast.Attribute) and a.attr in fields:
            a.attr = fields[a.attr]
    check(ast.dump(expected) == ast.dump(actual))
    return bindings


def header(node):
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
        return
    check(isinstance(node, ast.FunctionDef))
    check(not node.type_params and not node.returns)
    check(all(isinstance(n, ast.Constant) for n in [*node.args.defaults, *node.args.kw_defaults]))
    check(all(not n.annotation for n in ast.walk(node.args) if isinstance(n, ast.arg)))
    check(
        all(
            dotted(n) in {"classmethod", "pytest.fixture", "staticmethod"}
            for n in node.decorator_list
        )
    )


def tree(text):
    t = ast.parse(text)
    check(sum(1 for _ in ast.walk(t)) <= MAX_NODES)
    scope = audit(t.body)
    check(not scope.wildcard and not ({"open", "classmethod"} & scope.counts.keys()))
    check(not {"os", "open", "classmethod"} & scope.blocked)
    # Only allow literal module data and the common test root bootstrap.
    bootstrap = None
    for node in t.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(node, ast.ClassDef):
            check(
                not node.keywords
                and not node.decorator_list
                and not node.type_params
                and all(isinstance(b, ast.Name) for b in node.bases)
            )
            for member in node.body:
                header(member)
            continue
        if isinstance(node, ast.FunctionDef):
            header(node)
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue
        if isinstance(node, ast.Assign):
            label, expr = assigned(node)
            if isinstance(expr, ast.Constant):
                continue
            check(bootstrap is None and scope.counts[label] == 1)
            shape([node], "HERE=os.path.dirname(os.path.abspath(__file__))", HERE=label)
            bootstrap = label
        else:
            check(bootstrap and scope.counts["sys"] == 1)
            shape([node], "sys.path.insert(0,HERE+'/../')", HERE=bootstrap)
    return t


def lookup(owner, key):
    scope = audit(owner.body)
    check(scope.counts[key] == 1 and key not in scope.blocked)
    return only(
        [
            s
            for s in owner.body
            if getattr(s, "name", None) == key
            or (isinstance(s, ast.Assign) and assigned(s)[0] == key)
        ]
    )


def function(owner, key, arity, *, generator=False):
    fn = lookup(owner, key)
    check(
        isinstance(fn, ast.FunctionDef)
        and ordinary_args(fn, arity)
        and not fn.decorator_list
        and has_yield(fn) == generator
    )
    return fn


def literal(owner, key):
    _, expr = assigned(lookup(owner, key))
    check(isinstance(expr, ast.Constant) and isinstance(expr.value, str) and expr.value)
    return expr.value


def standard_os(module):
    check(
        audit(module.body).counts["os"] == 1
        and any(
            isinstance(n, ast.Import) and any(a.name == "os" and a.asname is None for a in n.names)
            for n in module.body
        )
    )


def source_path(client, expr):
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Mod):
        check(isinstance(expr.left, ast.Constant) and isinstance(expr.left.value, str))
        parts = expr.left.value.split("/")
        check(parts[0] == "%s" and len(parts) > 1 and "%" not in "/".join(parts[1:]))
        key = name(expr.right)
        root = literal(client, key)
        value = "/".join([root, *parts[1:]])
    elif isinstance(expr, ast.Name):
        key = name(expr)
        root = value = literal(client, key)
    else:
        raise Unknown()
    check(
        not PurePosixPath(value).is_absolute()
        and str(PurePosixPath(value)) == value
        and not set(value.split("/")) & {".", "..", ""}
        and not set("\\\0:") & set(value)
    )
    return key, root, value


def setup(client, cls, root, extension, provider):
    """The only supported class cleanup deletes outputs and a disjoint tree."""
    hooks = {
        s.name
        for s in [*client.body, *cls.body]
        if isinstance(s, ast.FunctionDef)
        and s.name
        in {
            "setup_module",
            "setup",
            "setup_method",
            "setup_class",
            "setUp",
            "setUpClass",
            "setup_function",
        }
    }
    if not hooks:
        return []
    check(hooks == {"setup_class"})
    standard_os(client)
    hook = lookup(cls, "setup_class")
    check(ordinary_args(hook, 1) and dotted(only(hook.decorator_list)) == "classmethod")
    helper = name(call(only(body(hook)).value, 0))
    cleanup = function(client, helper, 0)
    names = shape(
        body(cleanup),
        """
if os.path.isdir(ROOT):
    for (DIR, DIRS, FILES) in os.walk(ROOT):
        for FILE in FILES:
            if FILE.endswith(EXT):
                os.remove(os.path.join(DIR,FILE))
if os.path.isdir(OTHER):
    shutil.rmtree(OTHER)
""",
        ROOT=root,
    )
    check(len(set(names.values())) == len(names) and "os" not in names.values())
    check(
        audit(client.body).counts["shutil"] == 1
        and any(
            isinstance(n, ast.Import) and any(a.name == "shutil" and not a.asname for a in n.names)
            for n in client.body
        )
    )
    check(
        audit(client.body).counts[names["EXT"]] == 1
        and any(
            isinstance(n, ast.ImportFrom)
            and not n.level
            and n.module == provider
            and any(a.name == extension and (a.asname or a.name) == names["EXT"] for a in n.names)
            for n in client.body
        )
    )
    a, b = (
        PurePosixPath(source_path(client, ast.Name(id=key))[2]) for key in (root, names["OTHER"])
    )
    check(a != b and a not in b.parents and b not in a.parents)
    return [hook, cleanup]


def directory(module, cls, path, method, recursive, binding):
    """Verify the selected branch, the extension check and the caller's join."""
    standard_os(module)
    fn = lookup(cls, method)
    check(isinstance(fn, ast.FunctionDef) and not fn.decorator_list and not has_yield(fn))
    args = fn.args
    check(
        len(args.args) == 3
        and not (args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs)
        and (
            not args.defaults
            or (len(args.defaults) == 1 and isinstance(args.defaults[0], ast.Constant))
        )
    )
    obj, root, flag = [a.arg for a in args.args]
    stmts = body(fn)
    if len(stmts) == 2:
        logging(stmts[0], obj, root, binding)
    loop = stmts[-1]
    check(len(stmts) in (1, 2) and isinstance(loop, ast.For))
    guard = only(loop.body)
    check(isinstance(guard, ast.If))
    invoke = only(guard.body).value
    dest = call(invoke, 1)
    check(isinstance(dest, ast.Attribute) and name(dest.value) == obj)
    processor = dest.attr
    check(isinstance(only(guard.body), ast.Expr))
    # The method name is verified above and followed on this same receiver.
    names = shape(
        [loop],
        """
for (ROOT,FILE) in ENUM(ROOT,FLAG):
    if not FILE.endswith(EXT):
        SELF.METHOD(os.path.join(ROOT,FILE))
""",
        METHOD=processor,
        ROOT=root,
        FLAG=flag,
        SELF=obj,
    )
    check(len(set(names.values())) == len(names) and "os" not in names.values())
    gen = function(module, names["ENUM"], 2, generator=True)
    slots = shape(
        body(gen),
        """
if FLAG:
    for (ROOT,UNUSED,FILES) in os.walk(ROOT):
        for FILE in FILES:
            if not FILE.endswith(EXT):
                yield (ROOT,FILE)
else:
    for FILE in os.listdir(ROOT):
        if os.path.isfile(os.path.join(ROOT,FILE)) and not FILE.endswith(EXT):
            yield (ROOT,FILE)
""",
        ROOT=gen.args.args[0].arg,
        FLAG=gen.args.args[1].arg,
        EXT=names["EXT"],
    )
    check(len(set(slots.values())) == len(slots) and "os" not in slots.values())
    branch = body(gen)[0]
    selected = only(branch.body if recursive else branch.orelse)
    return (
        processor,
        names["EXT"],
        invoke,
        dict(
            generator=site(path, gen),
            branch=site(path, selected),
            consumer=site(path, loop),
            guard=site(path, guard.test),
            join=site(path, invoke.args[0]),
        ),
    )


def logging(stmt, obj, root, binding):
    check(isinstance(stmt, ast.Expr))
    logger = call(stmt.value, 2)
    check(
        isinstance(logger, ast.Attribute)
        and logger.attr == "info"
        and isinstance(logger.value, ast.Attribute)
        and name(logger.value.value) == obj
        and logger.value.attr == binding["logger_attribute"]
        and isinstance(stmt.value.args[0], ast.Constant)
        and name(stmt.value.args[1]) == root
    )


def processor(module, cls, path, method, binding, operation):
    fn = function(cls, method, 2)
    obj, root = [a.arg for a in fn.args.args]
    statements = body(fn)
    guarded = isinstance(statements[0], ast.If)
    if guarded:
        guard = statements[0]
        check(
            not guard.orelse
            and isinstance(guard.test, ast.Attribute)
            and isinstance(guard.test.value, ast.Attribute)
            and name(guard.test.value.value) == obj
            and guard.test.value.attr == binding["config_attribute"]
            and guard.test.attr == "verbose"
        )
        logging(only(guard.body), obj, root, binding)
        statements = statements[1:]
    output, stream = statements[:2]
    check(isinstance(stream, ast.With))
    consume = only(stream.body)
    check(isinstance(consume, ast.For))
    names = shape(
        [output, stream],
        """
OUT = '%s%s' % (ROOT,EXT)
with open(OUT,'w') as HANDLE:
    for LINE in READ(ROOT):
        HANDLE.write('%s\\n' % SELF.FIELD.OPERATION(LINE))
""",
        FIELD=binding["attribute"],
        OPERATION=operation,
        ROOT=root,
        SELF=obj,
    )
    check(len(set(names.values())) == len(names) and "open" not in names.values())
    bound = audit(fn.body, local=True)
    check(not {"open", names["EXT"], names["READ"]} & bound.counts.keys())
    gen = function(module, names["READ"], 1, generator=True)
    slots = shape(
        body(gen),
        """
with open(ROOT,'r') as HANDLE:
    for LINE in HANDLE:
        yield LINE
""",
        ROOT=gen.args.args[0].arg,
    )
    check(len(set(slots.values())) == len(slots) and "open" not in slots.values())
    emission = body(gen)[0].body[0].body[0]
    invoke = only(consume.body).value.args[0].right
    return (
        names["EXT"],
        invoke,
        dict(
            verbose_guard=guarded,
            reader=site(path, gen),
            output=site(path, output),
            consume=site(path, consume),
            **{"yield": site(path, emission)},
        ),
    )


def trace(files, sid, binding, target, values):
    """Only an unconditional first test statement can start the proof."""
    try:
        caller, test = sid.split("::")
        owner, method = test.split(".")
        path, klass = binding["batch"].split("::")
        client, module = tree(files[caller]), tree(files[path])
        for filename in sorted(files):
            if filename.endswith("/__init__.py") and any(
                p.startswith(filename.removesuffix("__init__.py"))
                for p in (caller, path, target.partition("::")[0])
            ):
                tree(files[filename])
        cls = lookup(module, klass)
        suite = lookup(client, owner)
        fn = function(suite, method, 2)
        check(fn.args.args[1].arg == binding["parameter"])
        stmt = body(fn)[0]
        check(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call))
        first = stmt.value
        check(
            isinstance(first.func, ast.Attribute)
            and name(first.func.value) == binding["parameter"]
            and not first.keywords
            and len(first.args) in (1, 2)
        )
        key, root, value = source_path(client, first.args[0])
        scope = audit(fn.body, local=True)
        check(
            key not in scope.counts
            and key not in scope.blocked
            and key not in {a.arg for a in fn.args.args}
        )
        current = first.func.attr
        calls = [
            dict(caller=sid, target=binding["batch"] + "." + current, site=site(caller, first))
        ]
        branch = None
        recursive = None
        if len(first.args) == 2:
            flag = first.args[1]
            check(isinstance(flag, ast.Constant) and type(flag.value) is bool)
            recursive = flag.value
            current, extension, invoke, branch = directory(
                module, cls, path, current, recursive, binding
            )
            calls.append(
                dict(
                    caller=calls[-1]["target"],
                    target=binding["batch"] + "." + current,
                    site=site(path, invoke),
                )
            )
        receiver, op = target.rsplit(".", 1)
        check(receiver == binding["receiver"])
        ext, invoke, details = processor(module, cls, path, current, binding, op)
        check(not branch or ext == extension)
        suffix = literal(module, ext)
        check(suffix.startswith(".") and not set("/\\\0") & set(suffix))
        witness = choose(values, value, recursive, suffix)
        check(witness)
        hooks = setup(client, suite, key, ext, path[:-3].replace("/", "."))
        calls.append(dict(caller=calls[-1]["target"], target=target, site=site(path, invoke)))
        return dict(
            mode="direct" if recursive is None else "directory",
            recursive=recursive,
            root=root,
            argument=site(caller, first.args[0]),
            assignment=site(caller, lookup(client, key)),
            suffix=suffix,
            extension=site(path, lookup(module, ext)),
            setup=[site(caller, n) for n in hooks],
            enumeration=branch,
            file=asdict(witness),
            calls=calls,
            **details,
        )
    except (
        Unknown,
        AttributeError,
        ValueError,
        TypeError,
        IndexError,
        KeyError,
        SyntaxError,
        RecursionError,
    ):
        return {}
