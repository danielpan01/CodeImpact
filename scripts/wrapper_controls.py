"""Paired source-only controls for a public memoizing decorator factory."""

from codeimpact.models import AnalysisRequest

INIT = "memo/__init__.py"
LIB = "memo/tools.py"
CLIENT = "test_memo.py"
TEST = CLIENT + "::test_call"
FACTORY = LIB + "::remember"
EXPORT = "from .tools import remember\n"
OLD = """import functools

def token(*args, **kwargs):
    return args

def remember(cache, key=token, lock=None):
    def decorate(func):
        if cache is None:
            def invoke(*args, **kwargs):
                return func(*args, **kwargs)
        elif lock is None:
            def invoke(*args, **kwargs):
                k = key(*args, **kwargs)
                if k not in cache:
                    cache[k] = func(*args, **kwargs)
                return cache[k]
        else:
            def invoke(*args, **kwargs):
                k = key(*args, **kwargs)
                try:
                    with lock:
                        return cache[k]
                except KeyError:
                    pass
                v = func(*args, **kwargs)
                try:
                    with lock:
                        cache[k] = v
                except ValueError:
                    pass
                return v
        return functools.update_wrapper(invoke, func)
    return decorate
"""
NEW = OLD.replace("cache[k] = v", "return cache.setdefault(k, v)").replace(
    "    pass\n                return v", "    return v"
)
CALL = """import memo as api

def identity(value):
    return value

def test_call():
    class Gate:
        count = 0
        def __enter__(self):
            Gate.count += 1
        def __exit__(self, *exc):
            pass
    store = {}
    run = api.remember(store, lock=Gate())(identity)
    assert run(3) == 3
"""
INVOKE = "    assert run(3) == 3\n"
LOCKED = "store, lock=Gate()"
CACHE_ID = "cachetools_locked"
PREFIX = "tests/test_wrapper.py::"
LOCKS = [
    PREFIX + "CacheWrapperTest.test_zero_size_cache_decorator_lock",
    PREFIX + "DecoratorTestMixin.test_decorator_lock",
]
BYPASSES = [sid.removesuffix("_lock") for sid in LOCKS]


def examples():
    cases = {}

    def add(name, test=CALL, label="uncertain", *, init=EXPORT, base=None, head=None):
        common = {INIT: init, CLIENT: test}
        q = AnalysisRequest(
            label=name,
            base={"files": {**common, LIB: OLD, **(base or {})}},
            head={"files": {**common, LIB: NEW, **(head or {})}},
        )
        cases[name] = (q, {TEST: label})

    add("miss", label="affected")
    add("hit", CALL + INVOKE, "affected")
    add("second_key", CALL + INVOKE.replace("3", "4") + INVOKE, "affected")
    add(
        "named",
        CALL.replace("import memo as api", "from memo import saved as fn").replace(
            "api.remember", "fn"
        ),
        "affected",
        init=EXPORT.replace("remember", "remember as saved"),
    )
    add("unlocked", CALL.replace(LOCKED, "store"), "unaffected")
    add("disabled", CALL.replace(LOCKED, "None, lock=Gate()"), "unaffected")
    add("created_only", CALL.replace(INVOKE, ""), "unaffected")
    add("reassigned", CALL.replace(INVOKE, "    run = identity\n" + INVOKE))
    add("escaped", CALL.replace(INVOKE, "    take(run)\n" + INVOKE))
    add("setup", CALL + "def setup_module(): configure()\n")
    add("skip", CALL.replace(INVOKE, "    if False:\n    " + INVOKE), "unaffected")
    add("changed_contents", CALL.replace(INVOKE, "    store[(3,)] = 5\n" + INVOKE))
    add("mutated_lock", CALL.replace("            pass", "            return True"))
    add("opaque", CALL.replace("def identity", "@unknown\ndef identity"))
    add("contents", CALL.replace("store = {}", "store = lookup()"))
    add("prefilled", CALL.replace("{}", "{(3,): 3}"), "unaffected")
    add("unsafe_lock", CALL.replace("Gate.count += 1", "mutate()"))
    add("input", CALL.replace("run(3)", "run(value)"))
    add("lock", CALL.replace("lock=Gate()", "lock=choose()"))
    add("callback", CALL.replace("return value", "return other(value)"))
    add("factory_decorator", head={LIB: NEW.replace("def remember", "@opaque\ndef remember")})
    add("factory_rebound", init=EXPORT + "remember = other\n")
    add("package_hook", init=EXPORT + "configure()\n")
    add("wildcard", CALL + "from unknown import *\n")
    add("shadow", CALL.replace("test_call()", "test_call(api)"))
    add("other_key", CALL.replace(LOCKED, "store, key=other, lock=Gate()"))
    add("stdlib_shadow", base={"functools.py": "pass\n"}, head={"functools.py": "pass\n"})
    add("wrong_return", head={LIB: NEW.replace("return decorate", "return identity")})
    add("wrong_cache", head={LIB: NEW.replace("cache.setdefault", "another.setdefault")})
    add("base_only", head={LIB: NEW.replace("with lock:", "with another:")})
    add("head_only", base={LIB: OLD.replace("with lock:", "with another:")})
    add("no_invocation_head", head={CLIENT: CALL.replace(INVOKE, "")})
    add(
        "unrelated",
        base={LIB: OLD},
        head={LIB: OLD.replace("return func(*args, **kwargs)", "return None")},
        label="unaffected",
    )
    other = CALL + "    assert companion() == 1\n\ndef companion(): return 1\n"
    add("independent", other, "affected", head={CLIENT: other.replace("return 1", "return 2")})
    return cases
