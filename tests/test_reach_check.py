"""What the second reader of a reach record accepts and refuses, on small authored changes.

A row opens with `* name | kind symbol | reason`. The middle says what the test arrives at, with
`kind/kind` where base and head differ. A line that starts with `<` is in the base only, one with
`>` in the head only. `<<this|that>>` opens two programs of equal length. With `this` the test
arrives. With `that` it does not, or nobody can know. So every place of the first program is also in
the second one, and the record of the first is a false claim about the second. The answers follow
from the language reference and the contract. A program is text and never runs.
"""

import ast
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

import pytest

ROOT = Path(__file__).resolve().parents[1]

CALLS = """
* plain call | operation kiln.py::fire | the test calls the changed function, not its neighbour
=== kiln.py
def fire(heat):
<     return heat + 1
>     return heat + 2
def cool(heat):
    return heat
=== test_kiln.py
from kiln import cool, fire
def test_it():
    assert <<fire|cool>>(3)

* nested call | operation glaze.py::thick | an argument is evaluated before the call that takes it
=== glaze.py
def thick(layers):
<     return layers * 2
>     return layers * 3
def trim(depth, most):
    return min(depth, most)
def coat(layers, most):
    return trim(thick(layers), most)
=== test_glaze.py
from glaze import coat, trim
def test_it():
    assert <<coat|trim>>(2, 9) < 9

* argument order | operation dock.py::price | arguments run from the left, so the first can raise
=== dock.py
def weigh(load):
    if load < 0:
        raise ValueError(load)
    return load
def price(load):
<     return load * 4
>     return load * 5
def bill(load):
    return max(weigh(load), price(load))
=== test_dock.py
from dock import bill
def test_it():
    try:
        bill(<<+1|-1>>)
    except ValueError:
        pass

* function as argument | operation press.py::fold | a parameter holds the function that was passed
=== press.py
def fold(sheet):
<     return sheet + "a"
>     return sheet + "b"
def flat(sheet):
    return sheet
def apply(tool, sheet):
    return tool(sheet)
=== test_press.py
from press import apply, flat, fold
def test_it():
    assert apply(<<fold|flat>>, "page")

* table of functions | operation winch.py::lift | the key picks the function
=== winch.py
def lift():
<     return 1
>     return 2
def drop():
    return 0
MOVES = {"hoist": lift, "lower": drop}
def move(word):
    return MOVES[word]()
=== test_winch.py
from winch import move
def test_it():
    move("<<hoist|lower>>")

* recursion | operation shaft.py::floor | every call has its own argument and the last one decides
=== shaft.py
def floor():
<     return 1
>     return 2
def descend(depth):
    if depth > 2:
        return floor()
    if depth < 0:
        return 0
    return descend(depth + 1)
=== test_shaft.py
from shaft import descend
def test_it():
    descend(<<+0|-1>>)

* local name | operation spool.py::tie | a local variable holds the project function or a builtin
=== spool.py
def tie(threads):
<     return len(threads) + 1
>     return len(threads) + 2
def weave(threads):
    knot = <<tie|len>>
    return knot(threads)
=== test_spool.py
from spool import weave
def test_it():
    assert weave("abc")

* sort key | operation scale.py::weight | sorted asks the key for each member, so never for none
=== scale.py
def weight(stone):
<     return stone
>     return -stone
def line_up(stones):
    return sorted(stones, key=weight)
=== test_scale.py
from scale import line_up
def test_it():
    line_up(<<[3]|[ ]>>)

* named but not called | operation flint.py::spark | naming a function does not run it
=== flint.py
def spark():
<     return 1
>     return 2
=== test_flint.py
from flint import spark
def test_it():
    assert spark<<()|  >>

* local in the whole function | operation cabin.py::heat | one assignment makes it local everywhere
=== cabin.py
WOOD = 3
def heat(cold):
    if cold:
        <<COAL|WOOD>> = 5
    used = WOOD
<     return used + 1
>     return used + 2
=== test_cabin.py
from cabin import heat
def test_it():
    try:
        heat(False)
    except NameError:
        pass
"""

DECORATORS = """
* decorator | operation bell.py::chime.wrapper | the decorated name holds the wrapper
=== bell.py
import functools
def chime(func):
    @functools.wraps(func)
    def wrapper(*args):
<         note = 1
>         note = 2
        return func(*args) + note
    return wrapper
@chime
def toll(times):
    return times
def gong(times):
    return times
=== test_bell.py
from bell import gong, toll
def test_it():
    assert <<toll|gong>>(3)

* decorator factory | operation tap.py::limit.decorate.wrapper | the wrapper compares with 3
=== tap.py
def limit(most):
    def decorate(func):
        def wrapper(cups):
            if cups > most:
<                 return -1
>                 return -2
            return func(cups)
        return wrapper
    return decorate
@limit(3)
def pour(cups):
    return cups
=== test_tap.py
from tap import pour
def test_it():
    assert pour(<<5|2>>)

* stacked decorators | operation sieve.py::fine.wrapper | the upper decorator is entered first
=== sieve.py
def coarse(func):
    def wrapper(grain):
        if grain < 0:
            return 0
        return func(grain)
    return wrapper
def fine(func):
    def wrapper(grain):
<         return func(grain) + 1
>         return func(grain) + 2
    return wrapper
@coarse
@fine
def sift(grain):
    return grain
=== test_sieve.py
from sieve import sift
def test_it():
    sift(<<+1|-1>>)

* decorated method | operation gate.py::guarded.wrapper | the wrapper gets the instance first
=== gate.py
def guarded(method):
    def wrapper(self, who):
        if who in self.barred:
<             return "no"
>             return "never"
        return method(self, who)
    return wrapper
class Gate:
    barred = ("fox",)
    @guarded
    def enter(self, who):
        return who
=== test_gate.py
from gate import Gate
def test_it():
    assert Gate().enter("<<fox|hen>>")

* decorator in two forms | operation horn.py::loud.wrapper | the empty form keeps zero as its number
=== horn.py
def blow(force):
    return force
def loud(func=None, *, times=0):
    if func is None:
        return lambda inner: loud(inner, times=times)
    def wrapper():
        for _ in range(times):
<             blow(1)
>             blow(2)
        return func()
    return wrapper
@loud<<(times=1)|(       )>>
def call():
    return "hey"
=== test_horn.py
from horn import call
def test_it():
    assert call() == "hey"

* registered function | operation usher.py::seat | the decorator stores the function under its word
=== usher.py
ACTS = {}
def on(word):
    def keep(func):
        ACTS[word] = func
        return func
    return keep
@on("early")
def seat():
<     return 1
>     return 2
@on("tardy")
def wait():
    return 0
def greet(word):
    return ACTS[word]()
=== test_usher.py
from usher import greet
def test_it():
    greet("<<early|tardy>>")

* class as decorator | operation drum.py::Counted.__call__ | the name holds an instance of the class
=== drum.py
class Counted:
    def __init__(self, func):
        self.func, self.calls = func, 0
    def __call__(self, *args):
<         self.calls += 1
>         self.calls += 2
        return self.func(*args)
<<@Counted|        >>
def beat(times):
    return times
=== test_drum.py
from drum import beat
def test_it():
    assert beat(4) == 4

* name of a wrapper | operation badge.py::show | wraps copies the name of the function
=== badge.py
import functools
def quiet(func):
    <<@functools.wraps(func)|                      >>
    def wrapper():
        return func()
    return wrapper
@quiet
def badge():
    return 1
def show():
    if badge.__name__ == "badge":
<         return 1
>         return 2
    return 0
=== test_badge.py
from badge import show
def test_it():
    show()
"""

CLASSES = """
* inherited method | operation fern.py::Plant.water | the lookup goes on unless a subclass overrides
=== fern.py
class Plant:
    def water(self):
<         return 1
>         return 2
class Fern(Plant):
    def <<prune|water>>(self):
        return 0
=== test_fern.py
from fern import Fern
def test_it():
    Fern().water()

* super in a diamond | operation relay.py::Right.go | super follows the method order of the instance
=== relay.py
class Start:
    def go(self):
        return 0
class Left(Start):
    def go(self):
        return super().go()
class Right(Start):
    def go(self):
<         return 1
>         return 2
class Other(Start):
    pass
class Both(Left, <<Right|Other>>):
    pass
=== test_relay.py
from relay import Both
def test_it():
    Both().go()

* base constructor | operation raft.py::Hull.__init__ | nobody calls it when the override does not
=== raft.py
class Hull:
    def __init__(self, length):
<         self.length = length
>         self.length = abs(length)
class Raft(Hull):
    def __init__(self, logs):
        <<super().__init__(logs)|self.length = logs * 2>>
=== test_raft.py
from raft import Raft
def test_it():
    assert Raft(4).length

* property | operation purse.py::Purse.total | reading the attribute runs the getter
=== purse.py
class Purse:
    def __init__(self, coins):
        self.coins = coins
    @property
    def total(self):
<         return sum(self.coins)
>         return sum(self.coins, 0)
=== test_purse.py
from purse import Purse
def test_it():
    assert Purse([2, 3]).<<total|coins>>

* class method | operation mint.py::Token.__init__ | cls is the class before the dot
=== mint.py
class Coin:
    def __init__(self, worth):
        self.worth = worth
    @classmethod
    def strike(cls, worth):
        return cls(worth)
class Token(Coin):
    def __init__(self, worth):
<         self.worth = worth + 1
>         self.worth = worth + 2
=== test_mint.py
from mint import Coin, Token
def test_it():
    assert <<Token|Coin >>.strike(1).worth

* operator method | operation crate.py::Crate.__add__ | the plus sign runs __add__ of the left side
=== crate.py
class Crate:
    def __init__(self, count):
        self.count = count
    def __add__(self, other):
<         return Crate(self.count + other.count)
>         return Crate(other.count + self.count)
    def __sub__(self, other):
        return Crate(self.count - other.count)
=== test_crate.py
from crate import Crate
def test_it():
    assert (Crate(2) <<+|->> Crate(1)).count

* truth of an object | operation nest.py::Nest.__len__ | without __bool__ a truth test asks __len__
=== nest.py
class Nest:
    def __init__(self, eggs):
        self.eggs = eggs
    def __len__(self):
<         return self.eggs
>         return self.eggs + 0
=== test_nest.py
from nest import Nest
def test_it():
    assert Nest(2)<<     |.eggs>>

* missing attribute | operation shelf.py::Shelf.__getattr__ | it runs when the normal lookup fails
=== shelf.py
class Shelf:
    size = 3
    def __getattr__(self, name):
<         return name
>         return name + "s"
=== test_shelf.py
from shelf import Shelf
def test_it():
    assert Shelf().<<book|size>>

* callable instance | operation stamp.py::Stamp.__call__ | the call enters the class of the instance
=== stamp.py
class Stamp:
    def __init__(self, ink):
        self.ink = ink
    def __call__(self, sheet):
<         return sheet + self.ink
>         return self.ink + sheet
def plain(sheet):
    return sheet
inked = Stamp("red")
def press(tool, sheet):
    return tool(sheet)
=== test_stamp.py
import stamp
def test_it():
    assert stamp.press(stamp.<<inked|plain>>, "page")

* closure counter | operation meter.py::meter.tick | the inner function keeps its count
=== meter.py
def meter(most):
    seen = 0
    def tick():
        nonlocal seen
        seen += 1
        if seen > most:
<             return "full"
>             return "over"
        return "room"
    return tick
=== test_meter.py
from meter import meter
def test_it():
    tick = meter(<<1|2>>)
    tick()
    tick()

* late binding | operation vane.py::point | a closure reads the loop variable when it is called
=== vane.py
def point(way):
    if way == 2:
<         return "east"
>         return "west"
    return "north"
def vanes():
    return [lambda <<   |n=n>>: point(n) for n in (1, 2)]
=== test_vane.py
from vane import vanes
def test_it():
    assert vanes()[0]()

* reflected operator | operation glue.py::Glue.__radd__ | the right side is asked second
=== glue.py
class Paper:
    def __add__(self, other):
        return <<NotImplemented|"paper"       >>
class Glue:
    def __radd__(self, other):
<         return "book"
>         return "card"
=== test_glue.py
from glue import Glue, Paper
def test_it():
    assert Paper() + Glue()

* private name | operation safe.py::Safe.__open | the class name is a part of the attribute name
=== safe.py
class Safe:
    def __open(self):
<         return 1
>         return 2
    def turn(self):
        return self.__open()
class Steel(Safe):
    def <<open_safely|_Safe__open>>(self):
        return 3
=== test_safe.py
from safe import Steel
def test_it():
    assert Steel().turn()

* descriptor | operation dial.py::Dial.__get__ | without __set__ an instance attribute hides it
=== dial.py
class Dial:
    def __get__(self, owner, kind):
<         return 1
>         return 2
class Radio:
    volume = Dial()
    def __init__(self):
        self.<<loudness|volume  >> = 5
=== test_dial.py
from dial import Radio
def test_it():
    assert Radio().volume

* object as a position | operation marker.py::Marker.__index__ | the object is asked for its number
=== marker.py
class Marker:
    def __index__(self):
<         return 1
>         return 2
def read(pages, marker):
    return pages[<<marker |len(())>>]
=== test_marker.py
from marker import Marker, read
def test_it():
    assert read("abc", Marker())

* starred object | operation comet.py::Comet.__iter__ | the star asks the object for its members
=== comet.py
class Comet:
    parts = (1, 2)
    def __iter__(self):
<         return iter(self.parts)
>         return iter(self.parts[:1])
def tail(comet):
    return [<<*comet|comet >>]
=== test_comet.py
from comet import Comet, tail
def test_it():
    assert tail(Comet())

* object without a hash | operation pearl.py::thread | a class with only __eq__ has no hash
=== pearl.py
class Pearl:
    def <<__lt__|__eq__>>(self, other):
        return True
def thread(pearls):
<     return 1
>     return 2
=== test_pearl.py
from pearl import Pearl, thread
def test_it():
    try:
        thread({Pearl()})
    except TypeError:
        pass

* name in a class body | operation dome.py::echo | the body skips the function around it
=== dome.py
size = 1
def echo(count):
    if count == <<1|2>>:
<         return "near"
>         return "close"
    return "far"
def build():
    size = 2
    class Dome:
        size = size
    return echo(Dome.size)
=== test_dome.py
from dome import build
def test_it():
    assert build()

* text on the left | operation note.py::Note.__rmod__ | a subclass of the left type is asked first
=== note.py
class Note(<<str|int>>):
    def __rmod__(self, text):
<         return text
>         return text + "!"
=== test_note.py
from note import Note
def test_it():
    assert "%s" % Note(5)

* namespace of an instance | operation lodge.py::check | the update sets attributes of the object
=== lodge.py
class Lodge:
    warm = False
    def __init__(self, **facts):
        self.__dict__.update(facts)
def check(lodge):
    if lodge.warm:
<         return "stay"
>         return "rest"
    return "leave"
=== test_lodge.py
from lodge import Lodge, check
def test_it():
    assert check(Lodge(<<warm|cold>>=True))

* error of a position | operation ruler.py::read | an object with __index__ is a fine position
=== ruler.py
class Mark:
    def <<__call__ |__index__>>(self):
        return 1
def read(pages, mark):
    try:
        return pages[mark]
    except TypeError:
<         return 1
>         return 2
=== test_ruler.py
from ruler import Mark, read
def test_it():
    assert read("abc", Mark())

* size hint | operation crowd.py::Crowd.__len__ | len needs the method, a list only may ask for it
=== crowd.py
class Crowd:
    def __iter__(self):
        return iter([1])
    def __len__(self):
<         return 1
>         return 2
=== test_crowd.py
from crowd import Crowd
def test_it():
    assert <<len(Crowd()) |list(Crowd())>>
"""

