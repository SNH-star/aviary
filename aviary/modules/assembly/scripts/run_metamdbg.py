#!/usr/bin/env python3
"""Run metaMDBG and present its output the way Aviary expects a long-read assembler's output.

Aviary needs ``assembly.fasta``, ``assembly_graph.gfa`` and ``assembly_info.txt`` in the output
directory. metaMDBG writes ``contigs.fasta.gz`` (headers such as
``>ctg1 length=40 coverage=12 circular=yes``) but no graph while assembling. The graph is derived
afterwards with ``metaMDBG gfa`` (writing ``assemblyGraph_k<k>.gfa``) from the scratch data, which
is deleted once that is done. Only the standard library is used so that it runs, and is tested,
in any environment.
"""
from __future__ import annotations

import argparse
import gzip
import re
import shutil
import subprocess
from pathlib import Path
from typing import Iterator

# Matches Flye's assembly_info.txt header so downstream parsing stays consistent.
INFO_HEADER = "#seq_name\tlength\tcov.\tcirc.\trepeat\tmult.\talt_group\tgraph_path\n"
# The same rule as run_myloasm.py: HiFi and CCS reads use HiFi mode, every other read type uses ONT mode.
HIFI_TYPES = frozenset({"hifi", "ccs"})
# `metaMDBG gfa --k 121` writes assemblyGraph_k121.gfa next to a sequence-free assemblyGraph_k121.noseq.gfa,
# a _contigPath.tsv and a _contigNames.csv; only the first is the graph. A "_<n>bps" suffix is also accepted.
GRAPH_NAME = re.compile(r"^assemblyGraph_k(\d+)(?:_\d+bps)?\.gfa$")
# One line of `metaMDBG gfa --k 0`, e.g. "        - 121 (24015 bps)".
AVAILABLE_K = re.compile(r"^\s*-\s*(\d+)\s*\(\d+\s*bps\)", re.MULTILINE)
# A contig header from metaMDBG carries both of these.
HEADER_FIELDS = re.compile(r"coverage=[0-9.]+\s+circular=(?:yes|no)")


def build_command(input_fastq: str, output_dir: str, long_read_type: str, threads: int) -> list[str]:
    """Return the ``metaMDBG asm`` command line for the given read type."""
    read_flag = "--in-hifi" if long_read_type and long_read_type.lower() in HIFI_TYPES else "--in-ont"
    return [
        "metaMDBG", "asm",
        "--out-dir", output_dir,
        read_flag, input_fastq,
        "--threads", str(threads),
    ]


def parse_header(description: str) -> dict[str, float | str]:
    """Read coverage and circularity from a metaMDBG contig header, with safe defaults."""
    coverage = re.search(r"coverage=([0-9.]+)", description)
    circular = re.search(r"circular=(yes|no)", description)
    return {
        "cov": float(coverage.group(1)) if coverage else 0.0,
        "circ": "Y" if circular and circular.group(1) == "yes" else "N",
    }


def _read_fasta(path: Path) -> Iterator[tuple[str, str, str]]:
    """Yield (id, description, sequence) from a gzipped or plain FASTA file."""
    opener = gzip.open if path.suffix == ".gz" else open
    header: str | None = None
    chunks: list[str] = []
    with opener(path, "rt") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if header is not None:
                    yield header.split()[0], header, "".join(chunks)
                header, chunks = line[1:], []
            elif header is not None:
                chunks.append(line)
    if header is not None:
        yield header.split()[0], header, "".join(chunks)


def write_assembly_files(contigs: Path, fasta_out: Path, info_out: Path) -> None:
    """Write a plain ``assembly.fasta`` (id-only headers) and a Flye-style ``assembly_info.txt``."""
    contig_count = 0
    annotated_count = 0
    with open(fasta_out, "w") as fasta, open(info_out, "w") as info:
        info.write(INFO_HEADER)
        for contig_id, description, sequence in _read_fasta(contigs):
            meta = parse_header(description)
            contig_count += 1
            annotated_count += bool(HEADER_FIELDS.search(description))
            fasta.write(f">{contig_id}\n{sequence}\n")
            info.write(f"{contig_id}\t{len(sequence)}\t{meta['cov']}\t{meta['circ']}\tN\t1\tNA\tNA\n")
    if contig_count and not annotated_count:
        # Defaulting every contig to coverage 0 would look valid but silently break hybrid
        # contig filtering and circularity reporting, so refuse instead.
        raise ValueError(
            f"No contig in {contigs} has the expected 'coverage=' and 'circular=' header fields; "
            "metaMDBG's header format may have changed.")


