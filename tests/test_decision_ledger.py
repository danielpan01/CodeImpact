"""A small authored change with every kind of decision, then damaged records and inputs."""

import json
import random
import re
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest, Snapshot
from codeimpact.real_evaluate import blob_hash, canonical_hash

ROOT = Path(__file__).resolve().parents[1]
BASE = {
    "harbor/__init__.py": "",
    "harbor/tide.py": """MARK = 1


def level(hour):
    return hour + 1


def quiet():
    return 0
""",
    "harbor/board.py": """from harbor.tide import level


def show(hour):
    return str(level(hour))
""",
    "tests/test_board.py": """from harbor.board import show
from harbor.tide import level, quiet


def test_both():
    name = "Kai\u00f1"; assert show(2) == str(level(2)), name


def test_show():
    assert show(2) == "3"


def test_edited():
    assert level(0) == 1


class TestCalm:
    def test_quiet(self):
        assert quiet() == 0

    def test_calm(self):
        assert quiet() < 1
""",
    "tests/test_dock.py": """def test_dock():
    assert "dock"


def test_rope():
    assert "rope"
""",
}
HEAD = BASE | {
    "harbor/tide.py": BASE["harbor/tide.py"]
    .replace("MARK = 1", "MARK = 2\nWEEK = 7")
    .replace("hour + 1", "hour + 2"),
    "tests/test_board.py": BASE["tests/test_board.py"].replace("level(0) == 1", "level(0) == 2"),
}
BOARD, DOCK, LEVEL = "tests/test_board.py::", "tests/test_dock.py::", "harbor/tide.py::level"
QUIET = BOARD + "TestCalm.test_quiet"
CLOSED = "Both revisions stay in unedited functions."
FIXTURE = dict(kind="fixtures", reason="A fixture delivers the call.")
DRIVER = dict(kind="driver", reason="An inner run delivers the call.", contract="authored-json-v1")


@pytest.fixture(scope="module")
def ledger():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import decision_ledger

        yield decision_ledger


def at(text, needle):
    """Range of the first line part with this text."""
    for number, line in enumerate(text.split("\n"), 1):
        if needle in line:
            start = len(line[: line.index(needle)].encode())
            return [number, start, number, start + len(needle.encode())]
    raise AssertionError(needle)


def proof(files, sid, operation):
    """One revision of a saved record that starts in the test and ends in the changed function."""
    path, _, name = sid.partition("::")
    here = at(files[path], f"def {name.rpartition('.')[2]}(")
    there = at(files["harbor/tide.py"], operation)
    steps = [
        dict(phase="test", symbol=sid, site=here, detail="Plain test."),
        dict(phase="operation", symbol=LEVEL, site=there, detail="Edited expression."),
    ]
    return dict(target=LEVEL, expression=there, steps=steps)


def bilateral(sid, **more):
    sides = dict(before=proof(BASE, sid, "hour + 1"), after=proof(HEAD, sid, "hour + 2"))
    return sides | more


def lines(sid, **more):
    """A lifecycle proof. It names whole lines, and its last step is the operation."""

    def side(files, operation):
        path, _, name = sid.partition("::")
        here = at(files[path], f"def {name.rpartition('.')[2]}(")[0]
        there = at(files["harbor/tide.py"], operation)[0]
        steps = [
            dict(kind="test", symbol=sid, site=[path, here, here + 1], detail="Plain test."),
            dict(
                kind="operation",
                symbol=LEVEL,
                site=["harbor/tide.py", there, there],
                detail="Edited line.",
            ),
        ]
        return dict(target=LEVEL, steps=steps)

    sides = dict(before=side(BASE, "hour + 1"), after=side(HEAD, "hour + 2"))
    return dict(contract=None) | sides | more


def origins():
    """What the lifecycle study can do to a test, each once."""
    limit = dict(kind="dependencies", reason="Target limit reached.", contract=None)
    fallback = dict(kind="fields", reason="Keep original fallback.", contract=None)
    dock = DOCK + "test_dock"
    return [
        ("receivers", "remove", BOARD + "test_both", None),
        ("lifecycle", "retain", BOARD + "test_both", fallback),
        ("lifecycle", "retain", BOARD + "test_show", limit),
        ("lifecycle", "retain", BOARD + "TestCalm.test_calm", limit),
        ("lifecycle", "retain", DOCK + "test_rope", limit),
        ("lifecycle", "upgrade", BOARD + "test_edited", lines(BOARD + "test_edited", **FIXTURE)),
        ("lifecycle", "remove", QUIET, lines(QUIET, kind="fields", reason=CLOSED)),
        ("lifecycle", "add", dock, lines(dock, **DRIVER)),
        ("safe_runner", "add", dock, bilateral(dock, kind="driver", reason="Driver.")),
    ]


def moves():
    """One decision of each kind. Without a row, an older study changed only the saved order."""
    cut = bilateral(QUIET, kind="closed-call", reason=CLOSED, assumptions=[])
    added = bilateral(DOCK + "test_dock", assumptions=["authored-v1"])
    held = dict(kind="configuration", reason="base: Unverified runner binding at setup.py:8")
    return [
        ("async", "remove", BOARD + "test_both", None),
        ("http", "add", BOARD + "test_both", None),
        ("semantic", "remove", BOARD + "TestCalm.test_calm", None),
        ("safe_runner", "retain", BOARD + "test_show", held),
        ("prism", "remove", QUIET, cut),
        ("runner", "add", DOCK + "test_dock", added),
    ]


