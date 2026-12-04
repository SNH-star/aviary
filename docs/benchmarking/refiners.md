---
title: Benchmarking refiners
---

# Benchmarking: refiners

A refiner merges the bins from all binners into one set. DAS Tool is the
default; Binette is opt-in. See [Bin refiners](../usage/refiners.md).

```bash
aviary recover --refiner dastool|binette ...
```

## In brief

- **Binette gave more good bins.** With the same binners it found 57 HQ bins
  against DAS Tool's 48 on the small binner set, and 69 against 52 on the medium
  one, and 20 to 27 more HQ bins on two samples with the default binners.
- **It was also faster to refine,** by about 30 minutes on the small and medium
  sets. Its own step is faster, and DAS Tool's final Rosella refinement (9 to
  15 minutes) is skipped.
- **It uses more memory:** about 30 GB at peak, where DAS Tool's measured steps
  used 1 to 14 GB.
- **Use DAS Tool for very large binner sets.** With 14 sets of input bins,
  Binette 1.3.0 did not finish within 35 hours, while DAS Tool took about 75
  minutes. Newer Binette versions are untested at this size.
- **DAS Tool's output holds far more bins** (around 1,000 against about 250),
  but most are low-completeness bins that the final quality filter removes.

## Benchmark 1: two samples, default binners

`aale` and `damh` (ONT, myloasm), default binners, each refined once with DAS
Tool and once with Binette 1.3.0, 16 threads and 96 GB.

### Time

Seconds.

| | aale DAS Tool | aale Binette | damh DAS Tool | damh Binette |
| --- | ---: | ---: | ---: | ---: |
| Refiner | 2200 | 2005 | 2414 | 1788 |
| CheckM2 scoring of the refined bins | 1086 | 965 | 1343 | 977 |
| Final Rosella refinement | 409 | 94 | 319 | 58 |
| **Total** | **3695** | **3064** | **4076** | **2823** |
| Saved | | 17% | | 31% |

### Memory

Peak memory of the refiner step, as recorded by Snakemake's benchmark (GB):

| | aale | damh |
| --- | ---: | ---: |
| DAS Tool | 1.5 | 1.1 |
| Binette | 31.6 | 32.0 |

The Binette rule requests up to 128 GB per attempt.

### Quality of the final bins

CheckM2 scores of the bins in `bins/final_bins`. Bins without a score (26 and
21 for DAS Tool, 1 and 1 for Binette) are not counted.

| | aale DAS Tool | aale Binette | damh DAS Tool | damh Binette |
| --- | ---: | ---: | ---: | ---: |
| Bins scored | 898 | 319 | 870 | 360 |
| High quality | 60 | 87 | 87 | 107 |
| Medium quality or better | 226 | 247 | 275 | 308 |
| Total bin size (Mb) | 1734 | 1236 | 1730 | 1256 |

Most of DAS Tool's extra bins are below 50% complete.

### Completeness cut-off

Aviary uses 50%. Tested on `aale` with identical input bins:

| `--min_completeness` | Bins | High quality | Medium quality or better |
| --- | ---: | ---: | ---: |
| 40 | 311 | 77 | 249 |
| 50 | 276 | 77 | 260 |

## Benchmark 2: three binner sets on one sample

### Binner sets

One `aale` assembly of about 1.9 Gbp. These sets are **not** the `--method`
presets. Each contains the one before.

| Set | Binners |
| --- | --- |
| small | QuickBin and five MetaBAT variants |
| medium | small plus MetaCAT, MaxBin2 and one more binner |
| large | medium plus SemiBin2, Rosella, VAMB, TaxVAMB, CONCOCT and SCGBinner |

16 threads, 150 GB and a 35-hour limit, one run each. Some binners failed in the
medium and large runs, so those sets were slightly smaller than listed. Both
refiners used identical binner output.

### Bins

| Set | Refiner | Bins scored | HQ | MQ+ | Bins passing the quality filter* |
| --- | --- | ---: | ---: | ---: | ---: |
| small | DAS Tool + Rosella refinement | 1258 | 48 | 189 | 145 |
| small | Binette 1.4.0 | 246 | **57** | **217** | **161** |
| medium | DAS Tool + Rosella refinement | 973 | 52 | 200 | 144 |
| medium | Binette 1.4.0 | 262 | **69** | **233** | **174** |
| large | DAS Tool + Rosella refinement | 1026 | 66 | 231 | 167 |
| large | Binette | did not finish (see below) | | | |