def find_graph(output_dir: str | Path) -> Path | None:
    """Return the assembly graph (with sequences) written for the highest k, or None if there is none."""
    graphs = []
    for path in Path(output_dir).glob("assemblyGraph_k*.gfa"):
        match = GRAPH_NAME.match(path.name)
        if match:
            graphs.append((int(match.group(1)), path))
    return max(graphs)[1] if graphs else None


def parse_available_k(listing: str) -> list[int]:
    """Return the k values printed by ``metaMDBG gfa --k 0``, in ascending order."""
    return sorted(int(match.group(1)) for match in AVAILABLE_K.finditer(listing))


def _note(log: str, message: str) -> None:
    with open(log, "a") as log_handle:
        log_handle.write(f"aviary: {message}\n")


def build_graph(output_dir: Path, threads: int, log: str) -> Path | None:
    """Build the assembly graph for the highest k with ``metaMDBG gfa``; None (with a log note) if that fails.

    metaMDBG writes no GFA while assembling; it can only derive one from the assembly directory's
    scratch data, so this must run before that data is deleted. A failure here must not fail the
    assembly, which is already complete.
    """
    asm_dir = str(output_dir)
    listing = subprocess.run(
        ["metaMDBG", "gfa", "--assembly-dir", asm_dir, "--k", "0"],
        capture_output=True, text=True, check=False)
    # The k list is a status message, so it may be on stderr rather than stdout, and the exit status of
    # a listing run says nothing about whether the list is there: read both streams, whatever the status.
    printed = f"{listing.stdout}\n{listing.stderr}"
    available = parse_available_k(printed)
    if not available:
        _note(log, f"metaMDBG gfa listed no k value (exit {listing.returncode}); no assembly graph was "
                   f"built. It printed: {printed.strip()[-300:]!r}")
        return None
    result = subprocess.run(
        ["metaMDBG", "gfa", "--assembly-dir", asm_dir, "--k", str(max(available)), "--threads", str(threads)],
        capture_output=True, text=True, check=False)
    if result.returncode != 0:
        _note(log, f"metaMDBG gfa failed (exit {result.returncode}): {result.stderr.strip()[-500:]}")
        return None
    return find_graph(output_dir)


def run_metamdbg(input_fastq: str, output_dir: str, long_read_type: str, threads: int, log: str) -> None:
    """Assemble with metaMDBG, then produce Aviary's three assembly files and drop scratch data."""
    command = build_command(input_fastq, output_dir, long_read_type, threads)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    with open(log, "w") as log_handle:
        result = subprocess.run(command, stdout=log_handle, stderr=subprocess.STDOUT, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"metaMDBG exited with status {result.returncode}; see {log}")

    contigs = out / "contigs.fasta.gz"
    if not contigs.exists():
        raise FileNotFoundError(f"metaMDBG finished but did not write {contigs}; see {log}")

    write_assembly_files(contigs, out / "assembly.fasta", out / "assembly_info.txt")

    graph = build_graph(out, threads, log)
    if graph is not None:
        shutil.copyfile(graph, out / "assembly_graph.gfa")
    else:
        (out / "assembly_graph.gfa").touch()
        _note(log, "no assembly graph was produced, so assembly_graph.gfa is empty.")

    # metaMDBG keeps its checkpoints and intermediate data here. It is left in place when a run
    # fails, so that a retry resumes, and is only removed once the assembly has succeeded.
    shutil.rmtree(out / "tmp", ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the metaMDBG assembler")
    parser.add_argument("--input-fastq", required=True, help="Input long read FASTQ")
    parser.add_argument("--output-dir", default="data/metamdbg", help="Output directory")
    parser.add_argument("--long-read-type", default="ont", help="Long read technology")
    parser.add_argument("--threads", type=int, default=8, help="Number of threads")
    parser.add_argument("--log", required=True, help="Log file")
    args = parser.parse_args()
    run_metamdbg(args.input_fastq, args.output_dir, args.long_read_type, args.threads, args.log)


if __name__ == "__main__":
    main()
