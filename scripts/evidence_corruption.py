"""Change one fact of a valid evidence record at a time and ask the blind checkers about it.

Every authored pair gives one record of the producer. A mutation changes one field of the record,
or one premise in both source texts. Every digest is computed again, so the outer hashes always fit
and only a check of the meaning can refuse the result. The examples are text and never run.

python -m scripts.evidence_corruption [--kind NAME] [--answers | --write] [--workers N]
"""

import argparse
import ast
import json
import re
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

from scripts.operation_arms import SIDES, attempt, checkers, confirm, need
from scripts.operation_contract import KINDS, LIMITS, TIERS
from scripts.operation_harness import worlds
from scripts.operation_record import digest

EDIT = re.compile(r"<<(.*?)=>(.*?)>>", re.S)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
PLACES = (ast.stmt, ast.expr, ast.excepthandler)
LISTS = ("entered", "loaded", "inert", "exposed")
SWEEPS = {"span", "call site", "nested call site", *(f"extra {name}" for name in LISTS)}
DOCUMENT = Path(__file__).resolve().parents[1] / "datasets/path-closure-v1/CORRUPTION.md"

Record = dict[str, Any]


class Pair(NamedTuple):
    """One authored change. `=== path` opens a file and `<<old=>new>>` is the edit.

    `tests` names the test under attack, one with the same outcome through another caller and one
    with the opposite outcome. Each premise is (name, old text, new text). It keeps every span of
    the record in place and makes the claim false.
    """

    text: str
    tests: tuple[str, str, str]
    premises: tuple[tuple[str, str, str], ...]


class Variant(NamedTuple):
    """One corrupted copy with the source that it is checked against."""

    mutation: str
    note: str
    base: dict[str, str]
    head: dict[str, str]
    record: Record
    producer: str = ""  # Its own answer to a changed premise.


