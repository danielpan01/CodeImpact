"""Selection-only reachability for a guarded Expat declaration-handler edit."""

import ast
import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Literal

from codeimpact.partial_bindings import audit

if TYPE_CHECKING:
    from codeimpact.call_arguments import Query

XMLDeclarationMode = (
    bool
    | Literal[
        "formatting",
        "attr-prefix",
        "text-formatting",
        "selective-cdata",
        "cdata-callback",
        "postprocessor",
    ]
)
SELECTIVE_CDATA_MODES = {"selective-cdata", "cdata-callback", "postprocessor"}
FORMATTING_VALUES: dict[str, bool | str] = {
    "force_cdata": True,
    "xml_attribs": False,
    "attr_prefix": "!",
    "cdata_key": "_CDATA_",
    "cdata_separator": "\n",
}

DECLARATION_HANDLERS = {
    "DefaultHandler",
    "EntityDeclHandler",
    "StartDoctypeDeclHandler",
    "ExternalEntityRefHandler",
}
NORMAL_HANDLERS = {"StartElementHandler", "EndElementHandler", "CharacterDataHandler"}
MAX_XML_LENGTH = 4096
MAX_XML_DEPTH = 32
MAX_CDATA_NAMES = 32
XML_NAME = r"[A-Za-z_][A-Za-z0-9_.-]*"
XML_ATTR = re.compile(rf"""[ \t\r\n]+({XML_NAME})[ \t\r\n]*=[ \t\r\n]*(?:"[^"<&]*"|'[^'<&]*')""")
XML_TAG = re.compile(rf"<(/?)({XML_NAME})")
XML_TAG_END = re.compile(r"[ \t\r\n]*(/?>)")
XML_TEXT = re.compile(r"[^<&]+")
DECIMAL_TEXT = re.compile(r"[+-]?[0-9]{1,32}")
STANDARD_IMPORTS = {
    "collections",
    "inspect",
    "io",
    "xml.parsers",
    "xml.parsers.expat",
    "xml.sax.saxutils",
    "xml.sax.xmlreader",
}
AST_EFFECTS = {
    "globals",
    "locals",
    "vars",
    "eval",
    "exec",
    "getattr",
    "setattr",
    "delattr",
    "__import__",
    "__builtins__",
    "__dict__",
    "__code__",
    "__defaults__",
    "__kwdefaults__",
    "_getframe",
    "currentframe",
    "settrace",
    "setprofile",
    "__getattribute__",
}


def ordinary_xml(value: str, *, numeric_b: bool = False) -> bool:
    """Recognize only markup covered by the installed element and text handlers."""
    if (
        not value.startswith("<")
        or len(value) > MAX_XML_LENGTH
        or not value.isascii()
        or any(ord(c) < 32 and c not in "\t\r\n" or ord(c) == 127 for c in value)
        or "]]>" in value
    ):
        return False
    stack: list[str] = []
    pos = 0
    while pos < len(value):
        if text := XML_TEXT.match(value, pos):
            if not stack:
                return False
            pos = text.end()
            continue
        tag = XML_TAG.match(value, pos)
        if tag is None:
            return False
        closing, name = tag.groups()
        pos = tag.end()
        attrs: set[str] = set()
        while not closing and (attr := XML_ATTR.match(value, pos)):
            key = attr[1]
            if key == "xmlns" or key in attrs:
                return False
            attrs.add(key)
            pos = attr.end()
        end = XML_TAG_END.match(value, pos)
        if end is None:
            return False
        pos = end.end()
        if numeric_b and name == "b" and not closing:
            # A bare leaf enters push_data with stripped text, never a dict or None.
            if attrs or end[1] != ">" or (text := XML_TEXT.match(value, pos)) is None:
                return False
            closing_tag = XML_TAG.match(value, text.end())
            if (
                closing_tag is None
                or closing_tag.groups() != ("/", name)
                or not DECIMAL_TEXT.fullmatch(text[0].strip())
            ):
                return False
        if closing:
            if end[1] != ">" or not stack or stack.pop() != name:
                return False
        elif end[1] == ">":
            stack.append(name)
            if len(stack) > MAX_XML_DEPTH:
                return False
        if not stack:
            return pos == len(value)
    return False


def dump(node: ast.AST) -> str:
    return ast.dump(node, include_attributes=False)


def shape(node: ast.AST, pattern: str) -> bool:
    return dump(node) == dump(ast.parse(pattern).body[0])


def direct_assignment(node: ast.AST) -> tuple[ast.expr, ast.expr] | None:
    if isinstance(node, ast.Assign) and len(node.targets) == 1:
        return node.targets[0], node.value
    return None


def bindings(node: ast.AST, name: str) -> int:
    return sum(
        isinstance(n, ast.Name)
        and n.id == name
        and isinstance(n.ctx, (ast.Store, ast.Del))
        or isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and n.name == name
        or isinstance(n, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar))
        and n.name == name
        or isinstance(n, ast.MatchMapping)
        and n.rest == name
        or isinstance(n, (ast.Global, ast.Nonlocal))
        and name in n.names
        or isinstance(n, (ast.ImportFrom, ast.Import))
        and any((a.asname or a.name.split(".")[0]) in {"*", name} for a in n.names)
        for n in ast.walk(node)
    )


def opaque_namespace(node: ast.AST) -> bool:
    return any(
        isinstance(n, ast.Name)
        and n.id in AST_EFFECTS
        or isinstance(n, ast.Attribute)
        and n.attr in AST_EFFECTS
        for n in ast.walk(node)
    )


def plain_imports(query: "Query", tree: ast.Module, *, parser_path: str | None = None) -> bool:
    definitions = [s for s in query.index.nodes.values() if s.kind == "module"]
    modules = {s.name: s.path for s in definitions}
    if len(modules) != len(definitions):
        return False
    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            imported = [alias.name for alias in stmt.names]
        elif isinstance(stmt, ast.ImportFrom):
            if stmt.level or stmt.module is None or any(a.name == "*" for a in stmt.names):
                return False
            imported = [stmt.module]
        else:
            continue
        for name in imported:
            root = name.split(".")[0]
            if (
                name in STANDARD_IMPORTS or parser_path is not None and name == "pytest"
            ) and root not in modules:
                continue
            source = modules.get(name)
            if parser_path is not None and source == parser_path and name == root:
                continue
            other = query.index.syntax.get(f"{source}::<module>")
            if (
                parser_path is None
                or name in STANDARD_IMPORTS
                or root in {"xml", "inspect", "io", "collections", "pytest"}
                or name != root
                or not isinstance(other, ast.Module)
                or not all(isinstance(n, ast.FunctionDef) and inert_callable(n) for n in other.body)
            ):
                return False
    return True


