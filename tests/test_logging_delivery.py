"""Source-only probes. Neither the fixtures nor the captured projects run."""

import ast
import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def tools(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


FILTER = """import inspect
import logging
class Origin(logging.Filter):
    def filter(self, packet):
        pos = OP
        return True

def send():
    channel = logging.getLogger("device")
    channel.setLevel("DEBUG")
    if len(channel.handlers) == 0:
        sink = logging.StreamHandler()
        channel.addHandler(sink)
        channel.addFilter(Origin())
    same = channel
    same.debug("reset")
"""
FORMAT = """from logging import Logger, StreamHandler, Formatter, INFO
from json import dumps
IGNORE = ("name","msg")
class Wire(Formatter):
    def encode(self, packet):
        pairs = []
        for tag, item in packet.__dict__.items():
            if tag not in IGNORE and not (hasattr(tag, 'startswith') and tag.startswith('_')):
                OP
        return pairs

    def format(self, packet):
        return self.encode(packet)

def send():
    channel = Logger("device", INFO)
    sink = StreamHandler()
    sink.setFormatter(Wire())
    channel.addHandler(sink)
    channel.info("reading", extra={"temperature": 12})
"""
TEST = """from machine import send as publish
trigger = publish
def test_sample():
    trigger()
"""
SID = "test_read.py::test_sample"


def sample(code=FILTER, *, test=TEST, change=None):
    from scripts.check_prism import authored_runner

    inputs = {}
    is_filter = "def filter(" in code
    owner = (
        ("Locator" if "class Locator" in code else "Origin") + ".filter"
        if is_filter
        else "Wire.encode"
    )
    edit = dict(status="modified", symbol="machine.py::" + owner, path="machine.py")
    for side, key in [("base", "before"), ("head", "after")]:
        op = (
            ("inspect.stack()[1:]" if side == "base" else "inspect.currentframe().f_back")
            if is_filter
            else (
                "pairs.append((tag, item))"
                if side == "base"
                else (
                    "try:\n                    dumps(item)\n"
                    "                    pairs.append((tag, item))\n"
                    "                except Exception:\n                    pass"
                )
            )
        )
        files = {"machine.py": code.replace("OP", op), "test_read.py": test}
        if change:
            change(files, side)
        fn = next(
            x
            for x in ast.walk(ast.parse(files["machine.py"]))
            if isinstance(x, ast.FunctionDef) and x.name == owner.split(".")[1]
        )
        edit[key] = dict(line=fn.lineno, end_line=fn.end_lineno)
        inputs[side] = dict(files=files)
    pair = AnalysisRequest(**inputs)
    return pair, edit, [SID], authored_runner(pair)


def real(cid):
    from scripts.scope_study import ROOT

    root = ROOT / "datasets/meridian-v1"
    case = json.loads((root / "fresh-first.json").read_bytes())["cases"][cid]
    cap = json.loads((root / "screen" / f"{cid}.json").read_bytes())
    [target] = [c for c in case["changes"] if c["symbol"].endswith((".filter", "._getjsondata"))]
    return (
        AnalysisRequest(**cap["inputs"]),
        target,
        sorted(set(case["labels"]) - set(case["direct"])),
        dict(extra=cap["review_data"], revisions=cap["revisions"]),
    ), case


def run(args):
    from scripts import logging_check, logging_delivery

    pair, edit, ids, runner = args
    result = logging_delivery.infer(pair, edit, ids, **runner)
    logging_check.verify(pair, edit, ids, result, **runner)
    return result["claims"]


@pytest.mark.parametrize(
    "code,kind,level", [(FILTER, "logger-filter", 10), (FORMAT, "formatter", 20)]
)
def test_delivery(code, kind, level):
    row = run(sample(code))[SID]
    assert row["head"]["identity"] != row["base"]["identity"]
    for proof in row.values():
        assert proof["kind"] == kind and proof["level"] == level
        assert proof["fields"] == ([] if code == FILTER else ["temperature"])
        assert proof["assumptions"] and proof["steps"][-1]["role"] == "operation"


@pytest.mark.parametrize(
    "old,new",
    [
        ('"DEBUG"', '"INFO"'),
        ('channel.setLevel("DEBUG")', "channel.disabled = True"),
        ("channel.setLevel", "logging.disable(20)\n    channel.setLevel"),
        ("channel.addFilter(Origin())", "pass"),
        ("channel.addFilter(Origin())", 'logging.getLogger("elsewhere").addFilter(Origin())'),
        (
            "if len(channel.handlers)",
            "channel.addHandler(logging.StreamHandler())\n    if len(channel.handlers)",
        ),
        ("same = channel", "same = get_logger()"),
        ("same = channel", "same = channel if flag else other"),
        ("same = channel", 'same = channel\n    same = logging.getLogger("foreign")'),
        ("same.debug", "return\n    same.debug"),
        ("same.debug", "raise OSError\n    same.debug"),
        ("pos = OP", "if packet: return\n        pos = OP"),
        ("def send():", "def send():\n    logging.config.dictConfig(settings)"),
        ("def send():", "def send():\n    yield 42"),
        ("def send():", "Origin = object\ndef send():"),
        ("import inspect", "import inspect\ninspect.stack = swapped"),
        ("channel.addFilter", "sink.addFilter"),
        ('"device"', '"root"'),
    ],
)
def test_filter_vetoes(old, new):
    assert not run(sample(FILTER.replace(old, new)))


@pytest.mark.parametrize(
    "old,new",
    [
        ("channel.info", "channel.removeHandler(sink)\n    channel.info"),
        ("channel.info", "channel.handlers.clear()\n    channel.info"),
        ("channel.info", "channel.disabled = True\n    channel.info"),
        ("sink.setFormatter(Wire())", "pass"),
        ("sink.setFormatter(Wire())", "sink.setFormatter(Wire())\n    sink = StreamHandler()"),
        ("sink.setFormatter(Wire())", "sink.setFormatter(Wire())\n    sink.setLevel(40)"),
        ("channel.addHandler(sink)", "pass"),
        ("channel.addHandler(sink)", 'Logger("else", INFO).addHandler(sink)'),
        ('"temperature"', '"_temperature"'),
        ('"temperature"', '"msg"'),
        ('"temperature"', '"taskName"'),
        (', extra={"temperature": 12}', ""),
        ("packet.__dict__", "{}"),
        ("return self.encode(packet)", 'return ""'),
        ("dumps", "custom"),
        ("pairs = []", "return\n        pairs = []"),
        ("not in IGNORE", "in IGNORE"),
    ],
)
def test_formatter_vetoes(old, new):
    assert not run(sample(FORMAT.replace(old, new)))


@pytest.mark.parametrize(
    "test",
    [
        TEST + "    trigger = other\n",
        TEST.replace("trigger()", "if flag: trigger()"),
        TEST.replace("trigger()", "return\n    trigger()"),
        TEST.replace("trigger = publish", "trigger = publish\ntrigger = other"),
        TEST.replace("trigger()", "trigger()\n    yield None"),
        TEST.replace("machine", "missing"),
    ],
)
def test_ambiguous_test(test):
    assert not run(sample(test=test))


@pytest.mark.parametrize("side", ["base", "head"])
def test_bilateral(side):
    def change(files, s):
        if s == side:
            files["machine.py"] = files["machine.py"].replace("channel.addFilter(Origin())", "pass")

    assert not run(sample(change=change))


def test_budget():
    assert not run(sample(FILTER + "#" + "x" * 105000))
    pair, edit, _, runner = sample()
    assert not run((pair, edit, [SID] + [f"test_read.py::test_x{i}" for i in range(80)], runner))


def test_tampering(monkeypatch):
    from scripts import logging_check, logging_delivery

    pair, edit, ids, runner = sample(FORMAT)
    valid = logging_delivery.infer(pair, edit, ids, **runner)
    monkeypatch.setattr(logging_delivery, "infer", lambda *a, **kw: None)
    logging_check.verify(pair, edit, ids, valid, **runner)
    for key in (
        "steps",
        "operation",
        "level",
        "fields",
        "identity",
        "receiver",
        "assumptions",
        "kind",
        "test",
        "target",
    ):
        bad = deepcopy(valid)
        del bad["claims"][SID]["head"][key]
        with pytest.raises(ValueError):
            logging_check.verify(pair, edit, ids, bad, **runner)
    for mode in (
        "level",
        "fields",
        "site",
        "missing",
        "reverse",
        "mixed",
        "extra",
        "receiver",
        "order",
    ):
        bad = deepcopy(valid)
        side = bad["claims"][SID]["head"]
        if mode == "level":
            side["level"] = 10
        if mode == "fields":
            side["fields"] = ["invented"]
        if mode == "site":
            side["steps"][0]["site"][0] += 1
        if mode == "missing":
            side["steps"].pop(1)
        if mode == "reverse":
            side["steps"].reverse()
        if mode == "mixed":
            bad["claims"][SID]["base"] = side
        if mode == "extra":
            bad["claims"]["other"] = side
        if mode == "receiver":
            side["receiver"] = "foreign"
        if mode == "order":
            bad["claims"] = {}
        with pytest.raises(ValueError):
            logging_check.verify(pair, edit, ids, bad, **runner)
    runner["revisions"]["base"]["receipt"]["commit"]["sha"] = "0" * 40
    with pytest.raises(ValueError):
        logging_check.verify(pair, edit, ids, valid, **runner)


@pytest.mark.parametrize(
    "cid,operation", [("meridian_300", (60, 60)), ("meridian_351", (264, 265))]
)
def test_sealed_paths(cid, operation):
    args, case = real(cid)
    claims = run(args)
    assert len(claims) == 5
    assert set(claims) == {k for k in args[2] if case["labels"][k] == "affected"}
    for row in claims.values():
        assert tuple(row[s]["operation"][0] for s in ("base", "head")) == operation
    for snap in (args[0].base, args[0].head):
        snap.files = dict(reversed(snap.files.items()))
    assert run(args) == claims


def variant(cid, old, new, side="head"):
    """Make a new authored receipt over an altered snapshot, keeping auxiliaries."""
    from scripts.check_prism import authored_runner

    pair, change, ids, runner = real(cid)[0]
    extra = runner["extra"]
    for key in ("head", "base"):
        files = getattr(pair, key).files
        files.update(extra[key])
        if key == side or any(
            old in t and p.startswith(("test/", "tests/")) for p, t in files.items()
        ):
            [path] = [p for p, t in files.items() if old in t]
            assert old.count("\n") == new.count("\n")
            files[path] = files[path].replace(old, new, 1)
            if path in extra[key]:
                extra[key][path] = files[path]
    fresh = authored_runner(pair)
    for key in ("head", "base"):
        for path in extra[key]:
            getattr(pair, key).files.pop(path)
            fresh["revisions"][key]["receipt"]["source_sha256"].pop(path)
    fresh["extra"] = extra
    return pair, change, ids, fresh


def test_mutations_have_authentic_inputs():
    assert len(run(variant("meridian_300", 'lvl = "DEBUG"', 'lvl = "DEBUG"'))) == 5
    assert len(run(variant("meridian_351", '"baz"', '"warmer"'))) == 5


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "old,new,retained",
    [
        ('k3ut = "."', 'k3ut = "other"', 0),
        ('lvl = "DEBUG"', 'lvl = "INFO"', 0),
        ("if len(logger.handlers) == 0:", "if len(logger.handlers) != 0:", 0),
        ("logger.addFilter(ContextFilter())", "logger.removeFilter(ContextFilter())", 0),
        ("fh = logging.FileHandler(log_path)", "fh = open(log_path)", 0),
        ('"pykitut_logger": None', '"pykitut_logger": True', 0),
        ("dd = k3ut.dd", "dd = k3ut.pyver", 4),
        ("sock.__enter__.return_value = sock", "sock.__enter__.return_value = other", 4),
        ("side_effect=OSError(24", "side_effect=ValueError(24", 4),
        ("timeout=0.05, interval=1", "timeout=0.05, interval=0", 4),
        ('"Connection refused"), None]', '"Connection refused"), explode()]', 4),
        ("except OSError:", "except ValueError:", 1),
        ("if interval <= 0:", "if interval >= 0:", 1),
        ("if debug_to_stderr:", "if side_effect():", 0),
    ],
)
def test_filter_control_flow(side, old, new, retained):
    assert len(run(variant("meridian_300", old, new, side))) == retained


