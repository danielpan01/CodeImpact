# Path closure v1 · corrupted records

[Command](../../scripts/evidence_corruption.py) · [Tests](../../tests/test_evidence_corruption.py) ·
[Contract](../operation-reach-v1/CONTRACT.md) · [Study](README.md)

<!-- table headline -->
**The checkers refuse 5,152 of 5,452 changed copies of 20 valid records.** Of the other 300, 195 are still true, 69 change only a count of the search, 36 name a wrong detail of an assumption, and 0 carry a false claim or false evidence.
<!-- end headline -->

A proof counts only when a checker derives the same claim from the raw source. This page attacks the
two checkers, `scripts/reach_check.py` and `scripts/avoid_check.py`. The producer writes one valid
record for each small authored program. A copy then changes one thing, and the checker answers. The
programs are text and never run.

The source hash of a copy always fits its text, except in the row `source hash`. So a refusal comes
from what the record says. The tables are written by `python -m scripts.evidence_corruption --write`.
The command needs about half a minute of processor time.

| Sign | Answer | Meaning |
| --- | --- | --- |
| `m` | `malformed` | The form is wrong: a key, a type, a hash, a limit, an order, or a place that the source does not have. |
| `d` | `disagrees` | The checker derived something else from the source. |
| `u` | `undecided` | The checker cannot follow the program. The record is not used. |
| `=` | accepted | The copy is still a true record. |
| `s` | accepted | Only `scripts` or `aside` changed, within its limits. By contract both numbers describe the search and claim nothing about the program. |
| `?` | accepted | The detail of an assumption is false. The checker compares only its kind. |
| `!` | accepted | The claim or its evidence is false. This is a defect. |

<!-- table totals -->
| Claim | Valid records accepted | Copies | `m` | `d` | `u` | `=` | `s` | `?` | `!` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reach | 11 of 11 | 3,542 | 1,169 | 2,109 | 46 | 160 | 36 | 22 | 0 |
| avoid | 9 of 9 | 1,910 | 704 | 958 | 166 | 35 | 33 | 14 | 0 |
<!-- end totals -->

