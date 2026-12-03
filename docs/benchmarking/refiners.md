---
title: Benchmarking refiners
---

# Benchmarking: refiners

## Why this was tested

After the binners run, a refiner merges all of their bins into one set.
Aviary's refiner was [DAS Tool](https://github.com/cmks/DAS_Tool).
[Binette](https://github.com/genotoul-bioinfo/Binette) was added as an
alternative because it builds new candidate bins from overlaps between the
binners' bins and scores them with CheckM2, which can recover bins that none of
the binners produced on its own.

Two questions needed measuring before Binette could be recommended:

1. **Does it give better bins?** More medium- and high-quality bins from the
   same binner output, and not just more bins.
2. **What does it cost, and how does that change as binners are added?** A
   refiner has to cope with whatever the chosen [method](methods.md) throws at
   it, from five binners to over a dozen.

So the two refiners were run on the same bins in two ways: on two samples with
the default binners (benchmark 1), and on one sample with three binner sets of
increasing size (benchmark 2). See [`--refiner`](../usage/refiners.md) for how
to use them.

## In brief

- **Binette gave more good bins.** With the same binners it found 57 HQ bins
  against DAS Tool's 48 on the small binner set, and 69 against 52 on the medium
  one, and 20 to 27 more HQ bins on two samples with the default binners.
- **It was also faster to refine,** by about 30 minutes on the small and medium
  sets. Its own step is faster, and DAS Tool's final Rosella refinement (9 to
  15 minutes) is skipped.
- **It uses more memory:** about 30 GB at peak, where DAS Tool's measured steps
  used 1 to 14 GB.
- **It does not scale to the largest binner set.** With 14 sets of input bins,
  Binette 1.3.0 did not finish in a 35-hour job, while DAS Tool finished its
  refinement in about 75 minutes.
- **DAS Tool's output holds far more bins** (around 1,000 against about 250),
  but most are low-completeness bins that the final quality filter removes.

## Benchmark 1: two samples, default binners

Two long-read ONT metagenomes (`aale` and `damh`), each assembled with myloasm
and binned with the default binners (MetaBAT1 and MetaBAT2, Rosella, SemiBin2,
VAMB and MetaCAT), then refined once with each tool. Both refiners were given
the same binners and settings, with 16 threads and 96 GB of memory. Each
sample has one DAS Tool run and one Binette run, with no replicates, on a
shared cluster. Binette 1.3.0 was used.

### Time

Seconds. The CheckM2 times come from the timestamps in its log, and the other
two from Snakemake's benchmark files.

| | aale DAS Tool | aale Binette | damh DAS Tool | damh Binette |
| --- | ---: | ---: | ---: | ---: |
| Refiner | 2200 | 2005 | 2414 | 1788 |
| CheckM2 scoring of the refined bins | 1086 | 965 | 1343 | 977 |
| Final Rosella refinement | 409 | 94 | 319 | 58 |
| **Total** | **3695** | **3064** | **4076** | **2823** |
| Saved | | 17% | | 31% |

The refiner step itself was 9% (aale) and 26% (damh) faster. The rest of the
saving came after it: Binette passes on fewer bins, so CheckM2 had less to
score and the final Rosella refinement was nearly skipped. With one run each,
part of the difference between the two samples may be node variation.

### Memory

Peak memory of the refiner step, as recorded by Snakemake's benchmark (GB):

| | aale | damh |
| --- | ---: | ---: |
| DAS Tool | 1.5 | 1.1 |
| Binette | 31.6 | 32.0 |

Binette is the memory-hungry one, because it scores candidate bins with
CheckM2 itself. The rule asks the scheduler for up to 128 GB per attempt, so
this fits normal jobs, but it matters on small nodes.

### Quality of the final bins

Counted from CheckM2 results for the bins in `bins/final_bins`. *High quality*
is at least 90% completeness and under 5% contamination. *Medium quality* is
at least 50% completeness and under 10% contamination, and includes the high
quality bins. These thresholds use CheckM2 only, without the rRNA and tRNA
criteria of the full MIMAG standard.

