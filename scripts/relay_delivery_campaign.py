"""Predeclared source-only controls. No production or recommendation inputs."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

from codeimpact.real_evaluate import blob_hash

# First six dimensions vary method, statement, commit, allocation, fixture and hazard.
# Reserve independent hazards as well as different source layouts for final measurement.
COMMON = ("valid", "unused", "dynamic", "override", "wrong-app", "disabled")
DEVELOP = ("late", "shadow", "async", "early", "split", "duplicate", "unrelated")
RESERVED = ("deferred", "trapped", "generator", "alias", "branch", "decorated", "mutable")


def capture(files):
    """Synthetic complete Python tree for this source-only experiment."""
    rows = []
    for path, text in sorted(files.items()):
        raw = text.encode()
        rows.append(dict(path=path, mode="100644", type="blob", sha=blob_hash(raw), size=len(raw)))
    root = {k: v for k, v in files.items() if "/" not in k}
    return dict(texts=root, tree=dict(tree=rows, truncated=False))


def programs(holdout):
    hazards = COMMON + (RESERVED if holdout else DEVELOP)
    for method, style, delayed, wrap, fixture, fault in itertools.product(
        ("get", "post", "put"), range(3), range(2), range(3), ("fixture", "yield_fixture"), hazards
    ):
        config = "options" if holdout else "cfg"
        lib = "delayed" if holdout else "gateway"
        target = "trace" if holdout else "audit"
        p = f"src/{lib}/__init__.py"
        setup = f"""import pytest
import pyramid.testing
@pytest.{fixture}
def {config}():
    builder = pyramid.testing.setUp(autocommit=False)
    builder.include('{lib}')
    yield builder
    pyramid.testing.tearDown()
"""
        if fault == "disabled":
            setup = setup.replace(f"    builder.include('{lib}')\n", "")
        if fault == "late":
            setup = setup.replace(f"    builder.include('{lib}')\n", "")
            setup += f"    builder.include('{lib}')\n"
        if fault == "split":
            setup = setup.replace("yield builder", "yield other")
        app = "server" if wrap != 1 else "client"
        allocate = f"{app} = {config}.make_wsgi_app()"
        attach = f"client = webtest.TestApp({app})"
        if wrap == 2:
            attach = f"client = webtest.TestApp({config}.make_wsgi_app())"
            allocate = ""
        if fault == "wrong-app":
            attach = "client = webtest.TestApp(other)"
        if fault == "alias":
            attach += "\n    client = foreign"
        if fault == "override":
            allocate = f"{config}.set_execution_policy(None)\n    " + allocate
        if fault == "early":
            allocate = f"{config}.commit()\n    " + allocate
        if fault == "shadow":
            allocate = "webtest = fake\n    " + allocate
        if fault == "mutable":
            attach += "\n    client.app = foreign"
        if fault == "branch":
            attach = "if enabled:\n        " + attach
        path = "route" if fault == "dynamic" else ("'/v2/check'" if holdout else "'/'")
        call = f"client.{method}({path})"
        if fault == "unused":
            call = f"client.{method}"
        if fault == "trapped":
            call = "False and " + call
        request = ("result = ", "", "with pytest.raises(Exception):\n        ")[style] + call
        test = f"""import webtest
import pytest

def test_request({config}):
    {allocate}
    {attach}
    {request}
"""
        register = f"provider.set_execution_policy({target}())"
        if fault == "duplicate":
            register += "\n    " + register
        if delayed:
            register = (
                f"def install():\n        {register}\n"
                "    provider.action(None, install, order=PHASE1_CONFIG)"
            )
        if fault == "deferred":
            register = f"def pending():\n        {register}"
        if fault == "decorated":
            test = test.replace("def test", "@pytest.mark.skip\ndef test")
        op = "router.inspect(env, 1)"
        policy = f"""from pyramid.config import PHASE1_CONFIG

def {target}():
    def callback(env, router):
        {op}
        return router(env)
    return callback

def includeme(provider):
    {register}
"""
        if fault == "async":
            policy = policy.replace("def callback", "async def callback")
        if fault == "generator":
            policy = policy.replace("return router", "yield router")
        base = {"cases/conftest.py": setup, "cases/test_site.py": test, p: policy}
        change = policy.replace(op, op[:-2] + "2)")
        if fault == "unrelated":
            change = policy + "\nunrelated = True\n"
        yield base, {**base, p: change}, "cases/test_site.py::test_request", fault == "valid"


def run(holdout, inventory=False):
    stream = hashlib.sha256()
    distinct = set()
    total = admitted = failures = 0
    for base, head, test, yes in programs(holdout):
        identity = hashlib.sha256(json.dumps([base, head, test], sort_keys=True).encode()).digest()
        if identity in distinct:
            raise ValueError("Repeated source pair")
        distinct.add(identity)
        stream.update(identity + bytes([yes]))
        total += 1
        admitted += int(yes)
        if not inventory:
            from scripts.relay_delivery import study

            settings = dict(base=capture(base), head=capture(head))
            actual = study(base, head, [test], settings=settings)
            if set(actual) != ({test} if yes else set()):
                if failures < 5:
                    print(f"mismatch at {total}, expected {yes}")
                failures += 1
    result = dict(
        phase="holdout" if holdout else "development",
        pairs=total,
        positive=admitted,
        negative=total - admitted,
        sha256=stream.hexdigest(),
    )
    if not inventory:
        result["mismatches"] = failures
    print(json.dumps(result, sort_keys=True))
    if failures:
        raise ValueError("Delivery campaign failed")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--inventory", action="store_true")
    args = parser.parse_args()
    print("generator", hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    run(args.holdout, args.inventory)
