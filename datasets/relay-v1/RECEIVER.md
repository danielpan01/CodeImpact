# Receiver and property study

## Reserved campaign

Predeclared before implementation. Use passive one-file programs as inert
source. Change an integer in a property getter. Vary two allocation sites,
one or two constructors, field replacement and aliasing, one parent, a
wrapper, getter, setter, receiver calls and arguments. Independently track
which object each template passes. Compare getter versus ordinary field
access. Open controls cover mutation, rebinding, dynamic lookup, unknown
control flow, monkeypatching, custom descriptors and other unsupported
effects. Refuse corrupted records.

Use positional calls in development. Reserve keyword forwarding with a
second wrapper hop (seed 73) until both implementations and the generator
are pinned. Deduplicate on paired syntax, excluding locations. Record all
differences with their reconstruction indices. A valid property dispatch
does not establish arrival at a particular expression inside the getter.
A closed local trace is insufficient for any withdrawal. No ranking or
membership changes are authorized by this study.

## Three observations per test

[Producer](../../scripts/relay_receiver.py) ·
[Independent implementation](../../scripts/relay_receiver_check.py) ·
[Controls](../../tests/test_relay_receiver.py)

Given the two original file maps and discovered test IDs, find changed
bilateral getter or setter declarations on top-level classes. The report
binds both source digests, both function ranges in UTF-8 bytes and the
declarative property role. Ambiguous owners, an absent counterpart or a
resource refusal cannot establish dispatch. The legacy queue and every
independent reason stay intact.

* **Attribute spelling.** Starting at uses of the property name on any
  receiver, walk back through syntactic references to top-level declarations.
  Report every test in that slice under `spelling`.
* **Owner spelling.** Start instead at references to the declaring class.
  Follow assignments, explicit import aliases and direct name references.
  Report results under `owners`. Both slices include references in inactive
  code and intentionally merge equal names in different files. Neither
  resolves all bindings or handles computed references. The checker starts
  at the test and traverses names in the opposite direction.
* **Local dispatch.** For a single passive module, follow the actual
  arguments of ordinary classes, functions and methods. Number each
  allocation, including multiple visits to a factory. Resolve inherited
  methods and properties independently of fields. A write to a setter can
  dispatch without calling the getter. Two aliases of one object observe a
  field replacement together, while another allocation retains its previous
  value. Boolean conditions can depend on bound arguments. Return values
  can carry a particular object through a wrapper. Record ordered allocation,
  field and dispatch sites per side. The checker rebuilds the class hierarchy
  from raw text, walks parent links during lookup and stores field values
  in a separate table indexed by allocation number. It reconstructs the
  full observation and checks types, order and missing or additional fields.

The state `closed` covers just that local function invocation under passive
module initialization and ordinary Python semantics. `accesses` names each
changed property dispatched in order. A different receiver in the same
wrapper can yield no matching dispatch. This says nothing about runner
startup, other edits, previous tests, or which expression inside the
property starts. Imports, custom descriptors, escaped callbacks, dynamic
attributes, nonliteral decisions, class mutation, special hooks, variadics
and unsupported state leave the local observation `open` and discard any
partial trace. An absent indexed test is `missing`. The source-only checker
shares the parser, specification and author with the producer, so agreement
cannot establish soundness on general Python.

Each side allows 64 files, 500,000 characters, 80,000 syntax nodes and 48
levels of syntax. The study accepts at most 16 paired properties and 256
tests with 160,000 aggregate distinct name and attribute uses. Local
execution requires at most 2,000 nodes, 16 active calls and 512 statement
and expression visits per test. No target source is loaded as code.

## EMA development result

[Captured source](../compass-fresh-v1/screen/compass_027.json) ·
[Earlier decisions](../compass-fresh-v1/first/compass_027.json) ·
[Diagnostic probe](../../scripts/relay_receiver_probe.py)

All 13 unchanged definitions have a transitive `beta` spelling on both
sides. Only `tests/test_ema_pytorch.py::test_readme_post_hoc_ema` has
a transitive `KarrasEMA` owner reference in its body. All 13 are outside
the single-module local model. The head also directly adds a test of
the changed class and imports it into the test module.

The source explains the distinction. Line numbers below refer to head.

* The post-hoc test constructs `PostHocEMA` at 39 with two sigma values
  and an update interval of one. Its loop calls `emas.update()` at 54.
  In `ema_pytorch/post_hoc_ema.py`, line 310 builds a list of
  `KarrasEMA` objects, 341–342 delegates to each, 180–191 checks the
  interval and calls the moving average update, and 231 reads the
  descriptor. This reaches the getter at base 137–138 and head 137–141
  assuming ordinary tensor setup, decorator delivery, nonfrozen state and
  successful earlier calls.
