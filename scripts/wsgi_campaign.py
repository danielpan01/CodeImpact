"""Deterministic, authored regression products, with separate reserved inputs."""

import argparse
import json
import sys
from itertools import product

from codeimpact.real_evaluate import require
from scripts import phase_manifest, wsgi_delivery
from scripts.compass_fresh import exclusive
from scripts.evaluate_wsgi import DATA, ROOT, sha
from scripts.operation_record import digest
from scripts.relay_delivery_campaign import capture
from scripts.scope_study import serialize

FREEZE = DATA / "freeze.json"
FIRST = DATA / "reserved.json"


def manifest():
    files, packages = phase_manifest.closure(
        ROOT, ["scripts.wsgi_campaign", "scripts.benchmark_wsgi"]
    )
    for folder, name in (
        (DATA, "PLAN.md"),
        (DATA, "receipt.json"),
        (ROOT / "datasets/relay-v1", "receipt.json"),
        (ROOT / "datasets/relay-fresh-v1", "receipt.json"),
        (ROOT / "tests", "test_wsgi_delivery.py"),
    ):
        files[str((folder / name).relative_to(ROOT))] = phase_manifest.pin(
            (folder / name).read_bytes()
        )
    return dict(files=files, packages=packages, python=list(sys.version_info[:2]))


def programs(reserved):
    """Independent names, folder depths and hazards, no target project snippets."""
    package, app, envelope, folder, test = (
        ("hangar", "ArrivalBoard", "Notice", "specs/regional", "test_terminal")
        if reserved
        else ("studio", "Gallery", "Ticket", "checks", "test_exhibit")
    )
    faults = ("valid", "bypass", "other", "exit", "method", "no-send", "asymmetric", "leak") + (
        ("lazy", "late", "dynamic", "branch")
        if reserved
        else ("raising", "inherit", "replacement", "repeated")
    )
    api = f"src/{package}/service.py"
    path = f"{folder}/test_port.py"
    for layout, delegate, send, alias, fault in product(
        ("local", "inline", "sibling", "root"),
        (False, True),
        ("get", "post", "params"),
        (False, True),
        faults,
    ):
        if fault == "no-send" and send != "get":
            continue
        implementation = f"""class {envelope}:
    def __init__(self, info):
        self.kind=info.get('REQUEST_METHOD')
        self.item=info.get('HTTP_ONE')

class Bystander:
    def __call__(self, packet, respond):
        return []

class {app}:
    def __call__(self, packet, respond):
"""
        if delegate:
            implementation += "        return self.issue(packet)\n    def issue(self, packet):\n"
        target = f"return {envelope}(packet)"
        implementation += "        " + target + "\n"
        changes = {
            "exit": "return []",
            "raising": "raise RuntimeError",
            "lazy": "yield from ()",
            "branch": "if packet['PATH_INFO']=='/item': return []",
            "bypass": "if packet['REQUEST_METHOD']=='"
            + ("GET" if send == "get" else "POST")
            + "': return []",
        }
        if fault in changes:
            implementation = implementation.replace(target, changes[fault] + "\n        " + target)
        if fault == "inherit":
            implementation = implementation.replace(f"class {app}:", f"class {app}(Bystander):")
        if fault == "dynamic":
            implementation += "    def __getattr__(self, name): return something\n"
        if fault == "replacement":
            implementation += "    def __init__(self): self.__call__ = None\n"
        if fault == "repeated":
            implementation = implementation.replace(
                "self.item=", "self.item=None\n        self.item="
            )
        selected = "Bystander" if fault == "other" else app
        imports = f"from {package} import {selected} as Service\n"
        imports += (
            "import webtest as net\n" if reserved else "from webtest import TestApp as Driver\n"
        )
        client = "net.TestApp" if reserved else "Driver"
        binding = "Service()"
        if alias:
            imports += "origin=Service()\nendpoint=origin\n"
            binding = "endpoint"
        create = f"{client}({binding})"
        files = {
            api: implementation,
            f"src/{package}/__init__.py": f"from .service import {app}, Bystander\n",
        }
        if layout == "local":
            files[path] = imports + f"def {test}():\n    agent={create}\n"
        else:
            provider = {"inline": path, "sibling": folder + "/conftest.py", "root": "conftest.py"}[
                layout
            ]
            files[provider] = (
                imports
                + "import pytest\n@pytest.fixture()\ndef agent():\n    created="
                + create
                + "\n    return created\n"
            )
            files[path] = files.get(path, "") + f"def {test}(agent):\n"
        call = {
            "get": "get('/item')",
            "post": "post('/item', {'page':'1'})",
            "params": "post('/item', params={'page':'2'})",
        }[send]
        files[path] += "    active=agent\n"
        if fault == "method":
            files[path] += "    active.get = substitute\n"
        if fault == "leak":
            files[path] += "    unknown(active)\n"
        files[path] += "    active." + call + "\n" if fault != "no-send" else "    return active\n"
        if fault == "late":
            files[path] += "    agent=active\n    yield active\n"
        new = implementation.replace("HTTP_ONE", "HTTP_TWO")
        if fault == "asymmetric":
            new = new.replace(target, "return []")
        yield files, files | {api: new}, path + "::" + test, fault


def run(reserved, reverse):
    inventory = set()
    results = []
    failures = []
    for a, b, test, fault in programs(reserved):
        key = digest([a, b, test])
        require(key not in inventory, "Repeated control")
        inventory.add(key)
        if reverse:
            a, b = (dict(reversed(x.items())) for x in (a, b))
        cfg = dict(base=capture(a), head=capture(b))
        proposed = wsgi_delivery.study(a, b, [test], cfg)
        if set(proposed) != ({test} if fault == "valid" else set()):
            failures.append(dict(source=key, hazard=fault, selected=sorted(proposed)))
        results.append([key, fault, digest(proposed)])
    return dict(
        total=len(results),
        positive=sum(x[1] == "valid" for x in results),
        digest=digest(results),
        failures=failures,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["development", "freeze", "first", "verify"])
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    if args.mode != "development":
        raw = serialize(manifest())
        if args.mode == "freeze":
            require(not FIRST.exists(), "Already observed")
            exclusive(FREEZE, raw)
            print(sha(raw))
            return
        require(raw == FREEZE.read_bytes(), "Implementation changed")
        if args.mode == "first":
            exclusive(DATA / "reserved.started", serialize(dict(freeze=sha(raw))))
        else:
            require(
                (DATA / "reserved.started").read_bytes() == serialize(dict(freeze=sha(raw))),
                "Detached run",
            )
    result = run(args.mode != "development", args.reverse)
    if args.mode in ("first", "verify"):
        require(serialize(manifest()) == raw, "Freeze drift")
        payload = serialize(result | dict(freeze=sha(raw)))
        if args.mode == "first":
            exclusive(FIRST, payload)
        else:
            require(FIRST.read_bytes() == payload, "Reserved results differ")
    print(json.dumps(result, sort_keys=True))
    require(not result["failures"], "Campaign disagreement")


if __name__ == "__main__":
    main()