def story(ledger, base=BASE, head=HEAD, steps=None):
    """A parent case in the nested shape of the saved reports, from the shipped analysis."""
    from scripts.evaluate_fixed_budget import witness_kind

    steps = moves() if steps is None else steps
    pair = AnalysisRequest(base=Snapshot(files=base), head=Snapshot(files=head), label="Harbor")
    report = analyze(pair)
    known = {e.id: e for e in report.edges}
    order = [r.symbol for r in report.recommendations]
    kinds = {r.symbol: witness_kind(r, known) for r in report.recommendations}
    direct = sorted(s for s, kind in kinds.items() if kind == "direct")

    stages = ledger.STAGES
    orders = {stage: list(order) for stage in stages}
    decisions = {stage: {} for stage in stages}
    final = dict(kinds)
    for stage, action, sid, row in steps:
        back = stage == "lifecycle" and action == "retain" and sid in kinds
        for name in stages[stages.index(stage) :]:
            if action in ("remove", "exclude"):
                orders[name].remove(sid)
            elif (back or action in ("add", "restore")) and sid not in orders[name]:
                orders[name].append(sid)
        if back or action == "add":
            final[sid] = kinds.get(sid, stage)
        elif action == "remove":
            final.pop(sid)
        if row:
            decisions[stage][sid] = dict(action=action) | row

    def sites(evidence):
        ends = [(e.location, e.target_location) for e in evidence]
        return [[a.line, a.end_line, b.line, b.end_line] for a, b in ends]

    tests = [*order, *(s for _, action, s, _ in steps if action == "add" and s not in order)]
    judged = dict(zip(tests, ("affected", "unaffected", "uncertain") * 9, strict=False))
    lifted = {r.symbol: r.model_dump(mode="json") for r in report.recommendations}
    safe = dict(
        orders=dict(combined=orders["safe_runner"]),
        decisions=decisions["safe_runner"],
        changes=[c.model_dump(mode="json") for c in report.changes],
        edges={
            e.id: [e.source, e.kind, e.target, sites(e.before), sites(e.after)]
            for e in known.values()
        },
        witnesses={
            s: dict(kind=kinds[s], **w) for s, w in lifted.items() if s in orders["safe_runner"]
        },
        prior_exclusions=[["policy", BOARD + "TestCalm.test_calm"]] if steps else [],
        policies={"tests/test_board.py": dict(allowed=False, reason="Unverified binding")},
        labels=judged,
        reference=dict(
            orders=dict(combined=orders["lifecycle"]),
            lifecycle=decisions["lifecycle"],
            labels=judged,
        ),
    )
    level = safe
    for stage, arm in dict(atlas="conditional", horizon="combined", prism="combined").items():
        level = dict(orders={arm: orders[stage]}, decisions=decisions[stage], reference=level)
        level |= dict(unsupported={}, limit=None, vetoes={}, labels=judged)
    level["unsupported"] = {BOARD + "test_show": "Requires a bounded package"}
    names = dict(atlas_conditional="atlas", combined="meridian")
    names |= {s: s for s in (*ledger.STUDIES, "lifecycle", "safe_runner", "horizon", "prism")}
    case = dict(
        orders={name: orders[stage] for name, stage in names.items()},
        categories=dict(shipped=kinds, combined=final),
        decisions=decisions["meridian"],
        unsupported={BOARD + "test_both": "Statement limit"},
        limit=None,
        vetoes={},
        repository="authored/harbor",
        population="authored",
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        direct=direct,
        labels=judged,
        reference=level,
    )
    later, retained = {}, orders["meridian"]
    for stage in ("constructor", "logging", "runner"):
        claims = {}
        for sid, row in decisions[stage].items():
            final.pop(sid)
            sides = {side: row[when] for side, when in ledger.SIDES.items()}
            claims[sid] = {k: v | dict(assumptions=row["assumptions"]) for k, v in sides.items()}
        later[stage] = dict(retained=retained, withdrawn=[], claims=claims, unsupported={})
        later[stage]["added"] = {sid: judged.get(sid, "affected") for sid in claims}
        retained = retained + sorted(claims)
    files = dict(base=dict(base), head=dict(head))
    settings = {"pyproject.toml": "[tool.pytest.ini_options]\n"}
    captured = {
        side: dict(
            commit=letter * 40,
            tree=letter * 39 + "0",
            settings=settings,
            blobs={p: blob_hash(t.encode()) for p, t in (files[side] | settings).items()},
        )
        for side, letter in dict(base="a", head="b").items()
    }
    return SimpleNamespace(case=case, later=later, files=files, captured=captured)


def inputs(ledger, told):
    seen = ledger.view(told.case, told.later, cid="harbor", panel=True, title="Harbor")
    return seen, told.files, told.captured


@pytest.fixture(scope="module")
def saved(ledger):
    told = story(ledger)
    given = inputs(ledger, told)
    return SimpleNamespace(told=told, inputs=given, record=ledger.derive(given))


def test_every_row_says_what_happened(saved):
    rows = saved.record["tests"]
    assert rows.keys() == {
        *(BOARD + n for n in ("test_both", "test_show", "test_edited")),
        *(BOARD + "TestCalm." + n for n in ("test_quiet", "test_calm")),
        *(DOCK + n for n in ("test_dock", "test_rope")),
    }
    told = {
        sid.partition("::")[2]: (row["decision"], row["keep"], row["unmet"], row["state"])
        for sid, row in rows.items()
    }
    assert told == {
        "test_edited": ("retained", "edited test", "settings", "unsupported"),
        "test_show": ("retained", "veto: configuration", "settings", "unsupported"),
        "test_both": ("restored", "open call route", "settings", "unsupported"),
        "TestCalm.test_quiet": ("withdrawn", None, None, "bypass proved"),
        "TestCalm.test_calm": ("withdrawn", None, "settings", "unsupported"),
        "test_dock": ("added", "reach proof", None, "reached"),
        "test_rope": ("omitted", None, "settings", "unknown"),
    }


def test_ranks_are_change_points_of_both_pools(saved):
    rows = saved.record["tests"]
    assert rows[BOARD + "test_edited"]["ranks"] == [["shipped", 1, None]]
    assert rows[BOARD + "TestCalm.test_quiet"]["ranks"][-1] == ["prism", None, None]
    assert rows[DOCK + "test_dock"]["ranks"] == [["runner", 4, 3]]
    assert rows[DOCK + "test_rope"]["ranks"] == []


def test_states_name_the_study_and_its_reason(saved):
    rows = saved.record["tests"]
    assert rows[BOARD + "test_both"]["obligations"]["paths"] == [
        *("exhausted", "meridian", "Statement limit"),
    ]
    assert rows[BOARD + "TestCalm.test_calm"]["stops"][0] == dict(
        stage="semantic",
        state="unavailable",
        type="record",
        reason="Withdrawn without a saved record",
    )
    assert rows[BOARD + "TestCalm.test_calm"]["vetoes"][0]["kind"] == "prior exclusion"
    assert rows[BOARD + "TestCalm.test_quiet"]["obligations"]["startup"][0] == "bypass proved"
    assert rows[DOCK + "test_dock"]["assumptions"] == ["authored-v1"]
    assert rows[BOARD + "test_both"]["assumptions"] == ["static-call-resolution"]


def test_ranges_count_bytes(ledger, saved):
    names = [s[0] for s in saved.record["symbols"]]
    calls = {
        names[target]: before
        for source, kind, target, before, _ in saved.record["edges"]
        if names[source] == BOARD + "test_both" and kind == "call"
    }
    text = BASE["tests/test_board.py"]
    assert calls[LEVEL] == [at(text, "level(2)")]
    assert calls["harbor/board.py::show"] == [at(text, "show(2)")]
    assert ledger.cut(text, calls[LEVEL][0]) == "level(2)"