ARGUMENTS = """
* changed default | default hall.py::seats | the call leaves the argument out
=== hall.py
< def seats(rows, width=8):
> def seats(rows, width=10):
    return rows * width
=== test_hall.py
from hall import seats
def test_it():
    assert seats(2<<   |, 3>>)

* changed keyword-only default | default rink.py::Rink.flood | only the short call uses the default
=== rink.py
class Rink:
<     def flood(self, depth, *, passes=2):
>     def flood(self, depth, *, passes=3):
        return depth * passes
=== test_rink.py
from rink import Rink
def test_it():
    assert Rink().flood(4<<          |, passes=1>>)

* shared default | operation diary.py::note | the default list keeps what an earlier call added
=== diary.py
def note(line, lines=[]):
    lines.append(line)
    if len(lines) > 1:
<         return "long"
>         return "full"
    return "short"
=== test_diary.py
from diary import note
def test_it():
    note("a")
    note("b"<<    |, []>>)

* star arguments | operation tally.py::tally | the star hands over one argument for each letter
=== tally.py
def tally(*marks):
    if len(marks) > 2:
<         return "many"
>         return "lots"
    return "few"
=== test_tally.py
from tally import tally
def test_it():
    assert tally(*<<"abc"|"ab" >>)

* keywords from a table | operation brew.py::brew | the key becomes the name of the argument
=== brew.py
def brew(**wishes):
    if wishes.get("strong"):
<         return 9
>         return 8
    return 3
=== test_brew.py
from brew import brew
def test_it():
    assert brew(**{"<<strong|gentle>>": True})

* keywords bind by name | operation chess.py::place | the order in the call does not matter
=== chess.py
def place(row, column):
    if row > column:
<         return "low"
>         return "below"
    return "high"
=== test_chess.py
from chess import place
def test_it():
    assert place(column=<<1|3>>, row=2)

* positional-only name | operation label.py::label | the name stays free for the extra keywords
=== label.py
def label(text, /, **more):
    if "text" in more:
<         return 2
>         return 3
    return 1
=== test_label.py
from label import label
def test_it():
    assert label("a", <<text|size>>="b")

* partial call | operation adze.py::cut | the stored argument comes first
=== adze.py
import functools
def cut(depth, length):
    if depth > length:
<         return "deep"
>         return "far"
    return "flat"
notch = functools.partial(cut, 2)
=== test_adze.py
from adze import notch
def test_it():
    assert notch(<<1|3>>)

* private parameter | operation cage.py::Cage.turn | the class name is a part of the parameter name
=== cage.py
class Cage:
    def turn(self, __size=1):
<         return __size
>         return __size + 1
=== test_cage.py
from cage import Cage
def test_it():
    Cage().turn(<<_Cage__size|__size     >>=4)
"""

ERRORS = """
* changed handler | operation cellar.py::fetch | the handler runs only when the key is missing
=== cellar.py
def fetch(shelf, name):
    try:
        return shelf[name]
    except KeyError:
<         return 0
>         return -1
=== test_cellar.py
from cellar import fetch
def test_it():
    fetch({"port": 4}, "<<wine|port>>")

* changed exception class | operation larder.py::grab | no earlier handler may accept the error
=== larder.py
def grab(shelf, name):
    try:
        return shelf[name]
    except TypeError:
        return 0
<     except KeyError:
>     except LookupError:
        return 1
=== test_larder.py
from larder import grab
def test_it():
    grab({"jam": 1}, <<"x"|[ ]>>)

* handler of a base class | operation pipe.py::mend | the first handler that fits takes the error
=== pipe.py
class Leak(Exception):
    pass
class Burst(Leak):
    pass
def mend(kind):
    try:
        raise kind("wet")
    except Burst:
        return "new"
    except Leak:
<         return "tape"
>         return "glue"
=== test_pipe.py
from pipe import Burst, Leak, mend
def test_it():
    assert mend(<<Leak |Burst>>)

* error object | operation fuse.py::reset | the handler reads what the raise gave to the error
=== fuse.py
class Blown(Exception):
    def __init__(self, amps):
        super().__init__(amps)
        self.amps = amps
def load(amps):
    raise Blown(amps)
def reset(amps):
    try:
        load(amps)
    except Blown as error:
        if error.amps > 3:
<             return "swap"
>             return "replace"
        return "flip"
=== test_fuse.py
from fuse import reset
def test_it():
    assert reset(<<5|2>>)

* else clause | operation abacus.py::read | else runs only when the body raised nothing
=== abacus.py
def read(text):
    try:
        beads = int(text)
    except ValueError:
        return 0
    else:
<         return beads + 1
>         return beads + 2
=== test_abacus.py
from abacus import read
def test_it():
    read("<<7|x>>")

* finally clause | operation tent.py::fold | finally runs although the body returned
=== tent.py
def fold(pegs):
<     pegs.append(1)
>     pegs.append(2)
def camp(pegs):
    try:
        return len(pegs)
    <<finally          |except ValueError>>:
        fold(pegs)
=== test_tent.py
from tent import camp
def test_it():
    assert camp([]) == 0

* error policy | operation judge.py::worth_a_retry | the policy is asked only about an error
=== judge.py
def worth_a_retry(error):
<     return isinstance(error, TimeoutError)
>     return isinstance(error, (TimeoutError, IndexError))
def first(tries):
    try:
        return tries[0]
    except IndexError as error:
        return worth_a_retry(error)
=== test_judge.py
from judge import first
def test_it():
    first(<<(  )|(1,)>>)

* passed on error | operation parcel.py::open_up | a strict call raises again and never gets there
=== parcel.py
def open_up(text, strict):
    try:
        count = int(text)
    except ValueError:
        if strict:
            raise
        count = 0
<     return count + 1
>     return count + 2
=== test_parcel.py
from parcel import open_up
def test_it():
    try:
        open_up("x", <<False|True >>)
    except ValueError:
        pass

* retry loop | operation pump.py::prime | the third attempt happens only after two failures
=== pump.py
class Dry(Exception):
    pass
def prime(attempt, dry):
    if attempt < dry:
        raise Dry(attempt)
    if attempt > 1:
<         return "wet"
>         return "full"
    return "damp"
def start(dry):
    for attempt in range(3):
        try:
            return prime(attempt, dry)
        except Dry:
            continue
    return None
=== test_pump.py
from pump import start
def test_it():
    assert start(<<2|1>>)

* second line under raises | operation bolt.py::turn | the block ends at the first error
=== bolt.py
def check(size):
    if size < 0:
        raise ValueError(size)
def turn(size):
<     raise ValueError("tight")
>     raise ValueError("stuck")
=== test_bolt.py
import pytest
from bolt import check, turn
def test_it():
    with pytest.raises(ValueError):
        check(<<+4|-4>>)
        turn(4)

* line after raises | operation basin.py::fill | an error of another class ends the test
=== basin.py
def drain(plugs):
    return plugs["main"]
def fill():
<     return 1
>     return 2
=== test_basin.py
import pytest
from basin import drain, fill
def test_it():
    with pytest.raises(<<KeyError |TypeError>>):
        drain({})
    fill()

* suppressed error | operation quilt.py::sew | suppress swallows the listed class only
=== quilt.py
import contextlib
def sew():
<     return 1
>     return 2
def patch(pieces):
    with contextlib.suppress(<<IndexError|KeyError  >>):
        pieces.pop()
    return sew()
=== test_quilt.py
from quilt import patch
def test_it():
    patch([])

* return in finally | operation door.py::knock | a return in finally drops the error
=== door.py
def lock(turns):
    try:
        raise ValueError(turns)
    finally:
        <<return  turns|turns = turns>>
def knock():
<     return 1
>     return 2
=== test_door.py
from door import knock, lock
def test_it():
    lock(1)
    knock()

* name of the error | operation yarn.py::knit | the name is unbound after the handler
=== yarn.py
def knit(rows):
    error = None
    try:
        rows["wool"]
    except KeyError as <<slip |error>>:
        pass
<     return error, 1
>     return error, 2
=== test_yarn.py
from yarn import knit
def test_it():
    try:
        knit({})
    except NameError:
        pass
"""

BRANCHES = """
* right side of and | operation sluice.py::flows | a false left side ends the expression
=== sluice.py
def flows(level):
<     return level > 3 and level < 8
>     return level > 3 and level < 9
=== test_sluice.py
from sluice import flows
def test_it():
    flows(<<5|2>>)

* right side of or | operation fence.py::holds | a true left side ends the expression
=== fence.py
def holds(posts):
<     return posts > 3 or posts == 1
>     return posts > 3 or posts == 2
=== test_fence.py
from fence import holds
def test_it():
    holds(<<2|5>>)

* conditional expression | operation candle.py::glow | only the chosen side is evaluated
=== candle.py
def glow(lit):
<     return "bright" if lit else "dark"
>     return "warm" if lit else "dark"
=== test_candle.py
from candle import glow
def test_it():
    assert glow(<<True |False>>)

* chained comparison | operation tide.py::normal | the second comparison needs a true first one
=== tide.py
def normal(depth):
<     return 0 < depth < 8
>     return 0 < depth < 9
=== test_tide.py
from tide import normal
def test_it():
    normal(<<5|0>>)

* early return | operation oven.py::bake | a guard before the change ends the call
=== oven.py
def bake(loaves):
    if not loaves:
        return []
<     return loaves[:4]
>     return loaves[:5]
=== test_oven.py
from oven import bake
def test_it():
    bake(<<["rye"]|       >>)

* undecided branch | operation helm.py::steer | nobody knows the number, so both sides must arrive
=== helm.py
import os
def steer(angle):
<     return angle + 1
>     return angle + 2
def hold(angle):
    return angle
def drive(angle):
    if os.getpid() % 2:
        return steer(angle)
    return <<steer|hold >>(angle)
=== test_helm.py
from helm import drive
def test_it():
    assert drive(1)

* one undecided value | operation sail.py::reef | the value has one truth along a run
=== sail.py
import os
def reef():
<     return 1
>     return 2
def watch():
    windy = os.getpid() > 5
    if windy:
        return reef()
    if <<not windy|windy    >>:
        return reef()
    return 0
=== test_sail.py
from sail import watch
def test_it():
    watch()

* loop of unknown length | operation trawl.py::haul | the line after the loop runs in any case
=== trawl.py
import os
def haul():
<     return 1
>     return 2
def fish():
    for name in os.listdir("."):
        <<pass    |return 0>>
    return haul()
=== test_trawl.py
from trawl import fish
def test_it():
    fish()

* undecided error | operation pier.py::seat | a run that raises before the change is set aside
=== pier.py
import os
def seat(ticket):
<     return ticket + 1
>     return ticket + 2
def board(ticket):
    if os.getpid() > 5:
        <<raise KeyError(ticket)|return abs(ticket)    >>
    return seat(ticket)
=== test_pier.py
from pier import board
def test_it():
    assert board(1)

* failed assertion | operation snail.py::crawl | a false assertion ends the test
=== snail.py
def crawl(steps):
<     return steps + 1
>     return steps + 2
=== test_snail.py
from snail import crawl
def test_it():
    assert len("abc") == <<3|4>>
    crawl(1)

* floor division | operation step.py::step | the result is rounded down and not to zero
=== step.py
def step(height):
    if height // 2 == <<-4|-3>>:
<         return "down"
>         return "low"
    return "up"
=== test_step.py
from step import step
def test_it():
    assert step(-7)

* true equals one | operation pair.py::pick | equal keys share one entry and the last value stays
=== pair.py
def pick(key):
    names = {1: "one", True: "yes"}
    if names[1] == "<<yes|one>>":
<         return key + 1
>         return key + 2
    return key
=== test_pair.py
from pair import pick
def test_it():
    assert pick(1)

* class test of a bool | operation coin.py::toss | a bool is an int
=== coin.py
def toss(side):
    if isinstance(side, <<int|str>>):
<         return "number"
>         return "digit"
    return "word"
=== test_coin.py
from coin import toss
def test_it():
    assert toss(True)

* order of texts | operation roster.py::first | texts are compared letter by letter
=== roster.py
def first(one, two):
    if one < two:
<         return one
>         return two
    return None
=== test_roster.py
from roster import first
def test_it():
    first(<<"10", "9"|10, 9    >>)

* split at spaces | operation words.py::count | without an argument split drops empty parts
=== words.py
def count(text):
    if len(text.split(<<   |" ">>)) == 2:
<         return "two"
>         return "pair"
    return "more"
=== test_words.py
from words import count
def test_it():
    assert count("a  b")
"""

