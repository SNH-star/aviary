#!/usr/bin/env python3
import logging
import os
import sys
import argparse
import subprocess  # replacing extern

from refiner_inputs import reprefix_semibin_contig2bin, selected_binners


def run(command):
    """Simple replacement for extern.run"""
    return subprocess.run(command, shell=True, check=True)


def parse_args():
    parser = argparse.ArgumentParser(description='Wrapper script for DAS Tool to process multiple binners')

    # Input files
    parser.add_argument('--skip-binners', nargs='*', required=True, help='List of binners to skip')
    parser.add_argument('--fasta', required=True, help='Path to the assembly fasta file')

    # Process parameters
    parser.add_argument('--threads', required=True, type=int, help='Number of threads to use')

    # Log parameter
    parser.add_argument('--log', required=True, help='Path to log file')

    return parser.parse_args()

if __name__ == '__main__':
    args = parse_args()

    binners = selected_binners(args.skip_binners)

    logfile = args.log
    logging.basicConfig(filename=logfile, level=logging.INFO)
    logging.info("Using the following binners: " + str(binners))

    if len(binners) == 0:
        logging.error("All binners have been skipped, so DAS_tool cannot be run.")
        sys.exit(1)

    bin_definition_files = []
    for binner, extension, bin_definition_file in binners:
        # metabat2 adds \t total_depth=X \t sample_depths=X to contig names, so we need to remove those.
        # Causes dastool error: ERROR: Cannot read scaffold2bin file: data/metabat2_refined_bins.tsv.	Please check file/format. Should be: scaffold_name \t bin_id
        if 'metabat2' in binner:
            fix_metabat_cmd = "| awk -F'\t' '{print $1 \"\t\" $NF}'"
        else:
            fix_metabat_cmd = ""

        run(f'Fasta_to_Contig2Bin.sh -i data/{binner} -e {extension} {fix_metabat_cmd} >{bin_definition_file}  2>> {logfile}')
        if binner.startswith('semibin') and os.path.getsize(bin_definition_file) > 0:
            reprefix_semibin_contig2bin(bin_definition_file, args.fasta)
        if os.path.getsize(bin_definition_file) == 0:
            logging.warning(f'Bin definition file {bin_definition_file} is empty, suggesting that {binner} failed or did not not create any output bins.')
        else:
            bin_definition_files.append(bin_definition_file)

    if len(bin_definition_files) == 0:
        logging.error("No bins were found, so DAS_tool cannot be run.")
        raise RuntimeError("No bins were found, so DAS_tool cannot be run.")

    logging.info("Bin definition files created: " + str(bin_definition_files))


    scaffold2bin_files = ','.join(bin_definition_files)

    das_tool_command = f'DAS_Tool --search_engine diamond --write_bin_evals --write_bins -t {args.threads} --score_threshold -42 \
        -i {scaffold2bin_files} \
        -c {args.fasta} \
        -o data/das_tool_bins_pre_refine/das_tool >> {logfile} 2>&1'
    logging.info("Running DAS_Tool with command: " + das_tool_command)
    run(das_tool_command)