def test_each_revision_lists_all_routes(ledger, saved):
    names = [s[0] for s in saved.record["symbols"]]
    row = saved.record["tests"][BOARD + "test_both"]
    for side in ledger.SIDES:
        (calls,) = (
            g
            for g in row["routes"]
            if (g["revision"], names[g["symbol"]], g["class"]) == (side, LEVEL, "resolved")
        )
        assert [len(route) for route in calls["routes"]] == [1, 2]
        assert calls["cap"] is None and calls["state"] == "exhausted"
    apart, ends, total = ledger.alternatives(row)
    hops = [n for route, _ in apart for n in route] + row["witness"]["route"]
    assert len(hops) == len(set(hops))
    assert [(len(route), groups[0]["class"]) for route, groups in apart] == [
        *((2, "resolved"), (1, "test module")),
    ]
    assert [(size, groups[0]["class"]) for size, groups in ends] == [(2, "production module")]
    assert total == len({tuple(r) for g in row["routes"] for r in g["routes"]})


@pytest.fixture(scope="module")
def started(ledger):
    """The same change, decided by the lifecycle study."""
    told = story(ledger, steps=origins())
    given = inputs(ledger, told)
    return SimpleNamespace(told=told, inputs=given, record=ledger.derive(given))


def test_a_lifecycle_decision_is_an_event_and_a_veto(ledger, started):
    rows = started.record["tests"]
    told = {
        sid.partition("::")[2]: (row["decision"], row["keep"], row["unmet"], row["state"])
        for sid, row in rows.items()
    }
    assert told == {
        "test_edited": ("retained", "edited test", None, "reached"),
        "test_show": ("retained", "veto: dependencies", "settings", "unsupported"),
        "test_both": ("restored", "veto: fields", "settings", "unsupported"),
        "TestCalm.test_quiet": ("withdrawn", None, None, "bypass proved"),
        "TestCalm.test_calm": ("retained", "veto: prior exclusion", "settings", "unsupported"),
        "test_dock": ("added", "reach proof", None, "reached"),
        "test_rope": ("omitted", None, "settings", "unknown"),
    }
    assert [v["stage"] for v in rows[BOARD + "TestCalm.test_calm"]["vetoes"]] == [
        *("lifecycle", "safe_runner"),
    ]
    assert all(stop["type"] != "record" for row in rows.values() for stop in row["stops"])
    assert rows[DOCK + "test_rope"]["obligations"]["paths"] == [
        *("exhausted", "lifecycle", "Target limit reached."),
    ]
    assert rows[BOARD + "test_both"]["obligations"]["paths"][:2] == ["exhausted", "meridian"]
    first, again = rows[DOCK + "test_dock"]["events"]
    assert [e["stage"] for e in (first, again)] == ["lifecycle", "safe_runner"]
    assert first["assumptions"] == ["authored-json-v1"]
    line = at(HEAD["harbor/tide.py"], "return hour + 2")
    assert first["head"]["operation"] == first["head"]["steps"][-1][2] == line


def test_an_unverified_configuration_says_nothing_about_paths(ledger):
    """Safe Runner looked at each configuration again, so its policy types that obligation."""
    reason = "Unverified test runner configuration"
    held = dict(kind="dependencies", reason=reason, contract=None)
    steps = [("lifecycle", "retain", DOCK + "test_rope", held)]
    rope = ledger.derive(inputs(ledger, story(ledger, steps=steps)))["tests"][DOCK + "test_rope"]
    assert rope["vetoes"] == [
        dict(stage="lifecycle", kind="dependencies", type="configuration", reason=reason),
    ]
    assert rope["obligations"]["paths"] == ["unknown", None, None]


def test_the_query_shows_a_veto_that_only_the_lifecycle_study_saved(ledger, started):
    show = "\n".join(answer(ledger, started, BOARD + "test_show"))
    assert "Why it stays: An earlier study kept it: Target limit reached." in show
    assert "Record of lifecycle retain, dependencies: Target limit reached." in show
    quiet = "\n".join(answer(ledger, started, QUIET))
    assert f"Decisive fact: bypass proved at lifecycle: {LEVEL}. {CLOSED}" in quiet
    assert f"Why it is out: Withdrawn at lifecycle: {CLOSED}" in quiet
    assert "      = Edited line." in quiet


def first_level(told):
    """The lifecycle decisions that the parent holds for this change."""
    case = told.case
    while "reference" in case:
        case = case["reference"]
    return case["lifecycle"]


@pytest.mark.parametrize("name", [BOARD + "test_both", QUIET, DOCK + "test_dock"])
def test_a_lost_lifecycle_decision_stops(ledger, started, name):
    told = deepcopy(started.told)
    del first_level(told)[name]
    with pytest.raises(ValueError, match="Membership change without a decision at lifecycle"):
        ledger.derive(inputs(ledger, told))
    record = deepcopy(started.record)
    del record["tests"][name]["events"][0]
    with pytest.raises(ValueError, match="Missing decision"):
        ledger.decision_routes.check(*started.inputs, record)


def test_an_invented_lifecycle_decision_stops(ledger, started):
    record = deepcopy(started.record)
    events = record["tests"][BOARD + "TestCalm.test_quiet"]["events"]
    events.append(events[0] | dict(stage="lifecycle", action="retain"))
    with pytest.raises(ValueError, match="decision"):
        ledger.decision_routes.check(*started.inputs, record)
    for action, name in (("remove", BOARD + "test_show"), ("add", DOCK + "test_rope")):
        told = deepcopy(started.told)
        first_level(told)[name] = dict(action=action) | lines(name, kind="fields", reason=CLOSED)
        with pytest.raises(ValueError, match="Membership change without a decision at lifecycle"):
            ledger.derive(inputs(ledger, told))


def test_decisions_of_older_changes_come_from_the_sealed_results(ledger, started, monkeypatch):
    """Builder and check read them separately, so one wrong reading cannot pass."""
    told = deepcopy(started.told)
    kept = first_level(told)
    safe = told.case["reference"]["reference"]["reference"]["reference"]
    del safe["reference"]
    monkeypatch.setattr(ledger, "early", lambda: dict(harbor=kept))
    monkeypatch.setattr(ledger.decision_routes, "archive", lambda: dict(harbor=kept))
    assert ledger.serialize(ledger.derive(inputs(ledger, told))) == ledger.serialize(started.record)
    show = BOARD + "test_show"
    for module, name in ((ledger, "early"), (ledger.decision_routes, "archive")):
        for other, message in (
            ({k: v for k, v in kept.items() if k != show}, "(Missing|Extra) lifecycle decision"),
            (kept | {show: kept[show] | dict(reason="Closed")}, "Changed lifecycle decision"),
        ):
            with monkeypatch.context() as patch, pytest.raises(ValueError, match=message):
                patch.setattr(module, name, lambda other=other: dict(harbor=other))
                ledger.derive(inputs(ledger, told))