def imports(query: "Query", sid: str, name: str, qualified: str) -> bool:
    index = query.index
    path = index.nodes[sid].path
    tree = index.syntax[f"{path}::<module>"]
    return (
        index.aliases[path].get(name) == qualified
        and name not in index.ambiguous[path]
        and bindings(tree, name) == 1
        and not any(
            any(
                part in {"xml.py", "xml", "pyexpat.py", "inspect.py", "inspect"}
                for part in PurePosixPath(source).parts
            )
            for source in index.sources
        )
    )


def inert_callable(node: ast.FunctionDef | ast.Lambda) -> bool:
    return (
        not node.args.defaults
        and not any(node.args.kw_defaults)
        and (
            isinstance(node, ast.Lambda)
            or not node.decorator_list
            and not node.returns
            and not (
                node.type_params
                or any(
                    arg.annotation
                    for arg in (
                        node.args.posonlyargs
                        + node.args.args
                        + node.args.kwonlyargs
                        + [arg for arg in (node.args.vararg, node.args.kwarg) if arg]
                    )
                )
            )
        )
    )


def registrations(block: ast.If, parser: str) -> set[str]:
    handlers: set[str] = set()
    callbacks: set[str] = set()
    for stmt in block.body:
        if isinstance(stmt, ast.FunctionDef) and inert_callable(stmt):
            if stmt.name in callbacks:
                return set()
            callbacks.add(stmt.name)
            continue
        assignment = direct_assignment(stmt)
        if assignment:
            target, value = assignment
            if (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id == parser
                and target.attr in DECLARATION_HANDLERS - handlers
                and (
                    isinstance(value, ast.Name)
                    and value.id in callbacks
                    or isinstance(value, ast.Lambda)
                    and inert_callable(value)
                )
            ):
                handlers.add(target.attr)
                continue
        return set()
    return handlers


@dataclass(frozen=True)
class Guard:
    node: ast.FunctionDef
    parameter: str
    parser: str
    factory_stmt: ast.Assign
    branch: ast.If
    input: str


def guarded_region(old: ast.FunctionDef, new: ast.FunctionDef) -> tuple[int, str] | None:
    if len(old.body) != len(new.body):
        return None
    differences = [
        (i, a, b)
        for i, (a, b) in enumerate(zip(old.body, new.body, strict=True))
        if dump(a) != dump(b)
    ]
    if len(differences) != 1:
        return None
    i, a, b = differences[0]
    if (
        isinstance(a, ast.If)
        and isinstance(b, ast.If)
        and isinstance(a.test, ast.Name)
        and isinstance(b.test, ast.Name)
        and a.test.id == b.test.id
        and not a.orelse
        and not b.orelse
    ):
        return i, a.test.id
    return None


def plain_definition(node: ast.AST) -> bool:
    if not isinstance(node, ast.FunctionDef) or node.decorator_list or node.type_params:
        return False
    return all(
        value is None
        or isinstance(value, (ast.Constant, ast.Name))
        or isinstance(value, ast.Lambda)
        and inert_callable(value)
        for value in (*node.args.defaults, *node.args.kw_defaults)
    ) and all(
        annotation is None or isinstance(annotation, (ast.Constant, ast.Name))
        for annotation in [
            node.returns,
            *(arg.annotation for arg in ast.walk(node.args) if isinstance(arg, ast.arg)),
        ]
    )


def parser_module(query: "Query", sid: str, tree: ast.Module, entry: str) -> bool:
    if not plain_imports(query, tree) or opaque_namespace(tree):
        return False
    main_check = ast.parse("__name__ == '__main__'", mode="eval").body
    aliases = query.index.aliases[query.index.nodes[sid].path]
    for stmt in tree.body:
        if isinstance(stmt, (ast.ClassDef, ast.FunctionDef)) and any(
            isinstance(n, (ast.Import, ast.ImportFrom))
            or isinstance(n, ast.Name)
            and n.id == entry
            or isinstance(n, ast.Attribute)
            and n.attr == entry
            for n in ast.walk(stmt)
        ):
            return False  # No callback can import or call back into the edited entry.
        if (
            isinstance(stmt, (ast.Import, ast.ImportFrom))
            or isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            or plain_definition(stmt)
            or isinstance(stmt, ast.If)
            and not stmt.orelse
            and dump(stmt.test) == dump(main_check)
            and query.builtin(sid, "__name__")
        ):
            continue
        if not (
            isinstance(stmt, ast.ClassDef)
            and not stmt.keywords
            and not stmt.decorator_list
            and not stmt.type_params
            and all(
                plain_definition(method) or isinstance(method, ast.Pass) for method in stmt.body
            )
            and all(
                isinstance(base, ast.Name)
                and (
                    base.id == "Exception"
                    and query.builtin(sid, base.id)
                    or aliases.get(base.id) in {"xml.sax.saxutils.XMLGenerator"}
                    and bindings(tree, base.id) == 1
                )
                for base in stmt.bases
            )
        ):
            return False
    return True


