---
title: Benchmarking methods
---

# Benchmarking: methods

`--method` chooses which binners run. Each method contains the one before.

```bash
aviary recover --method quick|normal|exhaustive ...
```

| Method | Binners |
| --- | --- |
| `quick` | QuickBin, MetaBAT2, MetaBAT1 `sspec`, VAMB, MetaCAT |
| `normal` | `quick` plus MaxBin2 and SemiBin2 |
| `exhaustive` | `normal` plus Rosella and SCGBinner |

Without `--method`, the default binners run (MetaBAT1 and MetaBAT2, Rosella,
SemiBin2, VAMB and MetaCAT). `--request-gpu` runs the same binners, using GPU
versions where they exist. Adjust a preset with `--extra-binners` (which also accepts the default
binners, such as `--method quick --extra-binners semibin scgbinner`) and
`--skip-binners`. The refiner is chosen separately with
[`--refiner`](refiners.md).

## In brief

On the sample tested (`aale`), with `exhaustive` as 100%:

| | HQ genomes | MQ+ genomes | Binner time |
| --- | ---: | ---: | ---: |
| `quick` | 75% (59) | 80% (271) | 3% (24 min) |
| `normal` | 82% (65) | 86% (293) | 27% (189 min) |
| `exhaustive` | 100% (79) | 100% (340) | 100% (707 min) |

- **`quick`** recovers about three quarters of the high-quality genomes in
  under half an hour of binner time.
- **`normal`** adds about 7 percentage points of HQ genomes for about 2.75 more
  hours.
- **`exhaustive`** takes the rest, most of it from SCGBinner, for about 8.5 more
  hours.
- **The default binners** found 64 HQ and 285 MQ+ genomes in about 5 hours:
  more HQ genomes than `quick` and slightly fewer than `normal`, and slower than
  both.

## Results

### `quick`

| Binner | Minutes | CPU hours | Peak GB | Bins | HQ | HQ found by no other | MQ+ | MQ+ found by no other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QuickBin | 1 | 0.1 | 80.8 | 978 | 19 | 0 | 132 | 26 |
| MetaBAT2 | 1 | 0.1 | 3.1 | 820 | 40 | 1 | 183 | 7 |
| MetaBAT1 `sspec` | 4 | 0.6 | 2.1 | 416 | 32 | 2 | 113 | 1 |
| VAMB | 8 | 1.6 | 1.5 | 529 | 43 | 3 | 163 | 3 |
| MetaCAT | 10 | 1.1 | 3.5 | 399 | 49 | 6 | 217 | 39 |
| **Total** | **24** | **3.5** | **80.8** | **3,142** | **59** | **12** | **271** | **76** |

"Found by no other" counts genomes that none of the other binners in the same
method find at that quality. Totals count each genome once.

### `normal`

| Binner | Minutes | CPU hours | Peak GB | Bins | HQ | HQ found by no other | MQ+ | MQ+ found by no other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QuickBin | 1 | 0.1 | 80.8 | 978 | 19 | 0 | 132 | 25 |
| MetaBAT2 | 1 | 0.1 | 3.1 | 820 | 40 | 0 | 183 | 4 |
| MetaBAT1 `sspec` | 4 | 0.6 | 2.1 | 416 | 32 | 1 | 113 | 1 |
| VAMB | 8 | 1.6 | 1.5 | 529 | 43 | 3 | 163 | 3 |
| MetaCAT | 10 | 1.1 | 3.5 | 399 | 49 | 3 | 217 | 35 |
| MaxBin2 | 38 | 1.0 | 2.1 | 217 | 22 | 1 | 79 | 13 |
| SemiBin2 | 126 | 5.7 | 10.9 | 1,275 | 49 | 5 | 190 | 9 |
| **Total** | **189** | **10.2** | **80.8** | **4,634** | **65** | **13** | **293** | **90** |

### `exhaustive`

