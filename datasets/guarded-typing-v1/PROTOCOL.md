# Guarded typing transfer protocol

Declared on merged main `039d94b5c0588215b41a0ee3f020a76c6aafdd16`
after the historical replays and ref lookup, before this screen.
Humanize and Tomli are regressions. Exclude any previously measured
change, including controls. A history screen alone counts as unused.
Start with ten new pins, then reuse bare histories from the two
preceding searches. Read Git objects as data only.

Walk at most 200 consecutive first-parent pairs per pin, newest first
from the last revision through 2025-12-31T23:59:59Z. Keep the first
eligible pair per project, stopping at two projects or exhaustion.
Batching is allowed. Keep the decision prefix and review every lead
through the stop. Do not replace cases or extend the search after
measurement.

| Repository | Branch | Tip |
| --- | --- | --- |
| tkem/cachetools | master | e1d6511a04d61a819c61691965b5bbdc7511418c |
| pypa/readme_renderer | main | 148d75a1672c34253e9a327be9b06ed1bc70bbc2 |
| tox-dev/pyproject-fmt | main | 33b740b07329c1bfffaa2831e225b894eb61dccd |
| pypa/trove-classifiers | main | bc832553ebe6114e7682f09bc59bda6552da37cd |
| executablebooks/markdown-it-py | master | 08b742a244a729969f627d749039567b9f5789ed |
| pylast/pylast | main | 0380d35937351ddf00bb07a91d1891a24d0c96eb |
| hynek/argon2-cffi | main | 5faaa4c335704e1323754db03ff447825007d092 |
| pypa/virtualenv | main | 63129fe2c1a9afa0d84cca0aa991a803ff9d19ce |
| tox-dev/tox | main | 2e7c94380e759dd8f5fddf96890d1e46eea3ac38 |
| jaraco/path | main | 828c6919b9f0f48e61072be1cf104ec06d83e8e5 |
| tox-dev/platformdirs | main | 17cc55352f7b0392be5ef000e87e70afb51692fb |
| pallets/itsdangerous | main | 672971d66a2ef9f85151e53283113f33d642dabd |
| pypa/build | main | 08032d3deef6af44d9330509904b76b2a718a5b8 |
| python/importlib_resources | main | b829e91cc27dada1fbfa23cae91ed052a19af7eb |
| tox-dev/filelock | main | 4e5a605b47f55961a300ce40893a63a351187f63 |
| pytest-dev/pluggy | main | b282bc0d92e1eb51838d2e1d6d78609fc40ba598 |
| theskumar/python-dotenv | main | 4fbc6ff07215367ece731006855e732d1405992c |
| python-jsonschema/referencing | main | da335d1687ba6e8dbf58e4b76f1a70316b2d495a |
| aio-libs/yarl | master | b31610f21e985576a5a8197352096493477b6767 |
| aio-libs/multidict | master | d92366ad972db8c9ac37fc4df8c7f1374eb9cd1e |
| pypa/pyproject-hooks | main | 184c9f56a87ede1276a5b33f5024204adb792cd2 |
| tox-dev/pyproject-api | main | f11d1a6322ea92bcaa5629a49907260c3537d778 |
| python-hyper/hpack | master | 6aa8c0b2265f558f7184047aa09dcc573e625f82 |
| python-hyper/h2 | master | a837277995ed2a1b0f58ae52114762509a29cac8 |
| alexmojaki/stack_data | master | 4375c37f044eeed17ffa3609cf7905e7016623f4 |
| alexmojaki/executing | master | 17807a0a6c7e07fd03d896d9b20590bff9d63a65 |
| python-attrs/attrs | main | 89350d09c3756e115917cf5c472cdb1313a239fd |
| pypa/packaging | main | 6d717f61c220a9369ecfeb03a18e9d05d88ef8d0 |
| Hynek/structlog | main | 3403c4e52671e1945ba2cd354f5b69589c17ef38 |
| pallets/markupsafe | main | 4e111271b1494995708a9e878a10829b5e10c7ba |
| pallets/click | main | 656c391b60c93f2cb052967f7e9c66a8d678900d |
| gorakhargosh/watchdog | master | e927af476ba1784a66d2f2b099cd0a13bfa924b0 |
| python-hyper/hyperframe | master | 760d004d03bc8d8ae5ba09072aad77d7f3de0982 |
| python-poetry/tomlkit | master | cb9cb4c4a434463891592479e1c01cabe5d68e06 |
| pypa/installer | main | d8b9c446604811a3e3e3b2eec6d0223f51cd867a |
| agronholm/typeguard | main | 0322f447717ee11ca96b37ffb2d123847ef7ebe6 |
| pydantic/typing-inspection | main | 57d4318924a0e7e71742636be4521054e5e31767 |
| python-trio/outcome | main | 03ed6218b08001877745bb1a9e180c8c5cf7c903 |
| hynek/stamina | main | b811ef22b83cca2cb045c8e4e5b530a58ef96e69 |
| agronholm/cbor2 | master | 7c554276859a2a1f73e884a150a362899fb1b223 |
| agronholm/exceptiongroup | main | 509eafcb435c48f46fc3b6c620f61a682bc83429 |
| python-trio/sniffio | master | 6996e05d9b9debe32f42f709c8041e744f850478 |
| python-hyper/h11 | master | db194cfc436a6f803cc5f0640029f5453d025f0e |
| tinche/cattrs | main | 46be811135633aee3fc97cd8c171bccdd14c5a93 |

## Source criteria

* Require an unconditional standard typing import (including module
  aliases) moving into a top-level positive TYPE_CHECKING block, with
  a false literal or standard typing guard. Require future annotations
  on both sides and a surviving undecorated private top-level function
  with equal non-annotation AST and a postponed annotation referring to
  the moved origin on both sides. Allow unchanged annotation spelling,
  flat modules, package children and companion edits.
* In lexical path and function order, confirm the bindings and find an
  unchanged discovered test calling that function on each side. Include
  direct imports with aliases, direct module access and qualified calls.
  No re-export requirement. Review what the caller observes, including
  any metadata reads. Do not screen on analyzer selections.
* Require complete parseable supported Python snapshots in capture
  limits, 1–120 discovered definitions each, unambiguous test spans and
  Git and MIT, Apache-2.0 or BSD-3-Clause license receipts. Count direct
  edits, reached executable changes and observed initialization or
  metadata effects as affected. Use uncertain where unresolved.
  Successful import alone does not count. Freeze source, draft labels
  for every discovered head test and removed IDs before measurement.

## Release gate

Freeze implementation and controls before reviewing leads. Keep first
results including empty validation. Only a fresh source-confirmed false
positive **removed** counts. Require all affected and uncertain
selections, valid evidence, positive controls and no lost affected slots
per case at K of 1, 3, 5, 10 for unchanged and whole-head pools.
A move down the list and a derived comparison earn no transfer credit.
Compare one analysis including proof, equal imports, one warmup then
six fresh processes per engine in alternating order with hash seed 11.
Allow at most 20% median overhead on Humanize, 10% on large Traitlets
and 12 MiB additional maximum process peak RSS per case. Freeze costs
for deterministic replay. No promotion on missing evidence.
