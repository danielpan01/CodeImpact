"""Bilateral negative evidence for two closed receiver families. Offline only."""

import ast

from scripts import receiver_validators
from scripts.argument_syntax import DECLINE, body, expect, guard, one, site

CONFIG = "tomlparse/argparse.py"
TOKENS = "localizationkit/tests/invalid_tokens.py"


def methods(cls, base):
    guard(not (cls.decorator_list or cls.keywords or cls.type_params))
    guard(ast.unparse(one(cls.bases)) == base)
    result = {}
    for fn in body(cls):
        guard(isinstance(fn, ast.FunctionDef) and not fn.decorator_list and not fn.type_params)
        guard(
            fn.name not in result
            and all(
                isinstance(v, ast.Constant) for v in [*fn.args.defaults, *fn.args.kw_defaults] if v
            )
        )
        guard(
            not any(
                isinstance(n, ast.Call)
                for node in [fn.args, fn.returns]
                if node
                for n in ast.walk(node)
            )
        )
        result[fn.name] = fn
    return result


def provider(tree):
    expect(
        body(tree)[:-1],
        """
        import argparse
        from typing import Any, Dict, List, MutableMapping, Optional, Tuple
        try:
            import tomllib
        except ImportError:
            import toml as tomllib
    """,
    )
    cls = tree.body[-1]
    guard(cls.name == "ArgumentParser")
    f = methods(cls, "argparse.ArgumentParser")
    guard(
        set(f)
        == {
            "__init__",
            "extract_args",
            "find_changed_args",
            "parse_args",
            "load_toml",
            "remove_nested_keys",
        }
    )
    init, *options = body(f["__init__"])
    expect([init], "super().__init__(*args,**kwargs)")
    guard(len(options) == 3)
    for stmt, key in zip(options, ["--config", "--root-table", "--table"], strict=True):
        call = stmt.value
        guard(isinstance(stmt, ast.Expr) and ast.unparse(call.func) == "self.add_argument")
        guard(one(call.args).value == key and one(call.keywords).arg == "help")
        guard(type(call.keywords[0].value.value) is str)
    extract = body(f["extract_args"])
    for name in ("parse_args", "extract_args"):
        guard(
            ast.unparse(f[name].args)
            == "self, args: Optional[List[str]]=None, namespace: Optional[object]=None"
        )
    expect(
        extract,
        """
        default_args=super().parse_args([])
        cmdl_args=super().parse_args(args,namespace)
        return default_args,cmdl_args
    """,
    )
    expect(
        body(f["find_changed_args"]),
        """
        default_dict=vars(default_args)
        sys_dict=vars(sys_args)
        changed_dict=[]
        for key,value in default_dict.items():
            sys_value=sys_dict[key]
            if sys_value!=value:
                changed_dict.append(key)
        return changed_dict
    """,
    )
    parse = body(f["parse_args"])
    expect(
        parse[:7],
        """
        default_args,sys_args=self.extract_args(args,namespace)
        table=sys_args.table
        root_table=sys_args.root_table
        config=sys_args.config
        for key in ['root_table','table','config']:
            delattr(default_args,key)
            delattr(sys_args,key)
        if not config: return sys_args
        toml_data=self.load_toml(config)
    """,
    )
    guard(ast.unparse(f["load_toml"].args) == "self, path: str")
    attempt = body(f["load_toml"])[0]
    guard(isinstance(attempt, ast.Try))
    action = one(attempt.body)
    if isinstance(action, ast.With):
        expect([action], "with open(path,'rb') as toml_fp: config=tomllib.load(toml_fp)")
    else:
        expect([action], "config=tomllib.load(path)")
    return dict(
        receiver=CONFIG + "::ArgumentParser",
        base="argparse.ArgumentParser",
        extraction=[site(CONFIG, n) for n in extract[:2]],
        guard=site(CONFIG, parse[5]),
        delegate=site(CONFIG, parse[6]),
        operation=site(CONFIG, action),
    )


def strings(node):
    guard(isinstance(node, ast.List) and len(node.elts) <= 12)
    guard(all(isinstance(v, ast.Constant) and type(v.value) is str for v in node.elts))
    return [v.value for v in node.elts]


def options(args):
    guard(len(args) % 2 == 0 and len(args) <= 6)
    pairs = dict(zip(args[::2], args[1::2], strict=True))
    guard(len(pairs) * 2 == len(args) and pairs.keys() <= {"--config", "--table", "--root-table"})
    guard(all(v and not v.startswith("-") for v in pairs.values()))
    return pairs.get("--config")


