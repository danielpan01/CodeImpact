# What an operation proof claims

This contract is the only thing the producer and the checkers share, together with the vocabulary in
`scripts/operation_contract.py`. A checker is a second implementation. It parses the raw base and head text again,
does its own alignment, name resolution, binding and evaluation, and compares its own result with the record. It
accepts a record only when it reaches the same claim by itself. When it cannot decide, it rejects, and the record is
not used. Neither side may read the other's code.

The analyzed text is inert. Nothing in it is imported or executed.

## 1. Inputs and identities

* A *snapshot* maps a repository path to source text. A *case* is a base and a head snapshot. Only `.py` paths are
  parsed. A snapshot that does not parse supports no claim.
* A *test definition* is `path::name` or `path::Class.name`. The runner is pytest with its default naming rules,
  which also collects `unittest.TestCase` classes.
* A *symbol* is `path::qualified.name`. A module level statement has `path::<module>`, a statement of a class body
  has the class, `path::Qualified.Class`. Nested definitions join their names with a dot, as in `outer.inner`. A
  lambda is `<lambda>`, joined in the same way when a function or class encloses it.
* A *span* is `[line, column, end line, end column]` with one-based lines and zero-based UTF-8 byte columns and an
  exclusive end, exactly as `ast` reports it. A gap has an empty span at the position where the other revision has
  an extra statement: the start of the next statement of the block, or the end of the last one.

## 2. Changed operations

Two definitions correspond when they have the same qualified name and kind in the same file and the name is bound
once in each namespace body. Statement lists of corresponding bodies are aligned in order. An aligned pair that
differs is narrowed to the smallest differing operand. An alignment pairs equal statements in their order and leaves
no equal pair out that could be added. Several alignments can do that, for example after two statements were
exchanged. Each of them is allowed, so a checker accepts a statement that at least one of them leaves unpaired. Only
the edited `case` of a `match` is a change, not the whole statement. Comments, whitespace, docstrings and pure
repositioning of definitions are not changes. The kinds:

| Kind | Reached when |
| --- | --- |
| `operation` | the differing expression or statement starts to evaluate |
| `gap` | control arrives at a place where the other revision has an extra statement, and that extra statement would run next |
| `binding` | code reads a module or class name whose definition differs (changed import, assignment, class header, decorator) |
| `absent` | an attribute or name lookup passes the class or module where only the other revision defines that name |
| `default` | a call omits an argument whose default value differs |

When only the operator, name, constant or keyword of an expression itself differs and all operands are equal, the
operation is reached once the operands are evaluated. Operands that evaluate earlier can still raise or stop first.
In `a and changed`, the operand `changed` is reached only when `a` is true. An operand, link, argument or item that
only one revision has makes the whole expression the changed operation. It is reached once all its equal parts are
evaluated, also when the last of them ends the expression by a short circuit. A short circuit that leaves an equal
part out does not reach it, because both revisions then do the same.

Both revisions of one edit share a *hunk*. Hunk names are opaque strings of the producer. A checker compares spans
and kinds with its own alignment. The reported span in one revision must contain, or lie inside, an operation that
differs by the checker's own alignment, and the two reported spans must belong to the same aligned pair of
definitions.

## 3. How a test runs

Python 3 semantics hold for everything in captured source. The minor release is undecided.

1. Collection initializes `conftest.py` files from the root down to the test folder, packages of the test folder
   that have `__init__.py` all the way, then the test module. Imports initialize a captured module once, parents
   first, with every module level statement in order. One standing assumption holds for every claim and is not
   listed in records: another collected test file leaves captured modules, classes and containers as it found them,
   so a test starts from the state that its own file and the `conftest.py` files above it produce. Fixtures of wider
   scope are followed, not assumed. A reach claim is about one row that runs by itself (`pytest path::test`), so
   what another row or sibling did before does not falsify it. An avoidance claim holds after any other row or
   sibling of the same file.
2. Paths follow POSIX rules in text. Other facts about the platform and the release are undecided. On the import
   path are the repository root, its `src`, `lib` and `python` folders, and for the test file and each loaded
   `conftest.py` the first folder above its packages. A dotted name that only one captured file can answer is also
   found below another folder. The import name decides about packages: a folder without `__init__.py` is a namespace
   package, a package initializes before its members, a loaded submodule becomes an attribute of its package, and a
   relative import from a module without a package raises `ImportError`. Two files for one name support no claim.
   That includes a package beside a module of the same name, a second file in a folder that holds other tests, and,
   once the project changes `sys.path`, a second file anywhere. One file under two import names supports no claim
   either. A name of the standard library is outside. An uncaptured distribution is outside, under the `dependency`
   assumption. A star import from outside can rebind every earlier name of its module. An import inside a `try`
   whose handler accepts a failed import (`ImportError`, `ModuleNotFoundError`, `Exception`, bare, or a name that
   may stand for one of them) has two outcomes for a complete path when it names an uncaptured distribution, or a
   standard module or name that some release since 3.8, some platform or some build lacks: the handler runs too. The
   answer for one name stays the same along a script. An arrival may lean on `dependency`. A module that is missing
   inside a captured package has no owner and supports no avoidance claim. An arrival may take it for an installed
   one, such as a compiled extension (`dependency`). The one exception for avoidance is a version module that a
   build writes (`_version`, `version`, `__version__`, `_scm_version`). It is outside, under `dependency`, and only
   binds constants.
