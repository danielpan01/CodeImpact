"""Source-only dispatch controls using the relocated, pinned aioretry provider."""

from textwrap import indent

from codeimpact.models import AnalysisRequest
from scripts import policy_controls as old

CLIENT, TEST = old.CLIENT, old.TEST
BOUND = """class Worker:
    def decide(self, info):
        return True, 0.5

    @retry('decide')
    async def run(self):
        raise ValueError()

await Worker().run()"""
CONFIGURED = """def stop(info):
    return True, 1
def repeat(info):
    return False, 2

class Worker:
    def __init__(self, action):
        self.policy = action

    @retry('policy')
    async def run(self):
        raise RuntimeError()

alias = stop
left = Worker(alias)
right = Worker(repeat)
await left.run()"""
PARTIAL = """from functools import partial as bind

def choose(option, info):
    return True, 0.5

configured = bind(choose, 1)
"""
GUARD = """if sys.version_info >= (3, 10):
        await work()
    else:
        return"""


def test_body(source, prefix=""):
    return (
        old.HEADER
        + prefix
        + "\n@pytest.mark.asyncio\nasync def test_attempt():\n"
        + indent(source, "    ")
        + "\n"
    )


def delegation(policy=old.TUPLE, *, prefix="", action=old.FAIL, invoke="await work()"):
    return test_body(
        "await attempt()",
        prefix
        + policy
        + "\n\nasync def attempt():\n    @retry(decide)\n    async def work():\n"
        + "        "
        + action
        + "\n    "
        + invoke
        + "\n",
    )


def examples():
    template, _ = old.examples()["tuple"]
    cases = {}

    def add(name, text, label="uncertain", change=None, side=1):
        sources = [snapshot.files | {CLIENT: text} for snapshot in (template.base, template.head)]
        if change:
            path, before, after = change
            assert before in sources[side][path]
            sources[side][path] = sources[side][path].replace(before, after)
        cases[name] = (
            AnalysisRequest(label=name, base={"files": sources[0]}, head={"files": sources[1]}),
            {TEST: label},
        )

    add("bound", test_body(BOUND), "affected")
    add("left", test_body(CONFIGURED), "affected")
    add("right", test_body(CONFIGURED.replace("await left", "await right")), "affected")
    add("alias", old.client(old.TUPLE + "\ncallback = decide", binding="callback"), "affected")
    partial = old.client("", binding="configured", prefix=PARTIAL)
    add("partial", partial, "affected")
    add("partial_star", partial.replace(", 1)", ", *values)"))
    add("partial_duplicate", partial.replace(", 1)", ", 1, option=True)"))
    add("partial_shadow", partial.replace("@retry(", "configured = other\n    @retry("))
    add("shadow", test_body("retry = other\n" + BOUND))
    add("rebound", test_body(CONFIGURED.replace("await left", "left = right\nawait left")))
    add("override", test_body(BOUND.replace("class Worker:", "class Worker(Parent):")))
    add("missing", test_body(BOUND.replace("'decide'", "'missing'")))
    add("dynamic", test_body(BOUND.replace("'decide'", "lookup()")))
    add("mutated", test_body(CONFIGURED.replace("await left", "left.policy = right\nawait left")))
    add("setup", test_body(CONFIGURED.replace("self.policy =", "unknown()\n        self.policy =")))
    add("limit", test_body(CONFIGURED.replace("await left", "third = Worker(stop)\nawait left")))

    add("delegate", delegation(), "affected")
    add("async", delegation("async " + old.TUPLE), "affected")
    add(
        "custom",
        delegation("def decide(info):\n    return Decision()", prefix=old.CUSTOM),
        "affected",
    )
    add("arity", delegation(old.TUPLE.replace("info", "")), "affected")
    add("raises", delegation("def decide(info):\n    raise KeyError()"), "affected")
    add("short", delegation("def decide(info):\n    return (True,)"), "affected")
    add("success", delegation(action="return 1"), "unaffected")
    add("undriven", delegation(invoke="work()"), "unaffected")
    add("outer_undriven", delegation().replace("await attempt()", "attempt()"), "unaffected")
    guarded = delegation(prefix="import sys\n", invoke=GUARD)
    add("guard", guarded, "affected")
    add("unknown_guard", guarded.replace("sys.version_info", "version()"))
    add("unknown_failure", delegation(action="return await other()"))
    add("unknown_policy", delegation("def decide(info):\n    return unknown()"))
    add("too_deep", delegation().replace("await work()", "await proxy(work)"))
    add(
        "combined",
        delegation().replace("@retry(decide)", "callback = decide\n    @retry(callback)"),
        "affected",
    )
    add(
        "independent",
        delegation() + "    marker()\n\ndef marker(): return True\n",
        "affected",
        (CLIENT, "marker(): return True", "marker(): return False"),
    )
    for side in range(2):
        add(
            f"receiver_{side}",
            test_body(BOUND),
            change=(old.LIB, "getattr(self, target)", "getattr(other, target)"),
            side=side,
        )
        add(
            f"failure_{side}",
            delegation(),
            change=(old.LIB, "return await fn(", "return await unknown("),
            side=side,
        )
    return cases
