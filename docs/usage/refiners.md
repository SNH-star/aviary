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
need results to match earlier Aviary runs.

Binette tries combinations of overlapping bins, so its run time grows steeply
as more binners are added: with 14 sets of input bins, Binette 1.3.0 did not
finish within a 35-hour job. Later versions have not been tried at that scale.
The numbers are in [Benchmarking: refiners](../benchmarking/refiners.md).

## How it runs

Both refiners read the bins from every binner that was not skipped, and write
their result to the same layout, so everything after them is unchanged. The
bins are then scored by the same CheckM2 step and go through the same final
quality filter.

Binette is set up to mirror DAS Tool, so it does not discard bins the later
stages could still use:

| Setting | DAS Tool | Binette |
| --- | --- | --- |
| Minimum bin length | `--min-bin-size` | `--min-bin-size` |
| Maximum bin length | none | 1 Gb (Binette's own default is 10 Mb) |
| Maximum contamination | DAS Tool's own scoring | at least 15% (or `--max-contamination`, if higher) |
| Minimum completeness | DAS Tool's own scoring | `--min-completeness` (default 50%) |
| Final Rosella refinement | up to `--refinery-max-iterations` (5) | skipped |

Binette already excludes bins above the contamination limit, which is why the
final Rosella refinement is skipped for it. The per-binner Rosella refinements
that feed the refiners are not affected by the choice.

If you use DAS Tool, cite Sieber *et al.*, *Nature Microbiology* 3, 836-843
(2018). The Binette citation is in [citations](../citations.md).