OUTSIDE = """
* handed to an outside call | operation brush.py::stroke | nobody knows if outside code calls it
=== brush.py
import quillonpaint
def stroke():
<     return 1
>     return 2
def call(func):
    return func()
def paint():
    return <<call             |quillonpaint.call>>(stroke)
=== test_brush.py
from brush import paint
def test_it():
    paint()

* outside manager | operation studio.py::clean | outside code may swallow an error, a file does not
=== studio.py
import quillonpaint
def clean():
<     return 1
>     return 2
def work():
    with <<quillonpaint.light|open              >>("lamp"):
        raise ValueError("dark")
    return clean()
=== test_studio.py
from studio import work
def test_it():
    work()

* undecided assertion | operation scout.py::look | it is taken to hold, a false one is not
=== scout.py
def look():
<     return 1
>     return 2
=== test_scout.py
import os
from scout import look
def test_it():
    assert <<os.getpid()|0          >>
    look()

* loaded modules | operation index.py::find | reading the table of modules supports no claim
=== index.py
import sys
def find(word):
    table = sys.<<version|modules>>
<     return word + "a"
>     return word + "b"
=== test_index.py
from index import find
def test_it():
    find("x")

* type checking branch | operation rope.py::tie | the constant is false while a program runs
=== rope.py
from typing import TYPE_CHECKING
def tie():
    if <<not TYPE_CHECKING|TYPE_CHECKING    >>:
<         return 1
>         return 2
    return 0
=== test_rope.py
from rope import tie
def test_it():
    tie()

* main guard | operation siren.py::ring | an imported file has its own name
=== siren.py
LOUD = __name__ <<!=|==>> "__main__"
def ring():
    if LOUD:
<         return 1
>         return 2
    return 0
=== test_siren.py
from siren import ring
def test_it():
    ring()

* release of the language | operation era.py::greet | the minor release is not known
=== era.py
import sys
def greet():
    if sys.version_info >= (3, <<0 |13>>):
<         return "new"
>         return "fresh"
    return "old"
=== test_era.py
from era import greet
def test_it():
    assert greet()

* name that other programs set | operation berg.py::melt | no release has it, both outcomes count
=== berg.py
import sys
def melt():
    if getattr(sys, "frozen", False):
        <<packed = True|return "old" >>
<     return "new"
>     return "fresh"
=== test_berg.py
from berg import melt
def test_it():
    assert melt()

* object in outside hands | operation canvas.py::hang | outside code may change what it receives
=== canvas.py
import quillonpaint
class Hook:
    free = True
def hang(hook, spare):
    quillonpaint.measure([<<spare|hook >>])
    if hook.free:
<         return 1
>         return 2
    return 0
=== test_canvas.py
from canvas import Hook, hang
def test_it():
    hang(Hook(), Hook())

* object kept outside | operation panel.py::hang | only what was written after the call is known
=== panel.py
import quillonpaint
WALL = {"free": False}
def hang():
    <<quillonpaint.keep(WALL)|WALL["free"] = True    >>
    <<WALL["free"] = True    |quillonpaint.keep(WALL)>>
    quillonpaint.measure()
    if WALL["free"]:
<         return 1
>         return 2
    return 0
=== test_panel.py
from panel import hang
def test_it():
    hang()

* number in outside hands | operation nail.py::hit | a number cannot change
=== nail.py
import quillonpaint
def hit(size):
    quillonpaint.measure(size)
    if size > <<1|2>>:
<         return 1
>         return 2
    return 0
=== test_nail.py
from nail import hit
def test_it():
    hit(2)

* undecided under raises | operation jetty.py::moor | the outside call may be the one that fails
=== jetty.py
def moor(rope):
<     raise ValueError(rope)
>     raise ValueError(rope + 1)
=== test_jetty.py
import pytest
import quillonpaint
from jetty import moor
def test_it():
    with pytest.raises(ValueError):
        <<len("a")           |quillonpaint.pull()>>
        moor(1)

* after an undecided raises | operation quay.py::moor | a run without an error is set aside
=== quay.py
def moor(rope):
<     return rope + 1
>     return rope + 2
=== test_quay.py
import pytest
import quillonpaint
from quay import moor
def test_it():
    with pytest.raises(ValueError):
        quillonpaint.pull()
    <<moor(1)|pass   >>

* clock under raises | operation sundial.py::read | a clock never fails, a configuration can
=== sundial.py
import logging.config
import time
def read(shade):
    <<time.monotonic()             |logging.config.dictConfig({})>>
<     raise <<TypeError |ValueError>>(shade)
>     raise <<TypeError |ValueError>>(shade + 1)
=== test_sundial.py
import pytest
from sundial import read
def test_it():
    with pytest.raises(<<TypeError |ValueError>>):
        read(1)

* warning under raises | operation gutter.py::flow | it can be the error only where one is expected
=== gutter.py
import warnings
def flow(rain):
    warnings.warn("rust")
<     raise <<ValueError |UserWarning>>(rain)
>     raise <<ValueError |UserWarning>>(rain + 1)
=== test_gutter.py
import pytest
from gutter import flow
def test_it():
    with pytest.raises(<<ValueError |UserWarning>>):
        flow(1)

* own warning under raises | operation spout.py::flow | a warning class of the project counts too
=== spout.py
import warnings
class Rust(<<ValueError |UserWarning>>):
    pass
def flow(rain):
    warnings.warn("rust")
<     raise Rust(rain)
>     raise Rust(rain + 1)
=== test_spout.py
import pytest
from spout import Rust, flow
def test_it():
    with pytest.raises(Rust):
        flow(1)

* attribute under raises | operation moss.py::grow | an object may refuse a new attribute
=== moss.py
def grow(board):
    <<str(board)    |board.size = 1>>
<     raise AttributeError(1)
>     raise AttributeError(2)
=== test_moss.py
import pytest
import quillonpaint
from moss import grow
def test_it():
    board = quillonpaint.Board()
    with pytest.raises(AttributeError):
        grow(board)

* format under raises | operation ivy.py::grow | most objects refuse a width, all have a text
=== ivy.py
def grow(board):
    <<str(board)   |f"{board:>9}">>
<     raise TypeError(1)
>     raise TypeError(2)
=== test_ivy.py
import pytest
import quillonpaint
from ivy import grow
def test_it():
    board = quillonpaint.Board()
    with pytest.raises(TypeError):
        grow(board)

* class test under raises | operation sedge.py::grow | an object that is no class is a TypeError
=== sedge.py
def grow(board):
    isinstance(1, <<int  |board>>)
<     raise TypeError(1)
>     raise TypeError(2)
=== test_sedge.py
import pytest
import quillonpaint
from sedge import grow
def test_it():
    board = quillonpaint.Board()
    with pytest.raises(TypeError):
        grow(board)

* length under raises | operation fern.py::grow | every object has a text, not every one a length
=== fern.py
import quillonpaint
def grow(leaf):
    <<str|len>>(quillonpaint.brush)
<     raise TypeError(leaf)
>     raise TypeError(leaf + 1)
=== test_fern.py
import pytest
from fern import grow
def test_it():
    with pytest.raises(TypeError):
        grow(1)

* iterator under raises | operation briar.py::grow | not every object can be iterated
=== briar.py
import quillonpaint
def grow(leaf):
    <<str |iter>>(quillonpaint.brush)
<     raise TypeError(leaf)
>     raise TypeError(leaf + 1)
=== test_briar.py
import pytest
from briar import grow
def test_it():
    with pytest.raises(TypeError):
        grow(1)

* wrong operand under raises | operation vane.py::turn | a semaphore below zero is a ValueError
=== vane.py
import threading
def turn(wind):
    threading.Semaphore(<<1 |-1>>)
<     raise ValueError(wind)
>     raise ValueError(wind + 1)
=== test_vane.py
import pytest
from vane import turn
def test_it():
    with pytest.raises(ValueError):
        turn(1)

* import under raises | operation burr.py::stick | a missing package may be the expected error
=== burr.py
def stick(coat):
    import quillonpaint
<     raise <<ValueError |ImportError>>(coat)
>     raise <<ValueError |ImportError>>(coat + 1)
=== test_burr.py
import pytest
from burr import stick
def test_it():
    with pytest.raises(<<ValueError |ImportError>>):
        stick(1)

* missing package under raises | operation thorn.py::stick | its error is a ModuleNotFoundError
=== thorn.py
def stick(coat):
    import quillonpaint
<     raise <<ValueError         |ModuleNotFoundError>>(coat)
>     raise <<ValueError         |ModuleNotFoundError>>(coat + 1)
=== test_thorn.py
import pytest
from thorn import stick
def test_it():
    with pytest.raises(<<ValueError         |ModuleNotFoundError>>):
        stick(1)

* import in front of a block | operation dock.py::moor | only an import inside the block can end it
=== dock.py
def moor(boat):
<     raise ImportError(boat)
>     raise ImportError(boat + 1)
=== test_dock.py
import pytest
from dock import moor
def test_it():
    <<import quillonpaint|pass               >>
    with pytest.raises(ImportError):
        <<pass               |import quillonpaint>>
        moor(1)

* part of a package under raises | operation hook.py::hold | a loaded package can miss a part
=== hook.py
import quillonpaint
def hold(rope):
    <<str(quillonpaint)        |import quillonpaint.brush>>
<     raise ImportError(rope)
>     raise ImportError(rope + 1)
=== test_hook.py
import pytest
from hook import hold
def test_it():
    with pytest.raises(ImportError):
        hold(1)

* name of a package under raises | operation peg.py::hold | a loaded package can miss a name
=== peg.py
import quillonpaint
def hold(rope):
    <<str(quillonpaint)             |from quillonpaint import brush>>
<     raise ImportError(rope)
>     raise ImportError(rope + 1)
=== test_peg.py
import pytest
from peg import hold
def test_it():
    with pytest.raises(ImportError):
        hold(1)

* subclass test under raises | operation twig.py::grow | an object that is no class is a TypeError
=== twig.py
def grow(board):
    <<isinstance(board, int)|issubclass(board, int)>>
<     raise TypeError(1)
>     raise TypeError(2)
=== test_twig.py
import pytest
import quillonpaint
from twig import grow
def test_it():
    board = quillonpaint.Board()
    with pytest.raises(TypeError):
        grow(board)

* filter in front | operation veil.py::hang | a documented call with known operands needs no trust
=== veil.py
import warnings
def hang(cloth):
    warnings.simplefilter(<<"ignore"|"ignor" >>)
<     return cloth
>     return cloth + 1
=== test_veil.py
from veil import hang
def test_it():
    hang(1)

* outside decorator on a class | operation wisp.py::Wisp.burn | it returns the class that it got
=== wisp.py
import quillonpaint
@quillonpaint.mark
class Wisp:
    def burn(self):
<         return 1
>         return 2
=== test_wisp.py
from wisp import Wisp
def test_it():
    assert Wisp().<<burn()|burn  >>

* text type of six | operation nib.py::write | with Python 3 the text type is str
=== nib.py
import six
def write(word):
    if isinstance(word, six.<<text_type    |integer_types>>):
<         return 1
>         return 2
    return 0
=== test_nib.py
from nib import write
def test_it():
    write("a")
"""

LOOPS = """
* literal table in a test | operation clip.py::clip | one line of the table is large enough
=== clip.py
def clip(size):
    if size > 4:
<         return 4
>         return 3
    return size
=== test_clip.py
from clip import clip
def test_it():
    for size, most in ((1, 1), (<<6|2>>, 4), (3, 3)):
        assert clip(size) <= most

* loop with a break | operation hunt.py::search | else runs only when nothing broke the loop
=== hunt.py
def search(burrows, wanted):
    for burrow in burrows:
        if burrow == wanted:
            break
    else:
<         return "gone"
>         return "lost"
    return "found"
=== test_hunt.py
from hunt import search
def test_it():
    assert search((1, 2, 3), <<4|2>>)

* zip ends with the shorter one | operation braid.py::cross | the third strand has a partner or not
=== braid.py
def cross(left, right):
    if left == "c":
<         return left + right
>         return right + left
    return left
def braid(lefts, rights):
    return [cross(left, right) for left, right in zip(lefts, rights)]
=== test_braid.py
from braid import braid
def test_it():
    assert braid("abc", <<"xyz"|"xy" >>)

* while loop | operation mole.py::dig | the condition is asked again before each turn
=== mole.py
def dig(depth, goal):
    while depth < goal:
        depth += 2
        if depth > 4:
<             return "rock"
>             return "clay"
    return "soil"
=== test_mole.py
from mole import dig
def test_it():
    assert dig(0, <<5|4>>)

* items of a dict | operation garden.py::sow | the loop visits every entry
=== garden.py
def sow(bed):
<     return bed + 1
>     return bed + 2
def plant(plan):
    return [sow(bed) for name, bed in plan.items() if name.startswith("b")]
=== test_garden.py
from garden import plant
def test_it():
    plant({"leek": 1, "<<bean|peas>>": 2})

* filter of a comprehension | operation comb.py::straighten | the filter lets one member pass
=== comb.py
def straighten(hair):
<     return hair * 2
>     return hair * 3
def comb(strands, least):
    return [straighten(hair) for hair in strands if hair > least]
=== test_comb.py
from comb import comb
def test_it():
    comb((1, 2), <<1|2>>)

* any stops early | operation patrol.py::alarm | any reads no member after the first true one
=== patrol.py
def alarm(post):
    if post == 3:
<         return 1
>         return 2
    return post == 2
def patrol(posts):
    return any(alarm(post) for post in posts)
=== test_patrol.py
from patrol import patrol
def test_it():
    assert patrol((<<1|2>>, 3))

* exchanged names | operation shoe.py::lace | the pair is complete before the first name is bound
=== shoe.py
def lace(left, right):
    left, right = right, left
    if left > <<1|2>>:
<         return "tight"
>         return "firm"
    return "loose"
=== test_shoe.py
from shoe import lace
def test_it():
    assert lace(1, 2)

* list that shrinks | operation weed.py::pull | after a removal the loop passes over the next member
=== weed.py
def pull(weeds):
    for weed in weeds:
        if weed == <<3|2>>:
<             return "last"
>             return "end"
        weeds.remove(weed)
    return "gone"
=== test_weed.py
from weed import pull
def test_it():
    assert pull([1, 2, 3])

* cached function | operation cave.py::answer | the body runs once for equal arguments
=== cave.py
import functools
CALLS = []
@functools.lru_cache
def shout(word):
    CALLS.append(word)
    return word
def answer():
    if len(CALLS) > 1:
<         return 1
>         return 2
    return 0
=== test_cave.py
from cave import answer, shout
def test_it():
    shout("a")
    shout("<<b|a>>")
    answer()

* growing dict | operation census.py::recount | a dict that grows during its loop raises
=== census.py
def recount():
<     return 1
>     return 2
def count(people):
    try:
        for name in people:
            people[<<name + "x"|name      >>] = 1
    except RuntimeError:
        recount()
=== test_census.py
from census import count
def test_it():
    count({"ann": 1})

* line after a growing dict | operation parish.py::count | the loop raises after the first turn
=== parish.py
def count(people):
    for name in people:
        people[<<name      |name + "x">>] = 1
<     return 1
>     return 2
=== test_parish.py
from parish import count
def test_it():
    count({"ann": 1})

* line after a growing set | operation flock.py::count | the loop raises after the first turn
=== flock.py
def count(birds):
    for bird in birds:
        birds.add(<<bird    |bird + 1>>)
<     return 1
>     return 2
=== test_flock.py
from flock import count
def test_it():
    count({7})
"""

GENERATORS = """
* lazy generator | operation bead.py::beads | the body starts with the first next
=== bead.py
def beads(count):
<     yield count
>     yield count + 1
=== test_bead.py
from bead import beads
def test_it():
    <<next|iter>>(beads(1))

* after the first yield | operation rosary.py::beads | next stops at the first yield
=== rosary.py
def beads():
    yield 1
<     yield 2
>     yield 3
=== test_rosary.py
from rosary import beads
def test_it():
    assert <<list|next>>(beads())

* generator expression | operation dew.py::drop | iter reads no member
=== dew.py
def drop(leaf):
<     return leaf + 1
>     return leaf + 2
def morning(leaves):
    return (drop(leaf) for leaf in leaves)
=== test_dew.py
from dew import morning
def test_it():
    <<list|iter>>(morning((1, 2)))

* delegated generator | operation canal.py::lock | yield from starts the inner one second
=== canal.py
def lock():
<     yield "up"
>     yield "down"
def canal():
    yield "in"
    yield from lock()
=== test_canal.py
from canal import canal
def test_it():
    boat = canal()
    next(boat)
    <<next|iter>>(boat)

* class based manager | operation vault.py::Vault.__exit__ | only a with statement runs __exit__
=== vault.py
class Vault:
    def __enter__(self):
        return self
    def __exit__(self, *error):
<         self.shut = 1
>         self.shut = 2
=== test_vault.py
from vault import Vault
def test_it():
    <<with|if  >> Vault():
        pass

* manager swallows the error | operation cork.py::pour | a false answer of __exit__ passes it on
=== cork.py
class Hush:
    def __enter__(self):
        return self
    def __exit__(self, *error):
        return <<True |False>>
def pour():
<     return 1
>     return 2
=== test_cork.py
from cork import Hush, pour
def test_it():
    with Hush():
        raise KeyError("lost")
    pour()

* generator as manager | operation valve.py::valve | an error in the block appears at the yield
=== valve.py
import contextlib
def check(size):
    if size < 0:
        raise ValueError(size)
def shut(turns):
    return turns
@contextlib.contextmanager
def valve():
    yield "open"
<     shut(1)
>     shut(2)
=== test_valve.py
from valve import check, valve
def test_it():
    try:
        with valve():
            check(<<+1|-1>>)
    except ValueError:
        pass

* closed generator | operation tube.py::squeeze | close raises at the yield of a started one
=== tube.py
def squeeze():
    try:
        yield 1
    finally:
<         print(1)
>         print(2)
=== test_tube.py
from tube import squeeze
def test_it():
    paste = squeeze()
    <<next|iter>>(paste)
    paste.close()

* value for a new generator | operation choir.py::sing | only None may start a generator
=== choir.py
def voices():
    yield 1
def sing(first):
    voices().send(first)
<     return 1
>     return 2
=== test_choir.py
from choir import sing
def test_it():
    sing(<<None|1   >>)

* dropped generator | operation reel.py::wind | the language does not say when a dropped one ends
=== reel.py
def wind():
<     return 1
>     return 2
def reel():
    try:
        yield 1
        yield 2
    finally:
        wind()
def show():
    for turn in reel():
        <<pass |break>>
=== test_reel.py
from reel import show
def test_it():
    show()
"""

