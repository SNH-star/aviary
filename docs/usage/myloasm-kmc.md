---
title: myloasm k-mer counting (KMC)
---

# myloasm k-mer counting (`--myloasm-kmc`)

By default myloasm counts k-mers in memory with a bloom filter. With
`--myloasm-kmc`, Aviary counts them on disk first, using
[`myloasm-kmc`](https://github.com/bluenote-1577/myloasm-kmc), and hands the
result to myloasm. It is opt-in, applies to myloasm only (myloasm 0.7.0 or
later), and is off unless you ask for it.

```bash
aviary assemble --longreads reads.fastq.gz --long-read-type ont \
  --myloasm-kmc --myloasm-kmc-ram 32 
```

## When to use it

On the two samples benchmarked (see [Benchmarking: myloasm k-mer
counting](../benchmarking/myloasm_kmc.md)), `--myloasm-kmc` **made assembly faster
and gave an essentially identical assembly, but did not lower peak memory**. Use
it when:

- you want shorter runtimes and have scratch disk to spare, or
- the in-memory counting stage is what limits your job.

Skip it when scratch space is tight: counting writes temporary files comparable
to the size of the long reads.

## How it runs

Counting is its own Snakemake step (`count_kmers_kmc`) that runs before
assembly. This keeps two things separate from the assembly job:

- its scratch space, which follows `--tmpdir`;
- its memory budget (`--myloasm-kmc-ram`, in GB), which does not inflate the
  assembly job's memory request.

myloasm then loads the finished database with its own `--kmc-stranded-db`
option, so the in-memory counting stage is skipped.

`myloasm-kmc` is a small Rust wrapper around a fork of KMC 3, shipped as a
separate program because KMC is GPL-3 while myloasm is MIT/Apache. Its README
describes it as written with AI assistance ("user beware"), so check
assemblies you depend on. If you use it, cite KMC 3: Kokot, Długosz and
Deorowicz, *Bioinformatics* 33(17), 2759-2761 (2017).

The measurements behind this page are in
[Benchmarking: myloasm k-mer counting](../benchmarking/myloasm_kmc.md).
