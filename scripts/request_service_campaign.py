"""Deterministic, authored regression products, with separate reserved inputs."""

import argparse
import json
import sys
from itertools import product

from codeimpact.real_evaluate import require
from scripts import phase_manifest, request_service
from scripts.compass_fresh import exclusive
from scripts.evaluate_request_service import DATA, ROOT
from scripts.evaluate_wsgi import sha
from scripts.operation_record import digest
from scripts.relay_delivery_campaign import capture
from scripts.scope_study import serialize

FREEZE = DATA / "freeze.json"
FIRST = DATA / "reserved.json"


def manifest():
    files, packages = phase_manifest.closure(
        ROOT, ["scripts.request_service_campaign", "scripts.benchmark_request_service"]
    )
    for folder, name in (
        (DATA, "PLAN.md"),
        (ROOT / "datasets/wsgi-delivery-v1", "receipt.json"),
        (ROOT / "datasets/wsgi-delivery-v1", "freeze.json"),
        (DATA, "receipt.json"),
        (ROOT / "datasets/relay-v1", "receipt.json"),
        (ROOT / "datasets/relay-fresh-v1", "receipt.json"),
        (ROOT / "tests", "test_request_service.py"),
    ):
        files[str((folder / name).relative_to(ROOT))] = phase_manifest.pin(
            (folder / name).read_bytes()
        )
    return dict(files=files, packages=packages, python=list(sys.version_info[:2]))


def programs(reserved):
    """Authored shapes with distinct domains, API spellings, hazards and layouts."""
    pkg, member, lookup, endpoint, folder, test = (
        ("quarry", "dispatch", "locate", "inspect_ore", "suite/remote", "test_shipment")
        if reserved
        else ("arboretum", "catalogue", "identify", "read_tree", "checks", "test_tree")
    )
    api = f"src/{pkg}/__init__.py"
    path = f"{folder}/test_client.py"
    faults = (
        "valid",
        "unrelated",
        "duplicate",
        "escaped",
        "cached",
        "rebound",
        "exit",
        "diverged",
    ) + (
        ("invalidation", "suspend", "replaced", "disconnect")
        if reserved
        else ("missing", "dynamic", "conditional", "shadow")
    )
    for layout, via, root, alias, fault in product(
        ("inline", "fixture", "adjacent", "ancestor"),
        (True, False),
        (True, False),
        (True, False),
        faults,
    ):
        registration = "active" if alias else "settings"
        owner = "ptr" if alias else "provide"
        provider = f"""from wired import ServiceRegistry as Inventory
from zope.interface import Interface
from pyramid.interfaces import IRequest as Current
class Key(Interface): pass
def provide(item):
    ledger=item.registry.getUtility(Key)
    rack=ledger.create_container()
    rack.set(item,Current)
    return rack
def {lookup}(entry):
    return entry.{member}.get(Current)
"""
        if alias:
            provider += "ptr=provide\n"
        provider += "def includeme(settings):\n"
        if alias:
            provider += "    active=settings\n"
        name = ("name=" if reserved else "") + repr(member)
        method = f"    {registration}.add_request_method({lookup})\n"
        cached = f"    {registration}.add_request_method({owner},{name},reify=True)\n"
        install = f"    {registration}.registry.registerUtility(Inventory(),Key)\n"
        provider += install + cached + method if reserved else method + cached + install
        if fault == "dynamic":
            provider = provider.replace(repr(member), "chosen")
        if fault == "duplicate":
            provider += cached
        if fault == "conditional":
            provider = provider.replace(cached, "    if state:\n    " + cached)
        if fault == "shadow":
            provider += "provide=None\n"
        if fault == "replaced":
            provider += install
        if reserved:
            imports = "import webtest as harness\nimport pyramid.testing as lab\n"
            ctor = "harness.TestApp(config.make_wsgi_app())"
            start = "lab.setUp()"
        else:
            imports = (
                "from webtest import TestApp as Runner\n"
                "from pyramid.testing import setUp as start\n"
            )
            ctor = "Runner(application)"
            start = "start()"
        request = "other" if fault == "unrelated" else "pointer" if alias else "incoming"
        read = f"{request}.{lookup}()" if via else f"{request}.{member}"
        prefix = {
            "cached": f"incoming.{member}=previous",
            "invalidation": f"del incoming.{member}",
            "exit": "return None",
            "escaped": "forward(incoming)",
            "rebound": "incoming=another",
            "suspend": "yield incoming",
        }.get(fault)
        source = imports + f"def {endpoint}(incoming):\n"
        if prefix:
            source += f"    {prefix}\n"
        if alias:
            source += "    pointer=incoming\n"
        source += f"    return {read}\n"
        hook = "set_root_factory" if root else "add_view"
        setup = f"    config={start}\n    config.include('{pkg}')\n    config.{hook}({endpoint})\n"
        if not reserved:
            setup += "    application=config.make_wsgi_app()\n"
        setup += f"    browser={ctor}\n"
        if fault == "disconnect":
            setup = setup.replace("config.make_wsgi_app", "foreign.make_wsgi_app")
        files = {api: provider, path: ""}
        if layout == "inline":
            files[path] = source + f"def {test}():\n" + setup
        else:
            origin = {
                "fixture": path,
                "adjacent": folder + "/conftest.py",
                "ancestor": "conftest.py",
            }[layout]
            files[origin] = (
                source
                + "import pytest\n@pytest.fixture\ndef connection():\n"
                + setup
                + "    return browser\n"
            )
            files[path] += f"def {test}(connection):\n    browser=connection\n"
        files[path] += "    return browser\n" if fault == "missing" else "    browser.get('/')\n"
        new = provider.replace("rack.set(", "rack.register_singleton(")
        if fault == "diverged":
            new = new.replace("rack.register_singleton(item", "rack.register_singleton(another")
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
        proposed = request_service.study(a, b, [test], cfg)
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