def declaration_guard(
    query: "Query", sid: str, node: ast.FunctionDef, i: int, flag: str
) -> Guard | None:
    positional = node.args.posonlyargs + node.args.args
    path = query.index.nodes[sid].path
    tree = query.index.syntax[f"{path}::<module>"]
    if (
        not positional
        or node.args.vararg
        or bindings(node, flag)
        or flag not in {p.arg for p in positional + node.args.kwonlyargs}
        or query.customized_functions
        or not isinstance(tree, ast.Module)
        or not parser_module(query, sid, tree, node.name)
        or bindings(tree, node.name) != 1
    ):
        return None
    defaults = dict(
        zip(
            (p.arg for p in positional[len(positional) - len(node.args.defaults) :]),
            node.args.defaults,
            strict=True,
        )
    )
    defaults.update(
        (p.arg, value)
        for p, value in zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True)
        if value is not None
    )
    branch = node.body[i]
    assert isinstance(branch, ast.If)
    for stmt in node.body[:i]:
        if not isinstance(stmt, ast.Assign):
            continue
        match stmt:
            case ast.Assign(
                targets=[ast.Name(id=parser)],
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=factory), attr="ParserCreate"), keywords=[]
                ),
            ):
                default = defaults.get(factory)
                if (
                    isinstance(default, ast.Name)
                    and imports(query, sid, default.id, "xml.parsers.expat")
                    and not bindings(node, factory)
                    and bindings(node, parser) == 1
                    and registrations(branch, parser)
                ):
                    # Callback names are scoped to the guard. No eager reads or escapes elsewhere.
                    names = {n.name for n in branch.body if isinstance(n, ast.FunctionDef)}
                    scoped_nodes = set(ast.walk(branch))
                    if not any(
                        isinstance(n, ast.Name) and n.id in names
                        for s in node.body
                        if s is not branch
                        for n in ast.walk(s)
                    ) and not any(
                        isinstance(n, ast.Attribute)
                        and n.attr in {"ParserCreate", *DECLARATION_HANDLERS}
                        and isinstance(n.ctx, (ast.Store, ast.Del))
                        for n in ast.walk(tree)
                        if n not in scoped_nodes
                    ):
                        return Guard(node, flag, parser, stmt, branch, positional[0].arg)
    return None


def receiver_attribute(node: ast.AST, name: str) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == name
        and isinstance(node.value, ast.Name)
        and node.value.id == "self"
    )


def local_handler_methods(query: "Query", sid: str, methods: dict[str, ast.FunctionDef]) -> bool:
    """Keep these callbacks within local state, builtins, and plain exceptions."""
    tree = query.index.syntax[f"{query.index.nodes[sid].path}::<module>"]
    assert isinstance(tree, ast.Module)
    globals_allowed = {
        name
        for name in ("bool", "dict", "isinstance", "len", "list", "zip", "KeyError", "TypeError")
        if query.builtin(sid, name)
    }
    if query.builtin(sid, "Exception"):
        globals_allowed.update(
            cls.name
            for cls in tree.body
            if isinstance(cls, ast.ClassDef)
            and not cls.decorator_list
            and not cls.keywords
            and len(cls.body) == 1
            and isinstance(cls.body[0], ast.Pass)
            and len(cls.bases) == 1
            and isinstance(cls.bases[0], ast.Name)
            and cls.bases[0].id == "Exception"
            and bindings(tree, cls.name) == 1
        )
    for method in methods.values():
        local = audit(method.body, local=True).counts.keys() | {
            arg.arg for arg in method.args.posonlyargs + method.args.args + method.args.kwonlyargs
        }
        if any(
            isinstance(
                n,
                (
                    ast.Global,
                    ast.Nonlocal,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Lambda,
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                ),
            )
            or isinstance(n, ast.Name)
            and n.id not in local | globals_allowed
            for stmt in method.body
            for n in ast.walk(stmt)
        ):
            return False
    return True


def exact_constant(node: ast.expr | None, value: bool | str | None) -> bool:
    return (
        isinstance(node, ast.Constant) and type(node.value) is type(value) and node.value == value
    )


def bounded_cdata_strings(elements: list[ast.expr], *, xml_names: bool = False) -> bool:
    if len(elements) > MAX_CDATA_NAMES:
        return False
    characters = 0
    for item in elements:
        if not isinstance(item, ast.Constant) or type(item.value) is not str:
            return False
        characters += len(item.value)
        if characters > MAX_XML_LENGTH or (xml_names and not re.fullmatch(XML_NAME, item.value)):
            return False
    return True


def selective_cdata_literal(node: ast.expr) -> bool:
    return (
        exact_constant(node, False)
        or isinstance(node, ast.Tuple)
        and bounded_cdata_strings(node.elts, xml_names=True)
    )


@dataclass(frozen=True)
class LocalCallback:
    definition: ast.FunctionDef
    calls: frozenset[ast.Call]


def local_callback(fn: ast.AST | None, calls: list[ast.Call], option: str) -> LocalCallback | None:
    """Prove a local definition whose only uses pass it directly to the parser."""
    if not isinstance(fn, ast.FunctionDef):
        return None
    uses = {
        kw.value: call
        for call in calls
        for kw in call.keywords
        if kw.arg == option and isinstance(kw.value, ast.Name)
    }
    names = {use.id for use in uses}
    if len(names) != 1:
        return None
    (name,) = names
    definition = next(
        (s for s in fn.body if isinstance(s, ast.FunctionDef) and s.name == name), None
    )
    if (
        definition is None
        or bindings(fn, name) != 1
        or not inert_callable(definition)
        or any(n.id == name and n not in uses for n in ast.walk(fn) if isinstance(n, ast.Name))
    ):
        return None
    args = definition.args
    if len(args.args) != 3 or any((args.posonlyargs, args.kwonlyargs, args.vararg, args.kwarg)):
        return None
    supported: set[ast.AST] = set()
    for stmt in fn.body[fn.body.index(definition) + 1 :]:
        descendants = list(ast.walk(stmt))
        if isinstance(stmt, (ast.Assign, ast.Assert, ast.Return, ast.Expr)) and not any(
            isinstance(n, (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp))
            for n in descendants
        ):
            supported.update(n for n in descendants if n in uses)
    if uses.keys() != supported:
        return None
    return LocalCallback(definition, frozenset(uses.values()))


def cdata_membership(definition: ast.FunctionDef) -> bool:
    match definition.body:
        case [
            ast.Return(
                value=ast.Compare(
                    left=ast.Name(id=key),
                    ops=[ast.In()],
                    comparators=[ast.List(elts=elements)],
                )
            )
        ]:
            return key == definition.args.args[1].arg and bounded_cdata_strings(elements)
        case _:
            return False


CallbackKind = Literal["cdata", "integer-suffix", "skip-three"]


