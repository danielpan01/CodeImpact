"""Follow a container slot and its original referent as two distinct histories."""

import json
from pathlib import Path

import pytest

RED = "test_palette.py::test_red"
RELAY = "tests/test_static_analysis.py::test_topic_relays"
DRIVER = "paints/palette.py"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def inputs(*, package=False, direct=False):
    from scripts import evaluate_object_mutation as prior

    pair, sources = prior.example(package=package, direct=direct)
    ctor = "Chip" if direct else "ink.Swatch"
    program = f"""
    def accept(self, item):
        box = {{"active": item}}
        saved = box["active"]
        box["active"] = {ctor}("other", tone="False")
        saved.paint()
        box["active"] = saved
        self.link.set_ink(box["active"].read())
"""
    for rev in pair.base, pair.head:
        rev.files[DRIVER] = rev.files[DRIVER].replace(prior.ACCEPT, program)
    return pair, sources


def options(pair, sources, runner=None):
    from scripts.check_prism import authored_runner
    from scripts.evaluate_dependency_lifecycle import authored_bindings
    from scripts.evaluate_fixture_activation import pins

    runner = runner or authored_runner(pair)
    return dict(
        runner=runner,
        sources=sources,
        bindings=authored_bindings(pair, runner, sources),
        pins=pins(pair, runner),
    )


def propose(pair, opts):
    from scripts import container_alias

    return container_alias.propose(pair, runner=opts["runner"], sources=opts["sources"])


def red(pair, sources):
    from scripts import container_alias_check

    opts = options(pair, sources)
    proof = propose(pair, opts)
    result = container_alias_check.verify(pair, proof, **opts)
    assert result["status"] == "verified"
    return result["tests"][RED]


def ink(view):
    (write,) = [e for e in view["events"] if e["kind"] == "write" and e["field"] == "ink"]
    return write["value"]


@pytest.mark.parametrize("direct", [True, False])
@pytest.mark.parametrize("package", [True, False])
def test_restoring_a_slot_preserves_the_mutation_through_a_saved_alias(package, direct):
    from scripts import evaluate_object_mutation as prior

    pair, sources = inputs(package=package, direct=direct)
    opts = options(pair, sources)
    old = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    assert old["tests"][RED]["status"] == "withheld"
    row = red(pair, sources)
    assert row["status"] == "conditional"
    for side in "base", "head":
        view = row[side]
        (summary,) = view["observations"]
        assert summary["reference"] == "restored" and summary["state"] == "changed"
        assert summary["location"]["key"] == "active"
        assert ink(view)["value"] == "teal"
        assert ink(view)["object"]["allocation"] == summary["allocation"]
        assert ink(view)["object_write"] == summary["fields"]["tone"]["last"]
        assert len(summary["history"]) == 3


def change(pair, old, new):
    text = pair.head.files[DRIVER]
    assert old in text
    pair.head.files[DRIVER] = text.replace(old, new, 1)


def program(*lines, extra=""):
    pair, sources = inputs()
    text = pair.head.files[DRIVER]
    start = text.index("        box = ")
    pair.head.files[DRIVER] = text[:start] + "".join(f"        {s}\n" for s in lines) + extra
    return pair, sources


def events(view, kind):
    return [e for e in view["events"] if e["kind"] == kind]


def archive():
    from codeimpact.models import AnalysisRequest
    from scripts import prism_screen
    from scripts.evaluate_fixture_activation import _runner

    file = "prism_157.json"
    assert file in prism_screen.sealed_files()
    source = json.loads((prism_screen.DATA / file).read_bytes())
    return AnalysisRequest.model_validate(source["inputs"]), _runner(source)


