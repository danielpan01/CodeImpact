"""Closed import surface for the direct TestCase setup prefix only."""

import ast

from codeimpact.analyzer import import_targets, module_name
from scripts.argument_syntax import body, match, one
from scripts.scope_companion import check

EXTERNAL = {
    "ssl": set(),
    "json": set(),
    "unittest": {"TestCase"},
    "os": set(),
    "mock": {"Mock", "patch"},
    "logging": {"getLogger"},
    "contextlib": {"closing"},
    "base64": {"b64encode"},
    "math": {"ceil", "floor"},
    "urllib.request": {"urlopen", "Request"},
}
PY3 = """
try:
    from urllib2 import urlopen, Request
except ImportError:
    from urllib.request import urlopen, Request
"""


def valid_parameters(fn):
    parameters = [x.arg for x in ast.walk(fn.args) if isinstance(x, ast.arg)]
    return len(set(parameters)) == len(parameters)


def passive_class(n, bases):
    check(
        not (n.decorator_list or n.keywords or n.type_params)
        and (not n.bases or isinstance(one(n.bases), ast.Name) and n.bases[0].id in bases),
        "Unverified imported class",
    )
    for member in body(n):
        if isinstance(member, ast.Pass):
            continue
        if isinstance(member, ast.Assign):
            check(
                isinstance(one(member.targets), ast.Name)
                and member.targets[0].id != "property"
                and not member.targets[0].id.startswith("__")
                and isinstance(member.value, ast.Constant),
                "Active imported class field",
            )
            continue
        check(
            isinstance(member, ast.FunctionDef)
            and valid_parameters(member)
            and member.name not in {"property", "__init_subclass__", "__classcell__"}
            and not (member.type_params or member.returns or member.args.kwonlyargs)
            and all(not x.annotation for x in ast.walk(member.args) if isinstance(x, ast.arg))
            and all(isinstance(x, ast.Constant) for x in member.args.defaults)
            and (
                not member.decorator_list or ast.unparse(one(member.decorator_list)) == "property"
            ),
            "Eager imported method",
        )


def surface(rev, owner, parents):
    external = {s.partition(".")[0] for s in EXTERNAL} | {"urllib2"}
    check(
        not any(p.partition(".")[0] in external for p in rev.modules), "Shadowed external library"
    )
    checked = {}
    visiting = set()

    def visit(p):
        if p in checked:
            return checked[p]
        check(p not in visiting and len(visiting) < 8, "Import cycle or depth")
        visiting.add(p)
        module = module_name(p)
        if "." in module:
            visit(rev.modules[module.rpartition(".")[0]])
        defined = {}
        names = rev.names(p)
        check(
            not names.wildcard
            and not set(names.counts)
            & {
                "property",
                "__name__",
                "__file__",
                "__class__",
                "object",
                "Exception",
                "__getattr__",
            },
            "Competing module bindings",
        )
        for n in body(rev.tree(p)):
            if isinstance(n, ast.Import):
                for a in n.names:
                    check(
                        a.name in EXTERNAL and "." not in a.name and not a.asname,
                        "Unknown dependency",
                    )
                    defined[a.name] = "module"
            elif isinstance(n, ast.ImportFrom):
                bindings, imports = import_targets(n, p, rev.modules)
                base = imports[0]
                check(
                    base
                    and len(bindings) == len(n.names)
                    and (not n.level or n.level == 1 and base not in EXTERNAL),
                    "Ambiguous import",
                )
                if base in EXTERNAL:
                    exports = {key: base + "." + key for key in EXTERNAL[base]}
                else:
                    exports = visit(rev.modules[base])
                for a in n.names:
                    defined[a.asname or a.name] = exports[a.name]
            elif p in parents:
                # Header and all test methods checked separately by driver().
                if isinstance(n, ast.ClassDef):
                    check(
                        ast.unparse(one(n.bases))
                        in {
                            "unittest.TestCase",
                            *(k for k, v in defined.items() if v == "test base"),
                        }
                        and (
                            ast.unparse(n.bases[0]) != "unittest.TestCase"
                            or defined.get("unittest") == "module"
                        ),
                        "Late or unbound TestCase class",
                    )
                    defined[n.name] = "test base"
            elif isinstance(n, ast.ClassDef):
                passive_class(
                    n,
                    {"object", "Exception", *(k for k, v in defined.items() if v == "plain class")},
                )
                defined[n.name] = "plain class"
            elif isinstance(n, ast.Assign):
                key = one(n.targets).id
                check(
                    (not key.startswith("__") or key == "__version__")
                    and (
                        isinstance(n.value, ast.Constant)
                        or (
                            ast.unparse(n.value) == "getLogger(__name__)"
                            and defined.get("getLogger") == "logging.getLogger"
                        )
                    ),
                    "Unverified module initializer",
                )
                defined[key] = "constant"
            else:
                check(
                    len(body(rev.tree(p))) == 1 and match([n], PY3), "Active or conditional import"
                )
                defined.update(urlopen="urllib.request.urlopen", Request="urllib.request.Request")
        visiting.remove(p)
        checked[p] = defined
        return defined

    visit(owner.partition("::")[0])
    return sorted(checked)
