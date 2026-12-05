# Fixture-first cached-getter validation

This is a targeted source-reachability check. V8 and v9 are regression data. Compare CodeImpact d0b5182 (before the registration correction), a25aab22bd55a36c4ff16b8a789ea8d5bd020a53, and the existing one-hop changed-module selector. Use the original v9 analyzer settings. Keep every selected case and the first result.

## Search fixed before candidate inspection

Use public default-branch first-parent history through 2025-10-01 00:00 UTC. Search the following repositories in order. These packages provide environments, build metadata or request objects commonly constructed in pytest fixtures.

1. tox-dev/pyproject-api
2. tox-dev/python-discovery
3. pypa/twine
4. pypa/build
5. marshmallow-code/webargs
6. aio-libs/yarl
7. pallets/flask
8. pallets/werkzeug
9. pypa/virtualenv
10. tox-dev/tox
11. agronholm/anyio
12. tox-dev/platformdirs

Exclude repositories already in a labeled CodeImpact evaluation. An unsuccessful prior screen is eligible. At each cutoff tree, enumerate fixture bodies in supported source. Start with attribute reads on instances, including return/yield expressions and reads in another directly requested local fixture. Screen by the names of non-test production getters decorated with cached_property (including an explicitly imported alias), reify or under_cached_property. Manually resolve the receiver, registration and fixture consumption before admission. Exclude class accesses, patches, attribute stores, reads in a deferred callback, and external or ambiguous getter implementations. Work from these fixture sites backwards. In source path, fixture line, getter path and getter line order, inspect up to 24 distinct site/getter pairs per repository. For each, inspect up to 250 first-parent commits touching the getter file, newest first, without following renames. Stop on the first eligible change. Record visited repository tips, pair counts, history limits, inspected edits and exclusions. Read Git objects as data only.

Require a functional edit inside an existing cached getter with its binding preserved on both sides. The same unchanged fixture must read the getter on a source-identifiable instance during setup in both revisions. Require an unchanged discovered test consuming that fixture and an unchanged bypass control. Verify any companion edits independently. Require a supported permissive license, pinned interpreter metadata and complete supported snapshots within CodeImpact's normal resource limits. No replacement on the basis of recommendations.

## Labels and replay

Freeze the first eight unchanged discovered consumers of the fixture, in stable-ID order, and up to eight unchanged non-consumers in the same test modules (then other modules, in stable-ID order). Check each definition for alternate paths including autouse fixtures and other edits. A positive needs a real setup read and dependency on the changed behavior. An unaffected control needs a source-backed bypass. Mark unresolved behavior uncertain. Freeze the exact IDs, source spans, rationales, pins, provenance and engine identity before measurement. Publish the full discovered count separately from this purposive denominator. Validate recommendation evidence against both complete snapshots before restricting metrics to the frozen slice. Record exact selected IDs, recovered affected tests, newly selected unaffected tests, newly missed tests and uncertain outcomes. A zero-case search has no recall denominator. Synthetic checks remain outside this sample.

## Second search budget

The first twelve cutoff trees produced two name matches, both on wheel objects rather than the zipapp resource that owns the cached getter. Before any fresh predictions, extend the same fixture-first rules and cutoff once, to these repositories in order: pdm-project/pdm-backend, pdm-project/pdm, python-poetry/poetry-core, python-poetry/poetry, requests-cache/requests-cache, requests-cache/aiohttp-client-cache, python-semantic-release/python-semantic-release, py-pdf/pypdf. Package managers expose project and environment objects to fixtures, and cache libraries expose request or backend objects. Keep the same 24-pair and 250-file-revision limits and stop at the first eligible change or the end of this list. Historical modules may have moved. Trace the binding at the edit itself before freezing a case.

## PDM scope clarification before predictions

A required usefixtures mark counts as consuming fixture setup. Record this as a distinct side-effect fixture stratum. It does not establish coverage of direct parameter injection or fixture-only dependencies. At the first PDM pin with the matching getter edit, six tests require the marked setup. All eight ordinary same-module comparison candidates also request the project fixture or exercise the CLI. Keep those eight by the original ordering. To supply genuine bypasses as well, walk unchanged top-level tests in untouched modules in stable-ID order, excluding parameterized, decorated and fixture-argument tests. Inspect each no-argument body and its module and include it, with its actual label, until four source-backed bypasses are found. Publish all inspected extra controls. Draft labels concern source reachability on the pinned normal configuration. Distinguish the newly executed filesystem probe from actually finding a legacy file. State plugin, external process and companion-edit limitations explicitly.
