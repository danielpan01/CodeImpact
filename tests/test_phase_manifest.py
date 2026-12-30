"""Rehearse a study phase on authored files: freeze, interrupt, recover and tamper."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ORDER = ["ferry", "lantern", "orchard"]
TREE = {
    "lab/__init__.py": "from .tide import level\n",
    "lab/run.py": "import json\nfrom lab import tide\n\ndef f():\n    from tool.gauge import it\n",
    "lab/tide.py": "import numbers_of_wind\n\ndef level():\n    from . import shore\n",
    "lab/shore.py": "try:\n    from lab import harbor\nexcept ImportError:\n    harbor = None\n",
    "lab/unused.py": "raise SystemExit\n",
    "src/tool/__init__.py": "",
    "src/tool/gauge.py": "from tool.scale import *\n",
    "src/tool/scale.py": "import pytest\n",
    "data/cases/ferry.json": "{}\n",
    "data/cases/deep/lantern.json": "[]\n",
    "data/plan.md": "Twelve and twelve.\n",
    "data/reviews/first.json": '{"ferry":"affected"}\n',
}


@pytest.fixture
def phase(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    monkeypatch.setenv("PYTHONHASHSEED", "11")
    from scripts import phase_manifest

    return phase_manifest


@pytest.fixture
def root(tmp_path):
    for name, text in TREE.items():
        path = tmp_path / "study" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return tmp_path / "study"


@pytest.fixture
def folder(tmp_path):
    return tmp_path / "phase"


def sources(case):
    return dict(base={"a.py": f"# {case}\n"}, head={"a.py": f"# {case}\n", "b.py": "x = 1\n"})


def plan(**changes):
    return (
        dict(
            phase="rehearsal",
            grammar="tide-v1",
            order=ORDER,
            entries=["lab.run"],
            inputs=["data/cases", "data/plan.md"],
            sources={case: sources(case) for case in ORDER},
            overlap={
                "project": dict(current={c: [f"own/{c}"] for c in ORDER}, earlier=["own/mill"]),
            },
            reviews=["data/reviews"],
            settings=dict(fixtures=True),
            resources=dict(steps=60_000),
            scoring=dict(cuts=[1, 3], seed=438),
        )
        | changes
    )


def picks(case):
    return dict(order=[f"{case}::test_a", f"{case}::test_b"])


def fill(phase, attempt, cases=ORDER, payload=picks):
    for case in cases:
        phase.record(attempt, case, payload(case), sources(case))


@pytest.fixture
def finished(phase, root, folder):
    phase.freeze(folder, plan(), root)
    fill(phase, phase.reserve(folder, root=root))
    return folder


def saved(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir()}


# Freeze


def test_every_section_is_pinned_and_written_once(phase, root, folder):
    digest = phase.freeze(folder, plan(), root)
    raw = (folder / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    assert digest == hashlib.sha256(raw).hexdigest()
    assert set(manifest) == set(phase.PLAN) | {"version", "modules", "packages", "interpreter"}
    assert manifest["order"] == ORDER and manifest["grammar"] == "tide-v1"
    assert manifest["scoring"] == dict(cuts=[1, 3], seed=438)
    assert manifest["interpreter"]["hash_seed"] == "11"
    text = TREE["data/plan.md"].encode()
    assert manifest["inputs"]["files"]["data/plan.md"] == dict(
        bytes=len(text), sha256=hashlib.sha256(text).hexdigest()
    )
    assert set(manifest["inputs"]["files"]) == {k for k in TREE if "/cases/" in k} | {
        "data/plan.md"
    }
    assert set(manifest["reviews"]["files"]) == {"data/reviews/first.json"}
    assert manifest["sources"]["ferry"]["head"]["files"] == 2
    assert manifest["overlap"]["project"]["earlier"] == ["own/mill"]
    for again in (plan(), plan(grammar="tide-v2")):
        with pytest.raises(ValueError, match="in use"):
            phase.freeze(folder, again, root)
    assert (folder / "manifest.json").read_bytes() == raw
    assert phase.status(folder, root)["state"] == "frozen"


def test_the_digest_ignores_how_the_plan_is_spelled(phase, root, tmp_path):
    first = phase.freeze(tmp_path / "one", plan(), root)
    turned = dict(reversed(plan().items())) | dict(inputs=["data/plan.md", "data/cases"])
    turned["sources"] = {
        case: {side: dict(reversed(files.items())) for side, files in sources(case).items()}
        for case in reversed(ORDER)
    }
    assert phase.freeze(tmp_path / "two", turned, root) == first
    assert phase.freeze(tmp_path / "three", plan(order=ORDER[::-1]), root) != first


def test_modules_follow_every_import_statement(phase, root, folder):
    phase.freeze(folder, plan(), root)
    manifest = json.loads((folder / "manifest.json").read_bytes())
    code = {k for k in TREE if k.endswith(".py")}
    # The absent sibling, the unused module and the standard library are no pins.
    assert set(manifest["modules"]) == code - {"lab/unused.py"}
    assert set(manifest["packages"]) == {"numbers_of_wind", "pytest"}
    assert manifest["packages"]["numbers_of_wind"] == "absent"


def test_imported_repository_files_are_covered(phase, tmp_path):
    """The static walk has to find every module that a real entry loads."""
    code = (
        "import json, sys\n"
        "from scripts import phase_manifest as phase\n"
        "files, _ = phase.closure(phase.ROOT, ['scripts.operation_bypass'])\n"
        "from scripts import operation_bypass\n"
        "print(json.dumps([sorted(files), sorted(phase.loaded(phase.ROOT))]))\n"
    )
    output = subprocess.check_output([sys.executable, "-c", code], cwd=ROOT, timeout=60)
    files, loaded = json.loads(output)
    assert {"scripts/operation_contract.py", "scripts/operation_engine.py"} <= set(files)
    assert set(loaded) - set(files) == {"scripts/phase_manifest.py"}


@pytest.mark.parametrize(
    "change,message",
    [
        (dict(extra=1), "missing or unknown"),
        (dict(grammar=""), "empty"),
        (dict(order=[]), "empty"),
        (dict(resources={}), "empty"),
        (dict(order=["ferry", "ferry", "lantern"]), "repeated case"),
        (dict(order=ORDER[:2]), "sources do not match"),
        (dict(sources={c: {} for c in ORDER}), "Missing revisions"),
        (dict(sources={c: dict(base={}) for c in ORDER}), "Empty revision"),
        (dict(entries=["lab.nothing"]), "unknown module"),
        (dict(inputs=["../study/data/plan.md"]), "Unsafe path"),
        (dict(inputs=["/etc/hosts"]), "Unsafe path|pinned path"),
        (dict(inputs=["data/gone.json"]), "Missing file"),
        (dict(inputs=["data/cases", "data/cases/ferry.json"]), "Repeated file"),
        (dict(scoring=dict(limit=float("nan"))), "JSON compliant"),
    ],
)
def test_partial_or_unsafe_plans_are_refused(phase, root, folder, change, message):
    with pytest.raises(ValueError, match=message):
        phase.freeze(folder, plan(**change), root)
    assert not folder.exists() or not saved(folder)


@pytest.mark.parametrize(
    "current,earlier,message",
    [
        ({c: [c] for c in ORDER}, ["mill", "lantern"], r"seen before \['lantern'\]"),
        ({c: [c, "fork"] for c in ORDER}, ["mill"], r"repeated \['fork'\]"),
        ({c: [c] for c in ORDER[:2]}, ["mill"], "no identities"),
        ({c: c for c in ORDER}, ["mill"], "no identities"),
        ({c: [c] for c in ORDER}, [], "no identities"),
    ],
)
def test_overlap_is_recomputed(phase, root, folder, current, earlier, message):
    checks = dict(history=dict(current=current, earlier=earlier))
    with pytest.raises(ValueError, match=message):
        phase.freeze(folder, plan(overlap=checks), root)


def test_the_phase_cannot_pin_itself(phase, root):
    with pytest.raises(ValueError, match="inside the pinned path"):
        phase.freeze(root / "data/cases/phase", plan(), root)


def test_empty_folders_are_no_evidence(phase, root, folder):
    (root / "data/later").mkdir()
    with pytest.raises(ValueError, match="Empty folder data/later"):
        phase.freeze(folder, plan(reviews=["data/later"]), root)


def test_an_existing_file_is_never_replaced(phase, tmp_path):
    path = tmp_path / "attempt-1.json"
    phase.create(path, b"first\n")
    with pytest.raises(FileExistsError):
        phase.create(path, b"second\n")
    assert path.read_bytes() == b"first\n"


def test_a_random_hash_seed_is_refused(phase, root, folder, monkeypatch):
    monkeypatch.delenv("PYTHONHASHSEED")
    with pytest.raises(ValueError, match="PYTHONHASHSEED"):
        phase.freeze(folder, plan(), root)


# Drift


def rewrite(name):
    def change(root):
        path = root / name
        path.write_text(path.read_text() + "\n")

    return change


def relink(name):
    """The same bytes behind a link are still not the pinned file."""

    def change(root):
        path = root / name
        kept = path.with_name(path.name + ".kept")
        path.rename(kept)
        path.symlink_to(kept)

    return change


DRIFT = {
    "input": (rewrite("data/plan.md"), "Changed inputs: data/plan.md"),
    "review": (rewrite("data/reviews/first.json"), "Changed reviews"),
    "helper": (rewrite("lab/shore.py"), "Changed module: lab/shore.py"),
    "late helper": (rewrite("src/tool/scale.py"), "Changed module: src/tool/scale.py"),
    "missing": (lambda r: (r / "lab/shore.py").unlink(), "shore.py"),
    "added input": (lambda r: (r / "data/cases/mill.json").write_text("{}"), "Unpinned inputs"),
    "removed input": (lambda r: shutil.rmtree(r / "data/cases/deep"), "Changed inputs"),
    "linked file": (relink("data/plan.md"), "Linked path"),
    "linked module": (relink("lab/tide.py"), "Linked path"),
    "linked folder": (relink("data/cases/deep"), "Linked path"),
}


@pytest.mark.parametrize("name", DRIFT)
def test_changed_files_stop_every_step(phase, root, folder, name):
    change, message = DRIFT[name]
    phase.freeze(folder, plan(), root)
    attempt = phase.reserve(folder, root=root)
    fill(phase, attempt, ORDER[:1])
    before = saved(folder)
    change(root)
    with pytest.raises(ValueError, match=message):
        fill(phase, attempt, ORDER[1:])
    attempt.held.close()
    with pytest.raises(ValueError, match=message):
        phase.reserve(folder, "after a change", root)
    with pytest.raises(ValueError, match=message):
        phase.verify(folder, root)
    assert phase.status(folder, root)["state"] == "refused"
    assert saved(folder) == before


def test_a_new_import_target_is_drift(phase, root, finished):
    (root / "lab/harbor.py").write_text("")
    with pytest.raises(ValueError, match="Unpinned module: lab/harbor.py"):
        phase.verify(finished, root)


def test_a_loaded_module_outside_the_manifest_cannot_record(phase, root, folder, monkeypatch):
    phase.freeze(folder, plan(), root)
    attempt = phase.reserve(folder, root=root)
    stray = types.ModuleType("stray")
    stray.__file__ = str(root / "lab/unused.py")
    monkeypatch.setitem(sys.modules, "stray", stray)
    with pytest.raises(ValueError, match="Unpinned module: .*unused"):
        fill(phase, attempt)
    monkeypatch.delitem(sys.modules, "stray")
    fill(phase, attempt)
    # A later reader may well load modules that did not exist at the time.
    monkeypatch.setitem(sys.modules, "stray", stray)
    assert phase.verify(folder, root)["first"]


def test_interpreter_rules_differ_for_recording_and_replay(phase, root, finished, monkeypatch):
    other = finished.with_name("other")
    phase.freeze(other, plan(), root)
    monkeypatch.setenv("PYTHONHASHSEED", "73")
    with pytest.raises(ValueError, match="Changed interpreter"):
        phase.reserve(other, root=root)
    assert phase.verify(finished, root)["first"]
    monkeypatch.setattr(phase.platform, "python_version", lambda: "3.12.999")
    assert phase.verify(finished, root)["first"]
    monkeypatch.setattr(phase.platform, "python_version", lambda: "3.13.0")
    with pytest.raises(ValueError, match="Changed interpreter"):
        phase.verify(finished, root)


def test_a_package_update_is_drift(phase, root, finished, monkeypatch):
    monkeypatch.setattr(phase.metadata, "version", lambda name: "0.0")
    with pytest.raises(ValueError, match="Changed package: pytest"):
        phase.verify(finished, root)


# Journal


def test_the_chain_can_be_followed_without_this_module(phase, finished, root):
    """Recompute every digest from the saved bytes alone."""
    files = saved(finished)
    assert set(files) == {"manifest.json", "attempt-1.json", "attempt-1.jsonl"}
    claim = json.loads(files["attempt-1.json"])
    assert claim["manifest"] == hashlib.sha256(files["manifest.json"]).hexdigest()
    assert (claim["attempt"], claim["first"], claim["previous"]) == (1, True, None)
    head = hashlib.sha256(files["attempt-1.json"]).hexdigest()
    rows = files["attempt-1.jsonl"].splitlines()
    assert len(rows) == len(ORDER)
    for case, row in zip(ORDER, rows, strict=True):
        entry = json.loads(row)
        chain = entry.pop("chain")
        assert entry["case"] == case and entry["payload"] == picks(case)
        assert entry["previous"] == head
        text = json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n"
        head = hashlib.sha256(text.encode()).hexdigest()
        assert chain == head
    result = phase.verify(finished, root)
    assert result["head"] == head and result["first"] and result["attempt"] == 1
    assert result["cases"] == {case: picks(case) for case in ORDER}
    assert phase.status(finished, root)["state"] == "complete"


def test_cases_arrive_once_and_in_order(phase, root, folder):
    phase.freeze(folder, plan(), root)
    attempt = phase.reserve(folder, root=root)
    for wrong in ("lantern", "unknown"):
        with pytest.raises(ValueError, match="Expected ferry"):
            phase.record(attempt, wrong, picks(wrong), sources("lantern"))
    with pytest.raises(ValueError, match="Changed source: ferry"):
        phase.record(attempt, "ferry", picks("ferry"), sources("lantern"))
    with pytest.raises(ValueError, match="JSON compliant"):
        phase.record(attempt, "ferry", dict(score=float("inf")), sources("ferry"))
    assert saved(folder)["attempt-1.jsonl"] == b""
    fill(phase, attempt, ["ferry"])
    with pytest.raises(ValueError, match="Expected lantern"):
        fill(phase, attempt, ["ferry"])
    with pytest.raises(ValueError, match="Only 1 of 3"):
        phase.verify(folder, root)
    fill(phase, attempt, ORDER[1:])
    with pytest.raises(ValueError, match="has ended"):
        fill(phase, attempt, ["orchard"])
    assert phase.verify(folder, root)["first"]


def edit(payload):
    def change(rows):
        rows[1]["payload"] = payload

    return change


def swap(rows):
    rows[0], rows[1] = rows[1], rows[0]


TAMPER = {
    "payload": (edit(picks("ferry")), "Broken chain"),
    "swapped": (swap, "Broken chain"),
    "dropped": (lambda rows: rows.pop(1), "Broken chain"),
    "repeated": (lambda rows: rows.insert(1, dict(rows[0])), "Broken chain"),
    "cut short": (lambda rows: rows.pop(), "Only 2 of 3"),
    "extended": (lambda rows: rows.append(dict(rows[2])), "Broken chain"),
    "time": (lambda rows: rows[0].update(time_ns=1), "Broken chain"),
    "field": (lambda rows: rows[0].update(note="late"), "Broken chain"),
}


@pytest.mark.parametrize("name", TAMPER)
def test_altered_journals_are_refused(phase, root, finished, name):
    change, message = TAMPER[name]
    journal = finished / "attempt-1.jsonl"
    rows = [json.loads(row) for row in journal.read_bytes().splitlines()]
    change(rows)
    journal.write_bytes(b"".join(phase.encode(row) for row in rows))
    with pytest.raises(ValueError, match=message):
        phase.verify(finished, root)


def rebuild(phase, journal, head, change, digest=None):
    """Forge a journal that is consistent in itself."""
    rows = [json.loads(row) for row in journal.read_bytes().splitlines()]
    change(rows)
    for index, row in enumerate(rows):
        row.pop("chain")
        payload = digest or phase.sha(phase.encode(row["payload"]))
        row.update(previous=head, index=index, sha256=payload)
        row["chain"] = head = phase.sha(phase.encode(row))
    journal.write_bytes(b"".join(phase.encode(row) for row in rows))


def test_a_consistent_forgery_still_meets_the_frozen_order(phase, root, finished):
    journal = finished / "attempt-1.jsonl"
    start = phase.sha((finished / "attempt-1.json").read_bytes())
    head = phase.verify(finished, root)["head"]
    kept = journal.read_bytes()
    for change in (swap, lambda rows: rows.insert(1, dict(rows[0]))):
        rebuild(phase, journal, start, change)
        with pytest.raises(ValueError, match="Unexpected case"):
            phase.verify(finished, root)
        journal.write_bytes(kept)
    rebuild(phase, journal, start, edit(picks("ferry")), digest="0" * 64)
    with pytest.raises(ValueError, match="Broken chain"):
        phase.verify(finished, root)
    journal.write_bytes(kept)
    # A fully rebuilt journal passes on its own. The head pinned elsewhere exposes it.
    rebuild(phase, journal, start, edit(picks("ferry")))
    assert phase.verify(finished, root)["head"] != head


@pytest.mark.parametrize(
    "name,old,new,message",
    [
        ("attempt-1.jsonl", b'{"attempt"', b'{ "attempt"', "Altered attempt 1 line 1"),
        ("attempt-1.jsonl", b'"index":0', b'"index":0,"index":0', "Altered attempt 1 line 1"),
        ("attempt-1.jsonl", b'{"attempt":1', b"", "Unreadable attempt 1 line 1"),
        ("attempt-1.json", b'"first":true', b'"first":false', "Altered reservation 1"),
        ("attempt-1.json", b'"pid":', b'"pid":1', "Broken chain"),
        ("attempt-1.json", b"}\n", b"}", "Unreadable reservation 1"),
        ("manifest.json", b'"seed":438', b'"seed":439', "Stale reservation 1"),
        ("manifest.json", b"\n", b"\n\n", "Altered manifest"),
    ],
)
def test_altered_bytes_are_refused(phase, root, finished, name, old, new, message):
    raw = (finished / name).read_bytes()
    assert old in raw
    (finished / name).write_bytes(raw.replace(old, new, 1))
    with pytest.raises(ValueError, match=message):
        phase.verify(finished, root)
    assert message.split()[0] in phase.status(finished, root)["problem"]


@pytest.mark.parametrize("name", ["manifest.json", "attempt-1.json", "attempt-1.jsonl"])
def test_links_and_missing_files_are_refused(phase, root, finished, tmp_path, name):
    kept = tmp_path / "kept"
    (finished / name).rename(kept)
    with pytest.raises(ValueError, match="Missing file|Unreadable reservation"):
        phase.verify(finished, root)
    (finished / name).symlink_to(kept)
    with pytest.raises(ValueError, match="Linked path"):
        phase.verify(finished, root)


def test_a_linked_folder_and_foreign_files_are_refused(phase, root, finished, tmp_path):
    (tmp_path / "alias").symlink_to(finished)
    for step in (phase.verify, phase.reserve):
        with pytest.raises(ValueError, match="Linked phase folder"):
            step(tmp_path / "alias", root=root)
    assert phase.status(tmp_path / "alias", root)["state"] == "refused"
    for name in ("attempt-1 copy.jsonl", "attempt-0.json", "results.json"):
        (finished / name).write_text("")
        with pytest.raises(ValueError, match="Unexpected file"):
            phase.verify(finished, root)
        (finished / name).unlink()
    assert phase.verify(finished, root)["first"]


def test_a_complete_observation_is_final(phase, root, finished):
    before = saved(finished)
    with pytest.raises(ValueError, match="complete"):
        phase.reserve(finished, "a better result", root)
    assert saved(finished) == before
    for name in ("attempt-1.json", "attempt-1.jsonl"):
        shutil.copy(finished / name, finished / name.replace("1", "2"))
    with pytest.raises(ValueError, match="Attempt after a complete one"):
        phase.verify(finished, root)


# Interruption

RUN = """
import json, os, sys
from pathlib import Path
from scripts import phase_manifest as phase

