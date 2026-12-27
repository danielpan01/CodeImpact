# Prospective runner panel · source review

The [protocol](PROTOCOL.md) and [frame](frame.json) were locked before
fetching Git objects. `scripts.safescreen_study.PLAN` pins both digests.
The source reviewer was Codex. Every judgment is a draft pending
independent human review. No engine selections or scores informed this
screen. No target source was run, imported, installed or checked out.

## Search

The initial large live metadata requests returned HTTP 502. They supplied
no candidate records. The frame uses the earlier metadata-only catalogs,
excluding their actual source screens. From 645 small qualifying metadata
records, the first 256 in hash order gave 196 filename matches at the
same GitHub identity and tip. Of these, 25 had pytest.ini, 130 had
pyproject.toml without pytest.ini and 41 had setup.cfg alone among these
names. The frame contains the 25 ini projects and first 11 toml projects.
That is an intentional enrichment. It does not measure Python project
prevalence or broader transfer to projects without configuration.

All 36 exact tips were available. The [ledger](search.json) covers 1,318
first-parent revisions and 1,995 distinct bounded revisions including
side history. No shared revision with the earlier recorded screens or
another pin was found. GitHub identities, owner/name pairs and repository
basenames were also filtered. The retr0h/git-url-parse home page in old
package metadata was checked as an alias of coala/git-url-parse.
The 24 selected commit and tree IDs also had no matches in any earlier
CodeImpact dataset JSON. These
checks cannot rule out copies without shared history or older ancestry
outside the observed depth.

Of 1,135 consecutive changes, 642 had no target module edit, 187 had
another edit shape, 84 changed multiple modules, 80 lacked the required
license, 59 changed layout, seven exceeded the mechanical review limit
and five failed parsing. Of 71 leads, 35 were excluded at source review
or its stricter size cap and 30 were skipped because a project was
already represented or the panel was full. Six qualified, with no
numerical shortfall. The selection quota filled before the toml tier.
All six had a root pytest.ini in both revisions. There was no quota
for any particular option. The aggregate does not establish transfer
for individual options absent here.

## Controls

[Annotations](annotations.json) give every discovered head ID, both
available definition spans, the exact changed operation, one bilateral
reaching control and one independent bilateral bypass. Each linked case
contains complete supported Python snapshots, config and source data,
license text, attribution through retained notices, Git parents and
trees, source hashes and discovery. Ranges are one-based and inclusive.
The judgments describe a test under isolated invocation including its
own setup and required imports. They do not establish CI execution or
runtime failure.

| Case and receipt | Base → head | Affected | Unaffected | Uncertain | First distinction |
| --- | --- | ---: | ---: | ---: | --- |
| [safe_encode](safe_encode.json) | 8afea2162 → ce9a4aa57 | 14 | 1 | 0 | Proxy construction encodes before lock rejection. A duplicate target fails while still holding only a class factory. |
| [safe_color](safe_color.json) | f2b128496 → 4a0612391 | 1 | 16 | 0 | Explicit RGBA on RGB images reaches compositing. The fixture default None disables normalization. |
| [safe_urls](safe_urls.json) | f7af21d85 → f20ebe972 | 2 | 3 | 0 | A nonempty fixture reaches regex construction. Protocol-only methods avoid parse. An additional invalid-input loop reaches only in base. |
| [safe_wait](safe_wait.json) | 41ba9db5c → 9f7f2deb4 | 1 | 5 | 1 | An explicit await with a local queued event reaches the changed sleep. The separately started thread may observe a stop before entry. |
| [safe_user](safe_user.json) | 5b360440f → 91412b7a3 | 1 | 12 | 0 | A missing local user and patched provider select the concrete override. The base-method control stays in the stubs. |
| [safe_register](safe_register.json) | afe107503 → 2fbc6df4f | 6 | 2 | 0 | A common import registers Flask behavior before any example test body. The separately invoked Django module avoids it. |

All 65 definitions are unchanged. There are 25 affected, 39 unaffected,
one uncertain and zero unclassified. Keep the large shared import and
proxy clusters visible at project level. For safe_register, the supported
operation is registration itself. The five supplemental YAML and HTML
templates are untrusted text only. Browser links in templates are not
fetched. The other projects need no supplemental files. Framework and
dependency assumptions are explicit in each operation rationale. The
review does not confer those assumptions on the analyzer.

## Source-only replay

Run from the CodeImpact root with the project's Python environment.
The first command authenticates and counts the locked inventory. The
second prints both raw receipts and all source judgments for a single
case. It can be redirected to a local file for offline review.

```sh
.venv/bin/python -m scripts.safescreen_study
.venv/bin/python -m scripts.safescreen_study --review safe_wait
```

Optional `--mirrors /path/to/private/stores` also reconstructs the
mechanical ledger and selected captures from p001.git through p036.git,
bare stores at depth 41 in frame order. A separate
replay against all 36 stores matched the full mechanical ledger and all
six captures before sealing the input inventory. The source acquisition used
pinned SHA-1s, HTTPS only, redirects off, no tags, submodules, user Git
configuration or hooks, and Git object checks enabled. No mirrors are
needed for the ordinary offline replay. Legacy upstream string escapes
can produce Python syntax warnings during AST parsing.
