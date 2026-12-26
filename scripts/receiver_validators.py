"""Selection and direct class bypasses in a finite pytest-backed validator registry."""

import ast
import tomllib

from scripts.argument_syntax import body, expect, guard, one, site

INIT = "localizationkit/__init__.py"
REG = "localizationkit/tests/__init__.py"
BASE = "localizationkit/tests/test_case.py"
CONF = "localizationkit/configuration.py"
FIXTURE = "tests/conftest.py"
PREFIX = "localizationkit/tests/"
TARGET = "InvalidTokens"


def safe_function(fn):
    guard(isinstance(fn, ast.FunctionDef) and not fn.type_params)
    guard(not fn.name.startswith(("setup", "teardown", "pytest_")))
    guard(not fn.name.startswith("__") or fn.name in ("__init__", "__str__"))
    for root in (fn.args, fn.returns):
        guard(root is None or not any(isinstance(n, ast.Call) for n in ast.walk(root)))
    guard(all(isinstance(x, ast.Constant) for x in [*fn.args.defaults, *fn.args.kw_defaults] if x))


def class_methods(cls):
    guard(
        isinstance(cls, ast.ClassDef)
        and not (cls.keywords or cls.type_params or cls.decorator_list)
    )
    result = {}
    for n in body(cls):
        if isinstance(n, ast.AnnAssign):
            guard(
                isinstance(n.target, ast.Name)
                and not any(isinstance(x, ast.Call) for x in ast.walk(n.annotation))
            )
            if n.value is not None:
                guard(cls.name == "LocalizedString")
                guard(
                    (n.target.id == "_TOKEN_REGEX" and isinstance(n.value, ast.Constant))
                    or (
                        n.target.id == "_TOKEN_PATTERN"
                        and ast.unparse(n.value) == "re.compile(_TOKEN_REGEX, flags=re.DOTALL)"
                    )
                )
            continue
        safe_function(n)
        guard(n.name not in result)
        result[n.name] = n
        marks = [ast.unparse(x) for x in n.decorator_list]
        guard(
            marks
            in (
                [],
                ["staticmethod"],
                ["classmethod"],
                ["abc.abstractmethod"],
                ["classmethod", "abc.abstractmethod"],
            )
        )
    return result


def library(trees):
    aux = {
        "localizationkit/localization_types.py": {"LocalizedString", "LocalizedCollection"},
        "localizationkit/utility_types.py": {"TestResult"},
        "localizationkit/exceptions.py": {"LocalizationKitException", "DuplicateTestException"},
        CONF: {"Configuration"},
        BASE: {"LocalizationTestCase"},
    }
    classes = {}
    for p, tree in trees.items():
        if p.startswith("tests/") or p in (INIT, REG):
            continue
        provider = p.startswith(PREFIX) and p != BASE
        guard(p in aux or provider)
        definitions = []
        for stmt in body(tree):
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                names = [n.name for n in stmt.names]
                guard(all(a.asname is None and a.name != "*" for a in stmt.names))
                if isinstance(stmt, ast.Import):
                    guard(set(names) <= {"abc", "re", "toml", "difflib"})
                else:
                    guard(
                        not stmt.level
                        and stmt.module
                        in {
                            "typing",
                            "localizationkit.tests.test_case",
                            "localizationkit.localization_types",
                            "localizationkit.exceptions",
                            "localizationkit.configuration",
                            "localizationkit.utility_types",
                        }
                    )
                continue
            definitions.append(stmt.name)
            methods = class_methods(stmt)
            guard(stmt.name not in classes)
            classes[stmt.name] = (p, methods)
            base = {
                "LocalizationTestCase": "abc.ABC",
                "LocalizationKitException": "Exception",
                "DuplicateTestException": "LocalizationKitException",
            }.get(stmt.name)
            if provider:
                base = "LocalizationTestCase"
            guard([ast.unparse(b) for b in stmt.bases] == ([base] if base else []))
        if provider:
            guard(len(definitions) == 1 and tree.body[-1].name == definitions[0])
            imports = [n for n in body(tree) if isinstance(n, ast.ImportFrom)]
            expect(
                [imports[-1]], "from localizationkit.tests.test_case import LocalizationTestCase"
            )
            guard(
                all(
                    n.module == "typing" and all(a.name == "Any" for a in n.names)
                    for n in imports[:-1]
                )
            )
        else:
            guard(set(definitions) == aux[p])
        for n in ast.walk(tree):
            if isinstance(n, (ast.Delete, ast.Global, ast.Nonlocal, ast.Lambda)):
                guard(False)
            if isinstance(n, ast.Name):
                guard(
                    n.id
                    not in {
                        "getattr",
                        "setattr",
                        "__import__",
                        "vars",
                        "globals",
                        "locals",
                        "run_tests",
                        "localizationkit",
                        TARGET,
                    }
                )
            if isinstance(n, ast.Attribute):
                guard(n.attr not in {"execute", "invalid_tokens", "run_tests", TARGET, "__dict__"})
                if not isinstance(n.ctx, ast.Load):
                    guard(
                        ast.unparse(n.value) == "self"
                        and n.attr
                        in {
                            "configuration",
                            "collection",
                            "test_settings",
                            "key",
                            "value",
                            "language_code",
                            "comment",
                            "localized_strings",
                            "raw_config",
                            "name",
                            "_success",
                            "violations",
                        }
                    )
            if isinstance(n, ast.Call):
                callee = ast.unparse(n.func)
                guard(
                    callee in ALLOWED
                    or callee == "difflib.SequenceMatcher(None, string.value, string.comment).ratio"
                    or callee == "token.split('$')[0].replace"
                )
            if isinstance(n, ast.FunctionDef):
                guard(
                    not any(
                        isinstance(
                            x, (ast.Import, ast.ImportFrom, ast.ClassDef, ast.AsyncFunctionDef)
                        )
                        or isinstance(x, ast.FunctionDef)
                        and x is not n
                        for x in ast.walk(n)
                    )
                )
    return classes


