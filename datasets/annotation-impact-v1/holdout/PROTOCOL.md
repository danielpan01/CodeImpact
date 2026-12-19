# Fresh annotation changes

Declared against `98abd786de41f91bbf88666d2a4a4bb03450bc49` after checking
prior repository names and GitHub refs only. No histories, candidate source,
recommendations or scores inspected. Search these small Python utilities and
typing libraries in order, using only bare Git objects. Never check them out,
import them, install their dependencies or execute upstream code.

| Repository | Branch | Tip |
| --- | --- | --- |
| hukkin/tomli-w | master | 1210bb6f5708a4dc084cc3deb4a3a3e3939f4d6d |
| termcolor/termcolor | main | 798e7f2b1108e32547ff9f4ee1582e796aee881f |
| pydantic/typing-inspection | main | 57d4318924a0e7e71742636be4521054e5e31767 |
| wolph/python-utils | develop | 2d4a6ac370ef464859bb586754448fd435f3bbc4 |
| adamchainz/blacken-docs | main | 894cf99adf1cc662305b29fab2986eca531610d9 |
| Kludex/python-multipart | main | ccae070e8b9cf2aeaa19c2c5f7b8ff1c8ffe3d66 |
| omnilib/aioitertools | main | 47a2068abc2c7e34bff1a188cb5ce66fa24d9404 |
| facelessuser/wcmatch | main | 88f7cae3a5a955b61f7e23119ac04ca6590be186 |

Start at the first first-parent revision at or before
2025-12-31T23:59:59Z by committer time. Walk consecutive first-parent pairs
newest first, at most 120 per repository. Keep **four changes**, at most
three per repository. Move on at the per-repository cap or root. Stop at
four or after the eighth repository. Record the exact shortage if exhausted.
A structural scan may batch the bounded prefix. Close manual review at
each stop and record only the inspected prefix. No replacement based on
benchmark results or candidate support.

* Require complete supported snapshots under the existing capture and
  analyzer limits, UTF-8 and AST-readable, one ordinary permissive
  MIT/BSD-3-Clause/Apache-2.0 root license, unambiguous discovery under
  test-files-v3 and 1–200 discovered tests per revision.
* Require a surviving, unique, undecorated synchronous top-level function
  outside test files, in the same path with the same name. Require AST
  equality after clearing only parameter and return annotations, including
  unchanged defaults, docstrings, type parameters and body. Require an
  actual AST difference before clearing. Reject overloads and competing
  bindings. Check annotation names and evaluation context in both versions.
* Require a discovered test with unchanged source lines including decorators
  that makes an ordinary call directly to that function in each version.
  Accept explicit imports, aliases, re-exports and qualified calls. Verify
  the binding and at least one reachable call from source under normal
  successful import and standard test delivery. Reject unresolved or
  replaced targets, unreachable calls, and consumers that only reflect
  on the function. Take the first qualifying (path, function, caller ID)
  lexically. Retain all annotation readers among the discovered tests,
  including calls to introspection APIs. Inspect each accepted pair for
  those consumers even when the focal caller does not inspect annotations.
* Allow other edits and independent import effects. Record these separately.
  Label the **full pair**. Affected means a direct test edit, a changed
  operation reached, or a changed binding or annotation observed. An ordinary
  invocation of unchanged executable code with inert metadata alone does
  not count. Record unresolved impact as uncertain. Assume successful imports,
  normal builtins and library bindings, standard isolated test delivery and
  no external instrumentation. These are source drafts, not runtime results.
* Before looking at any recommendations, freeze both revisions, raw commits,
  complete tree inventories, sources and hashes, licenses, changed targets,
  call ranges, exclusions, discovery and one rationale with exact ranges
  per head ID. Record any removed test separately. Independent review remains
  pending. Freeze the candidate separately without access to these cases.