@pytest.mark.parametrize(
    "old,new,retained",
    [
        ("self.maxDiff = 1500", "self.maxDiff = abort()", 0),
        ('"lifeomic_logging.logger.socket"', '"lifeomic_logging.logger.Logger"', 0),
        ("handler.setFormatter(_JSONFormatter())", "handler.setFormatter(Formatter())", 3),
        ("log.addHandler(handler)", "log.removeHandler(handler)", 2),
        ("log.setLevel(level)", "log.setLevel(40)", 3),
        ("yield _logger(logname", "yield _logger(unknown", 2),
        ("return True", "return False", 2),
        ('if record.levelname != "INFO":', 'if record.levelname == "INFO":', 2),
        ("existing_context.append(context if context else {})", "existing_context.append({})", 2),
        ('"bar": "baz"', '"_bar": "baz"', 4),
        ('"bar": "baz"', '"msg": "baz"', 4),
        ('{"parentContext": True}', "{}", 5),
        ('{"childContext": True}', "{}", 5),
        ("extra.update(self.context)", "extra.clear()", 3),
        ('child_logger.info("message")', 'logger.debug("message")', 4),
        (
            "except Exception:\n            logger.exception",
            "except OSError:\n            logger.exception",
            4,
        ),
        ("self._getjsondata(record)", "self._getjsondata(other)", 0),
        ("dumps(value)", "dumps(key)", 0),
        ("record.__dict__.items()", "{}.items()", 0),
        ("super().__init__(name, level)", "super().__init__(name, 50)", 3),
        ("name=self.name, level=self.level", "name=self.name, level=50", 4),
    ],
)
def test_formatter_control_flow(old, new, retained):
    assert len(run(variant("meridian_351", old, new))) == retained