# No dynamic lookup in the leaf validators or supporting classes. The only
# reflective site admitted is the closed discovery routine below.
ALLOWED = set(
    """
Configuration LocalizationKitException LocalizedString._TOKEN_PATTERN.findall
LocalizedString._TOKEN_PATTERN.finditer NotImplementedError TestResult
TestResult.failure TestResult.success cast configuration.get_test_preferences
default_token_map.get difflib.SequenceMatcher int invalid_token_pattern.findall
keys.add languages.add len list match.end match.group match.start open
pattern.findall positional_tokens.add range re.compile self.__class__.default_settings
self.__class__.name self.collection.languages self.collection.strings_for_language
self.configuration.default_language self.get_setting self.raw_config.get self.run_test
self.test_settings.get set sorted str string.comment.split string.comment_tokens
string.tokens string.tokens_with_positions token.split toml.load violations.append
""".split()
)


def registry(trees, classes, data):
    root = body(trees[INIT])
    expect(
        root[:-2],
        """
        import inspect
        from typing import Type
        from localizationkit.configuration import Configuration
        from localizationkit.exceptions import LocalizationKitException
        from localizationkit.localization_types import LocalizedCollection, LocalizedString
        from localizationkit.utility_types import TestResult
        from localizationkit.tests.test_case import LocalizationTestCase
        from localizationkit import tests
    """,
    )
    discover, run = root[-2:]
    for fn in (discover, run):
        safe_function(fn)
        guard(not fn.decorator_list)
    guard(
        discover.name == "_find_tests"
        and not ast.unparse(discover.args)
        and run.name == "run_tests"
    )
    expect(
        body(discover),
        """
        test_module_names=[module_name for module_name in dir(tests)
                           if not module_name.startswith("__")]
        test_modules=[getattr(tests,name) for name in test_module_names]
        names_seen:set[str]=set()
        test_classes:list[Type[LocalizationTestCase]]=[]
        for module in test_modules:
            for reference_name in dir(module):
                reference=getattr(module,reference_name)
                if not inspect.isclass(reference):continue
                if not issubclass(reference,LocalizationTestCase):continue
                if reference==LocalizationTestCase:continue
                if reference.__name__ in names_seen:
                    raise LocalizationKitException(
                        "At least 2 classes exist with the same name: "+reference.__name__)
                test_classes.append(reference)
        return test_classes
    """,
    )
    expect(
        body(run),
        """
        test_classes=_find_tests()
        blacklist=set(configuration.blacklist())
        opt_ins=set(configuration.opt_in())
        results=[]
        for test_class in test_classes:
            if test_class.name() in blacklist:continue
            if test_class.is_opt_in() and test_class.name() not in opt_ins:continue
            test_instance=test_class(configuration,collection)
            results.append(test_instance.execute())
        return results
    """,
    )
    imports = {}
    for n in body(trees[REG]):
        guard(isinstance(n, ast.Import))
        alias = one(n.names)
        name = alias.name.replace(".", "/") + ".py"
        guard(
            not alias.asname and name.startswith(PREFIX) and name in trees and name not in imports
        )
        imports[name] = site(REG, n)
    guard(PREFIX + "invalid_tokens.py" in imports)
    config = classes["Configuration"][1]
    expect(body(config["__init__"]), "self.raw_config=raw_config")
    expect(body(config["blacklist"]), "return self.raw_config.get('blacklist',[])")
    expect(body(config["opt_in"]), "return self.raw_config.get('opt_in',[])")
    expect(
        body(config["from_file"]),
        """
        with open(file_path,encoding='utf-8') as config_file:
            return Configuration(cast(dict[str,Any],toml.load(config_file)))
    """,
    )
    guard([ast.unparse(n) for n in config["from_file"].decorator_list] == ["staticmethod"])
    text = data["tests/config.toml"]
    guard(0 < len(text) <= 32768 and text.isascii())
    settings = tomllib.loads(text)
    blocked = settings.get("blacklist", [])
    opt = settings.get("opt_in", [])
    for values in (blocked, opt):
        guard(type(values) is list and len(values) <= 32 and all(type(x) is str for x in values))
    parent = classes["LocalizationTestCase"][1]
    expect(
        body(parent["__init__"]),
        """
        self.configuration=configuration
        self.collection=collection
        self.test_settings=configuration.get_test_preferences(self.__class__.name())
    """,
    )
    expect(body(parent["is_opt_in"]), "return False")
    execute = parent["execute"]
    guard(not execute.decorator_list and ast.unparse(execute.args) == "self")
    start = one(body(execute))
    guard(isinstance(start, ast.Try))
    first = start.body[0]
    expect([first], "violations=self.run_test()")
    checks = []
    for cls, (file, f) in sorted(classes.items(), key=lambda item: item[1][0]):
        if not file.startswith(PREFIX) or file == BASE:
            continue
        guard(set(f) - {"is_opt_in"} == {"name", "default_settings", "run_test"})
        guard(not f["run_test"].decorator_list)
        name = one(body(f["name"])).value.value
        guard(isinstance(name, str) and name == file.split("/")[-1][:-3])
        for key in f.keys() - {"run_test"}:
            guard(ast.unparse(one(f[key].decorator_list)) == "classmethod")
        rule = f.get("is_opt_in", parent["is_opt_in"])
        condition = one(body(rule))
        guard(isinstance(condition, ast.Return) and type(condition.value.value) is bool)
        required = condition.value.value
        eligible = name not in blocked and (not required or name in opt)
        # A companion import can also populate the module namespace at collection.
        if file not in imports:
            guard(not eligible and file == PREFIX + "token_adjacency.py")
        checks.append(
            dict(
                receiver=cls,
                key=name,
                registration=imports.get(file),
                opt_in=required,
                selected=eligible,
                rule=site(file if "is_opt_in" in f else BASE, rule),
            )
        )
    provider, methods = classes[TARGET]
    guard(provider == PREFIX + "invalid_tokens.py")
    op = body(methods["run_test"])[1]
    guard(
        one(op.targets).id == "invalid_token_pattern" and ast.unparse(op.value.func) == "re.compile"
    )
    return dict(
        blacklist=blocked,
        opt_ins=opt,
        checks=checks,
        selected=[r["receiver"] for r in checks if r["selected"]],
        discovery=site(INIT, discover),
        loop=site(INIT, body(run)[4]),
        execution=site(BASE, first),
        operation=site(provider, op),
        fixture=site(FIXTURE, trees[FIXTURE].body[-1]),
        load=site(CONF, config["from_file"]),
    )