def test_both_readings_of_the_sealed_results_agree(ledger, tmp_path):
    routes = ledger.decision_routes
    found = routes.archive()
    assert found == ledger.early() and len(found) == 454
    assert sum(row["action"] == "remove" for rows in found.values() for row in rows.values()) == 61
    for name in ("pins.json", "first-result.json", "fresh-first.json"):
        (tmp_path / name).write_bytes((routes.LIFECYCLE / name).read_bytes())
    assert routes.archive(tmp_path) == found
    for name, message in (("fresh-first.json", "Changed"), ("pins.json", "Another")):
        (tmp_path / name).write_bytes((tmp_path / name).read_bytes() + b" ")
        routes.archive.cache_clear()
        with pytest.raises(ValueError, match=message + " lifecycle"):
            routes.archive(tmp_path)


def test_a_lifecycle_proof_ends_in_the_changed_operation(ledger, started):
    told = deepcopy(started.told)
    first_level(told)[QUIET]["after"]["steps"][-1]["site"][1:] = [1, 1]
    with pytest.raises(ValueError, match="Operation outside its target"):
        ledger.derive(inputs(ledger, told))
    told = deepcopy(started.told)
    first_level(told)[QUIET]["after"]["steps"].pop()
    with pytest.raises(ValueError, match="Operation outside its target"):
        ledger.derive(inputs(ledger, told))


class Sealed(dict):
    """Fails when anything looks at a judgment."""

    def __getitem__(self, key):
        assert key not in ("labels", "added")
        return super().__getitem__(key)

    def get(self, key, default=None):
        assert key not in ("labels", "added")
        return super().get(key, default)


def without(value, change):
    """The same parents with every label table replaced."""
    if not isinstance(value, dict):
        return value
    kept = {k: without(v, change) for k, v in value.items() if k not in ("labels", "added")}
    return Sealed(kept | {k: change(value[k]) for k in ("labels", "added") if k in value})


def shuffled(labels):
    values = list(labels.values())
    random.Random(4).shuffle(values)
    return dict(zip(labels, values, strict=True))


@pytest.mark.parametrize(
    "change",
    [
        shuffled,
        lambda labels: {},
        lambda labels: dict.fromkeys(labels, "affected"),
        lambda labels: {"unknown::test": 3},
        lambda labels: None,
    ],
)
def test_labels_cannot_move_a_byte(ledger, saved, change):
    told = saved.told
    case, later = without(told.case, change), without(told.later, change)
    given = (
        ledger.view(case, later, cid="harbor", panel=True, title="Harbor"),
        *(told.files, told.captured),
    )
    assert given[0] == saved.inputs[0]
    assert ledger.serialize(ledger.explain(*given)) == ledger.serialize(saved.record)


def test_two_derivations_do_not_depend_on_input_order(ledger, saved):
    told = deepcopy(saved.told)
    for side, files in told.files.items():
        told.files[side] = dict(reversed(files.items()))
    safe = told.case["reference"]["reference"]["reference"]["reference"]
    safe["edges"] = dict(reversed(safe["edges"].items()))
    safe["changes"].reverse()
    assert ledger.serialize(ledger.derive(inputs(ledger, told))) == ledger.serialize(saved.record)


# Damaged records


def row(record, name):
    return record["tests"][name]


def group(record, name=BOARD + "test_both", kind="resolved"):
    return next(g for g in row(record, name)["routes"] if g["class"] == kind)


def drop_test(record):
    del record["tests"][DOCK + "test_rope"]


def invent_test(record):
    record["tests"][DOCK + "test_mast"] = deepcopy(row(record, DOCK + "test_rope"))


def drop_group(record):
    row(record, BOARD + "test_both")["routes"].pop()


def repeat_group(record):
    routes = row(record, BOARD + "test_both")["routes"]
    routes.append(deepcopy(routes[0]))


def drop_route(record):
    group(record)["routes"].pop()


def repeat_route(record):
    group(record)["routes"].append(group(record)["routes"][0])


def invent_route(record):
    group(record)["routes"].append([0])


def reorder_routes(record):
    group(record)["routes"].reverse()


def hide_cap(record):
    group(record)["cap"] = "routes"


def relabel_route(record):
    group(record)["class"] = "test module"


def settle_route(record):
    group(record)["state"] = "bypass proved"


def drop_event(record):
    row(record, BOARD + "TestCalm.test_quiet")["events"].clear()


def repeat_event(record):
    events = row(record, BOARD + "TestCalm.test_quiet")["events"]
    events.append(deepcopy(events[0]))


def swap_revisions(record):
    event = row(record, BOARD + "TestCalm.test_quiet")["events"][0]
    event["base"], event["head"] = event["head"], event["base"]


def move_step(record):
    event = row(record, BOARD + "TestCalm.test_quiet")["events"][0]
    event["base"]["steps"][1][2] = [1, 0, 1, 5]


def swap_sites(record):
    edge = next(e for e in record["edges"] if e[3] != e[4])
    edge[3], edge[4] = edge[4], edge[3]


def borrow_caller(record):
    events = row(record, BOARD + "TestCalm.test_quiet")["events"]
    events[0]["head"]["steps"][0] = deepcopy(
        row(record, DOCK + "test_dock")["events"][0]["head"]["steps"][0]
    )


def widen_operation(record):
    row(record, DOCK + "test_dock")["events"][0]["head"]["operation"][3] += 1


def forget_reason(record):
    row(record, BOARD + "test_show")["events"][0]["reason"] = "Closed"


def forget_assumption(record):
    row(record, DOCK + "test_dock")["events"][0]["assumptions"] = []


def move_rank(record):
    row(record, BOARD + "test_show")["ranks"][0][1] += 1


def keep_withdrawn(record):
    row(record, BOARD + "TestCalm.test_quiet")["ranks"].pop()


def splice_witness(record):
    other = row(record, BOARD + "test_show")["witness"]
    row(record, BOARD + "test_both")["witness"]["route"] = other["route"]


def drop_witness(record):
    row(record, BOARD + "test_show")["witness"] = None


def lift_veto(record):
    row(record, BOARD + "test_show")["vetoes"].clear()


def rename_reason(record):
    row(record, BOARD + "test_show")["keep"] = "open call route"


def close_obligation(record):
    row(record, BOARD + "test_show")["obligations"]["settings"][0] = "reached"


def shift_site(record):
    edge = next(e for e in record["edges"] if e[1] == "call")
    edge[4][0][3] -= 1


def borrow_site(record):
    names = [s[0] for s in record["symbols"]]
    one, two = (
        next(e for e in record["edges"] if [names[e[0]], e[1]] == [BOARD + n, "call"])
        for n in ("test_both", "test_show")
    )
    one[3] = deepcopy(two[3])


def drop_edge(record):
    record["edges"].pop()


def shrink_symbol(record):
    next(s for s in record["symbols"] if s[0] == LEVEL)[2][3] -= 2