def test_logger_filter_precedes_handler_level():
    args = sample(
        FILTER.replace(
            "channel.addHandler(sink)", "sink.setLevel(40)\n        channel.addHandler(sink)"
        )
    )
    proof = run(args)[SID]["head"]
    assert proof["handler_level"] == 40 and proof["emitted"] == 10


def test_no_ambient_constructor_effect():
    code = FILTER.replace(
        "def send():",
        "class Other(logging.Filter):\n    def __init__(self): raise ValueError\n"
        "\ndef send():\n    unused = Other()",
    )
    assert not run(sample(code))


def test_no_replacement_of_named_logger():
    assert not run(sample(FILTER.replace("same = channel", "same = logging.getLogger('other')")))


def test_no_unreachable_import_via_competing_module():
    def edit(files, side):
        files["machine/__init__.py"] = ""

    assert not run(sample(change=edit))


def test_reject_test_module_shadowing_package():
    def edit(files, side):
        files["test_read/__init__.py"] = ""

    assert not run(sample(change=edit))


def test_no_inference_from_fake_private_class_member():
    assert not run(
        sample(
            FORMAT.replace(
                "def format(self, packet):", "def format(self, packet):\n        return None"
            )
        )
    )


def test_renamed_receiver_and_backward_alias():
    code = (
        FILTER.replace("Origin", "Locator").replace("channel", "recorder").replace("sink", "output")
    )
    assert run(
        sample(code, test=TEST.replace("trigger = publish", "first = publish\ntrigger = first"))
    )[SID]