def client(path, tree, classes):
    nodes = body(tree)
    fn = nodes[-1]
    safe_function(fn)
    locator = path == FIXTURE
    preamble = nodes[:-1]
    if locator:
        expect(preamble[:3], "import os\nimport sys\nimport pytest")
        preamble = preamble[3:]
    else:
        expect(preamble[:2], "import os\nimport sys")
        preamble = preamble[2:]
        if len(preamble) == 3:
            expect(preamble[:1], "import localizationkit.tests.token_adjacency")
            preamble = preamble[1:]
    expect(
        preamble,
        """
        sys.path.insert(0,os.path.abspath(os.path.join(os.path.abspath(__file__),'..','..')))
        import localizationkit
    """,
    )
    if locator:
        guard(
            fn.name == "configuration"
            and not ast.unparse(fn.args)
            and ast.unparse(one(fn.decorator_list)) == "pytest.fixture"
        )
        expect(
            body(fn),
            """
            current_file_path=os.path.abspath(__file__)
            current_folder_path=os.path.dirname(current_file_path)
            config_path=os.path.abspath(os.path.join(current_folder_path,'config.toml'))
            return localizationkit.Configuration.from_file(config_path)
        """,
        )
        return
    guard(
        fn.name.startswith("test_")
        and not fn.decorator_list
        and not fn.returns
        and ast.unparse(fn.args) == "configuration"
    )
    if any(isinstance(n, ast.Attribute) and n.attr == "run_tests" for n in ast.walk(fn)):
        expect(
            body(fn),
            """
            strings=localizationkit.LocalizedString('Key','Value','Comment','en')
            collection=localizationkit.LocalizedCollection([strings])
            results=localizationkit.run_tests(configuration,collection)
            assert len(results)>0
        """,
        )
        return dict(receiver="registry", bypass=False, calls=[site(path, body(fn)[2])])
    # Bind the same local validator at every execute, including repeated loops.
    instances = set()
    sites = []
    invokes = []
    for node in ast.walk(fn):
        guard(node is fn or not isinstance(node, ast.FunctionDef))
        guard(
            isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.arguments,
                    ast.arg,
                    ast.For,
                    ast.If,
                    ast.Assign,
                    ast.Assert,
                    ast.Expr,
                    ast.Constant,
                    ast.Name,
                    ast.Call,
                    ast.Attribute,
                    ast.Tuple,
                    ast.List,
                    ast.Compare,
                    ast.Load,
                    ast.Store,
                    ast.Eq,
                    ast.Is,
                    ast.IsNot,
                    ast.BinOp,
                    ast.Add,
                    ast.JoinedStr,
                    ast.FormattedValue,
                ),
            )
        )
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            guard(node.id not in {"configuration", "localizationkit", "str"})
        if isinstance(node, ast.Attribute):
            guard(isinstance(node.ctx, ast.Load))
        if isinstance(node, ast.Call):
            key = ast.unparse(node.func)
            if key.startswith("localizationkit.tests."):
                cls = key.split(".")[-1]
                p = classes[cls][0]
                guard(
                    key == "localizationkit.tests." + p.split("/")[-1][:-3] + "." + cls
                    and p.startswith(PREFIX)
                    and p != BASE
                )
                guard(ast.unparse(node) == key + "(configuration, collection)")
                parent = one(
                    x for x in ast.walk(fn) if isinstance(x, ast.Assign) and x.value is node
                )
                var = one(parent.targets).id
                instances.add((cls, var))
                sites.append(site(path, node))
            elif key.endswith(".execute"):
                invokes.append(node)
            else:
                guard(
                    key
                    in {
                        "localizationkit.LocalizedString",
                        "localizationkit.LocalizedCollection",
                        "str",
                        "result.succeeded",
                    }
                )
    cls, var = one(instances)
    guard(
        len(invokes) == len(sites) > 0
        and all(ast.unparse(c) == var + ".execute()" for c in invokes)
    )
    guard(
        sum(
            1
            for n in ast.walk(fn)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == var
        )
        == len(sites)
    )
    return dict(
        receiver=cls,
        bypass=cls != TARGET,
        construction=sites,
        calls=[site(path, c) for c in invokes],
    )


def inspect(trees, data):
    guard(not body(trees["tests/__init__.py"]))
    classes = library(trees)
    client(FIXTURE, trees[FIXTURE], classes)
    shared = registry(trees, classes, data)
    rows = {}
    for path, tree in trees.items():
        if path.startswith("tests/") and path not in ("tests/__init__.py", FIXTURE):
            guard(path.startswith("tests/test_"))
            result = client(path, tree, classes)
            sid = path + "::" + tree.body[-1].name
            rows[sid] = shared | result
    guard(rows["tests/test_invalid_tokens.py::test_invalid_tokens"]["receiver"] == TARGET)
    return rows