@dataclass(frozen=True)
class ProvedCallback:
    binding: LocalCallback
    kind: CallbackKind


def postprocessor_kind(
    query: "Query", source: str, definition: ast.FunctionDef
) -> CallbackKind | None:
    tree = query.index.syntax[f"{query.index.nodes[source].path}::<module>"]

    def builtin(name: str) -> bool:
        return not bindings(tree, name) and query.builtin(source, name)

    if not builtin("int"):
        return None
    path, key, value = (arg.arg for arg in definition.args.args)
    signature = f"def {definition.name}({path}, {key}, {value}):"
    if (
        shape(
            definition,
            f"""{signature}
    try:
        return {key} + ':int', int({value})
    except (ValueError, TypeError):
        return {key}, {value}
""",
        )
        and builtin("ValueError")
        and builtin("TypeError")
    ):
        return "integer-suffix"
    if shape(
        definition,
        f"""{signature}
    if {key} == 'b':
        {value} = int({value})
        if {value} == 3:
            return None
    return {key}, {value}
""",
    ):
        return "skip-three"
    return None


def attribute_key_construction(start: ast.FunctionDef, methods: dict[str, ast.FunctionDef]) -> bool:
    """Prove that the prefix joins an ordinary name before local dict insertion."""
    if len(start.body) < 2:
        return False
    builders = []
    for stmt in start.body[:2]:
        match stmt:
            case ast.Assign(
                value=ast.Call(func=ast.Attribute(value=ast.Name(id="self"), attr=helper))
            ) if helper in methods:
                builders.append(methods[helper])
            case _:
                return False
    name, attrs = builders
    if not (
        shape(
            attrs,
            f"""def {attrs.name}(self, attrs):
    if isinstance(attrs, dict):
        return attrs
    return self.dict_constructor(zip(attrs[0::2], attrs[1::2]))
""",
        )
    ):
        return False
    # A literal None namespace table selects this branch before any rewriting.
    signature = ast.parse("def name(self, full_name): pass").body[0]
    assert isinstance(signature, ast.FunctionDef)
    if not (
        dump(name.args) == dump(signature.args)
        and name.body
        and shape(name.body[0], "if self.namespaces is None: return full_name")
    ):
        return False
    return shape(
        start,
        f"""def {start.name}(self, full_name, attrs):
    name = self.{name.name}(full_name)
    attrs = self.{attrs.name}(attrs)
    if self.namespace_declarations:
        if not attrs:
            attrs = self.dict_constructor()
        attrs['xmlns'] = self.namespace_declarations
        self.namespace_declarations = self.dict_constructor()
    self.path.append((name, attrs or None))
    if len(self.path) >= self.item_depth:
        self.stack.append((self.item, self.data))
        if self.xml_attribs:
            attr_entries = []
            for key, value in attrs.items():
                key = self.attr_prefix + self.{name.name}(key)
                if self.postprocessor:
                    entry = self.postprocessor(self.path, key, value)
                else:
                    entry = (key, value)
                if entry:
                    attr_entries.append(entry)
            attrs = self.dict_constructor(attr_entries)
        else:
            attrs = None
        self.item = attrs or None
        self.data = []
""",
    )


def handler_method(expr: ast.AST, methods: dict[str, ast.FunctionDef]) -> ast.FunctionDef | None:
    match expr:
        case ast.Call(func=ast.Attribute(value=ast.Name(id="self"), attr=name)):
            return methods.get(name)
        case _:
            return None


def text_callback_route(
    start: ast.FunctionDef,
    end: ast.FunctionDef,
    characters: ast.FunctionDef,
    force: ast.FunctionDef,
    methods: dict[str, ast.FunctionDef],
) -> ast.FunctionDef | None:
    """Return the proved local insertion method for ordinary character data."""
    first = direct_assignment(start.body[0])
    assert first is not None  # The attribute route already proved this assignment.
    name = handler_method(first[1], methods)
    push = next(
        (
            handler_method(call, methods)
            for call in ast.walk(end)
            if isinstance(call, ast.Call)
            and len(call.args) == 3
            and receiver_attribute(call.args[1], "cdata_key")
        ),
        None,
    )
    interrupt = next(
        (
            n.exc.id
            for n in ast.walk(end)
            if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Name)
        ),
        None,
    )
    if name is None or push is None or interrupt is None:
        return None

    force_list = next(
        (
            helper
            for n in ast.walk(push)
            if isinstance(n, ast.If) and (helper := handler_method(n.test, methods)) is not None
        ),
        None,
    )
    if (
        force_list is None
        or len(force_list.args.posonlyargs + force_list.args.args) != 3
        or force_list.args.kwonlyargs
        or not force_list.body
        or not shape(force_list.body[0], "if not self.force_list: return False")
    ):
        return None

    if (
        shape(
            characters,
            f"""def {characters.name}(self, data):
    if not self.data:
        self.data = [data]
    else:
        self.data.append(data)
""",
        )
        and shape(
            end,
            f"""def {end.name}(self, full_name):
    name = self.{name.name}(full_name)
    if len(self.path) == self.item_depth:
        item = self.item
        if item is None:
            item = None if not self.data else self.cdata_separator.join(self.data)
        should_continue = self.item_callback(self.path, item)
        if not should_continue:
            raise {interrupt}
        if self.stack:
            self.item, self.data = self.stack.pop()
        else:
            self.item = None
            self.data = []
        self.path.pop()
        return
    if self.stack:
        data = None if not self.data else self.cdata_separator.join(self.data)
        item = self.item
        self.item, self.data = self.stack.pop()
        if self.strip_whitespace and data:
            data = data.strip() or None
        if data and self.{force.name}(name, data) and item is None:
            item = self.dict_constructor()
        if item is not None:
            if data:
                self.{push.name}(item, self.cdata_key, data)
            self.item = self.{push.name}(self.item, name, item)
        else:
            self.item = self.{push.name}(self.item, name, data)
    else:
        self.item = None
        self.data = []
    self.path.pop()
""",
        )
        and shape(
            push,
            f"""def {push.name}(self, item, key, data):
    if self.postprocessor is not None:
        result = self.postprocessor(self.path, key, data)
        if result is None:
            return item
        key, data = result
    if item is None:
        item = self.dict_constructor()
    try:
        value = item[key]
        if isinstance(value, list):
            value.append(data)
        else:
            item[key] = [value, data]
    except KeyError:
        if self.{force_list.name}(key, data):
            item[key] = [data]
        else:
            item[key] = data
    return item
""",
        )
    ):
        return push
    return None