3. A test class is collected when its name starts with `Test` and no project class in its method order defines
   `__init__`, or when it derives from `unittest.TestCase`. A subclass in the same module that inherits the
   definition is another owner, hence another row.
4. Rows are the product of owners, `parametrize` tables (function, class, module; `indirect`; `pytest.param`) and
   parameters of requested fixtures. A skipped row supports no claim. Neither does a coroutine test that nothing
   drives. A driver is a mark (`asyncio`, `anyio`, `trio`, `gen_test`, `asyncio_cooperative`), a fixture
   (`aiohttp_client`, `aiohttp_server`, `aiohttp_raw_server`, `aiohttp_unused_port`, `test_client`) or an outside
   base class with `Async` in its name. `xfail` and `unittest.expectedFailure` do not change what runs, except that
   `xfail(run=False)` skips the test. An uncaught exception then ends a complete path like any other end, and in an
   arrival proof such a script is not set aside.
5. Fixtures resolve from the class, the module, then the nearest `conftest.py`. A fixture that requests its own name
   gets the next outer definition. Autouse fixtures come first, wider scopes earlier. Code after the `yield` of a
   fixture runs at teardown. Documented built-in fixtures return outside values.
6. For `unittest`, `setUpModule`, `setUpClass`, `setUp`, the test, `tearDown`, cleanups, `tearDownClass` and
   `tearDownModule` run in that order. For pytest classes the `setup_*` and `teardown_*` functions do.

## 4. Undecided values and outside operations

A value that no captured source determines is *undecided*. Results of outside calls are undecided, except for
documented standard library operations on fully known operands. A branch on an undecided condition is followed both
ways. An outside call may raise. It may run any project function, method or object that outside code ever received,
directly or through a container, now or during any later outside operation, and it may change every mutable object
that it can reach that way, including names and attributes that such project code rebinds. An outside operation does
not itself rebind an attribute of a captured class, module or function (part of `external`).

An outside operation inside a handler can also read the exception being handled. Outside code and callbacks can also
read every value that the program stored in a class, module or container that they can reach. The project code
behind such an exception or value counts like received code, but it need not be listed under `exposed`.

An arrival cannot lean on the earlier content of an object that an outside call received. Its `external` assumption
adds only that no outside operation changes an object which an earlier one received. An operator between an outside
and a tracked value changes neither of them for an arrival (part of `external`).

An outside class may be another name of a built-in type, so a class test of a value with such a type against it is
undecided. For any other value an arrival may take the outside class to be a different one, also different from
`object` (part of `external`). A complete path follows both outcomes. An outside decorator on a class returns the
class that it received (part of `external`). `six.integer_types`, `six.string_types`, `six.text_type`, `six.PY2` and
`six.PY3` have their Python 3 values.

Inside an expected failure (`pytest.raises`, `assertRaises` and their relatives) the undecided operation may be the
one that fails. Both outcomes are followed, and a record lists the arrivals of both. Some outside calls are never
the one: `time.time`, `time.monotonic`, `time.perf_counter`, `datetime.datetime.now` and `utcnow`, `uuid.uuid*`,
`random.random` and `random.uniform`, `os.getcwd`, `os.getpid`, `os.getenv` and `os.environ.get`, the functions
`exists`, `isfile`, `isdir`, `join`, `dirname`, `basename`, `abspath`, `expanduser`, `normpath` and `splitext` of
`os.path`, everything in `threading` and `unittest.mock`, everything in `logging` except `config`, `handlers` and
`FileHandler`, everything in `warnings` except `warn` and `warn_explicit`, the constructors of `io.StringIO`,
`io.BytesIO`, `pathlib.Path` and `argparse.ArgumentParser`, and `print`, `str`, `repr`, `bool` and `type`. For an
arrival they return normally there too, as they do elsewhere (`external`, `opaque`). This holds only for known
operands and keywords that their documentation accepts. A listed call with others supports no claim. `warnings.warn`
can be the one only where a warning class is expected, a captured one included. An outside import supports no claim
inside an expected failure that `ImportError` or `ModuleNotFoundError` satisfies. Outside code that received nothing of
the project, neither a value nor a subclass of one of its classes, cannot raise an exception that only the project
defines.

