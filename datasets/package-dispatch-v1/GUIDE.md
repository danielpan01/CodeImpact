# Inspect an offline recommendation

From the repository root, with CodeImpact's development environment
already installed, run the comparison on the saved first result. It
checks the pinned bytes and both seals. It needs no network, upstream
checkout, package install, browser or running server.

```sh
make compare-package CASE=scope_persian CANDIDATE=exports BUDGET=3
make compare-package CASE=scope_persian TEST=tests/test_persian.py::TestEnglish.test_convert_english_chars
make compare-package CASE=scope_persian TEST=tests/test_persian.py::TestEnglish.test_decode_url
```

Each row shows the two ranks. A star means selected within the cutoff,
and a dash means absent from the order. A selection can use the last
available slot without changing any other rank. A single-test query also
prints the binding sites for each revision, even for the URL control.
Inspect traces at the same site with different inputs.

```sh
make compare-package CASE=scope_image CANDIDATE=registry TEST=tests/test_types.py::TestFileType.test_guess_avif
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_jxl
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_mp4
make compare-package CASE=scope_color CANDIDATE=formatter TEST=colorlog/tests/test_colorlog.py::TestLevelFormatter.test_level_formatter
make compare-package CASE=scope_color CANDIDATE=formatter TEST=colorlog/tests/test_example.py::test_example
make compare-package CASE=pkg_cucco REFERENCE=shipped FORMAT=json
```

* `REFERENCE` accepts `shipped`, `async`, `policy`, `transfer`, `http`
  and `scope` (default). The prior combined HTTP and scope results
  have those short names. `CANDIDATE` accepts `exports`, `registry`,
  `formatter` and `combined` (default).
* `POOL` is `unchanged` by default. Use `whole_head` for a direct edit.
  `BUDGET` accepts `1`, `3`, `5`, `10` and `all` (default). The pool
  is filtered before applying the cutoff.
* `TEST` takes the complete stable ID. With `FORMAT=json`, the
  `test` record includes the selected arm's proof, the full public
  bindings, any diagnostic or negative registry trace, and the
  evidence path with paired ranges. A diagnostic from another arm
  cannot grant a recommendation. `source_judgment` is case context.
  It applies only to the named source witnesses. `selected` records
  budget membership. The proof or inherited witness may exist even
  when the test falls beyond the cutoff.
* `change` compares picks at this cutoff. `removed` lists reference
  picks absent from the entire candidate order. `displaced` includes
  those removals and picks that fell below the cutoff. The per-cutoff
  precision flag is diagnostic. Use `BUDGET=all` for the release
  precision criterion. Read the comparison against scope to isolate
  new work. Use [compare-scope](../module-scope-v1/GUIDE.md) to trace
  a historical exclusion in the parent.

## Replay

```sh
make evaluate-package-dispatch
PYTHONHASHSEED=73 make evaluate-package-dispatch PACKAGE_FLAGS='--cold --reverse --verify-only'
.venv/bin/python -m scripts.package_screen
```

The default command reconstructs all new proofs from both snapshots,
verifies parent identities and regenerates two ignored outputs.
`reports/package-dispatch-v1.json` contains all cases, input digests,
orders, labels, evidence, totals and decision. For each recommendation
follow `evidence_edges` into the case's `edges` map. An entry stores
source, kind, target, base sites and head sites. A site stores the
inclusive caller start and end followed by the dependency start and
end. The new `added` paths also store file names. `public` records
package binding ranges, `registry` the ordered receiver traces and
`formatter` the setup traces.

`reports/package-dispatch-picks-v1.json` indexes `cases` by case ID,
pool and cutoff, with ten `scores` and 24 `comparisons` at every point.
Each score includes exact picks, classified denominators, unnecessary
picks, missed affected IDs, uncertainty, unclassified IDs and saturation.
For example, to inspect uncapped fresh misses after replay:

```sh
jq '.cases.pkg_cucco.unchanged.all.scores.combined' reports/package-dispatch-picks-v1.json
```

`--cold` also reruns the historical reference pipelines. `--reverse`
reverses both file maps without switching base and head. `--verify-only`
checks identical bytes without writing reports. The first receipts are
never targets of the replay. To repeat the resource diagnostic use an
otherwise idle host and direct `make benchmark-package` to a new file.