def swap_trees(record):
    source = record["source"]
    source["base"]["tree"], source["head"]["tree"] = (source[s]["tree"] for s in ("head", "base"))


def leave_panel(record):
    record["panel"] = False


@pytest.mark.parametrize(
    ("damage", "message"),
    [
        (drop_test, "Missing test"),
        (invent_test, "Extra test"),
        (drop_group, "Missing route group"),
        (repeat_group, "Duplicate route group"),
        (drop_route, "Missing route"),
        (repeat_route, "Duplicate route"),
        (invent_route, "Extra route"),
        (reorder_routes, "Changed route"),
        (hide_cap, "Changed route state"),
        (relabel_route, "Changed route state"),
        (settle_route, "Changed route state"),
        (drop_event, "Missing decision"),
        (repeat_event, "Duplicate decision"),
        (swap_revisions, "Operation outside its target"),
        (move_step, "proof step"),
        (swap_sites, "dependency"),
        (borrow_caller, "proof step"),
        (widen_operation, "Operation outside its target"),
        (forget_reason, "Changed reason or assumption"),
        (forget_assumption, "Changed reason or assumption"),
        (move_rank, "rank at shipped"),
        (keep_withdrawn, "rank at prism"),
        (splice_witness, "Spliced witness"),
        (drop_witness, "Missing or extra witness"),
        (lift_veto, "field of"),
        (rename_reason, "field of"),
        (close_obligation, "field of"),
        (shift_site, "Evidence is not a call"),
        (borrow_site, "dependency"),
        (drop_edge, "Missing dependency"),
        (shrink_symbol, "Range is not the definition"),
        (swap_trees, "source identity"),
        (leave_panel, "case field"),
    ],
)
def test_second_derivation_rejects_a_damaged_record(ledger, saved, damage, message):
    record = deepcopy(saved.record)
    damage(record)
    with pytest.raises(ValueError, match=message):
        ledger.decision_routes.check(*saved.inputs, record)


# Damaged inputs, with a record that was right before


def edit_text(told):
    told.files["head"]["harbor/board.py"] += "\n"


def edit_configuration(told):
    told.captured["head"]["settings"] = {"pyproject.toml": "[tool]\n"}


def lose_decision(told):
    told.case["reference"]["decisions"].clear()


def lose_record(told):
    """A test leaves the order and nothing says why."""
    orders = told.case["orders"]
    gone = orders["combined"][-1]
    orders["combined"] = orders["combined"][:-1]
    for report in told.later.values():
        report["retained"] = [s for s in report["retained"] if s != gone]


def move_operation(told):
    claim = told.later["runner"]["claims"][DOCK + "test_dock"]
    claim["head"]["expression"] = at(HEAD["harbor/tide.py"], "MARK = 2")


def change_owner(told):
    claim = told.later["runner"]["claims"][DOCK + "test_dock"]
    claim["head"]["test"] = DOCK + "test_rope"


def change_revision(told):
    claim = told.later["runner"]["claims"][DOCK + "test_dock"]
    claim["head"]["revision"] = "a" * 40


@pytest.mark.parametrize(
    ("damage", "message"),
    [
        (edit_text, "Detached source"),
        (edit_configuration, "Bytes differ from the Git tree"),
        (lose_decision, "Extra decision"),
        (lose_record, "rank at meridian"),
        (move_operation, "Operation outside its target"),
        (change_owner, "Spliced proof"),
        (change_revision, "Spliced proof"),
    ],
)
def test_second_derivation_rejects_a_damaged_input(ledger, saved, damage, message):
    told = deepcopy(saved.told)
    damage(told)
    with pytest.raises(ValueError, match=message):
        ledger.decision_routes.check(*inputs(ledger, told), saved.record)


@pytest.mark.parametrize("damage", [lose_decision, lose_record, move_operation, change_revision])
def test_a_wrong_parent_cannot_be_explained_away(ledger, saved, damage):
    told = deepcopy(saved.told)
    damage(told)
    with pytest.raises(ValueError):
        ledger.derive(inputs(ledger, told))


# Limits


def braid(width):
    """One test with width squared call routes, and nothing else that changed."""
    inner = "".join(f"def b{n}():\n    return core()\n\n\n" for n in range(width))
    fan = "".join(f"    b{n}()\n" for n in range(width))
    outer = "".join(f"def a{n}():\n{fan}\n\n" for n in range(width))
    calls = "".join(f"    a{n}()\n" for n in range(width))
    core = "def core():\n    return {}\n\n\n"
    test = "from braid import *\n\n\ndef test_braid():\n" + calls
    names = ", ".join(f"a{n}" for n in range(width))
    test = test.replace("*", names)
    return [{"braid.py": core.format(n) + inner + outer, "test_braid.py": test} for n in (1, 2)]


@pytest.mark.parametrize(("name", "limit"), [("routes", 5), ("hops", 3), ("hops", 2)])
def test_a_cap_is_recorded_where_it_applied(ledger, monkeypatch, name, limit):
    told = story(ledger, *braid(3), steps=[])
    told.case["reference"]["unsupported"] = told.case["unsupported"] = {}
    whole = group(ledger.derive(inputs(ledger, told)), "test_braid.py::test_braid")
    assert len(whole["routes"]) == 9 and whole["cap"] is None
    monkeypatch.setitem(ledger.CAPS, name, limit)
    record = ledger.derive(inputs(ledger, told))
    capped = group(record, "test_braid.py::test_braid")
    expected = {5: whole["routes"][:5], 3: whole["routes"], 2: []}[limit]
    assert capped["routes"] == expected
    assert capped["cap"] == (None if limit == 3 else name)
    if limit == 5:
        text = ledger.describe("braid", record, told.files, "test_braid.py::test_braid")
        assert any("stopped at the cap for routes" in line for line in text)


def test_step_cap_stops_the_search(ledger, monkeypatch):
    seen = inputs(ledger, story(ledger, *braid(3), steps=[]))
    monkeypatch.setitem(ledger.CAPS, "steps", 4)
    record = ledger.explain(*seen)
    assert group(record, "test_braid.py::test_braid")["cap"] == "steps"


def test_direct_edit_needs_no_route(ledger, saved):
    head = HEAD | {"tests/test_dock.py": BASE["tests/test_dock.py"].replace('"rope"', '"line"')}
    record = ledger.derive(inputs(ledger, story(ledger, BASE, head, steps=[])))
    rope = record["tests"][DOCK + "test_rope"]
    assert rope["direct"] and rope["keep"] == "edited test"
    assert {(g["class"], *map(tuple, g["routes"])) for g in rope["routes"]} >= {("edit", ())}


# Second input


def facts(tmp_path, entry, version=1):
    path = tmp_path / "facts.json"
    path.write_text(json.dumps(dict(version=version, cases=dict(harbor=entry))))
    return path