No arrival leans on what only CPython does, such as the moment when a dropped generator runs its `finally`, or the
size hints that a container constructor asks for. A complete path has to hold with and without it.

An operation that would need more than this supports no claim. Reading `sys.modules` or replacing an instance's
`__dict__` supports no claim either.

`opaque` covers every operation on an undecided value, also when its type is documented, such as `random.random() <
0.5`. An identity test needs no assumption. Neither do `type`, `callable`, a truth test, a plain conversion to text
(`str`, `repr`, an f-string without a format code) and a class test against a known class, which never fail for an
undecided value (part of the assumption that brought the value in). A record may list an assumption that a checker
does not need. A missing one is an error.

An outside context manager may swallow an exception that leaves its body, so both outcomes are followed. Files and
locks do not. `typing.overload` keeps nothing of the function it receives. Reading a module's `__dict__` or a
function's `__globals__`, replacing a function's code object or `builtins.__import__` supports no claim.

Every proof lists the assumptions it leans on, as `[kind, detail]` pairs. The kinds and their meaning are in
`ASSUMPTIONS`. In a reach proof, an outside call before the arrival returns normally (`external`) and an operation
on an undecided value succeeds (`opaque`). An assertion on an undecided value before the arrival holds
(`assertion`). An avoidance proof follows both outcomes of such an operation or assertion, so it never needs
`opaque` or `assertion`. It lists `external` and `isolation` when outside operations run.

`baseline` means that some script ends in an uncaught exception before the arrival. The test would fail in that
script, so it is set aside, provided that at least one other script arrives. A reach proof without a script that was
set aside is *confirmed*. With one it is *conditional*.

Some operations fail on some releases only, such as a name that a newer release removed or `asyncio.get_event_loop()`
in a plain test. When nothing around such an operation can take its error, the test passes only on a release where it
works. That shows the release and needs no entry. When a handler, `suppress()`, `raises()` or `hasattr` can take the
error, both outcomes are followed.

## 5. Reach claim

For the named row, in both revisions, every script either arrives at a changed operation or is set aside under
`baseline`, and at least one arrives. The scripts of both revisions must arrive at the same hunks. These are never
enough: importing a module, naming or resolving a function, entering the enclosing function, a matching test name,
or an expected exception. The following must be derived, not assumed: which definition a call resolves to, how
arguments bind, which exception object arrives at a handler, which handler accepts it, whether an earlier operand
short-circuits, and whether the arrival happens before the test can end.

A changed operation that runs only while a module or class initializes, before the test body, is not by itself a
reach claim. It becomes one only when the test later reads the changed binding, or a binding whose defining
statement read a changed binding or ran a changed operation during that initialization (`SIZES = [SIZE]`, the test
reads `SIZES`). The claim then has kind `binding`, names the symbol and span of the changed definition, and its
chain ends at the reader.

## 6. Avoidance claim

In both revisions, for every row and every script, the test, its setup and its teardown finish without touching a
changed operation, and at least one script per row finishes. A script may also end in an uncaught exception that a
`raise` or `assert` statement, an outside operation or an undecided value raised. An uncaught exception that only
follows from tracked values, such as a missing attribute or a wrong argument, supports no claim, because the test is
taken to pass. In addition every obligation holds:

| Obligation | Holds when |
| --- | --- |
| `paths` | every row and script was followed to its end within the limits, with no arrival and no unexplained uncaught exception (see above). Other rows and other tests of the file may have run before, so the test reads no state that one of them can leave behind |
| `startup` | every changed statement that runs while the used modules initialize only binds a name, and no code reached by the test reads that name; no changed statement has an effect, can fail, or calls anything except a standard library constructor that was followed to its end. Both revisions import the same outside modules and the same names from them. Only an undotted standard library module, a submodule that its parent loads anyway (`collections.abc`, `os.path`) and a documented name of a standard library module may differ, because their import only binds a name |
| `modules` | both revisions initialize the same captured modules, each name has one owner, and no used file exists in one revision only |
| `callbacks` | for every project definition that an outside operation receives, nothing it could enter contains a changed operation, reads a changed name or looks names up dynamically |
| `loaders` | no outside operation starts project code from a module name, path, command, entry point or process. A command of constant words that only reads version control data (such as `git describe`) starts none. A library that finds project code through settings or installed names (such as Django, Celery or Sphinx) fails this as soon as it is imported |
| `plugins` | no unknown plugin, changed `conftest.py` hook or changed runner extension takes part |
| `settings` | the runner configuration is captured in both revisions, supported and equal in every fact that matters |