def test_same_name_is_not_evidence_of_the_same_dictionary_or_resumption():
    from scripts import evaluate_container_alias as study
    from scripts import evaluate_object_mutation as prior

    pair, runner = archive()
    old = prior.review(pair, runner)
    result = study.review(pair, runner)
    assert result["status"] == "verified"
    assert len(result["tests"]) == 7
    for sid, row in result["tests"].items():
        assert row["status"] == "withheld" and "operation" not in row
        for side in "base", "head":
            view = row[side]
            if sid != RELAY:
                assert "container_sites" not in view
                continue
            info = view.pop("container_sites")
            assert view["status"] == "unbound-parent" and view["events"] == []
            mapping, region = info["mapping"], info["lifetime"]
            assert info["status"] == "syntax-only"
            assert mapping["container"] is mapping["shared"] is None
            assert mapping["key"] == "use_sim_time" and mapping["parameter"] == "parameters"
            assert [mapping[k][0] for k in ("guard", "fresh", "write", "returned")] == [
                61,
                62,
                64,
                65,
            ]
            assert [(c["local"], c["site"][0]) for c in mapping["calls"]] == [
                ("launch_arguments", 97),
                ("parameters", 161),
                ("parameters", 209),
                ("parameters", 253),
            ]
            assert [
                region[k][0] for k in ("saved", "replaced", "before", "suspend", "assignment")
            ] == [124, 125, 128, 130, 138]
            assert [s[0] for s in region["after"]] == [133, 135]
            assert region["resumed"] is region["restored"] is None
            assert region["finally_guarded"] is False
    assert result == old


@pytest.mark.parametrize("sequence", [True, False])
def test_second_name_tracks_container_writes_and_linked_object_aliases(sequence):
    from scripts.evaluate_container_alias import example

    pair, sources = example(sequence=sequence)
    view = red(pair, sources)["head"]
    history = view["events"]
    (record,) = view["observations"]
    start, replace, restore = record["history"]
    original = record["allocation"]
    assert history[start]["layout"] == ("list" if sequence else "dict")
    assert record["location"] == dict(container=start, key=0 if sequence else "active")
    first, second = events(view, "slot-read")
    assert first["allocation"] == second["allocation"] == original
    assert first["source"] == start and second["source"] == restore
    assert history[replace]["previous"] == start and history[restore]["previous"] == replace
    assert history[replace]["value"]["allocation"] != original
    assert history[restore]["value"]["allocation"] == original
    assert [e["value"]["container"] for e in events(view, "container-alias")] == [start, start]
    assert history[ink(view)["object"]["slot_read"]] == second
    tone = record["fields"]["tone"]
    assert history[tone["initial"]]["value"]["value"] == "False"
    assert tone["changed_at"] == tone["last"] == ink(view)["object_write"]


@pytest.mark.parametrize(
    ("action", "state", "expected"),
    [
        ("pass", "preserved", "False"),
        ("saved.tone = prior", "preserved", "False"),
        ('saved.paint(color="blue")', "changed", "blue"),
        ("saved.paint()\n        saved.tone = prior", "restored", "False"),
        (
            'saved.paint()\n        saved.tone = prior\n        saved.tone = "violet"',
            "changed",
            "violet",
        ),
        (
            'saved.paint()\n        saved.tone = prior\n        saved.name = "other"',
            "changed",
            "False",
        ),
        ("saved.extra = None", "changed", "False"),
    ],
)
def test_state_covers_all_fields_at_the_observation(action, state, expected):
    pair, sources = inputs()
    change(pair, "saved.paint()", "prior = saved.tone\n        " + action)
    view = red(pair, sources)["head"]
    (record,) = view["observations"]
    assert (record["reference"], record["state"]) == ("restored", state)
    assert ink(view)["value"] == expected
    if action == "saved.extra = None":
        track = record["fields"]["extra"]
        assert track["initial"] is None and track["changed_at"] == track["last"]
    if state == "restored":
        tone = record["fields"]["tone"]
        assert tone["initial"] < tone["changed_at"] < tone["last"]
        assert tone["last"] == ink(view)["object_write"]
        assert view["events"][tone["last"]]["value"]["binding_site"] == view["events"].index(
            events(view, "scalar-snapshot")[0]
        )


