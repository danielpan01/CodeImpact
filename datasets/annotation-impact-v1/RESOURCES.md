# Cost of the offline annotation experiment

The full Webcolors change took **165 ms more** at the median. The candidate
replays selection on a complementary input to recover surviving witnesses,
which requires a second analysis. The isolated projection requires no
replay and added 7.5 ms at the median.

| Input | Files per side | UTF-8 bytes, base / head | Median wall ms, baseline → candidate | Difference | Maximum peak RSS MiB, baseline → candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Traitlets](../real-inherited-members-v1/README.md) | 34 | 413,958 / 415,612 | 1,506.173 → 1,482.321 | −1.6% | 132.41 → 135.19 |
| [Webcolors, full](webcolors/README.md) | 10 | 62,280 / 62,863 | 152.065 → 317.428 | +108.7% | 54.94 → 60.28 |
| Webcolors, annotations only | 10 | 62,280 / 62,354 | 197.575 → 205.036 | +3.8% | 59.50 → 58.73 |
| [Authored validator](../../scripts/annotation_controls.py) | 2 | 147 / 147 | 4.333 → 5.127 | +18.3% | 49.70 → 48.91 |

Traitlets exceeds the file count bound and returns immediately from
the extra proof. Even this pair shows variation in both directions
across trials. The validator's decorator reads metadata during definition,
so the small-layout check declines after parsing. The median difference
there is under 1 ms. These are local observations with six trials per
engine. Variation in CPU scheduling and process memory limits how much
can be inferred from small differences. No speedup or service capacity
claim follows from these samples.

## Reproduction

Run from the project root with the pinned CodeImpact environment.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_annotation_impact
```

Measured on macOS 26.6.2 arm64, Python 3.12.0, 15 logical CPUs, 24 GiB RAM.
The [benchmark](../../scripts/benchmark_annotation_impact.py) launches
one new interpreter per trial, one at a time. Both engines are imported
in every process. The parent reads validated local inputs and supplies
snapshots as JSON. Each input gets one discarded warmup per engine,
then six paired measurements, alternating which engine runs first.
No captured program or upstream test executes.

Wall time spans just the call to `analyze` using `perf_counter_ns`.
It includes the candidate's entire proof and replay. Process launch,
request decoding, evidence validation and digesting are outside that
interval. The OS process peak (`ru_maxrss`, bytes on macOS) is sampled
immediately after analysis. It includes the interpreter, imports, JSON
and request. The table gives the highest of six such peaks. Percent
differences use the unrounded medians.

Every warmup passed the evidence validator. Each measured report matched
its validated warmup SHA-256 with only variable `stats.elapsed_ms` omitted.
The baseline digests match [the freeze](freeze.json). Both unsupported
cases returned those same digests for the candidate. Its two distinct
digests were `99a1d2078836cb257a13b26ab7dd34220a45fb8932779b36942719e6b094a21e`
for full Webcolors and
`8b8e7659b5ce93dc9ea3b9aafb3534263b2c22cfa1170eb17a2d7c1df7e02aca`
for annotations only.

## Recorded trials

Each entry pairs wall milliseconds with process peak bytes in trial order.

```text
Traitlets baseline
1571.1852/137625600 1525.9393/132644864 1567.1001/138838016
1486.4068/133742592 1455.3132/134119424 1449.2688/135544832
Traitlets candidate
1530.7425/138477568 1541.3318/141754368 1470.7719/132972544
1475.0774/137609216 1489.5642/129974272 1468.4633/137461760

Webcolors full baseline
151.6645/55459840 151.6663/55459840 158.8903/57606144
150.4654/56983552 153.0652/56573952 152.4638/55623680
Webcolors full candidate
317.7967/62619648 317.0585/63078400 311.5947/59981824
308.6588/59850752 326.2607/63012864 319.0258/63209472

Webcolors annotations baseline
182.3428/55181312 190.0559/58490880 194.9557/59064320
200.1943/59703296 216.3340/60833792 244.7007/62390272
Webcolors annotations candidate
199.8954/55590912 200.8285/55590912 201.5367/56754176
241.5325/61587456 208.5349/60801024 224.3475/60686336

Validator baseline
3.6039/48955392 3.9111/48824320 4.3301/52117504
5.2012/50806784 4.3357/51167232 5.7085/51609600
Validator candidate
3.9554/48758784 4.5592/49987584 7.8171/45449216
5.6954/50610176 5.7938/51281920 4.4842/49201152
```