| | aale DAS Tool | aale Binette | damh DAS Tool | damh Binette |
| --- | ---: | ---: | ---: | ---: |
| Bins scored | 898 | 319 | 870 | 360 |
| High quality | 60 | 87 | 87 | 107 |
| Medium quality or better | 226 | 247 | 275 | 308 |
| Total bin size (Mb) | 1734 | 1236 | 1730 | 1256 |

Binette gave 27 more high-quality bins on aale (+45%) and 20 more on damh
(+23%), and 21 and 33 more medium-quality bins (+9% and +12%).

DAS Tool's output holds many more bins in total, and most of the extra ones
are below 50% completeness, so the bin count and total size are not measures
of quality here. They show that DAS Tool's final set carries many more
low-completeness bins than Binette's. Bins without a CheckM2 row (26 and 21
for DAS Tool, 1 and 1 for Binette) are left out of these counts.

Species counts were not measured: no dereplication step was run on these
bins, so how many distinct species each refiner recovers is not known.

### Completeness cut-off

Binette's completeness setting was tried at 40% and 50% on aale, on identical
input bins and with the same CheckM2 scoring:

| `--min_completeness` | Bins | High quality | Medium quality or better |
| --- | ---: | ---: | ---: |
| 40 | 311 | 77 | 249 |
| 50 | 276 | 77 | 260 |

The high-quality count did not change. The 50% cut-off gave 35 fewer bins but
11 more medium-quality ones, and the stage after scoring the input bins took
about 4% less time (29 min 44 s against 28 min 31 s; one run each, so rough).
Aviary uses 50%, the same as the final quality filter: Binette skips the final
Rosella refinement, so nothing after it can lift a lower-scoring bin over that
filter. This is one sample, so the quality difference is a pointer rather than
a result.

## Benchmark 2: three binner sets on one sample

### Setup

One `aale` assembly of about 1.9 Gbp, binned three times with binner sets of
increasing size, and each refined with DAS Tool and with Binette. The sets,
each containing the one before:

| Set | Binners |
| --- | --- |
| quick | QuickBin and five MetaBAT variants |
| normal | quick plus MetaCAT, MaxBin2 and one more binner |
| exhaustive | normal plus SemiBin2, Rosella, VAMB, TaxVAMB, CONCOCT and SCGBinner |

Each run used 16 threads, a 150 GB memory request and a 35-hour limit. Some binners failed in the normal and exhaustive runs, so the sets were slightly smaller than described. The runs were not
repeated.

The DAS Tool results are the starting point. Binette 1.4.0 was then run **on
copies of those same runs** with only the refinement stages redone, so both
refiners saw identical binner output. Binette 1.3.0 had been run separately,
with its own binner stage.

### Bins

| Set | Refiner | Bins scored | HQ | MQ+ | Bins passing the quality filter* |
| --- | --- | ---: | ---: | ---: | ---: |
| quick | DAS Tool + Rosella refinement | 1258 | 48 | 189 | 145 |
| quick | Binette 1.4.0 | 246 | **57** | **217** | **161** |
| normal | DAS Tool + Rosella refinement | 973 | 52 | 200 | 144 |
| normal | Binette 1.4.0 | 262 | **69** | **233** | **174** |
| exhaustive | DAS Tool + Rosella refinement | 1026 | 66 | 231 | 167 |
| exhaustive | Binette | did not finish (see below) | | | |

\* The filter Aviary applies before abundance and taxonomy: at least 50%
complete and at most 5% contaminated.

Binette 1.3.0, run separately on the same binner sets, gave the same quality
(57 HQ and 218 MQ+ on quick, 69 HQ and 233 MQ+ on normal).

### Time

Minutes from the start of refinement to the final bins, including CheckM2
scoring:

| Step | quick DAS Tool | quick Binette 1.4.0 | normal DAS Tool | normal Binette 1.4.0 | exhaustive DAS Tool |
| --- | ---: | ---: | ---: | ---: | ---: |
| DAS Tool or Binette | 39 | 22 | 39 | 24 | 38 |
| CheckM2 scoring | 21 | 18 | 19 | 12 | 22 |
| Rosella refinement | 12 | under 1 | 9 | under 1 | 15 |
| **Total** | **71** | **41** | **66** | **37** | **75** |

CheckM2 scoring varied by several minutes between otherwise similar runs, so
small differences are not meaningful.

### Memory and CPU

| | quick | normal | exhaustive |
| --- | ---: | ---: | ---: |
| Peak memory, DAS Tool and Rosella steps (GB) | 11.7 | 13.0 | 13.7 |
| Peak memory, Binette step (GB) | 30.0 | 30.7 | |
| CPU hours, DAS Tool and Rosella steps | 3.6 | 3.1 | 3.7 |
| CPU hours, Binette step | 2.7 | 3.1 | |

CheckM2 scoring was not measured separately for DAS Tool, so its true total is
higher than shown. The whole Binette 1.4.0 refinement job (including CheckM2)
peaked at 30.4 GB for quick and 31.1 GB for normal.

### What the Rosella refinement adds to DAS Tool

DAS Tool's bins go through a final Rosella refinement that splits contaminated
bins. Binette skips it. Its effect on DAS Tool's output:

| | quick before | quick after | normal before | normal after | exhaustive before | exhaustive after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bins scored | 727 | 1258 | 702 | 973 | 501 | 1026 |
| HQ | 47 | 48 | 50 | 52 | 66 | 66 |
| MQ+ | 181 | 189 | 194 | 200 | 228 | 231 |
| At least 50% complete, 10% or more contaminated | 71 | 28 | 51 | 22 | 54 | 26 |

It adds 0 to 2 HQ and 3 to 8 MQ+ bins and removes more than half of the
contaminated bins, for 9 to 15 minutes and 11.7 to 13.7 GB.

### How the two refiners' bins differ

Of the bins that pass the quality filter:

| | quick | normal |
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
(quick) and 11 (normal) cases, and the reverse in 0 and 2. The average
completeness (about 82%) and contamination (2.3 to 2.5%) of the bins that pass
are similar for both refiners, so the extra bins are not worse ones. Binette's
passing bins hold 606 and 670 Mbp against DAS Tool's 525 and 531.

### Why Binette slows down as binners are added

Binette builds candidate bins from every combination of overlapping bins, so
the number of combinations grows very quickly with the number of input bins:

| Binner set | Input bins | Combinations tried (1.3.0) | Distinct combinations (1.4.0) |
| --- | ---: | ---: | ---: |
| quick | 2,451 | 3.0 × 10⁵ | 9.4 × 10⁴ |
| normal | 3,353 | 5.8 × 10⁶ | 1.1 × 10⁶ |
| exhaustive | 9,890 | 4.1 × 10¹⁰ | at least 2.2 × 10⁹ (partial count) |

For the exhaustive set, Binette 1.3.0 was still in its combination step when the
35-hour limit stopped it; that step alone was estimated at about 8 days.
Version 1.4.0 counts each combination once, which cuts the work and memory, but
it still has no limit, and it was not run on the exhaustive set. Leaving out the
four MetaBAT1 variants was estimated to bring the 1.3.0 enumeration down to
about 7 hours, and leaving out MetaBAT entirely to about 3 hours. Fewer, more
distinct binners are therefore easier on Binette, which is one reason the
[methods](methods.md) drop the redundant MetaBAT variants.

### Binette versions

- **1.3.0:** used for benchmark 1 and the first runs of benchmark 2.
- **1.4.0:** used for the Binette results in benchmark 2 above. Same quality as
  1.3.0, faster on the normal set (the Binette step took 24 minutes instead of
  35), and lower memory in its combination step.
- **1.4.1:** only sorts the `origin` column of its reports so that outputs are
  stable between runs. Aviary now requires 1.4.1 or newer; the results here were
  not repeated with it.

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