\* The filter Aviary applies before abundance and taxonomy: at least 50%
complete and at most 5% contaminated.

Binette 1.3.0 gave the same quality (57 HQ and 218 MQ+ small, 69 and 233 medium).

### Time

Minutes from the start of refinement to the final bins, including CheckM2
scoring:

| Step | small DAS Tool | small Binette 1.4.0 | medium DAS Tool | medium Binette 1.4.0 | large DAS Tool |
| --- | ---: | ---: | ---: | ---: | ---: |
| DAS Tool or Binette | 39 | 22 | 39 | 24 | 38 |
| CheckM2 scoring | 21 | 18 | 19 | 12 | 22 |
| Rosella refinement | 12 | under 1 | 9 | under 1 | 15 |
| **Total** | **71** | **41** | **66** | **37** | **75** |

CheckM2 scoring time varies by several minutes between runs.

### Memory and CPU

| | small | medium | large |
| --- | ---: | ---: | ---: |
| Peak memory, DAS Tool and Rosella steps (GB) | 11.7 | 13.0 | 13.7 |
| Peak memory, Binette step (GB) | 30.0 | 30.7 | |
| CPU hours, DAS Tool and Rosella steps | 3.6 | 3.1 | 3.7 |
| CPU hours, Binette step | 2.7 | 3.1 | |

DAS Tool figures exclude CheckM2 scoring. The whole Binette 1.4.0 refinement job,
including CheckM2, peaked at 30.4 GB (small) and 31.1 GB (medium).

### What the Rosella refinement adds to DAS Tool

DAS Tool's bins go through a final Rosella refinement that splits contaminated
bins; Binette skips it.

| | small before | small after | medium before | medium after | large before | large after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bins scored | 727 | 1258 | 702 | 973 | 501 | 1026 |
| HQ | 47 | 48 | 50 | 52 | 66 | 66 |
| MQ+ | 181 | 189 | 194 | 200 | 228 | 231 |
| At least 50% complete, 10% or more contaminated | 71 | 28 | 51 | 22 | 54 | 26 |

It takes 9 to 15 minutes and 11.7 to 13.7 GB.

### How the two refiners' bins differ

Of the bins that pass the quality filter:

| | small | medium |
| --- | ---: | ---: |
| DAS Tool bins | 145 | 144 |
| Binette bins | 161 | 174 |
| Shared (each has more than half its sequence in the other) | 137 | 131 |
| of which identical contigs | 28 | 7 |
| of which at least 95% the same | 63 | 56 |
| of which less alike | 46 | 68 |
| In DAS Tool's set only (HQ) | 8 (1) | 13 (1) |
| In Binette's set only (HQ) | 24 (3) | 43 (9) |

Binette's version of a shared genome was HQ where DAS Tool's was not in 7
(small) and 11 (medium) cases, and the reverse in 0 and 2. Average completeness
(about 82%) and contamination (2.3 to 2.5%) of passing bins are similar. Passing
bins total 606 and 670 Mbp for Binette against 525 and 531 for DAS Tool.

### Binette and large binner sets

Binette's run time grows very quickly with the number of input bins:

| Binner set | Input bins | Result with Binette |
| --- | ---: | --- |
| small | 2,451 | finished |
| medium | 3,353 | finished |
| large | 9,890 | 1.3.0 did not finish in 35 hours |

Fewer, less redundant binners are easier on it. Aviary requires Binette 1.4.1 or
newer; the results above are from 1.3.0 and 1.4.0.

## Limits

- One sample for benchmark 2, and two for benchmark 1, one run each.
- Binette scores its candidates with CheckM2, and quality is judged with CheckM2
  too, which may favour Binette. An independent check (for example GUNC for
  chimeric bins) has not been done.
- Some binners failed in the runs (see the setup), so the binner sets were
  slightly smaller than described.
- No dereplication was run, so the number of distinct species is unknown.
- Bins that DAS Tool's final set holds without a CheckM2 score (47, 34 and 35 on
  the three sets) are not counted; none of those that had an earlier score was
  medium quality.