@pytest.mark.parametrize(
    ("initial", "final", "state"),
    [
        ("False", "0", "changed"),
        ("0", "False", "changed"),
        ("False", "False", "preserved"),
        ("False", "None", "changed"),
        ("None", "None", "preserved"),
    ],
)
def test_state_comparison_preserves_types_and_starts_at_insertion(initial, final, state):
    pair, sources = program(
        f"item.tone = {initial}",
        "box = [item]",
        f"box[0].tone = {final}",
        "self.link.set_ink(box[0].tone)",
    )
    view = red(pair, sources)["head"]
    (record,) = view["observations"]
    assert record["state"] == state and record["reference"] == "retained"
    track = record["fields"]["tone"]
    assert view["events"][track["initial"]]["kind"] == "object-mutation"
    assert track["last"] == ink(view)["object_write"]
    assert len(events(view, "slot-read")) == 2


def test_reference_and_state_are_per_slot_and_per_container():
    pair, sources = program(
        'one = {"x":item,"y":item}',
        'two = {"x":item}',
        "alias = one",
        'alias["x"] = ink.Swatch("other", tone="False")',
        'two["x"].paint()',
        'self.first = one["x"].read()',
        'self.second = one["y"].read()',
        'self.link.set_ink(two["x"].read())',
    )
    view = red(pair, sources)["head"]
    a, b, c = view["observations"]
    assert [e["reference"] for e in (a, b, c)] == ["replaced", "retained", "retained"]
    assert a["location"]["container"] == b["location"]["container"] != c["location"]["container"]
    assert a["fields"] == b["fields"] == c["fields"]
    assert all(e["state"] == "changed" for e in (a, b, c))
    values = {e["field"]: e["value"] for e in events(view, "write")}
    assert values["first"]["value"] == "False"
    assert values["second"]["value"] == ink(view)["value"] == "teal"
    assert values["first"]["object"]["allocation"] != a["allocation"]


def test_project_field_restored_from_a_list_retains_the_new_tone():
    pair, sources = program(
        "self.current = item",
        "self.box = [self.current]",
        'self.current = ink.Swatch("other", tone="False")',
        "self.box[0].paint()",
        "self.current = self.box[0]",
        "self.link.set_ink(self.current.read())",
    )
    view = red(pair, sources)["head"]
    field, slot = view["observations"]
    assert field["location"] == {"field": "current"}
    assert field["reference"] == "restored" and slot["reference"] == "retained"
    assert slot["state"] == field["state"] == "changed"
    assert len(field["history"]) == 3 and len(slot["history"]) == 1
    assert field["allocation"] == slot["allocation"] == ink(view)["object"]["allocation"]


def test_new_slot_added_after_mutation_gets_its_own_baseline():
    view = red(
        *program(
            "box = {}",
            'box["early"] = item',
            "item.paint()",
            'box["late"] = item',
            'self.link.set_ink(box["late"].tone)',
        )
    )["head"]
    early, late = view["observations"]
    assert early["state"] == "changed" and late["state"] == "preserved"
    assert early["fields"]["tone"]["last"] == late["fields"]["tone"]["initial"]
    assert all(e["previous"] is None for e in events(view, "slot-write"))


def test_rebinding_the_name_does_not_restore_an_old_container():
    view = red(
        *program(
            "box = [item]",
            "mirror = box",
            'box[0] = ink.Swatch("x", tone="new")',
            "box = [item]",
            "box[0].paint()",
            "self.link.set_ink(mirror[0].read())",
        )
    )["head"]
    left, right = view["observations"]
    assert left["reference"] == "replaced" and right["reference"] == "retained"
    assert ink(view)["value"] == "new"
    assert (
        events(view, "container-alias")[-1]["previous"]["container"]
        == left["location"]["container"]
    )


def test_constructor_beyond_the_pending_call_limit_cannot_complete_a_slot_write():
    view = red(
        *program(
            "box = [item]",
            "box[0].paint(color=self.swap(box))",
            extra="""
    def swap(self, cells):
        cells[0] = ink.Swatch("other", tone="amber")
        return "blue"
""",
        )
    )["head"]
    assert view["status"] == "call-limit" and "observations" not in view
    assert not events(view, "slot-write") and not events(view, "object-mutation")


