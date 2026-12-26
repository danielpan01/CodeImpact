"""Prove the first failure in an ordered mapping builder and the catching exit."""

import ast

from scripts.argument_syntax import body, expect, guard, one, site
from scripts.semantic_core import literal, private
from scripts.semantic_literal import first_key
from scripts.semantic_pattern import contract
from scripts.semantic_receiver import SPECIAL


def function(node, args):
    guard(isinstance(node, ast.FunctionDef) and not node.type_params and not node.returns)
    guard(ast.unparse(node.args) == args and not node.decorator_list)
    guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(node)))


def mapping(node):
    guard(isinstance(node, ast.Dict) and 1 <= len(node.keys) <= 16)
    guard(all(literal(x) and type(x.value) is str for x in [*node.keys, *node.values]))
    data = {k.value: v.value for k, v in zip(node.keys, node.values, strict=True)}
    guard(len(data) == len(node.keys))
    return data


def caller(rev, sid):
    path, qual = sid.split("::")
    owner, _ = qual.split(".")
    cls = rev.definition(path + "::" + owner)
    a, b, c = body(rev.tree(path))
    guard(c is cls and isinstance(a, ast.ImportFrom) and not a.level)
    expect([b], "from unittest import TestCase")
    guard(
        ast.unparse(one(cls.bases)) == "TestCase"
        and not (cls.keywords or cls.decorator_list or cls.type_params)
    )
    alias = one(a.names)
    name = alias.asname or alias.name
    binding = rev.binding(path, name)
    guard(len(binding.links) <= 4 and binding.attribute is None)
    for file, _, _ in binding.links[1:-1]:
        entry, exports = body(rev.tree(file))
        guard(isinstance(entry, ast.ImportFrom) and entry.level == 1 and len(entry.names) == 1)
        guard(isinstance(exports, ast.Assign) and one(exports.targets).id == "__all__")
        guard(
            isinstance(exports.value, (ast.List, ast.Tuple))
            and one(exports.value.elts).value == entry.names[0].name
        )
    members = body(cls)
    guard(len({m.name for m in members}) == len(members))
    for fn in members:
        function(fn, "self")
        guard(fn.name == "setUp" or fn.name.startswith("test_"))
    setup = one(n for n in members if n.name == "setUp")
    contract(body(setup), 'self.role_field = role_cls("")', cls=name)
    test = rev.definition(sid)
    stmt, *rest = body(test)
    guard(isinstance(stmt, ast.Assign) and isinstance(one(stmt.targets), ast.Name))
    call = stmt.value
    guard(isinstance(call, ast.Call) and call.func.id == name and not call.keywords)
    facts = first_key(mapping(one(call.args)))
    names = contract(
        rest,
        """
        self.assertFalse(role_local.role_validate())
        with self.assertRaises(Exception) as role_context:
            role_local.role_property
        self.assertIsInstance(role_context.exception,ValueError)
    """,
        local=stmt.targets[0].id,
    )
    guard(len({names["context"], names["local"], name, "self", "ValueError", "Exception"}) == 6)
    return binding, test, setup, names, facts


def proof(rev, sid):
    binding, test, setup, names, facts = caller(rev, sid)
    cls = binding.definition
    src = binding.file
    path = sid.partition("::")[0]
    imports, definition = body(rev.tree(src))
    guard(definition is cls and isinstance(cls, ast.ClassDef))
    expect([imports], "import re")
    guard(not (cls.decorator_list or cls.bases or cls.keywords or cls.type_params))
    fields = body(cls)[:3]
    roles = contract(
        fields,
        r"""
        role_valid=None
        role_errors=None
        role_regex=re.compile(r'\[|\]')
    """,
    )
    fns = body(cls)[3:]
    table = {fn.name: fn for fn in fns}
    guard(len(table) == len(fns) == 6 and SPECIAL.isdisjoint(table))
    init = table["__init__"]
    function(init, "self, data")
    roles.update(contract(body(init), "self.role_data=data"))
    validate = table[names["validate"]]
    function(validate, "self")
    roles = contract(
        body(validate),
        """
        self.role_valid=False
        try:
            self.role_result=self.role_build(self.role_data)
            self.role_valid=True
        except Exception as role_error:
            self.role_errors=role_error
        return self.role_valid
    """,
        **roles,
    )
    construct = table[roles["build"]]
    function(construct, "self, data")
    create, loop, returned = body(construct)
    guard(isinstance(loop, ast.For) and not loop.orelse and loop.iter.id == "data")
    info = contract([create, returned], "role_output={}\nreturn role_output")
    info.update(contract(loop.body[:1], "role_keys=self.role_split(role_key)", key=loop.target.id))
    guard(
        len(set(info.values()) | {"self", "data"}) == len(info) + 2
        and roles["error"] not in {"self", "Exception"}
    )
    splitter = table[info["split"]]
    function(splitter, "self, key")
    roles = contract(
        body(splitter),
        """
        role_k=key.replace(" ","")
        role_items=[]
        role_count=-2
        for role_piece in self.role_regex.split(role_k):
            if role_piece:
                role_items.append(role_piece)
                role_count+=len(role_piece)+2
        if len(role_k)!=role_count:
            raise Exception(f"invalid format from key {key}")
        return role_items
    """,
        **roles,
    )
    guard(
        len(
            {roles[k] for k in ("k", "items", "count", "piece")}
            | {"self", "key", "len", "Exception"}
        )
        == 8
    )
    prop = table[names["property"]]
    guard(ast.unparse(one(prop.decorator_list)) == "property" and ast.unparse(prop.args) == "self")
    guard(not prop.returns and not prop.type_params)
    contract(
        body(prop),
        """
        if self.role_valid is None:
            raise ValueError(ANY_CONSTANT)
        if self.role_valid is False:
            raise ValueError(ANY_CONSTANT)
        return self.role_result
    """,
        **roles,
    )
    setter = one(f for f in fns if f not in {init, validate, construct, splitter, prop})
    function(setter, "self, dtc, key, value, full_keys")
    guard(
        any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == setter.name
            for n in ast.walk(loop)
        )
    )
    # Descriptor collision, shadowed builtins or an alternate write invalidate the path.
    attrs = {roles[k] for k in ("data", "result", "errors", "valid", "regex")}
    guard(len(attrs) == 5 and attrs.isdisjoint(table) and SPECIAL.isdisjoint(attrs))
    owner = cls.name.lstrip("_")
    keys = {("_" + owner + k if private(k) and owner else k) for k in attrs}
    guard(
        len(keys) == 5
        and keys.isdisjoint(table)
        and not any(private(roles[k]) for k in ("regex", "valid", "errors", "data"))
    )
    guard(not any(private(k) for k in table))
    protected = {"property", "ValueError", "len", "Exception", "re"}
    guard(protected.isdisjoint(table | dict.fromkeys(attrs)) and cls.name not in protected)
    rev.check_writes(set(table) | {cls.name, "property", roles["regex"]})
    failure = body(splitter)[-2].body[0]
    handler = body(validate)[1].handlers[0]
    return dict(
        **facts,
        provider=src + "::" + cls.name + "." + setter.name,
        failure=site(src, failure),
        handler=site(src, handler),
        sites=[
            site(path, setup),
            site(path, test),
            *[list(v) for v in binding.links],
            *[
                site(src, n)
                for n in [
                    init,
                    validate,
                    loop.body[0],
                    splitter,
                    failure,
                    handler,
                    body(validate)[-1],
                    prop,
                    setter,
                ]
            ],
        ],
        reason="First key fails the split length check. Exception is caught before the setter."
        if facts["fails"]
        else "First key can reach the setter before any later failure.",
    )