@dataclass(frozen=True)
class OrdinaryRoute:
    formatting: frozenset[str] = frozenset()
    selective_cdata: bool = False
    postprocessor: bool = False


def formatting_route(
    query: "Query",
    sid: str,
    owner: ast.ClassDef,
    callbacks: dict[str, str],
    *,
    mode: XMLDeclarationMode,
) -> OrdinaryRoute:
    """Prove the literal options are consumed only by normal formatting branches."""
    methods = {m.name: m for m in owner.body if isinstance(m, ast.FunctionDef)}
    init = methods.get("__init__")
    if (
        init is None
        or len(methods) != len(owner.body)
        or any(name.startswith("__") and name != "__init__" for name in methods)
        or not local_handler_methods(query, sid, methods)
        or any(
            not m.args.args or m.args.args[0].arg != "self" or bindings(m, "self")
            for m in methods.values()
        )
    ):
        return OrdinaryRoute()
    initializer = {
        lhs.attr: (lhs, rhs)
        for stmt in init.body
        if (assignment := direct_assignment(stmt)) is not None
        for lhs, rhs in [assignment]
        if isinstance(lhs, ast.Attribute) and receiver_attribute(lhs, lhs.attr)
    }
    if (
        len(initializer) != len(init.body)
        or init.args.posonlyargs
        or init.args.vararg
        or init.args.kwarg
    ):
        return OrdinaryRoute()
    defaults = {
        p.arg: default
        for p, default in zip(
            init.args.args[len(init.args.args) - len(init.args.defaults) :],
            init.args.defaults,
            strict=True,
        )
    }
    defaults.update(
        (p.arg, default)
        for p, default in zip(init.args.kwonlyargs, init.args.kw_defaults, strict=True)
        if default is not None
    )
    parameters = {p.arg for p in init.args.args[1:] + init.args.kwonlyargs}
    if (
        "namespace_separator" not in parameters
        or parameters - defaults.keys() - {"namespace_separator"}
        or any(
            not isinstance(default, ast.Constant)
            and not (
                name == "dict_constructor"
                and shape(ast.Expr(value=default), "dict")
                or name == "item_callback"
                and shape(ast.Expr(value=default), "lambda *args: True")
            )
            for name, default in defaults.items()
        )
    ):
        return OrdinaryRoute()

    parents = {
        child: parent for parent in ast.walk(owner) for child in ast.iter_child_nodes(parent)
    }
    members = [n for n in parents if isinstance(n, ast.Attribute) and receiver_attribute(n, n.attr)]
    receivers = {m.value for m in members}
    if any(
        isinstance(n, ast.Name) and n.id == "self" and n not in receivers for n in parents
    ) or any(m.attr in methods and not isinstance(m.ctx, ast.Load) for m in members):
        return OrdinaryRoute()

    def stored_parameter(name: str) -> bool:
        stored = initializer.get(name)
        allocations = {
            rhs.func
            for _, rhs in initializer.values()
            if name == "dict_constructor"
            and isinstance(rhs, ast.Call)
            and shape(ast.Expr(value=rhs), "dict_constructor()")
        }
        return (
            name in defaults
            and stored is not None
            and isinstance(stored[1], ast.Name)
            and stored[1].id == name
            and not bindings(init, name)
            and all(
                n is stored[1] or n in allocations
                for n in ast.walk(init)
                if isinstance(n, ast.Name) and n.id == name
            )
            and all(
                m is stored[0]
                for m in members
                if m.attr == name and not isinstance(m.ctx, ast.Load)
            )
        )

    def confined(name: str, allowed: ast.AST) -> bool:
        nodes = set(ast.walk(allowed))
        return all(m in nodes for m in members if m.attr == name and isinstance(m.ctx, ast.Load))

    # The receiver has no custom attribute hooks. Its configuration stays on
    # the fresh handler, with builtin dict allocation and inert callback defaults.
    for name, pattern in {
        "dict_constructor": "dict",
        "item_depth": "0",
        "item_callback": "lambda *args: True",
        "postprocessor": "None",
        "force_list": "None",
    }.items():
        if any(m.attr == name for m in members) and not (
            (default := defaults.get(name)) is not None
            and shape(ast.Expr(value=default), pattern)
            and stored_parameter(name)
        ):
            return OrdinaryRoute()
    if not query.builtin(sid, "dict"):
        return OrdinaryRoute()

    def option(name: str, default: bool | str | None) -> bool:
        return exact_constant(defaults.get(name), default) and stored_parameter(name)

    proved = set()
    start = methods.get(callbacks.get("StartElementHandler", ""))
    if (
        mode in {"attr-prefix", "text-formatting"} | SELECTIVE_CDATA_MODES
        and start is not None
        # Indirect class and method mutations can bypass the direct receiver checks.
        and not any(isinstance(n, ast.Attribute) and n.attr.startswith("__") for n in parents)
        and all(
            option(name, default)
            for name, default in (("attr_prefix", "@"), ("xml_attribs", True), ("namespaces", None))
        )
        and all(query.builtin(sid, name) for name in ("isinstance", "zip", "len"))
    ):
        namespace_dict = initializer.get("namespace_declarations")
        namespace_method = methods.get(callbacks.get("StartNamespaceDeclHandler", ""))
        namespace_nodes = set(ast.walk(start))
        if namespace_method is not None:
            namespace_nodes.update(ast.walk(namespace_method))
        if (
            namespace_dict is not None
            and shape(ast.Expr(value=namespace_dict[1]), "dict_constructor()")
            and attribute_key_construction(start, methods)
            and confined("attr_prefix", start)
            and all(
                m in namespace_nodes or m is namespace_dict[0]
                for m in members
                if m.attr == "namespace_declarations"
            )
            and (
                namespace_method is None
                or namespace_method.name not in {callbacks[handler] for handler in NORMAL_HANDLERS}
                and shape(
                    namespace_method,
                    f"""def {namespace_method.name}(self, prefix, uri):
    self.namespace_declarations[prefix or ''] = uri
""",
                )
                and not any(m.attr == namespace_method.name for m in members)
            )
        ):
            proved.add("attr_prefix")
    if start is not None and option("xml_attribs", True):
        for stmt in ast.walk(start):
            if (
                isinstance(stmt, ast.If)
                and receiver_attribute(stmt.test, "xml_attribs")
                and len(stmt.orelse) == 1
                and shape(stmt.orelse[0], "attrs = None")
                and confined("xml_attribs", stmt.test)
            ):
                proved.add("xml_attribs")

    end = methods.get(callbacks.get("EndElementHandler", ""))
    if (
        end is None
        or not option("force_cdata", False)
        or not all(query.builtin(sid, name) for name in ("isinstance", "bool"))
    ):
        return OrdinaryRoute(frozenset(proved))
    force = None
    for helper in methods.values():
        receiver = f"self.{helper.name}"
        if not (
            len(helper.args.posonlyargs + helper.args.args) == 3
            and not helper.args.kwonlyargs
            and len(helper.body) >= 2
            and shape(helper.body[0], "if not self.force_cdata: return False")
            and shape(
                helper.body[1], "if isinstance(self.force_cdata, bool): return self.force_cdata"
            )
            and confined("force_cdata", helper)
        ):
            continue
        for stmt in ast.walk(end):
            if (
                isinstance(stmt, ast.If)
                and shape(
                    stmt,
                    f"if data and {receiver}(name, data) and item is None: "
                    "item = self.dict_constructor()",
                )
                and confined(helper.name, stmt)
            ):
                proved.add("force_cdata")
                force = helper

    selective_cdata = postprocessor = False
    if (
        mode in {"text-formatting"} | SELECTIVE_CDATA_MODES
        and "attr_prefix" in proved
        and start is not None
        and force is not None
        and (characters := methods.get(callbacks.get("CharacterDataHandler", ""))) is not None
        and all(
            option(name, default)
            for name, default in (
                ("cdata_key", "#text"),
                ("cdata_separator", ""),
                ("strip_whitespace", True),
            )
        )
        and all(query.builtin(sid, name) for name in ("KeyError", "list"))
    ):
        # The start, text, and end methods own the text buffer and element stack.
        state_nodes = {
            node for method in (init, start, characters, end) for node in ast.walk(method)
        }
        if (
            all(
                (stored := initializer.get(name)) is not None
                and shape(ast.Expr(value=stored[1]), literal)
                for name, literal in (
                    ("data", "[]"),
                    ("stack", "[]"),
                    ("path", "[]"),
                    ("item", "None"),
                )
            )
            and all(member in state_nodes for member in members if member.attr in {"data", "stack"})
            and confined("cdata_key", end)
            and confined("cdata_separator", end)
            and (push := text_callback_route(start, end, characters, force, methods)) is not None
        ):
            proved.update(("cdata_key", "cdata_separator"))
            # With exact bools or tuples of strings, this helper returns before
            # any callback dispatch. Ordinary names are exact Expat strings.
            selective_cdata = (
                mode in SELECTIVE_CDATA_MODES
                and query.builtin(sid, "TypeError")
                and shape(
                    force,
                    f"""def {force.name}(self, key, value):
    if not self.force_cdata:
        return False
    if isinstance(self.force_cdata, bool):
        return self.force_cdata
    try:
        return key in self.force_cdata
    except TypeError:
        return self.force_cdata(self.path[:-1], key, value)
""",
                )
            )
            if mode == "postprocessor" and option("postprocessor", None):
                callback_nodes = set(ast.walk(start)) | set(ast.walk(push))
                # These exact methods pass only Expat attribute strings, buffered
                # text, None, or the handler's own builtin dictionaries. The
                # default empty namespace table and disabled force-list/CDATAs
                # keep every entry on these local routes.
                postprocessor = all(
                    m in callback_nodes
                    for m in members
                    if m.attr == "postprocessor" and isinstance(m.ctx, ast.Load)
                )

    return OrdinaryRoute(frozenset(proved), selective_cdata, postprocessor)