RECORDS = """
* after the generated init | operation cask.py::Cask.__post_init__ | the init calls it at its end
=== cask.py
from dataclasses import dataclass
@dataclass
class Cask:
    litres: int
    def __post_init__(self):
        if self.litres > 4:
<             self.size = "big"
>             self.size = "huge"
=== test_cask.py
from cask import Cask
def test_it():
    assert Cask(<<5|3>>)

* default factory | operation satchel.py::pack | the factory runs only for a missing argument
=== satchel.py
from dataclasses import dataclass, field
def pack():
<     return [1]
>     return [2]
@dataclass
class Satchel:
    things: list = field(default_factory=pack)
=== test_satchel.py
from satchel import Satchel
def test_it():
    assert Satchel(<<   |[7]>>).things

* changed field default | binding tray.py::Tray | the argument that is left out comes from the class
=== tray.py
from dataclasses import dataclass
@dataclass
class Tray:
    wood: str
<     cups: int = 3
>     cups: int = 4
=== test_tray.py
from tray import Tray
def test_it():
    assert Tray("oak"<<   |, 5>>).cups

* changed enum value | binding shade.py::Shade | the test reads the changed member, not its sibling
=== shade.py
from enum import Enum
class Shade(Enum):
<     RED = 1
>     RED = 3
    TAN = 2
=== test_shade.py
from shade import Shade
def test_it():
    assert Shade.<<RED|TAN>>.value

* method of a member | operation suit.py::Suit.beats | the identity of the member decides
=== suit.py
from enum import Enum
class Suit(Enum):
    CLUB = 1
    LEAF = 2
    def beats(self):
        if self is Suit.CLUB:
<             return 1
>             return 3
        return 2
=== test_suit.py
from suit import Suit
def test_it():
    assert Suit.<<CLUB|LEAF>>.beats()

* rebound member | operation crayon.py::complain | an enum refuses a new value for a member
=== crayon.py
from enum import Enum
class Crayon(Enum):
    RED = 1
def complain():
<     return 1
>     return 2
def melt():
    try:
        Crayon.<<RED|TAN>> = 2
    except AttributeError:
        complain()
=== test_crayon.py
from crayon import melt
def test_it():
    melt()

* frozen data class | operation ice.py::melt | a frozen instance refuses a new value
=== ice.py
from dataclasses import dataclass
@dataclass(frozen=<<False|True >>)
class Block:
    size: int
def melt(block):
    block.size = 0
<     return 1
>     return 2
=== test_ice.py
from ice import Block, melt
def test_it():
    try:
        melt(Block(3))
    except AttributeError:
        pass

* compared data | operation ticket.py::check | the generated equality compares the fields
=== ticket.py
from dataclasses import dataclass
@dataclass(eq=<<True |False>>)
class Ticket:
    seat: int
def check(one, two):
    if one == two:
<         return "same"
>         return "equal"
    return "other"
=== test_ticket.py
from ticket import Ticket, check
def test_it():
    assert check(Ticket(3), Ticket(3))

* alias of a member | operation hue.py::mix | two names with one value are one member
=== hue.py
from enum import Enum
class Hue(Enum):
    RED = 1
    ROSE = <<1|2>>
def mix(hue):
    if hue is Hue.RED:
<         return 1
>         return 2
    return 0
=== test_hue.py
from hue import Hue, mix
def test_it():
    mix(Hue.ROSE)

* private field | operation trunk.py::check | the init sets the field under its full name
=== trunk.py
from dataclasses import dataclass
@dataclass
class Trunk:
    __size: int = 1
    def size(self):
        return self.__size
def check(trunk):
    if trunk.size() == <<4|1>>:
<         return "big"
>         return "huge"
    return "small"
=== test_trunk.py
from trunk import Trunk, check
def test_it():
    assert check(Trunk(4))

* line after a rebound member | operation paint.py::melt | an enum refuses a new value for a member
=== paint.py
from enum import Enum
class Paint(Enum):
    RED = 1
def melt():
    Paint.<<TAN|RED>> = 2
<     return 1
>     return 2
=== test_paint.py
from paint import melt
def test_it():
    melt()
"""

ROWS = """
* one row of three | operation lathe.py::turn | only the second row is large enough
=== lathe.py
def turn(size):
    if size > 4:
<         return "rough"
>         return "smooth"
    return "small"
=== test_lathe.py
import pytest
from lathe import turn
@pytest.mark.parametrize("size", [1, <<5|3>>, 2])
def test_it(size):
    assert turn(size)

* skipped row | operation moth.py::fly | the runner does not call a skipped row
=== moth.py
def fly(height):
    if height > 4:
<         return "high"
>         return "up"
    return "low"
=== test_moth.py
import pytest
from moth import fly
@pytest.mark.parametrize("height", [1, pytest.param(5, marks=pytest.mark.<<wide|skip>>)])
def test_it(height):
    assert fly(height)

* skipped test | operation owl.py::hoot | a true skip condition keeps the test from running
=== owl.py
def hoot():
<     return 1
>     return 2
=== test_owl.py
import pytest
from owl import hoot
@pytest.mark.skipif(<<False|True >>, reason="day")
def test_it():
    assert hoot()

* indirect row | operation forge.py::heat | the value goes through the fixture of that name
=== forge.py
def heat(iron):
    if iron > 9:
<         return "white"
>         return "yellow"
    return "red"
=== test_forge.py
import pytest
from forge import heat
@pytest.fixture
def iron(request):
    return request.param * 2
@pytest.mark.parametrize("iron", [<<5|4>>], indirect=True)
def test_it(iron):
    assert heat(iron)

* table of a class | operation flute.py::play | the mark of the class holds for its tests
=== flute.py
def play(holes):
    if holes > 6:
<         return "high"
>         return "sharp"
    return "low"
=== test_flute.py
import pytest
from flute import play
@pytest.mark.parametrize("holes", [2, <<7|6>>])
class TestFlute:
    def test_it(self, holes):
        assert play(holes)

* product of two tables | operation dice.py::roll | the table next to the function is the outer loop
=== dice.py
def roll(left, right):
    if left + right > 6:
<         return "win"
>         return "won"
    return "again"
=== test_dice.py
import pytest
from dice import roll
@pytest.mark.parametrize("left", [2, 1])
@pytest.mark.parametrize("right", [3, <<5|4>>])
def test_it(left, right):
    assert roll(left, right)

* empty table | operation ink.py::blot | a table without members gives one skipped row
=== ink.py
def blot(drops):
<     return drops + 1
>     return drops + 2
=== test_ink.py
import pytest
from ink import blot
@pytest.mark.parametrize("drops", [<<1| >>])
def test_it(drops):
    assert blot(drops)

* skip inside the test | operation lark.py::sing | skip ends the test at once
=== lark.py
def sing():
<     return 1
>     return 2
=== test_lark.py
import pytest
from lark import sing
def test_it():
    pytest.<<param|skip >>("later")
    sing()

* expected failure | operation reed.py::blow | with xfail an error is a normal end
=== reed.py
import os
def blow():
<     return 1
>     return 2
def play():
    if os.getpid() > 5:
        raise RuntimeError("wet")
    return blow()
=== test_reed.py
import pytest
from reed import play
@pytest.mark.<<slowly|xfail >>
def test_it():
    play()

* earlier sibling | operation lamp.py::shine | the test runs by itself, unlike a call at import time
=== lamp.py
STATE = {"lit": True}
def shine():
    if STATE["lit"]:
<         return 1
>         return 2
    return 0
=== test_lamp.py
import lamp
def test_first():
    lamp.STATE["lit"] = False
first = test_first<<  |()>>
def test_it():
    lamp.shine()

* earlier row | operation spark.py::strike | each row runs by itself, so no other one took the match
=== spark.py
BOX = ["match"]
def strike(turn):
    if turn > 1 and BOX:
<         return "fire"
>         return "smoke"
    BOX.remove("match")
    return "dark"
=== test_spark.py
import pytest
from spark import strike
@pytest.mark.parametrize("turn", [1, <<2|0>>])
def test_it(turn):
    assert strike(turn)

* test defined twice | operation gull.py::cry | the second definition of the test replaces the first
=== gull.py
def cry():
<     return 1
>     return 2
def nap():
    return 0
=== test_gull.py
from gull import cry, nap
def test_it():
    <<nap|cry>>()
def test_it():
    <<cry|nap>>()

* class with a constructor | operation boot.py::lace | a class with __init__ is not collected
=== boot.py
def lace():
<     return 1
>     return 2
=== test_boot.py
from boot import lace
class TestBoot:
    def <<__copy__|__init__>>(self):
        self.size = 1
    def test_it(self):
        assert lace()

* expected failure without a run | operation fig.py::ripen | run=False keeps the test from running
=== fig.py
def ripen():
<     return 1
>     return 2
=== test_fig.py
import pytest
from fig import ripen
@pytest.mark.xfail(run=<<True |False>>)
def test_it():
    ripen()

* names of a table as a list | operation sack.py::fill | a list of names takes each value apart
=== sack.py
def fill(size):
    if size == 3:
<         return "full"
>         return "heavy"
    return "light"
=== test_sack.py
import pytest
from sack import fill
@pytest.mark.parametrize(<<["size"]|"size"  >>, [(3,)])
def test_it(size):
    assert fill(size)
"""

FIXTURES = """
* end of a yield fixture | operation tank.py::drain | the runner goes on after the yield at the end
=== tank.py
def drain(level):
<     return level - 1
>     return level - 2
=== test_tank.py
import pytest
from tank import drain
@pytest.fixture
def tank():
    yield 5
    drain(5)
def test_it(<<tank|    >>):
    assert True

* class scope | operation plough.py::Plough.pull | the fixture stores the tool on the test class
=== plough.py
class Plough:
    def __init__(self, blades):
        self.blades = blades
    def pull(self):
        if self.blades > 1:
<             return "deep"
>             return "wide"
        return "thin"
=== test_plough.py
import pytest
from plough import Plough
@pytest.fixture(scope="class")
def ready(request):
    request.cls.tool = Plough(<<2|1>>)
@pytest.mark.usefixtures("ready")
class TestPlough:
    def test_it(self):
        assert self.tool.pull()

* nearest conftest | operation yard.py::bark | the inner fixture asks the outer one of its name
=== yard.py
def bark(times):
    if times > 2:
<         return "loud"
>         return "angry"
    return "quiet"
=== conftest.py
import pytest
@pytest.fixture
def times():
    return 2
=== tests/conftest.py
import pytest
@pytest.fixture
def times(times):
    return times <<+|->> 1
=== tests/test_yard.py
from yard import bark
def test_it(times):
    assert bark(times)

* autouse fixture | operation lantern.py::shine | the fixture runs although no test asks for it
=== lantern.py
STATE = {"lit": False}
def shine():
    if STATE["lit"]:
<         return "white"
>         return "yellow"
    return "dark"
=== test_lantern.py
import pytest
import lantern
@pytest.fixture(autouse=<<True |False>>)
def light(monkeypatch):
    monkeypatch.setitem(lantern.STATE, "lit", True)
def test_it():
    assert lantern.shine()

* fixture that returns a function | operation oar.py::row | the test calls what the fixture made
=== oar.py
def row(strokes):
    if strokes > 3:
<         return "fast"
>         return "swift"
    return "slow"
=== test_oar.py
import pytest
from oar import row
@pytest.fixture
def crew():
    def pull(strokes):
        return row(strokes + 1)
    return pull
def test_it(crew):
    assert crew(<<3|2>>)

* fixture with parameters | operation seed.py::sprout | each parameter is a row of its own
=== seed.py
def sprout(days):
    if days > 6:
<         return "leaf"
>         return "stem"
    return "root"
=== test_seed.py
import pytest
from seed import sprout
@pytest.fixture(params=[1, 3, <<7|5>>])
def days(request):
    return request.param
def test_it(days):
    assert sprout(days)

* finalizer | operation latch.py::shut | the runner calls the finalizers after the test
=== latch.py
def shut():
<     return 1
>     return 2
def look():
    return 0
=== test_latch.py
import pytest
from latch import look, shut
@pytest.fixture
def latch(request):
    request.addfinalizer(<<shut|look>>)
def test_it(latch):
    assert True

* setup of a class | operation hoe.py::dig | the runner calls setup_method before each test
=== hoe.py
def dig(rows):
    if rows > 1:
<         return "field"
>         return "acre"
    return "bed"
=== test_hoe.py
from hoe import dig
class TestHoe:
    rows = 1
    def <<setup_method|setup_manual>>(self):
        self.rows = 3
    def test_it(self):
        assert dig(self.rows)

* order of fixtures | operation hearth.py::warm | an autouse fixture runs before a requested one
=== hearth.py
HEAT = []
def warm():
    if HEAT == [<<1, 2|2, 1>>]:
<         return "hot"
>         return "boiling"
    return "cold"
=== test_hearth.py
import pytest
import hearth
@pytest.fixture
def match():
    hearth.HEAT.append(2)
@pytest.fixture(autouse=True)
def wood():
    hearth.HEAT.clear()
    hearth.HEAT.append(1)
def test_it(match):
    assert hearth.warm()

* table instead of a fixture | operation bucket.py::dip | a table of its name replaces it
=== bucket.py
def dip():
<     return 1
>     return 2
=== test_bucket.py
import pytest
from bucket import dip
@pytest.fixture
def water():
    return dip()
@pytest.mark.parametrize("<<depth|water>>", [1])
def test_it(<<depth, water|water       >>):
    assert water

* order of teardown | operation drawer.py::shut | the last fixture is taken down first
=== drawer.py
def shut():
<     return 1
>     return 2
=== test_drawer.py
import pytest
import drawer
@pytest.fixture
def desk():
    yield 1
    drawer.shut()
def test_it(<<desk, monkeypatch|monkeypatch, desk>>):
    monkeypatch.setattr(drawer, "shut", lambda: 0)
"""

UNITTEST = """
* set up of a case | operation well.py::Well.draw | the test uses the object that setUp made
=== well.py
class Well:
    def __init__(self, depth):
        self.depth = depth
    def draw(self, rope):
        if rope > self.depth:
<             return "water"
>             return "clear water"
        return "air"
=== test_well.py
import unittest
from well import Well
class TestWell(unittest.TestCase):
    def setUp(self):
        self.well = Well(<<3|5>>)
    def test_it(self):
        self.assertTrue(self.well.draw(4))

* tear down of a case | operation campfire.py::douse | the runner knows the method by its name
=== campfire.py
def douse():
<     return 1
>     return 2
=== test_campfire.py
import unittest
from campfire import douse
class TestFire(unittest.TestCase):
    def <<tearDown|tearOnce>>(self):
        douse()
    def test_it(self):
        self.assertTrue(True)

* cleanup | operation kite.py::wind_up | the runner calls a registered cleanup, a check does not
=== kite.py
def wind_up():
<     return 1
>     return 2
=== test_kite.py
import unittest
from kite import wind_up
class TestKite(unittest.TestCase):
    def test_it(self):
        self.<<addCleanup|assertTrue>>(wind_up)

* inherited test | operation spring.py::press | the subclass runs it again with its own size
=== spring.py
def press(size):
    if size > 4:
<         return "stiff"
>         return "hard"
    return "soft"
=== test_spring.py
import unittest
from spring import press
class TestSpring(unittest.TestCase):
    size = 2
    def test_it(self):
        self.assertTrue(press(self.size))
class TestLarge(TestSpring):
    size = <<5|3>>

* expected error of a case | operation knot.py::pull | the block of assertRaises ends at the error
=== knot.py
class Tight(Exception):
    pass
def pull(force):
    if force > 3:
        raise Tight(force)
<     return force
>     return force + 1
def tug(first, second):
    pull(first)
    pull(second)
=== test_knot.py
import unittest
from knot import Tight, tug
class TestKnot(unittest.TestCase):
    def test_it(self):
        with self.assertRaises(Tight):
            tug(<<1|5>>, 5)
"""