def test_writing_a_slot_during_argument_evaluation_cannot_redirect_a_pending_method():
    view = red(
        *program(
            "box = [item]",
            'other = ink.Swatch("other", tone="amber")',
            "box[0].paint(color=self.swap(box, other))",
            "self.latest = box[0].tone",
            "self.link.set_ink(item.tone)",
            extra="""
    def swap(self, cells, replacement):
        cells[0] = replacement
        return "blue"
""",
        )
    )["head"]
    history = view["events"]
    (read, after) = events(view, "slot-read")
    (put,) = events(view, "slot-write")
    (mutation,) = events(view, "object-mutation")
    assert read["allocation"] == mutation["allocation"] != after["allocation"]
    assert history.index(read) < history.index(put) < history.index(mutation) < history.index(after)
    assert put["caller"].endswith(".swap")
    assert ink(view)["value"] == "blue"
    assert (
        next(e["value"]["value"] for e in events(view, "write") if e["field"] == "latest")
        == "amber"
    )


def test_returned_container_alias_and_called_method_share_one_table():
    view = red(
        *program(
            "cells = self.wrap(item)",
            "self.box = cells",
            "self.paint_box(self.box)",
            'self.link.set_ink(cells["here"].read())',
            extra="""
    def wrap(self, item):
        return {"here": item}

    def paint_box(self, other):
        other["here"].paint()
""",
        )
    )["head"]
    first, second = events(view, "slot-read")
    assert first["caller"].endswith(".paint_box") and second["caller"].endswith(".accept")
    assert first["source"] == second["source"] == first["container"] == second["container"]
    assert ink(view)["value"] == "teal"


@pytest.mark.parametrize(
    ("statement", "reason"),
    [
        ("box = {**item}", "open-container"),
        ('box = {"x":item,"x":item}', "open-container"),
        ("box = {1:item}", "open-key"),
        ("box = {item:item}", "open-key"),
        ('box = {"":item}', "open-key"),
        ("box = [*item]", "open-element"),
        ("box = [[item]]", "open-element"),
        ("box = [item.tone]", "open-element"),
        ("box = [self]", "open-element"),
        ("box = [item.read()]", "open-element"),
        ("box = [item,item,item,item,item,item,item,item,item]", "open-container"),
        ("box[0] = box", "open-element"),
        ("box[0] = False", "open-element"),
        ("box[1] = item", "missing-slot"),
        ("box[-1] = item", "open-index"),
        ("box[0:1] = item", "open-index"),
        ("box[False].paint()", "open-index"),
        ("box[1].paint()", "missing-slot"),
        ("box[item].paint()", "open-index"),
        ("box[0].missing()", "unknown-object-method"),
        ('box[0].paint("bad")', "rejected-arguments"),
        ("box[0].tone = item", "open-object-value"),
        ("box[0].read = None\n        item.read()", "shadowed-object-method"),
        ("box = item", "open-alias"),
        ("box = box[0].tone", "open-alias"),
        ("box.append(item)", "different-receiver"),
    ],
)
def test_open_or_interrupted_prefix_cannot_claim_restoration(statement, reason):
    pair, sources = program(
        "box = [item]", statement, "box[0] = item", "self.link.set_ink(item.read())"
    )
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    head = row["head"]
    assert head["status"] == reason
    assert "observations" not in head and not events(head, "activate")


def test_limits_allow_eight_elements_and_updates_but_no_ninth_slot():
    text = ", ".join(f'"k{i}":item' for i in range(8))
    pair, sources = program(
        "box = {" + text + "}", 'box["k0"] = item', 'self.link.set_ink(box["k0"].read())'
    )
    head = red(pair, sources)["head"]
    assert len(head["observations"]) == 8
    change(pair, 'box["k0"] = item', 'box["ninth"] = item')
    row = red(pair, sources)
    assert row["head"]["status"] == "container-limit" and "operation" not in row