def ordinary_parse(
    guard: Guard, query: "Query", sid: str, *, mode: XMLDeclarationMode
) -> OrdinaryRoute | None:
    """Audit fresh parser ownership and the source route for an exact string."""
    parser, data = guard.parser, guard.input
    prefix = guard.node.body[: guard.node.body.index(guard.branch)]
    suffix = guard.node.body[len(prefix) + 1 :]
    constructor = guard.factory_stmt.value
    assert isinstance(constructor, ast.Call)
    if constructor.args:
        if not (
            {"encoding", "namespace_separator"}
            <= {
                param.arg
                for param in guard.node.args.posonlyargs
                + guard.node.args.args
                + guard.node.args.kwonlyargs
            }
            and len(constructor.args) == 2
            and all(isinstance(n, ast.Name) for n in constructor.args)
            and dump(constructor.args[0]) == dump(ast.Name(id="encoding", ctx=ast.Load()))
            and dump(constructor.args[1])
            == dump(ast.Name(id="namespace_separator", ctx=ast.Load()))
        ):
            return None
    installed = set()
    owner = None
    methods: set[str] = set()
    handler_class = None
    callbacks: dict[str, str] = {}
    forwarded_kwargs = guard.node.args.kwarg
    path = query.index.nodes[sid].path
    tree = query.index.syntax[f"{path}::<module>"]
    for stmt in prefix:
        if stmt is guard.factory_stmt:
            continue
        if (
            isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and stmt is prefix[0]
        ):
            continue
        match stmt:
            case ast.Assign(targets=[ast.Name(id=local)], value=ast.Call(func=ast.Name(id=cls))):
                definitions = (
                    [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
                    if isinstance(tree, ast.Module)
                    else []
                )
                if (
                    owner is not None
                    or bindings(guard.node, local) != 1
                    or bindings(tree, cls) != 1
                    or len(definitions) != 1
                    or definitions[0].bases
                    or definitions[0].keywords
                    or definitions[0].decorator_list
                    or any(
                        not isinstance(method, ast.FunctionDef)
                        or method.decorator_list
                        or method.name
                        in {"__new__", "__getattr__", "__getattribute__", "__setattr__"}
                        for method in definitions[0].body
                    )
                    or forwarded_kwargs is None
                    or not shape(
                        stmt,
                        f"{local} = {cls}(namespace_separator=namespace_separator, "
                        f"**{forwarded_kwargs.arg})",
                    )
                ):
                    return None
                owner = local
                handler_class = definitions[0]
                methods = {m.name for m in handler_class.body if isinstance(m, ast.FunctionDef)}
            case ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id=root), attr=attr)],
                value=value,
            ) if root == parser and attr not in installed:
                if not (
                    attr in NORMAL_HANDLERS | {"StartNamespaceDeclHandler"}
                    and (
                        isinstance(value, ast.Lambda)
                        and inert_callable(value)
                        or isinstance(value, ast.Attribute)
                        and isinstance(value.value, ast.Name)
                        and value.value.id == owner
                        and value.attr in methods
                    )
                    or attr in {"ordered_attributes", "buffer_text"}
                    and isinstance(value, ast.Constant)
                    and value.value is True
                ):
                    return None
                if prefix.index(stmt) <= prefix.index(guard.factory_stmt):
                    return None
                installed.add(attr)
                if isinstance(value, ast.Attribute):
                    callbacks[attr] = value.attr
            case ast.If():
                if (
                    shape(
                        stmt,
                        f"if isinstance({data}, str):\n"
                        " encoding = encoding or 'utf-8'\n"
                        f" {data} = {data}.encode(encoding)",
                    )
                    and all(query.builtin(sid, n) for n in ("isinstance", "str"))
                    or shape(stmt, "if not process_namespaces:\n namespace_separator = None")
                    or owner is not None
                    and "comments" in methods
                    and shape(
                        stmt, f"if process_comments:\n {parser}.CommentHandler = {owner}.comments"
                    )
                ):
                    continue
                return None
            case _:
                return None
    if not NORMAL_HANDLERS <= installed or not suffix:
        return None
    parse = f"{parser}.Parse({data}, True)"
    if len(suffix) == 1:
        route = shape(suffix[0], f"return {parse}") or shape(suffix[0], parse)
    else:
        route = (
            len(suffix) == 2
            and owner is not None
            and query.builtin(sid, "hasattr")
            and imports(query, sid, "isgenerator", "inspect.isgenerator")
            and shape(
                suffix[0],
                f"""if hasattr({data}, 'read'):
            {parser}.ParseFile({data})
elif isgenerator({data}):
    for chunk in {data}:
        {parser}.Parse(chunk, False)
    {parser}.Parse(b'', True)
else:
    {parse}""",
            )
            and shape(suffix[1], f"return {owner}.item")
        )
    if not route:
        return None
    if (
        mode in {"formatting", "attr-prefix", "text-formatting"} | SELECTIVE_CDATA_MODES
        and handler_class is not None
        and NORMAL_HANDLERS <= callbacks.keys()
        and sum(isinstance(n, ast.Name) and n.id == handler_class.name for n in ast.walk(tree)) == 1
    ):
        return formatting_route(query, sid, handler_class, callbacks, mode=mode)
    return OrdinaryRoute()