In `startup`, an import statement whose names all have an equal import in the same block of the other revision is
not a change, provided that captured modules with startup effects initialize in the same order. An unchanged
statement that reads a changed name counts like a changed one, and the names it binds count as changed. It need not
be listed in the record.

An unknown is never a proof of absence. The *tier* states what the proof leans on:

* `closed`: nothing outside takes part, apart from documented standard library rules.
* `dependency`: outside distributions are imported, and none of their operations takes part in the run.
* `isolated`: outside operations run. The proof then also leans on `isolation`: an outside operation that received
  no project definition, name or path does not enter captured code by itself.

Other tests of the file can hand project code to outside code as well. A complete path has to count what they gave
to a registry of the standard library, such as a handler of a logger, a signal handler, a codec, `sys.stdout` or a
started thread. That an installed package keeps nothing which another test gave it is part of `isolation`.

The `settings` obligation is decided outside the record from the captured configuration.

## 7. Record

One JSON object per proof. Keys that do not apply are absent.

```json
{
  "version": "operation-reach-v1",
  "claim": "reach",
  "test": "tests/test_shop.py::TestCart.test_total",
  "tier": "confirmed",
  "row": 0,
  "rows": 3,
  "base": {
    "source": "sha256 of the canonical JSON of this snapshot",
    "arrivals": [
      {
        "kind": "operation",
        "symbol": "shop/cart.py::Cart.total",
        "span": [12, 15, 12, 31],
        "chain": [
          ["", [0, 0, 0, 0], "tests/test_shop.py::TestCart.test_total"],
          ["tests/test_shop.py::TestCart.test_total", [30, 8, 30, 24], "shop/cart.py::Cart.total"]
        ]
      }
    ],
    "scripts": 1,
    "aside": 0
  },
  "head": {},
  "assumptions": [["dependency", "attrs"]]
}
```

* `source` is the SHA-256 of `json.dumps(snapshot, sort_keys=True, ensure_ascii=False, separators=(",", ":"))` in
  UTF-8.
* `row` is a position in the collected rows and names the same position in both revisions. `rows` is the number of
  rows in the base revision. The head may have another number, as long as it has the named row.
* `arrivals` has one entry for every distinct arrival of the revision, in the order in which the scripts are
  explored (the true or first alternative first). `scripts` counts the scripts, `aside` those set aside. Both
  numbers describe the search of the implementation that wrote the record and are no claim about the program. A
  checker requires that `scripts` is at least 1 and within the limit, that `aside` is smaller, and that it is above
  0 exactly for the tier *conditional*.
* `chain` lists the active project functions from the outermost one to the one that holds the arrival, each as
  `[caller, span, callee]`. The span is the expression or statement in the caller that causes the call. It is not
  always a call expression: an operator, an attribute, a loop or a `with` statement can enter a method, and an
  outside function such as `sorted` can call a key function that it received. The span is the whole operation, and a
  checker accepts one that contains its own or lies inside it, with the same caller and callee. For a generator or a
  coroutine it is the call that created it. When the runner makes the call, the caller is `""` and the span is `[0,
  0, 0, 0]`. A checker must find each listed expression in the caller's source and must agree on the callee. For the
  kinds `binding`, `absent` and `default`, `symbol` and `span` name the changed definition, its missing place or the
  changed default, and the chain ends at the function that is running when it is read or omitted.
* An avoidance record has `"claim": "avoid"`, no `row`, and per revision `rows`, `scripts`, `entered` (sorted
  symbols of all project functions that were called), `loaded` (sorted paths of initialized modules) and `inert`
  (changed startup statements that ran, as `{"symbol", "span"}`), and `exposed` (sorted symbols of project
  definitions that an outside operation received). Its tier is one of `closed`, `dependency`, `isolated`. A
  coroutine or generator function that was called counts as entered, also when nobody drives it. A function given to
  `atexit.register` is exposed. One that a documented rule only stores and restores, such as the replacement of
  `mock.patch`, is not exposed, and it is entered only when the program calls it.

## 8. What a checker returns

`check(base, head, record) -> str | None`. `None` accepts. Otherwise a short text names the first disagreement and
starts with one of these words:

* `malformed`: a key, type, digest, order or span is wrong, or an unknown key is present.
* `disagrees`: the checker derived a different result. This is the important class.
* `undecided`: the checker cannot follow the program. The record is not used, but it is not refuted.

For a reach record the checker must derive by itself, in both revisions, that every script arrives or is set aside,
that its arrivals cover the listed ones, that the chain is right and that no needed assumption is missing from the
list. For an avoidance record it must derive every obligation except `settings` by itself, and its sets of entered
functions and initialized modules must equal the listed ones or be contained in them with every extra member shown
to be harmless.

A checker never repairs a record, never reads labels and never uses a repository, test name, file name or count as a
rule.