@pytest.mark.parametrize(
    "interruption",
    [
        "yield",
        "raise Exception()",
        "if saved: return",
        "try:\n            saved.paint()\n        finally:\n            pass",
    ],
)
def test_suspended_or_exceptional_control_flow_does_not_prove_restoration(interruption):
    pair, sources = inputs()
    change(pair, "saved.paint()", interruption)
    row = red(pair, sources)
    assert row["status"] == "withheld" and "operation" not in row
    assert "observations" not in row["head"]


def test_event_budget_never_publishes_a_partial_history():
    pair, sources = inputs()
    change(pair, "saved.paint()", "\n        ".join(["saved.paint()"] * 8))
    row = red(pair, sources)
    assert row["status"] == "withheld" and "observations" not in row["head"]


def forged(pair, opts, proof, sid):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import container_alias_check

    proof["links"][sid] = canonical_hash([proof["parent"]["links"][sid], proof["tests"][sid]])
    assert container_alias_check.verify(pair, proof, **opts) == dict(status="unverified")


@pytest.mark.parametrize(
    "key",
    [
        "allocation",
        "container",
        "slot",
        "index_type",
        "history",
        "reference",
        "state",
        "extra",
        "missing",
        "last",
        "initial",
        "change",
        "entry",
        "slot_write",
        "slot_source",
        "previous",
        "read",
        "alias",
        "caller",
        "operation",
        "parent",
        "links",
        "order",
        "snapshot",
    ],
)
def test_relinking_cannot_hide_changed_locations_writes_or_restoration(key):
    from scripts.evaluate_container_alias import example

    pair, sources = example(package=True, sequence=True)
    opts = options(pair, sources)
    claim = json.loads(json.dumps(propose(pair, opts)))
    row = claim["tests"][RED]
    head = row["head"]
    (summary,) = head["observations"]
    tone = summary["fields"]["tone"]
    first, replace, restore = summary["history"]
    history = head["events"]
    saved, used = events(head, "slot-read")
    if key == "allocation":
        summary["allocation"] = history[replace]["value"]["allocation"]
    elif key == "container":
        summary["location"]["container"] += 1
    elif key == "slot":
        summary["location"]["key"] = 1
    elif key == "index_type":
        summary["location"]["key"] = False
    elif key == "history":
        summary["history"].pop(1)
    elif key == "reference":
        summary["reference"] = "retained"
    elif key == "state":
        summary["state"] = "restored"
    elif key == "extra":
        summary["global"] = True
    elif key == "missing":
        head["observations"] = []
    elif key == "last":
        tone["last"] = tone["initial"]
    elif key == "initial":
        tone["initial"] = None
    elif key == "change":
        tone["changed_at"] = None
    elif key == "entry":
        history[first]["entries"][0]["site"][0] += 1
    elif key == "slot_write":
        history[restore]["value"]["allocation"] = history[replace]["value"]["allocation"]
    elif key == "slot_source":
        used["source"] = saved["source"]
    elif key == "previous":
        history[restore]["previous"] = first
    elif key == "read":
        used["allocation"] = history[replace]["value"]["allocation"]
    elif key == "alias":
        events(head, "container-alias")[1]["value"]["container"] += 1
    elif key == "caller":
        saved["caller"] = RED
    elif key == "operation":
        row["operation"]["base"]["value"]["object"].pop("slot_read")
    elif key == "parent":
        claim["parent"]["tests"][RED]["status"] = "local"
    elif key == "links":
        claim["links"]["extra"] = "missing"
    elif key == "order":
        history.reverse()
    elif key == "snapshot":
        events(head, "scalar-snapshot")[0]["value"]["object_write"] += 1
    forged(pair, opts, claim, RED)