REACH = {
    "operation": Pair(
        """\
=== ferry/fares.py
import os
class Fare:
    def __init__(self, zones): self.zones = zones
    def price(self, riders):
        if not self.zones: return 0
        base = self.zones * 3
        return base * <<riders=>(riders + 1)>>
class Pass(Fare):
    def price(self, riders): return self.zones * 40
def price(self, riders): return riders * 2
def quote(zones, riders):
    fare = Fare(zones)
    if os.environ.get("FERRY_GROUP"): return fare.price(riders)
    return fare.price(riders) + 1
=== ferry/tolls.py
class Fare:
    def price(self, riders): return riders * 3
def quote(zones, riders): return Fare().price(riders)
=== tests/test_fares.py
import pytest
from ferry.fares import Fare, Pass, quote
@pytest.mark.parametrize("zones", [0, 2])
def test_quote(zones): assert quote(zones, 4) >= zones
def test_price(): assert Fare(1).price(1) >= 3
def test_pass(): assert Pass(2).price(5) == 80
""",
        ("test_quote", "test_price", "test_pass"),
        (
            ("value", "[0, 2]", "[2, 0]"),
            ("row", "[0, 2]", "[0, pytest.param(2, marks=pytest.mark.skip)]"),
            ("guard", "if not self.zones", "if 1 or self.zones"),
            ("receiver", "fare = Fare(zones)", "fare = Pass(zones)"),
            ("exception", "self.zones * 3", "self.zones / 0"),
            ("operand", "fare = Fare(zones)", "fare = Fare(os.path.join(zones))"),
            (
                "state",
                "fare = Fare(zones)",
                "from collections.abc import Sized; Sized.register(Fare); "
                "fare = 0 if isinstance(Fare(zones), Sized) else Fare(zones)",
            ),
            ("declaration", "riders) + 1\n=", "riders) + 1\ndef quote(zones, riders): return 9\n="),
        ),
    ),
    "gap": Pair(
        """\
=== orchard/crates.py
import os
def pack(apples, size):
    if not apples: return []
    crates = [apples[:size], apples[size:]]
    <<=>crates.sort()
    >>return crates
def heap(apples, size): return [apples] * size
class Shed:
    def pack(self, apples, size): return [apples] * size
def stack(apples):
    def pack(items, size): return [items]
    return pack(apples, 2)
def count(apples):
    if os.environ.get("ORCHARD_BIG"): return len(pack(apples, 3))
    return len(pack(apples, 1))
=== orchard/boxes.py
def pack(apples, size):
    crates = [apples, size]
    return crates
def count(apples): return 0
=== tests/test_crates.py
import pytest
from orchard.crates import count, pack, stack
@pytest.mark.parametrize("apples", ["", "abc"])
def test_count(apples): assert count(apples) <= 2
def test_pack(): assert len(pack("ab", 1)) == 2
def test_stack(): assert stack("a") == ["a"]
""",
        ("test_count", "test_pack", "test_stack"),
        (
            ("value", '["", "abc"]', '["abc", ""]'),
            ("guard", "if not apples", "if len(apples)"),
            ("receiver", "len(pack(apples, 1))", "len(heap(apples, 1))"),
            ("declaration", "apples, 1))\n=", "apples, 1))\npack = heap\n="),
        ),
    ),
    "pattern": Pair(
        """\
=== kite/wind.py
import os
def advise(report):
    match report:
        case "calm": return "wait"
        case "gale" | "storm": return "\u00a1\u00a1" + <<"land"=>"land now">>
        case _: return "ask"
def soothe(report): return "wait"
class Tower:
    def advise(self, report): return "wait"
def drill(report):
    def advise(text): return text
    return advise(report)
def announce(report):
    if os.environ.get("KITE_LOUD"): return advise(report) + "!"
    return advise(report)
=== kite/rain.py
def advise(report): return "stay"
def announce(report): return "stay"
=== tests/test_wind.py
import pytest
from kite.wind import advise, announce, drill
@pytest.mark.parametrize("report", ["calm", "storm"])
def test_announce(report): assert len(announce(report)) >= 4
def test_advise(): assert advise("gale")
def test_drill(): assert drill("storm") == "storm"
""",
        ("test_announce", "test_advise", "test_drill"),
        (
            ("value", '["calm", "storm"]', '["storm", "calm"]'),
            ("guard", '| "storm":', '| "stern":'),
            ("order", 'case "calm":', "case str():"),
            ("receiver", "return advise(report)\n=", "return soothe(report)\n="),
            ("declaration", "(report)\n=", '(report)\ndef advise(report): return "stay"\n='),
        ),
    ),
    "handler": Pair(
        """\
=== kiln/log.py
import os
class Cracked(Exception): pass
class Melted(Cracked): pass
def fire(heat):
    if heat > 1200: raise Melted(heat)
    raise Cracked(heat)
def report(heat):
    try: return fire(heat)
    except Melted: return "melted"
    except <<Cracked=>(Cracked, OSError)>>: return <<"cracked"=>"broken">>
def answer(heat): return "cold"
class Diary:
    def report(self, heat): return heat
def rehearse(heat):
    def report(value): return value
    return report(heat)
def note(heat):
    if os.environ.get("KILN_LOUD"): return report(heat) + "!"
    return report(heat)
=== kiln/ash.py
def report(heat): return "ash"
def note(heat): return "ash"
=== tests/test_log.py
import pytest
from kiln.log import note, rehearse, report
@pytest.mark.parametrize("heat", [1300, 1000])
def test_note(heat): assert note(heat)
def test_report(): assert report(20)
def test_rehearse(): assert rehearse(4) == 4
""",
        ("test_note", "test_report", "test_rehearse"),
        (
            ("value", "[1300, 1000]", "[1000, 1300]"),
            ("exception", "raise Cracked(heat)", "raise Melted(heat)"),
            ("result", "raise Cracked(heat)", 'return "warm"'),
            ("receiver", "return report(heat)\n=", "return answer(heat)\n="),
            ("declaration", "(heat)\n=", '(heat)\ndef fire(heat): return "warm"\n='),
        ),
    ),
    "finally": Pair(
        """\
=== lab/bench.py
import os
class Bench:
    def __init__(self): self.notes = []
    def run(self, step):
        if step < 0: return None
        try: return step + 1
        finally: self.notes.append(<<step=>str(step)>>)
class Stool(Bench):
    def run(self, step): return step
def run(self, step): return step
def work(step):
    bench = Bench()
    if os.environ.get("LAB_TWICE"):
        bench.run(step)
        return bench
    bench.run(step)
    return bench
=== lab/shelf.py
class Bench:
    def run(self, step): return step
def work(step): return step
=== tests/test_bench.py
import pytest
from lab.bench import Bench, Stool, work
@pytest.mark.parametrize("step", [-1, 4])
def test_work(step): assert len(work(step).notes) < 2
def test_run(): assert Bench().run(1) == 2
def test_stool(): assert Stool().run(3) == 3
""",
        ("test_work", "test_run", "test_stool"),
        (
            ("value", "[-1, 4]", "[4, -1]"),
            ("guard", "if step < 0", "if step > 0"),
            ("receiver", "bench = Bench()", "bench = Stool()"),
            ("declaration", "    return bench\n=", "    return bench\nBench = Stool\n="),
        ),
    ),
    "binding": Pair(
        """\
=== tide/table.py
import os
STEP = <<6=>12>>
HOURS = 24
def turns(days):
    if not days: return 0
    return days * HOURS // STEP
def pages(days): return days
class Moon:
    STEP = 6
    def turns(self, days): return days * self.STEP
def guess(days):
    def turns(count): return count * 4
    return turns(days)
def chart(days):
    if os.environ.get("TIDE_WIDE"): return turns(days) + 1
    return turns(days)
=== tide/ebb.py
STEP = 6
def turns(days): return days
def chart(days): return days
=== tests/test_table.py
import pytest
from tide.table import chart, guess, turns
@pytest.mark.parametrize("days", [0, 1])
def test_chart(days): assert chart(days) >= days
def test_turns(): assert turns(1) > 1
def test_guess(): assert guess(1) == 4
""",
        ("test_chart", "test_turns", "test_guess"),
        (
            ("value", "[0, 1]", "[1, 0]"),
            ("guard", "if not days", "if 1 or days"),
            ("owner", "// STEP", "// Moon.STEP"),
            ("receiver", "return turns(days)\n=", "return pages(days)\n="),
            ("declaration", "return turns(days)\n=", "return turns(days)\nSTEP = 5\n="),
        ),
    ),
    "derived": Pair(
        """\
=== mint/coins.py
import os
SIZE = <<6=>12>>
EDGE = 5
SIZES = [SIZE, 1]
WIDTHS = [EDGE, 1]
def largest(coins):
    if not coins: return 0
    return coins * SIZES[0]
def longest(coins): return coins * WIDTHS[0]
class Press:
    SIZE = 6
    def largest(self, coins): return coins * self.SIZE
def melt(coins):
    def largest(count): return count * 4
    return largest(coins)
def cast(coins):
    if os.environ.get("MINT_LARGE"): return largest(coins) + 1
    return largest(coins)
=== mint/notes.py
SIZE = 6
def largest(coins): return coins
def cast(coins): return coins
=== tests/test_coins.py
import pytest
from mint.coins import cast, largest, melt
@pytest.mark.parametrize("coins", [0, 1])
def test_cast(coins): assert cast(coins) >= coins
def test_largest(): assert largest(1) > 1
def test_melt(): assert melt(1) == 4
""",
        ("test_cast", "test_largest", "test_melt"),
        (
            ("value", "[0, 1]", "[1, 0]"),
            ("guard", "if not coins", "if 1 or coins"),
            ("binding", "SIZES = [SIZE, 1]", "SIZES = [EDGE, 1]"),
            ("owner", "coins * SIZES[0]", "coins * WIDTHS[0]"),
            ("receiver", "return largest(coins)\n=", "return longest(coins)\n="),
            ("declaration", "return largest(coins)\n=", "return largest(coins)\nSIZES = [5]\n="),
        ),
    ),
    "absent": Pair(
        """\
=== loom/yarn.py
import os
class Fibre:
    kind = "any"
    def label(self): return "fibre"
class Wool(Fibre):
    weight = 3
<<=>    def label(self): return "wool"
>>class Flax(Fibre):
    weight = 2
class Spool:
    def tag(self, item): return "spool"
    def shout(self, item): return "spool"
def sample():
    class Wool: weight = 1
    def tag(item): return "sample"
    def shout(item): return "sample"
    return tag(Wool)
def shout(item): return item.label() + "!"
def tag(item):
    if os.environ.get("LOOM_LOUD"): return shout(item)
    return item.label()
=== loom/felt.py
class Wool:
    weight = 3
def shout(item): return "felt"
def tag(item): return "felt"
=== tests/test_yarn.py
import pytest
from loom.yarn import Flax, Wool, shout, tag
@pytest.mark.parametrize("make", [Flax, Wool])
def test_tag(make): assert tag(make())
def test_shout(): assert shout(Wool())
def test_flax(): assert tag(Flax())
""",
        ("test_tag", "test_shout", "test_flax"),
        (
            ("value", "[Flax, Wool]", "[Wool, Flax]"),
            ("owner", '    kind = "any"\n', "    def __init__(self): self.label = str\n"),
            ("receiver", "    return item.label()\n=", "    return Flax().label()\n="),
            (
                "declaration",
                "    return item.label()\n=",
                "    return item.label()\nWool = Flax\n=",
            ),
        ),
    ),
    "default": Pair(
        """\
=== choir/hall.py
import os
def seats(rows, width=<<8=>10>>, aisle=1): return rows * (width - aisle)
def foyer(rows): return rows + 1
class Balcony:
    def seats(self, rows, width=8, aisle=1): return rows
    def stage(self, rows): return rows
    def full(self, rows): return rows
def guess(rows):
    def seats(count, width=8): return count * width
    def stage(count): return count
    def full(count): return count
    return seats(rows)
def full(rows): return seats(rows) + 1
def stage(rows):
    if rows > 9: return seats(rows, 4)
    if os.environ.get("CHOIR_FULL"): return full(rows)
    return seats(rows)
=== choir/loft.py
def seats(rows, width=8, aisle=1): return rows
def full(rows): return rows
def stage(rows): return rows
=== tests/test_hall.py
import pytest
from choir.hall import full, guess, stage
@pytest.mark.parametrize("rows", [12, 2])
def test_stage(rows): assert stage(rows) > rows
def test_full(): assert full(1) > 1
def test_guess(): assert guess(2) == 16
""",
        ("test_stage", "test_full", "test_guess"),
        (
            ("value", "[12, 2]", "[2, 12]"),
            ("binding", "    return seats(rows)\n=", "    return seats(2, 8)\n="),
            ("receiver", "    return seats(rows)\n=", "    return foyer(rows)\n="),
            (
                "declaration",
                "seats(rows)\n=",
                "seats(rows)\ndef seats(rows, width=8): return 99\n=",
            ),
        ),
    ),
    "assumed": Pair(
        """\
=== reef/sonar.py
import echoes
def sound(depth):
    if depth < 1: return 0
    wave = echoes.ping(depth)
    assert wave
    noise = wave * 2 + 1
    return depth + <<noise=>(noise + 1)>>
def quiet(depth): return depth + 1
class Buoy:
    def sound(self, depth): return depth
def listen(depth):
    def sound(wave): return wave
    return sound(depth)
def scan(depth):
    if echoes.loud(): return sound(depth) + 1
    return sound(depth)
=== reef/sand.py
def sound(depth): return depth
def scan(depth): return depth
=== tests/test_sonar.py
import pytest
from reef.sonar import listen, scan, sound
@pytest.mark.parametrize("depth", [0, 3])
def test_scan(depth): assert scan(depth) >= depth
def test_sound(): assert sound(4)
def test_listen(): assert listen(3) == 3
""",
        ("test_scan", "test_sound", "test_listen"),
        (
            ("value", "[0, 3]", "[3, 0]"),
            ("guard", "if depth < 1", "if depth > 1"),
            ("receiver", "    return sound(depth)\n=", "    return quiet(depth)\n="),
            ("exception", "noise = wave * 2 + 1", "noise = depth / 0"),
            ("patch", "wave = echoes.ping(depth)", "echoes.ping = quiet; wave = echoes.ping(-1)"),
            (
                "patch",
                "wave = echoes.ping(depth)",
                "echoes.Radar.ping = quiet; wave = echoes.Radar().ping(-1)",
            ),
            ("declaration", "sound(depth)\n=", "sound(depth)\ndef sound(depth): return 9\n="),
        ),
    ),
    "conditional": Pair(
        """\
=== depot/trucks.py
import os
def load(tons):
    if tons < 1: return 0
    if os.environ.get("DEPOT_SHUT"): raise RuntimeError("shut")
    return tons + <<1=>22>>
def haul(tons): return tons + 1
class Cart:
    def load(self, tons): return tons + 1
def plan(tons):
    def load(weight): return weight
    return load(tons)
def send(tons):
    if os.environ.get("DEPOT_LATE"): return load(tons) + 1
    return load(tons)
=== depot/vans.py
def load(tons): return tons + 1
def send(tons): return tons
=== tests/test_trucks.py
import pytest
from depot.trucks import load, plan, send
class TestTrucks:
    @pytest.mark.parametrize("tons", [0, 5])
    def test_send(self, tons): assert send(tons) >= tons
class TestLoads:
    def test_send(self): assert load(2) >= 3
class TestPlans:
    def test_send(self): assert plan(2) == 2
""",
        ("TestTrucks.test_send", "TestLoads.test_send", "TestPlans.test_send"),
        (
            ("value", "[0, 5]", "[5, 0]"),
            ("guard", "if tons < 1", "if tons > 1"),
            ("result", 'raise RuntimeError("shut")', "return 9"),
            ("receiver", "    return load(tons)\n=", "    return haul(tons)\n="),
            ("declaration", "load(tons)\n=", "load(tons)\ndef load(tons): return 9\n="),
        ),
    ),
}
AVOID = {
    "rows": Pair(
        """\
=== bakery/oven.py
def bake(trays, heat):
    cold = heat < 100
    if cold: return 0
    return trays * <<2=>3>>
class Grill:
    def bake(self, trays, heat): return trays
def rest(trays):
    def bake(count, heat): return count
    return bake(trays, 0)
=== bakery/hob.py
def bake(trays, heat): return trays
=== tests/test_oven.py
import pytest
from bakery.oven import bake, rest
@pytest.mark.parametrize("trays, heat", [(1, 20), (2, 90), (3, 40)])
def test_cold(trays, heat): assert bake(trays, heat) == 0
def test_rest(): assert rest(2) == 2
def test_hot(): assert bake(2, 180) > 2
""",
        ("test_cold", "test_rest", "test_hot"),
        (
            ("value", "(3, 40)", "(3, 400)"),
            ("row", "(3, 40)", "pytest.param(3, 40, marks=pytest.mark.skip)"),
            ("guard", "heat < 100", "heat < 50"),
            ("exception", "if cold: return 0", "if cold: return trays / 0"),
            (
                "declaration",
                "trays, 0)\n=",
                "trays, 0)\nbake = lambda trays, heat, bake=bake: bake(trays, 200)\n=",
            ),
        ),
    ),
    "scripts": Pair(
        """\
=== dock/crane.py
import gauges
def lift(load):
    if load > 9: return <<load=>load - 1>>
    if gauges.windy(): return "slow"
    return "fast"
class Winch:
    def lift(self, load): return load
def drill(load):
    def lift(weight): return weight
    return lift(load)
=== dock/hoist.py
def lift(load): return load
=== tests/test_crane.py
from dock.crane import drill, lift
def test_light(): assert lift(3) in ("slow", "fast")
def test_drill(): assert drill(3) == 3
def test_heavy(): assert lift(12) > 9
""",
        ("test_light", "test_drill", "test_heavy"),
        (
            ("value", "lift(3)", "lift(30)"),
            ("guard", "load > 9", "load > 1"),
            ("result", 'return "slow"', "return lift(12)"),
        ),
    ),
    "entered": Pair(
        """\
=== garden/beds.py
class Bed:
    def __init__(self, width): self.width = width
    def rows(self): return self.width // 2
    def water(self): return self.rows() * <<3=>4>>
class Raised(Bed):
    def rows(self): return self.width // 3
def rows(self): return 1
def plan(bed): return bed.rows()
=== garden/pots.py
class Bed:
    def __init__(self, width): self.width = width
    def rows(self): return self.width
class Raised(Bed):
    def rows(self): return 1
def plan(bed): return 0
=== tests/test_beds.py
from garden.beds import Bed, Raised, plan
def test_plan(): assert plan(Raised(9)) == plan(Bed(6))
def test_raised(): assert Raised(6).rows() == 2
def test_water(): assert Bed(4).water() > 4
""",
        ("test_plan", "test_raised", "test_water"),
        (
            ("receiver", "return bed.rows()", "return bed.water()"),
            ("result", "return self.width // 3", "return Bed(6).water()"),
            ("declaration", "bed.rows()\n=", "bed.rows()\nBed.rows = Bed.water\n="),
        ),
    ),
    "loaded": Pair(
        """\
=== mill/__init__.py
from mill.grain import grind
from mill.sacks import fill
=== mill/grain.py
from mill.stones import turn
def grind(kilos): return turn(kilos) - 1
def sift(kilos): return kilos - <<1=>2>>
=== mill/sacks.py
def fill(kilos): return kilos // 25
class Sack:
    def fill(self, kilos): return kilos
def weigh(kilos):
    def fill(count): return count
    return fill(kilos)
=== mill/stones.py
def turn(kilos): return kilos
=== mill/wheel.py
def turn(kilos): return kilos
def grind(kilos): return kilos
def fill(kilos): return kilos
=== tests/test_mill.py
from mill import fill, grind
from mill.grain import sift
def test_flour(): assert fill(grind(51)) == 2
def test_grind(): assert grind(3) == 2
def test_sift(): assert sift(9) < 9
""",
        ("test_flour", "test_grind", "test_sift"),
        (
            (
                "modules",
                "from mill.sacks import",
                "<<=>import mill.wheel\n>>from mill.sacks import",
            ),
            ("startup", "=== mill/wheel.py", "FLOW = <<turn(1)=>turn(2)>>\n=== mill/wheel.py"),
            ("result", "return turn(kilos) - 1", "return sift(kilos)"),
            ("declaration", "from mill.sacks import fill", "from mill.grain import sift as fill"),
        ),
    ),
    "inert": Pair(
        """\
=== tea/blend.py
LEAVES = 3
STEEP = <<4=>15>>
POTS = <<2=>11>>
def brew(pots: <<int=>float>>, leaves=<<3=>30>>): return pots * leaves
class Kettle:
    STEEP = 4
    def cups(self, pots): return pots
def cups(pots): return pots * LEAVES
def serve(pots):
    def cups(count): return count * 3
    return cups(pots)
def wait(): return STEEP * POTS
=== tea/iced.py
LEAVES = 3
STEEP = 4
def cups(pots): return pots
=== tests/test_blend.py
from tea.blend import cups, serve, wait
def test_cups(): assert cups(2) == 6
def test_serve(): assert serve(1) == 3
def test_wait(): assert wait() > 4
""",
        ("test_cups", "test_serve", "test_wait"),
        (
            ("startup", "pots * LEAVES", "pots * STEEP"),
            ("default", "return pots * LEAVES", "return brew(pots)"),
            ("startup", "STEEP * POTS\n=", "STEEP * POTS\nprint(STEEP)\n="),
            ("startup", "STEEP * POTS\n=", "STEEP * POTS\nMUGS = <<cups(1)=>cups(2)>>\n="),
            ("modules", "STEEP * POTS\n=", "STEEP * POTS\nimport <<drums=>flutes>>\n="),
            ("declaration", "STEEP * POTS\n=", "STEEP * POTS\nLEAVES = STEEP\n="),
        ),
    ),
    "exposed": Pair(
        """\
=== radio/bus.py
import signals
def note(text): return text.upper()
def mute(text): return ""
class Dial:
    def note(self, text): return text
def tune(dial):
    signals.connect(note)
    signals.connect("plain")
    return dial + 1
def hush(dial):
    def note(text): return text
    signals.connect(mute)
    return dial
def scan(dial): return dial * <<2=>3>>
=== radio/tape.py
def note(text): return text
def tune(dial): return dial
=== tests/test_bus.py
from radio.bus import hush, scan, tune
def test_tune(): assert tune(4) == 5
def test_hush(): assert hush(4) == 4
def test_scan(): assert scan(2) > 3
""",
        ("test_tune", "test_hush", "test_scan"),
        (
            ("callbacks", "return text.upper()", "return scan(2)"),
            ("callbacks", "signals.connect(note)", "signals.connect(scan)"),
            ("callbacks", "return text.upper()", "return globals()[text](2)"),
            ("callbacks", '"plain"', "note.__globals__"),
            ("loaders", '"plain"', '"radio.bus:scan"'),
            ("loaders", '"plain"', '["python", "-m", "radio.bus"]'),
            ("loaders", '"plain"', "__name__"),
            ("loaders", '"plain"', '".bus:scan"'),
            ("loaders", "import signals", "import django as signals"),
            ("exception", "return dial + 1", "return dial / 0"),
            ("exception", "return dial + 1", "raise ValueError(dial)"),
            (
                "operand",
                "return dial + 1",
                "try: return ''.join(dial)\n    except TypeError: return scan(dial)",
            ),
            ("patch", 'signals.connect("plain")', "signals.connect = scan; signals.connect(dial)"),
            ("patch", 'signals.connect("plain")', "signals.hook = scan"),
            ("modules", "3>>\n=", "3>>\ntry: import drums\nexcept ImportError: scan(2)\n="),
        ),
    ),
    "plugin": Pair(
        """\
=== mint/press.py
import asyncio
async def stamp(coin):
    await asyncio.sleep(0)
    return coin + 1
async def trim(coin):
    await asyncio.sleep(0)
    return coin - 1
async def melt(coin): return coin * <<2=>3>>
class Mold:
    async def stamp(self, coin): return coin
def cast(coin):
    async def stamp(metal): return metal
    return stamp(coin)
=== mint/coins.py
async def stamp(coin): return coin
=== tests/test_press.py
import pytest
from mint.press import melt, stamp, trim
@pytest.mark.asyncio
async def test_stamp(): assert await stamp(1) == 2
@pytest.mark.asyncio
async def test_trim(): assert await trim(1) == 0
@pytest.mark.asyncio
async def test_melt(): assert await melt(2) > 3
""",
        ("test_stamp", "test_trim", "test_melt"),
        (
            ("value", "await stamp(1)", "await melt(1)"),
            ("result", "return coin + 1", "return await melt(coin)"),
            ("plugins", "asyncio\nasync def test_stamp", "slow\nasync def test_stamp"),
        ),
    ),
    "named": Pair(
        """\
=== cove/pier.py
import horns
BUOYS = ["red"]
def ring(count): return "ding " * count
def moor(ship):
    horns.connect(ring)
    return ship + 1
def paint(ship): return ship * <<1=>2>>
def glide(ship):
    horns.connect(ring)
    BUOYS.append("blue")
    return ship - 1
class Raft:
    def moor(self, ship): return ship
def drift(ship):
    def moor(count): return count
    return moor(ship)
=== cove/reef.py
def moor(ship): return ship
def ring(count): return count
=== tests/test_pier.py
import pytest
from cove.pier import glide, moor, paint
@pytest.mark.parametrize("ship", [1, 5])
def test_moor(ship): assert moor(ship) > ship
@pytest.mark.parametrize("ship", [1, 5])
def test_glide(ship): assert glide(ship) < ship
def test_paint(): assert paint(1) >= 1
""",
        ("test_moor", "test_glide", "test_paint"),
        (
            ("receiver", "    return ship + 1", "    return paint(ship)"),
            ("callbacks", 'return "ding " * count', "return paint(count)"),
            ("state", "    return ship + 1", "    return paint(ship) if BUOYS[1:] else ship + 1"),
            (
                "state",
                "    return ship + 1",
                "    global BUOYS\n    try: del BUOYS\n    except NameError: return paint(ship)\n"
                "    return ship + 1",
            ),
            (
                "state",
                "    return ship + 1",
                "    from collections.abc import Sized\n    if isinstance(ship, Sized): "
                "return paint(ship)\n    Sized.register(int)\n    return ship + 1",
            ),
            (
                "loaders",
                "    return ship + 1",
                '    horns.connect("cove.pier:paint")\n    return ship + 1',
            ),
            ("exception", "    return ship + 1", "    return ship / 0"),
        ),
    ),
    "everything": Pair(
        """\
=== conftest.py
LEVEL = 1
=== port/gate.py
import os
import horns
BELLS = <<3=>14>>
FLAGS = <<"red"=>"red, blue">>
TIDES = 2
class Pier:
    BELLS = 3
    def signal(self, ship): return ship
    def ring(self, count): return count
def ring(count): return "ding " * count
def wave(name): return name.title()
def signal(ship):
    horns.connect(ring)
    horns.connect(wave)
    horns.connect("plain")
    if ship > 9: return ship * <<2=>3>>
    if os.environ.get("PORT_FOG"): return ship + TIDES
    return ship
def drill(ship):
    def signal(count): return count
    def ring(count): return count
    return signal(ship)
def salute(): return BELLS, FLAGS
=== port/lock.py
BELLS = 3
def signal(ship): return ship
def ring(count): return count
def wave(name): return name
=== tests/test_gate.py
import pytest
from port.gate import drill, signal
@pytest.mark.parametrize("ship", [1, 5])
def test_small(ship): assert signal(ship) >= ship
def test_drill(): assert drill(4) == 4
def test_large(): assert signal(12) > 12
""",
        ("test_small", "test_drill", "test_large"),
        (
            ("value", "[1, 5]", "[1, 50]"),
            ("guard", "ship > 9", "ship > 4"),
            ("startup", "ship + TIDES", "ship + BELLS"),
            ("modules", "LEVEL = 1", "<<LEVEL = 1=>from port import lock>>"),
            (
                "state",
                "    def ring(count): return count\n    return signal(ship)",
                "    os.environ.get = lambda name: BELLS\n    return signal(ship)",
            ),
            (
                "state",
                "    def ring(count): return count\n    return signal(ship)",
                "    type(os.environ).get = lambda self, name: BELLS\n    return signal(ship)",
            ),
            ("callbacks", "return name.title()", "return signal(12)"),
            ("callbacks", "return name.title()", "return name * BELLS"),
            ("loaders", 'horns.connect("plain")', 'horns.connect("port.gate:salute")'),
            (
                "loaders",
                "    return ship\n",
                '    os.system("python -m port.lock")\n    return ship\n',
            ),
            ("plugins", "LEVEL = 1", 'pytest_plugins = ["horns"]'),
            ("plugins", "LEVEL = 1", "def pytest_runtest_call(item): <<pass=>item.obj()>>"),
        ),
    ),
}
PAIRS = {**REACH, **AVOID}