folder, root, cases = Path(sys.argv[1]), Path(sys.argv[2]), json.loads(sys.argv[3])
attempt = phase.reserve(folder, root=root)
for case, (payload, sources) in cases.items():
    phase.record(attempt, case, payload, sources)
with (folder / "attempt-1.jsonl").open("ab") as stream:
    stream.write(b'{"attempt":1,"case":"orch')
print("written", flush=True)
sys.stdin.read()
"""


@pytest.fixture
def interrupted(phase, root, folder):
    """A real process reserves, records two cases, starts the third and is killed."""
    phase.freeze(folder, plan(), root)
    cases = {case: [picks(case), sources(case)] for case in ORDER[:2]}
    child = subprocess.Popen(
        [sys.executable, "-c", RUN, folder, root, json.dumps(cases)],
        cwd=ROOT,
        env=dict(os.environ, PYTHONHASHSEED="11"),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    try:
        assert child.stdout.readline() == b"written\n"
        assert phase.status(folder, root)["state"] == "running"
        with pytest.raises(ValueError, match="still running"):
            phase.reserve(folder, "too early", root)
    finally:
        child.kill()
        child.communicate(timeout=30)
    assert child.returncode < 0
    return folder


def test_recovery_is_a_second_attempt(phase, root, interrupted):
    before = saved(interrupted)
    assert set(before) == {"manifest.json", "attempt-1.json", "attempt-1.jsonl"}
    state = phase.status(interrupted, root)
    assert (state["state"], state["attempt"], state["recorded"]) == ("interrupted", 1, 2)
    assert state["torn"] and state["total"] == 3
    with pytest.raises(ValueError, match="Only 2 of 3"):
        phase.verify(interrupted, root)
    for reason in (None, " "):
        with pytest.raises(ValueError, match="Name the reason"):
            phase.reserve(interrupted, reason, root)
    assert saved(interrupted) == before

    attempt = phase.reserve(interrupted, "The machine stopped the first run", root)
    assert attempt.number == 2
    fill(phase, attempt)
    after = saved(interrupted)
    assert {name: after[name] for name in before} == before
    claim = json.loads(after["attempt-2.json"])
    assert claim["first"] is False and claim["reason"].startswith("The machine")
    assert claim["previous"] == dict(
        attempt=1,
        reservation=hashlib.sha256(before["attempt-1.json"]).hexdigest(),
        journal=hashlib.sha256(before["attempt-1.jsonl"]).hexdigest(),
        recorded=2,
        torn=True,
    )
    result = phase.verify(interrupted, root)
    assert (result["attempt"], result["first"]) == (2, False)
    assert result["reasons"] == ["The machine stopped the first run"]
    assert result["cases"] == {case: picks(case) for case in ORDER}
    state = phase.status(interrupted, root)
    assert (state["state"], state["attempt"], state["recorded"]) == ("complete", 2, 3)


def test_the_interrupted_record_is_locked_in(phase, root, interrupted):
    """After recovery nobody can tidy up what the first attempt left behind."""
    fill(phase, phase.reserve(interrupted, "killed", root))
    for name in ("attempt-1.json", "attempt-1.jsonl"):
        raw = (interrupted / name).read_bytes()
        for other in (raw + b"x", raw[:-3], b""):
            (interrupted / name).write_bytes(other)
            with pytest.raises(ValueError):
                phase.verify(interrupted, root)
        (interrupted / name).write_bytes(raw)
    assert phase.verify(interrupted, root)["attempt"] == 2


def test_attempts_that_disagree_are_no_observation(phase, root, interrupted):
    attempt = phase.reserve(interrupted, "killed", root)
    fill(phase, attempt, payload=lambda case: dict(order=[case]))
    with pytest.raises(ValueError, match="Attempt 1 disagrees on ferry"):
        phase.verify(interrupted, root)
    assert phase.status(interrupted, root)["state"] == "refused"


@pytest.mark.parametrize("claim", [None, b"", b'{"attempt":1,"fir'])
def test_a_reservation_cut_off_still_counts(phase, root, folder, claim):
    phase.freeze(folder, plan(), root)
    (folder / "attempt-1.jsonl").write_bytes(b"")
    if claim is not None:
        (folder / "attempt-1.json").write_bytes(claim)
    assert phase.status(folder, root)["state"] == "interrupted"
    with pytest.raises(ValueError, match="Name the reason"):
        phase.reserve(folder, root=root)
    fill(phase, phase.reserve(folder, "no power", root))
    result = phase.verify(folder, root)
    assert (result["attempt"], result["first"]) == (2, False)


def test_one_process_records_at_a_time(phase, root, folder):
    phase.freeze(folder, plan(), root)
    attempt = phase.reserve(folder, root=root)
    with pytest.raises(ValueError, match="still running"):
        phase.reserve(folder, "impatient", root)
    journal = folder / "attempt-1.jsonl"
    journal.write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="changed during the attempt"):
        fill(phase, attempt)
    journal.write_bytes(b"")
    fill(phase, attempt)
    assert phase.verify(folder, root)["first"]


# Command


def command(*args):
    return subprocess.run(
        [sys.executable, "-m", "scripts.phase_manifest", *map(str, args)],
        cwd=ROOT,
        env=dict(os.environ, PYTHONHASHSEED="11"),
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_the_command_freezes_describes_and_refuses(phase, folder, tmp_path):
    capture = "datasets/meridian-v1/screen/meridian_232.json"
    given = plan(
        order=["one"],
        entries=["scripts.phase_manifest"],
        inputs=[capture],
        sources=dict(one=capture),
        overlap={},
        reviews=[],
    )
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(given))
    first = command("freeze", folder, path)
    assert first.returncode == 0, first.stderr
    assert json.loads(first.stdout)["manifest"] == phase.sha(
        (folder / "manifest.json").read_bytes()
    )
    again = command("freeze", folder, path)
    assert again.returncode == 1 and again.stderr == "Refused: The phase folder is in use\n"
    state = command("status", folder)
    assert state.returncode == 0 and json.loads(state.stdout)["state"] == "frozen"
    missing = command("verify", folder)
    assert missing.returncode == 1 and "No attempt was reserved" in missing.stderr
    (folder / "notes.txt").write_text("")
    broken = command("status", folder)
    assert broken.returncode == 1 and "notes.txt" in json.loads(broken.stdout)["problem"]
    assert json.loads(command("status", tmp_path / "none").stdout)["state"] == "absent"