def inspect_test(fn, path):
    guard(ast.unparse(fn.args) == "self" and not fn.returns and fn.name.startswith("test_"))
    init, *rest = body(fn)
    guard(isinstance(init, ast.Assign) and one(init.targets).id == "parser")
    guard(
        ast.unparse(init.value)
        in {
            "argparse.ArgumentParser()",
            "argparse.ArgumentParser(description='Test ArgumentParser')",
        }
    )
    argv = local = None
    namespace = "default"
    calls = []
    config = None
    for stmt in rest:
        if isinstance(stmt, ast.Assign):
            lhs = ast.unparse(one(stmt.targets))
            if lhs == "sys.argv":
                data = strings(stmt.value)
                guard(data[0] == "test_argparse.py")
                argv = data[1:]
            elif lhs == "args" and isinstance(stmt.value, ast.List):
                local = strings(stmt.value)
            elif lhs == "namespace":
                guard(namespace == "class" and ast.unparse(stmt.value) == "Namespace()")
                namespace = "namespace"
            elif lhs == "(default_args, sys_args)":
                call = ast.unparse(stmt.value)
                if call == "parser.extract_args()":
                    config = options(argv)
                else:
                    guard(
                        call == "parser.extract_args(args)"
                        or (
                            namespace == "namespace"
                            and call == "parser.extract_args(args, namespace)"
                        )
                    )
                    config = options(local)
                calls.append(site(path, stmt))
            elif lhs == "changed_args":
                expect([stmt], "changed_args=parser.find_changed_args(default_args,sys_args)")
            elif lhs == "stderr":
                expect([stmt], "stderr=StringIO()")
            elif lhs == "config":
                expect([stmt], "config=parser.load_toml('./tests/config.toml')")
                return dict(
                    bypass=False,
                    config=stmt.value.args[0].value,
                    namespace="direct",
                    calls=[site(path, stmt)],
                )
            elif lhs == "args":
                call = stmt.value
                guard(ast.unparse(call.func) == "parser.parse_args" and not call.args)
                if call.keywords:
                    guard(namespace == "namespace")
                    expect(
                        [stmt],
                        "args=parser.parse_args(args=['--config','./tests/config.toml'],namespace=namespace)",
                    )
                    config = options(strings(call.keywords[0].value))
                else:
                    config = options(argv)
                if config:
                    return dict(
                        bypass=False, config=config, namespace=namespace, calls=[site(path, stmt)]
                    )
                # The early return leaves the registered --foo and --bar defaults.
                guard(argv == [])
            else:
                guard(False)
        elif isinstance(stmt, ast.ClassDef):
            expect([stmt], "class Namespace: pass")
            namespace = "class"
        elif isinstance(stmt, ast.Expr):
            call = stmt.value
            if ast.unparse(call.func) == "parser.add_argument":
                guard(
                    ast.unparse(call)
                    in {
                        "parser.add_argument('--foo', type=int, default=0)",
                        "parser.add_argument('--bar', type=str, default='')",
                    }
                )
            else:
                guard(ast.unparse(call.func) in {"self.assertEqual", "self.assertIs"})
                guard(not call.keywords and len(call.args) == 2)
                guard(
                    all(
                        isinstance(
                            x, (ast.Attribute, ast.Name, ast.List, ast.Dict, ast.Constant, ast.Load)
                        )
                        or isinstance(x, ast.Call)
                        and ast.unparse(x) == "vars(sys_args)"
                        for a in call.args
                        for x in ast.walk(a)
                    )
                )
        elif isinstance(stmt, ast.For):
            expect([stmt], "for key in ['config','table','root_table']: delattr(sys_args,key)")
        elif isinstance(stmt, ast.With):
            expect(
                [stmt],
                "with self.assertRaises(SystemExit),contextlib.redirect_stderr(stderr):"
                " parser.parse_args()",
            )
            config = options(argv)
            guard(config)
            return dict(
                bypass=False, config=config, namespace=namespace, calls=[site(path, stmt.body[0])]
            )
        else:
            guard(False)
    guard(len(calls) == 1)
    return dict(bypass=True, config=config, namespace=namespace, calls=calls)


def config(trees, data):
    path = "tests/test_argparse.py"
    guard(set(trees) == {CONFIG, path, "tests/__init__.py", "tomlparse/__init__.py"})
    guard(not body(trees["tests/__init__.py"]) and not body(trees["tomlparse/__init__.py"]))
    guard(data.get("tests/config.toml"))
    shared = provider(trees[CONFIG])
    t = trees[path]
    expect(
        body(t)[:-2],
        """
        import contextlib
        import sys
        import unittest
        from io import StringIO
        from tomlparse import argparse
    """,
    )
    expect([t.body[-1]], "if __name__=='__main__': unittest.main()")
    cls = t.body[-2]
    guard(cls.name.startswith("Test"))
    return {
        path + "::" + cls.name + "." + fn.name: shared | inspect_test(fn, path)
        for fn in methods(cls, "unittest.TestCase").values()
    }


def inspect(snapshot, data):
    try:
        guard(len(snapshot.files) <= 40 and sum(map(len, snapshot.files.values())) <= 120000)
        guard(not {"pytest.ini", ".pytest.ini"} & data.keys())
        for name, text in data.items():
            if name.endswith((".cfg", ".ini", ".toml")):
                guard(
                    not any(
                        k in text.lower()
                        for k in ("tool.pytest", "[pytest", ":pytest", "addopts", "pytest_plugins")
                    )
                )
        trees = {p: ast.parse(text) for p, text in sorted(snapshot.files.items())}
        guard(sum(1 for t in trees.values() for _ in ast.walk(t)) <= 30000)
        if CONFIG in trees:
            return config(trees, data)
        if TOKENS in trees:
            return receiver_validators.inspect(trees, data)
    except DECLINE:
        pass
    return {}


def body_edits(pair, edits, capture):
    """Prove the edit leaves imports, registration and eager expressions unchanged."""
    if capture["review_data"]["base"] != capture["review_data"]["head"]:
        return False
    for path, (owner, name) in edits.items():
        masked = []
        for snapshot in (pair.base, pair.head):
            try:
                source = snapshot.files[path]
                guard(len(source) <= 120000)
                tree = ast.parse(source)
                scope = (
                    tree
                    if owner is None
                    else one(
                        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner
                    )
                )
                fn = one(n for n in scope.body if isinstance(n, ast.FunctionDef) and n.name == name)
                # Work only on private trees. Keep decorators, defaults and annotations.
                fn.body = []
                masked.append(ast.dump(tree))
            except DECLINE:
                return False
        if masked[0] != masked[1]:
            return False
    return True