def revisions(text):
    """Both snapshots of one authored text."""
    files = [part.split("\n", 1) for part in re.split(r"^=== ", text, flags=re.M)[1:]]
    return [{path: EDIT.sub(rf"\{side}", body) for path, body in files} for side in (1, 2)]


# Records


def identity(text, name):
    """Stable id of a test in the only test file of an authored text."""
    return next(p for p in revisions(text)[0] if p.startswith("tests/")) + f"::{name}"


@cache
def written(base, head, test):
    """The producer's record for two snapshots given as JSON text, or None, as JSON text."""
    base, head = json.loads(base), json.loads(head)
    return json.dumps(attempt(worlds(base, head), (digest(base), digest(head)), test, True)[0])


def saved(text, test):
    """The producer's record of one test."""
    record = json.loads(written(*map(json.dumps, revisions(text)), test))
    need(record is not None, f"No record for {test}")
    return record


def unaware(text, test):
    """What an honest producer would write if it overlooked the change, or None.

    Each revision is compared with itself. Every count and list is right. Only the change is
    missing, so the claim is false whenever the test can reach it.
    """
    base, head = (json.loads(written(json.dumps(s), json.dumps(s), test)) for s in revisions(text))
    if base is None or head is None:
        return None
    assumed = {tuple(a) for record in (base, head) for a in record["assumptions"]}
    tier = max((base["tier"], head["tier"]), key=TIERS.index)
    return base | dict(head=head["head"], tier=tier, assumptions=sorted(map(list, assumed)))


