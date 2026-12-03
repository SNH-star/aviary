---
title: Benchmarking
---

# Benchmarking

Aviary gives you a choice at several points in a run: which assembler settings
to use, which binners to run, which refiner merges their bins, and how much
effort to spend on all of it. This section keeps the measurements behind those
choices in one place, so you can pick by what matters to you: **speed, results,
or resource use**.

Each page says what was tested, why those tools or settings were chosen, what
was measured, and what came out of it.

| Page | Question it answers |
| --- | --- |
| [Binning tools](binning_tools.md) | What does each binner cost, how many good genomes does it find, and which ones does nobody else find? |
| [Refiners](refiners.md) | Does Binette or DAS Tool give better bins, and what does each cost? |
| [Methods](methods.md) | How much do `--method quick`, `normal` and `exhaustive` recover, and for how much time? |
| [myloasm k-mer counting](myloasm_kmc.md) | Does `--myloasm-kmc` make long-read assembly faster or lighter? |

## Results in brief

- **Binners find overlapping genomes, but not the same ones.** The cheapest
  binners (MetaBAT2, QuickBin) take about a minute and already find many of the
  good genomes. A handful of genomes are found by only one binner, and the most
  expensive binner (SCGBinner, about 6 hours) finds the most of those.
- **Binette gave more good bins than DAS Tool, and finished sooner, but its
  peak memory is higher (about 30 GB).** This held for the small and the medium
  binner set on the sample tested. Binette did not finish on the largest set
  with the version tested.
- **The three methods are three points on one curve.** On the sample tested,
  `quick` recovered about three quarters of the high-quality genomes that
  `exhaustive` did in about 3% of the binner time. `normal` recovered about
  82% in 27%.
- **`--myloasm-kmc` made assembly faster but did not lower peak memory.** The
  assemblies were essentially identical.

## How the numbers were measured

These apply to every page unless the page says otherwise.

- **Samples.** Two long-read (Oxford Nanopore) metagenomes, called `aale` and
  `damh`, assembled with myloasm. The binner and method benchmarks use `aale`
  only.
- **Quality.** Bins were scored with CheckM2. A *high-quality* (HQ) bin is at
  least 90% complete with under 5% contamination. A *medium-quality or better*
  (MQ+) bin is at least 50% complete with under 10% contamination, and includes
  the HQ bins. These use CheckM2 only, without the rRNA and tRNA criteria of
  the full MIMAG standard.
- **Genomes.** Where pages count genomes rather than bins, two bins from
  different tools count as the same genome when each has more than half of its
  sequence in the other. Each genome is counted once.
- **Time and memory.** Seconds and peak memory come from Snakemake's benchmark
  files, and the elapsed times of whole stages from the pipeline logs. Peak
  memory for binners is the proportional set size (PSS), which does not count
  shared memory twice. Each tool was run on a shared cluster with 16 threads,
  so run-to-run and node variation is part of every number.
- **Species.** No page counts species. No dereplication step was run on the
  bins, so how many distinct species a tool or method recovers is not known.

!!! note "Limits"
    Every benchmark here is one run on one or two samples, with no replicates.
    Differences of a few genomes are within the noise of the method: adding one
    more binner to the comparison moved other counts by up to 4. Use the
    results to see the size and direction of an effect, not to rank tools that
    are close. The binner and method results are for raw binner output on a
    single sample, counted before any refiner runs.