* In `ema_pytorch/ema_pytorch.py`, `EMA.__new__` at 70–74 can return
  `EMAPytree` for a non-module argument. These two owners store ordinary
  fields at 100 and `ema_pytree_pytorch.py` 73. The latter file aliases
  `EMATensor` to `EMAPytree` at 181. The six selected module-wrapper
  controls use the default factory at `ema_module_kwargs.py` 140 and
  its delegating update at 162. The remaining five selected controls
  use ordinary models, a tensor tree, the tensor alias or a nested copy.
  None of these constructor spellings alone proves what an external
  model, hook, copy operation or attribute lookup can do.

In the ordinary avoidance search, all 12 unchanged selections stop on
both first scripts when the callback scan inspects `forward_online` at
`ema_module_kwargs.py` 226. The offending attribute at 255 is
`self.ema_model.eval()`. The inherited rule checks the spelling `eval`
in the attribute set. It has no proof that this is the builtin. Neither
does it have a general guarantee that an arbitrary attribute with that
spelling is harmless.

A diagnostic world removed just that spelling from the returned attribute
set. All file bytes, callables, name loads, write and import sets remained
unchanged. Among the eleven extra picks the next stops were five untracked
callback calls, four loader exposures through callback state and two
unexplained type errors at `ema_pytorch.py` 72. The post-hoc path stopped
at its step limit. The diagnostic can never authorize an exclusion.

Every one of those twelve recommendations has independent safe-runner
and lifecycle configuration protections. The settings reader accepts
equal settings while the honored-settings obligation still names
`pythonpath`. Another collected test module is present. The additional
isolation guard rejects the activation or root configuration at base
`pyproject.toml`. There is no sealed bilateral avoidance and no complete
sibling isolation. The safe receiver arm therefore removes **zero** of
the eleven and makes no additions. A targeted proof would also need to
model the added import and new parameterized test, registration, model
callbacks and cross-file effects.

## Remaining Compass extras

* **Giticket.** The branch-name control exercises the callee of the
  changed updater. That edge cannot be reversed. The main control patches
  `update_commit_message` at head 174 before calling main at 182.
  Startup effects and an unsupported `setup.cfg` option remain open.
  Neither is a property edit.
* **SQLow.** Both schemas add a Boolean field. In the decorated-class
  test file, rename calls `get_by` at head 63–64 and asserts a record.
  The all test expects an earlier insert. The corresponding load sites
  in the implementation are 315 and 325, with the changed field branch
  at 61–62. Shared database contents and schema formation matter to
  the actual conversion. The other all test reads a changed test-module
  schema even if no rows reach the conversion. All three drafts warrant
  review and remain unchanged.
* **Python LSP Ruff.** The format control sets `formatEnabled` false.
  The executable control installs a temporary explicit path and patches
  process creation. A successful lookup can bypass the changed module
  command at head 512 even while entering `find_executable` at 499.
  Both have resolved evidence. The registered plugin, external workspace
  state and runner activation remain independent concerns.

## Replay

Run the following from the checkout root using CPython 3.12.

```sh
PYTHONHASHSEED=73 .venv/bin/python -m pytest --no-cov tests/test_relay_receiver.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_receiver_probe compass_027
PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_receiver_campaign
PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_receiver_campaign --holdout
```

The focused tests passed 55 cases. An initial deep expression demonstrated
that the independent syntax visitor could exhaust recursion while the
iterative producer accepted a claim. Both implementations now check
syntax depth before constructing references. A separate failing test
revealed that an explicit import alias hid the defining class from the
owner slice. Both directions now include `from ... import ... as ...`
bindings for this diagnostic.

[Generator](../../scripts/relay_receiver_campaign.py) ·
[Development and freeze](receiver-freeze.json) ·
[Reserved observation](receiver-holdout.json)

The development program and pin-writing replay agreed on all 3,240
paired programs. Each grammar crosses two independently chosen classes
(three choices each), override presence, branch value, six field or alias
edits, and fifteen consumers. Twelve consumers introduce hazards in one
or both revisions. A separate table of reference indices supplies the
expected receiver. Different argument forms and an extra hop separate the
reserved grammar. Cases are exhaustively enumerated. Seeds identify the
recording processes. Every syntax pair is deduplicated within its phase.
Each original result and a corrupted copy are independently checked.
The generator mutates target coordinates, source provenance, ordered
events, state or dispatch results. No generated count measures real
repository transfer.

| Phase | Unique pairs | Getter sides | Other dispatch or field sides | Open sides | Original reports verified | Corruptions rejected |
|---|---:|---:|---:|---:|---:|---:|
| Development | 3,240 | 1,296 | 1,584 | 3,600 | 3,240 | 3,240 |
| Reserved | 3,240 | 1,296 | 1,584 | 3,600 | 3,240 | 3,240 |

Both phases matched the independent expected receiver table with zero
recorded errors. The initial development recording used `--freeze`
after an exploratory development run. The first reserved recording used
`--record-holdout` after the pin check. Both recording modes require
exclusive file creation. The commands above verify the saved files.