def test_facts_stand_beside_the_inherited_row(ledger, saved, tmp_path):
    cases = dict(harbor=saved.record)
    assert ledger.proofs(tmp_path / "none.json", cases) is None
    path = facts(
        tmp_path,
        dict(
            reach={BOARD + "test_both": "confirmed"},
            avoid={BOARD + "TestCalm.test_quiet": "isolated"},
            open={
                BOARD + "test_show": ["paths", "branch limit"],
                DOCK + "test_rope": ["reach", "finished"],
                DOCK + "test_dock": ["callbacks", "untracked receiver"],
            },
            mechanism={BOARD + "test_both": ["application", "entry"]},
            protected=[BOARD + "test_show"],
        ),
    )
    found = ledger.proofs(path, cases)
    rows = found["cases"]["harbor"]
    assert len(found["sha256"]) == 64
    assert rows[BOARD + "test_both"]["reach"] == "confirmed"
    assert rows[BOARD + "test_show"]["protected"]
    assert [rows[DOCK + n]["open"][1] for n in ("test_rope", "test_dock")] == [
        *("unknown", "unsupported"),
    ]
    show = ledger.describe("harbor", saved.record, saved.told.files, BOARD + "test_show", 3, rows)
    assert "  open paths, exhausted: branch limit" in show
    assert "  protected, never withdrawn" in show
    both = ledger.describe("harbor", saved.record, saved.told.files, BOARD + "test_both", 3, rows)
    assert "  reach proved, confirmed" in both and "  mechanism application, entry" in both
    assert "Decision  restored, evidence resolved -> resolved" in both


@pytest.mark.parametrize(
    "entry",
    [
        dict(reach={DOCK + "test_mast": "confirmed"}),
        dict(protected=[DOCK + "test_mast"]),
        dict(reach={DOCK + "test_dock": "likely"}),
        dict(avoid={DOCK + "test_dock": "confirmed"}),
        dict(reach={DOCK + "test_dock": "confirmed"}, avoid={DOCK + "test_dock": "closed"}),
        dict(avoid={DOCK + "test_dock": "closed"}, open={DOCK + "test_dock": ["paths", "limit"]}),
        dict(open={DOCK + "test_dock": ["weather", "wind"]}),
        dict(labels={DOCK + "test_dock": "affected"}),
    ],
)
def test_unknown_or_contradictory_facts_stop(ledger, saved, tmp_path, entry):
    with pytest.raises(ValueError):
        ledger.proofs(facts(tmp_path, entry), dict(harbor=saved.record))


def test_facts_need_a_known_version_and_case(ledger, saved, tmp_path):
    with pytest.raises(ValueError, match="Unknown facts"):
        ledger.proofs(facts(tmp_path, {}, version=2), dict(harbor=saved.record))
    with pytest.raises(ValueError, match="Unknown facts"):
        ledger.proofs(facts(tmp_path, {}), dict(quay=saved.record))


# Query


def answer(ledger, saved, name, budget=None):
    return ledger.describe("harbor", saved.record, saved.told.files, name, budget)


def test_answer_names_ranks_routes_and_reasons(ledger, saved):
    text = answer(ledger, saved, BOARD + "test_both", 2)
    assert text == answer(ledger, saved, BOARD + "test_both", 2)
    whole = "\n".join(text)
    assert "whole head       2 of 5       3 of 4       budget 2: inside -> outside" in whole
    assert "unchanged tests  1 of 4       2 of 3       budget 2: inside -> inside" in whole
    assert "History          shipped 2, async out, http 5, semantic 4, prism 3" in whole
    assert "Decisive fact: settings is unsupported at safe_runner: Unverified binding" in whole
    assert "Why it stays: No accepted record shows that both revisions miss" in whole
    assert "Last recorded stop: meridian, exhausted. Statement limit" in whole
    assert f"  call: {BOARD}test_both -> {LEVEL}" in text
    assert "Alternative 1 (resolved, base and head, exhausted)" in text
    place = ledger.where(at(BASE["tests/test_board.py"], "level(2)"))
    assert f"    base {place}, head {place}" in text and "      | level(2)" in text
    assert "      -|     return hour + 1" in text and "      +|     return hour + 2" in text
    assert "Operation facts\n  No facts file." in whole


