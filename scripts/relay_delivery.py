"""Append-only offline request evidence. Inputs have no case names, labels or scores."""

import ast
import re
import warnings
from itertools import islice

from scripts import relay_delivery_check, relay_delivery_django, relay_delivery_pyramid
from scripts.relay_delivery_syntax import (
    CONDITIONS,
    FAILURES,
    VERSION,
    Index,
    digest,
    eligible,
    need,
)

ADAPTERS = {"django": relay_delivery_django, "pyramid": relay_delivery_pyramid}
MARKERS = {
    "pyramid": ("make_wsgi_app", "set_execution_policy", "TestApp"),
    "django": ("DJANGO_SETTINGS_MODULE", "ROOT_URLCONF", "HTTP_AUTHORIZATION"),
}


def dispatch(route):
    need(route.method in route.allowed and re.fullmatch("/[a-zA-Z0-9_/-]*", route.route))
    need(len(route.route) <= 256 and "//" not in route.route)
    need(all(a == b for a, b in route.receivers))
    need(len({key for key, _ in route.endpoints}) == len(route.endpoints))
    need(dict(route.endpoints).get(route.route) is True)
    if route.adapter == "django":
        text = route.header
        need(type(text) is str and text.isascii() and len(text) <= 4096 and text.isprintable())
        prefix, _credential = text.split()
        need(prefix.lower() == route.scheme.lower())


def pair(left, right):
    need(
        (left.method, left.route, left.application)
        == (right.method, right.route, right.application)
    )
    need(ast.dump(left.sites[0][-1]) == ast.dump(right.sites[0][-1]))
    need([(k, o) for k, o, _ in left.sites] == [(k, o) for k, o, _ in right.sites])
    old, new = left.sites[-1][-1], right.sites[-1][-1]
    if isinstance(old, ast.Call) and isinstance(new, ast.Call):
        need(ast.dump(old.func) == ast.dump(new.func) and ast.dump(old) != ast.dump(new))
    else:
        if isinstance(new, ast.If):
            old, new = new, old
        # A newly protected region starts here. No arrival at the handler is implied.
        need(isinstance(old, ast.If) and isinstance(new, ast.Try) and new.handlers)
        need(ast.dump(old) == ast.dump(new.body[0]))


def study(base, head, tests, *, settings=None, adapters=("django", "pyramid"), failures=None):
    """Ask about eligible IDs. Prior cuts and incumbent ranks belong to the caller."""
    ids = list(islice(tests, 257))
    if not ids or len(ids) > 256 or not settings or max(len(base), len(head)) > 128:
        return {}
    if sum(len(v) for files in (base, head) for v in files.values()) > 1_500_000:
        return {}
    ids = sorted(set(ids))
    results = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for adapter in sorted(set(adapters)):
            if adapter not in ADAPTERS:
                raise ValueError("Unknown request adapter")
            if not all(
                any(m in source for source in files.values())
                for m in MARKERS[adapter]
                for files in (base, head)
            ):
                continue
            try:
                eligible(base, head, settings, adapter)
                sources = Index(base), Index(head)
                pins = [digest(v) for v in (base, head, settings)]
            except FAILURES:
                if failures is not None:
                    failures[adapter] = "unsupported source, layout or settings"
                continue
            for sid in ids:
                reason = "delivery chain incomplete"
                try:
                    left, right = (ADAPTERS[adapter].extract(x, sid) for x in sources)
                    reason = "request preconditions"
                    dispatch(left)
                    dispatch(right)
                    reason = "operation correspondence"
                    pair(left, right)
                    proof = dict(
                        version=VERSION,
                        adapter=adapter,
                        test=sid,
                        inputs=list(pins),
                        conditions=list(CONDITIONS[adapter]),
                        base=left.wire(),
                        head=right.wire(),
                    )
                    reason = "checker declined"
                    if relay_delivery_check.verify(base, head, settings, proof) is True:
                        results[sid] = proof
                        continue
                except FAILURES:
                    pass
                if failures is not None:
                    failures[sid] = reason
    return results