| Binner | Minutes | CPU hours | Peak GB | Bins | HQ | HQ found by no other | MQ+ | MQ+ found by no other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| QuickBin | 1 | 0.1 | 80.8 | 978 | 19 | 0 | 132 | 23 |
| MetaBAT2 | 1 | 0.1 | 3.1 | 820 | 40 | 0 | 183 | 2 |
| MetaBAT1 `sspec` | 4 | 0.6 | 2.1 | 416 | 32 | 1 | 113 | 1 |
| VAMB | 8 | 1.6 | 1.5 | 529 | 43 | 3 | 163 | 3 |
| MetaCAT | 10 | 1.1 | 3.5 | 399 | 49 | 2 | 217 | 23 |
| MaxBin2 | 38 | 1.0 | 2.1 | 217 | 22 | 1 | 79 | 11 |
| SemiBin2 | 126 | 5.7 | 10.9 | 1,275 | 49 | 1 | 190 | 6 |
| Rosella | 148 | 4.3 | 8.1 | 2,992 | 4 | 0 | 54 | 25 |
| SCGBinner | 370 | 73.6 | 12.0 | 991 | 65 | 14 | 234 | 22 |
| **Total** | **707** | **88.1** | **80.8** | **8,617** | **79** | **22** | **340** | **116** |

### How complete the genomes are

Each genome counted once, at the best completeness that method reaches (all
under 5% contamination), with `exhaustive` as 100%:

| Best completeness | `quick` | `normal` | `exhaustive` |
| --- | ---: | ---: | ---: |
| 100% | 12 | 12 | 14 |
| 90 to under 100% | 47 | 53 | 65 |
| 80 to under 90% | 56 | 53 | 50 |
| 70 to under 80% | 28 | 34 | 32 |
| 60 to under 70% | 33 | 33 | 38 |
| 50 to under 60% | 36 | 37 | 51 |
| **All genomes** | **212 (85%)** | **222 (89%)** | **250 (100%)** |

A smaller method can have more genomes in a band than `exhaustive` (56 against
50 at 80 to under 90%, for `quick`) because `exhaustive` finds the same genomes
more completely, which moves them up a band.

Of the 79 genomes `exhaustive` recovers at 90% or better, `normal` finds 78
(65 at 90% or better and 13 less complete) and `quick` finds 78 (59 at 90% or
better and 19 less complete). Each misses 1.

## Other combinations

Binners added to `quick`:

| Added to `quick` | Minutes | HQ | MQ+ |
| --- | ---: | ---: | ---: |
| nothing | 24 | 59 | 271 |
| MaxBin2 | 62 | 60 | 284 |
| MaxBin2 and one MetaBAT1 variant | 64 | 60 | 288 |
| MaxBin2 and SemiBin2 (this is `normal`) | 189 | 65 | 293 |
| MaxBin2, one MetaBAT1 variant and Rosella | 212 | 60 | 313 |
| SCGBinner | 394 | 77 | 297 |
| MaxBin2, SemiBin2, Rosella and SCGBinner (this is `exhaustive`) | 707 | 79 | 340 |

CONCOCT, TaxVAMB and three of the four MetaBAT1 variants are in no method: they
add little for their cost. Add them with `--extra-binners` if wanted.

## How this was measured

The per-binner results from [Binning tools](binning_tools.md), added up for each
method: one `aale` assembly of about 1.9 Gbp, raw bins scored with CheckM2,
genomes counted once. Time is the sum of the binners' own times, and peak memory
is the largest single binner. MetaCAT's numbers come from a second run on the
same input.

## Limits

- One sample, one run per binner, raw binner output, before any refiner.
- The sets were picked after seeing these results, so they look best on this
  sample. Differences of 3 to 4 genomes are within noise. They have not been
  tested on other samples.
- GPU runs were not benchmarked. `--request-gpu` swaps in GPU versions of
  SemiBin2, MetaCAT and SCGBinner, and results may differ.
- A refiner can recover genomes that no binner found alone, so the final bins
  can differ from these counts. See [Refiners](refiners.md).
