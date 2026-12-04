#!/usr/bin/env python3
"""Wrapper that runs Binette on the output of every enabled binner.

Counterpart of das_tool.py: same binner selection, same contig2bin handling,
output under data/binette_bins_pre_refine/ (bins in final_bins/*.fa).
"""
from __future__ import annotations

import argparse
import logging
import os
import subprocess
import sys
from typing import Sequence

from refiner_inputs import selected_binners, write_contig2bin_tables

OUTPUT_DIR = "data/binette_bins_pre_refine"
FINAL_BINS_DIR = f"{OUTPUT_DIR}/final_bins"
BIN_PREFIX = "binette"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wrapper script for Binette to process multiple binners")
    parser.add_argument("--skip-binners", nargs="*", required=True, help="List of binners to skip")
    parser.add_argument("--fasta", required=True, help="Path to the assembly fasta file")
    parser.add_argument("--checkm2-db", required=True, help="Path to the CheckM2 diamond database (.dmnd)")
    parser.add_argument("--threads", required=True, type=int, help="Number of threads to use")
    parser.add_argument("--min-completeness", required=True, type=int, help="Binette --min_completeness")
    parser.add_argument("--max-contamination", required=True, type=int, help="Binette --max_contamination")
    parser.add_argument("--min-length", required=True, type=int, help="Binette --min_length (bp)")
    parser.add_argument("--max-length", required=True, type=int, help="Binette --max_length (bp)")
    parser.add_argument("--log", required=True, help="Path to log file")
    return parser.parse_args()


def resolve_checkm2_db(path: str) -> str | None:
    """Return the CheckM2 diamond database (.dmnd) file for ``path``, or None if it can't be determined.

    aviary's CheckM2 setting may be the .dmnd file itself or the directory holding it
    (``aviary configure --checkm2-db-path DIR`` leaves the .dmnd directly inside DIR), but
    Binette's --checkm2_db needs the file. A directory is accepted only if it holds exactly one .dmnd.
    """
    if os.path.isfile(path):
        return path
    if os.path.isdir(path):
        candidates = sorted(name for name in os.listdir(path) if name.endswith(".dmnd"))
        if len(candidates) == 1:
            return os.path.join(path, candidates[0])
    return None


def build_binette_command(args: argparse.Namespace, tables: Sequence[str]) -> list[str]:
    return [
        "binette",
        "--contig2bin_tables", *tables,
        "--contigs", args.fasta,
        "--outdir", OUTPUT_DIR,
        "--prefix", BIN_PREFIX,
        "--threads", str(args.threads),
        "--checkm2_db", args.checkm2_db,
        "--min_completeness", str(args.min_completeness),
        "--max_contamination", str(args.max_contamination),
        "--min_length", str(args.min_length),
        "--max_length", str(args.max_length),
        "--no-progress",
    ]


def main() -> int:
    args = parse_args()
    logging.basicConfig(filename=args.log, level=logging.INFO, force=True)

    checkm2_db = resolve_checkm2_db(args.checkm2_db)
    if checkm2_db is None:
        logging.error(
            f"Binette needs the CheckM2 diamond database file (.dmnd), but {args.checkm2_db} is not a file "
            "and is not a directory containing exactly one .dmnd file."
        )
        return 1
    args.checkm2_db = checkm2_db

    binners = selected_binners(args.skip_binners)
    logging.info("Using the following binners: " + str(binners))
    if not binners:
        logging.error("All binners have been skipped, so Binette cannot be run.")
        return 1

    tables = write_contig2bin_tables(binners, args.fasta)
    if not tables:
        logging.error("No bins were found, so Binette cannot be run.")
        return 1
    logging.info("Bin definition files created: " + str(tables))

    command = build_binette_command(args, tables)
    logging.info("Running Binette with command: " + " ".join(command))
    with open(args.log, "a") as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=False)
    if result.returncode != 0:
        logging.error(f"Binette exited with status {result.returncode}; see {args.log}")
        return result.returncode

    # The next step (CheckM2 on the refiner's bins) lists this folder, so a Binette run that selected
    # nothing must be reported as "no bins" rather than crash later on a missing directory.
    bins_found = os.path.isdir(FINAL_BINS_DIR) and any(
        name.endswith(".fa") for name in os.listdir(FINAL_BINS_DIR)
    )
    if not bins_found:
        logging.error("No bins were found, so Binette cannot be run: it selected no bins that passed its thresholds.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
