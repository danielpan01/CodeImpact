"""Source-only framework controls. None of the captured code is imported."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.relay_delivery import study  # noqa: E402
from scripts.relay_delivery_campaign import capture, programs  # noqa: E402
from scripts.relay_delivery_check import verify  # noqa: E402

SOURCE = Path("datasets/compass-fresh-v1/screen")
PYRAMID = "tests/test_it.py::test_raising_RetryableException_is_caught"
DJANGO = (
    "tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_invalid_token_failing_jwt_auth"
)
PACKAGE = "src/pyramid_retry/__init__.py"
MIXIN = "jwt_auth/mixins.py"


def source(key):
    from scripts.operation_arms import captured

    doc = json.loads((SOURCE / f"compass_{key}.json").read_bytes())
    sides = ("base", "head")
    b, h = [doc["inputs"][k]["files"] for k in sides]
    runner = {k: captured(doc["inputs"][k]["files"], doc, k) for k in sides}
    tests = doc["discovery"]["base"]["discovered_ids"]
    return b, h, runner, tests


@pytest.mark.parametrize(
    "key,adapter,path,spans,n",
    [
        ("032", "pyramid", PACKAGE, [[85, 92], [84, 105]], 10),
        ("076", "django", "jwt_auth/utils.py", [[45, 51], [49, 55]], 3),
    ],
)
def test_bilateral_frozen_requests(key, adapter, path, spans, n):
    b, h, s, tests = source(key)
    r = study(b, h, tests, settings=s)
    assert len(r) == n
    assert study(dict(reversed(b.items())), h, tests[::-1], settings=s, adapters=[adapter]) == r
    assert not study(b, h, tests, settings=s, adapters=[])
    for sid, proof in r.items():
        assert proof["test"] == sid
        assert proof["conditions"] and proof["adapter"] == adapter
        assert verify(b, h, s, json.loads(json.dumps(proof))) is True
        for side, span in zip(("base", "head"), spans, strict=True):
            sites = proof[side]["path"]
            assert sites[0]["owner"] == sid
            assert sites[-1]["owner"].startswith(path + "::")
            assert sites[-1]["span"][::2] == span


@pytest.mark.parametrize(
    "path,before,after",
    [
        ("tests/conftest.py", "yield config", "yield other"),
        ("tests/conftest.py", "config.include", "other.include"),
        ("tests/conftest.py", "yield config", "config.commit()\n    yield config"),
        ("tests/conftest.py", "autocommit=False", "autocommit=True"),
        ("tests/conftest.py", "config.include('pyramid_retry')", "config.include(target)"),
        ("tests/test_it.py", "webtest.TestApp(app)", "webtest.TestApp(other)"),
        ("tests/test_it.py", "app.get('/')", "app.get"),
        ("tests/test_it.py", "app.get('/')", "app.get(route)"),
        ("tests/test_it.py", "app.get('/')", "False and app.get('/')"),
        ("tests/test_it.py", "app.get('/')", "app.get('/', extra_environ=env)"),
        (
            "tests/test_it.py",
            "app = config.make_wsgi_app()",
            "return\n    app = config.make_wsgi_app()",
        ),
        (
            "tests/test_it.py",
            "app = config.make_wsgi_app()",
            "config = other\n    app = config.make_wsgi_app()",
        ),
        (
            "tests/test_it.py",
            "app = config.make_wsgi_app()",
            "config.add_tween(block)\n    app = config.make_wsgi_app()",
        ),
        (PACKAGE, "config.set_execution_policy(policy)", "config.set_execution_policy(None)"),
        (PACKAGE, "config.set_execution_policy(policy)", "other.set_execution_policy(policy)"),
        (
            PACKAGE,
            "config.set_execution_policy(policy)",
            "if enabled: config.set_execution_policy(policy)",
        ),
        (PACKAGE, "config.action(None, register", "config.action(None, other"),
        (PACKAGE, "return retry_policy", "return other"),
        (PACKAGE, "def retry_policy", "async def retry_policy"),
        (PACKAGE, "def retry_policy", "@disabled\n    def retry_policy"),
        (PACKAGE, "request_ctx = router.request_context(environ)", "return None"),
        (PACKAGE, "request = request_ctx.begin()", "request = request_ctx.cancel()"),
        (PACKAGE, "assert attempts > 0", "assert False"),
        (PACKAGE, "PHASE1_CONFIG)", "UNKNOWN)"),
        (
            PACKAGE,
            "config.set_execution_policy(policy)",
            "config.set_execution_policy(policy)\n        config.set_execution_policy(policy)",
        ),
    ],
)
def test_pyramid_registration_is_not_delivery(path, before, after):
    changed("032", PYRAMID, path, before, after)


def changed(key, sid, path, before, after):
    b, h, _, _ = source(key)
    # A new authenticated head. Rejection must come from source analysis.
    h[path] = h[path].replace(before, after, 1)
    b[path] = b[path].replace(before, after, 1)
    assert after in h[path]
    s = dict(base=capture(b), head=capture(h))
    assert not study(b, h, [sid], settings=s)


@pytest.mark.parametrize(
    "path,before,after",
    [
        ("tests/urls.py", "^jwt/$", "^other/$"),
        ("tests/urls.py", "^auth-token/$", "^jwt/$"),
        ("tests/urls.py", "^auth-token/$", "^.+/$"),
        ("tests/urls.py", "MockView.as_view()", "Other.as_view()"),
        ("tests/settings.py", "'tests.urls'", "'tests.alternate'"),
        ("tests/settings.py", "DEBUG = False", "JWT_DECODE_HANDLER = None\nDEBUG = False"),
        ("tests/settings.py", "DEBUG = False", "JWT_AUTH_HEADER_PREFIX = 'JWT'\nDEBUG = False"),
        ("tests/settings.py", "'django.middleware.common.CommonMiddleware'", "'custom.MayReject'"),
        ("tests/conftest.py", "if not settings.configured", "if active"),
        ("tests/views.py", "def post", "def get"),
        ("tests/views.py", "def post", "async def post"),
        ("tests/views.py", "def post", "def dispatch(self, request): return None\n    def post"),
        ("tests/views.py", "JSONWebTokenAuthMixin, View", "View, JSONWebTokenAuthMixin"),
        ("tests/test_mixins.py", "self.client = Client()", "self.client = Other()"),
        ("tests/test_mixins.py", "'Bearer abc123'", "'Digest abc123'"),
        ("tests/test_mixins.py", "'Bearer abc123'", "'Bearer abc def'"),
        ("tests/test_mixins.py", "'Bearer abc123'", "'Bearer'"),
        ("tests/test_mixins.py", "'Bearer abc123'", "''"),
        ("tests/test_mixins.py", "'Bearer abc123'", "header()"),
        (
            "tests/test_mixins.py",
            "'Bearer abc123'",
            "'Bearer abc123'\n        self.client = intercepted",
        ),
        ("jwt_auth/settings.py", "'jwt_auth.utils.jwt_decode_handler'", "'jwt_auth.utils.other'"),
        ("jwt_auth/settings.py", "'Bearer'", "'JWT'"),
        (MIXIN, "self.authenticate(request)", "self.other(request)"),
        (MIXIN, "len(auth) > 2", "len(auth) >= 2"),
        (MIXIN, "auth[1])", "auth[3])"),
        (MIXIN, "payload = jwt_decode_handler", "return\n            payload = jwt_decode_handler"),
        ("jwt_auth/utils.py", "return getattr(module, class_name)", "return unrelated"),
        ("jwt_auth/utils.py", "'HTTP_AUTHORIZATION'", "'HTTP_TOKEN'"),
        ("jwt_auth/utils.py", "return jwt.decode(", "return None\n    return jwt.decode("),
    ],
)
def test_django_exact_request(path, before, after):
    changed("076", DJANGO, path, before, after)


@pytest.mark.parametrize("key,sid", [("032", PYRAMID), ("076", DJANGO)])
def test_no_silent_repair_or_detached_claim(key, sid):
    b, h, s, _ = source(key)
    r = study(b, h, [sid], settings=s)[sid]
    assert study(b, h, [sid], settings=dict(base=capture(b), head=capture(h)))
    assert not study(b, b, [sid], settings=dict(base=s["base"], head=s["base"]))
    assert not study(b, h, [sid])
    assert not study(b, h, [sid], settings=dict(base=s["base"], head=None))
    assert not study({**b, "new.py": ""}, h, [sid], settings=s)
    assert not study(b, h, [sid], settings=dict(base=s["base"], head=s["base"]))
    assert not verify(h, b, s, r)
    for path, value in [
        (["adapter"], "other"),
        (["test"], sid + "x"),
        (["conditions"], []),
        (["inputs", 0], "bad"),
        (["head", "method"], "BAD"),
        (["head", "route"], "/bad"),
        (["base", "path", 0, "span", 0], False),
        (["base", "path", -1, "owner"], sid),
        (["head", "path", -1, "syntax"], "bad"),
        (["base", "path", -1, "phase"], "startup"),
        (["head", "path"], r["head"]["path"][1:]),
    ]:
        changed = deepcopy(r)
        field = changed
        for key in path[:-1]:
            field = field[key]
        field[path[-1]] = value
        assert not verify(b, h, s, changed)
    assert not verify(b, h, s, {**r, "extra": "unsupported"})
    assert not verify(b, h, s, {})


def test_application_limits_and_declined_checker(monkeypatch):
    from scripts import relay_delivery_check

    b, h, sid, _ = next(programs(False))
    s = dict(base=capture(b), head=capture(h))
    assert study(b, h, [sid], settings=s)
    b["extra.py"] = "(" * 500
    assert not study(b, h, [sid], settings=dict(base=capture(b), head=s["head"]))
    b.pop("extra.py")
    assert not study(b, h, [sid] + [f"test.py::test_{i}" for i in range(256)], settings=s)
    monkeypatch.setattr(relay_delivery_check, "verify", lambda *a: False)
    assert not study(b, h, [sid], settings=s)


@pytest.mark.parametrize(
    "path,before,after",
    [
        (MIXIN, "return (user, auth[1])", "yield (user, auth[1])"),
        (MIXIN, "return (user, auth[1])", "jwt_decode_handler = other\n        return None"),
        (MIXIN, "import jwt", "import jwt\nlen = lambda v: 1"),
        (MIXIN, "import jwt", "import jwt\nshadow = patch()"),
        ("jwt_auth/__init__.py", "__title__ = 'jwt_auth'", "settings = replacement()"),
        ("jwt_auth/utils.py", "import jwt", "import jwt\ngetattr = lambda *args: other"),
        ("jwt_auth/settings.py", "import datetime", "import datetime\ngetattr = lambda *a: None"),
        ("jwt_auth/compat.py", "# flake8: noqa", "smart_text = lambda v: 'bad'"),
        ("tests/__init__.py", "", "def setup_module(): raise RuntimeError()"),
    ],
)
def test_second_pass_binding_veto(path, before, after):
    changed("076", DJANGO, path, before, after)


@pytest.mark.parametrize(
    "key, sid, path, before, after",
    [
        ("076", DJANGO, "tests/test_mixins.py", "'Bearer abc123'", "'Bearer secret third'"),
        ("032", PYRAMID, "tests/test_it.py", "webtest.TestApp(app)", "webtest.TestApp(other)"),
    ],
)
def test_corrupted_producer_bypasses_guard(monkeypatch, key, sid, path, before, after):
    from scripts import relay_delivery

    monkeypatch.setattr(relay_delivery, "dispatch", lambda route: None)
    b, h, _, _ = source(key)
    for f in (b, h):
        f[path] = f[path].replace(before, after, 1)
    failures = {}
    assert not study(
        b, h, [sid], settings=dict(base=capture(b), head=capture(h)), failures=failures
    )
    assert failures == {sid: "checker declined"}


def test_relocated_package_and_alternate_scheme():
    base, head, _, _ = source("076")

    def rename(files):
        def change(text):
            for name, alt in [
                ("jwt_auth", "guard"),
                ("JWT_DECODE_HANDLER", "CREDENTIALS"),
                ("Bearer", "Proof"),
                ("/jwt/", "/inbox/"),
                ("^jwt/", "^inbox/"),
                ("def post", "def put"),
                (".post(", ".put("),
                ("MockView", "Inbox"),
                ("jwt_decode_handler", "identify"),
            ]:
                text = text.replace(name, alt)
            return text

        return {change(p): change(text) for p, text in files.items()}

    b, h = rename(base), rename(head)
    sid = DJANGO.replace("jwt_auth", "guard")
    proof = study(b, h, [sid], settings=dict(base=capture(b), head=capture(h)))[sid]
    assert proof["head"]["method"] == "put"
    assert proof["head"]["route"] == "/inbox/"
    assert proof["base"]["path"][-1]["owner"] == "guard/utils.py::identify"


def test_nested_registration_still_needs_invocation():
    b, h, sid, _ = next(programs(False))
    for f in (b, h):
        p = "src/gateway/__init__.py"
        f[p] = f[p].replace(
            "    provider.set_execution_policy(audit())",
            """    def pending():
        def install():
            provider.set_execution_policy(audit())
        provider.action(None, install, order=PHASE1_CONFIG)""",
        )
    assert not study(b, h, [sid], settings=dict(base=capture(b), head=capture(h)))


@pytest.mark.parametrize(
    "path,before,after",
    [
        (MIXIN, "auth_header_prefix", "auth"),
        (MIXIN, "auth_header_prefix", "request"),
        ("jwt_auth/utils.py", "module_path, class_name", "module_path, module_path"),
        (
            "jwt_auth/utils.py",
            "module = importlib.import_module(module_path)\n"
            "        return getattr(module, class_name)",
            "class_name = importlib.import_module(module_path)\n"
            "        return getattr(class_name, class_name)",
        ),
        ("jwt_auth/utils.py", "settings.JWT_VERIFY,", "settings.MISSING,"),
    ],
)
def test_configuration_locals_are_distinct(path, before, after):
    b, h, _, _ = source("076")
    for f in (b, h):
        assert before in f[path]
        f[path] = f[path].replace(before, after)
    assert not study(b, h, [DJANGO], settings=dict(base=capture(b), head=capture(h)))


@pytest.mark.parametrize(
    "before,after",
    [
        ("request_ctx", "router"),
        ("request_ctx", "environ"),
        ("request = request_ctx.begin()", "router = request_ctx.begin()"),
    ],
)
def test_policy_receiver_and_context_identity(before, after):
    b, h, _, _ = source("032")
    for f in (b, h):
        f[PACKAGE] = f[PACKAGE].replace(before, after)
    assert not study(b, h, [PYRAMID], settings=dict(base=capture(b), head=capture(h)))
