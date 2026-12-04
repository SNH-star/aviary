"""Inputs shared by the bin-refiner wrappers (DAS Tool, Binette).

Standard library only, so it can be imported from any pixi environment.
"""
from __future__ import annotations

import logging
import os
from typing import NamedTuple, Optional, Sequence


class BinnerOutput(NamedTuple):
    """Where one binner's bins live (relative to ``data/``) and its contig2bin table."""
    bin_dir: str
    extension: str
    table: str


# (binner, bin extension) for binners whose raw bins are used as-is.
UNREFINED_BINNERS = (
    ("concoct", "fa"),
    ("maxbin2", "fasta"),
    ("vamb", "fna"),
    ("comebin", "fa"),
    ("taxvamb", "fna"),
    ("quickbin", "fna"),
    ("metacat", "fna"),
    ("scgbinner", "fna"),
)
# Binners that go through the Rosella refinery first; their final bins are used.
REFINED_BINNERS = (
    ("rosella", "fna"),
    ("semibin", "fna"),
)
# N.B. specifying "metabat" skips both MetaBAT1 and MetaBAT2 (handled by the caller).
METABAT1_VARIANTS = ("metabat_sspec", "metabat_ssens", "metabat_sens", "metabat_spec")

_BIN_DIR_SUFFIX = {
    "vamb": "bins/",
    "taxvamb": "bins/",
    "comebin": "comebin_res/comebin_res_bins/",
}


def selected_binners(skip_binners: Sequence[str]) -> list[BinnerOutput]:
    """Return the outputs of every binner not in ``skip_binners``, in DAS Tool's order."""
    skipped = set(skip_binners)
    binners = [
        BinnerOutput(f"{name}_bins/{_BIN_DIR_SUFFIX.get(name, '')}", extension, f"data/{name}_bins.tsv")
        for name, extension in UNREFINED_BINNERS
        if name not in skipped
    ]
    binners += [
        BinnerOutput(f"{name}_refined/final_bins/", extension, f"data/{name}_refined_bins.tsv")
        for name, extension in REFINED_BINNERS
        if name not in skipped
    ]
    binners += [
        BinnerOutput(name.replace("metabat", "metabat_bins"), "fa", f"data/{name}_bins.tsv")
        for name in METABAT1_VARIANTS
        if name not in skipped
    ]
    if "metabat2" not in skipped:
        binners.append(BinnerOutput("metabat2_refined/final_bins/", "fna", "data/metabat2_refined_bins.tsv"))
    return binners


def fasta_to_contig2bin(bin_dir: str, extension: str) -> list[tuple[str, str]]:
    """List (contig, bin) pairs for every ``*.<extension>`` FASTA in ``bin_dir``.

    The bin id is the file name without its extension. Only the first
    whitespace-delimited token of each header is kept, which strips the
    ``total_depth=..`` / ``sample_depths=..`` fields MetaBAT2 appends.
    A missing directory yields no pairs (the binner produced nothing).
    """
    if not os.path.isdir(bin_dir):
        return []
    suffix = f".{extension}"
    pairs: list[tuple[str, str]] = []
    for filename in sorted(os.listdir(bin_dir)):
        if not filename.endswith(suffix):
            continue
        bin_id = filename[: -len(suffix)]
        with open(os.path.join(bin_dir, filename)) as fasta:
            for line in fasta:
                if line.startswith(">"):
                    pairs.append((line[1:].split()[0], bin_id))
    return pairs


def reprefix_semibin_contig2bin(tsv_path: str, assembly_fasta: str) -> None:
    """Re-attach the 'sample:' prefix to SemiBin2 multi-mode bin contigs.

    In multi mode, SemiBin2 writes per-sample bin files (e.g.
    assembly2_SemiBin_0.fna) but STRIPS the 'sample:' prefix from the contig
    headers inside them, encoding the sample in the filename/bin-id instead.
    large_contigs.fasta keeps the prefix (assembly2:NODE_1), so the bare bin
    names (NODE_1) no longer match the assembly and the refiner fails with
    "Contigs of contig2bin files not found in assembly". The sample survives in
    the bin id (<sample>_SemiBin_<n>), so re-derive it and restore the prefix.

    Self-guarding: only rewrites a contig when its bare name is ABSENT from the
    assembly and the prefixed candidate is PRESENT. Single-sample runs have bare
    names that already match, so they are left untouched.
    """
    with open(assembly_fasta) as fasta:
        assembly_names = {line[1:].split()[0] for line in fasta if line.startswith(">")}
    changed = 0
    fixed_lines = []
    with open(tsv_path) as table:
        for line in table:
            if not line.strip():
                continue
            contig, binid = line.rstrip("\n").split("\t")
            if contig not in assembly_names and "_SemiBin_" in binid:
                candidate = f"{binid.rsplit('_SemiBin_', 1)[0]}:{contig}"
                if candidate in assembly_names:
                    contig = candidate
                    changed += 1
            fixed_lines.append(f"{contig}\t{binid}")
    with open(tsv_path, "w") as table:
        table.write("\n".join(fixed_lines) + "\n")
    logging.info(f"semibin contig2bin: re-prefixed {changed} contigs to match assembly")


def write_contig2bin_tables(binners: Sequence[BinnerOutput], assembly_fasta: Optional[str]) -> list[str]:
    """Write each binner's contig2bin table under ``data/``; return the non-empty ones.

    Empty tables mean the binner failed or made no bins; they are logged and left out.
    """
    tables: list[str] = []
    for binner in binners:
        pairs = fasta_to_contig2bin(os.path.join("data", binner.bin_dir), binner.extension)
        os.makedirs(os.path.dirname(binner.table), exist_ok=True)
        with open(binner.table, "w") as table:
            table.writelines(f"{contig}\t{bin_id}\n" for contig, bin_id in pairs)
        if not pairs:
            logging.warning(
                f"Bin definition file {binner.table} is empty, suggesting that "
                f"{binner.bin_dir} failed or did not create any output bins."
            )
            continue
        if assembly_fasta and binner.bin_dir.startswith("semibin"):
            reprefix_semibin_contig2bin(binner.table, assembly_fasta)
        tables.append(binner.table)
    return tables
