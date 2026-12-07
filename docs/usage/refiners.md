---
title: Bin refiners (DAS Tool and Binette)
---

# Bin refiners (`--refiner`)

After the binners have run, one refiner merges all of their bins into a single
set. Aviary has two: [DAS Tool](https://github.com/cmks/DAS_Tool) (the default)
and Binette. Only one runs, and it is chosen with `--refiner`. Binette is
opt-in. The refiner does not depend on which binners ran, so it combines with
any `--method` preset or `--extra-binners` list.

```bash
aviary recover --assembly assembly.fasta -1 reads_1.fq.gz -2 reads_2.fq.gz \
  --refiner binette
```

## When to use it

On the samples benchmarked (see [Benchmarking: refiners](../benchmarking/refiners.md)),
Binette **finished the refinement stage faster and gave more medium- and
high-quality bins, but needed about 30 GB of memory where DAS Tool needed 1 to
14 GB**. Use it when:

- you want more bins that pass quality thresholds from the same binners, or
- the refinement stage is a large share of your run time.

Stay with DAS Tool when memory for the refinement step is tight, or when you
want the less intensive tool.

Binette tries combinations of overlapping bins, so its run time grows steeply
as more binners are added: with 14 sets of input bins, Binette 1.3.0 did not
finish within a 35-hour job. Later versions have not been tried at that scale.
The numbers are in [Benchmarking: refiners](../benchmarking/refiners.md).

## How it runs

Both refiners read the bins from every binner that was not skipped, and write
their result to the same layout, so everything after them is unchanged. The
bins are then scored by the same CheckM2 step and go through the same final
quality filter.

The two tools work differently but give final bins held to the same limits. DAS
Tool is the less intensive tool and does most of its filtering after the
refinement. Binette scores candidate bins with CheckM2 and filters throughout.

| | DAS Tool | Binette |
| --- | --- | --- |
| During refinement | no size, completeness or contamination limits | `--min-bin-size`, `--min-completeness` (default 50%), contamination of at least 15% (or `--max-contamination`, if higher), maximum bin length 1 Gb |
| After refinement | final Rosella refinement (up to `--refinery-max-iterations`, 5), then the quality filter | quality filter only |
| Final bins | pass the quality filter | pass the quality filter |

The quality filter is the same for both: `--min-completeness` (default 50%) and
`--max-contamination` (default 5%). Binette's filtering during refinement is why
its final Rosella refinement is skipped. The per-binner Rosella refinements that
feed the refiners are not affected by the choice.

If you use DAS Tool, cite Sieber *et al.*, *Nature Microbiology* 3, 836-843
(2018). The Binette citation is in [citations](../citations.md).
