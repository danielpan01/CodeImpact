# Why the first line reaches the edited dispatch

The [Cucco development pair](../package-dispatch-v1/screen/pkg_cucco.json)
changes how `Cucco.normalize` handles a failed attribute lookup.
[The earlier source review](../package-dispatch-v1/screen/TRACE.md#cucco)
identified two missed batch callers. For both, the first line is
sufficient. The proof establishes **entry into the protected operation**.
Whether the lookup succeeds, the handler runs or a test fails remains open.

## Follow the object and its defaults

Locations are inclusive and shared across the two revisions unless an
arrow marks a change. All paths below are relative to the captured tree.

1. The fixture at `tests/test_batch.py:62–67` constructs two distinct
   objects. Its `Config(debug=True, verbose=True)` supplies batch options.
   The separate `Cucco()` at 65 gets no configuration argument.
   `cucco/batch.py:70–71` stores both. When iteration supplies a line
   at 93, the call at 94 passes that line alone to the stored normalizer.
2. In `cucco/cucco.py:26–37`, the omitted parameter defaults to
   `None` at 28. Line 30 constructs the class imported at 12 and
   stores that instance in `self._config`. In `cucco/config.py:10–15`,
   the first of four literal strings is `replace_punctuation`. The
   class attribute at 32 binds that list. The constructor parameter
   at 35 defaults to `None`, so the override at 46–50 is inactive.
3. With one line argument, the rule override at `cucco/cucco.py:116`
   also defaults to `None`. The expression at 130 reads the class
   default through the stored configuration. The loop at 129–130
   advances the static generator defined at 64–82. On Python 3, line
   79 selects `str`. The first item at 81 yields the rule name and
   an empty keyword dictionary at 82.
4. Unpacking that pair enters the changed region at **131 → 131–134**.
   The first lookup and call expression occupies **131 → 132**.
   The head places it inside a new `try` block. A successful lookup
   still executes the protected operation. An edit confined to the
   body of a pre-existing handler would require separate evidence.

Calling an individual helper directly skips this loop. Scheduling a
watcher supplies no guaranteed line. Neither is grounds for extending
this proof. An earlier recommendation remains the caller's responsibility.

## Scope and checks

[The offline interpreter](../../scripts/batch_loop.py) accepts a source
pair and a stable method ID. The upstream stages establish fresh
construction with no arguments, receiver identity and a call with one
line. For each revision the interpreter reuses the package syntax index,
lexical binding audit and argument binder. It records the class, default
parameter sites, assignments, import, first item, parser consumption,
yield and edited region. The setup locations list helpers inspected for
interference. They do not describe a runtime trace. The check assumes
ordinary Python 3 imports, standard library behavior, successful setup
and an isolated fixture with no external mutation.

The accepted edit adds or removes a single `AttributeError` wrapper
around an otherwise identical first dispatch. The interpreter compares
the rest of the parsed module and requires identical other files.
Only a direct configuration import, a literal nonempty list and a
single ordered generator are supported. Unknown overrides, ambiguous
bindings, mutable aliases, class hooks, reflective replacement and
unsupported control flow withhold the proof. The empty result leaves
existing evidence untouched.

Limits are 32 files, 150,000 source characters and 20,000 syntax nodes
per revision, 64 literal rules, six setup helper visits and three levels
of helper traversal. Only the first yield is needed. No captured module,
rule, logger, file operation or watcher runs.

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_batch_loop.py`.
The [controls](../../tests/test_batch_loop.py) use both the pinned pair
and an independently authored package with different identifiers.