REPLACED = """
* replaced neighbour | operation ferry.py::load | a replaced global is another function
=== ferry.py
def load():
<     return 1
>     return 2
def fare():
    return 3
def cross():
    return load() + fare()
=== test_ferry.py
import ferry
def test_it(monkeypatch):
    monkeypatch.setattr(ferry, "<<fare|load>>", lambda: 0)
    assert ferry.cross()

* patch with a name | operation wharf.py::load | patch replaces what the text names
=== wharf.py
def load():
<     return 1
>     return 2
def fare():
    return 3
def cross():
    fare()
    return load()
=== test_wharf.py
from unittest import mock
import wharf
@mock.patch("wharf.<<fare|load>>")
def test_it(double):
    double.return_value = 4
    assert wharf.cross()

* patch ends with its block | operation punt.py::load | the original comes back after the block
=== punt.py
def load():
<     return 1
>     return 2
def cross():
    return load()
=== test_punt.py
from unittest import mock
import punt
def test_it():
    with mock.patch.object(punt, "load"):
        <<pass        |punt.cross()>>
    <<punt.cross()|pass        >>

* side effect | operation echo.py::shout | a mock calls its side effect and only returns its value
=== echo.py
def shout():
<     return 1
>     return 2
=== test_echo.py
from unittest import mock
from echo import shout
def test_it():
    double = mock.Mock(<<side_effect |return_value>>=shout)
    assert double()

* replaced method | operation goat.py::Goat.climb | the replacement holds for every instance
=== goat.py
class Goat:
    def climb(self):
<         return 1
>         return 2
    def graze(self):
        return 3
=== test_goat.py
from goat import Goat
def test_it(monkeypatch):
    monkeypatch.setattr(Goat, "<<graze|climb>>", lambda self: 5)
    assert Goat().climb()

* order of patches | operation stall.py::sell | the patch next to the function comes first
=== stall.py
def price():
    return 1
def count():
    return 1
def sell():
    if price() > count():
<         return "good"
>         return "fair"
    return "bad"
=== test_stall.py
from unittest import mock
from stall import sell
@mock.patch("stall.price")
@mock.patch("stall.count")
def test_it(<<count, price|price, count>>):
    price.return_value, count.return_value = 3, 2
    assert sell()
"""

IMPORTS = """
* optional import | operation easel.py::draw | an arrival may take the missing library as installed
=== easel.py
try:
    import quillonpaint
except ImportError:
    quillonpaint = None
def draw(lines):
    if quillonpaint is <<None    |not None>>:
        return 0
<     return lines + 1
>     return lines + 2
=== test_easel.py
from easel import draw
def test_it():
    draw(1)

* relative import | operation mill/stone.py::turn | one dot names the package of the importing file
=== mill/__init__.py
=== mill/stone.py
def turn():
<     return 1
>     return 2
=== mill/water.py
def turn():
    return 3
=== mill/grind.py
from .<<stone|water>> import turn
def grind():
    return turn()
=== test_mill.py
from mill.grind import grind
def test_it():
    assert grind()

* two dots | operation port/tolls.py::ask | two dots name the parent package
=== port/__init__.py
=== port/tolls.py
def ask():
<     return 1
>     return 2
=== port/north/__init__.py
=== port/north/tolls.py
def ask():
    return 3
=== port/north/quay.py
from <<..|. >>tolls import ask
def land():
    return ask()
=== test_port.py
from port.north.quay import land
def test_it():
    assert land()

* name from the package file | operation hive/comb.py::fill | the package hands on what it imported
=== hive/__init__.py
from .comb import <<fill|wipe>> as work
=== hive/comb.py
def fill():
<     return 1
>     return 2
def wipe():
    return 3
=== test_hive.py
import hive
def test_it():
    assert hive.work()

* import inside a function | operation attic/box.py::unpack | the import runs with the call
=== attic/__init__.py
=== attic/box.py
def unpack():
<     return 1
>     return 2
=== attic/bag.py
def unpack():
    return 3
=== attic/stairs.py
def climb():
    from attic.<<box|bag>> import unpack
    return unpack()
=== test_attic.py
from attic.stairs import climb
def test_it():
    assert climb()

* star import | operation pantry.py::stock | the list of public names decides what the star brings
=== pantry.py
__all__ = ["<<stock|empty>>"]
def stock():
<     return 1
>     return 2
def empty():
    return 0
=== cook.py
def stock():
    return 3
from pantry import *
def serve():
    return stock()
=== test_cook.py
from cook import serve
def test_it():
    assert serve()

* import cycle | operation north.py::blow | the second file sees the first one half finished
=== north.py
import south
def blow():
<     return 1
>     return 2
=== south.py
import north
READY = hasattr(north, "blow")
def wind():
    if READY is <<False|True >>:
        return north.blow()
    return 0
=== test_north.py
import north
import south
def test_it():
    south.wind()

* two files for one name | operation den.py::hide | a package beside the file is a second owner
=== den.py
def hide():
<     return 1
>     return 2
=== <<lid|den>>/__init__.py
def hide():
    return 3
=== test_den.py
from den import hide
def test_it():
    assert hide()

* relative import without a package | operation cog.py::spin | it raises and the handler runs
=== cog.py
def spin():
<     return 1
>     return 2
def rest():
    return 0
=== gear.py
try:
    from .cog import spin as move
except ImportError:
    from cog import <<spin|rest>> as move
=== test_gear.py
from gear import move
def test_it():
    move()

* imported neighbour | binding rules.py::<module> | an import binds each of its names on its own
=== rules.py
< MOST = 3
> MOST = 4
LEAST = 1
=== court.py
from rules import MOST, LEAST
def allowed(balls):
    return balls < <<MOST |LEAST>>
=== test_court.py
from court import allowed
def test_it():
    allowed(2)

* import with another name | operation sails/__init__.py::jib | the name is read from the package
=== sails/__init__.py
import sails.<<jib |boom>>
def jib():
<     return 1
>     return 2
=== sails/jib.py
size = 1
=== sails/boom.py
size = 1
=== test_sails.py
import sails.jib as sail
def test_it():
    if callable(sail):
        sail()

* module behind a function | operation rig/__init__.py::hoist | the function hides an earlier module
=== rig/__init__.py
import rig.<<boom|jib >>
def jib():
    return 1
def hoist():
<     return 1
>     return 2
=== rig/jib.py
size = 1
=== rig/boom.py
size = 1
=== test_rig.py
import rig.jib as sail
from rig import hoist
def test_it():
    if hasattr(sail, "size"):
        hoist()
"""

NAMES = """
* changed constant | binding bridge.py::<module> | the function reads the changed name or the other
=== bridge.py
< MOST = 3
> MOST = 4
LEAST = 1
def crossing(carts):
    return carts < <<MOST |LEAST>>
=== test_bridge.py
from bridge import crossing
def test_it():
    crossing(2)

* constant of another file | binding limits.py::<module> | the import read the changed name
=== limits.py
< MOST = 3
> MOST = 4
LEAST = 1
=== scales.py
from limits import LEAST, MOST
def fits(load):
    return load < <<MOST |LEAST>>
=== test_scales.py
from scales import fits
def test_it():
    fits(2)

* derived constant | binding tiles.py::<module> | the list was made from the changed name
=== tiles.py
< SIDE = 3
> SIDE = 4
EDGE = 7
SIZES = [<<SIDE|EDGE>>]
def largest():
    return max(SIZES)
=== test_tiles.py
from tiles import largest
def test_it():
    assert largest()

* class attribute | binding stove.py::Stove | an attribute of the instance hides it
=== stove.py
class Stove:
<     heat = 200
>     heat = 220
    def __init__(self):
        self.<<cold|heat>> = 20
    def warm(self):
        return self.heat
=== test_stove.py
from stove import Stove
def test_it():
    assert Stove().warm()

* later binding | binding stride.py::<module> | an equal second assignment hides the first one
=== stride.py
< STEP = 6
> STEP = 12
<<PACE|STEP>> = 5
def walk(days):
    return days * STEP
=== test_stride.py
from stride import walk
def test_it():
    assert walk(2)

* new override | absent/binding tom.py::Tom | the lookup passes the class of the new method
=== tom.py
class Drum:
    def skin(self):
        return 1
class Tom(Drum):
    rim = 2
>     def skin(self):
>         return 3
class Bass(Drum):
    rim = 4
=== test_tom.py
from tom import Bass, Tom
def test_it():
    assert <<Tom |Bass>>().skin()

* second definition | operation jar.py::seal | the last definition of a name is called
=== jar.py
def seal(lid):
<     return lid + <<2|1>>
>     return lid + <<2|3>>
def seal(lid):
<     return lid + <<1|2>>
>     return lid + <<3|2>>
=== test_jar.py
from jar import seal
def test_it():
    assert seal(1)

* deleted binding | binding pace.py::<module> | after del only the equal second one is left
=== pace.py
< STEP = 6
> STEP = 12
<<REST = 1|del STEP>>
<<PACE = 5|STEP = 5>>
def walk(days):
    return days * STEP
=== test_pace.py
from pace import walk
def test_it():
    assert walk(2)

* changed call at import time | binding brook.py::spring | the test reads what the call returned
=== brook.py
def spring():
<     return [1]
>     return [2]
WATER = spring()
STONE = [3]
=== test_brook.py
import brook
def test_it():
    assert brook.<<WATER|STONE>>

* changed import | binding shop.py::<module> | the function reads the name that it binds
=== tools.py
def cut():
    return 1
def saw():
    return 2
=== shop.py
< from tools import cut as work
> from tools import saw as work
from tools import cut as rest
def serve():
    return <<work|rest>>()
=== test_shop.py
from shop import serve
def test_it():
    assert serve()

* changed decorator | binding song.py::<module> | reading the name gives what the changed line made
=== song.py
def soft(func):
    return func
def hard(func):
    return func
< @soft
> @hard
def verse():
    return 1
def choir():
    return 2
=== test_song.py
import song
def test_it():
    assert song.<<verse|choir>>()

* changed base class | binding tree.py::<module> | the class is read before the method is called
=== tree.py
class Wood:
    def burn(self):
        return 1
class Leaf:
    def burn(self):
        return 2
< class Birch(Wood):
> class Birch(Leaf):
    pass
class Maple(Wood):
    pass
=== test_tree.py
import tree
def test_it():
    assert tree.<<Birch|Maple>>().burn()

* new function | absent/binding toolbox.py::<module> | the lookup asks for the new name
=== toolbox.py
def saw():
    return 1
> def cut():
>     return 2
=== test_toolbox.py
import toolbox
def test_it():
    getattr(toolbox, "<<cut|saw>>", None)

* default from a constant | binding plank.py::<module> | the function was made with the value
=== plank.py
< WIDTH = 3
> WIDTH = 4
DEPTH = 5
def cut(size=<<WIDTH|DEPTH>>):
    return size
=== test_plank.py
from plank import cut
def test_it():
    assert cut()
"""

EDITS = """
* added statement | gap/operation sink.py::rinse | the early return comes before the new statement
=== sink.py
def rinse(cups):
    if cups < 0:
        return 0
>     cups = cups + 1
    return cups
=== test_sink.py
from sink import rinse
def test_it():
    rinse(<<+1|-1>>)

* removed last statement | operation/gap broom.py::sweep | at the end of the block it would run
=== broom.py
def sweep(rooms, done):
    for room in rooms:
        done.append(room)
<         done.sort()
    return done
=== test_broom.py
from broom import sweep
def test_it():
    sweep(<<[2]|[ ]>>, [])

* changed operator | operation anvil.py::strike | both operands run first, and one of them can raise
=== anvil.py
def swing(force):
    if force < 0:
        raise ValueError(force)
    return force
def strike(force):
<     return 2 + swing(force)
>     return 2 * swing(force)
=== test_anvil.py
from anvil import strike
def test_it():
    try:
        strike(<<+1|-1>>)
    except ValueError:
        pass

* changed keyword | operation post.py::send | the changed argument is evaluated with the call
=== post.py
def carry(letter, **how):
    return letter
def send(letter, urgent):
    if urgent:
<         return carry(letter, speed=2)
>         return carry(letter, care=2)
    return letter
=== test_post.py
from post import send
def test_it():
    assert send("hi", <<True |False>>)

* changed case | operation knob.py::turn | only the case that fits is entered
=== knob.py
def turn(way):
    match way:
        case "left":
            return 1
        case "down":
<             return 2
>             return 3
    return 0
=== test_knob.py
from knob import turn
def test_it():
    turn("<<down|left>>")

* changed lambda | operation trellis.py::climb.<lambda> | the lambda runs once for each member
=== trellis.py
def climb(feet):
<     return list(map(lambda foot: foot + 1, feet))
>     return list(map(lambda foot: foot + 2, feet))
=== test_trellis.py
from trellis import climb
def test_it():
    climb(<<[1]|[ ]>>)

* named lambda | binding ivy.py::<module> | reading the changed name comes before the call
=== ivy.py
< climb = lambda feet: feet + 1
> climb = lambda feet: feet + 2
sleep = lambda feet: feet
=== test_ivy.py
import ivy
def test_it():
    assert ivy.<<climb|sleep>>(1)

* only a comment | operation wax.py::melt | a changed comment is no change
=== wax.py
def melt(heat):
<     return heat + <<1|3>>  # first
>     return heat + <<2|3>>  # second
=== test_wax.py
from wax import melt
def test_it():
    assert melt(1)

* moved definition | operation tin.py::bend | the order of two functions is no change
=== tin.py
< def fold():
<     return 0
def bend():
<     return <<1|3>>
>     return <<2|3>>
> def fold():
>     return 0
=== test_tin.py
from tin import bend
def test_it():
    assert bend()

* only a docstring | operation clay.py::mould | the first text of a function is no operation
=== clay.py
def mould(form):
<     <<return|      >> "round"
>     <<return|      >> "square"
=== test_clay.py
from clay import mould
def test_it():
    mould(1)

* annotation without a value | operation tag.py::box | the owner of the attribute is evaluated
=== tag.py
class Box:
    size = 1
def box():
<     return Box()
>     return Box
def label():
    <<box().size: int|box.size: int  >>
=== test_tag.py
from tag import label
def test_it():
    label()

* line after an annotation | operation stub.py::label | the owner of the attribute can raise
=== stub.py
def box(size):
    if size > <<3|2>>:
        raise ValueError(size)
    return size
def label():
    box(3).size: int
<     return 1
>     return 2
=== test_stub.py
from stub import label
def test_it():
    label()

* changed name of an argument | operation loom.py::weave | the value comes first and can raise
=== loom.py
def dye(wool):
    if wool > 3:
        raise ValueError(wool)
    return wool
def knot(**parts):
    return parts
def weave(wool):
<     return knot(warp=dye(wool))
>     return knot(weft=dye(wool))
=== test_loom.py
from loom import weave
def test_it():
    assert weave(<<2|5>>)

* argument by name | operation plait.py::cross | the call has the same value in another form
=== plait.py
def fold(strand):
    return strand
def cross(strand):
    if not strand:
        return 0
<     return fold(strand)
>     return fold(strand=strand)
=== test_plait.py
from plait import cross
def test_it():
    cross(<<1|0>>)

* added star argument | operation skein.py::wind | the call itself is the smallest changed part
=== skein.py
def reel(*turns):
    return turns
def wind(turn):
    if not turn:
        return ()
<     return reel(turn)
>     return reel(turn, *(1, 2))
=== test_skein.py
from skein import wind
def test_it():
    wind(<<1|0>>)

* deleted name | operation wicker.py::trim | the statement deletes another name
=== wicker.py
def trim(cane, reed):
    if not cane:
        return 0
<     del cane
>     del reed
    return 1
=== test_wicker.py
from wicker import trim
def test_it():
    trim(<<1|0>>, 2)

* added argument | operation satin.py::fold | the call counts after the parts that both have
=== satin.py
def iron(cloth):
    if cloth > 3:
        raise ValueError(cloth)
    return cloth
def stack(*cloths):
    return cloths
def fold(cloth):
<     return stack(iron(cloth))
>     return stack(iron(cloth), 7)
=== test_satin.py
from satin import fold
def test_it():
    assert fold(<<2|5>>)

* added link | operation gauge.py::fits | it counts although the first link is false
=== gauge.py
def read(size):
    if size > 9:
        raise ValueError(size)
    return size
def fits(size):
<     return 5 < read(size)
>     return 5 < read(size) < 8
=== test_gauge.py
from gauge import fits
def test_it():
    assert not fits(<<3 |10>>)

* added operand | operation hasp.py::opens | it counts once the two operands that both have ran
=== hasp.py
def opens(key):
<     return key and key - 3
>     return key and key - 3 and 7
=== test_hasp.py
from hasp import opens
def test_it():
    assert not opens(<<3|0>>)

* added alternative | operation clasp.py::opens | it counts once the two operands that both have ran
=== clasp.py
def opens(key):
<     return key or key + 3
>     return key or key + 3 or 7
=== test_clasp.py
from clasp import opens
def test_it():
    assert opens(<<0|5>>)

* added item | operation hamper.py::pack | the display counts after the parts that both have
=== hamper.py
def wrap(cup):
    if cup > 3:
        raise ValueError(cup)
    return cup
def pack(cup):
<     return [wrap(cup)]
>     return [wrap(cup), 7]
=== test_hamper.py
from hamper import pack
def test_it():
    assert pack(<<2|5>>)

* longer table in the head | binding test_fife.py::<module> | the row is there in both revisions
=== fife.py
def play(size):
    return size
=== test_fife.py
import pytest
from fife import play
< SIZES = [1, 3]
> SIZES = [1, 3, 2]
@pytest.mark.parametrize("size", <<SIZES |[1, 3]>>)
def test_it(size):
    assert play(size)
"""

