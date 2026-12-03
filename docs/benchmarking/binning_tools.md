---
title: Benchmarking binning tools
---

# Benchmarking: binning tools

## Why this was tested

A binner groups contigs into bins that stand for individual genomes. Different
binners use different signals (sequence composition, coverage, marker genes,
neural networks), so they find partly different genomes. They also differ
enormously in cost: from one minute to about six hours on the same assembly.

Aviary runs several binners and lets a [refiner](refiners.md) merge their
output. That only pays off if each binner adds something the others do not. So
every binner Aviary can run on CPU was run on the same assembly and compared on
three things:

1. what it costs (time, CPU hours, peak memory),
2. how many good genomes it finds, and
3. how many of those **no other binner finds**.

The answers were used to choose the binners in each [method](methods.md).

**Binners tested:** the default binners (four MetaBAT variants, MetaBAT2,
Rosella, SemiBin2, VAMB, MetaCAT) and the opt-in binners that run on CPU
(QuickBin, MaxBin2, CONCOCT, TaxVAMB, SCGBinner).

## In brief

- **Most good genomes come from cheap binners.** MetaBAT2 (about 1 minute)
  found 40 HQ genomes and QuickBin (about 1 minute) found 19. SemiBin2, which
  takes over 2 hours, found 49.
- **The four MetaBAT1 variants are nearly redundant.** `sens`, `ssens` and
  `spec` found exactly the same HQ genomes, and `sspec` found all of those and
  more. Keeping one of them (`sspec`) loses almost nothing.
- **MetaCAT and VAMB are good value:** 49 and 43 HQ genomes for 10 and 8
  minutes.
- **SCGBinner is the most expensive and the most distinctive.** It found the
  most HQ genomes (65) and 11 that no other binner found, but took about 6
  hours and 74 CPU hours.
- **CONCOCT is the poorest value:** about 5 hours for 21 HQ genomes, one of
  them found by no other binner.
- **Rosella finds few HQ genomes (4) but 25 medium-quality ones found by no
  other binner.** Its output is large (almost 3,000 bins), which matters for
  the refiner.

## Method

All binners ran on one `aale` assembly of about 1.9 Gbp, with coverage from the
long reads, 16 threads and a 150 GB memory request, in a single Aviary run.
Their bins were scored with CheckM2. Every binner's bins were matched to the
others' by the contigs they contain, and each genome was counted once.

Time and memory are for the binner's own rule, plus the steps that belong to it:
MetaBAT2 includes its refinement, SemiBin2 and Rosella include their refinement,
and TaxVAMB includes Metabuli. Shared preparation (mapping reads and computing
coverage, about 17 minutes) is not charged to any binner. MetaCAT's cost and
bins come from a second run on the same input, scored separately with CheckM2.

## Results

Sorted by time. "Found by no other" counts HQ or MQ+ genomes that none of the
other 13 binners found at that quality.

| Binner | Minutes | CPU hours | Peak GB | Bins | HQ | HQ found by no other | MQ+ | MQ+ found by no other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MetaBAT2 | 1 | 0.1 | 3.1 | 820 | 40 | 0 | 183 | 2 |
| QuickBin | 1 | 0.1 | 80.8 | 978 | 19 | 0 | 132 | 23 |
| MetaBAT1 `sens` | 2 | 0.3 | 2.1 | 354 | 25 | 0 | 84 | 0 |
| MetaBAT1 `ssens` | 2 | 0.3 | 2.1 | 352 | 25 | 0 | 84 | 0 |
| MetaBAT1 `spec` | 2 | 0.5 | 2.1 | 354 | 25 | 0 | 83 | 0 |
| MetaBAT1 `sspec` | 4 | 0.6 | 2.1 | 416 | 32 | 0 | 113 | 1 |
| VAMB | 8 | 1.6 | 1.5 | 529 | 43 | 2 | 163 | 3 |
| MetaCAT | 10 | 1.1 | 3.5 | 399 | 49 | 2 | 217 | 22 |
| MaxBin2 | 38 | 1.0 | 2.1 | 217 | 22 | 1 | 79 | 9 |
| TaxVAMB (with Metabuli) | 88 | 18.4 | 98.0 | 736 | 28 | 0 | 103 | 4 |
| SemiBin2 | 126 | 5.7 | 10.9 | 1275 | 49 | 1 | 190 | 6 |
| Rosella | 148 | 4.3 | 8.1 | 2992 | 4 | 0 | 54 | 25 |
| CONCOCT | 317 | 65.8 | 2.4 | 200 | 21 | 1 | 54 | 2 |
| SCGBinner | 370 | 73.6 | 12.0 | 991 | 65 | 11 | 234 | 18 |

QuickBin's 80.8 GB is its measured peak; it is a Java program and takes the
memory it is offered. Whether it runs in less has not been tested.

### What each binner adds

Removing one binner at a time from the full set shows what is lost:

| Binner removed | HQ lost | MQ+ lost | Time saved (minutes) |
| --- | ---: | ---: | ---: |
| SCGBinner | 11 | 18 | 370 |
| MetaCAT | 2 | 22 | 10 |
| VAMB | 2 | 3 | 8 |
| MaxBin2 | 1 | 9 | 38 |
| SemiBin2 | 1 | 6 | 126 |
| CONCOCT | 1 | 2 | 317 |
| Rosella | 0 | 25 | 148 |
| QuickBin | 0 | 23 | 1 |
| TaxVAMB | 0 | 4 | 88 |
| MetaBAT2 | 0 | 2 | 1 |
| Each single MetaBAT1 variant | 0 | 0 to 1 | 2 to 4 |
| All four MetaBAT1 variants | 1 | 5 | 10 |

Most binners lose almost nothing when removed, because others find the same
genomes. The exceptions are SCGBinner for HQ genomes, and MetaCAT, Rosella and
QuickBin for medium-quality ones.

**SCGBinner's unique HQ genomes are mostly better versions.** For all 11 of its
HQ genomes found by no other binner, another binner has the same genome at
medium quality. So a refiner may recover some of them without it.

### Overlap

Of the HQ genomes each binner finds, the share that SCGBinner also finds is 86%
to 100% for every other binner, and MetaCAT finds 80% to 96% of what the
MetaBAT variants and SemiBin2 find.

## Reading the results

- **A binner worth running is one that finds genomes others miss, not one that
  finds many.** MetaBAT1 `sens` finds 25 HQ genomes, but all of them are found
  by others.
- **Time does not predict value.** MetaCAT (10 minutes) finds as many HQ
  genomes as SemiBin2 (126 minutes). The three slowest binners (SCGBinner,
  CONCOCT and Rosella) take about 14 hours between them, and only SCGBinner
  adds many HQ genomes.
- **Output size matters later.** The refiner has to consider every bin from
  every binner. Rosella's 2,992 bins are three times QuickBin's, and
  [Binette](refiners.md) slows down sharply as the number of overlapping bins
  grows.

## Limits

- One sample (`aale`), one run per binner, raw binner output.
- Quality is judged by CheckM2, which Binette also uses to choose its bins.
- MetaCAT came from a second run on the same input.
- Medium-quality genomes found by only one binner may still be a different
  strain of a genome another binner found at HQ. Species were not counted.