def call_environment(
    query: "Query", source: str, target: str, call: ast.Call, definition: ast.FunctionDef | None
) -> dict[str, str]:
    """Use unconditionally assigned local string constants in the test prefix."""
    fn = query.index.syntax.get(source)
    if (
        not isinstance(fn, ast.FunctionDef)
        or fn.decorator_list
        or any(
            (fn.args.posonlyargs, fn.args.args, fn.args.vararg, fn.args.kwonlyargs, fn.args.kwarg)
        )
        or opaque_namespace(fn)
        or any(PurePosixPath(p).name == "conftest.py" for p in query.index.sources)
    ):
        raise ValueError("unproved test scope")
    path = query.index.nodes[source].path
    tree = query.index.syntax[f"{path}::<module>"]
    if not isinstance(tree, ast.Module) or fn not in tree.body:
        raise ValueError("unproved test scope")
    if not plain_imports(query, tree, parser_path=query.index.nodes[target].path) or any(
        not isinstance(stmt, (ast.ImportFrom, ast.Import, ast.FunctionDef))
        or isinstance(stmt, ast.FunctionDef)
        and (
            stmt.name.startswith(("pytest_", "setup", "teardown"))
            or stmt.name == "load_tests"
            or not plain_definition(stmt)
        )
        for stmt in tree.body
    ):
        raise ValueError("unproved collection")
    env: dict[str, str] = {}
    for stmt in fn.body:
        if stmt is definition:
            continue
        if not isinstance(stmt, (ast.Assign, ast.Assert, ast.Return, ast.Expr)):
            break
        if any(
            isinstance(n, ast.Attribute)
            and isinstance(n.ctx, (ast.Store, ast.Del))
            or isinstance(n, (ast.Lambda, ast.NamedExpr, ast.Yield, ast.YieldFrom))
            for n in ast.walk(stmt)
        ):
            break
        calls = [n for n in ast.walk(stmt) if isinstance(n, ast.Call)]
        if any(
            (binding := query.index.call_bindings.get(n)) is None or binding.target != target
            for n in calls
        ):
            break
        if call in calls:
            return env
        assignment = direct_assignment(stmt)
        if assignment:
            dest, value = assignment
            if (
                isinstance(dest, ast.Name)
                and isinstance(value, ast.Constant)
                and type(value.value) is str
            ):
                if bindings(fn, dest.id) == 1:
                    env[dest.id] = value.value
    raise ValueError("unproved call scope")


def proved_callback(
    query: "Query",
    source: str,
    calls: list[ast.Call],
    route: OrdinaryRoute,
    mode: XMLDeclarationMode,
) -> ProvedCallback | None:
    fn = query.index.syntax.get(source)
    if mode == "postprocessor" and route.postprocessor:
        if (binding := local_callback(fn, calls, "postprocessor")) is not None and (
            kind := postprocessor_kind(query, source, binding.definition)
        ) is not None:
            return ProvedCallback(binding, kind)
    if mode in {"cdata-callback", "postprocessor"} and route.selective_cdata:
        if (binding := local_callback(fn, calls, "force_cdata")) is not None and cdata_membership(
            binding.definition
        ):
            return ProvedCallback(binding, "cdata")
    return None


