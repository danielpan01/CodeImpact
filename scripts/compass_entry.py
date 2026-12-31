"""Conditional pytest entry-point delivery. No withdrawal authority or label inputs."""

import ast
import re
import tomllib
from pathlib import PurePosixPath

from scripts import operation_arms as arms
from scripts.operation_record import digest

CONDITIONS = [
    "installed exact distribution",
    "pytest default entry point loading",
    "no ambient plugins or overrides",
    "ordinary successful collection and setup",
]


def provider(files, settings):
    if not settings:
        return None
    texts = settings["texts"]
    raw = texts.get("pyproject.toml", "")
    if (
        not raw
        or len(raw) > 131072
        or len(files) > 128
        or {"pytest.ini", "setup.cfg", ".pytest.ini", "pytest.toml"} & texts.keys()
    ):
        return None
    doc = tomllib.loads(raw)
    if "pytest" in doc.get("tool", {}):
        return None
    points = doc["project"]["entry-points"]["pytest11"]
    if len(points) != 1:
        return None
    name, value = next(iter(points.items()))
    if not re.fullmatch(r"[A-Za-z_]\w*\.[A-Za-z_]\w*", value, re.ASCII):
        return None
    path = "src/" + value.replace(".", "/") + ".py"
    (config,) = [p for p in files if PurePosixPath(p).name == "conftest.py"]
    if path not in files or not re.fullmatch(
        r"""\s*pytest_plugins\s*=\s*(['"])pytester\1\s*""", files[config]
    ):
        return None
    tree = ast.parse(files[path])
    names = [
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and len(node.decorator_list) == 1
        and ast.unparse(node.decorator_list[0]) == "pytest.fixture"
    ]
    if not names:
        return None
    return dict(name=name, module=value, path=path, config=config, fixtures=sorted(names))


def project(files, info):
    return files | {info["config"]: f"pytest_plugins = ('pytester', '{info['module']}')\n"}


def route(record, info):
    routes = set()
    for side in arms.SIDES:
        for arrival in record[side]["arrivals"]:
            for _, _, symbol in arrival["chain"]:
                p, _, q = symbol.partition("::")
                if p == info["path"] and q.split(".")[0] in info["fixtures"]:
                    routes.add("factory" if "." in q else "fixture")
    return "factory" if "factory" in routes else "fixture" if routes else None


def study(base, head, inputs, *, failures=None):
    """Propose conditional additions. The second pass examines the original sources."""
    from scripts.compass_entry_check import verify

    arms.accept(inputs)
    todo = sorted(
        set(inputs["tests"])
        - set(inputs["direct"])
        - set(inputs["parent"])
        - set(inputs["withdrawn"])
    )
    if not todo or len(todo) > 256:
        return {}
    settings = inputs["settings"]
    try:
        info = provider(base, settings["base"])
        if info is None or info != provider(head, settings["head"]):
            return {}
    except (ValueError, KeyError, AttributeError, TypeError, RecursionError, SyntaxError):
        return {}
    if sum(len(text) for files in (base, head) for text in files.values()) > 1_500_000:
        return {}
    pair = project(base, info), project(head, info)
    records = {}
    for sid, row in arms.study(
        *pair, inputs, tests=todo, checks={"reach": lambda *_: None}
    ).items():
        proof = row["record"]
        if not proof or (channel := route(proof, info)) is None:
            if failures is not None:
                failures[sid] = row["open"] or [["entry", "no fixture transition"]]
            continue
        record = dict(
            version="entry-delivery-v1",
            test=sid,
            route=channel,
            provider=info,
            inputs=[digest(f) for f in (base, head, settings)],
            conditions=list(CONDITIONS),
            proof=proof,
        )
        if verify(base, head, inputs, sid, record) is True:
            records[sid] = record
        elif failures is not None:
            failures[sid] = [["entry", "source checker declined"]]
    return records