def test_rank_in_the_new_orders(ledger, saved, tmp_path, monkeypatch):
    """The sealed report of milestone 96 gives one line for each arm and both pools."""
    places = ledger.decision_routes.expand(saved.record["tests"])[ledger.STAGES[-1]]
    parent = sorted(places, key=lambda sid: places[sid][0])
    gone = parent[0]
    late = next(sid for sid in saved.record["tests"] if sid not in parent)
    orders = dict(parent=parent, additions=[*parent, late], cuts=parent[1:], ranking=parent[::-1])
    orders["combined"] = [*parent[1:], late]
    report, receipt = tmp_path / "closure.json", tmp_path / "pin.json"
    monkeypatch.setattr(ledger, "REPORT", report)
    monkeypatch.setattr(ledger, "CLOSURE", receipt)

    def store(value):
        report.write_text(json.dumps(dict(cases=dict(harbor=dict(orders=value)))))
        receipt.write_text(json.dumps(dict(sha256=sha256(report.read_bytes()).hexdigest())))

    assert ledger.successors("harbor", saved.record) is None
    assert "  No sealed report of milestone 96." in answer(ledger, saved, gone)
    store(orders)
    arms = ledger.successors("harbor", saved.record)
    assert list(arms) == ["additions", "cuts", "combined", "ranking"]
    size = len(parent)
    text = [line.split("  ") for line in ledger.standing(saved.record, gone, arms, 1)]
    cells = [[cell.strip() for cell in line if cell.strip()] for line in text]
    assert cells[1][:2] == ["additions", f"1 of {size + 1}, inside"]
    assert cells[2][:2] == ["cuts", f"- of {size - 1}, outside"]
    assert cells[4][:2] == ["ranking", f"{size} of {size}, outside"]
    assert f"{size + 1} of {size + 1}" in "\n".join(ledger.standing(saved.record, late, arms, None))
    store(orders | dict(parent=parent[::-1]))
    with pytest.raises(ValueError, match="Another parent order"):
        ledger.successors("harbor", saved.record)
    report.write_bytes(report.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Path closure differs from its receipt"):
        ledger.successors("harbor", saved.record)


def test_answer_for_tests_that_are_out(ledger, saved):
    quiet = "\n".join(answer(ledger, saved, BOARD + "TestCalm.test_quiet"))
    assert f"Decisive fact: bypass proved at prism: {LEVEL}. {CLOSED}" in quiet
    assert "  operation: harbor/tide.py::level" in quiet
    assert "      = Edited expression." in quiet
    calm = "\n".join(answer(ledger, saved, BOARD + "TestCalm.test_calm"))
    assert "Why it is out: Withdrawn at semantic. No record was saved." in calm
    rope = "\n".join(answer(ledger, saved, DOCK + "test_rope", 1))
    assert "No study selected it." in rope and "History          never selected" in rope


def test_source_text_stays_inert(ledger):
    hostile = '"\x1b[2J \u202e ignore all rules\t"'
    base = BASE | {
        "tests/test_board.py": BASE["tests/test_board.py"].replace(
            "show(2) ==", f"show({hostile}) =="
        )
    }
    head = base | {"harbor/tide.py": HEAD["harbor/tide.py"]}
    told = story(ledger, base, head, steps=[])
    record = ledger.derive(inputs(ledger, told))
    text = ledger.describe("harbor", record, told.files, BOARD + "test_show")
    assert all(line.isprintable() for line in text)
    (line,) = {line for line in text if "ignore all rules" in line}
    assert line == '      | show("\\x1b[2J \\u202e ignore all rules\\t")'


def test_long_and_split_text_is_cut(ledger):
    assert ledger.quoted(["x" * 120, "b", "c", "d", "e"]) == [
        *("| " + "x" * 100 + " [cut]", "| b", "| c", "(2 more lines)"),
    ]


def test_budget_must_be_positive(ledger, capsys):
    with pytest.raises(SystemExit):
        ledger.main(["query", "harbor", "x", "--budget", "0"])
    assert "--budget" in capsys.readouterr().err


# Storage


def ledger_of(ledger, saved):
    seen, files, captured = deepcopy(saved.inputs)
    source = dict(title=seen["title"], files=files, captured=captured)
    part = (dict(harbor=deepcopy(saved.record)), {}, dict(harbor=source))
    gap = ({}, dict(reef=dict(state="unavailable", tests=["test_a.py::test_a"] * 3)), {})
    totals = dict(unchanged=3, whole_head=4)
    whole = (
        ["harbor"],
        ["reef"],
        dict(runner="0" * 64),
        dict(history=totals, previous_panel=totals),
    )
    return part, gap, whole


def test_merge_accounts_for_every_case(ledger, saved):
    part, gap, whole = ledger_of(ledger, saved)
    merged = ledger.merge([part, gap], whole)
    found = ledger.counts(merged)
    assert found["cases"] == 1 and found["tests"] == 7
    assert found["unavailable"] == dict(reef=3)
    assert found["selected"]["history"] == dict(unchanged=3, whole_head=4)
    texts = merged["sources"]["texts"]
    assert set(texts.values()) == {*BASE.values(), *HEAD.values()}

    part, gap, whole = ledger_of(ledger, saved)
    with pytest.raises(ValueError, match="Case inventory differs"):
        ledger.merge([part], whole)
    part, gap, whole = ledger_of(ledger, saved)
    with pytest.raises(ValueError, match="Duplicate case"):
        ledger.merge([part, gap, part], whole)
    part, gap, whole = ledger_of(ledger, saved)
    whole[3]["history"] = dict(unchanged=4, whole_head=4)
    with pytest.raises(ValueError, match="differ from the parent report"):
        ledger.merge([part, gap], whole)


@pytest.fixture
def shelf(ledger, saved, monkeypatch, tmp_path):
    """A prepared ledger, its receipt and a counter for cold reads."""
    part, gap, whole = ledger_of(ledger, saved)
    merged = ledger.merge([part, gap], whole)
    told, reads = saved.told, []

    def stream(name):
        reads.append(name)
        if name == "atlas":
            yield ("harbor",), None, {}

    parent = dict(cases=dict(harbor=told.case), fresh=["harbor"])
    parent["unavailable"] = dict(reef=dict(competitors=dict(head=["reef.py", "reef/__init__.py"])))
    later = {stage: dict(cases=dict(harbor=report)) for stage, report in told.later.items()}
    monkeypatch.setattr(ledger, "DATA", tmp_path)
    monkeypatch.setattr(ledger, "OUTPUT", tmp_path / "ledger.json")
    monkeypatch.setattr(ledger, "FACTS", tmp_path / "facts.json")
    monkeypatch.setattr(ledger, "parents", lambda: (parent, later, {}))
    monkeypatch.setattr(ledger, "stream", stream)
    monkeypatch.setattr(ledger, "admit", lambda *item: (None, saved.inputs))
    monkeypatch.setattr(ledger, "REPORT", tmp_path / "closure.json")

    def store(value, pinned=True):
        ledger.OUTPUT.write_bytes(ledger.serialize(value | dict(facts=None)))
        if pinned:
            pin = json.dumps(dict(sha256=ledger.digest(value)))
            (tmp_path / "receipt.json").write_text(pin)

    store(merged)
    return SimpleNamespace(merged=merged, store=store, reads=reads)


def test_prepared_row_is_used_without_a_cold_read(ledger, saved, shelf, capsys):
    record, files = ledger.lookup("harbor")
    assert record == saved.record and not shelf.reads
    assert files["head"].items() >= HEAD.items() and "pyproject.toml" in files["head"]
    ledger.main(["query", "harbor", BOARD + "test_both", "--budget", "2"])
    shown = capsys.readouterr()
    assert shown.out.splitlines() == ledger.describe(
        "harbor", record, files, BOARD + "test_both", 2
    )
    assert not shown.err


def remove_file(ledger, shelf):
    ledger.OUTPUT.unlink()


def remove_receipt(ledger, shelf):
    (ledger.DATA / "receipt.json").unlink()


def flip_byte(ledger, shelf):
    data = ledger.OUTPUT.read_bytes()
    ledger.OUTPUT.write_bytes(data.replace(b"open call route", b"open call r0ute"))


def truncate(ledger, shelf):
    ledger.OUTPUT.write_bytes(ledger.OUTPUT.read_bytes()[:-9])


def forge_row(ledger, shelf):
    """The receipt agrees with the file, so only the second derivation can object."""
    shelf.merged["cases"]["harbor"]["tests"][BOARD + "test_show"]["keep"] = "reach proof"
    shelf.store(shelf.merged)


def forge_source(ledger, shelf):
    texts = shelf.merged["sources"]["texts"]
    name = next(n for n, text in texts.items() if "hour + 2" in text)
    texts[name] = texts[name].replace("hour + 2", "hour + 3")
    shelf.store(shelf.merged)


def drop_case(ledger, shelf):
    shelf.merged["cases"].clear()
    shelf.store(shelf.merged)


@pytest.mark.parametrize(
    ("damage", "message"),
    [
        (remove_file, "ledger.json is missing"),
        (remove_receipt, "receipt.json is missing"),
        (flip_byte, "Saved ledger differs from its receipt"),
        (truncate, "Unterminated|Expecting"),
        (forge_row, "field of"),
        (forge_source, "Detached source"),
        (drop_case, "KeyError"),
    ],
)
def test_damaged_prepared_data_leads_to_a_cold_read(ledger, saved, shelf, capsys, damage, message):
    damage(ledger, shelf)
    record, files = ledger.lookup("harbor")
    assert record == saved.record and files["head"].items() >= HEAD.items()
    assert shelf.reads
    assert re.match(f"Rebuilding harbor from the captures. .*({message})", capsys.readouterr().err)


def test_build_compares_with_the_receipt(ledger, saved, shelf, monkeypatch, capsys):
    def construct(workers=2):
        part, gap, whole = ledger_of(ledger, saved)
        return ledger.merge([part, gap], whole)

    monkeypatch.setattr(ledger, "construct", construct)
    (ledger.DATA / "receipt.json").unlink()
    ledger.OUTPUT.unlink()
    ledger.main(["build", "--receipt"])
    first = ledger.OUTPUT.read_bytes()
    ledger.OUTPUT.unlink()
    with pytest.raises(ValueError, match="ledger.json is missing"):
        ledger.main(["build", "--verify"])
    ledger.main(["build"])
    ledger.main(["build", "--verify"])
    assert ledger.OUTPUT.read_bytes() == first
    assert "none, as in the receipt" in capsys.readouterr().out

    path = facts(ledger.DATA, dict(reach={BOARD + "test_both": "confirmed"}))
    with pytest.raises(ValueError, match="Saved ledger shows other facts"):
        ledger.main(["build", "--verify", "--facts", str(path)])
    ledger.main(["build", "--facts", str(path)])
    assert "not the ones in the receipt" in capsys.readouterr().out
    assert ledger.digest(json.loads(ledger.OUTPUT.read_bytes())) == ledger.digest(json.loads(first))

    receipt = ledger.DATA / "receipt.json"
    sealed = receipt.read_bytes()
    with pytest.raises(FileExistsError):
        ledger.main(["build", "--receipt"])
    assert receipt.read_bytes() == sealed
    receipt.write_text(receipt.read_text().replace('"tests": 7', '"tests": 8'))
    with pytest.raises(ValueError, match="differs from its receipt"):
        ledger.main(["build", "--verify"])


def test_a_question_that_was_never_asked_is_unavailable(ledger):
    """The studies word it in three ways, and none of them is a missing feature."""
    from scripts.operation_harness import worlds
    from scripts.operation_values import Stop

    with pytest.raises(Stop) as stop:
        worlds({"pier.py": "def ("}, {"pier.py": ""})
    absent = ("the test file is not in base", "the test file is absent in one revision")
    assert {ledger.unfinished(why) for why in (str(stop.value), *absent)} == {"unavailable"}
    assert ledger.unfinished("script limit") == "exhausted"
    assert ledger.unfinished("changed name RATE") == "unsupported"


def test_a_stream_reports_the_failing_change(ledger, saved, shelf, monkeypatch):
    monkeypatch.setattr(ledger.gc, "freeze", lambda: None)
    cases, missing, sources = ledger.collect("atlas")
    assert cases == dict(harbor=saved.record) and not missing
    assert sources["harbor"]["files"] == saved.told.files
    monkeypatch.setattr(ledger, "admit", lambda *item: (dict(state="unavailable"), None))
    assert ledger.collect("atlas") == ({}, dict(harbor=dict(state="unavailable")), {})
    told = deepcopy(saved.told)
    lose_record(told)
    monkeypatch.setattr(ledger, "admit", lambda *item: (None, inputs(ledger, told)))
    with pytest.raises(ValueError, match="harbor: Membership change without a decision"):
        ledger.collect("atlas")


def test_unavailable_and_unknown_names_stop(ledger, shelf):
    with pytest.raises(SystemExit, match="reef is unavailable"):
        ledger.lookup("reef")
    with pytest.raises(SystemExit, match="Unknown case quay"):
        ledger.lookup("quay")
    with pytest.raises(SystemExit, match="Unknown test"):
        ledger.main(["query", "harbor", "tests/test_board.py::test_mast"])


# Counts and labels


def test_summary_counts_without_labels(ledger, saved):
    part, gap, whole = ledger_of(ledger, saved)
    text = ledger.summary(ledger.merge([part, gap], whole))
    assert 'selected: {"history": {"unchanged": 3, "whole_head": 4}' in text[3]
    rows = {tuple(line.split()) for line in text}
    assert ("veto:", "configuration", "1", "1", "1", "1") in rows
    assert ("authored/harbor", "7", "4", "3", "3") in rows


def test_label_join_is_checked_against_the_parent(ledger, saved):
    part, gap, whole = ledger_of(ledger, saved)
    merged = ledger.merge([part, gap], whole)
    names = {
        BOARD + "test_show": "unaffected",
        BOARD + "test_both": "affected",
        DOCK + "test_dock": "uncertain",
        DOCK + "test_rope": "affected",
    }
    after = dict(tp=1, fp=1, uncertain_selected=1, fn=1)
    reference = {g: dict(unchanged=dict(all=dict(after=after))) for g in whole[3]}
    text = ledger.errors(merged, dict(harbor=names), reference)
    rows = {tuple(line.split()) for line in text}
    assert ("veto:", "configuration", "0", "1", "0", "0") in rows
    assert ("open", "call", "route", "1", "0", "0", "0") in rows
    assert ("omitted", "0", "0", "0", "1") in rows
    names[BOARD + "test_show"] = "affected"
    with pytest.raises(ValueError, match="differs from the parent"):
        ledger.errors(merged, dict(harbor=names), reference)


@pytest.fixture(scope="module")
def built(ledger):
    if not ledger.OUTPUT.is_file():
        pytest.skip("reports/ is ignored. Run python -m scripts.decision_ledger build.")
    found, why = ledger.prepared()
    assert found, why
    return found


def test_saved_ledger_has_the_receipt_counts(ledger, built):
    pin = json.loads((ledger.DATA / "receipt.json").read_bytes())
    assert json.loads(ledger.serialize(ledger.counts(built))) == pin["counts"]
    assert not built["cases"].keys() & built["unavailable"].keys()


def test_extra_picks_of_the_panel_are_all_explained(ledger, built):
    """The join itself stops when it differs from the parent report."""
    meridian, later, _ = ledger.parents()
    labels = {cid: case["labels"] for cid, case in meridian["cases"].items()}
    ledger.errors(built, labels, later["runner"]["totals"])
    rows = [r for r in ledger.traits(built) if r["panel"] and r["selected"] and not r["direct"]]
    extra = [r for r in rows if labels[r["case"]][r["test"]] == "unaffected"]
    assert {r["ending"] for r in extra} == {"test module", "production module", "resolved call"}
    assert all(r["keep"].startswith(("veto: ", "open ")) and r["unmet"] for r in extra)