def closed_calls(
    query: "Query", source: str, calls: list[ast.Call], definition: ast.FunctionDef | None
) -> bool:
    """Reject unresolved routes to the edited body when removing import fallback."""
    fn = query.index.syntax[source]
    if not isinstance(fn, ast.FunctionDef):
        return False
    permitted = set(calls)
    functions = {n for call in permitted for n in ast.walk(call.func)}
    roots = {n.id for n in functions if isinstance(n, ast.Name)}
    if definition is not None:
        # Calls inside the validated callback are the exact builtin int forms.
        permitted.update(n for n in ast.walk(definition) if isinstance(n, ast.Call))
    return all(
        s is definition or isinstance(s, (ast.Assign, ast.Assert, ast.Return, ast.Expr))
        for s in fn.body
    ) and all(
        not isinstance(n, (ast.Lambda, ast.NamedExpr, ast.Yield, ast.YieldFrom))
        and (not isinstance(n, ast.Call) or n in permitted)
        and (not isinstance(n, ast.Name) or n.id not in roots or n in functions)
        and (not isinstance(n, ast.Attribute) or not isinstance(n.ctx, (ast.Store, ast.Del)))
        for n in ast.walk(fn)
    )


def bypasses(
    query: "Query",
    source: str,
    target: str,
    guard: Guard,
    literal_route: OrdinaryRoute | None,
    call: ast.Call,
    callback: ProvedCallback | None,
) -> bool:
    from codeimpact.call_arguments import Uncertain

    binding = query.index.call_bindings[call]
    if (
        not literal_route
        or binding.partial_name is not None
        or any(isinstance(arg, ast.Starred) for arg in call.args)
        or any(k.arg is None for k in call.keywords)
    ):
        return False
    try:
        local = call_environment(
            query, source, target, call, callback.binding.definition if callback else None
        )
        query.steps = 0
        args, kwargs = query.supplied(call, binding, local)
        bound = query.bind(target, guard.node, args, kwargs)
        positional = guard.node.args.posonlyargs + guard.node.args.args
        explicit = {p.arg for p in positional[: len(args)]} | set(kwargs)
        options = explicit - {guard.parameter, guard.input}
        postprocessing = options == {"postprocessor"} and literal_route.postprocessor
        if type(bound[guard.input]) is not str or (
            not postprocessing and not options <= literal_route.formatting
        ):
            return False
        if options:
            forwarded = guard.node.args.kwarg
            if forwarded is None or set(bound[forwarded.arg]) != options:
                return False
        numeric_b = False
        if postprocessing:
            if not callback or callback.kind == "cdata" or call not in callback.binding.calls:
                return False
            # Attribute keys start with '@' and the text slot is '#text'.
            # Only elements named 'b' can enter the unguarded conversion.
            numeric_b = callback.kind == "skip-three"
        elif options:
            allow_selective = literal_route.selective_cdata and options == {"force_cdata"}
            if (
                ("attr_prefix" in options and len(options) != 1)
                or ("cdata_key" in options and options != {"force_cdata", "cdata_key"})
                or ("cdata_separator" in options and options != {"cdata_separator"})
                or any(
                    keyword.arg in options
                    and not (
                        exact_constant(keyword.value, FORMATTING_VALUES[keyword.arg])
                        or (
                            allow_selective
                            and (
                                selective_cdata_literal(keyword.value)
                                or (
                                    callback is not None
                                    and callback.kind == "cdata"
                                    and call in callback.binding.calls
                                )
                            )
                        )
                    )
                    for keyword in call.keywords
                )
            ):
                return False
        for name, value in {
            "encoding": None,
            "namespace_separator": ":",
            "process_namespaces": False,
            "process_comments": False,
        }.items():
            if name in bound and bound[name] != value:
                return False
        if guard.parameter in explicit and bound[guard.parameter] is False:
            return not options
        return bound[guard.parameter] is True and ordinary_xml(
            bound[guard.input], numeric_b=numeric_b
        )
    except (Uncertain, ValueError, RecursionError):
        return False


class DeclarationReachability:
    def __init__(
        self, queries: tuple["Query", ...], targets: set[str], *, mode: XMLDeclarationMode
    ):
        self.queries = queries
        self.mode = mode
        self.guards: dict[str, tuple[Guard, Guard]] = {}
        self.literal_routes: dict[str, tuple[OrdinaryRoute | None, OrdinaryRoute | None]] = {}
        before, after = queries
        if len(targets) != 1:
            return
        for target in targets:
            old = before.index.syntax.get(target)
            new = after.index.syntax.get(target)
            if not isinstance(old, ast.FunctionDef) or not isinstance(new, ast.FunctionDef):
                continue
            if region := guarded_region(old, new):
                old_guard = declaration_guard(before, target, old, *region)
                new_guard = declaration_guard(after, target, new, *region)
                if old_guard is not None and new_guard is not None:
                    self.guards[target] = (old_guard, new_guard)
                    self.literal_routes[target] = (
                        ordinary_parse(old_guard, before, target, mode=mode),
                        ordinary_parse(new_guard, after, target, mode=mode),
                    )

    def excludes(self, source: str, target: str, *, closed: bool = False) -> bool:
        if target not in self.guards:
            return False
        revisions = zip(self.queries, self.guards[target], self.literal_routes[target], strict=True)
        for query, guard, literal_route in revisions:
            calls = [
                call
                for call, binding in query.index.call_bindings.items()
                if binding.source == source and binding.target == target
            ]
            callback = (
                proved_callback(query, source, calls, literal_route, self.mode)
                if literal_route
                else None
            )
            if (
                not calls
                or closed
                and not closed_calls(
                    query, source, calls, callback.binding.definition if callback else None
                )
                or not all(
                    bypasses(query, source, target, guard, literal_route, call, callback)
                    for call in calls
                )
            ):
                return False
        return True