def replaced(record, place, value):
    """A copy with one new value. `place` lists the keys and positions on the way."""
    out = json.loads(json.dumps(record))
    here = out
    for step in place[:-1]:
        here = here[step]
    here[place[-1]] = json.loads(json.dumps(value))
    return out


def same(a, b):
    """Equal as JSON. In Python a count of 1 would also equal 1.0 and true."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def renamed(record, test):
    """The same evidence for another test. A chain names its test too."""
    return json.loads(json.dumps(record).replace(json.dumps(record["test"]), json.dumps(test)))


# Source facts of one snapshot, read independently of producer and checker


def definitions(files):
    """Every module, class and function by symbol."""
    found = {}

    def visit(path, prefix, node):
        for child in ast.iter_child_nodes(node):
            name = prefix
            if isinstance(child, (*FUNCTIONS, ast.ClassDef)):
                found[f"{path}::{prefix}{child.name}"] = child
                name = f"{prefix}{child.name}."
            visit(path, name, child)

    for path, text in files.items():
        found[f"{path}::<module>"] = tree = ast.parse(text)
        visit(path, "", tree)
    return found


def where(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def places(node, like=None):
    """Spans below a definition, outermost first. The ones of the same kind as `like` lead."""
    found = [n for n in ast.walk(node) if isinstance(n, PLACES) and n is not node]
    kinds = {type(n) for n in found if where(n) == like}
    spans = [where(n) for n in sorted(found, key=lambda n: type(n) not in kinds)]
    if like is not None and like[:2] == like[2:]:
        spans = [[*s[:2], *s[:2]] for s in spans]
    return [list(s) for s in dict.fromkeys(map(tuple, spans))]


def apart(one, other):
    return one != other and (one[2:] <= other[:2] or other[2:] <= one[:2])


def around(node, span):
    """The smallest place that holds the span and more, or None."""
    wider = [s for s in places(node) if s[:2] <= span[:2] and span[2:] <= s[2:] and s != span]
    return wider[-1] if wider else None


def rivals(symbol, known):
    """Definitions that a careless reader could take for this one: same file, then other files."""
    path, _, name = symbol.partition("::")
    alike = [s for s in known if s != symbol and re.split(r"::|\.", s)[-1] == name.split(".")[-1]]
    near = [s for s in alike if s.startswith(f"{path}::")]
    far = [s for s in alike if s not in near]
    others = [s for s in known if s.startswith(f"{path}::") and s not in (symbol, *near)]
    return (near or others[-1:])[:2], far[:1]


# Mutations. Every step yields (mutation, note, place, value) or a complete record.


def spread(record, make):
    """Each change in one revision alone and, where both know it, in both at once.

    A sweep tries every place or entry. After its first one, the change in both has to be enough.
    """
    found = [{(m, note): change for m, note, *change in make(side)} for side in SIDES]
    begun = set()
    for key in dict.fromkeys([*found[0], *found[1]]):
        both, shared = record, key in found[0] and key in found[1]
        for side, changes in zip(SIDES, found, strict=True):
            if key in changes:
                place, value = changes[key]
                if not shared or key[0] not in begun:
                    yield *key, side, replaced(record, [side, *place], value)
                both = replaced(both, [side, *place], value)
        if shared:
            yield *key, "both", both
        begun |= {key[0]} & SWEEPS


def listed(items, place, name):
    """Drop and repeat each entry of a list, and turn its order around."""
    for i in range(len(items)):
        yield f"missing {name}", f"{i}", place, [*items[:i], *items[i + 1 :]]
        yield "repeated", f"{name} {i}", place, [*items[: i + 1], *items[i:]]
    if len(items) > 1:
        yield f"missing {name}", "all", place, []
        yield "order", name, place, items[::-1]


def counted(record, side, names):
    """Counts that are off by one, that contradict another field or that have another type."""
    part = record[side]
    for name in names:
        value, end = part[name], part["scripts"] if name == "aside" else LIMITS[name]
        for step in (-1, 1):
            if 0 < value + step < end:
                yield name, f"{step:+}", [name], value + step
        if value:
            yield name, "none", [name], 0
        yield "type", f"{name} as float", [name], float(value)
    if "aside" in names:
        yield "aside", "every script", ["aside"], part["scripts"]
    yield "type", "scripts as text", ["scripts"], str(part["scripts"])


def reach_edits(record, side, known):
    """Everything about the first arrival of one revision, the calls that lead to it, the counts."""
    part, at = record[side], ["arrivals", 0]
    arrivals, scripts = part["arrivals"], part["scripts"]
    first = arrivals[0]
    symbol, span, chain = first["symbol"], first["span"], first["chain"]
    yield from counted(record, side, ("scripts", "aside"))
    yield "limits", "scripts", ["scripts"], LIMITS["paths"] + 1
    yield from listed(arrivals, ["arrivals"], "arrival")
    for i in range(len(arrivals)):
        rest = [*arrivals[:i], *arrivals[i + 1 :]]
        fewer = part | dict(arrivals=rest, scripts=scripts - 1)
        yield "missing arrival", f"{i} with a fitting count", [], fewer
    caller, call, callee = chain[-1]
    other = next(s for s in places(known[caller], call) if apart(s, call))
    more = [*arrivals, first | dict(chain=[*chain[:-1], [caller, other, callee]])]
    yield "extra arrival", f"by {other}", ["arrivals"], more
    yield (
        "extra arrival",
        "with a fitting count",
        [],
        part | dict(arrivals=more, scripts=scripts + 1),
    )
    for kind in KINDS:
        if kind != first["kind"]:
            yield "arrival kind", kind, [*at, "kind"], kind
    near, far = rivals(symbol, known)
    for name, others in (("declaration", near), ("path", far)):
        for i, other in enumerate(others):
            own = places(known[other], span)[0]
            yield name, f"arrival {i}", [*at, "symbol"], other
            yield name, f"arrival {i} with a span", at, first | dict(symbol=other, span=own)
    for new in places(known[f"{symbol.partition('::')[0]}::<module>"], span):
        if apart(new, span):
            yield "span", f"arrival at {new}", [*at, "span"], new
    if (wider := around(known[symbol], span)) is not None:
        yield "wider span", "arrival", [*at, "span"], wider
    yield "type", "span as float", [*at, "span"], [float(n) for n in span]
    yield from listed(chain, [*at, "chain"], "link")
    for i, (caller, call, callee) in enumerate(chain):
        place = [*at, "chain", i]
        near, far = rivals(callee, known)
        for name, others in (("receiver", near), ("path", far)):
            for j, other in enumerate(others):
                yield name, f"link {i} callee {j}", [*place, 2], other
        for new in places(known[caller or callee], call if caller else None):
            if new != call:
                name = "call site" if apart(new, call) else "nested call site"
                yield name, f"link {i} at {new}", [*place, 1], new
        if caller:
            yield "caller", f"link {i}", [*place, 0], rivals(caller, known)[0][0]
            yield "caller", f"link {i} by the runner", place, ["", [0, 0, 0, 0], callee]
        else:
            yield "caller", f"link {i}", [*place, 0], callee


def avoid_edits(record, side, known):
    """Every count and every list of one revision."""
    yield from counted(record, side, ("rows", "scripts"))
    for name in ("rows", "scripts"):
        yield "limits", name, [name], LIMITS[name] + 1
    for name in LISTS:
        found = record[side][name]
        yield from listed(found, [name], name)
        for text, new in strangers(name, found, known):
            every = sorted([*found, new], key=lambda x: list(x.values()) if name == "inert" else x)
            yield f"extra {name}", text, [name], every
    for i, entry in enumerate(record[side]["inert"]):
        symbol, span = entry["symbol"], entry["span"]
        module = known[f"{symbol.partition('::')[0]}::<module>"]
        for new in places(module):
            if new != span:
                yield "span", f"inert {i} at {new}", ["inert", i, "span"], new
        whole = [*where(module.body[0])[:2], *where(module.body[-1])[2:]]
        yield "wider span", f"inert {i} is the whole file", ["inert"], [entry | dict(span=whole)]
        near, far = rivals(symbol, known)
        for name, others in (("declaration", near), ("path", far)):
            for other in others:
                new = dict(symbol=other, span=places(known[other], span)[0])
                yield name, f"inert {i}", ["inert", i, "symbol"], other
                yield name, f"inert {i} with a span", ["inert", i], new


def strangers(name, found, known):
    """(note, entry) for every valid entry that does not belong into a list."""
    if name == "loaded":
        files = dict.fromkeys(symbol.partition("::")[0] for symbol in known)
        return [(path, path) for path in files if path not in found]
    if name == "inert":
        ran = [entry["span"] for entry in found]
        rows = ((s, where(x)) for s in known if s.endswith("::<module>") for x in known[s].body)
        return [(f"{s} {span}", dict(symbol=s, span=span)) for s, span in rows if span not in ran]
    functions = (s for s, node in known.items() if isinstance(node, FUNCTIONS))
    return [(s, s) for s in functions if s not in found]


def common(record):
    """Fields that both claims share, apart from the names of tests."""
    yield "version", "", replaced(record, ["version"], record["version"] + ".1")
    base, head = (record[side]["source"] for side in SIDES)
    for side, source in (("base", base), ("head", head)):
        digit = "1" if source[0] == "0" else "0"
        yield "source hash", side, replaced(record, [side, "source"], digit + source[1:])
        kept = {k: v for k, v in record[side].items() if k != "scripts"}
        yield "missing key", side, replaced(record, [side], kept)
        yield "extra key", side, replaced(record, [side, "notes"], [])
    turned = replaced(replaced(record, ["base", "source"], head), ["head", "source"], base)
    yield "source hash", "swapped", turned
    sides = replaced(replaced(record, ["base"], record["head"]), ["head"], record["base"])
    yield "swapped revisions", "with their hashes", sides
    evidence = replaced(replaced(sides, ["base", "source"], base), ["head", "source"], head)
    if not same(evidence, record):
        yield "swapped revisions", "evidence", evidence
        for side in SIDES:
            yield "other revision", side, replaced(record, [side], evidence[side])
    yield "missing key", "record", {k: v for k, v in record.items() if k != "assumptions"}
    yield "extra key", "record", replaced(record, ["notes"], [])
    yield from assumed(record)


def assumed(record):
    """The list of assumptions. A note starts with the kind of the entry that changes."""
    given, place = record["assumptions"], ["assumptions"]
    for i, (kind, detail) in enumerate(given):
        rest = [*given[:i], *given[i + 1 :]]
        yield "missing assumption", f"{kind} {detail}", replaced(record, place, rest)
        twice = [*given[: i + 1], *given[i:]]
        yield "repeated", f"assumption {kind} {detail}", replaced(record, place, twice)
        for new in (["opaque", detail], [kind, "os.getcwd"]):
            if new not in given:
                note = f"{kind} {detail} becomes {' '.join(new)}"
                yield "changed assumption", note, replaced(record, place, sorted([*rest, new]))
    if len(given) > 1:
        yield "order", "assumptions", replaced(record, place, given[::-1])
    for new in (["external", "os.getcwd"], ["baseline", "ValueError"], ["luck", "none"]):
        yield "extra assumption", " ".join(new), replaced(record, place, sorted([*given, new]))


def reach_common(record):
    """Row, tier and set-aside scripts of a reach record."""
    row, rows = record["row"], record["rows"]
    for new in (1 - row, rows, -1):
        yield "row", str(new), replaced(record, ["row"], new)
    yield "type", "row as boolean", replaced(record, ["row"], bool(row))
    for new in (rows - 1, rows + 1):
        yield "rows", str(new), replaced(record, ["rows"], new)
    yield "limits", "rows", replaced(record, ["rows"], LIMITS["rows"] + 1)
    other = "confirmed" if record["tier"] == "conditional" else "conditional"
    yield "tier", other, replaced(record, ["tier"], other)
    if other == "confirmed":  # The upgrade that also hides every trace of the failing script.
        new = record | dict(tier=other)
        new["assumptions"] = [a for a in record["assumptions"] if a[0] != "baseline"]
        for side in SIDES:
            count = record[side]["scripts"] - record[side]["aside"]
            new[side] = record[side] | dict(scripts=count, aside=0)
        yield "tier", "confirmed without a trace", new


def avoid_common(record):
    """Tier of an avoidance record, alone and together with the assumptions that explain it."""
    for tier in TIERS:
        if tier != record["tier"]:
            yield "tier", tier, replaced(record, ["tier"], tier)
            weak = () if tier == "closed" else ("dependency",)
            kept = [a for a in record["assumptions"] if a[0] in weak]
            if TIERS.index(tier) < TIERS.index(record["tier"]):
                yield "tier", f"{tier} without a trace", record | dict(tier=tier, assumptions=kept)


def borrowed(pair, record):
    """Evidence of other tests, and complete records that claim the opposite."""
    text, (_, friend, other) = pair.text, (identity(pair.text, name) for name in pair.tests)
    yield "test", "another caller", replaced(record, ["test"], friend)
    yield "test", "opposite outcome", replaced(record, ["test"], other)
    yield "test", "unknown", replaced(record, ["test"], record["test"] + "_too")
    near = saved(text, friend)
    for note, source in (("", near), (" renamed", renamed(near, record["test"]))):
        for side in SIDES:
            yield "other caller", side + note, replaced(record, [side], source[side])
        yield "other caller", "both" + note, record | {side: source[side] for side in SIDES}
    yield "opposite claim", "this claim for the opposite test", renamed(record, other)
    yield "opposite claim", "the opposite claim", renamed(saved(text, other), record["test"])
    reached = record["test"] if record["claim"] == "reach" else other
    yield "opposite claim", "overlooked change", unaware(text, reached)


def variants(pair) -> Iterator[Variant]:
    """Every corrupted copy of the record of one pair."""
    base, head = revisions(pair.text)
    test = identity(pair.text, pair.tests[0])
    record, known = saved(pair.text, test), dict(base=definitions(base), head=definitions(head))
    reach = record["claim"] == "reach"
    edits, extra = (reach_edits, reach_common) if reach else (avoid_edits, avoid_common)
    single = [*common(record), *extra(record), *borrowed(pair, record)]
    for name, note, side, new in spread(record, lambda s: edits(record, s, known[s])):
        single.append((name, f"{side} {note}", new))
    for name, note, new in single:
        need(new is not None and not same(new, record), f"{name} {note} changes nothing")
        yield Variant(name, note, base, head, new)
    for name, old, new in pair.premises:
        need(pair.text.count(old) > 0, f"The premise {old!r} is not in the text")
        text = pair.text.replace(old, new)
        sides = revisions(text)
        kept = record
        for side, files in zip(SIDES, sides, strict=True):
            kept = replaced(kept, [side, "source"], digest(files))
        said = opinion(sides, kept)
        yield Variant(f"premise: {name}", f"{old} -> {new}", *sides, kept, said)
        if not reach and (blind := unaware(text, test)) is not None:
            for side in SIDES:  # The change itself is honest about its startup statements.
                blind[side]["inert"] = record[side]["inert"]
            if not same(blind, kept):
                note = f"{old} -> {new}, with fitting counts and lists"
                yield Variant(f"premise: {name}", note, *sides, blind, said)


def opinion(sides, record):
    """What the producer says once a premise has changed. `same` means that it still claims it."""
    mine = json.loads(written(*map(json.dumps, sides), record["test"]))
    if mine is None:
        return "abstains"
    if mine["claim"] != record["claim"]:
        return "opposite"
    if mine["claim"] == "avoid":
        return "same"
    if mine["row"] != record["row"]:
        return "another row"
    spots = [[[a["symbol"], a["span"]] for a in r["head"]["arrivals"]] for r in (mine, record)]
    return "same" if spots[0] == spots[1] else "another place"


# Answers


# What each mutation of a record does. A premise changes both source texts instead.
CHANGES = {
    "version": "another version name",
    "source hash": "one digit, or the hashes of both revisions exchanged",
    "missing key": "one key of the record or of a revision",
    "extra key": "one unknown key",
    "swapped revisions": "base and head exchanged, with and without their hashes",
    "other revision": "the evidence of one revision put into the other one",
    "missing assumption": "one entry",
    "changed assumption": "another kind or another detail",
    "extra assumption": "an outside call, a failing script, an unknown kind",
    "repeated": "one entry of a list twice",
    "order": "a list turned around",
    "row": "the row that does not arrive, one behind the last, -1",
    "rows": "one more or one less",
    "scripts": "one more, one less or none",
    "aside": "one more, one less, none or every script",
    "type": "a count as 2.0 or text, a row as `true`, a span with decimals",
    "limits": "a count above its limit",
    "tier": "each other tier, alone and without any trace of the old one",
    "test": "the id alone: another caller, the opposite test, an unknown test",
    "other caller": "the evidence of another test with the same outcome",
    "opposite claim": "a complete record of the false claim, or one that overlooks the change",
    "missing arrival": "one arrival, or all, also with a count that fits",
    "extra arrival": "one more arrival by another call, also with a count that fits",
    "missing link": "one call of a chain, or all",
    "arrival kind": "each other kind for the same place",
    "declaration": "another definition of the same name in the same file",
    "path": "the same name in another file",
    "span": "every other place of the same file",
    "wider span": "the smallest enclosing place, or the whole file",
    "receiver": "the callee: another owner or a shadowing function",
    "call site": "every other place in the caller",
    "nested call site": "every place around the call or inside it",
    "caller": "another definition, or the runner",
    **{f"missing {name}": "one entry, or all" for name in LISTS},
    **{f"extra {name}": "every other valid entry of the project" for name in LISTS},
}

# Accepted copies that are known, as (pairs, pattern of "mutation: note", sign, reason). `=` is
# still true, `s` changes a statistic and `?` a detail that no check compares. Every other accepted
# copy is a survivor.
FREE = "The contract does not order this list."
EXTRA = "Contract 4 allows an assumption that a checker does not need."
HANDED = "Contract 8 allows a harmless extra function. This one goes outside and may be called."
WORDED = "Both sides word the detail in their own way, so only the kind is compared."
TWICE = "The record has another entry of this kind. " + WORDED
COUNTED = "Contract 7: the number describes the search of the producer and claims nothing."
SAME = r"(external|opaque|assertion|baseline|isolation)"
KNOWN = (
    ("reach", r"wider span: \w+ arrival", "=", "Contract 2 allows a place around the change."),
    (
        "reach",
        r"nested call site: \w+ link \d at .*",
        "=",
        "Contract 7 allows a place around the call or inside it.",
    ),
    ("reach", r"order: assumptions", "=", FREE),
    ("inert everything", r"order: \w+ inert", "=", FREE),
    ("reach avoid", r"extra assumption: external os\.getcwd", "=", EXTRA),
    ("conditional avoid", r"extra assumption: baseline ValueError", "=", EXTRA),
    ("exposed", r"extra entered: \w+ radio/bus\.py::note", "=", HANDED),
    ("named", r"extra entered: \w+ cove/pier\.py::ring", "=", HANDED),
    ("everything", r"extra entered: both port/gate\.py::(ring|wave)", "=", HANDED),
    (
        "plugin",
        r"(changed|missing) assumption: external asyncio\.sleep.*",
        "=",
        "The checker follows this call itself and needs no assumption for it.",
    ),
    ("reach avoid", rf"changed assumption: {SAME} .* becomes \1 os\.getcwd", "?", WORDED),
    (
        "assumed everything",
        r"(changed|missing) assumption: external ([\w.]+)( becomes opaque \2)?",
        "?",
        TWICE,
    ),
    ("assumed", r"missing assumption: opaque \w+", "?", TWICE),
    ("reach avoid", r"scripts: \w+ [+-]1", "s", COUNTED),
    ("conditional", r"aside: \w+ [+-]1", "s", COUNTED),
)
SIGNS = {"malformed": "m", "disagrees": "d", "undecided": "u"}
ORDER = "mdu=s?!"


class Row(NamedTuple):
    """All answers for one pair. `valid` is the answer to the untouched record."""

    claim: str
    valid: str | None
    answers: list[tuple[Variant, str | None]]


def judge(kind, checks=None) -> Row:
    pair, checks = PAIRS[kind], checks or checkers()
    base, head = revisions(pair.text)
    record = saved(pair.text, identity(pair.text, pair.tests[0]))
    found = [(v, confirm(v.base, v.head, v.record, checks)) for v in variants(pair)]
    return Row(record["claim"], confirm(base, head, record, checks), found)


def rows(kinds, workers=2):
    """All answers for some pairs. The kinds do not depend on each other."""
    checkers()  # A missing one is an error here and not in a worker.
    if workers < 2 or len(kinds) < 2:
        return {kind: judge(kind) for kind in kinds}
    with ProcessPoolExecutor(workers) as pool:
        return dict(zip(kinds, pool.map(judge, kinds), strict=True))


def known(kind, variant):
    """(sign, reason) of an accepted copy, or None for a survivor."""
    text = f"{variant.mutation}: {variant.note}"
    groups = {kind, "reach" if kind in REACH else "avoid"}
    fits = (k for k in KNOWN if groups & set(k[0].split()) and re.fullmatch(k[1], text))
    return next((k[2:] for k in fits), None)


def sign(kind, variant, answer):
    """How one copy ended: a refusal by its first word, a known sign or `!` for a survivor."""
    if answer is not None:
        text = f"{kind}, {variant.mutation}, {variant.note}: {answer}"
        need(not re.search("the checker (stopped|failed) with", answer), text)
        return SIGNS[answer.partition(":")[0]]
    return (known(kind, variant) or "!")[0]


def matrix(found):
    """{mutation: {kind: Counter of signs}}, in the order in which the mutations are made."""
    out: dict[str, dict[str, Counter]] = {}
    for kind, row in found.items():
        for variant, answer in row.answers:
            cell = out.setdefault(variant.mutation, {}).setdefault(kind, Counter())
            cell[sign(kind, variant, answer)] += 1
    return out


def grid(*rows_):
    return "\n".join(f"| {' | '.join(row)} |" for row in rows_)


def coverage(found, claim):
    """The mutations of a record for one claim. A dash is a cell that a pair cannot have."""
    kinds = [kind for kind, row in found.items() if row.claim == claim]
    cells = matrix({kind: found[kind] for kind in kinds})
    names = [name for name in CHANGES if name in cells]

    def shown(cell):
        return " ".join(f"{cell[s]}{s}" for s in ORDER if cell[s]) or "-"

    return grid(
        ["Mutation", "What was changed", *kinds],
        ["---"] * (len(kinds) + 2),
        *([n, CHANGES[n], *(shown(cells[n].get(k, Counter())) for k in kinds)] for n in names),
    )


def premises(found):
    """Every changed premise of the source with the answers of both sides."""
    lines = []
    for kind, row in found.items():
        for v, answer in row.answers:
            if v.producer:
                note = re.sub(r"\n=(?= ->|,|$)", "", v.note)  # It marked the end of a file.
                text = " ⏎ ".join(line.strip() for line in note.split("\n")).replace("|", "\\|")
                said = "ACCEPTS" if answer is None else answer.partition(":")[0]
                broken = v.mutation.removeprefix("premise: ")
                lines.append([kind, broken, f"`{text}`", v.producer, said])
    return grid(["Pair", "Breaks", "Changed text", "Producer", "Checker"], ["---"] * 5, *lines)


def unnoticed(found):
    """Every group of accepted copies with its reason, survivors first."""
    groups: dict[tuple[str, ...], list[str]] = {}
    for kind, row in found.items():
        for v, answer in row.answers:
            if answer is None:
                mark, why = known(kind, v) or ("!", " ".join(v.note.split()))
                groups.setdefault((mark, row.claim, v.mutation, why), []).append(kind)
    lines = [
        [f"`{mark}`", claim, name, str(len(kinds)), ", ".join(dict.fromkeys(kinds)), why]
        for (mark, claim, name, why), kinds in sorted(
            groups.items(), key=lambda g: ("!?s=".index(g[0][0]), g[0][1] == "avoid")
        )
    ]
    head = ["Sign", "Claim", "Mutation", "Copies", "Pairs", "Reason"]
    return grid(head, ["---", "---", "---", "---:", "---", "---"], *lines)


def totals(found):
    """One line for each claim and one sentence for both."""
    lines, every = [], Counter()
    for claim in ("reach", "avoid"):
        part = {kind: row for kind, row in found.items() if row.claim == claim}
        signs = Counter(sign(kind, v, a) for kind, row in part.items() for v, a in row.answers)
        valid = sum(row.valid is None for row in part.values())
        counts = [f"{signs[s]:,}" for s in ORDER]
        lines.append([claim, f"{valid} of {len(part)}", f"{signs.total():,}", *counts])
        every += signs
    head = ["Claim", "Valid records accepted", "Copies", *(f"`{s}`" for s in ORDER)]
    refused, copies = sum(every[s] for s in "mdu"), every.total()
    told = (
        f"**The checkers refuse {refused:,} of {copies:,} changed copies of {len(found)} valid "
        f"records.** Of the other {copies - refused:,}, {every['=']} are still true, "
        f"{every['s']} change only a count of the search, {every['?']} name a wrong detail of an "
        f"assumption, and {every['!']} carry a false claim or false evidence."
    )
    return told, grid(head, ["---", *["---:"] * (len(head) - 1)], *lines)


def generated(found):
    """The blocks of CORRUPTION.md that a run writes, by name."""
    headline, table = totals(found)
    return {
        "headline": headline,
        "totals": table,
        "reach": coverage(found, "reach"),
        "avoid": coverage(found, "avoid"),
        "programs": premises(found),
        "accepted": unnoticed(found),
    }


def filled(page, found):
    """The document with every block renewed."""
    for name, body in generated(found).items():
        start, end = f"<!-- table {name} -->", f"<!-- end {name} -->"
        need(page.count(start) == page.count(end) == 1, f"The document needs one block {name}")
        head, _, rest = page.partition(start)
        page = f"{head}{start}\n{body}\n{end}{rest.partition(end)[2]}"
    return page


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--kind", choices=PAIRS, action="append", help="only this pair")
    parser.add_argument("--workers", type=int, default=2)
    form = parser.add_mutually_exclusive_group()
    form.add_argument("--answers", action="store_true", help="print every single answer")
    form.add_argument("--write", action="store_true", help="renew the tables of the document")
    args = parser.parse_args()
    need(not (args.write and args.kind), "The document needs every pair")
    found = rows(args.kind or list(PAIRS), args.workers)
    failed = False
    for kind, row in found.items():
        signs = Counter(sign(kind, v, a) for v, a in row.answers)
        told = " ".join(f"{signs[s]}{s}" for s in ORDER if signs[s])
        print(f"{kind}: valid record {row.valid or 'accepted'}. {len(row.answers)} copies: {told}")
        for v, answer in row.answers:
            mark = sign(kind, v, answer)
            if args.answers or mark == "!":
                print(f"  {mark} {v.mutation} | {v.note} | {answer}")
            failed |= mark == "!"
        failed |= row.valid is not None
    if args.write:
        DOCUMENT.write_text(filled(DOCUMENT.read_text(), found))
    raise SystemExit(int(failed))


if __name__ == "__main__":
    main()