COROUTINES = """
* marked coroutine test | operation wick.py::light | without a known mark nothing awaits the test
=== wick.py
async def light():
<     return 1
>     return 2
=== test_wick.py
import pytest
from wick import light
@pytest.mark.<<asyncio|evening>>
async def test_it():
    assert await light()

* asyncio run | operation flare.py::burn | run drives the coroutine, the other call only looks at it
=== flare.py
import asyncio
async def burn():
<     return 1
>     return 2
def signal():
    return <<asyncio.run     |asyncio.isfuture>>(burn())
=== test_flare.py
from flare import signal
def test_it():
    signal()

* asynchronous case | operation ember.py::glow | a plain test case never awaits its method
=== ember.py
async def glow():
<     return 1
>     return 2
=== test_ember.py
import unittest
from ember import glow
class TestEmber(unittest.<<IsolatedAsyncioTestCase|TestCase               >>):
    async def test_it(self):
        self.assertTrue(await glow())

* asynchronous manager | operation lens.py::Lens.__aexit__ | the block ends with the awaited exit
=== lens.py
class Lens:
    async def __aenter__(self):
        return self
    async def __aexit__(self, *error):
        if self.<<dusty|clean>>:
<             self.wiped = 1
>             self.wiped = 2
    dusty = True
    clean = False
=== test_lens.py
import pytest
from lens import Lens
@pytest.mark.asyncio
async def test_it():
    async with Lens():
        pass
"""


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


# Reading the tables


class Row(NamedTuple):
    name: str
    kinds: tuple
    symbol: str
    reason: str
    text: str


def read(*tables):
    """Every row of the tables by name."""
    found = {}
    for part in (p for t in tables for p in re.split(r"^\* ", t, flags=re.M)[1:]):
        title, text = part.split("\n", 1)
        name, place, reason = title.split(" | ")
        kind, symbol = place.split(" ")
        assert name not in found, name
        found[name] = Row(name, tuple((kind + "/" + kind).split("/")[:2]), symbol, reason, text)
    return found


TABLES = (CALLS, DECORATORS, CLASSES, ARGUMENTS, ERRORS, BRANCHES, OUTSIDE, LOOPS, GENERATORS)
TABLES += (RECORDS, ROWS, FIXTURES, UNITTEST, REPLACED, IMPORTS, NAMES, EDITS, COROUTINES)
PROGRAMS = read(*TABLES)
SIDES = ("base", "head")

# The row of the record and the number of rows, where a definition runs more than once.
NUMBERED = {
    "one row of three": (1, 3),
    "product of two tables": (2, 4),
    "skipped row": (1, 2),
    "table of a class": (1, 2),
    "earlier row": (1, 2),
    "fixture with parameters": (2, 3),
    "inherited test": (1, 2),
    "longer table in the head": (0, 2),
}
# Some run raises before the change. Every other claim is confirmed.
CONDITIONAL = (
    "undecided error",
    "expected failure",
    "outside manager",
    "after an undecided raises",
)

# What the runner starts and the calls from there to the change, as they stand in the head.
SITES = """
nested call: test_it > coat(2, 9) > thick(layers)
table of functions: test_it > move("hoist") > MOVES[word]()
sort key: test_it > line_up([3]) > sorted(stones, key=weight)
super in a diamond: test_it > Both().go() > super().go()
property: test_it > Purse([2, 3]).total
operator method: test_it > Crate(2) + Crate(1)
class method: test_it > Token.strike(1) > cls(worth)
partial call: test_it > notch(1)
changed default: test_it
error policy: test_it > first((  )) > worth_a_retry(error)
lazy generator: test_it > beads(1)
generator expression: test_it > morning((1, 2)) > drop(leaf)
delegated generator: test_it > canal() > lock()
generator as manager: test_it > valve()
after the generated init: test_it > Cask(5)
end of a yield fixture: tank > drain(5)
finalizer: shut
tear down of a case: TestFire.tearDown > douse()
cleanup: wind_up
side effect: test_it > double()
import inside a function: test_it > climb() > unpack()
derived constant: test_it > largest()
asyncio run: test_it > signal() > burn()
""".strip().splitlines()

# Open repairs: the test and the row, or the text of a step. A repair makes the strict mark fail.
# The producer stays as it is. It claims these twins, and the checker has to hold them back.
OPEN = {
    ("claim", name): "known limit of the producer"
    for name in (
        "attribute under raises",
        "format under raises",
        "class test under raises",
        "length under raises",
        "iterator under raises",
        "wrong operand under raises",
        "import under raises",
        "missing package under raises",
        "import in front of a block",
        "part of a package under raises",
        "name of a package under raises",
        "subclass test under raises",
        "filter in front",
    )
}
# Only CPython arrives here. The producer may say so, the checker has to refuse it.
PROPOSED = ("size hint", "dropped generator")

# Records for the corruption tests: together they have every kind, two arrivals, a run that was set
# aside, several rows and every part of a chain.
CHOSEN = (
    "nested call",
    "changed default",
    "derived constant",
    "one undecided value",
    "undecided error",
    "one row of three",
    "added statement",
    "new override",
)


def known(test, name):
    """The mark of an open repair. A crash is still a failure."""
    reason = OPEN.get((test, name))
    mark = pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)
    return mark if reason else ()


def rows(test, but=()):
    return [pytest.param(n, marks=known(test, n), id=n) for n in PROGRAMS if n not in but]


def revisions(text, twin):
    """Both snapshots of a row, with the first or the second text of each `<<this|that>>`."""

    def pick(match):
        assert len(match[1]) == len(match[2]), match[0]
        return match[twin + 1]

    parts = re.split(r"^=== ", re.sub(r"<<(.*?)\|(.*?)>>", pick, text), flags=re.M)[1:]
    pair = ({}, {})
    for part in parts:
        path, body = part.split("\n", 1)
        for files, own, other in zip(pair, "<>", "><", strict=True):
            lines = [s for s in body.rstrip().splitlines() if not s.startswith(other + " ")]
            lines = [s[2:] if s.startswith(own + " ") else s for s in lines]
            files[path] = "\n".join(lines) + "\n" if lines else ""
    return pair


def target(files):
    """The test definition `test_it` of a program."""
    for path, text in files.items():
        for node in ast.parse(text).body:
            inner = node.body if isinstance(node, ast.ClassDef) else ()
            if getattr(node, "name", None) == "test_it":
                return f"{path}::test_it"
            if any(getattr(n, "name", None) == "test_it" for n in inner):
                return f"{path}::{node.name}.test_it"
    raise AssertionError("The program has no test")