def test_checker_reconstructs_without_producer(monkeypatch):
    from scripts import logging_check, logging_delivery

    pair, edit, ids, runner = sample()
    actual = logging_delivery.infer(pair, edit, ids, **runner)

    def fail(*a, **kw):
        raise AssertionError("producer invoked")

    for name in ("resolve", "deliver", "target", "infer"):
        monkeypatch.setattr(logging_delivery, name, fail)
    logging_check.verify(pair, edit, ids, actual, **runner)
    edit["after"]["end_line"] += 1
    with pytest.raises(ValueError):
        logging_check.verify(pair, edit, ids, actual, **runner)


def test_alias_import_cannot_skip_an_earlier_bad_binding():
    assert not run(
        sample(test="import os\n" + TEST.replace("trigger =", "bad = os.missing\ntrigger ="))
    )


def test_unreachable_sibling_startup():
    assert not run(variant("meridian_351", 'getLogger("aws_xray_sdk")', "getLogger(1)"))


def test_conditional_merge_uses_only_supplied_fields():
    pair, edit, ids, runner = variant(
        "meridian_351", 'normal_context={"account": "foo"}', "normal_context={}"
    )
    result = run((pair, edit, ids, runner))
    assert len(result) == 4
    assert not any(s.endswith("test_normal_context") for s in result)