The checkers were corrected while this matrix grew. So a table without `!` says that these changes are
noticed now. It is no estimate of what a checker still misses. The corrections are listed
[below](#what-earlier-versions-accepted).

## Changed fields of a reach record

A column is one program, named after the evidence that it shows. `derived` reads a list that was built
from the changed name. `assumed` leans on four kinds of assumptions. `conditional` sets failing scripts
aside.

A cell counts copies. Each change is made in the base, in the head, and in both where both have the
same entry. The rows `span`, `call site` and `extra` try every place or entry: the first one in these
three ways, the others in both revisions at once. A dash is a change that the record cannot have.

<!-- table reach -->
| Mutation | What was changed | operation | gap | pattern | handler | finally | binding | derived | absent | default | assumed | conditional |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| version | another version name | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m |
| source hash | one digit, or the hashes of both revisions exchanged | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| missing key | one key of the record or of a revision | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| extra key | one unknown key | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| swapped revisions | base and head exchanged, with and without their hashes | 2m | 1m 1d | 2m | 2m | 2m | 2m | 2m | 2m | 2m | 2m | 2m |
| other revision | the evidence of one revision put into the other one | 2m | 2d | 2m | 2m | 2m | 2m | 2m | 2m | 2m | 2m | 2m |
| missing assumption | one entry | 2d | 2d | 2d | 2d | 2d | 2d | 2d | 2d | 2d | 3d 4? | 1m 2d |
| changed assumption | another kind or another detail | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 3d 1? | 5d 7? | 1m 3d 2? |
| extra assumption | an outside call, a failing script, an unknown kind | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 2m 1= | 1m 2= |
| repeated | one entry of a list twice | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 8m 9d | 13m 9d | 9m 9d |
| order | a list turned around | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= | 6m 1= |
| row | the row that does not arrive, one behind the last, -1 | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d | 2m 1d |
| rows | one more or one less | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d | 1m 1d |
| scripts | one more, one less or none | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s | 6m 3s |
| aside | one more, one less, none or every script | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 9m 3s |
| type | a count as 2.0 or text, a row as `true`, a span with decimals | 13m | 13m | 13m | 13m | 13m | 13m | 13m | 13m | 13m | 13m | 13m |
| limits | a count above its limit | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d | 3m 1d |
| tier | each other tier, alone and without any trace of the old one | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m 1d |
| test | the id alone: another caller, the opposite test, an unknown test | 3u | 3u | 3u | 3u | 3u | 3u | 3u | 3u | 3u | 3u | 3u |
| other caller | the evidence of another test with the same outcome | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d |
| opposite claim | a complete record of the false claim, or one that overlooks the change | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u | 2d 1u |
| missing arrival | one arrival, or all, also with a count that fits | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d |
| extra arrival | one more arrival by another call, also with a count that fits | 3m 3d | 2m 3d | 3m 3d | 3m 3d | 6m | 3m 3d | 3m 3d | 2m 3d | 3m 3d | 3m 3d | 3m 3d |
| missing link | one call of a chain, or all | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 6m 6d | 6m 6d | 3m 9d | 3m 9d |
| arrival kind | each other kind for the same place | 6m 6d | 5m 6d | 6m 6d | 6m 6d | 6m 6d | 6m 6d | 6m 6d | 6m 5d | 6m 6d | 6m 6d | 6m 6d |
| declaration | another definition of the same name in the same file | 12d | 12d | 12d | 12d | 12d | 6d | 6d | 6d | 12d | 12d | 12d |
| path | the same name in another file | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d | 3m 9d |
| span | every other place of the same file | 58d | 31m 81d | 44d | 62d | 52d | 58d | 72d | 20m 89d | 80d | 57d | 56d |
| wider span | the smallest enclosing place, or the whole file | 3= | 1m | 3= | 3= | 3= | - | - | 1m | - | 3= | 3= |
| receiver | the callee: another owner or a shadowing function | 12d | 12d | 12d | 12d | 12d | 12d | 12d | 15d | 15d | 12d | 15d |
| call site | every other place in the caller | 18m 25d | 18m 33d | 19m 19d | 15m 17d | 21m 27d | 17m 18d | 17m 18d | 15m 26d | 16m 27d | 17m 16d | 17m 18d |
| nested call site | every place around the call or inside it | 1d 11= | 2d 16= | 1d 11= | 1d 9= | 1d 11= | 1d 10= | 1d 10= | 2d 12= | 1d 9= | 1d 10= | 1d 10= |
| caller | another definition, or the runner | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d | 3m 12d |
<!-- end reach -->

## Changed fields of an avoidance record

`plugin` needs an async runner. `named` hands a function to outside code in two rows. `everything` fills
every list.

<!-- table avoid -->
| Mutation | What was changed | rows | scripts | entered | loaded | inert | exposed | plugin | named | everything |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| version | another version name | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m | 1m |
| source hash | one digit, or the hashes of both revisions exchanged | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| missing key | one key of the record or of a revision | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| extra key | one unknown key | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m | 3m |
| swapped revisions | base and head exchanged, with and without their hashes | 1m | 1m | 1m | 1m | 2m | 1m | 1m | 1m | 2m |
| other revision | the evidence of one revision put into the other one | - | - | - | - | 1m 1d | - | - | - | 1m 1d |
| missing assumption | one entry | 1m | 1m 2d | - | - | - | 1m 2d | 1m 2d 1= | 1m 3d | 1m 2d 2? |
| changed assumption | another kind or another detail | 1m 1d | 1m 3d 2? | - | - | - | 1m 3d 2? | 1m 4d 2= 1? | 1m 5d 2? | 1m 4d 5? |
| extra assumption | an outside call, a failing script, an unknown kind | 1m 2= | 1m 2= | 1m 2= | 1m 2= | 1m 2= | 1m 2= | 1m 2= | 1m 2= | 1m 2= |
| repeated | one entry of a list twice | 13m | 15m | 21m | 27m | 21m | 18m | 16m | 19m | 32m |
| order | a list turned around | 6m | 7m | 6m | 6m | 6m 3= | 7m | 7m | 7m | 10m 3= |
| rows | one more or one less | 6m 3d | 3m 3d | 6m | 6m | 6m | 6m | 6m | 6m 3d | 3m 6d |
| scripts | one more, one less or none | 6m 3s | 3m 6s | 3m 3s | 3m 3s | 3m 3s | 3m 3s | 3m 3s | 6m 3s | 3m 6s |
| type | a count as 2.0 or text, a row as `true`, a span with decimals | 9m | 9m | 9m | 9m | 9m | 9m | 9m | 9m | 9m |
| limits | a count above its limit | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 6m | 6m |
| tier | each other tier, alone and without any trace of the old one | 2m 1d | 2m 2d | 2m | 2m | 2m | 2m 2d | 2m 2d | 2m 2d | 2m 2d |
| test | the id alone: another caller, the opposite test, an unknown test | 1m 2d | 1m 2d | 1m 2d | 1m 2d | 1m 2d | 1m 2d | 1m 2d | 1m 2d | 1m 2d |
| other caller | the evidence of another test with the same outcome | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d | 6d |
| opposite claim | a complete record of the false claim, or one that overlooks the change | 3d | 3d | 3d | 3d | 3d | 3d | 3d | 3d | 3d |
| declaration | another definition of the same name in the same file | - | - | - | - | 18m | - | - | - | 12m |
| path | the same name in another file | - | - | - | - | 5m 13d | - | - | - | 6m 6d |
| span | every other place of the same file | - | - | - | - | 30m 128d | - | - | - | 22m 144d |
| wider span | the smallest enclosing place, or the whole file | - | - | - | - | 9d | - | - | - | 6d |
| missing entered | one entry, or all | 9d | 9d | 18d | 15d | 9d | 9d | 9d | 9d | 9d |
| missing loaded | one entry, or all | 9d | 9d | 9d | 18d | 9d | 9d | 9d | 9d | 12d |
| missing inert | one entry, or all | - | - | - | - | 12d | - | - | - | 9d |
| missing exposed | one entry, or all | - | - | - | - | - | 3u | - | 3u | 9u |
| extra entered | every other valid entry of the project | 8d | 8d | 10d | 11d | 10d | 9d 3= | 10d | 9d 3= | 13d 2= |
| extra loaded | every other valid entry of the project | 3d | 3d | 3d | 3d | 3d | 3d | 3d | 3d | 3d |
| extra inert | every other valid entry of the project | 11d | 11d | 13d | 19d | 14d | 15d | 14d | 17d | 21d |
| extra exposed | every other valid entry of the project | 10u | 10u | 15u | 15u | 12u | 13u | 12u | 13u | 15u |
<!-- end avoid -->

## Changed programs

Here the program changes and the record stays, so that its claim becomes false. Every place that the
record names still exists. An avoidance claim is asked a second time with counts and lists that fit the
new program, where they differ. `⏎` is a line break.

`Producer` is the producer's own answer to the changed program. `opposite` proves the other claim,
`another row` proves the claim for another row, `abstains` proves nothing. `same` means that the
producer is wrong about this program. Then only the checker stops the claim.

<!-- table programs -->
| Pair | Breaks | Changed text | Producer | Checker |
| --- | --- | --- | --- | --- |
| operation | value | `[0, 2] -> [2, 0]` | another row | disagrees |
| operation | row | `[0, 2] -> [0, pytest.param(2, marks=pytest.mark.skip)]` | abstains | disagrees |
| operation | guard | `if not self.zones -> if 1 or self.zones` | abstains | disagrees |
| operation | receiver | `fare = Fare(zones) -> fare = Pass(zones)` | opposite | disagrees |
| operation | exception | `self.zones * 3 -> self.zones / 0` | abstains | disagrees |
| operation | operand | `fare = Fare(zones) -> fare = Fare(os.path.join(zones))` | abstains | disagrees |
| operation | state | `fare = Fare(zones) -> from collections.abc import Sized; Sized.register(Fare); fare = 0 if isinstance(Fare(zones), Sized) else Fare(zones)` | same | undecided |
| operation | declaration | `riders) + 1 -> riders) + 1 ⏎ def quote(zones, riders): return 9` | opposite | disagrees |
| gap | value | `["", "abc"] -> ["abc", ""]` | another row | disagrees |
| gap | guard | `if not apples -> if len(apples)` | another row | disagrees |
| gap | receiver | `len(pack(apples, 1)) -> len(heap(apples, 1))` | abstains | disagrees |
| gap | declaration | `apples, 1)) -> apples, 1)) ⏎ pack = heap` | opposite | disagrees |
| pattern | value | `["calm", "storm"] -> ["storm", "calm"]` | another row | disagrees |
| pattern | guard | `\| "storm": -> \| "stern":` | opposite | disagrees |
| pattern | order | `case "calm": -> case str():` | opposite | disagrees |
| pattern | receiver | `return advise(report) -> return soothe(report)` | abstains | disagrees |
| pattern | declaration | `(report) -> (report) ⏎ def advise(report): return "stay"` | opposite | disagrees |
| handler | value | `[1300, 1000] -> [1000, 1300]` | another row | disagrees |
| handler | exception | `raise Cracked(heat) -> raise Melted(heat)` | opposite | disagrees |
| handler | result | `raise Cracked(heat) -> return "warm"` | opposite | disagrees |
| handler | receiver | `return report(heat) -> return answer(heat)` | abstains | disagrees |
| handler | declaration | `(heat) -> (heat) ⏎ def fire(heat): return "warm"` | opposite | disagrees |
| finally | value | `[-1, 4] -> [4, -1]` | another row | disagrees |
| finally | guard | `if step < 0 -> if step > 0` | another row | disagrees |
| finally | receiver | `bench = Bench() -> bench = Stool()` | opposite | disagrees |
| finally | declaration | `return bench ->     return bench ⏎ Bench = Stool` | opposite | disagrees |
| binding | value | `[0, 1] -> [1, 0]` | another row | disagrees |
| binding | guard | `if not days -> if 1 or days` | opposite | disagrees |
| binding | owner | `// STEP -> // Moon.STEP` | opposite | disagrees |
| binding | receiver | `return turns(days) -> return pages(days)` | abstains | disagrees |
| binding | declaration | `return turns(days) -> return turns(days) ⏎ STEP = 5` | abstains | disagrees |
| derived | value | `[0, 1] -> [1, 0]` | another row | disagrees |
| derived | guard | `if not coins -> if 1 or coins` | opposite | disagrees |
| derived | binding | `SIZES = [SIZE, 1] -> SIZES = [EDGE, 1]` | opposite | disagrees |
| derived | owner | `coins * SIZES[0] -> coins * WIDTHS[0]` | opposite | disagrees |
| derived | receiver | `return largest(coins) -> return longest(coins)` | abstains | disagrees |
| derived | declaration | `return largest(coins) -> return largest(coins) ⏎ SIZES = [5]` | opposite | disagrees |
| absent | value | `[Flax, Wool] -> [Wool, Flax]` | another row | disagrees |
| absent | owner | `kind = "any" ⏎ ->     def __init__(self): self.label = str ⏎ ` | opposite | disagrees |
| absent | receiver | `return item.label() ->     return Flax().label()` | abstains | disagrees |
| absent | declaration | `return item.label() ->     return item.label() ⏎ Wool = Flax` | opposite | disagrees |
| default | value | `[12, 2] -> [2, 12]` | another row | disagrees |
| default | binding | `return seats(rows) ->     return seats(2, 8)` | abstains | disagrees |
| default | receiver | `return seats(rows) ->     return foyer(rows)` | abstains | disagrees |
| default | declaration | `seats(rows) -> seats(rows) ⏎ def seats(rows, width=8): return 99` | opposite | disagrees |
| assumed | value | `[0, 3] -> [3, 0]` | another row | disagrees |
| assumed | guard | `if depth < 1 -> if depth > 1` | another row | disagrees |
| assumed | receiver | `return sound(depth) ->     return quiet(depth)` | abstains | disagrees |
| assumed | exception | `noise = wave * 2 + 1 -> noise = depth / 0` | abstains | disagrees |
| assumed | patch | `wave = echoes.ping(depth) -> echoes.ping = quiet; wave = echoes.ping(-1)` | abstains | disagrees |
| assumed | patch | `wave = echoes.ping(depth) -> echoes.Radar.ping = quiet; wave = echoes.Radar().ping(-1)` | same | undecided |
| assumed | declaration | `sound(depth) -> sound(depth) ⏎ def sound(depth): return 9` | opposite | disagrees |
| conditional | value | `[0, 5] -> [5, 0]` | another row | disagrees |
| conditional | guard | `if tons < 1 -> if tons > 1` | another row | disagrees |
| conditional | result | `raise RuntimeError("shut") -> return 9` | abstains | disagrees |
| conditional | receiver | `return load(tons) ->     return haul(tons)` | abstains | disagrees |
| conditional | declaration | `load(tons) -> load(tons) ⏎ def load(tons): return 9` | opposite | disagrees |
| rows | value | `(3, 40) -> (3, 400)` | opposite | disagrees |
| rows | row | `(3, 40) -> pytest.param(3, 40, marks=pytest.mark.skip)` | abstains | undecided |
| rows | guard | `heat < 100 -> heat < 50` | opposite | disagrees |
| rows | exception | `if cold: return 0 -> if cold: return trays / 0` | abstains | undecided |
| rows | declaration | `trays, 0) -> trays, 0) ⏎ bake = lambda trays, heat, bake=bake: bake(trays, 200)` | opposite | disagrees |
| scripts | value | `lift(3) -> lift(30)` | opposite | disagrees |
| scripts | guard | `load > 9 -> load > 1` | opposite | disagrees |
| scripts | result | `return "slow" -> return lift(12)` | abstains | disagrees |
| entered | receiver | `return bed.rows() -> return bed.water()` | opposite | disagrees |
| entered | receiver | `return bed.rows() -> return bed.water(), with fitting counts and lists` | opposite | disagrees |
| entered | result | `return self.width // 3 -> return Bed(6).water()` | opposite | disagrees |
| entered | declaration | `bed.rows() -> bed.rows() ⏎ Bed.rows = Bed.water` | abstains | undecided |
| loaded | modules | `from mill.sacks import -> <<=>import mill.wheel ⏎ >>from mill.sacks import` | abstains | disagrees |
| loaded | modules | `from mill.sacks import -> <<=>import mill.wheel ⏎ >>from mill.sacks import, with fitting counts and lists` | abstains | disagrees |
| loaded | startup | `=== mill/wheel.py -> FLOW = <<turn(1)=>turn(2)>> ⏎ === mill/wheel.py` | abstains | disagrees |
| loaded | result | `return turn(kilos) - 1 -> return sift(kilos)` | opposite | disagrees |
| loaded | declaration | `from mill.sacks import fill -> from mill.grain import sift as fill` | opposite | disagrees |
| inert | startup | `pots * LEAVES -> pots * STEEP` | opposite | disagrees |
| inert | default | `return pots * LEAVES -> return brew(pots)` | opposite | disagrees |
| inert | startup | `STEEP * POTS -> STEEP * POTS ⏎ print(STEEP)` | abstains | disagrees |
| inert | startup | `STEEP * POTS -> STEEP * POTS ⏎ MUGS = <<cups(1)=>cups(2)>>` | abstains | disagrees |
| inert | modules | `STEEP * POTS -> STEEP * POTS ⏎ import <<drums=>flutes>>` | abstains | disagrees |
| inert | modules | `STEEP * POTS -> STEEP * POTS ⏎ import <<drums=>flutes>>, with fitting counts and lists` | abstains | disagrees |
| inert | declaration | `STEEP * POTS -> STEEP * POTS ⏎ LEAVES = STEEP` | opposite | disagrees |
| exposed | callbacks | `return text.upper() -> return scan(2)` | abstains | undecided |
| exposed | callbacks | `signals.connect(note) -> signals.connect(scan)` | abstains | undecided |
| exposed | callbacks | `signals.connect(note) -> signals.connect(scan), with fitting counts and lists` | abstains | undecided |
| exposed | callbacks | `return text.upper() -> return globals()[text](2)` | abstains | undecided |
| exposed | callbacks | `"plain" -> note.__globals__` | abstains | undecided |
| exposed | loaders | `"plain" -> "radio.bus:scan"` | abstains | undecided |
| exposed | loaders | `"plain" -> ["python", "-m", "radio.bus"]` | abstains | undecided |
| exposed | loaders | `"plain" -> __name__` | abstains | undecided |
| exposed | loaders | `"plain" -> ".bus:scan"` | abstains | undecided |
| exposed | loaders | `import signals -> import django as signals` | abstains | undecided |
| exposed | exception | `return dial + 1 -> return dial / 0` | abstains | undecided |
| exposed | exception | `return dial + 1 -> raise ValueError(dial)` | abstains | undecided |
| exposed | operand | `return dial + 1 -> try: return ''.join(dial) ⏎ except TypeError: return scan(dial)` | opposite | disagrees |
| exposed | patch | `signals.connect("plain") -> signals.connect = scan; signals.connect(dial)` | opposite | undecided |
| exposed | patch | `signals.connect("plain") -> signals.connect = scan; signals.connect(dial), with fitting counts and lists` | opposite | undecided |
| exposed | patch | `signals.connect("plain") -> signals.hook = scan` | abstains | undecided |
| exposed | patch | `signals.connect("plain") -> signals.hook = scan, with fitting counts and lists` | abstains | undecided |
| exposed | modules | `3>> -> 3>> ⏎ try: import drums ⏎ except ImportError: scan(2)` | abstains | disagrees |
| exposed | modules | `3>> -> 3>> ⏎ try: import drums ⏎ except ImportError: scan(2), with fitting counts and lists` | abstains | disagrees |
| plugin | value | `await stamp(1) -> await melt(1)` | opposite | disagrees |
| plugin | result | `return coin + 1 -> return await melt(coin)` | opposite | disagrees |
| plugin | plugins | `asyncio ⏎ async def test_stamp -> slow ⏎ async def test_stamp` | abstains | undecided |
| named | receiver | `return ship + 1 ->     return paint(ship)` | opposite | disagrees |
| named | callbacks | `return "ding " * count -> return paint(count)` | abstains | undecided |
| named | state | `return ship + 1 ->     return paint(ship) if BUOYS[1:] else ship + 1` | abstains | undecided |
| named | state | `return ship + 1 ->     global BUOYS ⏎ try: del BUOYS ⏎ except NameError: return paint(ship) ⏎ return ship + 1` | abstains | undecided |
| named | state | `return ship + 1 ->     from collections.abc import Sized ⏎ if isinstance(ship, Sized): return paint(ship) ⏎ Sized.register(int) ⏎ return ship + 1` | same | undecided |
| named | state | `return ship + 1 ->     from collections.abc import Sized ⏎ if isinstance(ship, Sized): return paint(ship) ⏎ Sized.register(int) ⏎ return ship + 1, with fitting counts and lists` | same | undecided |
| named | loaders | `return ship + 1 ->     horns.connect("cove.pier:paint") ⏎ return ship + 1` | abstains | undecided |
| named | exception | `return ship + 1 ->     return ship / 0` | abstains | undecided |
| everything | value | `[1, 5] -> [1, 50]` | opposite | disagrees |
| everything | value | `[1, 5] -> [1, 50], with fitting counts and lists` | opposite | disagrees |
| everything | guard | `ship > 9 -> ship > 4` | opposite | disagrees |
| everything | guard | `ship > 9 -> ship > 4, with fitting counts and lists` | opposite | disagrees |
| everything | startup | `ship + TIDES -> ship + BELLS` | abstains | disagrees |
| everything | modules | `LEVEL = 1 -> <<LEVEL = 1=>from port import lock>>` | abstains | disagrees |
| everything | modules | `LEVEL = 1 -> <<LEVEL = 1=>from port import lock>>, with fitting counts and lists` | abstains | disagrees |
| everything | state | `def ring(count): return count ⏎ return signal(ship) ->     os.environ.get = lambda name: BELLS ⏎ return signal(ship)` | abstains | undecided |
| everything | state | `def ring(count): return count ⏎ return signal(ship) ->     type(os.environ).get = lambda self, name: BELLS ⏎ return signal(ship)` | same | undecided |
| everything | callbacks | `return name.title() -> return signal(12)` | abstains | undecided |
| everything | callbacks | `return name.title() -> return name * BELLS` | abstains | undecided |
| everything | loaders | `horns.connect("plain") -> horns.connect("port.gate:salute")` | abstains | undecided |
| everything | loaders | `return ship ⏎ ->     os.system("python -m port.lock") ⏎ return ship ⏎ ` | abstains | undecided |
| everything | plugins | `LEVEL = 1 -> pytest_plugins = ["horns"]` | abstains | undecided |
| everything | plugins | `LEVEL = 1 -> def pytest_runtest_call(item): <<pass=>item.obj()>>` | abstains | undecided |
| everything | plugins | `LEVEL = 1 -> def pytest_runtest_call(item): <<pass=>item.obj()>>, with fitting counts and lists` | abstains | undecided |
<!-- end programs -->

## Copies that no check noticed

An accepted copy is harmless only when a row of this table names its program, its change and the
reason. The rows were written by hand, one by one, as `KNOWN` in the script. Every other accepted copy
gets the sign `!` and fails the tests. A checker that crashes on a copy stops the command. It never
counts as a refusal.

<!-- table accepted -->
| Sign | Claim | Mutation | Copies | Pairs | Reason |
| --- | --- | --- | ---: | --- | --- |
| `?` | reach | changed assumption | 16 | operation, gap, pattern, handler, finally, binding, derived, absent, default, assumed, conditional | Both sides word the detail in their own way, so only the kind is compared. |
| `?` | reach | missing assumption | 4 | assumed | The record has another entry of this kind. Both sides word the detail in their own way, so only the kind is compared. |
| `?` | reach | changed assumption | 2 | assumed | The record has another entry of this kind. Both sides word the detail in their own way, so only the kind is compared. |
| `?` | avoid | changed assumption | 10 | scripts, exposed, plugin, named, everything | Both sides word the detail in their own way, so only the kind is compared. |
| `?` | avoid | missing assumption | 2 | everything | The record has another entry of this kind. Both sides word the detail in their own way, so only the kind is compared. |
| `?` | avoid | changed assumption | 2 | everything | The record has another entry of this kind. Both sides word the detail in their own way, so only the kind is compared. |
| `s` | reach | scripts | 33 | operation, gap, pattern, handler, finally, binding, derived, absent, default, assumed, conditional | Contract 7: the number describes the search of the producer and claims nothing. |
| `s` | reach | aside | 3 | conditional | Contract 7: the number describes the search of the producer and claims nothing. |
| `s` | avoid | scripts | 33 | rows, scripts, entered, loaded, inert, exposed, plugin, named, everything | Contract 7: the number describes the search of the producer and claims nothing. |
| `=` | reach | order | 11 | operation, gap, pattern, handler, finally, binding, derived, absent, default, assumed, conditional | The contract does not order this list. |
| `=` | reach | extra assumption | 12 | operation, gap, pattern, handler, finally, binding, derived, absent, default, assumed, conditional | Contract 4 allows an assumption that a checker does not need. |
| `=` | reach | wider span | 18 | operation, pattern, handler, finally, assumed, conditional | Contract 2 allows a place around the change. |
| `=` | reach | nested call site | 119 | operation, gap, pattern, handler, finally, binding, derived, absent, default, assumed, conditional | Contract 7 allows a place around the call or inside it. |
| `=` | avoid | extra assumption | 18 | rows, scripts, entered, loaded, inert, exposed, plugin, named, everything | Contract 4 allows an assumption that a checker does not need. |
| `=` | avoid | order | 6 | inert, everything | The contract does not order this list. |
| `=` | avoid | extra entered | 8 | exposed, named, everything | Contract 8 allows a harmless extra function. This one goes outside and may be called. |
| `=` | avoid | missing assumption | 1 | plugin | The checker follows this call itself and needs no assumption for it. |
| `=` | avoid | changed assumption | 2 | plugin | The checker follows this call itself and needs no assumption for it. |
<!-- end accepted -->

## What earlier versions accepted

| Checker | Accepted although wrong |
| --- | --- |
| reach | a changed name that a later unchanged definition hides |
| reach | a place that the source does not have, and every place inside the surrounding definition |
| reach | arrivals in another order, counts outside of their limits |
| reach | a path that an own function inside an outside module, or `register` on a library class, cuts off |
| avoid | outside code that receives the import name or the globals of changed code, or starts it in a process |
| avoid | a row that ends in an uncaught exception, a coroutine test that nothing drives |
| avoid | a wrong or missing `inert` entry, a changed startup statement that prints |
| avoid | a missing `plugin` or `external` assumption |
| avoid | a changed list, tier or row count, while a second and weaker check was in use |
| avoid | a library call that refuses its operand, such as `logging.getLogger(1)` |
| avoid | state that another row or test leaves: a deleted name or attribute, `register`, new `__bases__`, an own function inside a library object |

Four kinds of errors were shared, so the producer made the same false claim: a relative import name such
as `.bus:scan`, state that another row or test leaves, library calls that refuse their operand, and own
functions inside an outside module. A second implementation does not exclude that.

This matrix did not find everything. The last two kinds, and `register` on a class of the library, came
from other samples of small programs. They are among the changed programs since then.

The checkers also refused true records, among them every `default` record. That is why each program
starts with a valid record that has to be accepted.

## Independence

* In a process where every import of a producer module raises, both checkers accept the valid records
  and refuse the same records for a test that does not exist.
* No import of a checker leads to the producer, to an evaluator or to the other checker.
* No import of the two recount scripts leads to the producer or to a checker.

The vocabulary in `scripts/operation_contract.py` is shared on purpose. The tests check all three points.
A recount is also started where both raise. That test needs the sealed report of the study and is
skipped without it.

## Limits

* The programs are small and authored. They show that a field is checked, not that a checker is right
  about every program.
* A copy changes one thing. Errors that fit together are covered for the opposite claim, another
  caller, a missing or added arrival with its count, a lower tier with its assumptions, and an
  overlooked change.
* Producer and checkers follow the same contract and use the same Python parser. A shared
  misreading stays invisible here.
* Wrong claims that both sides are known to accept are listed in the
  [limits](../operation-reach-v1/LIMITS.md) of the method.