def test_relinked_archive_cannot_claim_specific_sharing_or_restoration():
    pair, runner = archive()
    opts = options(pair, dict(base=None, head=None), runner)
    raw = json.dumps(propose(pair, opts))
    for label in ("restored", "resumed", "guard", "after", "calls", "shared", "fresh"):
        proof = json.loads(raw)
        sites = proof["tests"][RELAY]["head"]["container_sites"]
        if label in ("restored", "resumed"):
            sites["lifetime"][label] = True
        elif label == "after":
            sites["lifetime"]["after"].pop()
        elif label == "calls":
            sites["mapping"]["calls"].reverse()
        elif label == "shared":
            sites["mapping"]["shared"] = False
        else:
            sites["mapping"][label][0] += 1
        forged(pair, opts, proof, RELAY)


@pytest.mark.parametrize("change_source", ["pin", "side", "missing", "file"])
def test_pin_checks_precede_container_claims(change_source):
    from scripts import container_alias_check

    pair, sources = inputs(package=True)
    opts = options(pair, sources)
    if change_source == "side":
        opts["bindings"]["head"] = opts["bindings"]["base"]
    elif change_source == "missing":
        opts["bindings"]["head"] = None
    elif change_source == "file":
        sources["head"]["files"]["pigment/surface.py"] += "\n# new text\n"
    else:
        opts["bindings"]["head"]["files"]["pigment/surface.py"] = "0" * 64
    assert container_alias_check.verify(pair, propose(pair, opts), **opts) == dict(
        status="unverified"
    )


def test_reconstruction_has_no_dependency_on_the_forward_tables(monkeypatch):
    from scripts import container_alias, container_alias_check, object_mutation

    pair, sources = inputs()
    opts = options(pair, sources)
    proof = json.loads(json.dumps(propose(pair, opts)))

    def reject(*args, **kwargs):
        pytest.fail("forward implementation used by verifier")

    for mod, key in [
        (container_alias, "observations"),
        (container_alias, "propose"),
        (container_alias.Forward, "read"),
        (container_alias.Forward, "write"),
        (object_mutation, "propose"),
    ]:
        monkeypatch.setattr(mod, key, reject)
    result = container_alias_check.verify(pair, proof, **opts)
    assert result["status"] == "verified" and result["tests"] == proof["tests"]
    assert container_alias_check.verify(pair, None, **opts) == dict(status="unverified")


def test_existing_object_results_remain_unchanged_without_containers():
    from scripts import evaluate_object_mutation as prior

    pair, sources = prior.example()
    for action in (prior.CHANGE, "alias.missing()"):
        change(pair, prior.CHANGE, action)
        opts = options(pair, sources)
        original = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
        assert red(pair, sources) == original["tests"][RED]


def test_controls_are_deterministic_and_do_not_run_production_analysis(monkeypatch):
    from codeimpact import analyzer
    from scripts import evaluate_container_alias as study

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected production call")

    monkeypatch.setattr(analyzer.Index, "__init__", forbidden)
    results = study.examples()
    assert results == study.examples(reverse=True)
    assert results["stale"] == dict(status="unverified")
    for label in ("shadow", "missing", "dynamic", "escape", "unbound"):
        assert results[label]["tests"][RED]["status"] == "withheld"
    for label, expected in {
        "retained": ("retained", "changed", "teal"),
        "restored": ("restored", "changed", "teal"),
        "rollback": ("restored", "restored", "False"),
        "replaced": ("replaced", "changed", "False"),
    }.items():
        view = results[label]["tests"][RED]["head"]
        (summary,) = view["observations"]
        assert (summary["reference"], summary["state"], ink(view)["value"]) == expected
    assert results["unchanged"]["tests"][RED]["status"] == "unproved"
    assert study.demo() == study.demo(reverse=True)
    trace = study.trace()
    assert trace == study.trace(reverse=True)
    assert trace.count("Restoration unknown") == 2


