---
title: Benchmarking myloasm k-mer counting
---

# Benchmarking: myloasm k-mer counting

[`--myloasm-kmc`](../usage/myloasm-kmc.md) counts myloasm's k-mers on disk with
`myloasm-kmc` instead of in memory.

## In brief

- **Faster:** the counting stage is 500 to 800 seconds quicker, and whole
  assemblies were 16% and 34% quicker (the damh figure is the conservative one).
- **Peak memory did not fall.** Counting memory dropped by 36 to 54 GB, but the
  overall peak is set by a later stage that `--myloasm-kmc` does not touch, so
  it stayed at about 78 to 79 GB.
- **The assemblies are essentially identical:** the same contig count and N50,
  with about 0.006% of bases differing.

## Setup

Two long-read ONT metagenomes (`aale`: 34.3 GB of compressed reads, `damh`:
34.7 GB), assembled once each in both modes with myloasm 0.7.0, 16 threads and
180 GB of memory. Counting used a 32 GB `--myloasm-kmc-ram` budget. Each sample
has one normal and one KMC run, with no replicates. The finished k-mer
database was about 6 GB on disk for each sample (5.9 GB for damh, 6.5 GB for
aale), kept alongside the assembly. The scratch space used while counting was
not measured.

### Time

| | aale normal | aale KMC | damh normal | damh KMC |
| --- | ---: | ---: | ---: | ---: |
| k-mer counting | 1129 s | 22 s + 316 s in KMC | 851 s | 21 s + 321 s in KMC |
| Whole assembly | 7086 s | 4669 s | 4585 s | 3859 s |
| Saved | | 34% | | 16% |

Treat the damh saving as the conservative figure.

### Memory

Peak memory in GB, as logged by myloasm at each stage:

| Stage | aale normal | aale KMC | damh normal | damh KMC |
| --- | ---: | ---: | ---: | ---: |
| **k-mer counting** | **62.9** | **9.3** | **45.1** | **8.5** |
| Mapping reads to outer reads, round 1 | 78.2 | 78.2 | 79.2 | 79.3 |
| Getting overlaps | 26.8 | 29.6 | 31.7 | 31.8 |
| Progressive coverage filtering | 40.3 | 43.4 | 36.5 | 36.5 |
| **Overall peak** | **78.2** | **78.2** | **79.2** | **79.3** |

KMC lowers counting memory (capped by `--myloasm-kmc-ram`) but not the overall
peak, which was 84-86 GB in both modes (GNU `time`).

### Assembly quality

| | aale normal | aale KMC | damh normal | damh KMC |
| --- | ---: | ---: | ---: | ---: |
| Contigs | 61,351 | 61,353 | 36,632 | 36,632 |
| Total size | 1358.10 Mb | 1358.11 Mb | 963.73 Mb | 963.72 Mb |
| N50 | 26,897 | 26,897 | 39,098 | 39,098 |
| Largest contig | 4,906,750 | 4,906,727 | 4,159,873 | 4,159,871 |
| Contigs ≥100 kb | 299 | 299 | 475 | 475 |
| Contigs ≥1 Mb | 2 | 2 | 3 | 3 |

The assemblies are not byte-identical. Normal against KMC:

| | aale | damh |
| --- | ---: | ---: |
| Contigs with identical sequence | 84.7% | 88.5% |
| 60 bp lines absent from the other assembly | 15.11% | 13.57% |
| Bases aligned at ≥99.9% identity | 99.52% | 99.69% |
| Mean identity of aligned bases | 99.9937% | 99.9952% |

## Limits

- Two samples, one normal and one KMC run each, with no replicates.
- Run with myloasm 0.7.0. Aviary now requires 0.7.1 or newer, which adds small
  fixes and was not benchmarked.
- The scratch space used while counting was not measured.
