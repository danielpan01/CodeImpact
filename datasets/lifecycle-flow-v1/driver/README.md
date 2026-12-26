# Where a nested pytest request stops

The `pytest-json-v1` scenario is conditional. The seven captured Python files and
`tox.ini` in the [development snapshot](../../semantic-flow-v1/screen/sem_collection.json)
identify the intended runner and pytest11 declaration. They do **not** prove
which environment was installed, that autoload was enabled or that a hook
actually ran. The ordinary source-only view adds zero of these 38 definitions.

The [audited record](contract-v1.json) gives exact tagged URLs, SHA-256 over the
complete files read as data, inclusive line numbers, license identifiers and
license file pins. The reviewed scenario uses CPython 3.10.14, pytest 7.4.4,
pluggy 1.3.0, pytest-xdist 3.5.0, pytest-metadata 3.1.1 and flaky 3.8.1. The driver
checks the SHA-256 of this record against its implementation before emitting any
conditional addition. A missing or altered record, a different scenario or
unsupported source keeps the old selection. No external sources are loaded
during replay. A pinned scenario authenticates the review inputs only.

## What the proof covers

- [Fixture requests](../../../scripts/lifecycle_driver_requests.py) follow one
  visible conftest, its literal pytester declaration at line 5, the fixture DAG
  and one integer parameter axis. An ordinary testdir fixture supplies an
  isolated temporary directory. A returned local function is consumed only at
  an explicit call site. A request during setup ends the proof before the body.
  Generated test text remains opaque. A generated conftest must contain only
  inert declarations for later hooks. No file operations run in the analyzer.
- [Registration and delivery](../../../scripts/lifecycle_driver_contract.py)
  verify the installed target declaration in setup.py 31–35 and the option
  grammar. Assume a clean environment with those entry points installed and
  unblocked, normal assertion execution and successful prerequisite setup and
  file creation. The [pytest discovery contract](https://github.com/pytest-dev/pytest/blob/7.4.4/doc/en/how-to/writing_plugins.rst#L31-L61)
  explains how unblocked entry points are found. The exact version's
  [hooks](https://github.com/pytest-dev/pytest/blob/7.4.4/src/_pytest/hookspec.py#L81-L133)
  and [startup](https://github.com/pytest-dev/pytest/blob/7.4.4/src/_pytest/main.py#L258-L325)
  establish option registration and configuration before collection.
- The [pytester invocation](https://github.com/pytest-dev/pytest/blob/7.4.4/src/_pytest/pytester.py#L1110-L1225)
  enters a fresh in-process controller. With reporting enabled the source at
  plugin.py 379–388 / 393–402 selects the controller constructor. The
  [worker-specific config](https://github.com/pytest-dev/pytest-xdist/blob/v3.5.0/src/xdist/remote.py#L329-L355)
  gets `workerinput` separately. Requesting workers does not put this initial
  config on that path.
- In **both** revisions constructor line 118 delegates to the ordinary base
  initializer, then four field writes complete. Base line 123 is the next
  unchanged assignment. Head line 123 inserts a deselection counter there.
  This is an independently edited definition. No inserted statement is assigned
  to the older revision. The frozen narrative about a later summary call at
  217–218 / 232 stays unchanged. That call, registration of the newly
  constructed instance, collection, worker startup, test outcomes, report
  generation and session completion are outside this proof.

## Definition-level accounting

[Per-definition ledger](requests.json) shows only the first supported request
per row. The lists include explicit option overrides, source locations and
skip status. An enabled row on each side is an existential witness. No claim
is made about later requests or all parameterizations.

| Route | Conditional additions | Extra source assumptions |
| --- | ---: | --- |
| Direct testdir or its alias | 8 | Literal command options and supported file preparation |
| Returned closure | 25 | Fixture lines 113–122, literal defaults or explicit overrides, original captured testdir |
| During fixture setup | 5 | Tests request tests → json_data → make_json, conftest lines 92–99 |
| Without the controller scenario | 0 | Delivery and installation unresolved |

`test_bug_75` skips the zero-valued fixture row at base 615 / head 617.
The other rows request one and four workers. The proof ends before any worker
can collect the generated crash test. `test_create_no_report` requests
`--json-report-file=NONE`, which disables the output file only. The help
request and both runs without the enable flag keep the false default.
`test_report_item_deselected` stays directly selected. `test_bug_37` and
`test_direct_invocation` keep their existing constructor paths. No
classification was changed. Independent human review is pending.

The revision-local analysis limits include 32 files, 150,000 characters,
30,000 AST nodes, 64 candidate test definitions, eight fixture dependencies
and eight parameter rows, one closure invocation, eight statements per
prefix, 16 options of at most 128 printable ASCII characters each, 2,048
characters of generated conftest text, 32 constructor statements and
14 evidence steps. Unsupported input declines the addition. To replay the
controls from the repository root run
`.venv/bin/pytest --no-cov tests/test_lifecycle_driver.py`.