def test_foreign_level_is_unresolved():
    assert not run(sample(FILTER.replace('channel.setLevel("DEBUG")', 'other.setLevel("DEBUG")')))


def test_reconstruct_raw_registration_after_corrupt_lowering(monkeypatch):
    from scripts import logging_check, logging_delivery, logging_routes

    pair, edit, ids, runner = sample(FORMAT)
    original = logging_routes.Route.event

    def change(self, n, op, receiver, **kw):
        if op == "logger":
            kw["initial"] = 10
        return original(self, n, op, receiver, **kw)

    monkeypatch.setattr(logging_routes.Route, "event", change)
    forged = logging_delivery.infer(pair, edit, ids, **runner)
    assert forged["claims"][SID]["head"]["level"] == 10
    with pytest.raises(ValueError):
        logging_check.verify(pair, edit, ids, forged, **runner)


@pytest.mark.parametrize("change", ["format", "emit", "logger", "handler", "attach"])
def test_checker_must_rederive_registration_sites(monkeypatch, change):
    from scripts import logging_check, logging_delivery, logging_routes

    pair, edit, ids, runner = sample(FORMAT)
    original = logging_routes.Route.finish

    def corrupt(self):
        result = original(self)
        for item in result.steps:
            if item["role"] == change:
                item["site"][0] += 1
        return result

    monkeypatch.setattr(logging_routes.Route, "finish", corrupt)
    forged = logging_delivery.infer(pair, edit, ids, **runner)
    assert SID in forged["claims"]
    with pytest.raises(ValueError):
        logging_check.verify(pair, edit, ids, forged, **runner)


def test_package_site_and_static_receiver_evidence():
    args, _ = real("meridian_300")
    row = next(iter(run(args).values()))["head"]
    assert row["steps"][0]["site"][0] == 51
    assert row["steps"][0]["site"][2] == 54
    assert "file-handler-open" in row["assumptions"]


@pytest.mark.parametrize(
    "prefix",
    [
        "def dormant(*items: unknown()): pass\n",
        "class Hook:\n    def hidden(self, *a: configure()): pass\n",
        "def dormant(x=configure()): pass\n",
    ],
)
def test_definition_time_effects(prefix):
    assert not run(sample(prefix + FILTER))


def test_imported_class_cannot_mask_logging_filter():
    assert not run(
        sample(FILTER.replace("class Origin(logging.Filter):", "class Origin(different.Filter):"))
    )


def test_competing_logger_and_handler_are_not_equivalent():
    assert not run(sample(FORMAT.replace("channel.addHandler(sink)", "channel.addFilter(sink)")))


def test_ambiguous_closure_and_resource_bounds():
    assert not run(sample(FILTER.replace("same = channel", "same = (lambda: channel)()")))
    assert not run(
        sample(FILTER.replace("same = channel", "x = [" + "1," * 12000 + "]\n    same = channel"))
    )


def test_check_omitted_branch_cannot_be_forged():
    from scripts import logging_check, logging_delivery

    pair, edit, ids, runner = real("meridian_351")[0]
    valid = logging_delivery.infer(pair, edit, ids, **runner)
    sid = next(s for s in valid["claims"] if s.endswith("test_extra"))
    for field in (
        "push-normal",
        "context-arguments",
        "attach",
        "filter",
        "format-call",
        "eligible-field",
    ):
        proof = deepcopy(valid)
        steps = proof["claims"][sid]["base"]["steps"]
        steps.remove(next(x for x in steps if x["role"] == field))
        with pytest.raises(ValueError):
            logging_check.verify(pair, edit, ids, proof, **runner)


def test_wrong_mock_binding_or_source_authentication():
    from scripts import logging_check, logging_delivery

    pair, edit, ids, runner = real("meridian_300")[0]
    valid = logging_delivery.infer(pair, edit, ids, **runner)
    for which in ("base", "head"):
        forged = deepcopy(runner)
        forged["extra"][which]["pyproject.toml"] += "\n# after capture\n"
        with pytest.raises(ValueError):
            logging_check.verify(pair, edit, ids, valid, **forged)
        assert not logging_delivery.infer(pair, edit, ids, **forged)["claims"]