def digest(files):
    """The digest of a snapshot, written from the contract."""
    text = json.dumps(files, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def turned(files):
    return dict(reversed(files.items()))


@functools.cache
def program(name, twin=0):
    base, head = revisions(PROGRAMS[name].text, twin)
    return base, head, target(base)


def proved(base, head, test):
    """The record of the producer, or None, and its reason."""
    from scripts import operation_harness, operation_record

    path, _, qualified = test.partition("::")
    proof, reason = operation_harness.prove(operation_harness.worlds(base, head), path, qualified)
    if proof is None:
        return None, reason
    return operation_record.reach((digest(base), digest(head)), test, proof), reason


@functools.cache
def produced(name, twin=0, turn=False):
    """The record of a program as JSON text, or None, and its reason."""
    base, head, test = program(name, twin)
    record, reason = proved(*(map(turned, (base, head)) if turn else (base, head)), test)
    return (record and json.dumps(record)), reason


def claim(name):
    """A fresh copy of the record of a program that arrives."""
    text, reason = produced(name)
    assert text is not None, reason
    return json.loads(text)


def forged(name):
    """The claim of the arriving program, made about its twin."""
    base, head, _ = program(name, 1)
    record = claim(name)
    record["base"]["source"], record["head"]["source"] = digest(base), digest(head)
    return base, head, record


def ask(base, head, record):
    from scripts import reach_check

    return reach_check.check(base, head, record)


def refused(answer):
    return type(answer) is str and answer.startswith(("malformed: ", "disagrees: ", "undecided: "))


def written(files, place):
    """The source text of a span."""
    path, (line, column, last, end) = place
    rows = files[path].encode().split(b"\n")[line - 1 : last]
    rows[-1] = rows[-1][:end]
    return b"\n".join([rows[0][column:], *rows[1:]]).decode()


# Arrivals and their twins


def test_the_tables_hold_what_they_promise():
    assert len(PROGRAMS) >= 60
    named = {*NUMBERED, *CONDITIONAL, *CHOSEN, *PROPOSED}
    assert named <= PROGRAMS.keys()
    for name, row in PROGRAMS.items():
        assert "<<" in row.text and row.reason, name
        for twin in (0, 1):
            base, head, test = program(name, twin)
            assert base != head and target(head) == test, name
        assert program(name)[0] != program(name, 1)[0], name


@pytest.mark.parametrize("name", rows("arrival"))
def test_an_arrival_is_confirmed(name):
    row, (base, head, _), record = PROGRAMS[name], program(name), claim(name)
    for side, kind in zip(SIDES, row.kinds, strict=True):
        found = {(a["kind"], a["symbol"]) for a in record[side]["arrivals"]}
        assert found == {(kind, row.symbol)}, row.reason
    assert (record["row"], record["rows"]) == NUMBERED.get(name, (0, 1))
    assert record["tier"] == ("conditional" if name in CONDITIONAL else "confirmed")
    assert ask(base, head, record) is None, row.reason


@pytest.mark.parametrize("name", rows("claim", PROPOSED))
def test_the_producer_claims_no_twin(name):
    assert produced(name, 1)[0] is None, PROGRAMS[name].reason


@pytest.mark.parametrize("name", rows("refusal"))
def test_a_false_claim_is_refused(name):
    """The digests are right, so the answer has to come from the program itself."""
    answer = ask(*forged(name))
    assert refused(answer) and not answer.startswith("malformed"), PROGRAMS[name].reason


@pytest.mark.parametrize("line", SITES, ids=lambda line: line.partition(":")[0])
def test_a_chain_names_every_call(line):
    name, _, sites = line.partition(": ")
    head, record = program(name)[1], claim(name)
    for arrival in record["head"]["arrivals"]:
        first, *calls = arrival["chain"]
        places = [(caller.partition("::")[0], span) for caller, span, _ in calls]
        found = [first[2].partition("::")[2], *(written(head, place) for place in places)]
        assert " > ".join(found) == sites


def test_a_call_site_may_be_wider_or_narrower():
    """The operation is the site, and a part around it or inside it names the same call."""
    base, head, _ = program("nested call")
    line = "    return trim(thick(layers), most)"
    number = head["glaze.py"].split("\n").index(line) + 1

    def listed(text):
        start, record = line.index(text), claim("nested call")
        for side in SIDES:
            link = record[side]["arrivals"][0]["chain"][2]
            link[1] = [number, start, number, start + len(text)]
        return ask(base, head, record)

    for text in ("thick(layers)", "thick", "trim(thick(layers), most)", line.strip()):
        assert listed(text) is None, text
    for text in ("trim", "most"):
        assert refused(listed(text)), text


def test_the_rows_of_the_base_are_counted():
    """The head may have more rows or fewer, as long as it has the named one."""
    short, long, test = program("longer table in the head")
    for base, head, number in ((short, long, 2), (long, short, 3)):
        record, _ = proved(base, head, test)
        assert (record["row"], record["rows"]) == (0, number)
        assert ask(base, head, record) is None
        assert refused(ask(base, head, record | {"rows": 5 - number}))
        assert refused(ask(base, head, record | {"row": 2}))


# Corrupted records

GONE = object()


def put(record, path, value):
    """A copy of the record with another value at a path. GONE takes the key out."""
    record = place = json.loads(json.dumps(record))
    for key in path[:-1]:
        place = place[key]
    if value is GONE:
        del place[path[-1]]
    else:
        place[path[-1]] = value
    return record


def shifted(span):
    """The span with one of its numbers moved by one."""
    for index in range(4):
        for step in (-1, 1):
            yield [n + step * (i == index) for i, n in enumerate(span)]


def other_chains(chain, test):
    """The chain with a link removed, repeated, exchanged, added or changed."""
    yield [*chain, [chain[-1][2], [1, 0, 1, 1], test]]
    for i, (caller, span, callee) in enumerate(chain):
        before, behind = chain[:i], chain[i + 1 :]
        yield before + behind
        yield [*before, chain[i], *chain[i:]]
        yield [*before, *behind[:1], chain[i], *behind[1:]]
        yield [*before, [caller + "x", span, callee], *behind]
        yield [*before, [caller, span, callee + "x"], *behind]
        for place in shifted(span):
            yield [*before, [caller, place, callee], *behind]


def misshapen(record):
    """Pairs of a path and a value that no record can have there."""
    listed = record["assumptions"]
    yield ("version",), "operation-reach-v0"
    yield ("rows",), 0
    yield ("row",), record["rows"]
    yield from ((("assumptions",), [*listed, row]) for row in listed)
    for bad in (["luck", "x"], ["external"], ["external", "x", "y"], ["external", ""], "external"):
        yield ("assumptions",), [*listed, bad]
    for side, other in (SIDES, SIDES[::-1]):
        yield (side, "source"), record[side]["source"][::-1]
        yield (side, "source"), record[other]["source"]
        yield (side, "arrivals"), []
        yield (side, "arrivals", 0, "span"), [0, 0, 0, 0]
    for where in ((), ("base",), ("head",), ("base", "arrivals", 0), ("head", "arrivals", 0)):
        yield (*where, "note"), 1
        for key in functools.reduce(lambda place, key: place[key], where, record):
            yield (*where, key), GONE


def corrupted(record):
    """Pairs of a path and a wrong value for it, one field at a time."""
    from scripts.operation_contract import KINDS

    test = record["test"]
    yield ("claim",), "avoid"
    yield ("test",), test + "x"
    yield ("test",), "test_nowhere.py::test_it"
    yield ("tier",), "confirmed" if record["tier"] == "conditional" else "conditional"
    for row in range(record["rows"]):
        yield ("row",), row
    for rows in (record["rows"] - 1, record["rows"] + 1):
        yield ("rows",), rows
    for index in range(len(record["assumptions"])):
        yield ("assumptions", index), GONE
    for side, other in (SIDES, SIDES[::-1]):
        arrivals = record[side]["arrivals"]
        yield (side,), record[other]
        for wrong in (arrivals[1:], arrivals[::-1], [*arrivals, arrivals[0]]):
            yield (side, "arrivals"), wrong
        for index, arrival in enumerate(arrivals):
            where = (side, "arrivals", index)
            for kind in KINDS:
                yield (*where, "kind"), kind
            for symbol in (arrival["symbol"] + "x", "x" + arrival["symbol"], test):
                yield (*where, "symbol"), symbol
            for span in shifted(arrival["span"]):
                yield (*where, "span"), span
            for chain in other_chains(arrival["chain"], test):
                yield (*where, "chain"), chain


@pytest.mark.parametrize("name", CHOSEN)
def test_every_changed_field_is_refused(name):
    base, head, _ = program(name)
    record, seen = claim(name), 0
    assert ask(base, head, record) is None
    for path, value in corrupted(record):
        changed = put(record, path, value)
        if changed != record:
            seen += 1
            answer = ask(base, head, changed)
            assert refused(answer), (path, value, answer)
    assert seen > 60


@pytest.mark.parametrize("name", CHOSEN)
def test_a_wrong_shape_is_malformed(name):
    base, head, _ = program(name)
    record = claim(name)
    for path, value in misshapen(record):
        answer = ask(base, head, put(record, path, value))
        assert refused(answer) and answer.startswith("malformed"), (path, value, answer)


@pytest.mark.parametrize("name", CHOSEN)
def test_the_numbers_of_scripts_are_statistics(name):
    """They count the search of the producer. Only their limits and the tier are checked."""
    from scripts.operation_contract import LIMITS

    base, head, _ = program(name)
    record = claim(name)
    for side in SIDES:
        number, aside = record[side]["scripts"], record[side]["aside"]
        assert ask(base, head, put(record, (side, "scripts"), number + 1)) is None
        for wrong in (0, -1, LIMITS["scripts"] + 1):
            assert refused(ask(base, head, put(record, (side, "scripts"), wrong)))
        assert refused(ask(base, head, put(record, (side, "aside"), number)))
        if record["tier"] == "confirmed":
            more = put(put(record, (side, "scripts"), number + 1), (side, "aside"), 1)
            assert refused(ask(base, head, more))
        else:
            assert aside > 0
    none = put(put(record, ("base", "aside"), 0), ("head", "aside"), 0)
    assert (ask(base, head, none) is None) == (record["tier"] == "confirmed")


def test_exchanged_revisions_are_refused():
    for name in CHOSEN:
        base, head, _ = program(name)
        record = claim(name)
        swapped = record | dict(base=record["head"], head=record["base"])
        assert refused(ask(base, head, swapped))
        assert refused(ask(head, base, record))
        one, two = (record[side]["arrivals"] for side in SIDES)
        if one != two:
            mixed = put(put(record, ("base", "arrivals"), two), ("head", "arrivals"), one)
            assert refused(ask(base, head, mixed)), name


def test_a_record_may_lean_on_more_than_needed():
    base, head, _ = program("nested call")
    more = [["dependency", "quillonpaint"], ["external", "os.getpid"]]
    assert ask(base, head, claim("nested call") | dict(assumptions=more)) is None


STRANGE = (None, True, -1, 1.5, "", "x", [], [None], {}, {"x": 1})


@pytest.mark.parametrize(
    "record",
    [*STRANGE, 0, (), set(), b"x", object(), {None: 1, "x": 2}, dict(version="operation-reach-v1")],
    ids=lambda value: type(value).__name__,
)
def test_a_strange_record_is_malformed(record):
    base, head, _ = program("plain call")
    answer = ask(base, head, record)
    assert type(answer) is str and answer.startswith("malformed: ")


def inside(value, path=()):
    """The path of every value of a record."""
    items = value.items() if isinstance(value, dict) else enumerate(value)
    for key, member in items:
        yield (*path, key), member
        if isinstance(member, dict | list):
            yield from inside(member, (*path, key))


@pytest.mark.parametrize("name", CHOSEN)
def test_a_strange_value_never_raises(name):
    base, head, _ = program(name)
    record = claim(name)
    for path, value in inside(record):
        # The name of a distribution is fixed. How other assumptions are worded is open.
        detail = path[0] == "assumptions" and path[2:] == (1,)
        detail = detail and record["assumptions"][path[1]][0] != "dependency"
        for strange in STRANGE:
            if not (detail and strange == "x") and (type(strange), strange) != (type(value), value):
                answer = ask(base, head, put(record, path, strange))
                assert refused(answer), (path, strange, answer)


def test_the_snapshots_have_to_fit():
    base, head, _ = program("nested call")
    record = claim("nested call")

    def about(one, two):
        copy = json.loads(json.dumps(record))
        copy["base"]["source"], copy["head"]["source"] = digest(one), digest(two)
        return ask(one, two, copy)

    assert about(base, head) is None
    assert refused(ask(base, head | {"more.py": ""}, record))
    assert refused(about(base, {k: v for k, v in head.items() if not k.startswith("test_")}))
    assert refused(about(base, {k: v for k, v in head.items() if k.startswith("test_")}))
    assert refused(about(base | {"glaze.py": "def coat(:\n"}, head))
    assert refused(about(base, base)) and refused(about(head, head))
    for strange in STRANGE:
        assert refused(ask(strange, head, record)) and refused(ask(base, strange, record))


def test_exchanged_statements_can_be_paired_in_two_ways():
    """Either of the two lines may be the moved one, and the record says which."""
    body = "def pack(bag):\n    bag = [*bag]\n    bag.append({})\n    bag.append({})\n"
    base, head = (
        {
            "swap.py": body.format(*order),
            "test_swap.py": "from swap import pack\ndef test_it():\n    pack([7])\n",
        }
        for order in ((1, 2), (2, 1))
    )
    test = "test_swap.py::test_it"
    chain = [["", [0, 0, 0, 0], test], [test, [3, 4, 3, 13], "swap.py::pack"]]
    line = dict(kind="operation", symbol="swap.py::pack", span=[3, 4, 3, 17], chain=chain)
    gap = dict(kind="gap", symbol="swap.py::pack", span=[3, 4, 3, 4], chain=chain)

    def claims(*places):
        sides = {
            side: dict(source=digest(files), arrivals=[place], scripts=1, aside=0)
            for side, files, place in zip(SIDES, (base, head), places, strict=True)
        }
        record = dict(version="operation-reach-v1", claim="reach", test=test, tier="confirmed")
        return ask(base, head, record | dict(row=0, rows=1, assumptions=[]) | sides)

    assert claims(line, gap) is None
    assert claims(gap, line) is None
    assert refused(claims(gap, gap))


# Steps in front of a change

# The test runs one line and then meets the change, but only if nothing raised and the state is the
# same as before. MARK is the body of a function that outside code may get.
BENCH = """
import abc, bisect, collections, copy, functools, heapq, json, logging, operator, os, random
import threading
from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple
import quillonpaint
import store
WALL = {"free": True}
BAG = [3]
READY = True
class Lamp:
    shape = "round"
    made = []
    def __init__(self):
        self.lit = True
    def dim(self):
        self.lit = False
class Holder:
    def __init__(self, thing):
        self.thing = thing
class Loud:
    def __str__(self):
        global READY
        READY = False
        return "loud"
    def __fspath__(self):
        BAG.clear()
        return "a"
    def write(self, text):
        BAG.clear()
    def __eq__(self, other):
        BAG.clear()
        return True
    def __call__(self, *rest):
        BAG.clear()
class Ear(logging.Handler):
    def emit(self, record):
        global READY
        READY = False
@dataclass(frozen=True)
class Card:
    size: int
class Tone(Enum):
    LOW = 1
class Point(NamedTuple):
    x: int
    y: int
class Cup:
    size = 1
    def fill(self):
        return 2
class Slim:
    __slots__ = ("a",)
    def __init__(self, a):
        self.a = a
class Fixed:
    @property
    def size(self):
        return 1
class Shape(abc.ABC):
    @abc.abstractmethod
    def area(self):
        return 1
class Solid(Shape):
    def area(self):
        return 2
class Gate:
    def __enter__(self):
        return self
    def __exit__(self, *error):
        return False
class Stop(Exception):
    pass
LAMP = Lamp()
def flip(*rest):
    global READY
    READY = False
def clear(table, *rest):
    table.clear()
def quiet(*rest):
    return 1
def give(*rest):
    return BAG
def throw(error):
    if error:
        raise error
def calm():
    yield 1
def drain():
    BAG.clear()
    yield 1
def mark(*rest):
    MARK
def hang():
    STEP
    if WALL.get("free") and BAG == [3] and READY and store.OPEN and store.ROWS == [1]:
        if LAMP.lit and Lamp.shape == "round" and not Lamp.made:
            return CHANGE
    return 0
"""
STORE = """
import quillonpaint
OPEN = True
ROWS = [1]
HEARERS = []
def look():
    return OPEN
def close():
    global OPEN
    OPEN = False
def show(thing):
    quillonpaint.show(thing)
def tell():
    for one in HEARERS:
        one()
"""

# A line that works | a line that raises.
RAISING = r"""
1 + 1 | 1 + "a"
"a" + "b" | "a" + 1
[1] + [2] | [1] + (2,)
1 / 1 | 1 / 0
1 % 1 | 1 % 0
0 ** 1 | 0 ** -1
1 << 1 | 1 << -1
divmod(1, 1) | divmod(1, 0)
int("7") | int("x")
int("7", 8) | int("9", 8)
int("7", 10) | int(7, 10)
int("7", base=8) | int("7", root=8)
int(1.5) | int(float("nan"))
int(1) | int(None)
float("1.5") | float("x")
int.from_bytes(b"a", "big") | int.from_bytes("a", "big")
abs(-1) | abs("a")
round(1.5) | round("a")
round(1.234, 2) | round(1.2, digits=1)
pow(2, 3) | pow(2)
-1 | -"a"
1 < 2 | 1 < "a"
[1] < [2] | [1] < ["a"]
None == 1 | None < 1
"a" < "b" | "a" < b"b"
b"a" + b"b" | b"a" + "b"
ord("a") | ord("ab")
chr(97) | chr(-1)
bytes([1]) | bytes([256])
"ab" * 2 | "ab" * 1.5
"a" in "ab" | 1 in "ab"
1 in [1] | 1 in 1
"%d" % 1 | "%d" % "a"
"%s %s" % (1, 2) | "%s %s" % (1,)
"%s" % (1,) | "%s" % (1, 2)
"{}".format(1) | "{} {}".format(1)
"{a}".format(a=1) | "{a}".format(b=1)
format(1, "d") | format("a", "d")
f"{1:d}" | f"{'a':d}"
"a".encode("ascii") | "é".encode("ascii")
b"a".decode() | b"\xff".decode()
str(b"a", "utf-8") | str(1, "utf-8")
"a".upper() | "a".uper()
"abc".find("x") | "abc".index("x")
"a,b".split(",") | "a,b".split("")
",".join(["a"]) | ",".join([1])
"a".join(["b"]) | "a".join()
"abc".startswith(("a", "b")) | "abc".startswith(["a", "b"])
"abc".strip("a") | "abc".strip(1)
"abc".replace("a", "b") | "abc".replace("a")
[1][0] | [1][1]
[1][0] | [1]["0"]
{"a": 1}["a"] | {"a": 1}["b"]
a, b = 1, 2 | a, b = 1, 2, 3
a, b = "xy" | a, b = "x"
a, *b = [1] | a, *b = []
a, b = [1, 2] | a, b = 1
[1].remove(1) | [1].remove(2)
[1].index(1) | [1].index(2)
[1].pop() | [].pop()
[1].insert(0, 3) | [1].insert(0)
[].extend([1]) | [].extend(1)
[1, 2].count(1) | [1, 2].count()
[1, 2].sort() | [1, "a"].sort()
[1].sort(key=None) | [1].sort(None)
{}.pop("a", None) | {}.pop("a")
{"a": 1}.popitem() | {}.popitem()
{}.update(a=1) | {}.update(1)
{}.update({"a": 1}) | {}.update({"a": 1}, 2)
{}.setdefault("a", 2) | {}.setdefault([1], 2)
{}.get("a") | {}.get([1])
dict([(1, 2)]) | dict([(1, 2, 3)])
dict(**{"a": 1}) | dict(**{1: 2})
{1}.discard(2) | {1}.remove(2)
{1}.pop() | set().pop()
{1}.union({2}) | {1} + {2}
{1, 2} | {1, [2]}
{(1,): 1} | {[1]: 1}
hash((1, 2)) | hash((1, [2]))
(1, 2).count(1) | (1, 2).append(1)
frozenset({1}).union({2}) | frozenset({1}).add(2)
range(0, 3, 1) | range(0, 3, 0)
[1, 2][::1] | [1, 2][::0]
[1, 2][0:1] | [1, 2]["a":1]
next(iter([]), None) | next(iter([]))
next(iter([1])) | next([1])
max([], default=0) | max([])
max([1, 2], default=None) | max(1, 2, default=None)
min((1, 2)) | min(1)
sum([1, 2]) | sum(["a"])
sum([1], 2) | sum([1], 2, 3)
len([1]) | len(1)
len("a") | len()
iter([1]) | iter(1)
sorted([2, 1]) | sorted([1, "a"])
sorted([1]) | sorted([1], None)
sorted([1], reverse=True) | sorted([1], reversed=True)
reversed([1]) | reversed({1})
enumerate("a", 1) | enumerate("a", first=1)
zip([1], [2]) | zip(1)
any([1]) | any(1)
[*[1]] | [*1]
{**{"a": 1}} | {**[1]}
list(map(int, "12")) | list(map(int, "1x"))
all(a / 1 for a in [1]) | all(a / 0 for a in [1])
[a / 1 for a in [1]] | [a / 0 for a in [1]]
for a in [1]: pass | for a in 1: pass
for a, b in [(1, 2)]: pass | for a, b in [1]: pass
box = {"a": 1}; del box["a"] | box = {}; del box["a"]
a = 1; del a | a = 1; del a; a
pair = [1, 2]; pair[0] = 3 | pair = (1, 2); pair[0] = 3
a = [1]; a += [2] | a = [1]; a += 1
pair = ([1],); pair[0].append(2) | pair = ([1],); pair[0] += [2]
a = int; a() | a = 1; a()
assert [1] | assert []
None is None | None.x
isinstance(1, int) | isinstance(1)
isinstance(1, (int, str)) | isinstance(1, [int, str])
issubclass(int, object) | issubclass(1, int)
getattr(1, "x", None) | getattr(1, "x")
vars(Cup()) | vars(1)
object() | object(1)
slice(1).stop | slice()
print("a", end="") | print("a", ending="")
print("a", end="") | print("a", end=1)
(lambda a: a)(1) | (lambda a: a)()
(lambda a: a)(1) | (lambda a: a)(1, 2)
(lambda a: a)(a=1) | (lambda a: a)(b=1)
(lambda a: a)(1) | (lambda a: a)(1, a=1)
(lambda *, a: a)(a=1) | (lambda *, a: a)(1)
Cup() | Cup(1)
Cup().fill | Cup().full
Cup().fill() | Cup().fill(1)
Cup().fill() | Cup.fill()
Cup().size | del Cup().size
Cup() == 1 | Cup() < 1
bool(Cup()) | len(Cup())
[Cup()] | [*Cup()]
[Cup()][0] | Cup()[0]
Cup().size | Cup()()
super(Cup, Cup()) | super(Cup, 1)
Slim(1).a = 2 | Slim(1).b = 2
Fixed().size | Fixed().size = 2
Stop(1) | Stop(a=1)
Tone(1) | Tone(9)
Tone["LOW"] | Tone["HIGH"]
Tone.LOW | Tone.HIGH
Point(1, 2) | Point(1)
Point(1, 2).x | Point(1, 2).x = 3
Card(1) | Card()
Card(1).size | Card(1).size = 2
Card(1) == Card(1) | Card(1) < Card(2)
Solid() | Shape()
with Gate(): pass | with Cup(): pass
throw(None) | throw(ValueError)
walk = calm(); next(walk) | walk = calm(); next(walk); next(walk)
walk = calm(); walk.send(None) | walk = calm(); walk.send(1)
walk = calm(); walk.close() | walk = calm(); walk.throw(KeyError)
"""

# What an outside call gets: nothing that can change | something that outside code may change.
RECEIVED = """
1 | WALL
WALL["free"] | BAG
len(BAG) | [BAG]
list(BAG) | (BAG,)
dict(WALL) | {"a": BAG}
*BAG | *[BAG]
**WALL | **{"a": BAG}
str(BAG) | a=BAG
sorted(BAG) | Holder(BAG)
BAG[:] | Holder([BAG])
BAG + [1] | LAMP
{**WALL} | [LAMP]
Card(3) | LAMP.dim
Tone.LOW | vars(LAMP)
quiet | flip
calm | drain
calm() | drain()
None | give
LAMP.lit | lambda: BAG
Lamp.shape | lambda: BAG.clear()
int | functools.partial(clear, WALL)
print | functools.partial(quiet, BAG)
[1, 2] | (b for b in [BAG])
set(BAG) | {1: BAG}.values()
copy.copy(BAG) | copy.copy([BAG])
store.OPEN | collections.deque([BAG])
f"{WALL}" | BAG.append
enumerate("ab") | enumerate([BAG])
zip("ab", "cd") | zip([BAG], [1])
range(3) | reversed([BAG])
iter("ab") | iter([BAG])
map(str, [1]) | map(clear, [BAG])
[quiet] | [flip]
{"on": quiet} | {"on": flip}
Holder(quiet) | Holder(flip)
functools.partial(quiet, 1) | functools.partial(flip)
json.dumps(WALL) | store.ROWS
operator.itemgetter(0) | store
"""

# The body of a function that an outside call gets and may run.
CALLED = """
pass | BAG.clear()
pass | WALL["free"] = False
pass | BAG[:] = []
pass | del BAG[0]
pass | BAG[0] += 1
pass | x = BAG; x += [1]
pass | for BAG[0] in [1]: pass
pass | [BAG.pop() for x in "a"]
pass | heapq.heappush(BAG, 1)
pass | bisect.insort(BAG, 1)
pass | operator.setitem(WALL, "free", 0)
pass | list.append(BAG, 1)
pass | dict.update(WALL, free=0)
pass | WALL.__setitem__("free", 0)
pass | getattr(BAG, "clear")()
pass | LAMP.lit = False
pass | setattr(LAMP, "lit", False)
pass | del LAMP.lit
pass | vars(LAMP)["lit"] = False
pass | LAMP.dim()
pass | Lamp.shape = "flat"
pass | Lamp.made.append(1)
pass | Lamp().made.append(1)
pass | (lambda: BAG.clear())()
pass | functools.partial(clear, BAG)()
pass | next(drain())
pass | list(map(clear, [BAG]))
pass | f"{Loud()}"
pass | "%s" % Loud()
pass | print(Loud())
pass | Loud()()
pass | Loud() == 1
pass | 1 == Loud()
return 1 | return BAG
return quiet | return flip
return Holder(1) | return Holder(BAG)
return lambda: 1 | return lambda: BAG.clear()
yield 1 | yield BAG
raise ValueError | raise ValueError(BAG)
local = []; local.append(1) | local = BAG; local.append(1)
READY = False | global READY; READY = False
pass | globals()["READY"] = False
quiet() | flip()
clear([1]) | clear(BAG)
list(calm()) | list(drain())
sorted("ab", key=quiet) | sorted("ab", key=flip)
os.fspath("a") | os.fspath(Loud())
random.random() | random.shuffle(BAG)
store.OPEN | store.OPEN = False
store.look() | store.close()
import store as s; s.OPEN | import store as s; s.OPEN = False
pass | from store import ROWS; ROWS.append(1)
quillonpaint.press(1) | quillonpaint.press(BAG)
quillonpaint.press(quiet) | quillonpaint.press(flip)
"""

# Other ways to hand something over, and library calls that run a method of the project.
HANDED = """
press = quillonpaint.press; press(1) | press = quillonpaint.press; press(BAG)
getattr(quillonpaint, "press")(1) | getattr(quillonpaint, "press")(BAG)
quillonpaint.board + BAG | quillonpaint.board.append(BAG)
quillonpaint.Board(1) | quillonpaint.Board(BAG)
quillonpaint.press(1).then(2) | quillonpaint.press(1).then(BAG)
with quillonpaint.frame(1): pass | with quillonpaint.frame(BAG): pass
for x in quillonpaint.walk(1): pass | for x in quillonpaint.walk(BAG): pass
[quillonpaint.press(1) for x in "a"] | [quillonpaint.press(BAG) for x in "a"]
list(map(quillonpaint.press, [1])) | list(map(quillonpaint.press, [BAG]))
list(filter(quillonpaint.press, [1])) | list(filter(quillonpaint.press, [BAG]))
sorted([1, 2], key=quillonpaint.press) | sorted([BAG, BAG], key=quillonpaint.press)
max([1], key=quillonpaint.press) | max([BAG], key=quillonpaint.press)
functools.reduce(quillonpaint.mix, [1, 2]) | functools.reduce(quillonpaint.mix, [BAG, BAG])
functools.partial(quillonpaint.press, 1)() | functools.partial(quillonpaint.press, BAG)()
threading.Thread(target=quiet).start() | threading.Thread(target=flip).start()
threading.Thread(None, quiet).start() | threading.Thread(None, clear, args=(BAG,)).start()
store.show(1) | store.show(BAG)
store.HEARERS.append(quiet); store.tell() | store.HEARERS.append(flip); store.tell()
json.dumps([1], default=flip) | json.dumps([LAMP], default=flip)
print(1) | print(Loud())
print(1, file=None) | print(1, file=Loud())
logging.info("a") | logging.warning("%s", Loud())
os.path.join("a", "b") | os.path.join(Loud(), "b")
"".join(["a"]) | "".join(str(x) for x in [Loud()])
1 in [1] | 1 in [Loud()]
[1] == [1] | [1] == [Loud()]
sorted("ba", key=quiet) | sorted("ba", key=flip)
list(map(quiet, "a")) | list(map(flip, "a"))
"""

# A module for a block that expects a ValueError.
GATE = """
import argparse, datetime, io, json, logging.config, logging.handlers, os, pathlib, random
import subprocess, threading, time, uuid, warnings
from unittest import mock
import quillonpaint
def hang():
    STEP
    return CHANGE
"""

# Calls that are never the expected failure | one that may be.
EXPECTED = """
time.time(); time.monotonic(); time.perf_counter() | time.strptime("a", "b")
datetime.datetime.now(); datetime.datetime.utcnow() | datetime.datetime.strptime("a", "b")
uuid.uuid1(); uuid.uuid4() | uuid.UUID("a")
random.random(); random.uniform(1, 2) | random.randint(2, 1)
os.getcwd(); os.getpid(); os.getenv("A"); os.environ.get("A") | os.listdir("a")
os.path.exists("a"); os.path.isfile("a"); os.path.isdir("a") | os.path.getsize("a")
os.path.abspath("a"); os.path.expanduser("a"); os.path.normpath("a") | open("a")
os.path.join("a", "b"); os.path.dirname("a"); os.path.basename("a") | os.path.relpath("a")
os.path.splitext("a") | os.path.commonpath([])
threading.Lock(); threading.Event(); threading.Thread(target=print) | subprocess.run(["a"])
mock.Mock(); mock.MagicMock() | quillonpaint.press(1)
logging.info("a"); logging.getLogger("a") | logging.config.dictConfig({})
logging.StreamHandler() | logging.FileHandler("a")
logging.NullHandler() | logging.handlers.SysLogHandler()
warnings.warn("a"); warnings.catch_warnings() | warnings.warn_explicit("a", UserWarning, "b", 1)
io.StringIO("a"); io.BytesIO(b"a") | json.load(io.StringIO("a"))
pathlib.Path("a") | pathlib.Path("a").read_text()
argparse.ArgumentParser() | argparse.ArgumentParser().parse_args(["a"])
print(quillonpaint.brush); str(quillonpaint.brush) | int(quillonpaint.brush)
repr(quillonpaint.brush); bool(quillonpaint.brush) | len(quillonpaint.brush)
type(quillonpaint.brush); callable(quillonpaint.brush) | quillonpaint.brush[0]
f"{quillonpaint.brush} {quillonpaint.brush!r}" | f"{quillonpaint.brush:>9}"
isinstance(quillonpaint.brush, int) | quillonpaint.brush < 1
if quillonpaint.brush: pass | quillonpaint.brush == 1
"""

# Operands that the documentation of such a call accepts | operands that it rejects.
OPERANDS = """
time.time() | time.time(1)
datetime.datetime.now(None) | datetime.datetime.now("a")
uuid.uuid3(uuid.NAMESPACE_DNS, "a") | uuid.uuid3("a", "b")
random.uniform(1.5, 2) | random.uniform("a", 1)
os.getcwd() | os.getcwd(1)
os.getenv("A", None) | os.getenv(1)
os.path.exists("a") | os.path.exists(1.5)
os.path.isdir("a") | os.path.isdir()
os.path.abspath("a") | os.path.abspath(1)
os.path.join("a", "b") | os.path.join("a", 1)
threading.Semaphore(1) | threading.Semaphore(-1)
threading.Thread(target=print) | threading.Thread(nope=1)
threading.Lock() | threading.Lock(1)
mock.patch("json.dumps") | mock.patch("dumps")
logging.getLogger("a") | logging.getLogger(1)
logging.Formatter("%(message)s") | logging.Formatter("a")
logging.disable(10) | logging.disable("a")
logging.info("a") | logging.info()
warnings.warn("a", UserWarning) | warnings.warn("a", 1)
warnings.filterwarnings("ignore", "a") | warnings.filterwarnings("ignor", "a")
io.StringIO("a") | io.StringIO(1)
io.BytesIO(b"a") | io.BytesIO("a")
pathlib.Path("a") | pathlib.Path(1)
argparse.ArgumentParser(prog="a") | argparse.ArgumentParser(nope=1)
print(1, end="") | print(1, end=1)
str(b"a", "utf-8") | str(1, "utf-8")
"""

# What works for every undecided value | what needs an `opaque` entry.
TRUST = """
str(quillonpaint.brush) | "%s" % quillonpaint.brush
f"{quillonpaint.brush} {quillonpaint.brush!r}" | f"{quillonpaint.brush:>9}"
isinstance(quillonpaint.press(1), int) | isinstance(1, quillonpaint.press(1))
type(quillonpaint.brush); callable(quillonpaint.brush) | copy.copy(quillonpaint.brush)
if quillonpaint.brush: pass | quillonpaint.brush == 1
quillonpaint.brush is None | quillonpaint.brush + 1
"""

# A step that leaves the library as it is | one that changes what a later call does.
PLACED = """
json.loads("1") | json.JSONDecoder.decode = lambda *a: 1; json.loads("1")
os.path.join("a", "b") | os.fspath = lambda *a: 1; os.path.join("a", "b")
os.getcwd() | os.getcwd = lambda: 1 / 0; os.getcwd()
os.getpid() | setattr(os, "getpid", lambda: 1 / 0); os.getpid()
os.getenv("A") | os.__dict__["getenv"] = lambda a: 1 / 0; os.getenv("A")
os.path.exists("a") | type(os).__setattr__(os, "stat", lambda a: 1 / 0); os.path.exists("a")
random.random() | random.Random.random = lambda s: 1 / 0; random.uniform(1, 2)
copy.copy([1]) | copy._deepcopy_dispatch[list] = lambda *a: 1 / 0; copy.deepcopy([1])
isinstance(5, abc.ABC) | abc.ABC.register(int); isinstance(5, abc.ABC)
type("Fir", (), {}) | type("Fir", (), {"__subclasshook__": 1})
import itertools; next(itertools.count(1)) | import itertools; itertools.count("a")
Lamp.shape | Lamp.__name__ = "b"
import warnings; warnings.warn("a") | import warnings as w; w.simplefilter("error"); w.warn("a")
import sys; sys.getrecursionlimit() | import sys; sys.settrace(lambda *a: 1 / 0)
"""

# The body of `mark` and the line in front of the change. The text of a row replaces the braces.
STEPS = {
    "raising": ("pass", "{}", RAISING),
    "received": ("pass", "quillonpaint.press({})", RECEIVED),
    "called": ("{}", "quillonpaint.press(mark)", CALLED),
    "handed": ("pass", "{}", HANDED),
    "expected": ("", "{}", EXPECTED),
    "operands": ("", "{}", OPERANDS),
    "placed": ("pass", "{}", PLACED),
}


def steps(test, place):
    """The table and both texts of each row, without a repeated text at the place that counts."""
    found = {}
    for table, (_, _, lines) in STEPS.items():
        for line in lines.strip().splitlines():
            texts = line.rsplit(" | ", 1)
            mark = known(test, texts[place])
            found.setdefault((table, texts[place]), pytest.param(table, *texts, marks=mark))
    return list(found.values())


@functools.cache
def bench(table, text):
    """Both snapshots of the bench with one step."""
    mark, step, _ = STEPS[table]
    body, line = BENCH.replace("MARK", mark.replace("{}", text, 1)), "hang()"
    if table in ("expected", "operands"):
        body = GATE
    if table == "expected":
        line = "with pytest.raises(ValueError): raise ValueError(hang())"
    body = body.replace("STEP", step.replace("{}", text, 1))
    test = f"import pytest\nfrom canvas import hang\ndef test_it():\n    {line}\n"
    return tuple(
        {"canvas.py": body.replace("CHANGE", n), "store.py": STORE, "test_canvas.py": test}
        for n in "12"
    )


@functools.cache
def stepped(table, text):
    """The record of the producer for the bench with this step, as JSON text, and its reason."""
    record, reason = proved(*bench(table, text), "test_canvas.py::test_it")
    return json.dumps(record), reason


@pytest.mark.parametrize(("table", "good", "bad"), steps("good step", 0))
def test_a_change_behind_a_good_step_is_confirmed(table, good, bad):
    text, reason = stepped(table, good)
    assert text != "null", reason
    assert ask(*bench(table, good), json.loads(text)) is None


@pytest.mark.parametrize(("table", "good", "bad"), steps("bad step", 1))
def test_a_change_behind_a_bad_step_is_refused(table, good, bad):
    """The claim about the good step fits word for word, because a step is one line."""
    record = json.loads(stepped(table, good)[0])
    base, head = bench(table, bad)
    record["base"]["source"], record["head"]["source"] = digest(base), digest(head)
    answer = ask(base, head, record)
    assert refused(answer) and "assumption" not in answer, answer


@pytest.mark.parametrize("line", TRUST.strip().splitlines())
def test_only_some_operations_need_trust(line):
    easy, hard = line.split(" | ")
    record = json.loads(stepped("raising", easy)[0])
    record["assumptions"] = [a for a in record["assumptions"] if a[0] != "opaque"]
    assert ask(*bench("raising", easy), record) is None
    base, head = bench("raising", hard)
    record["base"]["source"], record["head"]["source"] = digest(base), digest(head)
    assert "the assumption opaque" in ask(base, head, record)


# The same answer every time


@pytest.mark.parametrize("name", PROGRAMS)
def test_an_answer_does_not_change(name):
    base, head, _ = program(name)
    for one, two, record in ((base, head, claim(name)), forged(name)):
        before, files = json.dumps(record), json.dumps([one, two])
        answer = ask(one, two, record)
        assert ask(one, two, record) == answer
        assert ask(turned(one), turned(two), record) == answer
        assert (json.dumps(record), json.dumps([one, two])) == (before, files)


def answers(turn):
    """Every record and every answer about it, as plain data."""
    found = {}
    for name in PROGRAMS:
        text, reason = produced(name, turn=turn)
        found[name] = [text, reason, produced(name, 1, turn)[0]]
        if text is not None:
            for base, head, record in ((*program(name)[:2], claim(name)), forged(name)):
                pair = (turned(base), turned(head)) if turn else (base, head)
                found[name].append(ask(*pair, record))
    return found


FRESH = """
import json, sys
sys.path[:0] = sys.argv[1:3]
import test_reach_check
print(json.dumps(test_reach_check.answers(sys.argv[3] == "turned")))
"""


def test_a_new_process_gives_the_same_answers():
    """Another hash seed changes the order of every set."""
    found = []
    for seed, order in (("1", "straight"), ("2", "turned")):
        command = [sys.executable, "-W", "ignore", "-c", FRESH, ROOT, ROOT / "tests", order]
        env = os.environ | {"PYTHONHASHSEED": seed}
        done = subprocess.run(command, env=env, capture_output=True, text=True, check=False)
        assert done.returncode == 0, done.stderr
        found.append(json.loads(done.stdout))
    assert found[0] == found[1]
    assert found[0].keys() == PROGRAMS.keys()