def test_comparison_retains_orders_independently_of_labels():
    from copy import deepcopy

    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_container_alias as study
    from scripts import evaluate_object_mutation as prior

    pair, sources = inputs()
    runner = options(pair, sources)["runner"]
    records = {
        k: dict(label="unknown", direct_edit=False) for k in (RED, "test_palette.py::test_blue")
    }
    case = dict(
        orders=dict(combined=[]),
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        direct=[],
        labels=dict.fromkeys(records, "unknown"),
    )
    parent = dict(cases={"example": case}, unavailable={})
    sample = dict(review_data=runner["extra"], revisions=runner["revisions"])
    inputs_data = [(("example", "", pair, records, {}), {}, dict(capture=sample))]
    snapshot = deepcopy(parent)
    previous = prior.compare(parent, inputs_data)
    result = study.compare(parent, inputs_data)
    assert parent == snapshot
    assert result["path_cases"]["example"]["historical_order"] == []
    assert result["container_alias"]["example"]["tests"][RED]["status"] == "withheld"
    records[RED]["label"] = case["labels"][RED] = "unaffected"
    assert study.compare(parent, inputs_data, reverse=True) == result
    result.pop("container_alias")
    assert result == previous


def test_existing_keyword_capture_is_fresh_but_references_the_same_object():
    from scripts import evaluate_object_mutation as prior

    pair, sources = program(
        "self.visit(active=item)",
        extra="""
    def visit(self, **cells):
        saved = cells["active"]
        cells["active"] = ink.Swatch("other", tone="amber")
        saved.paint()
        cells["active"] = saved
        self.link.set_ink(cells["active"].tone)
""",
    )
    opts = options(pair, sources)
    previous = prior.review(pair, opts["runner"], sources=sources, bindings=opts["bindings"])
    view = red(pair, sources)["head"]
    (track,) = view.pop("observations")
    assert view == previous["tests"][RED]["head"]
    assert track["reference"] == "restored" and track["state"] == "changed"
    capture, swap, restore = track["history"]
    assert view["events"][capture]["kind"] == "capture"
    assert view["events"][swap]["capture"] == view["events"][restore]["capture"] == capture
    assert ink(view)["object"]["entry"] == restore and ink(view)["value"] == "teal"


def test_scalar_in_a_captured_slot_does_not_restore_an_object():
    view = red(
        *program(
            "self.visit(active=item)",
            extra="""
    def visit(self, **cells):
        saved = cells["active"]
        cells["active"] = "False"
        self.link.set_ink(saved.tone)
""",
        )
    )["head"]
    (record,) = view["observations"]
    assert record["reference"] == "replaced" and record["state"] == "preserved"


def test_returned_object_method_exposes_a_slot_change_to_its_caller():
    pair, sources = program(
        "box = [item]",
        'other = ink.Swatch("other", tone="amber")',
        "box[0].swap(box, other)",
        "self.link.set_ink(box[0].read())",
    )
    sources["head"]["files"]["pigment.py"] += """
    def swap(self, holder, other):
        holder[0] = other
        self.tone = "teal"
"""
    view = red(pair, sources)["head"]
    swap, read = events(view, "method-return")
    (write,) = events(view, "slot-write")
    assert swap["slot_writes"] == [view["events"].index(write)]
    assert write["caller"] == swap["caller"] and "slot_writes" not in read
    assert swap["mutations"] == [view["events"].index(events(view, "object-mutation")[0])]
    assert swap["allocation"] != read["allocation"] and ink(view)["value"] == "amber"
    assert view["observations"][0]["state"] == "changed"


def test_terminal_slot_read_is_owned_by_the_activated_closure():
    pair, sources = program("self.box = [item]", "self.box[0].paint()")
    change(pair, '"ink": "cyan"', '"ink": self.box[0].tone')
    row = red(pair, sources)
    view = row["head"]
    value = row["operation"]["head"]["value"]
    read = view["events"][value["object"]["slot_read"]]
    assert read["caller"] == row["operation"]["target"] == view["target"]
    assert read["caller"].endswith(".send.render") and value["value"] == "teal"
    assert value["object_write"] == view["observations"][0]["fields"]["tone"]["last"]


def test_unsupported_scalar_method_looks_up_a_slot_only_once():
    head = red(*program("box = [item]", "box[0].tone.strip()"))["head"]
    assert head["status"] == "different-receiver"
    assert len(events(head, "slot-read")) == 1
    assert "observations" not in head
